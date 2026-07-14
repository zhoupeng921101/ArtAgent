#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote


REQUIRED_FILES = (
    "AGENTS.md",
    "README.md",
    "docs/产品定义.md",
    "docs/art-direction.md",
    "docs/prompts.md",
    "docs/review-framework.md",
    "docs/技法库.md",
    "docs/视觉元素库.md",
    "assets/01-风格锚/风格锚.md",
    "assets/01-风格锚/风格圣经.md",
    "assets/01-风格锚/圣经参数.json",
    "assets/规格单/愚者牌面-规格.md",
    "assets/规格单/首页卡牌模块-规格.md",
    "assets/规格单/基础棋盘套件-规格.md",
    "assets/规格单/结算修复面板-规格.md",
    "assets/台账.md",
)
REQUIRED_DIRS = (
    "assets/00-参考图/画风",
    "assets/00-参考图/对标",
    "assets/02-线稿",
    "assets/03-候选",
    "assets/04-成品",
    "assets/05-整屏样机",
    "docs/研究归档",
)
LEGACY_TERMS = ("订单玩法", "寻找碎片", "牌扇 = 订单", "全局深色底+固定果冻方块")
REQUIRED_IGNORES = ("assets/时光公主/", "*.rar", ".superpowers/brainstorm/")
CALIBRATED_FIELDS = (
    "palette",
    "deltaE_max",
    "gray_contrast_min",
    "density_anchor",
    "sym_max",
    "margin_pct",
)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def active_markdown(root: Path):
    direct = [root / "AGENTS.md", root / "README.md"]
    docs = [p for p in (root / "docs").glob("*.md")]
    style = [p for p in (root / "assets/01-风格锚").glob("*.md")]
    specs = [p for p in (root / "assets/规格单").glob("*.md")]
    return [p for p in direct + docs + style + specs + [root / "assets/台账.md"] if p.exists()]


def check_repository(root: Path) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_DIRS:
        if not (root / rel).is_dir():
            errors.append(f"missing required directory: {rel}")
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"missing required file: {rel}")

    for doc in active_markdown(root):
        text = doc.read_text(encoding="utf-8")
        rel_doc = doc.relative_to(root)
        for term in LEGACY_TERMS:
            if term in text:
                errors.append(f"legacy term in {rel_doc}: {term}")
        for raw_target in LINK_RE.findall(text):
            target = unquote(raw_target.strip().strip("<>"))
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            if not (doc.parent / target).resolve().exists():
                errors.append(f"broken local link in {rel_doc}: {raw_target}")

    ignore_path = root / ".gitignore"
    ignore_text = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    for pattern in REQUIRED_IGNORES:
        if pattern not in ignore_text:
            errors.append(f"missing ignore rule: {pattern}")

    config_path = root / "assets/01-风格锚/圣经参数.json"
    if config_path.exists():
        try:
            config = json.loads(config_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"invalid bible config JSON: {exc}")
        else:
            if config.get("status") != "draft-unfrozen":
                errors.append("bible config status must be draft-unfrozen")
            if config.get("palette_status") != "provisional":
                errors.append("palette_status must be provisional")
            if config.get("density_anchor_status") != "uncalibrated":
                errors.append("density_anchor_status must be uncalibrated")
            for field in CALIBRATED_FIELDS:
                if field in config:
                    errors.append(f"calibrated field present in draft config: {field}")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    errors = check_repository(root)
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print("PASS active design sources are consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
