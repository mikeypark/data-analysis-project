"""
전체 재실행 결과와 저장된 결과 비교. 두 data/processed 폴더의 결과 JSON을 숫자 하나하나까지 비교하고,
보고서의 주요 수치를 나란히 출력한다.

    python 04_final/checks/c07_rerun_compare.py --saved <저장된 data/processed> --rerun <재실행한 data/processed>
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

FILES = ["data_checks.json", "eda_features.json", "extra_checks.json", "q1_results.json",
         "q2_results.json", "q3_results.json", "model_results.json"]


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def key_numbers(p: Path) -> dict:
    j = {f: json.loads((p / f).read_text(encoding="utf-8")) for f in FILES}
    ty = pd.read_parquet(p / "manager_types.parquet")
    rt = {x["regime"]: x["H"] for x in j["q3_results.json"]["regime_table"]}
    res = j["model_results.json"]["results"]
    return {
        "기관-분기 수": j["data_checks.json"]["n_manager_quarters"],
        "단위 2단계 보정 건수": j["data_checks.json"]["unit_step2"]["n_fixed"],
        "추가 정정을 교체로 처리한 건수": j["data_checks.json"]["n_relabeled"],
        "2023Q4 기관 수": j["data_checks.json"]["managers_per_quarter"]["2023Q4"],
        "유형별 기관 수": "/".join(str(n) for n in ty.groupby("cluster").size()),
        "옵션형 보유 변경 규모": round(j["q2_results.json"]["table_all"]["turnover_val"]["3"]["median"], 3),
        "회복기 쏠림 점수": round(rt["회복기"], 2),
        "모델 AUC (다른 기관 정보 없음)": round(res["GBM (동료 신호 없음)"]["auc"], 3),
        "모델 AUC (모두 안다고 가정)": round(res["GBM + 동료 신호 naive"]["auc"], 3),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saved", required=True)
    ap.add_argument("--rerun", required=True)
    a = ap.parse_args()
    s, r = Path(a.saved), Path(a.rerun)
    print(f"{'결과 파일':<22}{'숫자 수':>8}{'완전히 같음':>12}{'가장 큰 차이':>14}")
    for f in FILES:
        A = dict(leaves(json.loads((s / f).read_text(encoding="utf-8"))))
        B = dict(leaves(json.loads((r / f).read_text(encoding="utf-8"))))
        nums = [k for k, v in A.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
        same = sum(A[k] == B.get(k) or (isinstance(A[k], float) and isinstance(B.get(k), float)
                                         and math.isnan(A[k]) and math.isnan(B[k])) for k in nums)
        diff = max((abs(A[k] - B[k]) for k in nums if isinstance(B.get(k), (int, float)) and not
                    (math.isnan(A[k]) or math.isnan(B[k]))), default=0.0)
        print(f"{f:<22}{len(nums):>8}{same:>12}{diff:>14.3g}" + ("" if set(A) == set(B) else "  (항목 구성 다름)"))
    ty_s = pd.read_parquet(s / "manager_types.parquet").sort_values("CIK").reset_index(drop=True)
    ty_r = pd.read_parquet(r / "manager_types.parquet").sort_values("CIK").reset_index(drop=True)
    print(f"manager_types.parquet: 기관 {len(ty_s):,} / {len(ty_r):,}, 유형이 같은 기관 "
          f"{(ty_s['cluster'].values == ty_r['cluster'].values).sum():,}")
    print()
    ks, kr = key_numbers(s), key_numbers(r)
    print(f"{'보고서 수치':<30}{'저장된 결과':>22}{'재실행 결과':>22}")
    for k in ks:
        print(f"{k:<30}{str(ks[k]):>22}{str(kr[k]):>22}")


if __name__ == "__main__":
    main()
