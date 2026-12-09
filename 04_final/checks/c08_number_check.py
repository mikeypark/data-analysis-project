"""
숫자 대조표 만들기. 보고서에 적은 숫자를 결과 파일(data/processed)에서 다시 꺼내 같은 자리로 맞춘 뒤,
그 표기가 04_final/final_report.md 와 제출본 원고(03_final_report.md)에 실제로 있는지 확인해 number_check.md로 저장한다.

    python 04_final/checks/c08_number_check.py --data <data 폴더> --submitted <03_final_report.md> --out 04_final/checks/number_check.md
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--submitted", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    proc = Path(a.data) / "processed"
    J = {n: json.loads((proc / f"{n}.json").read_text(encoding="utf-8"))
         for n in ["data_checks", "extra_checks", "q1_results", "q2_results", "q3_results", "model_results"]}
    run = json.loads((proc / "validation" / "run_info.json").read_text(encoding="utf-8"))
    dc, q1, q2, q3, mo, ex = (J[k] for k in ["data_checks", "q1_results", "q2_results", "q3_results", "model_results", "extra_checks"])
    ty = pd.read_parquet(proc / "manager_types.parquet").groupby("cluster").size()
    prof = {p["cluster"]: p for p in q1["profile"]}
    rt = {x["regime"]: x for x in q3["regime_table"]}
    res = mo["results"]
    t2 = q2["table_all"]
    lag = dc["lag"]

    def f3(x):
        return f"{x:.3f}"

    rows = []  # (구분, 항목, 원천, 원천 값, 보고서 표기)

    def add(g, item, src, val, text):
        rows.append((g, item, src, val, text))

    add("자료", "파일 수", "validation/run_info.json n_files", run["n_files"], "31개")
    add("자료", "압축 용량", "run_info.json total_zip_mb", f"{run['total_zip_mb']:.1f}", "2,028MB")
    add("자료", "INFOTABLE 행", "run_info.json total_info_rows", f"{run['total_info_rows']:,}", "85,633,141")
    add("자료", "제출 건", "data_checks.json n_filings", f"{dc['n_filings']:,}", "216,944")
    add("자료", "기관-분기", "data_checks.json n_manager_quarters", f"{dc['n_manager_quarters']:,}", "205,174")
    add("자료", "기관 수", "data_checks.json n_managers", f"{dc['n_managers']:,}", "11,754")
    add("처리", "정정 보고서", "data_checks.json n_amend_filings", f"{dc['n_amend_filings']:,}", "8,821")
    add("처리", "정정이 있는 기관-분기 비율", "data_checks.json share_with_amend", f"{dc['share_with_amend']:.1%}", "3.6%")
    add("처리", "추가 정정을 교체로 처리", "data_checks.json n_relabeled", f"{dc['n_relabeled']:,}", "739")
    add("처리", "단위 2단계 보정", "data_checks.json unit_step2.n_fixed", f"{dc['unit_step2']['n_fixed']:,}", "942")
    add("처리", "분할 보정", "data_checks.json n_splits_detected", f"{dc['n_splits_detected']:,}", "2,578")
    add("처리", "알려진 분할 찾음", "data_checks.json known_splits", f"{sum(s['found'] for s in dc['known_splits'])}/{len(dc['known_splits'])}", "10건")
    add("처리", "공시 지연 중앙값", "data_checks.json lag.median", f"{lag['median']:.0f}일", "40일")
    add("처리", "45일 넘긴 비율", "data_checks.json lag.share_gt45", f"{lag['share_gt45']:.1%}", "11.4%")
    add("처리", "이중 신고 비율", "extra_checks.json dup_share_mean", f"{ex['dup_share_mean']:.1%}", "0.1%")
    add("처리", "처음 결과 2022Q3 총액", "data_checks.json aum_T.2022Q3.old", f"{dc['aum_T']['2022Q3']['old']:.0f}조", "162조")
    add("처리", "처음 결과 2022Q4 총액", "data_checks.json aum_T.2022Q4.old", f"{dc['aum_T']['2022Q4']['old']:.0f}조", "17조")
    add("처리", "2023Q4 기관 수 (처음)", "data_checks.json old_managers_per_quarter.2023Q4", f"{dc['old_managers_per_quarter']['2023Q4']:,}", "193곳")
    add("처리", "2023Q4 기관 수 (고침)", "data_checks.json managers_per_quarter.2023Q4", f"{dc['managers_per_quarter']['2023Q4']:,}", "7,452곳")
    add("Q1", "분석 기관", "q1_results.json n_managers", f"{q1['n_managers']:,}", "8,483곳")
    for c, name in q1["names"].items():
        c = int(c)
        add("Q1", f"{name} 기관 수", "manager_types.parquet", f"{ty[c]:,}", f"{ty[c]:,}")
        add("Q1", f"{name} 종목 수 중앙값", "q1_results.json profile.n_cusip_median", f"{prof[c]['n_cusip_median']:.0f}", f"| {prof[c]['n_cusip_median']:.0f} |")
        add("Q1", f"{name} 규모 중앙값", "q1_results.json profile.size_usd", f"{prof[c]['size_usd'] / 1e8:.1f}억 달러", f"{prof[c]['size_usd'] / 1e8:.1f}억 달러")
    add("Q1", "옵션형 옵션 비중", "q1_results.json profile[3].opt_sqrt 제곱", f"{prof[3]['opt_sqrt'] ** 2:.0%}", "41%")
    add("Q1", "초기값 20번 일치도", "q1_results.json stability.seed_ari_mean", f"{q1['stability']['seed_ari_mean']:.2f}", "0.99")
    add("Q1", "반으로 나누기 일치도", "q1_results.json stability.half_ari_mean", f"{q1['stability']['half_ari_mean']:.2f}", "0.96")
    add("Q1", "시간 검증 같은 유형 비율", "q1_results.json time.stay_share", f"{q1['time']['stay_share']:.0%}", "82%")
    add("Q1", "두 기간 모두 보고", "q1_results.json time.n_common", f"{q1['time']['n_common']:,}", "5,137곳")
    add("Q1", "5개 변수 일치도", "q1_results.json robust.five_vars_ari", f"{q1['robust']['five_vars_ari']:.2f}", "0.19")
    add("Q1", "알려진 기관", "q1_results.json known", f"{len(q1['known'])}", "16곳")
    lab = {"turnover_val": "보유 변경 규모", "new_rate": "신규 등장 비율", "exit_rate": "소멸 비율", "retention4": "4분기 지속 비율"}
    for k, l in lab.items():
        vals = " | ".join(f3(t2[k][c]["median"]) for c in "0123")
        add("Q2", l, f"q2_results.json table_all.{k}", vals, f"| {vals} |")
    tv = [t2["turnover_val"][c]["median"] for c in "0123"]
    add("Q2", "옵션형 배수", "q2_results.json 계산", f"{tv[3] / max(tv[:3]):.1f}~{tv[3] / min(tv[:3]):.1f}배", "약 6배")
    add("Q2", "고집중형 보유 변경 사실상 0", "extra_checks.json zero_turnover_by_type[1].zero", f"{ex['zero_turnover_by_type'][1]['zero']:.0%}", "28%")
    for g in ["코로나 이전", "코로나", "회복기", "금리 인상기", "AI 시기"]:
        x = rt[g]
        vals = f"{x['n_q']} | {x['H']:.2f} | {x['H_buy']:.2f} | {x['H_sell']:.2f}"
        add("Q3", g, "q3_results.json regime_table", vals, f"| {vals} |")
    top = max(q3["series"], key=lambda x: x["H"])
    add("Q3", "최고 분기", "q3_results.json series", f"{top['quarter']} ({top['H']:.2f})", ("2021Q1(9.47)", "2021년 1분기"))
    add("Q3", "정의 수", "q3_results.json variants", f"{len(q3['variants'])}가지", "18가지")
    names = [("기준선", "직전 행동 반복"), ("다른 기관 정보 없음", "GBM (동료 신호 없음)"),
             ("15일", "GBM + 동료 신호 d15"), ("30일", "GBM + 동료 신호 d30"),
             ("45일", "GBM + 동료 신호 d45"), ("모두 안다고 가정", "GBM + 동료 신호 naive")]
    for l, k in names:
        add("모델", f"AUC {l}", f"model_results.json results", f3(res[k]["auc"]), f"| {f3(res[k]['auc'])} |")
    gap = mo["auc_gap_naive_minus"]
    add("모델", "부풀려지는 폭", "model_results.json auc_gap_naive_minus", f"{gap['d45']['mean']:.3f}~{gap['d15']['mean']:.3f}", "0.001~0.004")
    p = mo["permuted_test_auc"]
    add("모델", "정답 섞기 AUC", "model_results.json permuted_test_auc", f"{min(p):.3f}~{max(p):.3f}", "0.499~0.501")
    add("모델", "학습 건수", "model_results.json n_train", f"{mo['n_train']:,}", "801,750")
    add("모델", "검증 건수", "model_results.json n_test", f"{mo['n_test']:,}", "779,155")

    final = (HERE.parent / "final_report.md").read_text(encoding="utf-8")
    sub = Path(a.submitted).read_text(encoding="utf-8") + (HERE.parent / "appendix_B_details.md").read_text(encoding="utf-8") \
        + (HERE.parent / "appendix_A_data_validation.md").read_text(encoding="utf-8")
    out = [
        "# 숫자 대조표",
        "",
        f"만든 시각: {datetime.now():%Y-%m-%d %H:%M}. 만든 스크립트: [c08_number_check.py](c08_number_check.py).",
        "",
        "'원천 값'은 결과 파일에서 다시 꺼내 보고서와 같은 자리로 맞춘 값이다. 'GitHub 문서'와 '제출본'은 '보고서 표기'가 "
        "04_final/final_report.md 와 제출본 원고(03_final_report.md, 별첨 A, B 포함)에 그대로 있는지를 문자열로 찾은 결과다. "
        "제출본에 '없음'인 행은 아래 설명을 참고한다.",
        "",
        "| 구분 | 항목 | 원천 | 원천 값 | 보고서 표기 | GitHub 문서 | 제출본 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    miss = 0
    for g, item, src, val, text in rows:
        tf, ts = text if isinstance(text, tuple) else (text, text)
        inf, ins = tf in final, ts in sub
        miss += (not inf) + (not ins)
        shown = tf.strip("| ").replace("|", "/") + ("" if tf == ts else f" (제출본: {ts})")
        out.append(f"| {g} | {item} | `{src}` | {str(val).replace(' | ', ' / ')} | {shown} | {'있음' if inf else '없음'} | {'있음' if ins else '없음'} |")
    out += ["", f"항목 {len(rows)}개, 찾지 못한 칸 {miss}개.", ""]

    # 확인 실행에서 새로 출력한 값: 제출본에는 없고 이 문서에만 있는 값. 실행 로그에 그대로 있는지 확인한다.
    logs = HERE / "logs"
    new = [("213,739", "02_unit_check_run"), ("0.79%", "02_unit_check_run"), ("259곳", "02_unit_check_run"), ("504", "02_unit_check_run"),
           ("436", "02_unit_check_run"), ("89건", "04_unit_total_run"), ("1,508건", "04_unit_total_run"),
           ("162.14", "04_unit_total_run"), ("17.06", "04_unit_total_run"), ("35.12", "04_unit_total_run"),
           ("37.49", "04_unit_total_run"), ("4.0~5.4배", "04_unit_total_run"), ("12,985", "06_fmr_amend_run"),
           ("12,986", "06_fmr_amend_run"), ("1,093.2", "06_fmr_amend_run"), ("2,186.4", "06_fmr_amend_run"),
           ("100.0%", "06_fmr_amend_run"), ("1,090.6", "06_fmr_amend_run"), ("7,021", "07_filename_overlap_run"),
           ("7,428", "07_filename_overlap_run"), ("5.7~7.0배", "12_q2_saved"), ("9.47", "14_q3_saved"),
           ("9/9", "14_q3_saved"), ("0.0039", "16_model_saved")]
    out += ["## 확인 실행에서 새로 적은 값", "",
            "아래 값은 제출본에는 없고, 이 문서에 실행 화면과 함께 새로 적은 값이다. 실행 로그(`checks/logs/*.txt`)에 그대로 있는지 확인했다.", "",
            "| 값 | 실행 로그 | 로그에 있음 | GitHub 문서에 있음 |", "| --- | --- | --- | --- |"]
    bad = 0
    for v, lg in new:
        lt = (logs / f"{lg}.txt").read_text(encoding="utf-8") if (logs / f"{lg}.txt").exists() else ""
        ok1 = v.replace("곳", "").replace("건", "") in lt
        ok2 = v in final
        bad += (not ok1) + (not ok2)
        out.append(f"| {v} | [{lg}.txt](logs/{lg}.txt) | {'있음' if ok1 else '없음'} | {'있음' if ok2 else '없음'} |")
    out += ["", f"값 {len(new)}개, 찾지 못한 칸 {bad}개."]
    miss += bad
    Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"항목 {len(rows)}개, 찾지 못한 칸 {miss}개 -> {a.out}")
    for g, item, src, val, text in rows:
        tf, ts = text if isinstance(text, tuple) else (text, text)
        if tf not in final or ts not in sub:
            print(f"  [{g}] {item}: '{tf}' GitHub={'O' if tf in final else 'X'} 제출본={'O' if ts in sub else 'X'}")


if __name__ == "__main__":
    main()
