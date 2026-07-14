import json
import tempfile
import unittest
from pathlib import Path

from scripts.repo_check import check_repository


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


def make_clean_repo(root: Path) -> None:
    for rel in REQUIRED_DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in REQUIRED_FILES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# clean\n", encoding="utf-8")
    for rel in (
        "assets/规格单/愚者牌面-规格.md",
        "assets/规格单/首页卡牌模块-规格.md",
        "assets/规格单/基础棋盘套件-规格.md",
        "assets/规格单/结算修复面板-规格.md",
    ):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# clean\n", encoding="utf-8")
    (root / ".gitignore").write_text(
        "assets/时光公主/\n*.rar\n.superpowers/brainstorm/\n",
        encoding="utf-8",
    )
    (root / "assets/01-风格锚/圣经参数.json").write_text(
        json.dumps({
            "status": "draft-unfrozen",
            "palette_status": "provisional",
            "density_anchor_status": "uncalibrated",
        }),
        encoding="utf-8",
    )


class RepoCheckTests(unittest.TestCase):
    def test_clean_repository_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            self.assertEqual([], check_repository(root))

    def test_broken_local_link_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "README.md").write_text("[missing](docs/missing.md)\n", encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("broken local link" in e for e in errors))

    def test_legacy_product_term_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "AGENTS.md").write_text("寻找碎片\n", encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("legacy term" in e for e in errors))

    def test_calibrated_fields_are_rejected_in_draft(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            config = root / "assets/01-风格锚/圣经参数.json"
            config.write_text(json.dumps({
                "status": "draft-unfrozen",
                "palette_status": "provisional",
                "density_anchor_status": "uncalibrated",
                "density_anchor": {"card": {"mean": 10, "tol_pct": 20}},
            }), encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("calibrated field" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
