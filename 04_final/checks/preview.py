"""
final_report.md 를 Python-Markdown 으로 HTML 로 바꾸고 헤드리스 Chrome 으로 첫 화면과 중간 한 곳을 찍는다.
GitHub 렌더링과 똑같지는 않고, 표와 이미지와 링크가 깨지지 않는지 보는 용도다.

    uv run --with markdown python 04_final/checks/preview.py --html <임시 html 경로>
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CSS = """
body{max-width:980px;margin:0 auto;padding:24px 32px;font-family:'Malgun Gothic',-apple-system,'Segoe UI',sans-serif;
font-size:16px;line-height:1.6;color:#1f2328;background:#fff}
h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:.3em}
table{border-collapse:collapse;display:block;overflow:auto;margin:16px 0}
th,td{border:1px solid #d1d9e0;padding:6px 13px}tr:nth-child(2n){background:#f6f8fa}
img{max-width:100%}code{background:#eff1f3;padding:.2em .4em;border-radius:6px;font-size:85%}
pre{background:#f6f8fa;padding:16px;overflow:auto}pre code{background:none;padding:0}a{color:#0969da}
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--section", default="## 5. ")
    a = ap.parse_args()
    md = (ROOT / "final_report.md").read_text(encoding="utf-8")
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"],
                             extension_configs={"toc": {"slugify": lambda v, s: __import__("re").sub(r"[^\w\- ]", "", v.lower()).replace(" ", "-")}})
    html = (f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><base href='{ROOT.as_uri()}/'>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")
    out = Path(a.html)
    out.write_text(html, encoding="utf-8")
    mid = out.with_name(out.stem + "_middle.html")
    cut = md.index(a.section)  # 중간 화면: 이 제목부터 렌더링
    body_mid = markdown.markdown(md[cut:], extensions=["tables", "fenced_code"])
    mid.write_text(html.replace(body, body_mid), encoding="utf-8")
    shots = [("preview_top.png", out.as_uri()), ("preview_middle.png", mid.as_uri())]
    for name, url in shots:
        png = ROOT / "checks" / name
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,1500",
                        "--allow-file-access-from-files", "--virtual-time-budget=5000", f"--screenshot={png}", url], check=True,
                       capture_output=True, timeout=120)
        print(png)


if __name__ == "__main__":
    main()
