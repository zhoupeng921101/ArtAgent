#!/usr/bin/env python3
"""白底图转透明 PNG（gpt-image-2 不支持透明背景，出图一律纯白底，用本脚本抠图）。

用法:
  python remove_bg.py 输入.png                  # 输出 输入_透明.png
  python remove_bg.py 输入.png -o 输出.png
  python remove_bg.py 文件夹                    # 批量处理，输出到 文件夹/透明/
选项:
  --thresh N   白色判定容差 0-254，默认 40：每通道 >= 255-N 算"近白"
               （背景不纯白/有轻微渐变时调大）
  --feather N  边缘羽化半径像素，默认 1（0 = 硬边）
  --trim       裁剪到内容包围盒（四周留 8px）

原理: 先按容差把全图二值化为"近白/非近白"掩码，再从图像四边在掩码上
泛洪填充——只清除与边缘连通的近白区域，物体内部的白色高光不会被误删。
最后对 alpha 边缘做 1px 收缩 + 轻微羽化，减少白边残留。

局限: 发光、半透明材质的边缘这种硬抠会损失质感，请改用双底渲染法：
同一线稿分别出白底、黑底两张图，用 dual_bg_alpha.py 反解真实 alpha。
依赖: pip install pillow
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, UnidentifiedImageError

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def load_rgb(src: Path) -> Image.Image:
    im = Image.open(src)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if has_alpha:
        print(f"  注意 {src.name}: 输入已含透明通道，先合成到白底再重新抠（原 alpha 被丢弃重建）")
        white = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(white, im.convert("RGBA"))
    return im.convert("RGB")


def build_mask(img: Image.Image, thresh: int):
    """返回 alpha 掩码（255=保留 0=背景），找不到背景返回 None。

    背景定义: 与图像边缘连通的"近白"区域（每通道 >= 255-thresh）。
    先二值化再泛洪，泛洪只在 0/255 两值图上做精确匹配，
    容差语义与二值化判定完全一致，不受种子点颜色影响。
    """
    near = 255 - thresh
    r, g, b = img.split()
    whiteish = ImageChops.multiply(
        ImageChops.multiply(r.point(lambda v: 255 if v >= near else 0),
                            g.point(lambda v: 255 if v >= near else 0)),
        b.point(lambda v: 255 if v >= near else 0))  # 255=近白

    w, h = img.size
    px = whiteish.load()
    step = max(1, min(w, h) // 64)
    seeds = [(x, y) for x in range(0, w, step) for y in (0, h - 1)]
    seeds += [(x, y) for y in range(0, h, step) for x in (0, w - 1)]

    filled = False
    for s in seeds:
        if px[s] == 255:  # 未填充过的近白边缘点（背景可能被主体分割成多块）
            ImageDraw.floodfill(whiteish, s, 128, thresh=0)
            filled = True
    if not filled:
        return None

    bg = whiteish.point(lambda v: 255 if v == 128 else 0)
    return ImageChops.invert(bg)


def remove_bg(src: Path, dst: Path, thresh: int, feather: int, trim: bool) -> bool:
    img = load_rgb(src)
    mask = build_mask(img, thresh)
    if mask is None:
        print(f"  跳过 {src.name}: 边缘没有找到白色背景（--thresh 调大试试？）")
        return False

    if feather > 0:
        mask = mask.filter(ImageFilter.MinFilter(3))          # 收缩 1px，吃掉白边
        mask = mask.filter(ImageFilter.GaussianBlur(feather))  # 羽化

    bbox = mask.getbbox()
    if bbox is None:
        print(f"  警告 {src.name}: 整张图都被判成背景，结果全透明，未保存（--thresh 调小试试）")
        return False

    img.putalpha(mask)
    if trim:
        m = 8
        w, h = img.size
        img = img.crop((max(0, bbox[0] - m), max(0, bbox[1] - m),
                        min(w, bbox[2] + m), min(h, bbox[3] + m)))

    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst, "PNG")
    print(f"  OK {src.name} -> {dst}")
    return True


def main():
    ap = argparse.ArgumentParser(description="白底图转透明 PNG")
    ap.add_argument("input", help="输入图片或文件夹")
    ap.add_argument("-o", "--output", help="输出路径（单文件时有效）")
    ap.add_argument("--thresh", type=int, default=40, help="白色判定容差 0-254，默认 40")
    ap.add_argument("--feather", type=int, default=1, help="边缘羽化像素，默认 1")
    ap.add_argument("--trim", action="store_true", help="裁剪到内容包围盒")
    args = ap.parse_args()

    if not 0 <= args.thresh <= 254:
        sys.exit(f"--thresh 须在 0-254: {args.thresh}")
    if args.feather < 0:
        sys.exit(f"--feather 不能为负: {args.feather}")

    src = Path(args.input)
    if not src.exists():
        sys.exit(f"找不到: {src}")

    if src.is_dir():
        files = sorted(p for p in src.iterdir()
                       if p.suffix.lower() in IMG_EXTS and not p.stem.endswith("_透明"))
        if not files:
            sys.exit(f"{src} 里没有图片")
        out_dir = src / "透明"
        stem_count = Counter(f.stem for f in files)
        ok = bad = 0
        for f in files:
            # 同名不同扩展的文件避免互相覆盖
            name = f.stem if stem_count[f.stem] == 1 else f"{f.stem}_{f.suffix[1:].lower()}"
            try:
                ok += remove_bg(f, out_dir / f"{name}.png", args.thresh, args.feather, args.trim)
            except (UnidentifiedImageError, OSError) as e:
                print(f"  失败 {f.name}: 无法读取（{e}）")
                bad += 1
        print(f"完成: {ok}/{len(files)} 张" + (f"，读取失败 {bad} 张" if bad else ""))
    else:
        dst = Path(args.output) if args.output else src.with_name(f"{src.stem}_透明.png")
        try:
            remove_bg(src, dst, args.thresh, args.feather, args.trim)
        except (UnidentifiedImageError, OSError) as e:
            sys.exit(f"无法读取 {src.name}: {e}")


if __name__ == "__main__":
    main()
