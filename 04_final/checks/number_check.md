# 숫자 대조표

만든 시각: 2026-12-07 00:26. 만든 스크립트: [c08_number_check.py](c08_number_check.py).

'원천 값'은 결과 파일에서 다시 꺼내 보고서와 같은 자리로 맞춘 값이다. 'GitHub 문서'와 '제출본'은 '보고서 표기'가 04_final/final_report.md 와 제출본 원고(03_final_report.md, 별첨 A, B 포함)에 그대로 있는지를 문자열로 찾은 결과다. 제출본에 '없음'인 행은 아래 설명을 참고한다.

| 구분 | 항목 | 원천 | 원천 값 | 보고서 표기 | GitHub 문서 | 제출본 |
| --- | --- | --- | --- | --- | --- | --- |
| 자료 | 파일 수 | `validation/run_info.json n_files` | 31 | 31개 | 있음 | 있음 |
| 자료 | 압축 용량 | `run_info.json total_zip_mb` | 2027.8 | 2,028MB | 있음 | 있음 |
| 자료 | INFOTABLE 행 | `run_info.json total_info_rows` | 85,633,141 | 85,633,141 | 있음 | 있음 |
| 자료 | 제출 건 | `data_checks.json n_filings` | 216,944 | 216,944 | 있음 | 있음 |
| 자료 | 기관-분기 | `data_checks.json n_manager_quarters` | 205,174 | 205,174 | 있음 | 있음 |
| 자료 | 기관 수 | `data_checks.json n_managers` | 11,754 | 11,754 | 있음 | 있음 |
| 처리 | 정정 보고서 | `data_checks.json n_amend_filings` | 8,821 | 8,821 | 있음 | 있음 |
| 처리 | 정정이 있는 기관-분기 비율 | `data_checks.json share_with_amend` | 3.6% | 3.6% | 있음 | 있음 |
| 처리 | 추가 정정을 교체로 처리 | `data_checks.json n_relabeled` | 739 | 739 | 있음 | 있음 |
| 처리 | 단위 2단계 보정 | `data_checks.json unit_step2.n_fixed` | 942 | 942 | 있음 | 있음 |
| 처리 | 분할 보정 | `data_checks.json n_splits_detected` | 2,578 | 2,578 | 있음 | 있음 |
| 처리 | 알려진 분할 찾음 | `data_checks.json known_splits` | 10/10 | 10건 | 있음 | 있음 |
| 처리 | 공시 지연 중앙값 | `data_checks.json lag.median` | 40일 | 40일 | 있음 | 있음 |
| 처리 | 45일 넘긴 비율 | `data_checks.json lag.share_gt45` | 11.4% | 11.4% | 있음 | 있음 |
| 처리 | 이중 신고 비율 | `extra_checks.json dup_share_mean` | 0.1% | 0.1% | 있음 | 있음 |
| 처리 | 처음 결과 2022Q3 총액 | `data_checks.json aum_T.2022Q3.old` | 162조 | 162조 | 있음 | 있음 |
| 처리 | 처음 결과 2022Q4 총액 | `data_checks.json aum_T.2022Q4.old` | 17조 | 17조 | 있음 | 있음 |
| 처리 | 2023Q4 기관 수 (처음) | `data_checks.json old_managers_per_quarter.2023Q4` | 193 | 193곳 | 있음 | 있음 |
| 처리 | 2023Q4 기관 수 (고침) | `data_checks.json managers_per_quarter.2023Q4` | 7,452 | 7,452곳 | 있음 | 있음 |
| Q1 | 분석 기관 | `q1_results.json n_managers` | 8,483 | 8,483곳 | 있음 | 있음 |
| Q1 | 중간 종목 수형 기관 수 | `manager_types.parquet` | 4,573 | 4,573 | 있음 | 있음 |
| Q1 | 중간 종목 수형 종목 수 중앙값 | `q1_results.json profile.n_cusip_median` | 101 | 101 | 있음 | 있음 |
| Q1 | 중간 종목 수형 규모 중앙값 | `q1_results.json profile.size_usd` | 2.8억 달러 | 2.8억 달러 | 있음 | 있음 |
| Q1 | 소수 종목 고집중형 기관 수 | `manager_types.parquet` | 2,007 | 2,007 | 있음 | 있음 |
| Q1 | 소수 종목 고집중형 종목 수 중앙값 | `q1_results.json profile.n_cusip_median` | 12 | 12 | 있음 | 있음 |
| Q1 | 소수 종목 고집중형 규모 중앙값 | `q1_results.json profile.size_usd` | 2.1억 달러 | 2.1억 달러 | 있음 | 있음 |
| Q1 | 다종목 분산형 기관 수 | `manager_types.parquet` | 1,564 | 1,564 | 있음 | 있음 |
| Q1 | 다종목 분산형 종목 수 중앙값 | `q1_results.json profile.n_cusip_median` | 470 | 470 | 있음 | 있음 |
| Q1 | 다종목 분산형 규모 중앙값 | `q1_results.json profile.size_usd` | 10.4억 달러 | 10.4억 달러 | 있음 | 있음 |
| Q1 | 옵션 비중 높은형 기관 수 | `manager_types.parquet` | 339 | 339 | 있음 | 있음 |
| Q1 | 옵션 비중 높은형 종목 수 중앙값 | `q1_results.json profile.n_cusip_median` | 53 | 53 | 있음 | 있음 |
| Q1 | 옵션 비중 높은형 규모 중앙값 | `q1_results.json profile.size_usd` | 2.9억 달러 | 2.9억 달러 | 있음 | 있음 |
| Q1 | 옵션형 옵션 비중 | `q1_results.json profile[3].opt_sqrt 제곱` | 41% | 41% | 있음 | 있음 |
| Q1 | 초기값 20번 일치도 | `q1_results.json stability.seed_ari_mean` | 0.99 | 0.99 | 있음 | 있음 |
| Q1 | 반으로 나누기 일치도 | `q1_results.json stability.half_ari_mean` | 0.96 | 0.96 | 있음 | 있음 |
| Q1 | 시간 검증 같은 유형 비율 | `q1_results.json time.stay_share` | 82% | 82% | 있음 | 있음 |
| Q1 | 두 기간 모두 보고 | `q1_results.json time.n_common` | 5,137 | 5,137곳 | 있음 | 있음 |
| Q1 | 5개 변수 일치도 | `q1_results.json robust.five_vars_ari` | 0.19 | 0.19 | 있음 | 있음 |
| Q1 | 알려진 기관 | `q1_results.json known` | 16 | 16곳 | 있음 | 있음 |
| Q2 | 보유 변경 규모 | `q2_results.json table_all.turnover_val` | 0.046 / 0.038 / 0.041 / 0.264 | 0.046 / 0.038 / 0.041 / 0.264 | 있음 | 있음 |
| Q2 | 신규 등장 비율 | `q2_results.json table_all.new_rate` | 0.081 / 0.071 / 0.085 / 0.329 | 0.081 / 0.071 / 0.085 / 0.329 | 있음 | 있음 |
| Q2 | 소멸 비율 | `q2_results.json table_all.exit_rate` | 0.063 / 0.074 / 0.066 / 0.323 | 0.063 / 0.074 / 0.066 / 0.323 | 있음 | 있음 |
| Q2 | 4분기 지속 비율 | `q2_results.json table_all.retention4` | 0.820 / 0.667 / 0.831 / 0.400 | 0.820 / 0.667 / 0.831 / 0.400 | 있음 | 있음 |
| Q2 | 옵션형 배수 | `q2_results.json 계산` | 5.7~7.0배 | 약 6배 | 있음 | 있음 |
| Q2 | 고집중형 보유 변경 사실상 0 | `extra_checks.json zero_turnover_by_type[1].zero` | 28% | 28% | 있음 | 있음 |
| Q3 | 코로나 이전 | `q3_results.json regime_table` | 3 / 5.35 / 5.95 / 4.82 | 3 / 5.35 / 5.95 / 4.82 | 있음 | 있음 |
| Q3 | 코로나 | `q3_results.json regime_table` | 2 / 6.07 / 6.92 / 5.38 | 2 / 6.07 / 6.92 / 5.38 | 있음 | 있음 |
| Q3 | 회복기 | `q3_results.json regime_table` | 6 / 8.13 / 9.86 / 6.79 | 6 / 8.13 / 9.86 / 6.79 | 있음 | 있음 |
| Q3 | 금리 인상기 | `q3_results.json regime_table` | 4 / 5.94 / 6.25 / 5.67 | 4 / 5.94 / 6.25 / 5.67 | 있음 | 있음 |
| Q3 | AI 시기 | `q3_results.json regime_table` | 14 / 6.14 / 6.48 / 5.83 | 14 / 6.14 / 6.48 / 5.83 | 있음 | 있음 |
| Q3 | 최고 분기 | `q3_results.json series` | 2021Q1 (9.47) | 2021Q1(9.47) (제출본: 2021년 1분기) | 있음 | 있음 |
| Q3 | 정의 수 | `q3_results.json variants` | 18가지 | 18가지 | 있음 | 있음 |
| 모델 | AUC 기준선 | `model_results.json results` | 0.588 | 0.588 | 있음 | 있음 |
| 모델 | AUC 다른 기관 정보 없음 | `model_results.json results` | 0.693 | 0.693 | 있음 | 있음 |
| 모델 | AUC 15일 | `model_results.json results` | 0.693 | 0.693 | 있음 | 있음 |
| 모델 | AUC 30일 | `model_results.json results` | 0.695 | 0.695 | 있음 | 있음 |
| 모델 | AUC 45일 | `model_results.json results` | 0.696 | 0.696 | 있음 | 있음 |
| 모델 | AUC 모두 안다고 가정 | `model_results.json results` | 0.697 | 0.697 | 있음 | 있음 |
| 모델 | 부풀려지는 폭 | `model_results.json auc_gap_naive_minus` | 0.001~0.004 | 0.001~0.004 | 있음 | 있음 |
| 모델 | 정답 섞기 AUC | `model_results.json permuted_test_auc` | 0.499~0.501 | 0.499~0.501 | 있음 | 있음 |
| 모델 | 학습 건수 | `model_results.json n_train` | 801,750 | 801,750 | 있음 | 있음 |
| 모델 | 검증 건수 | `model_results.json n_test` | 779,155 | 779,155 | 있음 | 있음 |

