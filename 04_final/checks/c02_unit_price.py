"""
3.2 금액 단위 판정: 제출 건마다 "VALUE / 주식 수"의 중앙값(1주당 값)을 구해 로그 축 분포로 그리고,
1달러 기준선으로 천 달러 단위와 달러 단위가 갈리는지 본다. 2단계 보정 건수(942)는 unit_check.parquet에서 다시 센다.

    python 04_final/checks/c02_unit_price.py --data <data 폴더> --png 04_final/images/03_unit_price_log.png
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--png", required=True)
    a = ap.parse_args()
    data = Path(a.data)
    cols = ["ACCESSION_NUMBER", "FILING_DATE", "px_median", "thousands"]
    f = pd.concat([pd.read_parquet(p, columns=cols) for p in sorted((data / "interim" / "filings").glob("*.parquet"))])
    f = f.drop_duplicates("ACCESSION_NUMBER").dropna(subset=["px_median"])
    f = f[f["px_median"] > 0]
    pre = f[f["FILING_DATE"] < "2023-01-03"]
    post = f[f["FILING_DATE"] >= "2023-01-03"]
    print(f"단가 중앙값이 있는 제출 건: {len(f):,}")
    print(f"  2023-01-03 전 공시 {len(pre):>7,}건: 1달러 미만(천 달러로 판정) {(pre['px_median'] < 1).mean():.1%}")
    print(f"  2023-01-03 후 공시 {len(post):>7,}건: 1달러 미만(천 달러로 판정) {(post['px_median'] < 1).mean():.1%}")
    lg = np.log10(f["px_median"])
    print(f"  1주당 값 0.3~3달러 사이(경계 근처) 제출 건: {((lg > np.log10(0.3)) & (lg < np.log10(3))).mean():.2%}")

    uc = pd.read_parquet(data / "processed" / "unit_check.parquet")
    fixed = uc[uc["unit_fix"] != 1.0]
    print()
    print("2단계 보정 (다른 기관이 낸 종목 가격과 비교해 1000배 어긋난 기관-분기를 다시 고침)")
    print(f"  기관-분기 {len(uc):,}개 중 보정 {len(fixed):,}건, 기관 {fixed['CIK'].nunique():,}곳")
    print(f"  보정 배수별 건수: {fixed['unit_fix'].value_counts().sort_index().to_dict()}")

    bins = np.linspace(-3.5, 4.5, 161)
    fig, ax = plt.subplots(figsize=(11, 4.6), dpi=110)
    ax.hist(np.log10(pre["px_median"]), bins=bins, alpha=0.75, label="2023-01-03 전 공시", color="#d9822b")
    ax.hist(np.log10(post["px_median"]), bins=bins, alpha=0.6, label="2023-01-03 후 공시", color="#2b6cb0")
    ax.axvline(0, color="black", lw=1.2, ls="--")
    ax.text(0.05, ax.get_ylim()[1] * 0.92, "1달러 기준선", fontsize=10)
    ax.set_xticks(range(-3, 5))
    ax.set_xticklabels(["0.001", "0.01", "0.1", "1", "10", "100", "1,000", "10,000"])
    ax.set_xlabel("제출 건별 1주당 값의 중앙값 (VALUE / 주식 수, 로그 축)")
    ax.set_ylabel("제출 건 수")
    ax.set_title("천 달러로 낸 제출 건(왼쪽 덩어리)과 달러로 낸 제출 건(오른쪽 덩어리)")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(a.png)
    print(f"\n그림 저장: {a.png}")


if __name__ == "__main__":
    main()
