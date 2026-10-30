# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=15", "requests>=2.31", "tqdm>=4.0"]
# ///
"""
2차 - SEC Form 13F 데이터 수집 및 전처리 파이프라인

대상: 2019Q1 ~ 2026Q2 (30개 분기)
출력:
    data/processed/manager_quarter.parquet   운용사x분기 특성 (모델링 입력)
    data/processed/cusip_quarter_agg.parquet CUSIP x 분기 집계 (herding 분석용)

실행:
    uv run src/collect.py                    전체 30개 분기
    uv run src/collect.py --quarters 2019q1,2020q1   특정 분기만
    uv run src/collect.py --dry-run          다운로드 없이 분기 목록만
    uv run src/collect.py --keep-raw         원본 zip 보존 (기본: 집계 후 삭제)
"""

from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd
import requests
from tqdm import tqdm

CONTACT = "zoospark@gmail.com"
UA = f"SNU data-analysis coursework ({CONTACT})"

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
SEC_INDEX = "https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets"

TARGET_QUARTERS = [
    (y, q)
    for y in range(2019, 2027)
    for q in range(1, 5)
    if (y, q) <= (2026, 2)
]  # 30개

_MON = {m: i + 1 for i, m in enumerate(
    ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
)}

# Q 마감일 (PERIODOFREPORT 필터 기준)
_QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
# Q 마감 월-일 → 연도와 합쳐 정확한 날짜로 비교
_QEND_MMDD = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}


def filing_file_for_period(y: int, q: int) -> tuple[int, int]:
    """
    보유 기준일 (y, q)에 맞는 SEC 파일 레이블 (file_y, file_q)을 반환.

    구 형식 파일 (2023q4까지): `{year}q{q}` = 캘린더 Q{q}에 제출된 파일.
      → Q{q-1} 보유 데이터가 담긴다. 따라서 한 분기 뒤 파일을 찾아야 한다.

    신 형식 파일 (2024q1부터): `01{mon}{year}-{mon}{year}` 형태로
      각 3개월 제출 구간이 해당 분기 데이터를 포함한다. shift 불필요.

    2023Q4 특수 케이스: 1~2월 2024 제출분 파일이 없어 신형식 2024q1 파일에
      늦게 낸 일부 기관만 잡힌다 (데이터 공백 - 한계로 기록).
    """
    if (y, q) <= (2023, 3):
        return (y, q + 1) if q < 4 else (y + 1, 1)
    if (y, q) == (2023, 4):
        return (2024, 1)
    return (y, q)


def log(msg: str) -> None:
    sys.stdout.write(msg.encode("ascii", "replace").decode("ascii") + "\n")
    sys.stdout.flush()


# --- SEC 분기 목록 ---

def label_of(href: str) -> tuple[str, tuple[int, int]]:
    stem = Path(href).stem
    m = re.search(r"(\d{4})\s*[qQ]\s*([1-4])", stem)
    if m:
        return f"{m.group(1)}q{m.group(2)}", (int(m.group(1)), int(m.group(2)))
    m = re.search(r"(\d{1,2})([a-z]{3})(\d{4})", stem, re.I)
    if m and m.group(2).lower() in _MON:
        y = int(m.group(3))
        q = (_MON[m.group(2).lower()] - 1) // 3 + 1
        return f"{y}q{q}", (y, q)
    return stem, (0, 0)


def find_sec_zips(session: requests.Session) -> dict[tuple[int, int], str]:
    """(year, quarter) -> URL 매핑."""
    r = session.get(SEC_INDEX, timeout=60)
    r.raise_for_status()
    found: dict[tuple[int, int], str] = {}
    for m in re.finditer(r'href="([^"]+?\.zip)"', r.text, re.I):
        href = m.group(1)
        if "13f" not in href.lower():
            continue
        url = href if href.startswith("http") else "https://www.sec.gov" + href
        _, key = label_of(href)
        if key != (0, 0):
            found.setdefault(key, url)
    return found


# --- zip 읽기 ---

def read_table(zf: zipfile.ZipFile, stem: str) -> pd.DataFrame | None:
    for info in zf.infolist():
        if Path(info.filename).stem.upper() == stem.upper():
            with zf.open(info) as fh:
                return pd.read_csv(fh, sep="\t", dtype=str, encoding="utf-8",
                                   on_bad_lines="warn", low_memory=False)
    return None


def download_zip(session: requests.Session, url: str, dest: Path) -> bytes:
    if dest.exists() and dest.stat().st_size > 0:
        return dest.read_bytes()
    resp = session.get(url, timeout=600)
    resp.raise_for_status()
    blob = resp.content
    dest.write_bytes(blob)
    return blob


# --- 전처리 ---

