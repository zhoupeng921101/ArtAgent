#!/usr/bin/env python3
"""双底渲染法反解透明度：同一素材分别出"纯白底"和"纯黑底"两张图，
逐像素反解真实颜色与 alpha。适用于发光、半透明边缘的素材
（remove_bg.py 的硬抠会损失这类质感）。

用法:
  python dual_bg_alpha.py 白底.png 黑底.png -o 输出.png

生成两张底图的方法: 用同一张定稿线稿走 edits 各生成一次，提示词分别加
"on a solid pure white background (#FFFFFF)" 和
"on a solid pure black background (#000000)"，其余提示词一字不差。

原理: 白底观测 W = C*a + 255*(1-a)，黑底观测 B = C*a
      =>  a = 255 - (W - B)，真实颜色 C = B / a

注意: 两次 AI 生成不会像素级对齐，结果是近似值——主体轻微错位会在
边缘产生噪点。此法只用于发光/半透明素材的抢救，普通实心素材直接用
remove_bg.py 更干净。
依赖: pip install pillow
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description="双底渲染法反解 alpha")
    ap.add_argument("white", help="白底图")
    ap.add_argument("black", help="黑底图")
    ap.add_argument("-o", "--output", required=True, help="输出透明 PNG")
    args = ap.parse_args()

    wp, bp = Path(args.white), Path(args.black)
    for p in (wp, bp):
        if not p.exists():
            sys.exit(f"找不到: {p}")

    w_img = Image.open(wp).convert("RGB")
    b_img = Image.open(bp).convert("RGB")
    if w_img.size != b_img.size:
        sys.exit(f"两张图尺寸不一致: {w_img.size} vs {b_img.size}（先裁切对齐）")

    # alpha = 255 - (W - B)，三通道差值用亮度加权平均
    diff = ImageChops.subtract(w_img, b_img)  # 逐通道 W-B，负值截断为 0
    alpha = ImageChops.invert(diff.convert("L"))

    # 真实颜色 C = B / a（黑底观测是预乘色，除回 alpha）
    w, h = w_img.size
    out = Image.new("RGBA", (w, h))
    bpx, apx, opx = b_img.load(), alpha.load(), out.load()
    for y in range(h):
        for x in range(w):
            a = apx[x, y]
            if a == 0:
                opx[x, y] = (0, 0, 0, 0)
            elif a == 255:
                opx[x, y] = bpx[x, y] + (255,)
            else:
                r, g, b = bpx[x, y]
                opx[x, y] = (min(255, r * 255 // a),
                             min(255, g * 255 // a),
                             min(255, b * 255 // a), a)

    dst = Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, "PNG")
    print(f"OK {dst}")


if __name__ == "__main__":
    main()
