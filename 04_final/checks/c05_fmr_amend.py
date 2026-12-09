"""
3.2, 11.2 FMR 2023Q1 정정 사례. 원본(13F-HR, 2023-05-11)과 "추가"(NEW HOLDINGS) 정정(13F-HR/A, 2023-08-11)을
원본 zip에서 직접 열어 행 수, 금액, 종목과 수량이 얼마나 겹치는지 본다. 이어서 처리 결과의 FMR 분기별 보유금액을 출력한다.

    python 04_final/checks/c05_fmr_amend.py --data <data 폴더> --raw <원본 zip 폴더>
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

import pandas as pd

FMR = "315066"
ORIG = ("2023q2_form13f.zip", "0000315066-23-002273")
AMEND = ("2023q3_form13f.zip", "0000315066-23-002534")


def read(zip_path: Path, stem: str) -> pd.DataFrame:
    with zipfile.ZipFile(zip_path) as zf:
        name = next(n for n in zf.namelist() if Path(n).stem.upper() == stem)
        with zf.open(name) as f:
            return pd.read_csv(f, sep="\t", dtype=str, low_memory=False)


def filing(raw: Path, zname: str, acc: str) -> pd.DataFrame:
    sub = read(raw / zname, "SUBMISSION")
    cov = read(raw / zname, "COVERPAGE")
    s = sub[sub["ACCESSION_NUMBER"] == acc].merge(cov, on="ACCESSION_NUMBER")
    r = s.iloc[0]
    info = read(raw / zname, "INFOTABLE")
    info = info[info["ACCESSION_NUMBER"] == acc].copy()
    info["VALUE"] = pd.to_numeric(info["VALUE"])
    info["SSHPRNAMT"] = pd.to_numeric(info["SSHPRNAMT"])
    print(f"{acc}  {r['SUBMISSIONTYPE']:<9} 정정 유형={r.get('AMENDMENTTYPE') if pd.notna(r.get('AMENDMENTTYPE')) else '-':<13}"
          f" 공시일 {r['FILING_DATE']}  기준일 {r['PERIODOFREPORT']}")
    print(f"    행 {len(info):,}  VALUE 합 {info['VALUE'].sum() / 1e9:,.1f} (10억 달러)  종목(CUSIP) {info['CUSIP'].nunique():,}")
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--raw", required=True)
    a = ap.parse_args()
    raw = Path(a.raw)
    print("FMR LLC (CIK 315066), 기준일 2023-03-31 보고서 두 건")
    o = filing(raw, *ORIG)
    m = filing(raw, *AMEND)
    print()
    print(f"정정 행 수 / 원본 행 수 = {len(m) / len(o):.3f},  금액 비율 = {m['VALUE'].sum() / o['VALUE'].sum():.3f}")
    key = ["CUSIP", "SSHPRNAMT", "PUTCALL"]
    ko = set(map(tuple, o[key].fillna("").values))
    km = set(map(tuple, m[key].fillna("").values))
    print(f"정정의 (종목, 수량, 옵션 구분) 중 원본에도 똑같이 있는 비율: {len(ko & km) / len(km):.1%}")
    print(f"이름대로 더하면 VALUE 합 {(o['VALUE'].sum() + m['VALUE'].sum()) / 1e9:,.1f}, 교체하면 {m['VALUE'].sum() / 1e9:,.1f} (10억 달러)")
    print()
    mq = pd.read_parquet(Path(a.data) / "processed" / "manager_quarter.parquet",
                         columns=["CIK", "quarter", "value_total", "n_amend", "n_relabeled"])
    f = mq[(mq["CIK"] == int(FMR)) & mq["quarter"].between("2022Q3", "2023Q3")]
    print("처리 결과 manager_quarter.parquet의 FMR 보유금액 (주식, 10억 달러)")
    for _, r in f.iterrows():
        print(f"  {r['quarter']}  {r['value_total'] / 1e9:>9,.1f}   정정 {int(r['n_amend'])}건, 전체 재제출로 보고 교체 {int(r['n_relabeled'])}건")


if __name__ == "__main__":
    main()
