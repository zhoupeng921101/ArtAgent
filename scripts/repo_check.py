#!/usr/bin/env python3
import hashlib
import json
import re
import struct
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
    "assets/01-风格锚/参考图清单.json",
    "assets/规格单/愚者牌面-规格.md",
    "assets/规格单/首页卡牌模块-规格.md",
    "assets/规格单/基础棋盘套件-规格.md",
    "assets/规格单/结算修复面板-规格.md",
    "assets/台账.md",
)
REQUIRED_FILES = REQUIRED_FILES + (
    ".agents/skills/game-ui-art/SKILL.md",
    ".agents/skills/game-ui-art/agents/openai.yaml",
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
LEGACY_ASSISTANT_MARKERS = (
    "Clau" + "de",
    "." + "clau" + "de",
    "Anth" + "ropic",
)
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".html"}
SKIP_SCAN_DIRS = {".git", ".worktrees", ".superpowers", "__pycache__"}
SKILL_INTERFACE_FIELDS = ("display_name", "short_description", "default_prompt")
ALLOWED_SKILL_METADATA_TOP_LEVEL_FIELDS = {"interface", "dependencies", "policy"}
REQUIRED_SKILL_B_GATE_MATERIALS = ("审查框架", "四-B 清单")
SKILL_TOKEN_RE = re.compile(r"(?<![\w-])\$game-ui-art(?![\w-])")
CANONICAL_PROJECT_SKILL = Path(".agents/skills/game-ui-art/SKILL.md")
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
SHA256_RE = re.compile(r"[0-9a-fA-F]{64}")
REFERENCE_MANIFEST = "assets/01-风格锚/参考图清单.json"
REFERENCE_FIELDS = (
    "id",
    "path",
    "sha256",
    "width",
    "height",
    "source",
    "approved_by",
    "approved_on",
    "approved_use",
    "forbidden_use",
    "rights_status",
    "generation_input_status",
)
EXPECTED_REFERENCES = (
    (
        "TP-UI-01",
        "assets/时光公主/150350.png",
        "d5b619a5e97f51c6d58445c29b5c154b1980a0d11a350ff505cdc8b6d24a93b2",
        1080,
        2160,
    ),
    (
        "TP-UI-02",
        "assets/时光公主/150352.png",
        "cc448469482b598881099c6fc949887777dab7b3460634b28e3c9bb1acdc7bd2",
        1080,
        2160,
    ),
    (
        "TP-UI-03",
        "assets/时光公主/150407.png",
        "f2da6ebc59fd21f5f11b2ed0b3e5dc6a5f3e8a0f5eaee695806e08af858e793f",
        1080,
        2160,
    ),
    (
        "TP-UI-04",
        "assets/时光公主/150413.png",
        "400ff04211468a2df1100a0d600878464b3e7dbd2d303dd2af338c25f445c83c",
        1080,
        2160,
    ),
    (
        "TP-UI-05",
        "assets/时光公主/150427.png",
        "72b0d2ad5fd57663cb0370d23a82b7fdc005e50b6aab4ff9fa0674fe35f96d5c",
        1080,
        2160,
    ),
    (
        "TP-UI-06",
        "assets/时光公主/150429.png",
        "e5cfe60cae59d5c4ca4cfb4f2f14af0e1d938b770425b6b7b694a17a8856c8d1",
        1080,
        2160,
    ),
    (
        "TP-UI-07",
        "assets/时光公主/150483.png",
        "05d5d21f8d510953824191c596f69f7551a343f3b7b68590d109970a14bf05c5",
        1080,
        2160,
    ),
)
EXPECTED_REFERENCE_IDENTITIES = tuple(spec[:2] for spec in EXPECTED_REFERENCES)
FIXED_REFERENCE_METADATA = {
    "source": "用户提供的本地《时光公主》截图；原始 URL 未登记。",
    "approved_by": "用户",
    "approved_on": "2026-07-15",
    "rights_status": "第三方版权素材；仅限内部美术研究与审查；未取得再分发或作为生成输入的授权。",
    "generation_input_status": "raw-fullscreen-forbidden",
}
CONTROLLED_HERO_SPEC_REQUIREMENTS = {
    "assets/规格单/首页卡牌模块-规格.md": (
        "TP-UI-01",
        "TP-UI-02",
        "TP-UI-04",
        "审查证据",
        "raw-fullscreen-forbidden",
        "不得直接挂载到生成或编辑请求",
    ),
    "assets/规格单/基础棋盘套件-规格.md": (
        "TP-UI-07",
        "审查证据",
        "raw-fullscreen-forbidden",
        "不得直接挂载到生成或编辑请求",
    ),
    "assets/规格单/结算修复面板-规格.md": (
        "TP-UI-05",
        "TP-UI-06",
        "审查证据",
        "raw-fullscreen-forbidden",
        "不得直接挂载到生成或编辑请求",
    ),
}


