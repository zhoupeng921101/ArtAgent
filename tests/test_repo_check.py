import hashlib
import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

from scripts import repo_check as repo_check_module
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
    "assets/01-风格锚/参考图清单.json",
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
TEST_HERO_SPEC_CONTENT = {
    "assets/规格单/愚者牌面-规格.md": (
        "FOOL-RWS-01 FOOL-JWS-01 FOOL-COMP-01 FOOL-COMP-02 "
        "T1 唯一挂载 归档 T2/T6\n"
    ),
    "assets/规格单/首页卡牌模块-规格.md": (
        "TP-UI-01 TP-UI-02 TP-UI-04 生成参考 不复制人物、入口或页面结构\n"
    ),
    "assets/规格单/基础棋盘套件-规格.md": (
        "TP-UI-07 生成参考 不复制道具、图标或棋盘布局\n"
    ),
    "assets/规格单/结算修复面板-规格.md": (
        "TP-UI-05 TP-UI-06 生成参考 不复制服装、标签或文字\n"
    ),
}


def make_clean_repo(root: Path) -> None:
    for rel in REQUIRED_DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    for rel in REQUIRED_FILES:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# clean\n", encoding="utf-8")
    for rel, content in {
        "assets/规格单/愚者牌面-规格.md": "# clean\n",
        **TEST_HERO_SPEC_CONTENT,
    }.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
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
    skill = root / ".agents/skills/game-ui-art/SKILL.md"
    skill.parent.mkdir(parents=True, exist_ok=True)
    skill.write_text(
        "---\nname: game-ui-art\n"
        "description: Use when producing project game art.\n---\n"
        "Use Codex with gpt-image-2.\n"
        "B 关材料包含审查框架与四-B 清单。\n",
        encoding="utf-8",
    )
    metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
    metadata.parent.mkdir(parents=True, exist_ok=True)
    metadata.write_text(
        "interface:\n"
        "  display_name: \"塔罗方块 UI 美术\"\n"
        "  short_description: \"制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术\"\n"
        "  default_prompt: \"使用 $game-ui-art 制作或评审手游 UI 美术。\"\n",
        encoding="utf-8",
    )
    write_reference_manifest(root)


def make_png(width: int, height: int) -> bytes:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body))

    rows = b"".join(b"\x00" + (b"\x00\x00\x00" * width) for _ in range(height))
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


TEST_REFERENCE_FILES = (
    "150350.png",
    "150352.png",
    "150407.png",
    "150413.png",
    "150427.png",
    "150429.png",
    "150483.png",
)
TEST_IMAGE_BYTES = make_png(2, 3)
TEST_IMAGE_SHA256 = hashlib.sha256(TEST_IMAGE_BYTES).hexdigest()
TEST_EXPECTED_REFERENCES = tuple(
    (
        f"TP-UI-{number:02d}",
        f"assets/时光公主/{filename}",
        TEST_IMAGE_SHA256,
        2,
        3,
    )
    for number, filename in enumerate(TEST_REFERENCE_FILES, start=1)
)
TEST_EXPECTED_REFERENCE_IDENTITIES = tuple(spec[:2] for spec in TEST_EXPECTED_REFERENCES)


def check_test_repository(root: Path) -> list[str]:
    with (
        patch.object(repo_check_module, "EXPECTED_REFERENCES", TEST_EXPECTED_REFERENCES),
        patch.object(
            repo_check_module,
            "EXPECTED_REFERENCE_IDENTITIES",
            TEST_EXPECTED_REFERENCE_IDENTITIES,
        ),
    ):
        return check_repository(root)


def assert_canonical_metadata_rejected(
    test_case: unittest.TestCase,
    root: Path,
) -> None:
    expected_path = str(Path(".agents/skills/game-ui-art/agents/openai.yaml"))
    errors = check_repository(root)
    test_case.assertTrue(any(
        "Codex project skill metadata must use canonical format" in error
        and expected_path in error
        and ":" in error
        for error in errors
    ))


