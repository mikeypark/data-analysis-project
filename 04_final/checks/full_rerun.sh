#!/bin/bash
# 전체 파이프라인 재실행 (download 제외: 받아 둔 zip 31개 사용)
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
START=$(date +%s)
for s in preprocess features validation_report data_checks eda_features q1_cluster q2_behavior q3_herding extra_checks model_lookahead make_appendix; do
  t0=$(date +%s)
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] START uv run src/$s.py"
  uv run src/$s.py > "logs/$s.log" 2>&1
  rc=$?
  t1=$(date +%s)
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] END   $s.py  exit=$rc  $((t1-t0))s"
done
echo "TOTAL $(( $(date +%s) - START ))s"