def active_markdown(root: Path):
    direct = [root / "AGENTS.md", root / "README.md"]
    docs = [p for p in (root / "docs").glob("*.md")]
    style = [p for p in (root / "assets/01-风格锚").glob("*.md")]
    specs = [p for p in (root / "assets/规格单").glob("*.md")]
    return [p for p in direct + docs + style + specs + [root / "assets/台账.md"] if p.exists()]


def active_text_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_SCAN_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def project_skill_entries(root: Path):
    for path in root.rglob("*"):
        if (
            not path.is_file()
            or path.name.casefold() != "skill.md"
            or path.parent.name.casefold() != "game-ui-art"
        ):
            continue
        relative = path.relative_to(root)
        if any(part in SKIP_SCAN_DIRS for part in relative.parts):
            continue
        yield path


def read_utf8_text(path: Path, root: Path, errors: list[str]) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        error = f"cannot decode UTF-8 text file: {path.relative_to(root)}"
        if error not in errors:
            errors.append(error)
        return None


def parse_skill_metadata_mapping(line: str) -> tuple[str, str] | None:
    double_quoted = re.fullmatch(
        r'("(?:[^"\\]|\\.)*")\s*:\s*(.*)',
        line,
    )
    if double_quoted is not None:
        try:
            key = json.loads(double_quoted.group(1))
        except json.JSONDecodeError:
            return None
        return (key, double_quoted.group(2)) if isinstance(key, str) else None

    single_quoted = re.fullmatch(r"'((?:[^']|'')*)'\s*:\s*(.*)", line)
    if single_quoted is not None:
        return single_quoted.group(1).replace("''", "'"), single_quoted.group(2)

    plain = re.fullmatch(r"([^'\"\s:#][^:#]*?)\s*:\s*(.*)", line)
    if plain is not None:
        return plain.group(1).strip(), plain.group(2)
    return None


def parse_skill_metadata_top_level_key(line: str) -> str | None:
    parsed = parse_skill_metadata_mapping(line)
    return parsed[0] if parsed is not None else None


def parse_skill_interface_metadata(
    text: str,
) -> tuple[dict[str, str], list[tuple[int, str]]]:
    lines = text.splitlines()
    interface_index = next(
        (
            index
            for index, line in enumerate(lines)
            if line
            and not line[0].isspace()
            and parse_skill_metadata_top_level_key(line) == "interface"
        ),
        None,
    )
    if interface_index is None:
        return {}, []

    values: dict[str, str] = {}
    field_counts = {field: 0 for field in SKILL_INTERFACE_FIELDS}
    issues: list[tuple[int, str]] = []
    for line_number, line in enumerate(
        lines[interface_index + 1:],
        start=interface_index + 2,
    ):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            break

        parsed = parse_skill_metadata_mapping(line.lstrip())
        if parsed is None:
            issues.append((line_number, "malformed field"))
            continue
        field, rendered_value = parsed
        if field not in field_counts:
            issues.append((line_number, f"unknown field {field}"))
            continue

        field_counts[field] += 1
        if field_counts[field] > 1:
            issues.append((line_number, f"duplicate {field}"))
            continue
        if re.fullmatch(r'"(?:[^"\\]|\\.)*"', rendered_value) is None:
            issues.append((line_number, f"{field} must be a double-quoted string"))
            continue
        try:
            value = json.loads(rendered_value)
        except json.JSONDecodeError:
            issues.append((line_number, f"{field} must be a double-quoted string"))
            continue
        if not isinstance(value, str):
            issues.append((line_number, f"{field} must be a double-quoted string"))
            continue
        values[field] = value

    for field, count in field_counts.items():
        if count == 0:
            issues.append((interface_index + 1, f"missing {field}"))
    return values, issues


def skill_metadata_top_level_issues(
    text: str,
) -> tuple[list[str], list[tuple[int, str]], dict[str, int]]:
    unsupported: list[str] = []
    malformed: list[tuple[int, str]] = []
    field_counts = {
        field: 0 for field in ALLOWED_SKILL_METADATA_TOP_LEVEL_FIELDS
    }
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        if line[0].isspace():
            if line.strip() in {"---", "..."}:
                malformed.append((line_number, line))
            continue
        if line.strip() in {"---", "..."}:
            continue
        field = parse_skill_metadata_top_level_key(line)
        if field is None:
            malformed.append((line_number, line))
            continue
        if (
            field not in ALLOWED_SKILL_METADATA_TOP_LEVEL_FIELDS
            and field not in unsupported
        ):
            unsupported.append(field)
        elif field in field_counts:
            field_counts[field] += 1
    return unsupported, malformed, field_counts


