#!/usr/bin/env python3
"""真机对标合成：把素材合到手机分辨率画布上，与对标游戏截图并排出图。
产物用于：①每个资产终审前的真机对标（随验收结论交用户）；
②C 关真机盲比（每 10 资产）——放到同一块手机屏上问"哪边是独立开发做的"。
详见 docs/art-direction.md 第四节。

用法:
  python mockup_compose.py 素材.png --bench 对标截图.png -o 并排.png
  python mockup_compose.py 素材.png -o mockup.png            # 无对标，只出真机画布
选项:
  --bench      对标游戏真机截图（如《阴阳师》同类界面）
  --canvas     手机画布尺寸，默认 1170x2532（iPhone 13/14 直屏）
  --occupy     素材占画布宽度的百分比，默认 60（模拟真实 UI 占比，卡牌详情约 60-70）
  --pos        素材中心相对位置 x,y（0-1），默认 0.5,0.45
  --bg         画布底色 hex，默认 #141418；也可传一张底图路径（如自家界面截图）
依赖: pip install pillow
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def hex_to_rgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def main():
    ap = argparse.ArgumentParser(description="真机对标合成")
    ap.add_argument("asset", help="素材图片（透明 PNG 或不透明卡面）")
    ap.add_argument("--bench", help="对标游戏截图")
    ap.add_argument("--canvas", default="1170x2532", help="手机画布 宽x高")
    ap.add_argument("--occupy", type=float, default=60, help="素材占画布宽度百分比")
    ap.add_argument("--pos", default="0.5,0.45", help="素材中心相对位置 x,y")
    ap.add_argument("--bg", default="#141418", help="底色 hex 或底图路径")
    ap.add_argument("-o", "--output", required=True)
    args = ap.parse_args()

    asset_path = Path(args.asset)
    if not asset_path.exists():
        sys.exit(f"找不到素材: {asset_path}")

    try:
        cw, ch = (int(v) for v in args.canvas.lower().split("x"))
    except ValueError:
        sys.exit(f"canvas 格式应为 宽x高: {args.canvas}")
    try:
        px, py = (float(v) for v in args.pos.split(","))
    except ValueError:
        sys.exit(f"pos 格式应为 x,y（0-1 小数）: {args.pos}")
    if not (0 <= px <= 1 and 0 <= py <= 1):
        sys.exit(f"pos 须在 0-1 之间: {args.pos}")
    if not (0 < args.occupy <= 100):
        sys.exit(f"occupy 须在 0-100: {args.occupy}")

    # 画布：底色（#RGB / #RRGGBB）或底图路径——先按 hex 判定，否则必须是存在的文件
    m = re.fullmatch(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", args.bg)
    if m:
        hex6 = m.group(1)
        if len(hex6) == 3:
            hex6 = "".join(c * 2 for c in hex6)
        canvas = Image.new("RGB", (cw, ch), hex_to_rgb(hex6))
    else:
        bg_path = Path(args.bg)
        if not bg_path.is_file():
            sys.exit(f"--bg 既不是合法 hex 颜色也找不到底图文件: {args.bg}")
        canvas = Image.open(bg_path).convert("RGB").resize((cw, ch), Image.LANCZOS)

    # 素材按占比缩放，贴到指定位置（真实观感的关键是按真机占比缩，不是原图怼上去）
    asset = Image.open(asset_path).convert("RGBA")
    target_w = max(1, int(cw * args.occupy / 100))
    scale = target_w / asset.width
    asset = asset.resize((target_w, max(1, int(asset.height * scale))), Image.LANCZOS)
    x = int(cw * px - asset.width / 2)
    y = int(ch * py - asset.height / 2)
    canvas.paste(asset, (x, y), asset)

    if args.bench:
        bench_path = Path(args.bench)
        if not bench_path.exists():
            sys.exit(f"找不到对标截图: {bench_path}")
        bench = Image.open(bench_path).convert("RGB")
        bench = bench.resize((int(bench.width * ch / bench.height), ch), Image.LANCZOS)
        gutter = 24
        combo = Image.new("RGB", (cw + gutter + bench.width, ch), (0, 0, 0))
        combo.paste(canvas, (0, 0))
        combo.paste(bench, (cw + gutter, 0))
        out = combo
    else:
        out = canvas

    dst = Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, "PNG")
    print(f"OK {dst}  ({out.width}x{out.height})"
          + ("  [左:本作 右:对标]" if args.bench else ""))


if __name__ == "__main__":
    main()
