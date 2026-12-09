"""
저장된 결과(data/processed)를 읽어 보고서의 Q1, Q2, Q3, 보조 모델 수치를 출력한다. 계산을 새로 하지 않는다.

    python 04_final/checks/c06_saved_results.py --data data --part q1|q2|q3|model
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def load(proc: Path, name: str) -> dict:
    return json.loads((proc / name).read_text(encoding="utf-8"))


def q1(proc: Path) -> None:
    ty = pd.read_parquet(proc / "manager_types.parquet")
    r = load(proc, "q1_results.json")
    print(f"manager_types.parquet: 기관 {len(ty):,}곳 (8분기 이상 보고하고 변수가 비어 있지 않은 기관)")
    cnt = ty.groupby("cluster").size()
    for p in r["profile"]:
        c = p["cluster"]
        print(f"  {p['name']:<10} {cnt[c]:>6,}곳  종목 수 중앙값 {p['n_cusip_median']:>6.0f}  "
              f"규모 중앙값 {p['size_usd'] / 1e8:>5.1f}억 달러")
    print(f"k 선택 규칙의 결과: k={r['k_best']}")
    for row in r["k_table"]:
        print(f"  k={row['k']}  실루엣 {row['silhouette']:.3f}  재표본 일치도 평균 {row['ari_mean']:.3f}  가장 작은 묶음 {row['min_size']:,}")


def q2(proc: Path) -> None:
    r = load(proc, "q2_results.json")
    names = r["names"]
    t = r["table_all"]
    labels = {"turnover_val": "보유 변경 규모", "new_rate": "신규 등장 비율", "exit_rate": "소멸 비율", "retention4": "4분기 지속 비율"}
    print("유형별 중앙값 (기관별 분기 중앙값을 다시 유형별로 중앙값)")
    print(f"{'지표':<14}" + "".join(f"{names[c]:>12}" for c in "0123"))
    for k, lab in labels.items():
        print(f"{lab:<14}" + "".join(f"{t[k][c]['median']:>14.3f}" for c in "0123"))
    tv = [t["turnover_val"][c]["median"] for c in "0123"]
    print(f"\n옵션 비중 높은형 보유 변경 규모 / 나머지 세 유형: {tv[3] / max(tv[:3]):.1f}~{tv[3] / min(tv[:3]):.1f}배")
    print(f"효과 크기 eps2 (보유 변경 규모): 전체 {r['tests_all']['turnover_val']['eps2']:.3f}, "
          f"옵션형 빼면 {r['tests_wo_option']['turnover_val']['eps2']:.3f}")


def q3(proc: Path) -> None:
    r = load(proc, "q3_results.json")
    order = ["코로나 이전", "코로나", "회복기", "금리 인상기", "AI 시기"]
    rt = {x["regime"]: x for x in r["regime_table"]}
    print(f"{'시기':<10}{'분기 수':>6}{'쏠림 점수 평균':>14}{'늘린 쪽':>9}{'줄인 쪽':>9}")
    for g in order:
        x = rt[g]
        print(f"{g:<10}{x['n_q']:>6}{x['H']:>14.2f}{x['H_buy']:>9.2f}{x['H_sell']:>9.2f}")
    top = max(r["series"], key=lambda x: x["H"])
    print(f"\n분기별로 가장 높은 분기: {top['quarter']} ({top['H']:.2f})")
    v = [x for x in r["variants"] if x["ne"] == "ne"]
    print(f"신규 등장과 소멸을 포함한 정의 {len(v)}가지에서 회복기가 가장 높은 경우: "
          f"{sum(max(order, key=lambda g: x[g]) == '회복기' for x in v)}/{len(v)}")


def model(proc: Path) -> None:
    r = load(proc, "model_results.json")
    res = r["results"]
    rows = [("지난 분기 행동 따라 하기 (기준선)", "직전 행동 반복"), ("모델, 다른 기관 정보 없음", "GBM (동료 신호 없음)")]
    rows += [(f"모델 + {d}일까지 낸 기관 정보", f"GBM + 동료 신호 d{d}") for d in (15, 30, 45)]
    rows += [("모델 + 모든 기관 정보를 안다고 가정", "GBM + 동료 신호 naive")]
    print(f"학습 {r['n_train']:,}건 (2019~2022), 검증 {r['n_test']:,}건 (2024~2026), 검증 정답 비율 {r['base_rate_test']:.1%}")
    for lab, key in rows:
        print(f"  {lab:<28} AUC {res[key]['auc']:.3f}")
    g = r["auc_gap_naive_minus"]
    print("모든 기관 정보를 안다고 가정한 점수와의 차이: " + ", ".join(f"{d} {g[d]['mean']:.4f}" for d in ("d45", "d30", "d15")))
    p = r["permuted_test_auc"]
    print(f"검증 정답을 무작위로 섞은 AUC (5번): {min(p):.3f}~{max(p):.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--part", required=True, choices=["q1", "q2", "q3", "model"])
    a = ap.parse_args()
    proc = Path(a.data) / "processed"
    print(f"결과 폴더: {proc}")
    {"q1": q1, "q2": q2, "q3": q3, "model": model}[a.part](proc)


if __name__ == "__main__":
    main()