def write_reference_manifest(root: Path) -> Path:
    references = []
    for number, filename in enumerate(TEST_REFERENCE_FILES, start=1):
        image_rel = f"assets/时光公主/{filename}"
        image_path = root / image_rel
        image_path.parent.mkdir(parents=True, exist_ok=True)
        image_path.write_bytes(TEST_IMAGE_BYTES)
        references.append({
            "id": f"TP-UI-{number:02d}",
            "path": image_rel,
            "sha256": TEST_IMAGE_SHA256,
            "width": 2,
            "height": 3,
            "source": "用户提供的本地《时光公主》截图；原始 URL 未登记。",
            "approved_by": "用户",
            "approved_on": "2026-07-15",
            "approved_use": ["可作为内部 UI 工艺生成参考与审查证据。"],
            "forbidden_use": ["不得直接复制第三方人物、Logo、文字或具体页面结构。"],
            "rights_status": "第三方版权素材；来源与权利状态仅作记录，不控制是否可作为生成输入。",
        })
    manifest_path = root / "assets/01-风格锚/参考图清单.json"
    manifest_path.write_text(
        json.dumps({
            "version": 1,
            "references": references,
        }, ensure_ascii=False),
        encoding="utf-8",
    )
    return manifest_path


def append_project_reference(root: Path, reference_id: str = "FOOL-TEST-01") -> Path:
    image_rel = "assets/00-参考图/画风/fool-test.png"
    image_path = root / image_rel
    image_path.parent.mkdir(parents=True, exist_ok=True)
    image_path.write_bytes(TEST_IMAGE_BYTES)
    manifest_path = root / "assets/01-风格锚/参考图清单.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["references"].append({
        "id": reference_id,
        "path": image_rel,
        "sha256": TEST_IMAGE_SHA256,
        "width": 2,
        "height": 3,
        "source": "https://example.invalid/public-domain-source",
        "approved_by": "用户",
        "approved_on": "2026-07-15",
        "approved_use": ["愚者牌面符号与结构参考。"],
        "forbidden_use": ["不得复制完整构图或人物造型。"],
        "rights_status": "公共领域；来源页已登记。",
    })
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest_path