def parse_dates(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce", format="mixed")


def normalize_value(info: pd.DataFrame) -> pd.DataFrame:
    """VALUE 단위를 달러로 통일. 주당 단가 중앙값이 1달러 미만이면 1000배."""
    v = pd.to_numeric(info["VALUE"], errors="coerce")
    s = pd.to_numeric(info["SSHPRNAMT"], errors="coerce")
    px = (v / s).replace([float("inf"), float("-inf")], pd.NA)
    long_mask = info["PUTCALL"].isna() | (info["PUTCALL"].str.strip() == "")
    med = px[long_mask & (px > 0) & (px < 1e7)].median()
    if pd.notna(med) and med < 1.0:
        info = info.copy()
        info["VALUE"] = (v * 1000).astype("Int64")
    else:
        info = info.copy()
        info["VALUE"] = v.astype("Int64")
    return info


def clean_cusip(s: pd.Series) -> pd.Series:
    s = s.str.upper().str.strip()
    s[s == "000000000"] = pd.NA
    return s


def fold_amendments(
    sub: pd.DataFrame,
    cov: pd.DataFrame,
    info: pd.DataFrame,
    target_year: int,
    target_q: int,
) -> pd.DataFrame:
    """
    수정보고서 접기 + PERIODOFREPORT 필터.

    RESTATEMENT: 해당 CIK의 이전 보고 전체를 교체.
    NEW HOLDINGS: 기존 행에 추가.
    같은 CIK에 복수 accession이 있으면 최신 RESTATEMENT 우선,
    없으면 원본 + NEW HOLDINGS 합산.
    """
    sub = sub.copy()
    sub["FILING_DATE"] = parse_dates(sub["FILING_DATE"])
    sub["PERIODOFREPORT"] = parse_dates(sub["PERIODOFREPORT"])

    mm, dd = _QEND_MMDD[target_q]
    # 정확히 (target_year, mm, dd) 인 행만 선택
    sub_target = sub[
        (sub["PERIODOFREPORT"].dt.year == target_year) &
        (sub["PERIODOFREPORT"].dt.month == mm) &
        (sub["PERIODOFREPORT"].dt.day == dd)
    ].copy()

    if sub_target.empty:
        return pd.DataFrame(columns=info.columns)

    # COVERPAGE 조인
    cov_slim = cov[["ACCESSION_NUMBER", "ISAMENDMENT", "AMENDMENTTYPE",
                     "CONFDENIEDEXPIRED", "FILINGMANAGER_NAME"]].copy()
    merged = sub_target.merge(cov_slim, on="ACCESSION_NUMBER", how="left")

    # INFO 조인
    info_slim = info.copy()
    full = merged.merge(info_slim, on="ACCESSION_NUMBER", how="inner")

    # CONFDENIEDEXPIRED='Y' → 비밀보유 해제 포지션 제외
    full = full[~(full["CONFDENIEDEXPIRED"].str.strip().str.upper() == "Y")]

    result_parts: list[pd.DataFrame] = []

    for cik, grp in full.groupby("CIK"):
        grp = grp.sort_values("FILING_DATE")
        restates = grp[grp["AMENDMENTTYPE"].str.strip().str.upper() == "RESTATEMENT"]
        if not restates.empty:
            latest_acc = restates.iloc[-1]["ACCESSION_NUMBER"]
            result_parts.append(grp[grp["ACCESSION_NUMBER"] == latest_acc])
        else:
            result_parts.append(grp)

    if not result_parts:
        return pd.DataFrame(columns=full.columns)

    return pd.concat(result_parts, ignore_index=True)


# --- 분기별 집계 ---

INFO_COLS = [
    "ACCESSION_NUMBER", "CUSIP", "VALUE", "SSHPRNAMT",
    "SSHPRNAMTTYPE", "PUTCALL", "INVESTMENTDISCRETION",
    "VOTING_AUTH_SOLE", "VOTING_AUTH_SHARED", "VOTING_AUTH_NONE",
]


def aggregate_quarter(
    df: pd.DataFrame,
    year: int,
    quarter: int,
    prev_cusips: dict[str, set[str]],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, set[str]]]:
    """
    운용사×분기 집계와 CUSIP×분기 집계를 만든다.
    prev_cusips: 이전 분기의 {CIK: {CUSIP, ...}} - 회전율 계산용.
    반환: (manager_rows, cusip_rows, curr_cusips)
    """
    qstr = f"{year}Q{quarter}"

    # 숫자형 변환
    for col in ["VALUE", "SSHPRNAMT", "VOTING_AUTH_SOLE", "VOTING_AUTH_SHARED", "VOTING_AUTH_NONE"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["CUSIP"] = clean_cusip(df["CUSIP"])
    df = df.dropna(subset=["CUSIP", "VALUE"])

    # INVESTMENTDISCRETION='SOLE' 만 사용 (DFND/OTR는 수탁 은행 대리 보고로 과대계상 원인)
    df = df[df["INVESTMENTDISCRETION"].str.strip().str.upper() == "SOLE"].copy()

    # NaN 채움 후 groupby (dropna=False 회피 - 성능 저하 원인)
    df["PUTCALL"] = df["PUTCALL"].fillna("").str.strip()
    df["SSHPRNAMTTYPE"] = df["SSHPRNAMTTYPE"].fillna("").str.strip()

    # FILINGMANAGER_NAME: CIK별로 따로 추출 후 dedup 키에서 제외
    mgr_name_map = (
        df.groupby("CIK")["FILINGMANAGER_NAME"]
        .agg(lambda s: s.dropna().mode().iloc[0] if len(s.dropna()) else "")
        .to_dict()
    )

    # (CIK, CUSIP, PUTCALL, SSHPRNAMTTYPE) 단위 행 합산
    num_cols = ["VALUE", "SSHPRNAMT", "VOTING_AUTH_SOLE", "VOTING_AUTH_SHARED", "VOTING_AUTH_NONE"]
    df = df.groupby(["CIK", "CUSIP", "PUTCALL", "SSHPRNAMTTYPE"])[num_cols].sum().reset_index()

    is_long = df["PUTCALL"] == ""
    df_long = df[is_long]

    manager_rows = []
    curr_cusips: dict[str, set[str]] = {}

    for cik, grp in df.groupby("CIK"):
        grp_long = grp[grp["PUTCALL"] == ""]

        total_val = grp_long["VALUE"].sum()
        if total_val <= 0:
            continue

        n_cusip = grp_long["CUSIP"].nunique()
        cusips_now = set(grp_long["CUSIP"].dropna().unique())
        curr_cusips[cik] = cusips_now

        # HHI: 종목별 비중 제곱합
        by_cusip = grp_long.groupby("CUSIP")["VALUE"].sum()
        weights = by_cusip / total_val
        hhi = (weights ** 2).sum()

        # 옵션 비중
        opt_val = grp[~(grp["PUTCALL"].isna() | (grp["PUTCALL"].str.strip() == ""))]["VALUE"].sum()
        option_pct = opt_val / (total_val + opt_val) if (total_val + opt_val) > 0 else 0.0

        # 의결권 구조
        sole = grp_long["VOTING_AUTH_SOLE"].fillna(0).sum()
        shared = grp_long["VOTING_AUTH_SHARED"].fillna(0).sum()
        none_ = grp_long["VOTING_AUTH_NONE"].fillna(0).sum()
        total_votes = sole + shared + none_
        voting_sole_pct = sole / total_votes if total_votes > 0 else pd.NA

        # 회전율: (신규 + 청산) / 평균 보유 종목 수
        turnover = pd.NA
        if cik in prev_cusips:
            prev = prev_cusips[cik]
            new_ = len(cusips_now - prev)
            closed = len(prev - cusips_now)
            avg_n = (len(prev) + len(cusips_now)) / 2
            turnover = (new_ + closed) / avg_n if avg_n > 0 else 0.0

        name = mgr_name_map.get(cik, "")

        manager_rows.append({
            "CIK": cik,
            "FILINGMANAGER_NAME": name,
            "quarter": qstr,
            "total_value_usd": total_val,
            "n_cusip": n_cusip,
            "hhi": hhi,
            "option_pct": float(option_pct),
            "voting_sole_pct": voting_sole_pct,
            "turnover": turnover,
            "n_filings": 0,
        })

    # CUSIP×분기 집계 (herding 분석용)
    cusip_agg = (
        df_long.groupby("CUSIP")
        .agg(
            n_holders=("CIK", "nunique"),
            total_value_usd=("VALUE", "sum"),
            total_shares=("SSHPRNAMT", "sum"),
        )
        .reset_index()
    )
    cusip_agg["quarter"] = qstr

    return pd.DataFrame(manager_rows), cusip_agg, curr_cusips


# --- 메인 ---

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quarters", default="",
                    help="쉼표 구분 분기 목록 (예: 2019q1,2020q1). 기본: 전체 30개")
    ap.add_argument("--dry-run", action="store_true", help="다운로드 없이 목록만 출력")
    ap.add_argument("--keep-raw", action="store_true", help="원본 zip 보존 (기본: 집계 후 삭제)")
    args = ap.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROC_DIR.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept-Encoding": "gzip, deflate"})

    log("[collect] SEC 분기 목록 확인 중 ...")
    zip_map = find_sec_zips(session)

    if args.quarters:
        wanted: list[tuple[int, int]] = []
        for tok in args.quarters.split(","):
            tok = tok.strip().lower()
            m = re.match(r"(\d{4})q([1-4])", tok)
            if m:
                wanted.append((int(m.group(1)), int(m.group(2))))
            else:
                log(f"[warn] 형식 오류: {tok} (예: 2019q1)")
    else:
        wanted = TARGET_QUARTERS

    # 실제 필요한 파일 키 = 기준일보다 한 분기 뒤
    available = [(y, q) for (y, q) in wanted if filing_file_for_period(y, q) in zip_map]
    missing = [(y, q) for (y, q) in wanted if filing_file_for_period(y, q) not in zip_map]

    log(f"[collect] 대상 {len(wanted)}개, 파일 확인 {len(available)}개")
    for y, q in missing:
        fy, fq = filing_file_for_period(y, q)
        log(f"[warn] {y}Q{q} 파일({fy}q{fq}) SEC 목록에 없음 - 건너뜀")

    if args.dry_run:
        for y, q in available:
            fy, fq = filing_file_for_period(y, q)
            log(f"  {y}Q{q}  (파일: {fy}q{fq})  {zip_map[(fy,fq)]}")
        return 0

    all_mgr: list[pd.DataFrame] = []
    all_cusip: list[pd.DataFrame] = []
    prev_cusips: dict[str, set[str]] = {}

    for y, q in tqdm(available, desc="분기", unit="qtr"):
        period_label = f"{y}Q{q}"
        # 보유 기준일 (y, q) 데이터는 한 분기 뒤 파일에 담겨 있음
        fy, fq = filing_file_for_period(y, q)
        file_key = (fy, fq)
        if file_key not in zip_map:
            log(f"[{period_label}] 해당 파일({fy}q{fq}) SEC 목록에 없음 - 건너뜀")
            continue
        url = zip_map[file_key]
        dest = RAW_DIR / f"{fy}q{fq}_form13f.zip"

        try:
            log(f"[{period_label}] 파일 {fy}q{fq} 다운로드 ...")
            blob = download_zip(session, url, dest)

            with zipfile.ZipFile(io.BytesIO(blob)) as zf:
                sub = read_table(zf, "SUBMISSION")
                cov = read_table(zf, "COVERPAGE")
                info = read_table(zf, "INFOTABLE")

            if sub is None or cov is None or info is None:
                log(f"[{period_label}] 필수 테이블 누락 - 건너뜀")
                continue

            # 대상 기준일 행만 추출해 메모리 확보
            sub_parsed = parse_dates(sub["PERIODOFREPORT"])
            mm, dd = _QEND_MMDD[q]
            mask = (sub_parsed.dt.year == y) & (sub_parsed.dt.month == mm) & (sub_parsed.dt.day == dd)
            accs = set(sub.loc[mask, "ACCESSION_NUMBER"])
            if not accs:
                log(f"[{period_label}] PERIODOFREPORT={y}-{mm:02d}-{dd:02d} 인 제출 없음 - 건너뜀")
                continue
            info_q = info[info["ACCESSION_NUMBER"].isin(accs)]

            # 필요 컬럼만 유지
            info_q = info_q[[c for c in INFO_COLS if c in info_q.columns]].copy()

            # 단위 정규화
            info_q = normalize_value(info_q)

            # 수정보고서 접기
            folded = fold_amendments(sub, cov, info_q, y, q)

            if folded.empty:
                log(f"[{period_label}] 집계 대상 없음 - 건너뜀")
                continue

            log(f"[{period_label}] {len(folded):,}행 → 집계 중 ...")
            mgr_df, cusip_df, prev_cusips = aggregate_quarter(folded, y, q, prev_cusips)

            log(f"[{period_label}] 운용사 {len(mgr_df):,}개 / CUSIP {len(cusip_df):,}개")
            all_mgr.append(mgr_df)
            all_cusip.append(cusip_df)

        except Exception as e:
            log(f"[{period_label}] 실패: {e!r}")
            continue
        finally:
            # 동일 파일이 여러 분기에 쓰일 수 있으므로 루프 밖에서 정리
            pass

    if not args.keep_raw:
        for f in RAW_DIR.glob("*_form13f.zip"):
            f.unlink()

    if not all_mgr:
        log("[collect] 결과 없음. 종료.")
        return 1

    mgr_panel = pd.concat(all_mgr, ignore_index=True)
    cusip_panel = pd.concat(all_cusip, ignore_index=True)

    mgr_out = PROC_DIR / "manager_quarter.parquet"
    cusip_out = PROC_DIR / "cusip_quarter_agg.parquet"

    mgr_panel.to_parquet(mgr_out, index=False)
    cusip_panel.to_parquet(cusip_out, index=False)

    log(f"[done] manager_quarter: {len(mgr_panel):,}행 -> {mgr_out}")
    log(f"[done] cusip_quarter_agg: {len(cusip_panel):,}행 -> {cusip_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
