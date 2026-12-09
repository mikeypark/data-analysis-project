#!/bin/bash
# 04_final/images 의 실행 화면을 다시 만든다. 저장소 루트에서 실행한다.
#   bash 04_final/checks/run_captures.sh
# DATA: 파이프라인을 돌린 data 폴더 (c01~c05는 data/raw, data/interim 필요)
# RERUN: full_rerun.sh 와 full_rerun_fix.sh 를 돌린 폴더 (그림 19, 20용, 없으면 건너뜀)
set -e
DATA=${DATA:-data}
RAW=${RAW:-$DATA/raw}
CAP="python 04_final/checks/term_capture.py"
CK=04_final/checks
IMG=04_final/images

$CAP --title "원본 zip 확인" --out $IMG/01_raw_files.png -- python $CK/c01_raw_files.py --raw "$RAW" --manifest "$DATA/processed/validation/file_manifest.csv"
$CAP --title "금액 단위 판정" --out $IMG/02_unit_check_run.png -- python $CK/c02_unit_price.py --data "$DATA" --png $IMG/03_unit_price_log.png
$CAP --title "단위 오류 전후 총액" --out $IMG/04_unit_total_run.png -- python $CK/c03_unit_total.py --data "$DATA" --raw "$RAW"
$CAP --title "FMR 2023Q1 정정 사례" --out $IMG/06_fmr_amend_run.png -- python $CK/c05_fmr_amend.py --data data --raw "$RAW"
$CAP --title "2023Q4 파일 이름 겹침" --out $IMG/07_filename_overlap_run.png -- python $CK/c04_filename_overlap.py --data "$DATA" --raw "$RAW"
$CAP --title "노트북 실행" --cwd mydoc --out $IMG/08_notebook_execute.png -- python -m jupyter nbconvert --to notebook --execute project.ipynb --output-dir ../$CK --output project_executed.ipynb
(cd $CK && python nb_capture.py --nb project_executed.ipynb --cells 10 11 12 --max-src 14 --out ../images/09_q1_notebook.png)
$CAP --title "Q1 유형별 기관 수" --out $IMG/10_q1_types_saved.png -- python $CK/c06_saved_results.py --data data --part q1
$CAP --title "Q2 유형별 보유 변화" --out $IMG/12_q2_saved.png -- python $CK/c06_saved_results.py --data data --part q2
$CAP --title "Q3 시기별 쏠림 점수" --out $IMG/14_q3_saved.png -- python $CK/c06_saved_results.py --data data --part q3
$CAP --title "보조 모델과 늦은 공시" --out $IMG/16_model_saved.png -- python $CK/c06_saved_results.py --data data --part model
(cd $CK && python nb_capture.py --nb project_executed.ipynb --cells 18 --max-src 12 --out ../images/17_q3_notebook.png)
if [ -n "$RERUN" ]; then
  $CAP --title "전체 재실행 기록" --cwd "$RERUN" --out $IMG/19_full_rerun_log.png -- cat logs/run_all.out logs/run_fix.out
  $CAP --title "저장된 결과와 재실행 결과 비교" --out $IMG/20_rerun_compare.png -- python $CK/c07_rerun_compare.py --saved "$DATA/processed" --rerun "$RERUN/data/processed"
fi