class RepositoryCheckTests(unittest.TestCase):
    def test_clean_repository_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            self.assertEqual([], check_test_repository(root))

    def test_broken_local_link_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "README.md").write_text("[missing](docs/missing.md)\n", encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("broken local link" in e for e in errors))

    def test_legacy_product_term_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "AGENTS.md").write_text("寻找碎片\n", encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("legacy term" in e for e in errors))

    def test_home_cta_phrase_is_not_reported_as_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "AGENTS.md").write_text("寻找碎片 PLAY\n", encoding="utf-8")
            self.assertEqual([], check_test_repository(root))

    def test_legacy_agent_directory_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            legacy_dir = root / ("." + "clau" + "de")
            legacy_dir.mkdir()
            errors = check_repository(root)
            self.assertTrue(any("legacy assistant directory" in e for e in errors))

    def test_duplicate_project_skill_entry_is_reported_anywhere_in_active_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            duplicate_paths = (
                Path("vendor/Game-UI-Art/SKILL.md"),
                Path("tools/nested/game-ui-art/SKILL.md"),
                Path("tools/GAME-UI-ART/SKILL.md"),
                Path(".git-cache/game-ui-art/SKILL.md"),
            )
            for relative in duplicate_paths:
                duplicate = root / relative
                duplicate.parent.mkdir(parents=True, exist_ok=True)
                duplicate.write_text(
                    "---\nname: game-ui-art\ndescription: duplicate\n---\n",
                    encoding="utf-8",
                )
            errors = check_repository(root)
            for relative in duplicate_paths:
                with self.subTest(path=relative):
                    expected_path = str(relative)
                    self.assertTrue(any(
                        "duplicate project skill entry" in error
                        and expected_path in error
                        for error in errors
                    ))

    def test_canonical_project_skill_path_requires_exact_casing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            canonical_dir = root / ".agents/skills/game-ui-art"
            intermediate_dir = root / ".agents/skills/game-ui-art-case-temp"
            variant_dir = root / ".agents/skills/Game-UI-Art"
            canonical_dir.rename(intermediate_dir)
            intermediate_dir.rename(variant_dir)

            errors = check_repository(root)

            expected_path = str(Path(".agents/skills/Game-UI-Art/SKILL.md"))
            self.assertTrue(any(
                "duplicate project skill entry" in error and expected_path in error
                for error in errors
            ))

    def test_project_skill_filename_casing_variants_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            duplicate_paths = (
                Path("vendor/game-ui-art/skill.md"),
                Path("tools/game-ui-art/Skill.Md"),
            )
            for relative in duplicate_paths:
                duplicate = root / relative
                duplicate.parent.mkdir(parents=True, exist_ok=True)
                duplicate.write_text(
                    "---\nname: game-ui-art\ndescription: duplicate\n---\n",
                    encoding="utf-8",
                )

            original_rglob = Path.rglob

            def case_sensitive_rglob(path, pattern):
                matches = original_rglob(path, pattern)
                if pattern == "SKILL.md":
                    return (match for match in matches if match.name == pattern)
                return matches

            with patch.object(
                Path,
                "rglob",
                autospec=True,
                side_effect=case_sensitive_rglob,
            ):
                errors = check_repository(root)

            for relative in duplicate_paths:
                with self.subTest(path=relative):
                    expected_path = str(relative)
                    self.assertTrue(any(
                        "duplicate project skill entry" in error
                        and expected_path in error
                        for error in errors
                    ))

    def test_project_skill_entries_in_exact_skip_directories_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            ignored_paths = (
                Path(".git/game-ui-art/SKILL.md"),
                Path(".worktrees/game-ui-art/SKILL.md"),
                Path(".superpowers/game-ui-art/SKILL.md"),
                Path("__pycache__/game-ui-art/SKILL.md"),
            )
            for relative in ignored_paths:
                ignored = root / relative
                ignored.parent.mkdir(parents=True, exist_ok=True)
                ignored.write_text(
                    "---\nname: game-ui-art\ndescription: ignored\n---\n",
                    encoding="utf-8",
                )
            self.assertEqual([], check_test_repository(root))

    def test_legacy_agent_marker_in_source_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            source = root / "scripts/contact_sheet.py"
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text("tell " + ("Clau" + "de"), encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("legacy assistant marker" in e for e in errors))

    def test_codex_project_skill_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / ".agents/skills/game-ui-art/SKILL.md").unlink()
            errors = check_repository(root)
            self.assertTrue(any("missing required file" in e for e in errors))

    def test_project_skill_requires_codex_image_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            skill = root / ".agents/skills/game-ui-art/SKILL.md"
            skill.write_text("---\nname: game-ui-art\ndescription: clean\n---\n", encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("Codex project skill" in e for e in errors))

    def test_project_skill_requires_exact_b_gate_material_names(self):
        materials = ("审查框架", "四-B 清单")
        for missing_material in materials:
            with self.subTest(material=missing_material), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                skill = root / ".agents/skills/game-ui-art/SKILL.md"
                skill.write_text(
                    skill.read_text(encoding="utf-8").replace(missing_material, "替代名称"),
                    encoding="utf-8",
                )

                errors = check_repository(root)

                expected_path = str(Path(".agents/skills/game-ui-art/SKILL.md"))
                self.assertTrue(any(
                    "Codex project skill B gate material missing" in error
                    and missing_material in error
                    and expected_path in error
                    for error in errors
                ))

    def test_project_skill_ui_metadata_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text("interface: {}\n", encoding="utf-8")
            errors = check_repository(root)
            self.assertTrue(any("Codex project skill metadata" in e for e in errors))

    def test_project_skill_metadata_rejects_unsupported_top_level_field(self):
        cases = (
            '"model": "anything"',
            'model : "anything"',
            "'model': \"anything\"",
            'runtime: "anything"',
        )
        for top_level_line in cases:
            with self.subTest(line=top_level_line), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8") + top_level_line + "\n",
                    encoding="utf-8",
                )
                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_malformed_top_level_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8") + 'model "anything"\n',
                encoding="utf-8",
            )
            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_duplicate_interface_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + "interface:\n"
                + "  display_name: unquoted\n"
                + "  illegal_field: \"ignored before duplicate detection\"\n",
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_repeated_dependencies_or_policy(self):
        for field in ("dependencies", "policy"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8")
                    + f"{field}:\n  first: \"value\"\n"
                    + f"{field}:\n  second: \"value\"\n",
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_semantically_duplicate_quoted_interface_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + '  "short_description": "x"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_semantically_duplicate_spaced_interface_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + '  default_prompt : "no token"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_semantically_duplicate_single_quoted_interface_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + "  'display_name' : \"duplicate\"\n",
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_malformed_interface_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8") + '  broken "value"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_unknown_interface_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + '  "unknown_field" : "value"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_indented_yaml_document_markers(self):
        for marker in ("...", "---"):
            with self.subTest(marker=marker), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8") + f"  {marker}\n",
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_block_scalars(self):
        for scalar in ("|", ">"):
            with self.subTest(scalar=scalar), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                content = metadata.read_text(encoding="utf-8")
                metadata.write_text(
                    content
                    + "dependencies:\n"
                    + f"  script: {scalar}\n"
                    + "    injected content\n",
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_tab_or_inconsistent_indentation(self):
        replacements = (
            '\tdisplay_name: "塔罗方块 UI 美术"',
            ' display_name: "塔罗方块 UI 美术"',
            '    display_name: "塔罗方块 UI 美术"',
        )
        canonical_line = '  display_name: "塔罗方块 UI 美术"'
        for replacement in replacements:
            with self.subTest(replacement=repr(replacement)), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8").replace(
                        canonical_line,
                        replacement,
                        1,
                    ),
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_out_of_order_or_repeated_document_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            content = metadata.read_text(encoding="utf-8")
            invalid_documents = (
                "...\n" + content,
                "---\n---\n" + content,
                "---\n" + content + "...\n---\n...\n",
            )
            for document in invalid_documents:
                with self.subTest(document=document.splitlines()):
                    metadata.write_text(document, encoding="utf-8")
                    assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_extra_top_level_or_indented_content(self):
        extras = (
            "dependencies:\n  package: \"example\"\n",
            "policy:\n  network: \"restricted\"\n",
            "  # extra indented content\n",
            "\n  # blank and comment are not canonical\n",
        )
        for extra in extras:
            with self.subTest(extra=extra.splitlines()), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8") + extra,
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_noncanonical_interface_field_keys(self):
        replacements = (
            ('  display_name:', '  "display_name":'),
            ("  short_description:", "  'short_description' :"),
            ("  default_prompt:", "  default_prompt :"),
        )
        for canonical, replacement in replacements:
            with self.subTest(replacement=replacement), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    metadata.read_text(encoding="utf-8").replace(
                        canonical,
                        replacement,
                        1,
                    ),
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_reordered_interface_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            lines = metadata.read_text(encoding="utf-8").splitlines()
            lines[1], lines[2] = lines[2], lines[1]
            metadata.write_text("\n".join(lines) + "\n", encoding="utf-8")

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_noncanonical_interface_key_spelling(self):
        variants = ('"interface" :', "'interface' :", "interface :")
        for interface_line in variants:
            with self.subTest(interface_line=interface_line), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                content = metadata.read_text(encoding="utf-8")
                metadata.write_text(
                    content.replace("interface:", interface_line, 1),
                    encoding="utf-8",
                )

                assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_duplicate_noncanonical_interface_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + "'interface' :\n"
                + '  display_name: "duplicate"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_rejects_dependencies_and_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                metadata.read_text(encoding="utf-8")
                + "dependencies:\n"
                + '  package: "example"\n'
                + "policy:\n"
                + '  network: "restricted"\n',
                encoding="utf-8",
            )

            assert_canonical_metadata_rejected(self, root)

    def test_project_skill_metadata_allows_only_optional_outer_document_markers(self):
        marker_pairs = (("", ""), ("---\n", ""), ("", "...\n"), ("---\n", "...\n"))
        for prefix, suffix in marker_pairs:
            with self.subTest(prefix=prefix, suffix=suffix), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                content = metadata.read_text(encoding="utf-8")
                metadata.write_text(f"{prefix}{content}{suffix}", encoding="utf-8")
                self.assertEqual([], check_test_repository(root))

    def test_project_skill_metadata_rejects_short_description_under_25_characters(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                "interface:\n"
                "  display_name: \"塔罗方块 UI 美术\"\n"
                "  short_description: \"短描述\"\n"
                "  default_prompt: \"使用 $game-ui-art 制作手游 UI 美术。\"\n",
                encoding="utf-8",
            )
            errors = check_repository(root)
            self.assertTrue(any("Codex project skill metadata" in e for e in errors))

    def test_project_skill_metadata_rejects_short_description_over_64_characters(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                "interface:\n"
                "  display_name: \"塔罗方块 UI 美术\"\n"
                f"  short_description: \"{'a' * 65}\"\n"
                "  default_prompt: \"使用 $game-ui-art 制作手游 UI 美术。\"\n",
                encoding="utf-8",
            )
            errors = check_repository(root)
            self.assertTrue(any("Codex project skill metadata" in e for e in errors))

    def test_project_skill_metadata_requires_double_quoted_interface_strings(self):
        values = {
            "display_name": "塔罗方块 UI 美术",
            "short_description": "制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术",
            "default_prompt": "使用 $game-ui-art 制作或评审手游 UI 美术。",
        }
        for unquoted_field in values:
            with self.subTest(field=unquoted_field), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                lines = ["interface:"]
                for field, value in values.items():
                    rendered = value if field == unquoted_field else f'"{value}"'
                    lines.append(f"  {field}: {rendered}")
                metadata.write_text("\n".join(lines) + "\n", encoding="utf-8")
                errors = check_repository(root)
                self.assertTrue(any("Codex project skill metadata" in e for e in errors))

    def test_project_skill_default_prompt_requires_skill_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                "interface:\n"
                "  display_name: \"塔罗方块 UI 美术\"\n"
                "  short_description: \"制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术 $game-ui-art\"\n"
                "  default_prompt: \"为塔罗方块项目制作手游 UI 美术。\"\n",
                encoding="utf-8",
            )
            errors = check_repository(root)
            self.assertTrue(any("Codex project skill metadata" in e for e in errors))

    def test_project_skill_default_prompt_requires_independent_skill_token(self):
        invalid_prompts = (
            "$game-ui-artificial",
            "prefix$game-ui-artSuffix",
            "$game-ui-art_suffix",
        )
        for prompt in invalid_prompts:
            with self.subTest(prompt=prompt), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
                metadata.write_text(
                    "interface:\n"
                    '  display_name: "塔罗方块 UI 美术"\n'
                    '  short_description: "制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术"\n'
                    f'  default_prompt: "{prompt}"\n',
                    encoding="utf-8",
                )

                errors = check_repository(root)

                expected_path = str(Path(".agents/skills/game-ui-art/agents/openai.yaml"))
                self.assertTrue(any(
                    "default_prompt must contain independent $game-ui-art token" in error
                    and expected_path in error
                    for error in errors
                ))

    def test_project_skill_default_prompt_allows_independent_skill_token(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
            metadata.write_text(
                "interface:\n"
                '  display_name: "塔罗方块 UI 美术"\n'
                '  short_description: "制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术"\n'
                '  default_prompt: "使用 $game-ui-art 制作手游 UI 美术。"\n',
                encoding="utf-8",
            )

            self.assertEqual([], check_test_repository(root))

    def test_undecodable_active_text_file_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            source = root / "docs/broken.md"
            source.write_bytes(b"\xff")
            try:
                errors = check_repository(root)
            except UnicodeDecodeError as exc:
                self.fail(f"repository checker crashed on invalid UTF-8: {exc}")
            expected = f"cannot decode UTF-8 text file: {Path('docs/broken.md')}"
            self.assertTrue(any(expected in e for e in errors))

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
            errors = check_test_repository(root)
            self.assertTrue(any("calibrated field" in e for e in errors))

    def test_clean_reference_manifest_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            self.assertEqual([], check_test_repository(root))

    def test_valid_project_reference_after_canonical_ui_set_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            append_project_reference(root)
            self.assertEqual([], check_test_repository(root))

    def test_project_reference_duplicate_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            append_project_reference(root, "TP-UI-01")
            errors = check_test_repository(root)
            self.assertTrue(any("duplicate reference ID" in error for error in errors))

    def test_project_reference_hash_mismatch_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = append_project_reference(root)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["references"][-1]["sha256"] = "0" * 64
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("reference hash mismatch" in error for error in errors))

    def test_project_reference_metadata_must_be_non_empty_strings(self):
        for field in ("source", "approved_by", "approved_on", "rights_status"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                manifest_path = append_project_reference(root)
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest["references"][-1][field] = ""
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
                errors = check_test_repository(root)
                self.assertTrue(any(f"invalid reference metadata: {field}" in error for error in errors))

    def test_reference_manifest_missing_required_identity_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["references"].pop()
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("reference identity/path mismatch" in e for e in errors))

    def test_reference_manifest_wrong_path_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            original_path = root / manifest["references"][0]["path"]
            wrong_rel = "assets/时光公主/replacement.png"
            (root / wrong_rel).write_bytes(original_path.read_bytes())
            manifest["references"][0]["path"] = wrong_rel
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("reference identity/path mismatch" in e for e in errors))

    def test_unhashable_reference_id_is_reported_without_crashing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["references"][0]["id"] = []
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

            try:
                errors = check_test_repository(root)
            except TypeError as exc:
                self.fail(f"repository checker crashed on invalid reference ID: {exc}")

            self.assertTrue(any("invalid reference ID" in e for e in errors))

    def test_reference_hash_mismatch_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["references"][0]["sha256"] = "0" * 64
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("reference hash mismatch" in e for e in errors))

    def test_reference_missing_rights_status_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            del manifest["references"][0]["rights_status"]
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            errors = check_test_repository(root)
            self.assertTrue(any("missing reference field: rights_status" in e for e in errors))

    def test_reference_manifest_without_generation_authorization_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)

            manifest = json.loads(
                (root / "assets/01-风格锚/参考图清单.json").read_text(encoding="utf-8")
            )
            self.assertTrue(all(
                "generation_input_status" not in reference
                for reference in manifest["references"]
            ))
            self.assertEqual(check_test_repository(root), [])

    def test_reference_manifest_rejects_retired_generation_authorization_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["references"][0]["generation_input_status"] = "approved"
            manifest_path.write_text(
                json.dumps(manifest, ensure_ascii=False),
                encoding="utf-8",
            )

            errors = check_test_repository(root)

            self.assertTrue(any(
                "retired generation authorization field in "
                "assets/01-风格锚/参考图清单.json: generation_input_status"
                in error
                for error in errors
            ))

    def test_synced_file_and_manifest_fingerprint_deviation_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            manifest_path = root / "assets/01-风格锚/参考图清单.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            replacement = make_png(4, 5)
            image_path = root / manifest["references"][0]["path"]
            image_path.write_bytes(replacement)
            manifest["references"][0].update({
                "sha256": hashlib.sha256(replacement).hexdigest(),
                "width": 4,
                "height": 5,
            })
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

            errors = check_test_repository(root)

            self.assertTrue(any("manifest SHA-256 differs from canonical" in e for e in errors))
            self.assertTrue(any("manifest dimensions differ from canonical" in e for e in errors))

    def test_fixed_reference_metadata_must_match_canonical_values(self):
        cases = (
            ("source", None),
            ("approved_by", ""),
            ("approved_on", "2026-07-14"),
            ("rights_status", None),
        )
        for field, value in cases:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                manifest_path = root / "assets/01-风格锚/参考图清单.json"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest["references"][0][field] = value
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

                errors = check_test_repository(root)

                self.assertTrue(any(f"fixed reference metadata mismatch: {field}" in e for e in errors))

    def test_reference_usage_lists_must_be_non_empty_strings(self):
        cases = (
            ("approved_use", []),
            ("forbidden_use", []),
            ("approved_use", "legacy scalar"),
            ("forbidden_use", "legacy scalar"),
            ("approved_use", [""]),
            ("forbidden_use", [None]),
        )
        for field, value in cases:
            with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                manifest_path = root / "assets/01-风格锚/参考图清单.json"
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest["references"][0][field] = value
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

                errors = check_test_repository(root)

                self.assertTrue(any(f"invalid reference usage list: {field}" in e for e in errors))

    def test_result_spec_missing_approved_reference_id_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            spec_path = root / "assets/规格单/结算修复面板-规格.md"
            spec_path.write_text(
                TEST_HERO_SPEC_CONTENT["assets/规格单/结算修复面板-规格.md"].replace(
                    "TP-UI-06", ""
                ),
                encoding="utf-8",
            )

            errors = check_test_repository(root)

            self.assertTrue(any(
                "controlled Hero spec requirement missing in assets/规格单/结算修复面板-规格.md: TP-UI-06"
                in error
                for error in errors
            ))

    def test_controlled_hero_specs_require_registered_reference_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            spec_path = root / "assets/规格单/愚者牌面-规格.md"
            spec_path.write_text(
                spec_path.read_text(encoding="utf-8").replace("FOOL-COMP-02", ""),
                encoding="utf-8",
            )
            errors = check_test_repository(root)
            self.assertTrue(any(
                "controlled Hero spec requirement missing" in error
                and "FOOL-COMP-02" in error
                for error in errors
            ))

    def test_fool_spec_missing_reference_routing_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            spec_path = root / "assets/规格单/愚者牌面-规格.md"
            spec_path.write_text(
                spec_path.read_text(encoding="utf-8").replace("FOOL-COMP-01", ""),
                encoding="utf-8",
            )
            errors = check_test_repository(root)
            self.assertTrue(any(
                "controlled Hero spec requirement missing" in error
                and "FOOL-COMP-01" in error
                for error in errors
            ))

    def test_retired_generation_authorization_marker_is_reported_in_active_art_docs(self):
        markers = (
            "generation_input_status",
            "raw-fullscreen-forbidden",
            "不得直接挂载到生成或编辑请求",
            "不得作为生成输入",
            "生成输入隔离",
            "只能挂自产定稿锚",
            "无可挂载生成输入",
            "作为生成输入的授权",
            "获批局部参考",
        )
        for marker in markers:
            with self.subTest(marker=marker), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                (root / "docs/prompts.md").write_text(marker + "\n", encoding="utf-8")

                errors = check_test_repository(root)

                self.assertTrue(any(
                    f"retired generation authorization marker in docs/prompts.md: {marker}"
                    in error
                    for error in errors
                ))

    def test_retired_generation_authorization_marker_is_reported_in_project_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            skill_path = root / ".agents/skills/game-ui-art/SKILL.md"
            marker = "无可挂载生成输入"
            skill_path.write_text(
                skill_path.read_text(encoding="utf-8") + marker + "\n",
                encoding="utf-8",
            )

            errors = check_test_repository(root)

            self.assertTrue(any(
                "retired generation authorization marker in "
                f".agents/skills/game-ui-art/SKILL.md: {marker}"
                in error
                for error in errors
            ))

    def test_generation_reference_approval_gate_synonyms_are_reported(self):
        phrases = ("已批准参考图", "获准参考图", "approved references")
        for phrase in phrases:
            with self.subTest(phrase=phrase), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                (root / "docs/prompts.md").write_text(phrase + "\n", encoding="utf-8")

                errors = check_test_repository(root)

                self.assertTrue(any(
                    f"generation reference approval gate in docs/prompts.md: {phrase}"
                    in error
                    for error in errors
                ))

    def test_current_final_art_terms_are_not_generation_approval_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_repo(root)
            (root / "docs/prompts.md").write_text(
                "从当前定稿结构稿开始；每次修复从当前定稿原图开始。\n",
                encoding="utf-8",
            )

            self.assertEqual([], check_test_repository(root))

    def test_product_approval_followed_by_reference_need_is_not_generation_gate(self):
        phrases = (
            "本版产品依据已获批准，视觉参数仍需新参考图、样板实测和外审认证。",
            "The product direction is approved, references are still needed.",
        )
        for phrase in phrases:
            with self.subTest(phrase=phrase), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                make_clean_repo(root)
                (root / "docs/prompts.md").write_text(phrase + "\n", encoding="utf-8")

                self.assertEqual([], check_test_repository(root))


if __name__ == "__main__":
    unittest.main()
