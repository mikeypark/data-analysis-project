# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "pyarrow>=15", "matplotlib>=3.8", "seaborn>=0.13"]
# ///
"""
2차 - EDA (탐색적 데이터 분석)

입력: data/processed/manager_quarter.parquet, cusip_quarter_agg.parquet
출력: 02_data-eda/figures/*.png, 02_data-eda/eda_summary.md

실행:
    uv run src/eda.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns

# Windows 한글 폰트
plt.rcParams["font.family"] = ["Malgun Gothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
OUT  = ROOT / "02_data-eda"
FIG  = OUT / "figures"

FIG.mkdir(parents=True, exist_ok=True)

LINES: list[str] = []

def say(line: str = "") -> None:
    LINES.append(line)

def log(msg: str) -> None:
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()

def savefig(name: str, fig: plt.Figure) -> str:
    path = FIG / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return f"figures/{name}"


# --- 데이터 로드 ---

log("데이터 로드 중 ...")
mq = pd.read_parquet(PROC / "manager_quarter.parquet")
cq = pd.read_parquet(PROC / "cusip_quarter_agg.parquet")

# 2023Q4 제외 (SEC 구조적 결측)
mq = mq[mq["quarter"] != "2023Q4"].copy()
cq = cq[cq["quarter"] != "2023Q4"].copy()

# 분기 정렬용 정수 키
def qkey(s: pd.Series) -> pd.Series:
    y = s.str[:4].astype(int)
    q = s.str[5].astype(int)
    return y * 10 + q

mq["_qk"] = qkey(mq["quarter"])
cq["_qk"] = qkey(cq["quarter"])
mq = mq.sort_values("_qk")
cq = cq.sort_values("_qk")
quarters = mq["quarter"].unique().tolist()
quarters.sort()

log(f"  manager_quarter: {len(mq):,}행, {mq['quarter'].nunique()}개 분기")
log(f"  cusip_quarter_agg: {len(cq):,}행")

# --- 수치형 변수 float 변환 ---
for col in ["total_value_usd", "n_cusip", "hhi", "option_pct", "voting_sole_pct", "turnover"]:
    mq[col] = pd.to_numeric(mq[col], errors="coerce")


# ===================================================
# 그림 1 - 분기별 운용사 수 추이
# ===================================================
log("그림 1: 운용사 수 추이 ...")
n_mgr = mq.groupby("quarter")["CIK"].count().reset_index()
n_mgr = n_mgr.sort_values("quarter")

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(range(len(n_mgr)), n_mgr["CIK"], marker="o", markersize=3, linewidth=1.5, color="#4C72B0")
ax.set_xticks(range(len(n_mgr)))
ax.set_xticklabels(n_mgr["quarter"], rotation=45, ha="right", fontsize=7)
ax.set_ylabel("운용사 수")
ax.set_title("분기별 13F 제출 운용사 수 (2019Q1-2026Q2, 2023Q4 제외)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax.grid(axis="y", alpha=0.3)
fig1_path = savefig("01_manager_count.png", fig)

say("# 2차 - EDA 요약 보고서")
say()
say("데이터: `data/processed/manager_quarter.parquet`, `cusip_quarter_agg.parquet`")
say("분석 기간: 2019Q1 ~ 2026Q2 (2023Q4 제외 - SEC 구조적 결측)")
say()
say("---")
say()
say("## 1. 분기별 운용사 수 추이")
say()
say(f"![]({fig1_path})")
say()
say(f"- 전체 분기 평균: {n_mgr['CIK'].mean():,.0f}개")
say(f"- 최소 {n_mgr['CIK'].min():,}개 ({n_mgr.loc[n_mgr['CIK'].idxmin(), 'quarter']})")
say(f"- 최대 {n_mgr['CIK'].max():,}개 ({n_mgr.loc[n_mgr['CIK'].idxmax(), 'quarter']})")
say(f"- 2019Q1 대비 2026Q2: {n_mgr.iloc[-1]['CIK'] / n_mgr.iloc[0]['CIK']:.1f}배 증가")
say()


# ===================================================
# 그림 2 - 핵심 변수 분포 (최신 분기)
# ===================================================
log("그림 2: 핵심 변수 분포 ...")
latest_q = quarters[-1]
latest = mq[mq["quarter"] == latest_q].copy()

FEAT_META = [
    ("n_cusip",         "보유 종목 수",           None,   None),
    ("hhi",             "집중도 (HHI)",           None,   None),
    ("option_pct",      "옵션 비중",               0,      1),
    ("voting_sole_pct", "단독 의결권 비중",         0,      1),
]

fig, axes = plt.subplots(2, 2, figsize=(10, 7))
axes = axes.flatten()

for i, (col, label, vmin, vmax) in enumerate(FEAT_META):
    ax = axes[i]
    data = latest[col].dropna()
    if vmin is not None:
        data = data[(data >= vmin) & (data <= vmax)]
    ax.hist(data, bins=60, color="#4C72B0", alpha=0.8, edgecolor="none")
    ax.set_title(label, fontsize=10)
    ax.set_xlabel(col)
    ax.set_ylabel("운용사 수")
    ax.grid(axis="y", alpha=0.3)
    med = data.median()
    ax.axvline(med, color="red", linewidth=1, linestyle="--", label=f"중앙값 {med:.3g}")
    ax.legend(fontsize=8)

fig.suptitle(f"핵심 변수 분포 ({latest_q})", fontsize=12, y=1.01)
fig.tight_layout()
fig2_path = savefig("02_feature_dist.png", fig)

say("## 2. 핵심 변수 분포 (최신 분기: " + latest_q + ")")
say()
say(f"![]({fig2_path})")
say()

feat_stats = []
for col, label, vmin, vmax in FEAT_META:
    data = latest[col].dropna()
    if vmin is not None:
        data = data[(data >= vmin) & (data <= vmax)]
    feat_stats.append((label, data.median(), data.mean(), data.std(),
                       (data == 0).mean() * 100 if vmin == 0 else float("nan")))

say("| 변수 | 중앙값 | 평균 | 표준편차 | 0값 비율 |")
say("|---|---:|---:|---:|---:|")
for label, med, mean, std, zero_pct in feat_stats:
    zp = f"{zero_pct:.1f}%" if not pd.isna(zero_pct) else "-"
    say(f"| {label} | {med:.3g} | {mean:.3g} | {std:.3g} | {zp} |")
say()


# ===================================================
# 그림 3 - 중앙값 시계열 (HHI, 종목 수, 회전율)
# ===================================================
log("그림 3: 시계열 중앙값 ...")

ts_cols = [
    ("n_cusip",    "보유 종목 수 (중앙값)",  "#4C72B0"),
    ("hhi",        "HHI 중앙값",            "#DD8452"),
    ("turnover",   "회전율 중앙값",          "#55A868"),
]

fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
ts = mq.groupby("quarter")[["n_cusip","hhi","turnover"]].median().reset_index().sort_values("quarter")

for ax, (col, label, color) in zip(axes, ts_cols):
    ax.plot(range(len(ts)), ts[col], marker="o", markersize=3, linewidth=1.5, color=color)
    ax.set_ylabel(label)
    ax.grid(axis="y", alpha=0.3)

axes[-1].set_xticks(range(len(ts)))
axes[-1].set_xticklabels(ts["quarter"], rotation=45, ha="right", fontsize=7)
fig.suptitle("분기별 운용 특성 중앙값 추이", fontsize=12)
fig.tight_layout()
fig3_path = savefig("03_timeseries_median.png", fig)

say("## 3. 분기별 운용 특성 추이")
say()
say(f"![]({fig3_path})")
say()
say("- 회전율은 연속 2분기 이상 데이터가 있는 운용사에서만 계산됨 (첫 분기 제외).")
say()


# ===================================================
# 그림 4 - VALUE 단위 전환 검증 (2022Q3 vs 2023Q1)
# ===================================================
log("그림 4: VALUE 단위 전환 확인 ...")

border_qs = ["2022Q3", "2022Q4", "2023Q1", "2023Q2"]
border = mq[mq["quarter"].isin(border_qs)].copy()
border["avg_value_per_cusip"] = border["total_value_usd"] / border["n_cusip"].replace(0, pd.NA)

fig, ax = plt.subplots(figsize=(7, 4))
for q in border_qs:
    d = border.loc[border["quarter"] == q, "avg_value_per_cusip"].dropna()
    d = d[(d > 0) & (d < d.quantile(0.99))]
    ax.boxplot(d, positions=[border_qs.index(q)], widths=0.5,
               medianprops={"color": "red"}, showfliers=False)
ax.set_xticks(range(len(border_qs)))
ax.set_xticklabels(border_qs)
ax.set_ylabel("운용사당 CUSIP별 평균 VALUE (USD)")
ax.set_title("단위 전환 전후 비교 (2023년 1월 기준)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax.grid(axis="y", alpha=0.3)
fig4_path = savefig("04_value_unit_check.png", fig)

say("## 4. VALUE 단위 전환 검증")
say()
say(f"![]({fig4_path})")
say()
med_vals = border.groupby("quarter")["avg_value_per_cusip"].median()
say("| 분기 | 중앙 VALUE/CUSIP (USD) |")
say("|---|---:|")
for q in border_qs:
    if q in med_vals.index:
        say(f"| {q} | ${med_vals[q]:,.0f} |")
say()
say("- 2023년 1월 3일 단위 전환(천달러→달러) 후에도 중앙값이 연속적이면 정규화 성공.")
say()


# ===================================================
# 그림 5 - 가장 많이 보유된 CUSIP Top 20 (최신 분기)
# ===================================================
log("그림 5: 최다 보유 CUSIP ...")

top_cusip = (
    cq[cq["quarter"] == latest_q]
    .nlargest(20, "n_holders")
    [["CUSIP", "n_holders", "total_value_usd"]]
    .reset_index(drop=True)
)

fig, ax = plt.subplots(figsize=(9, 6))
bars = ax.barh(range(len(top_cusip)), top_cusip["n_holders"], color="#4C72B0", alpha=0.85)
ax.set_yticks(range(len(top_cusip)))
ax.set_yticklabels(top_cusip["CUSIP"], fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("보유 운용사 수")
ax.set_title(f"최다 보유 CUSIP Top 20 ({latest_q})")
ax.grid(axis="x", alpha=0.3)
fig5_path = savefig("05_top_cusip_holders.png", fig)

say("## 5. 최다 보유 CUSIP (최신 분기)")
say()
say(f"![]({fig5_path})")
say()
say(f"| 순위 | CUSIP | 보유 운용사 수 | 총 VALUE (억 USD) |")
say("|---:|---|---:|---:|")
for i, row in top_cusip.iterrows():
    say(f"| {i+1} | {row['CUSIP']} | {row['n_holders']:,} | {row['total_value_usd']/1e8:,.1f} |")
say()


# ===================================================
# 그림 6 - 전체 운용 자산(AUM) 추이
# ===================================================
log("그림 6: AUM 추이 ...")

aum_ts = mq.groupby("quarter")["total_value_usd"].sum().reset_index().sort_values("quarter")

fig, ax = plt.subplots(figsize=(10, 4))
ax.fill_between(range(len(aum_ts)), aum_ts["total_value_usd"] / 1e12,
                alpha=0.3, color="#4C72B0")
ax.plot(range(len(aum_ts)), aum_ts["total_value_usd"] / 1e12,
        color="#4C72B0", linewidth=1.5)
ax.set_xticks(range(len(aum_ts)))
ax.set_xticklabels(aum_ts["quarter"], rotation=45, ha="right", fontsize=7)
ax.set_ylabel("총 보유 자산 (조 USD)")
ax.set_title("전체 기관투자자 합산 보유 자산 추이 (13F 보고 기준)")
ax.grid(axis="y", alpha=0.3)
fig6_path = savefig("06_total_aum.png", fig)

say("## 6. 전체 보유 자산 추이")
say()
say(f"![]({fig6_path})")
say()
say(f"- 2019Q1: ${aum_ts.iloc[0]['total_value_usd']/1e12:.1f}조 USD")
say(f"- 2026Q2: ${aum_ts.iloc[-1]['total_value_usd']/1e12:.1f}조 USD")
say()

# ===================================================
# 상관 행렬
# ===================================================
log("상관 행렬 계산 ...")

corr_cols = ["n_cusip", "hhi", "option_pct", "voting_sole_pct", "turnover"]
corr_labels = ["종목 수", "HHI", "옵션 비중", "의결권(단독)", "회전율"]
corr = mq[corr_cols].corr()

fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
            xticklabels=corr_labels, yticklabels=corr_labels, ax=ax,
            square=True, linewidths=0.5)
ax.set_title("핵심 변수 상관 행렬 (전 분기 합산)")
fig.tight_layout()
fig7_path = savefig("07_correlation.png", fig)

say("## 7. 변수 간 상관 행렬")
say()
say(f"![]({fig7_path})")
say()
say("- HHI와 종목 수 사이의 강한 음의 상관은 당연한 결과 (종목이 많을수록 분산됨).")
say()

# ===================================================
# 이상값 점검
# ===================================================
say("## 8. 이상값 점검")
say()

latest_full = mq[mq["quarter"] == latest_q]
say(f"기준 분기: {latest_q} (n={len(latest_full):,})")
say()
say("| 변수 | 1% | 25% | 중앙값 | 75% | 99% |")
say("|---|---:|---:|---:|---:|---:|")
for col, label, *_ in FEAT_META:
    d = latest_full[col].dropna()
    qs = d.quantile([0.01, 0.25, 0.5, 0.75, 0.99])
    say(f"| {label} | {qs[0.01]:.3g} | {qs[0.25]:.3g} | {qs[0.5]:.3g} | {qs[0.75]:.3g} | {qs[0.99]:.3g} |")
say()

# ===================================================
# 데이터 한계 메모
# ===================================================
say("## 9. 데이터 한계 및 주의 사항")
say()
say("- 2023Q4 제외: SEC가 2024년 1~2월 제출분 파일을 공개하지 않아 해당 분기는 209개 기관만 잡힘.")
say("- 회전율은 분기간 비교이므로 분기 중 진입-청산은 미반영 (과소 추정).")
say("- VALUE 단위 정규화는 운용사별 주당 단가 중앙값으로 자동 판별. 극소수 이상 제출 건은 오분류 가능.")
say("- CUSIP 기준 종목 식별이라 합병-티커 변경 시 동일 종목이 두 CUSIP으로 잡힐 수 있음.")
say()

# ===================================================
# 저장
# ===================================================
report_path = OUT / "eda_summary.md"
report_path.write_text("\n".join(LINES) + "\n", encoding="utf-8")
log(f"\n[done] 보고서 -> {report_path}")
log(f"[done] 그림 -> {FIG}")