def png_dimensions(path: Path) -> tuple[int, int]:
    with path.open("rb") as image:
        header = image.read(24)
    if (
        len(header) != 24
        or header[:8] != b"\x89PNG\r\n\x1a\n"
        or header[12:16] != b"IHDR"
        or struct.unpack(">I", header[8:12])[0] != 13
    ):
        raise ValueError("not a PNG with a valid IHDR header")
    return struct.unpack(">II", header[16:24])


def check_reference_manifest(root: Path, errors: list[str]) -> None:
    manifest_path = root / REFERENCE_MANIFEST
    if not manifest_path.is_file():
        return
    manifest_text = read_utf8_text(manifest_path, root, errors)
    if manifest_text is None:
        return
    try:
        manifest = json.loads(manifest_text)
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid reference manifest JSON: {exc}")
        return
    if not isinstance(manifest, dict) or not isinstance(manifest.get("references"), list):
        errors.append("invalid reference manifest: references must be a list")
        return
    actual_identities = tuple(
        (reference.get("id"), reference.get("path"))
        if isinstance(reference, dict)
        else (None, None)
        for reference in manifest["references"]
    )
    if actual_identities != EXPECTED_REFERENCE_IDENTITIES:
        errors.append("reference identity/path mismatch: expected TP-UI-01 through TP-UI-07 in canonical order")

    canonical_by_id = {spec[0]: spec for spec in EXPECTED_REFERENCES}
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for index, reference in enumerate(manifest["references"]):
        if not isinstance(reference, dict):
            errors.append(f"invalid reference entry at index {index}: expected object")
            continue
        label = reference.get("id", f"index {index}")
        missing = [field for field in REFERENCE_FIELDS if field not in reference]
        for field in missing:
            errors.append(f"missing reference field: {field} ({label})")
        if missing:
            continue

        reference_id = reference["id"]
        reference_path = reference["path"]
        if not isinstance(reference_id, str) or not reference_id:
            errors.append(f"invalid reference ID at index {index}")
        elif reference_id in seen_ids:
            errors.append(f"duplicate reference ID: {reference_id}")
        else:
            seen_ids.add(reference_id)
        if not isinstance(reference_path, str) or not reference_path:
            errors.append(f"invalid reference path: {label}")
            continue
        if reference_path in seen_paths:
            errors.append(f"duplicate reference path: {reference_path}")
        else:
            seen_paths.add(reference_path)

        sha256 = reference["sha256"]
        if not isinstance(sha256, str) or SHA256_RE.fullmatch(sha256) is None:
            errors.append(f"invalid reference SHA-256: {label}")
        width = reference["width"]
        height = reference["height"]
        if type(width) is not int or width <= 0 or type(height) is not int or height <= 0:
            errors.append(f"invalid reference dimensions: {label}")

        canonical = canonical_by_id.get(reference_id) if isinstance(reference_id, str) else None
        if canonical is not None:
            _, _, canonical_sha256, canonical_width, canonical_height = canonical
            if sha256 != canonical_sha256:
                errors.append(f"reference manifest SHA-256 differs from canonical: {label}")
            if (width, height) != (canonical_width, canonical_height):
                errors.append(
                    f"reference manifest dimensions differ from canonical: {label} "
                    f"expected {canonical_width}x{canonical_height}, got {width}x{height}"
                )

        for field, expected in FIXED_REFERENCE_METADATA.items():
            if reference[field] != expected:
                errors.append(f"fixed reference metadata mismatch: {field} ({label})")
        for field in ("approved_use", "forbidden_use"):
            values = reference[field]
            if (
                not isinstance(values, list)
                or not values
                or any(not isinstance(value, str) or not value.strip() for value in values)
            ):
                errors.append(f"invalid reference usage list: {field} ({label})")

        image_path = root / reference_path
        if not image_path.is_file():
            errors.append(f"missing reference file: {reference_path}")
            continue
        actual_sha256 = hashlib.sha256(image_path.read_bytes()).hexdigest()
        if isinstance(sha256, str) and SHA256_RE.fullmatch(sha256) and actual_sha256 != sha256.lower():
            errors.append(f"reference hash mismatch: {label} ({reference_path})")
        try:
            actual_width, actual_height = png_dimensions(image_path)
        except (OSError, ValueError, struct.error) as exc:
            errors.append(f"invalid reference PNG: {label} ({exc})")
        else:
            if (actual_width, actual_height) != (width, height):
                errors.append(
                    f"reference dimension mismatch: {label} "
                    f"expected {width}x{height}, got {actual_width}x{actual_height}"
                )


