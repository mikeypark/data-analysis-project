#!/bin/bash
# eda_features.py 83, 89행 문자열 안의 줄바꿈을 \n 으로 고친 복사본으로 두 단계만 다시 실행
cd "$(dirname "$0")"
for s in eda_features make_appendix; do
  t0=$(date +%s); echo "[$(date '+%Y-%m-%d %H:%M:%S')] START uv run src/$s.py (83, 89행 고친 복사본)"
  uv run src/$s.py > "logs/${s}_fix.log" 2>&1; rc=$?
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] END   $s.py  exit=$rc  $(( $(date +%s)-t0 ))s"
done