항목 62개, 찾지 못한 칸 0개.

## 확인 실행에서 새로 적은 값

아래 값은 제출본에는 없고, 이 문서에 실행 화면과 함께 새로 적은 값이다. 실행 로그(`checks/logs/*.txt`)에 그대로 있는지 확인했다.

| 값 | 실행 로그 | 로그에 있음 | GitHub 문서에 있음 |
| --- | --- | --- | --- |
| 213,739 | [02_unit_check_run.txt](logs/02_unit_check_run.txt) | 있음 | 있음 |
| 0.79% | [02_unit_check_run.txt](logs/02_unit_check_run.txt) | 있음 | 있음 |
| 259곳 | [02_unit_check_run.txt](logs/02_unit_check_run.txt) | 있음 | 있음 |
| 504 | [02_unit_check_run.txt](logs/02_unit_check_run.txt) | 있음 | 있음 |
| 436 | [02_unit_check_run.txt](logs/02_unit_check_run.txt) | 있음 | 있음 |
| 89건 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 1,508건 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 162.14 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 17.06 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 35.12 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 37.49 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 4.0~5.4배 | [04_unit_total_run.txt](logs/04_unit_total_run.txt) | 있음 | 있음 |
| 12,985 | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 12,986 | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 1,093.2 | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 2,186.4 | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 100.0% | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 1,090.6 | [06_fmr_amend_run.txt](logs/06_fmr_amend_run.txt) | 있음 | 있음 |
| 7,021 | [07_filename_overlap_run.txt](logs/07_filename_overlap_run.txt) | 있음 | 있음 |
| 7,428 | [07_filename_overlap_run.txt](logs/07_filename_overlap_run.txt) | 있음 | 있음 |
| 5.7~7.0배 | [12_q2_saved.txt](logs/12_q2_saved.txt) | 있음 | 있음 |
| 9.47 | [14_q3_saved.txt](logs/14_q3_saved.txt) | 있음 | 있음 |
| 9/9 | [14_q3_saved.txt](logs/14_q3_saved.txt) | 있음 | 있음 |
| 0.0039 | [16_model_saved.txt](logs/16_model_saved.txt) | 있음 | 있음 |

값 24개, 찾지 못한 칸 0개.
