#!/usr/bin/env python3
"""门禁检查（验收 A 关）：对素材做量化检查，逐项输出 PASS/FAIL/SKIP 与证据文件。

用法:
  python gate_check.py 素材.png --type icon [--config assets/01-风格锚/圣经参数.json]
  python gate_check.py assets/03-候选 --type card       # 批量整个文件夹
  python gate_check.py --selftest                        # 校验 ΔE00 实现

选项:
  --type      icon | button | card | frame | panel | cardback（决定跑哪些检查，默认 card）
  --config    圣经参数 json。未提供或字段缺失的检查自动 SKIP 并标注原因
  --json 路径 额外输出机器可读 JSON 报告
  --min-side  最短边下限，默认 1024（按"交付尺寸 2 倍"原则自行换算）

检查项与判据见 art-direction.md 的验收清单 A 关。UI 元件（icon/button/frame/panel）
应在抠透明之后过门禁；卡牌（card/cardback）为不透明满幅图直接过。

圣经参数 json 字段（均可省略，省略即 SKIP 对应项）:
  {
    "palette":      ["#C9A227", "#1F4E5F", ...],   // 圣经色板
    "forbidden":    ["#39FF14"],                    // 禁用色
    "deltaE_max":   8,                              // 主色到色板的 ΔE00 上限
    "gray_contrast_min": 30,                        // 25% 灰度图 P90-P10 下限（RGBA 只统计不透明区）
    "density_anchor": {"icon": {"mean": 14.0, "tol_pct": 20},   // 按类型分锚（推荐，
                       "card": {"mean": 30.0, "tol_pct": 20}},  //  与 --type 匹配）
                      // 也支持全局单锚 {"mean": 18.5, "tol_pct": 20}，多类型项目应按类型分锚
    "sym_max":      12,                             // 框类镜像差异上限（0-255 均值）
    "margin_pct":   8                               // 图标四周安全边距（画布短边百分比）
  }

灰度层级与视觉密度对 RGBA 图只统计不透明内容（alpha 掩膜），不会被透明区稀释；
锚点测量与候选测量口径一致（建锚时也用本脚本的 INFO 输出值）。

退出码: 0 全过, 1 有 FAIL, 2 输入/参数错误
依赖: pip install pillow
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, UnidentifiedImageError

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def err_exit(msg):
    print(f"[gate_check] {msg}", file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------- 色彩数学
def srgb_to_lab(rgb):
    """sRGB (0-255) -> CIELAB，D65 白点。"""
    def lin(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(c) for c in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b) / 1.00000
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def ciede2000(lab1, lab2):
    """CIEDE2000 色差（Sharma 2005 公式）。"""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)

    def hue(ap, bp):
        if ap == 0 and bp == 0:
            return 0.0
        h = math.degrees(math.atan2(bp, ap))
        return h + 360 if h < 0 else h

    h1p, h2p = hue(a1p, b1), hue(a2p, b2)
    dLp = L2 - L1
    dCp = C2p - C1p
    if C1p * C2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))

    Lmp = (L1 + L2) / 2
    Cmp = (C1p + C2p) / 2
    if C1p * C2p == 0:
        hmp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hmp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hmp = (h1p + h2p + 360) / 2
    else:
        hmp = (h1p + h2p - 360) / 2

    T = (1 - 0.17 * math.cos(math.radians(hmp - 30))
         + 0.24 * math.cos(math.radians(2 * hmp))
         + 0.32 * math.cos(math.radians(3 * hmp + 6))
         - 0.20 * math.cos(math.radians(4 * hmp - 63)))
    dTheta = 30 * math.exp(-(((hmp - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cmp ** 7 / (Cmp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lmp - 50) ** 2 / math.sqrt(20 + (Lmp - 50) ** 2)
    Sc = 1 + 0.045 * Cmp
    Sh = 1 + 0.015 * Cmp * T
    Rt = -math.sin(math.radians(2 * dTheta)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2
                     + Rt * (dCp / Sc) * (dHp / Sh))


def hex_to_rgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def selftest():
    """Sharma(2005) CIEDE2000 官方测试向量抽样校验。"""
    cases = [
        ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
        ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
        ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
        ((50.0, 2.5, 0.0), (50.0, 0.0, -2.5), 4.3065),
        ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
        ((50.0, 2.5, 0.0), (61.0, -5.0, 29.0), 22.8977),
    ]
    ok = True
    for lab1, lab2, want in cases:
        got = ciede2000(lab1, lab2)
        good = abs(got - want) < 0.005
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'} ΔE00{lab1}->{lab2}: got {got:.4f}, want {want}")
    print("自检" + ("通过" if ok else "失败"))
    sys.exit(0 if ok else 1)


# ---------------------------------------------------------------- 检查项
class Report:
    def __init__(self, name):
        self.name = name
        self.items = []  # (status, check, detail)

    def add(self, status, check, detail=""):
        self.items.append((status, check, detail))
        print(f"  {status:4s} {check}" + (f": {detail}" if detail else ""))

    @property
    def failed(self):
        return any(s == "FAIL" for s, _, _ in self.items)


def opaque_pixels(img, max_n=200_000):
    """采样非透明像素的 RGB 列表（RGBA 只取 alpha>=200；RGB 全取）。

    RGBA 采样为空时（不透明区极小，落在采样网格之间）自动降 stride 全扫兜底。
    """
    w, h = img.size
    stride = max(1, int((w * h / max_n) ** 0.5))
    if img.mode == "RGBA":
        px = img.load()
        for s in (stride, 1):
            pixels = [px[x, y][:3] for y in range(0, h, s) for x in range(0, w, s)
                      if px[x, y][3] >= 200]
            if pixels:
                return pixels
        return []
    rgb = img.convert("RGB")
    px = rgb.load()
    return [px[x, y] for y in range(0, h, stride) for x in range(0, w, stride)]


def dominant_colors(pixels, n=8):
    """返回 [(share, rgb)]，按占比降序。"""
    if not pixels:
        return []
    strip = Image.new("RGB", (len(pixels), 1))
    strip.putdata(pixels)
    q = strip.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    counts = sorted(q.getcolors(len(pixels)) or [], reverse=True)
    total = sum(c for c, _ in counts)
    return [(c / total, tuple(pal[i * 3:i * 3 + 3])) for c, i in counts]


def pct_from_hist(hist, p):
    total = sum(hist)
    acc = 0
    for v in range(256):
        acc += hist[v]
        if acc >= total * p:
            return v
    return 255


def content_mask(img, size):
    """RGBA 图返回缩放后的内容掩膜（alpha>=128 处为 255），RGB 返回 None。"""
    if img.mode != "RGBA":
        return None
    return (img.getchannel("A").resize(size, Image.LANCZOS)
            .point(lambda v: 255 if v >= 128 else 0))


def gray_spread(img):
    """灰度层级：25% 缩放后 P90-P10。RGBA 只统计不透明内容；无内容返回 None。"""
    w, h = img.size
    size = (max(1, w // 4), max(1, h // 4))
    small_l = img.convert("L").resize(size, Image.LANCZOS)
    mask = content_mask(img, size)
    hist = small_l.histogram(mask=mask) if mask else small_l.histogram()
    if sum(hist) == 0:
        return None
    return pct_from_hist(hist, 0.90) - pct_from_hist(hist, 0.10)


def edge_density(img):
    """标准化视觉密度：长边缩到 512，FIND_EDGES 后取均值。
    RGBA 先合成到中性灰底（避免透明区底色制造幻影边缘），只在内容掩膜内取均值。"""
    w, h = img.size
    scale = 512 / max(w, h)
    size = (max(1, int(w * scale)), max(1, int(h * scale)))
    if img.mode == "RGBA":
        flat = Image.alpha_composite(Image.new("RGBA", img.size, (128, 128, 128, 255)), img)
        small = flat.convert("L").resize(size, Image.LANCZOS)
        mask = content_mask(img, size)
    else:
        small = img.convert("L").resize(size, Image.LANCZOS)
        mask = None
    edges = small.filter(ImageFilter.FIND_EDGES)
    hist = edges.histogram(mask=mask) if mask else edges.histogram()
    total = sum(hist)
    return sum(v * c for v, c in enumerate(hist)) / total if total else 0.0


def check_asset(path: Path, kind: str, cfg: dict, min_side: int, rep: Report):
    img = Image.open(path)
    w, h = img.size
    is_rgba = img.mode == "RGBA"

    # --- 通用: 格式与分辨率
    rep.add("PASS" if img.format == "PNG" else "WARN", "格式",
            f"{img.format}（管线应交付 PNG）" if img.format != "PNG" else "PNG")
    rep.add("PASS" if min(w, h) >= min_side else "FAIL", "分辨率",
            f"{w}x{h}（最短边下限 {min_side}）")

    # --- 通用: 命名规范（WARN 不 FAIL）
    m = re.match(r"^[^-]+-[^-]+-v\d+(-c\d+)?$", path.stem)
    rep.add("PASS" if m else "WARN", "命名",
            path.stem if m else f"{path.stem}（规范: 资产名-阶段-v版本[-c候选号]）")

    # --- 透明素材: 边缘白边/黑边
    if kind in ("icon", "button", "frame", "panel"):
        if not is_rgba:
            rep.add("FAIL", "透明通道", f"mode={img.mode}，UI 元件应先抠透明再过门禁")
        else:
            px = img.load()
            stride = max(1, int((w * h / 300_000) ** 0.5))
            band = [px[x, y][:3] for y in range(0, h, stride) for x in range(0, w, stride)
                    if 10 <= px[x, y][3] <= 245]
            if not band:
                rep.add("WARN", "边缘检查", "没有半透明边缘像素（硬边？）")
            else:
                whiteish = sum(1 for c in band if min(c) >= 230)
                blackish = sum(1 for c in band if max(c) <= 25)
                ratio_w, ratio_b = whiteish / len(band), blackish / len(band)
                bad = ratio_w > 0.6 or ratio_b > 0.6
                rep.add("FAIL" if bad else "PASS", "边缘白边/黑边",
                        f"半透明带 {len(band)} px，近白 {ratio_w:.0%} 近黑 {ratio_b:.0%}（阈值 60%）")

    # --- 色板 ΔE00 与禁用色（RGBA 只统计不透明像素；样本不足不给误导性 PASS）
    pixels = opaque_pixels(img)
    if len(pixels) < 100:
        rep.add("WARN", "色板 ΔE00", f"有效不透明像素过少（{len(pixels)}），无法判定")
        rep.add("WARN", "禁用色", "同上，无法判定")
    else:
        doms = [d for d in dominant_colors(pixels) if d[0] >= 0.08]
        if cfg.get("palette"):
            de_max = cfg.get("deltaE_max", 8)
            pal_lab = [srgb_to_lab(hex_to_rgb(c)) for c in cfg["palette"]]
            worst = []
            for share, rgb in doms:
                de = min(ciede2000(srgb_to_lab(rgb), p) for p in pal_lab)
                if de > de_max:
                    worst.append(f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}({share:.0%}) ΔE={de:.1f}")
            rep.add("FAIL" if worst else "PASS", "色板 ΔE00",
                    "; ".join(worst) if worst else f"{len(doms)} 个主色全部命中（≤{de_max}）")
        else:
            rep.add("SKIP", "色板 ΔE00", "圣经未配置 palette")
        if cfg.get("forbidden"):
            fb_lab = [srgb_to_lab(hex_to_rgb(c)) for c in cfg["forbidden"]]
            hits = [f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}" for share, rgb in doms
                    if min(ciede2000(srgb_to_lab(rgb), f) for f in fb_lab) <= 10]
            rep.add("FAIL" if hits else "PASS", "禁用色", ", ".join(hits) if hits else "零出现")

    # --- 灰度层级: 25% 缩放 P90-P10（RGBA 只统计不透明内容）
    spread = gray_spread(img)
    if spread is None:
        rep.add("WARN", "灰度层级", "没有不透明内容，无法判定")
    elif "gray_contrast_min" not in cfg:
        rep.add("SKIP", "灰度层级",
                f"未配置 gray_contrast_min；P90-P10 = {spread}（仅记录）")
    else:
        gmin = cfg["gray_contrast_min"]
        rep.add("PASS" if spread >= gmin else "FAIL", "灰度层级",
                f"P90-P10 = {spread}（下限 {gmin}）")

    # --- 视觉密度 vs 锚点（支持按类型分锚: {"icon": {...}, "card": {...}} 或全局单锚）
    dens = edge_density(img)
    anchor = cfg.get("density_anchor")
    if anchor and kind in anchor and isinstance(anchor[kind], dict):
        anchor = anchor[kind]
    if anchor and anchor.get("mean"):
        tol = anchor.get("tol_pct", 20) / 100
        lo, hi = anchor["mean"] * (1 - tol), anchor["mean"] * (1 + tol)
        rep.add("PASS" if lo <= dens <= hi else "FAIL", "视觉密度",
                f"{dens:.1f}（锚点区间 {lo:.1f}~{hi:.1f}）")
    else:
        rep.add("INFO", "视觉密度", f"{dens:.1f}（无锚点，仅记录；hero assets 定稿后写入圣经参数）")

    # --- 图标: 安全边距 + 双尺寸证据
    if kind == "icon":
        if is_rgba:
            bbox = img.getchannel("A").getbbox()
            if bbox:
                margin_req = cfg.get("margin_pct", 8) / 100 * min(w, h)
                margins = (bbox[0], bbox[1], w - bbox[2], h - bbox[3])
                rep.add("PASS" if min(margins) >= margin_req else "FAIL", "安全边距",
                        f"四边 {margins} px（下限 {margin_req:.0f}）")
        ev_dir = path.parent / "门禁证据"
        ev_dir.mkdir(exist_ok=True)
        for size in (112, 48):
            thumb = img.copy()
            thumb.thumbnail((size, size), Image.LANCZOS)
            thumb.save(ev_dir / f"{path.stem}_{size}px.png")
        rep.add("INFO", "双尺寸渲染", f"已存 {ev_dir}\\{path.stem}_112px/48px.png（轮廓可辨性归 B 关人判）")

    # --- 框类/卡背: 左右镜像对称
    if kind in ("frame", "cardback", "panel"):
        base = img.convert("L").resize((256, max(1, int(256 * h / w))), Image.LANCZOS)
        diff = mean_abs_diff(base, base.transpose(Image.FLIP_LEFT_RIGHT))
        sym_max = cfg.get("sym_max", 12)
        rep.add("PASS" if diff <= sym_max else "FAIL", "左右对称",
                f"镜像差均值 {diff:.1f}（上限 {sym_max}）")


def mean_abs_diff(a, b):
    hist = ImageChops.difference(a, b).histogram()
    total = sum(hist)
    return sum(v * c for v, c in enumerate(hist)) / total if total else 0.0


# ---------------------------------------------------------------- 主流程
def main():
    ap = argparse.ArgumentParser(description="门禁检查（验收 A 关）")
    ap.add_argument("input", nargs="?", help="素材图片或文件夹")
    ap.add_argument("--type", default="card", dest="kind",
                    choices=["icon", "button", "card", "frame", "panel", "cardback"])
    ap.add_argument("--config", help="圣经参数 json 路径")
    ap.add_argument("--json", dest="json_out", help="输出 JSON 报告到此路径")
    ap.add_argument("--min-side", type=int, default=1024)
    ap.add_argument("--selftest", action="store_true", help="校验 ΔE00 实现")
    args = ap.parse_args()

    if args.selftest:
        selftest()
    if not args.input:
        err_exit("需要输入图片或文件夹（或 --selftest）")

    cfg = {}
    if args.config:
        cfg_path = Path(args.config)
        if not cfg_path.exists():
            err_exit(f"找不到配置: {cfg_path}")
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            err_exit(f"配置不是合法 JSON: {cfg_path}（{e}）")

    src = Path(args.input)
    if not src.exists():
        err_exit(f"找不到: {src}")
    files = ([src] if src.is_file()
             else sorted(p for p in src.iterdir() if p.suffix.lower() in IMG_EXTS))
    if not files:
        err_exit(f"{src} 里没有图片")

    reports = []
    for f in files:
        print(f"[{f.name}]  type={args.kind}")
        rep = Report(f.name)
        try:
            check_asset(f, args.kind, cfg, args.min_side, rep)
        except (UnidentifiedImageError, OSError) as e:
            rep.add("FAIL", "读取", str(e))
        reports.append(rep)
        print(f"  => {'不通过' if rep.failed else '通过'}\n")

    if args.json_out:
        data = [{"file": r.name,
                 "passed": not r.failed,
                 "items": [{"status": s, "check": c, "detail": d} for s, c, d in r.items]}
                for r in reports]
        Path(args.json_out).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"JSON 报告: {args.json_out}")

    n_fail = sum(1 for r in reports if r.failed)
    print(f"总计: {len(reports) - n_fail}/{len(reports)} 通过")
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