def check_controlled_hero_specs(root: Path, errors: list[str]) -> None:
    for rel, requirements in CONTROLLED_HERO_SPEC_REQUIREMENTS.items():
        spec_path = root / rel
        if not spec_path.is_file():
            continue
        text = read_utf8_text(spec_path, root, errors)
        if text is None:
            continue
        for requirement in requirements:
            if requirement not in text:
                errors.append(f"controlled Hero spec requirement missing in {rel}: {requirement}")


def check_repository(root: Path) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_DIRS:
        if not (root / rel).is_dir():
            errors.append(f"missing required directory: {rel}")
    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"missing required file: {rel}")

    legacy_dir = root / ("." + "clau" + "de")
    if legacy_dir.exists():
        errors.append(f"legacy assistant directory present: {legacy_dir.name}")

    for skill_entry in project_skill_entries(root):
        relative = skill_entry.relative_to(root)
        if relative.as_posix() != CANONICAL_PROJECT_SKILL.as_posix():
            errors.append(f"duplicate project skill entry: {relative}")

    for source in active_text_files(root):
        text = read_utf8_text(source, root, errors)
        if text is None:
            continue
        for marker in LEGACY_ASSISTANT_MARKERS:
            if marker.casefold() in text.casefold():
                errors.append(
                    f"legacy assistant marker in {source.relative_to(root)}: {marker}"
                )

    skill_path = root / ".agents/skills/game-ui-art/SKILL.md"
    if skill_path.exists():
        skill_text = read_utf8_text(skill_path, root, errors)
        if skill_text is not None:
            if "Codex" not in skill_text or "gpt-image-2" not in skill_text:
                errors.append("Codex project skill must name Codex and gpt-image-2")
            for material in REQUIRED_SKILL_B_GATE_MATERIALS:
                if material not in skill_text:
                    errors.append(
                        "Codex project skill B gate material missing "
                        f"in {skill_path.relative_to(root)}: {material}"
                    )

    metadata_path = root / ".agents/skills/game-ui-art/agents/openai.yaml"
    if metadata_path.exists():
        metadata_text = read_utf8_text(metadata_path, root, errors)
        if metadata_text is not None:
            (
                unsupported_fields,
                malformed_lines,
                top_level_field_counts,
            ) = skill_metadata_top_level_issues(metadata_text)
            for field in unsupported_fields:
                errors.append(
                    "unsupported Codex skill metadata field "
                    f"in {metadata_path.relative_to(root)}: {field}"
                )
            for line_number, line in malformed_lines:
                errors.append(
                    "invalid Codex skill metadata top-level structure "
                    f"in {metadata_path.relative_to(root)} at line {line_number}: {line}"
                )
            for field, count in top_level_field_counts.items():
                if count > 1:
                    errors.append(
                        "duplicate Codex skill metadata top-level field "
                        f"in {metadata_path.relative_to(root)}: {field}"
                    )
            interface_count = top_level_field_counts["interface"]
            if interface_count != 1:
                errors.append(
                    "Codex skill metadata top-level field must appear exactly once "
                    f"in {metadata_path.relative_to(root)}: interface"
                )
            else:
                metadata, interface_issues = parse_skill_interface_metadata(
                    metadata_text
                )
                for line_number, issue in interface_issues:
                    errors.append(
                        "invalid Codex project skill interface field "
                        f"in {metadata_path.relative_to(root)} "
                        f"at line {line_number}: {issue}"
                    )
                if interface_issues:
                    errors.append("Codex project skill metadata is incomplete or invalid")
                    metadata = {}
                elif not 25 <= len(metadata["short_description"]) <= 64:
                    errors.append(
                        "Codex project skill metadata short_description must be 25-64 characters"
                    )
                elif SKILL_TOKEN_RE.search(metadata["default_prompt"]) is None:
                    errors.append(
                        "Codex project skill metadata default_prompt must contain "
                        "independent $game-ui-art token "
                        f"in {metadata_path.relative_to(root)}"
                    )

    for doc in active_markdown(root):
        text = read_utf8_text(doc, root, errors)
        if text is None:
            continue
        rel_doc = doc.relative_to(root)
        for term in LEGACY_TERMS:
            found = (
                re.search(r"寻找碎片(?!\s+PLAY\b)", text) is not None
                if term == "寻找碎片"
                else term in text
            )
            if found:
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
    ignore_text = (
        read_utf8_text(ignore_path, root, errors) if ignore_path.exists() else ""
    )
    if ignore_text is None:
        ignore_text = ""
    for pattern in REQUIRED_IGNORES:
        if pattern not in ignore_text:
            errors.append(f"missing ignore rule: {pattern}")

    config_path = root / "assets/01-风格锚/圣经参数.json"
    if config_path.exists():
        config_text = read_utf8_text(config_path, root, errors)
        if config_text is not None:
            try:
                config = json.loads(config_text)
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
    check_reference_manifest(root, errors)
    check_controlled_hero_specs(root, errors)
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
