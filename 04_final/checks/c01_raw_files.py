"""
3.1 받은 원본 zip 확인: 파일 수, 용량, SHA-256, SUBMISSION과 INFOTABLE 행 수를 원본에서 직접 센다.
처리 당시 기록(file_manifest.csv)이 있으면 SHA-256과 행 수가 같은지 비교한다.

    python 04_final/checks/c01_raw_files.py --raw <원본 zip 폴더> [--manifest file_manifest.csv]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import zipfile
from pathlib import Path


def count_rows(zf: zipfile.ZipFile, stem: str) -> int:
    name = next(n for n in zf.namelist() if Path(n).stem.upper() == stem)
    n = 0
    with zf.open(name) as f:
        while chunk := f.read(1 << 24):
            n += chunk.count(b"\n")
    return n - 1  # 머리글 한 줄


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--manifest")
    a = ap.parse_args()
    zips = sorted(Path(a.raw).glob("*_form13f.zip"))
    man = {}
    if a.manifest:
        with open(a.manifest, encoding="utf-8-sig") as f:
            man = {r["file"]: r for r in csv.DictReader(f)}
    print(f"{'파일':<34}{'MB':>7}  {'SHA-256 앞 12자':<14}{'SUBMISSION':>11}{'INFOTABLE':>12}  기록과 비교")
    tot_mb = tot_info = tot_sub = 0
    same = 0
    for z in zips:
        h = hashlib.sha256()
        with open(z, "rb") as f:
            while chunk := f.read(1 << 24):
                h.update(chunk)
        sha = h.hexdigest()
        with zipfile.ZipFile(z) as zf:
            sub, info = count_rows(zf, "SUBMISSION"), count_rows(zf, "INFOTABLE")
        mb = z.stat().st_size / 2**20
        tot_mb += mb
        tot_info += info
        tot_sub += sub
        r = man.get(z.name)
        ok = r is not None and r["sha256"] == sha and int(r["infotable_rows"]) == info
        same += ok
        print(f"{z.name:<34}{mb:>7.1f}  {sha[:12]:<14}{sub:>11,}{info:>12,}  {'같음' if ok else '다름' if r else '-'}")
    print("-" * 96)
    print(f"파일 {len(zips)}개, 압축 용량 {tot_mb:,.0f}MB, SUBMISSION {tot_sub:,}행, INFOTABLE {tot_info:,}행")
    if man:
        print(f"처리 당시 기록(SHA-256, INFOTABLE 행 수)과 같은 파일: {same}/{len(zips)}")


if __name__ == "__main__":
    main()
