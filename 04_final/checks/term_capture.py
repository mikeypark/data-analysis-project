"""
명령을 실제로 실행하고, 그 명령줄과 출력 텍스트를 터미널 화면 모양 PNG로 저장한다.

    python 04_final/checks/term_capture.py --out 04_final/images/01_raw_files.png -- python 04_final/checks/c01_raw_files.py ...

- 출력 텍스트는 손대지 않고 그대로 그린다. 같은 텍스트를 04_final/checks/logs/<이름>.txt 에도 저장한다.
- 프롬프트에는 실행한 폴더와 시작 시각을 적는다. 사용자 폴더(C:\\Users\\<이름>)는 ~ 로 줄인다.
- 화면을 직접 찍은 스크린샷이 아니라, 실제 출력 텍스트를 그린 그림이다.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_ASCII = "C:/Windows/Fonts/consola.ttf"
FONT_WIDE = "C:/Windows/Fonts/malgun.ttf"
SIZE = 17
COLS = 118
BG = (30, 30, 30)
FG = (220, 220, 220)
PROMPT = (110, 200, 120)
CMD = (240, 240, 240)
DIM = (140, 140, 140)
TITLE_BG = (60, 60, 60)


def short_path(p: str) -> str:
    home = str(Path.home())
    for h in (home, home.replace("\\", "/")):
        p = p.replace(h, "~")
    return p


def is_wide(ch: str) -> bool:
    return unicodedata.east_asian_width(ch) in ("W", "F")


def wrap(line: str, cols: int) -> list[str]:
    out, cur, w = [], "", 0
    for ch in line.expandtabs(4):
        cw = 2 if is_wide(ch) else 1
        if w + cw > cols:
            out.append(cur)
            cur, w = "", 0
        cur += ch
        w += cw
    out.append(cur)
    return out


def render(lines: list[tuple[str, tuple]], title: str, out: Path) -> None:
    fa = ImageFont.truetype(FONT_ASCII, SIZE)
    fw = ImageFont.truetype(FONT_WIDE, SIZE - 1)
    cw = int(round(fa.getlength("M")))
    lh = int(SIZE * 1.45)
    pad = 16
    title_h = 30
    rows = []
    for text, color in lines:
        for seg in wrap(text, COLS):
            rows.append((seg, color))
    W = pad * 2 + cw * COLS
    H = title_h + pad * 2 + lh * len(rows)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, title_h], fill=TITLE_BG)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([12 + i * 20, 9, 24 + i * 20, 21], fill=c)
    d.text((80, 6), title, font=ImageFont.truetype(FONT_WIDE, 14), fill=(200, 200, 200))
    y = title_h + pad
    for seg, color in rows:
        x = pad
        for ch in seg:
            if is_wide(ch):
                d.text((x, y - 1), ch, font=fw, fill=color)
                x += cw * 2
            else:
                d.text((x, y), ch, font=fa, fill=color)
                x += cw
        y += lh
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cwd", default=os.getcwd())
    ap.add_argument("--title", default="터미널")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    started = datetime.now()
    t0 = time.perf_counter()
    p = subprocess.run(cmd, cwd=a.cwd, capture_output=True, env=env)
    sec = time.perf_counter() - t0
    text = (p.stdout + p.stderr).decode("utf-8", "replace").replace("\r\n", "\n").rstrip("\n")
    shown = " ".join(c if " " not in c else f'"{c}"' for c in cmd)
    shown = shown.replace(sys.executable, "python")
    lines: list[tuple[str, tuple]] = [
        (f"[{started:%Y-%m-%d %H:%M:%S}] {short_path(a.cwd)}", PROMPT),
        (f"> {short_path(shown)}", CMD),
    ]
    lines += [(ln, FG) for ln in text.split("\n")]
    lines.append((f"[종료 코드 {p.returncode}, {sec:.1f}초]", DIM))
    out = Path(a.out)
    render(lines, a.title, out)
    log = Path(__file__).resolve().parent / "logs" / (out.stem + ".txt")
    log.parent.mkdir(exist_ok=True)
    log.write_text("\n".join(t for t, _ in lines) + "\n", encoding="utf-8")
    print(f"{out}  ({sec:.1f}s, exit {p.returncode})")
    return p.returncode


if __name__ == "__main__":
    sys.exit(main())
