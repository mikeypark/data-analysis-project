"""
11.2 단위 오류 전후 총액 비교.
(1) 2차 때 코드(src/collect.py의 normalize_value)는 파일 전체의 1주당 값 중앙값 하나로 단위를 정했다.
    원본 zip 하나를 이 옛 규칙과 제출 건별 규칙으로 각각 판정해 결과가 어떻게 갈리는지 센다.
(2) 처음 처리한 결과(2차)와 고친 결과의 분기별 미국 기관 전체 보유금액을 나란히 출력한다.

    python 04_final/checks/c03_unit_total.py --data <data 폴더> --raw <원본 zip 폴더>
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from collect import normalize_value, read_table  # 2차 때 코드 그대로


def per_submission(zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path) as zf:
        info = read_table(zf, "INFOTABLE")[["ACCESSION_NUMBER", "VALUE", "SSHPRNAMT", "PUTCALL"]]
    old = normalize_value(info)  # 파일 전체에 한 배수
    mult = (old["VALUE"].astype("float") / pd.to_numeric(info["VALUE"], errors="coerce")).median()
    v = pd.to_numeric(info["VALUE"], errors="coerce")
    s = pd.to_numeric(info["SSHPRNAMT"], errors="coerce")
    long = info["PUTCALL"].isna() & (s > 0)
    med = (v / s)[long].groupby(info.loc[long, "ACCESSION_NUMBER"]).median()
    thou = med < 1.0
    print(f"{zip_path.name}: 제출 건 {len(med):,}")
    print(f"  옛 규칙(파일 전체 하나): 모든 제출 건에 x{mult:,.0f}")
    print(f"  제출 건별 규칙: 천 달러로 판정 {thou.sum():,}건, 달러로 판정 {(~thou).sum():,}건")
    if mult == 1000:
        print(f"  -> 달러로 낸 {(~thou).sum():,}건이 1000배로 부풀려짐")
    else:
        print(f"  -> 천 달러로 낸 {thou.sum():,}건이 1000분의 1로 작게 잡힘")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--raw", required=True)
    a = ap.parse_args()
    data = Path(a.data)
    for z in ["2022q4_form13f.zip", "2023q1_form13f.zip"]:
        per_submission(Path(a.raw) / z)
        print()

    mq = pd.read_parquet(data / "processed" / "manager_quarter.parquet", columns=["quarter", "value_total"])
    old = pd.read_parquet(data / "interim" / "old" / "manager_quarter_2cha.parquet", columns=["quarter", "total_value_usd"])
    new_t = mq.groupby("quarter")["value_total"].sum() / 1e12
    old_t = old.groupby("quarter")["total_value_usd"].sum() / 1e12
    saved = json.loads((data / "processed" / "data_checks.json").read_text(encoding="utf-8"))["aum_T"]
    print("미국 기관 전체 보유금액 (조 달러)")
    print(f"{'분기':<8}{'처음 결과(2차)':>14}{'고친 결과':>12}{'data_checks.json(처음/고침)':>30}")
    for q in ["2021Q4", "2022Q1", "2022Q2", "2022Q3", "2022Q4", "2023Q1", "2023Q2"]:
        print(f"{q:<8}{old_t[q]:>14.2f}{new_t[q]:>12.2f}{saved[q]['old']:>18.2f} / {saved[q]['new']:.2f}")
    r = old_t.loc["2019Q1":"2022Q3"] / new_t.loc["2019Q1":"2022Q3"]
    print(f"\n2019Q1~2022Q3 처음 결과 / 고친 결과: {r.min():.1f}~{r.max():.1f}배")


if __name__ == "__main__":
    main()
