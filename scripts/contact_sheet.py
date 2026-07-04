#!/usr/bin/env python3
"""把文件夹里的候选图生成一张可点选放大的 HTML 挑图页，并用默认浏览器打开。

用法:
  python contact_sheet.py 文件夹                       # 生成 文件夹/挑图.html 并打开
  python contact_sheet.py 文件夹 --match "愚者-线稿-v1-*"   # 只收本轮候选（共享目录必用！）
  python contact_sheet.py 文件夹 -o 页面.html
  python contact_sheet.py 文件夹 --no-open

页面特性: 网格缩略图、棋盘格衬底（透明图可检查抠图质量）、点击放大、
显示序号/文件名/尺寸，方便说"要第 3 张"。
依赖: pip install pillow
"""
import argparse
import fnmatch
import html
import os
import sys
import urllib.parse
from pathlib import Path

from PIL import Image, UnidentifiedImageError

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

PAGE = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<title>挑图 - {title}</title>
<style>
  body {{ margin: 0; padding: 24px; background: #1e1e24; color: #e8e6e3;
         font-family: "Microsoft YaHei", sans-serif; }}
  h1 {{ font-size: 18px; font-weight: 600; margin: 0 0 16px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
           gap: 16px; }}
  .card {{ background: #2a2a32; border-radius: 10px; overflow: hidden; cursor: zoom-in;
           border: 1px solid #3a3a44; }}
  .card:hover {{ border-color: #8a7ff0; }}
  .thumb {{ aspect-ratio: 1; display: flex; align-items: center; justify-content: center;
            background: repeating-conic-gradient(#c8c8c8 0% 25%, #f4f4f4 0% 50%) 0 0/20px 20px; }}
  .thumb img {{ max-width: 100%; max-height: 100%; object-fit: contain; }}
  .meta {{ padding: 8px 10px; font-size: 12px; color: #b8b5b0; display: flex; gap: 8px;
           align-items: baseline; }}
  .idx {{ background: #8a7ff0; color: #fff; border-radius: 6px; padding: 1px 8px;
          font-weight: 700; font-size: 13px; flex: none; }}
  .name {{ overflow-wrap: anywhere; }}
  #overlay {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,.9);
              z-index: 10; cursor: zoom-out; align-items: center; justify-content: center;
              flex-direction: column; gap: 12px; }}
  #overlay.show {{ display: flex; }}
  #overlay img {{ max-width: 94vw; max-height: 88vh; object-fit: contain;
                  background: repeating-conic-gradient(#c8c8c8 0% 25%, #f4f4f4 0% 50%) 0 0/24px 24px; }}
  #overlay .cap {{ color: #e8e6e3; font-size: 14px; }}
</style>
</head>
<body>
<h1>{title} · {count} 张候选（点击放大，告诉 Claude "要第 N 张"）</h1>
<div class="grid">
{cards}
</div>
<div id="overlay" onclick="this.classList.remove('show')">
  <img id="big" src="" alt="">
  <div class="cap" id="cap"></div>
</div>
<script>
  document.querySelectorAll('.card').forEach(c => c.addEventListener('click', () => {{
    document.getElementById('big').src = c.dataset.src;
    document.getElementById('cap').textContent = c.dataset.cap;
    document.getElementById('overlay').classList.add('show');
  }}));
</script>
</body>
</html>
"""

CARD = """  <div class="card" data-src="{src}" data-cap="#{i} {name} ({w}x{h})">
    <div class="thumb"><img src="{src}" loading="lazy" alt="{name}"></div>
    <div class="meta"><span class="idx">{i}</span><span class="name">{name}<br>{w}x{h} · {kb} KB</span></div>
  </div>"""


def main():
    ap = argparse.ArgumentParser(description="生成 HTML 挑图页")
    ap.add_argument("folder", help="候选图所在文件夹")
    ap.add_argument("--match", help='只包含匹配此通配符的文件名，如 "愚者-线稿-v1-*"')
    ap.add_argument("-o", "--output", help="输出 html 路径，默认 文件夹/挑图.html")
    ap.add_argument("--no-open", action="store_true", help="只生成不打开浏览器")
    args = ap.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        sys.exit(f"不是文件夹: {folder}")

    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMG_EXTS)
    if args.match:
        files = [p for p in files if fnmatch.fnmatch(p.name, args.match)]
    if not files:
        sys.exit(f"{folder} 里没有" + (f"匹配 {args.match} 的" if args.match else "") + "图片")

    out = Path(args.output) if args.output else folder / "挑图.html"

    cards, skipped = [], []
    i = 0
    for f in files:
        try:
            with Image.open(f) as im:
                w, h = im.size
        except (UnidentifiedImageError, OSError):
            skipped.append(f.name)
            continue
        i += 1
        # 页面写在图片同目录时用相对路径（须 URL 编码），否则用绝对 file URI
        src = (urllib.parse.quote(f.name)
               if out.parent.resolve() == folder.resolve() else f.resolve().as_uri())
        cards.append(CARD.format(
            src=html.escape(src, quote=True), i=i, name=html.escape(f.name),
            w=w, h=h, kb=max(1, f.stat().st_size // 1024)))

    if not cards:
        sys.exit("所有图片都无法读取")

    title = folder.name + (f" [{args.match}]" if args.match else "")
    out.write_text(
        PAGE.format(title=html.escape(title), count=len(cards), cards="\n".join(cards)),
        encoding="utf-8")
    print(f"OK 挑图页: {out}  ({len(cards)} 张)"
          + (f"，跳过无法读取的 {len(skipped)} 个文件: {', '.join(skipped)}" if skipped else ""))

    if not args.no_open:
        os.startfile(out)  # noqa: Windows 专用


if __name__ == "__main__":
    main()
