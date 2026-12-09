"""
11.2 2023Q4 파일 이름 겹침.
2차 때 코드(src/collect.py의 label_of)는 zip 이름을 (연도, 분기)로 줄여 저장했다. 받아 둔 zip 31개 이름에 이 함수를 그대로
적용해 같은 키로 겹치는 파일을 찾는다. 그리고 처음 결과(2차)와 고친 결과의 분기별 기관 수를 비교한다.

    python 04_final/checks/c04_filename_overlap.py --data <data 폴더> --raw <원본 zip 폴더>
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from collect import filing_file_for_period, label_of  # 2차 때 코드 그대로


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--raw", required=True)
    a = ap.parse_args()
    keys = defaultdict(list)
    for z in sorted(Path(a.raw).glob("*_form13f.zip")):
        keys[label_of(z.name)[1]].append(z.name)
    print(f"zip {sum(map(len, keys.values()))}개 -> 옛 규칙의 (연도, 분기) 키 {len(keys)}개")
    for k, names in sorted(keys.items()):
        if len(names) > 1:
            print(f"  키 {k}에 겹친 파일: {', '.join(names)}")
    print(f"옛 코드가 2023Q4 보유를 찾은 키: {filing_file_for_period(2023, 4)}")
    print("  (2023Q4 보유는 2024년 1~2월에 공시되므로 01jan2024-29feb2024 파일에 들어 있다)")
    print()
    mq = pd.read_parquet(Path(a.data) / "processed" / "manager_quarter.parquet", columns=["quarter", "CIK"])
    old = pd.read_parquet(Path(a.data) / "interim" / "old" / "manager_quarter_2cha.parquet", columns=["quarter", "CIK"])
    n_new = mq.groupby("quarter")["CIK"].nunique()
    n_old = old.groupby("quarter")["CIK"].nunique()
    print(f"{'분기':<8}{'처음 결과(2차) 기관 수':>22}{'고친 결과 기관 수':>18}")
    for q in ["2023Q2", "2023Q3", "2023Q4", "2024Q1", "2024Q2"]:
        print(f"{q:<8}{n_old[q]:>22,}{n_new[q]:>18,}")


if __name__ == "__main__":
    main()
