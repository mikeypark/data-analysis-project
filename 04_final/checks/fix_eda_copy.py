"""
8절 전체 재실행에서 임시 복사본의 src/eda_features.py 에만 적용한 수정.
문자열 안에 그대로 들어간 줄바꿈(83, 89행)을 \\n 으로 바꾼다. 저장소의 src 는 고치지 않았다.

    python fix_eda_copy.py <복사본>/src/eda_features.py
"""

import sys

p = sys.argv[1]
lines = open(p, encoding="utf-8", newline="").read().splitlines(keepends=True)
out, i, n = [], 0, 0
while i < len(lines):
    ln = lines[i]
    body = ln.rstrip("\r\n")
    if body.count('"') % 2 == 1 and "set_title(" in body:
        out.append(body + "\\n" + lines[i + 1])
        i += 2
        n += 1
        continue
    out.append(ln)
    i += 1
open(p, "w", encoding="utf-8", newline="").write("".join(out))
print("joined", n)
