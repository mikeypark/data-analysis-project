"""
04_final 의 md 파일에서 상대 경로 링크와 이미지가 실제 파일을 가리키는지, md 안 제목 앵커(#...)가 GitHub 방식으로
존재하는지 확인한다. final_report.md 에 쓰지 않기로 한 표현이 있는지도 센다.

    python 04_final/checks/check_links.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]  # 04_final
FILES = ["final_report.md", "appendix_A_data_validation.md", "appendix_B_details.md", "checks/number_check.md"]
BANNED = ["·", "저희", "동료 신호", "보유 행", "—"]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)|<img[^>]+src=\"([^\"]+)\"")


def slug(h: str) -> str:
    h = re.sub(r"[`*_]", "", h.strip().lower())
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def anchors(md: Path) -> set[str]:
    out, seen = set(), {}
    for line in md.read_text(encoding="utf-8").splitlines():
        m = re.match(r"#{1,6}\s+(.*)", line)
        if m:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            out.add(s if n == 0 else f"{s}-{n}")
            seen[s] = n + 1
    return out


def main() -> int:
    bad = total = 0
    for name in FILES:
        md = ROOT / name
        text = md.read_text(encoding="utf-8")
        text_wo_code = re.sub(r"```.*?```", "", text, flags=re.S)
        n = 0
        for m in LINK.finditer(text_wo_code):
            target = m.group(1) or m.group(2)
            if re.match(r"(https?:|mailto:)", target):
                continue
            n += 1
            path, _, frag = unquote(target).partition("#")
            dest = (md.parent / path).resolve() if path else md
            ok = dest.exists()
            if ok and frag and dest.suffix == ".md":
                ok = frag in anchors(dest)
            if not ok:
                bad += 1
                print(f"  깨진 링크: {name} -> {target}")
        total += n
        print(f"{name}: 상대 링크와 이미지 {n}개")
    print(f"합계 {total}개, 깨진 것 {bad}개")
    rep = (ROOT / "final_report.md").read_text(encoding="utf-8")
    print("final_report.md 에서 쓰지 않기로 한 표현:")
    for w in BANNED:
        print(f"  '{w}': {rep.count(w)}건")
    imgs = sorted(p.name for p in (ROOT / "images").glob("*.png"))
    used = set(re.findall(r"images/([\w\-]+\.png)", "\n".join((ROOT / f).read_text(encoding="utf-8") for f in FILES)))
    unused = [i for i in imgs if i not in used]
    print(f"images 폴더 PNG {len(imgs)}개, 문서에서 쓰지 않는 것 {len(unused)}개 {unused if unused else ''}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
