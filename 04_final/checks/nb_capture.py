"""
실행한 노트북(project_executed.ipynb)의 셀 코드와 출력 텍스트를 그대로 PNG로 그린다.

    python 04_final/checks/nb_capture.py --nb 04_final/checks/project_executed.ipynb --cells 10 11 12 --out 04_final/images/07_q1_notebook.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from term_capture import CMD, DIM, FG, PROMPT, render


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--nb", required=True)
    ap.add_argument("--cells", type=int, nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-src", type=int, default=40)
    a = ap.parse_args()
    nb = json.loads(Path(a.nb).read_text(encoding="utf-8"))
    lines = []
    for i in a.cells:
        c = nb["cells"][i]
        src = "".join(c["source"]).split("\n")
        lines.append((f"In [{c.get('execution_count')}]:   (셀 번호 {i})", PROMPT))
        lines += [(s, CMD) for s in src[: a.max_src]]
        if len(src) > a.max_src:
            lines.append((f"... (코드 {len(src) - a.max_src}줄 생략)", DIM))
        lines.append(("출력:", DIM))
        for o in c.get("outputs", []):
            t = o.get("text") or o.get("data", {}).get("text/plain", "")
            lines += [(s, FG) for s in "".join(t).rstrip("\n").split("\n")]
        lines.append(("", FG))
    render(lines, f"{Path(a.nb).name}  (jupyter nbconvert --execute 로 실행한 사본)", Path(a.out))
    log = Path(__file__).resolve().parent / "logs" / (Path(a.out).stem + ".txt")
    log.write_text("\n".join(t for t, _ in lines) + "\n", encoding="utf-8")
    print(a.out)


if __name__ == "__main__":
    main()
