#!/usr/bin/env python3
"""OpenAI 图像 API 生图脚本（通道 C，备用）。

需要环境变量 OPENAI_API_KEY（用中转站再设 OPENAI_BASE_URL）。
依赖: pip install openai pillow

用法:
  文生图:
    python api_gen.py gen "提示词" -o 输出目录 [-n 3] [--size 1024x1536]
                      [--quality medium] [--model gpt-image-2]
  图生图 / 参考图 / 线稿上色（可传多张 -i，第一张是被编辑的主图）:
    python api_gen.py edit "提示词" -i 线稿.png -i 风格参考.png -o 输出目录
  透明背景（gpt-image-2 不支持，必须换模型）:
    python api_gen.py gen "..." --model gpt-image-1.5 --background transparent

说明:
  - size: gpt-image-2 支持任意分辨率（宽高 16 的倍数、比例不超 3:1、最长边 3840、
    总像素 655,360~8,294,400）或 "auto"；gpt-image-1.5 及更早模型只支持
    auto / 1024x1024 / 1536x1024 / 1024x1536。常用: 1024x1536(卡牌) 1024x1024(图标)
  - quality: low(草稿便宜) / medium / high(定稿) / auto
  - 返回一律是 base64，脚本自动落盘为 PNG 并打印路径
  - 若 edits 报 model 不支持 gpt-image-2（官方 reference 枚举曾滞后），
    降级 --model gpt-image-1.5 重试
"""
import argparse
import base64
import os
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def fail(msg: str):
    sys.exit(f"[api_gen] {msg}")


def get_client():
    if not os.environ.get("OPENAI_API_KEY"):
        fail("没有设置 OPENAI_API_KEY。当前项目默认走 ChatGPT 网页通道；"
             "要启用 API 通道请先在 platform.openai.com 创建 key 并充值。")
    try:
        from openai import OpenAI
    except ImportError:
        fail("缺少 openai 库: pip install openai")
    return OpenAI()  # 自动读取 OPENAI_API_KEY / OPENAI_BASE_URL


def save_images(result, out_dir: Path, tag: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%m%d_%H%M%S")
    paths = []
    for i, item in enumerate(result.data, 1):
        p = out_dir / f"{tag}_{stamp}_{i}.png"
        p.write_bytes(base64.b64decode(item.b64_json))
        paths.append(p)
        print(f"  OK {p}")
    return paths


FIXED_SIZES = {"auto", "1024x1024", "1536x1024", "1024x1536"}


def check_args(args):
    if not 1 <= args.n <= 10:
        fail(f"n 须在 1-10: {args.n}")
    if args.background == "transparent" and args.model.startswith("gpt-image-2"):
        fail("gpt-image-2 不支持透明背景。两个选择:\n"
             "  1) 换模型: --model gpt-image-1.5 --background transparent\n"
             "  2) 保持 gpt-image-2 出纯白底，再用 remove_bg.py 抠图（推荐，画质更好）")

    args.size = args.size.lower()
    if args.size == "auto":
        return
    if not args.model.startswith("gpt-image-2"):
        if args.size not in FIXED_SIZES:
            fail(f"{args.model} 只支持 size = auto / 1024x1024 / 1536x1024 / 1024x1536，"
                 f"收到: {args.size}（任意分辨率是 gpt-image-2 独有）")
        return
    w_h = args.size.split("x")
    if len(w_h) != 2 or not all(s.isdigit() for s in w_h):
        fail(f"size 格式应为 宽x高，比如 1024x1536，收到: {args.size}")
    w, h = int(w_h[0]), int(w_h[1])
    if w <= 0 or h <= 0:
        fail(f"宽高必须为正: {args.size}")
    if w % 16 or h % 16:
        fail(f"宽高必须是 16 的倍数: {args.size}")
    if not (1 / 3 <= w / h <= 3):
        fail(f"长宽比须在 1:3 ~ 3:1 之间: {args.size}")
    if max(w, h) > 3840:
        fail(f"最长边不能超过 3840: {args.size}")
    if not 655_360 <= w * h <= 8_294_400:
        fail(f"总像素须在 655,360 ~ 8,294,400 之间（当前 {w * h:,}）: {args.size}")


def main():
    ap = argparse.ArgumentParser(description="OpenAI 图像 API 生图")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("prompt", help="完整提示词（记得带约束锚；基准参考图另挂）")
        p.add_argument("-o", "--out", default="assets/03-候选",
                       help="输出目录（默认上色候选目录；线稿阶段传 -o assets/02-线稿）")
        p.add_argument("-n", type=int, default=1, help="张数 1-10")
        p.add_argument("--size", default="1024x1536", help="宽x高，16 的倍数")
        p.add_argument("--quality", default="medium",
                       choices=["low", "medium", "high", "auto"])
        p.add_argument("--model", default="gpt-image-2")
        p.add_argument("--background", default="auto",
                       choices=["auto", "opaque", "transparent"])

    common(sub.add_parser("gen", help="文生图"))
    pe = sub.add_parser("edit", help="图生图/参考图/上色")
    common(pe)
    pe.add_argument("-i", "--image", action="append", required=True,
                    help="输入图，可多次传，最多 16 张；第一张是被编辑主图")

    args = ap.parse_args()
    check_args(args)
    client = get_client()

    kwargs = dict(model=args.model, prompt=args.prompt, size=args.size,
                  quality=args.quality, n=args.n, output_format="png")
    if args.background != "auto":
        kwargs["background"] = args.background

    if args.cmd == "gen":
        result = client.images.generate(**kwargs)
        save_images(result, Path(args.out), "gen")
    else:
        files = []
        for p in args.image:
            path = Path(p)
            if not path.exists():
                fail(f"找不到输入图: {path}")
            files.append(open(path, "rb"))
        try:
            result = client.images.edit(image=files if len(files) > 1 else files[0], **kwargs)
        finally:
            for f in files:
                f.close()
        save_images(result, Path(args.out), "edit")

    print("提示: 记得把本次完整提示词登记到 assets/台账.md")


if __name__ == "__main__":
    main()
