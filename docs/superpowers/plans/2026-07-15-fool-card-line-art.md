# Fool Card Line Art Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 登记愚者牌的两张公版参考与项目自有构图导引，用同一份 T1 生成包产出三张可逐图预览的干净线稿候选，并在用户选择后保存无候选号的批准线稿。

**Architecture:** `参考图清单.json` 负责参考图身份、指纹与用途，`repo_check.py` 校验固定七张 UI 参考和可扩展的项目参考。项目自有构图导引是 T1 唯一挂载图片；RWS 与 Jessie 原图仅在后续 T2/T6 上色阶段使用。T1 生成包、预筛报告和选择记录都放在 `assets/规格单/`，候选与批准线稿放在 `assets/02-线稿/`。

**Tech Stack:** Markdown、JSON、Python 3.12、Pillow、`unittest`、Codex 内置 gpt-image-2、现有 `repo_check.py` 与 `gate_check.py`。

## Global Constraints

- 只制作四件 Hero 样板中的愚者牌面，不制作其余 21 张大阿卡那。
- 线稿与交付母版固定为 `1024×1536 PNG`、竖版 2:3。
- 框体内底部 12% 保持为空白牌名区；不得生成牌名、序号、罗马数字、字母或伪文字。
- 脸、双手、白玫瑰、小犬和悬崖关键关系距裁切边至少 5%；脸部中心位于顶部 32–48% 焦点带。
- 构图固定为“迎光停步”：年轻女旅人在右侧三分线，身体和视线朝向左上升起柔光，脚步稳定且不呈现即将跌落。
- 服装固定为“永恒星旅”：奶油长衫、低饱和紫色短披肩、少量柔金细边和实用短靴。
- 每张候选必须同时包含年轻女旅人、白玫瑰、小型陪伴犬、旅行包袱、悬崖边缘、远山与升起柔光。
- T1 只挂项目自有纯线条构图导引；RWS 原图和 Jessie 原图不挂入 T1。
- T2/T6 才使用“用户批准线稿 + RWS + Jessie”；《时光公主》不参与人物、服装、姿态或牌面构图。
- 禁止链式编辑；提示词实质变化时升版本并从 `c1` 重新编号。
- 候选逐张打开原图供用户选择；接触表不得代替候选预览。
- 圣经继续保持 `v0.1 draft-unfrozen`；线稿批准不代表 A/B/C/D、真机、外审或圣经冻结已经完成。

---

## File Structure

- Modify `scripts/repo_check.py`: 让固定七张 UI 参考保持强校验，同时允许追加普通项目参考。
- Modify `tests/test_repo_check.py`: 覆盖追加参考的合法、重复、缺字段、哈希与尺寸错误。
- Create `scripts/create_fool_composition_guide.py`: 可重复生成 1024×1536 的纯线条构图导引。
- Create `tests/test_create_fool_composition_guide.py`: 验证尺寸、白底、牌名区与构图关键区域。
- Create `assets/00-参考图/画风/RWS-愚者-符号参考.png`: 公版 RWS 符号参考。
- Create `assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png`: 公版柔光绘本上色参考。
- Create `assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png`: T1 唯一挂载参考。
- Modify `assets/01-风格锚/参考图清单.json`: 追加 `FOOL-RWS-01`、`FOOL-JWS-01`、`FOOL-COMP-01`。
- Modify `assets/规格单/愚者牌面-规格.md`: 写入已批准构图、服装、稳定参考 ID 和阶段挂载规则。
- Create `assets/规格单/愚者-线稿-v1-生成包.md`: 保存可复现的完整 T1 输入、NOT 和输出命名。
- Create `assets/规格单/愚者-线稿-v1-预筛.md`: 逐候选记录是否进入用户挑图。
- Create `assets/规格单/愚者-线稿-v1-选择记录.md`: 保存用户选择与批准线稿路径。
- Create `assets/02-线稿/愚者-线稿-v1-c1.png`, `c2.png`, `c3.png`: 同提示词三张候选。
- Create `assets/02-线稿/愚者-线稿-v1.png`: 用户选择后从对应候选复制出的批准线稿。

---

### Task 1: Make the Reference Manifest Extensible

**Files:**
- Modify: `tests/test_repo_check.py`
- Modify: `scripts/repo_check.py`

**Interfaces:**
- Consumes: 现有 `EXPECTED_REFERENCES`、`REFERENCE_FIELDS`、`check_reference_manifest(root, errors)`。
- Produces: 固定七张 `TP-UI-*` 仍按规范顺序强校验；其后允许任意数量、字段完整且指纹匹配的项目参考。

- [ ] **Step 1: Add a helper that appends a valid project reference in tests**

```python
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
```

- [ ] **Step 2: Add RED tests for valid and invalid appended references**

```python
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
```

- [ ] **Step 3: Run the focused tests and verify RED**

Run:

```powershell
python -m unittest `
  tests.test_repo_check.RepoCheckTests.test_valid_project_reference_after_canonical_ui_set_passes `
  tests.test_repo_check.RepoCheckTests.test_project_reference_duplicate_id_is_reported `
  tests.test_repo_check.RepoCheckTests.test_project_reference_hash_mismatch_is_reported `
  tests.test_repo_check.RepoCheckTests.test_project_reference_metadata_must_be_non_empty_strings -v
```

Expected: the valid appended reference test fails with `reference identity/path mismatch`; the metadata test fails because empty general metadata is not yet rejected.

- [ ] **Step 4: Implement prefix locking plus general metadata validation**

Replace the exact identity comparison with:

```python
canonical_count = len(EXPECTED_REFERENCE_IDENTITIES)
if (
    len(actual_identities) < canonical_count
    or actual_identities[:canonical_count] != EXPECTED_REFERENCE_IDENTITIES
):
    errors.append(
        "reference identity/path mismatch: expected TP-UI-01 through "
        "TP-UI-07 as the canonical prefix"
    )
```

Replace the unconditional fixed metadata check with:

```python
if canonical is not None:
    for field, expected in FIXED_REFERENCE_METADATA.items():
        if reference[field] != expected:
            errors.append(f"fixed reference metadata mismatch: {field} ({label})")
else:
    for field in ("source", "approved_by", "approved_on", "rights_status"):
        value = reference[field]
        if not isinstance(value, str) or not value.strip():
            errors.append(f"invalid reference metadata: {field} ({label})")
```

- [ ] **Step 5: Run focused and full tests**

Run:

```powershell
python -m unittest `
  tests.test_repo_check.RepoCheckTests.test_valid_project_reference_after_canonical_ui_set_passes `
  tests.test_repo_check.RepoCheckTests.test_project_reference_duplicate_id_is_reported `
  tests.test_repo_check.RepoCheckTests.test_project_reference_hash_mismatch_is_reported `
  tests.test_repo_check.RepoCheckTests.test_project_reference_metadata_must_be_non_empty_strings -v
python -m unittest tests.test_repo_check -v
```

Expected: all focused tests pass; the full module reports all tests `OK`.

- [ ] **Step 6: Commit the extensible manifest gate**

```powershell
git add scripts/repo_check.py tests/test_repo_check.py
git commit -m "test: support registered project art references"
```

---

### Task 2: Download and Register the Two Public-Domain References

**Files:**
- Create: `assets/00-参考图/画风/RWS-愚者-符号参考.png`
- Create: `assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png`
- Modify: `assets/01-风格锚/参考图清单.json`

**Interfaces:**
- Consumes: Task 1 的可扩展清单校验。
- Produces: 稳定 ID `FOOL-RWS-01` 与 `FOOL-JWS-01`，供规格和 T2/T6 使用。

- [ ] **Step 1: Download the exact Wikimedia originals to temporary files**

```powershell
Invoke-WebRequest `
  -Uri 'https://upload.wikimedia.org/wikipedia/commons/9/90/RWS_Tarot_00_Fool.jpg' `
  -OutFile "$env:TEMP\RWS_Tarot_00_Fool.jpg"
Invoke-WebRequest `
  -Uri 'https://upload.wikimedia.org/wikipedia/commons/1/10/We_Give_Thee_Thanks_by_Jessie_Willcox_Smith.jpg' `
  -OutFile "$env:TEMP\We_Give_Thee_Thanks.jpg"
```

Expected: both files exist and have non-zero length.

- [ ] **Step 2: Convert the originals losslessly into repository PNGs**

```powershell
@'
import os
from pathlib import Path
from PIL import Image

persistent_temp = Path(os.environ["TEMP"])
pairs = (
    (persistent_temp / "RWS_Tarot_00_Fool.jpg", Path("assets/00-参考图/画风/RWS-愚者-符号参考.png")),
    (persistent_temp / "We_Give_Thee_Thanks.jpg", Path("assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png")),
)
for source, target in pairs:
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image.convert("RGB").save(target, format="PNG", optimize=True)
        print(f"{target}|{image.width}|{image.height}")
'@ | python -
```

Expected: two PNG files are created and Pillow prints one positive width/height pair for each.

- [ ] **Step 3: Print exact manifest-ready fingerprints**

```powershell
@'
import hashlib
from pathlib import Path
from PIL import Image, ImageChops

for path in (
    Path("assets/00-参考图/画风/RWS-愚者-符号参考.png"),
    Path("assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png"),
):
    with Image.open(path) as image:
        print(path.as_posix(), hashlib.sha256(path.read_bytes()).hexdigest(), image.width, image.height)
'@ | python -
```

Expected: each line contains the path, a 64-character SHA-256, width, and height. Use those exact printed values in the next step.

- [ ] **Step 4: Append the two complete manifest objects with `apply_patch`**

The objects must use these exact non-fingerprint fields:

```json
{
  "id": "FOOL-RWS-01",
  "path": "assets/00-参考图/画风/RWS-愚者-符号参考.png",
  "source": "https://commons.wikimedia.org/wiki/File:RWS_Tarot_00_Fool.jpg",
  "approved_by": "用户",
  "approved_on": "2026-07-15",
  "approved_use": ["愚者牌的旅人、白玫瑰、小犬、包袱、悬崖、远山与柔光叙事关系。"],
  "forbidden_use": ["不得复制原人物造型、服装花纹或完整构图；不得挂入 T1 线稿请求。"],
  "rights_status": "公共领域；Wikimedia Commons 来源页已登记。"
}
```

```json
{
  "id": "FOOL-JWS-01",
  "path": "assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png",
  "source": "https://commons.wikimedia.org/wiki/File:We_Give_Thee_Thanks_by_Jessie_Willcox_Smith.jpg",
  "approved_by": "用户",
  "approved_on": "2026-07-15",
  "approved_use": ["T2/T6 上色阶段的柔和块面、成熟亲近人物表达、暖光与安静区。"],
  "forbidden_use": ["不得复制原人物身份或完整构图；不得挂入 T1 线稿请求。"],
  "rights_status": "公共领域；Wikimedia Commons 来源页已登记。"
}
```

Add the exact `sha256`, `width`, and `height` printed in Step 3 to each object. Preserve the canonical seven entries as the unchanged prefix.

- [ ] **Step 5: Verify the files and manifest**

Run:

```powershell
python scripts/repo_check.py
python -m unittest tests.test_repo_check -v
git diff --check
```

Expected: repository check prints `PASS active design sources are consistent`; all tests pass; `git diff --check` prints nothing.

- [ ] **Step 6: Commit the two references**

```powershell
git add -- `
  'assets/00-参考图/画风/RWS-愚者-符号参考.png' `
  'assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png' `
  'assets/01-风格锚/参考图清单.json'
git commit -m "art: register fool card public domain references"
```

---

### Task 3: Create and Register the Approved Composition Guide

**Files:**
- Create: `tests/test_create_fool_composition_guide.py`
- Create: `scripts/create_fool_composition_guide.py`
- Create: `assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png`
- Modify: `assets/01-风格锚/参考图清单.json`

**Interfaces:**
- Consumes: 已批准的“迎光停步”空间关系和 Pillow。
- Produces: `render_guide(output: Path) -> None` 与稳定参考 ID `FOOL-COMP-01`；该 PNG 是 T1 唯一挂载图片。

- [ ] **Step 1: Write the failing guide tests**

```python
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from scripts.create_fool_composition_guide import render_guide


class FoolCompositionGuideTests(unittest.TestCase):
    def test_guide_is_exact_white_background_2_to_3_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                self.assertEqual((1024, 1536), image.size)
                self.assertEqual("RGB", image.mode)
                self.assertEqual((255, 255, 255), image.getpixel((512, 1500)))

    def test_title_safe_zone_center_is_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                crop = image.crop((154, 1360, 870, 1480))
                self.assertTrue(all(pixel == (255, 255, 255) for pixel in crop.getdata()))

    def test_character_and_light_occupy_opposite_upper_halves(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "guide.png"
            render_guide(output)
            with Image.open(output) as image:
                left = image.crop((80, 160, 430, 640))
                right = image.crop((570, 420, 900, 1120))
                left_white = Image.new("RGB", left.size, (255, 255, 255))
                right_white = Image.new("RGB", right.size, (255, 255, 255))
                self.assertIsNotNone(ImageChops.difference(left, left_white).getbbox())
                self.assertIsNotNone(ImageChops.difference(right, right_white).getbbox())


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test and verify RED**

Run:

```powershell
python -m unittest tests.test_create_fool_composition_guide -v
```

Expected: import fails with `ModuleNotFoundError: scripts.create_fool_composition_guide`.

- [ ] **Step 3: Implement the deterministic guide renderer**

```python
#!/usr/bin/env python3
from pathlib import Path

from PIL import Image, ImageDraw


WIDTH = 1024
HEIGHT = 1536
WHITE = (255, 255, 255)
LINE = (121, 113, 126)
GUIDE = (196, 187, 205)


def render_guide(output: Path) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)

    margin = 52
    title_top = 1352
    draw.rounded_rectangle((margin, 42, WIDTH - margin, HEIGHT - 42), radius=36, outline=GUIDE, width=5)
    draw.line((margin, title_top, WIDTH - margin, title_top), fill=GUIDE, width=4)

    draw.ellipse((160, 150, 330, 320), outline=GUIDE, width=6)
    draw.line((155, 345, 380, 640), fill=GUIDE, width=5)
    draw.line((115, 740, 455, 650, 610, 720), fill=GUIDE, width=5)

    draw.ellipse((690, 500, 760, 580), outline=LINE, width=9)
    draw.line((700, 585, 660, 870, 720, 1110), fill=LINE, width=12)
    draw.line((720, 650, 610, 805), fill=LINE, width=10)
    draw.line((720, 650, 825, 760), fill=LINE, width=10)
    draw.ellipse((590, 790, 625, 825), outline=LINE, width=7)
    draw.line((608, 805, 575, 775), fill=LINE, width=7)
    draw.line((608, 805, 610, 755), fill=LINE, width=7)
    draw.line((608, 805, 645, 772), fill=LINE, width=7)
    draw.ellipse((820, 760, 900, 850), outline=LINE, width=8)
    draw.line((735, 770, 838, 790), fill=LINE, width=8)
    draw.line((660, 870, 620, 1180), fill=LINE, width=12)
    draw.line((700, 875, 770, 1180), fill=LINE, width=12)

    draw.polygon(((75, 1195), (420, 1080), (640, 1165), (950, 1045), (950, 1350), (75, 1350)), outline=LINE)
    draw.ellipse((790, 1110, 900, 1210), outline=LINE, width=8)
    draw.line((805, 1160, 760, 1215), fill=LINE, width=7)
    draw.line((865, 1185, 910, 1220), fill=LINE, width=7)

    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)


if __name__ == "__main__":
    render_guide(Path("assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png"))
```

- [ ] **Step 4: Run tests, render the guide, and inspect it**

Run:

```powershell
python -m unittest tests.test_create_fool_composition_guide -v
python scripts/create_fool_composition_guide.py
```

Expected: three tests pass and the target PNG exists at 1024×1536. Open the PNG directly and confirm: light upper-left, traveler right, dog lower-right, cliff lower half, title-safe center blank.

- [ ] **Step 5: Register `FOOL-COMP-01`**

Compute SHA-256 and dimensions with the Step 3 fingerprint command from Task 2, then append with `apply_patch`:

```json
{
  "id": "FOOL-COMP-01",
  "path": "assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png",
  "source": "项目自有构图导引；依据用户在 2026-07-15 选择的迎光停步方案绘制。",
  "approved_by": "用户",
  "approved_on": "2026-07-15",
  "approved_use": ["T1 愚者线稿的站位、12% 牌名区、5% 安全边距、迎光动线与星晶避让空间。"],
  "forbidden_use": ["不得视为候选牌面、成品线稿或上色风格参考。"],
  "rights_status": "项目自有生产导引。"
}
```

- [ ] **Step 6: Verify and commit the composition guide**

Run:

```powershell
python -m unittest tests.test_create_fool_composition_guide tests.test_repo_check -v
python scripts/repo_check.py
git diff --check
git add scripts/create_fool_composition_guide.py tests/test_create_fool_composition_guide.py `
  'assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png' `
  'assets/01-风格锚/参考图清单.json'
git commit -m "art: add approved fool composition guide"
```

Expected: all tests pass, repository check passes, and the commit contains only the guide renderer, its tests, the PNG, and manifest update.

---

### Task 4: Freeze the T1 Production Package

**Files:**
- Modify: `tests/test_repo_check.py`
- Modify: `scripts/repo_check.py`
- Modify: `assets/规格单/愚者牌面-规格.md`
- Create: `assets/规格单/愚者-线稿-v1-生成包.md`

**Interfaces:**
- Consumes: `FOOL-RWS-01`, `FOOL-JWS-01`, `FOOL-COMP-01`。
- Produces: 一份可重复使用且不含阶段歧义的 T1 完整提示词。

- [ ] **Step 1: Add a RED controlled-spec test for the Fool routing**

Add the following requirements to `TEST_HERO_SPEC_CONTENT["assets/规格单/愚者牌面-规格.md"]`:

```text
FOOL-RWS-01 FOOL-JWS-01 FOOL-COMP-01 T1 唯一挂载 T2/T6
```

Then add this test without changing `scripts/repo_check.py` yet:

```python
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
```

Run:

```powershell
python -m unittest tests.test_repo_check.RepoCheckTests.test_fool_spec_missing_reference_routing_is_reported -v
```

Expected: FAIL because the production checker does not yet require Fool routing tokens.

- [ ] **Step 2: Implement the production requirement and update the Fool specification**

Add `assets/规格单/愚者牌面-规格.md` to `CONTROLLED_HERO_SPEC_REQUIREMENTS` in `scripts/repo_check.py` with the exact six tokens from Step 1, then add the approved section below to the real specification.

Add a section that states exactly:

```markdown
## 已批准线稿方向

- 构图：迎光停步；年轻女旅人位于右侧三分线，朝向左上柔光，双脚稳定。
- 服装：永恒星旅；奶油长衫、低饱和紫色短披肩、少量柔金细边、实用短靴。
- T1 唯一挂载：`FOOL-COMP-01`。
- `FOOL-RWS-01` 与 `FOOL-JWS-01` 不进入 T1，只在 T2/T6 与用户批准线稿共同挂载。
- 《时光公主》不参与愚者人物、服装、姿态或牌面构图。
```

- [ ] **Step 3: Create the exact generation package**

`assets/规格单/愚者-线稿-v1-生成包.md` must include:

```markdown
# 愚者线稿 v1 · 生成包

- 模板：T1
- 唯一参考：`FOOL-COMP-01` → `assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png`
- 输出：`1024×1536 PNG`，竖版 2:3
- 候选：`愚者-线稿-v1-c1.png`、`c2.png`、`c3.png`

Create clean production structure art for The Fool Major Arcana card. Use confident single-weight warm-gray lines on pure white. A young female traveler stands securely on the right third, pausing and looking toward a gentle rising light in the upper-left. She wears a timeless cream long tunic, a low-saturation violet short mantle with minimal soft-gold piping, and practical short boots. Clearly include a real white rose in her forward hand, a small friendly companion dog looking up toward her, a travel bundle, a readable cliff edge, distant mountains, and the rising light. The emotion is calm curiosity, trust, and a hopeful new beginning, never danger.

Geometry: exact portrait 2:3 composition for 1024×1536; centered unified front-facing card frame with no perspective distortion; reserve the bottom 12% inside the frame as completely empty title-safe space; keep face, both hands, white rose, dog head, and traveler-cliff relationship at least 5% from trim; place the face center within 32–48% from the top; preserve the attached approved composition guide's right-third traveler, upper-left light, lower-half cliff, and clear shard-seam avoidance spaces; no crop.

Allowed variation: natural adult face shape, hair silhouette, small dog breed appearance, distant mountain contour, mantle hem, and minor hand gesture, while preserving all fixed geometry and symbols.

NOT: no color rendering, no texture, no gradients, no shadows, no sketchy duplicate lines, no generated card title, no letters, no numerals, no pseudo-text, no watermark, no anime exaggeration, no photoreal face, no plastic 3D, no gothic horror, no gore, no fall or near-fall pose, no aggressive dog, no five-pointed star, no explicit religious emblem, no neon occult sigil, no pure-black outline, no copied RWS character design or full composition, no Time Princess character, clothing, logo, or page design.
```

- [ ] **Step 4: Run checks and commit the production package**

Run:

```powershell
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
git diff --check
rg -n "FOOL-RWS-01|FOOL-JWS-01|FOOL-COMP-01|T1 唯一挂载|T2/T6|1024×1536|bottom 12%|32–48%" `
  'assets/规格单/愚者牌面-规格.md' `
  'assets/规格单/愚者-线稿-v1-生成包.md'
```

Expected: tests and repository check pass; search finds every routing and geometry requirement.

```powershell
git add scripts/repo_check.py tests/test_repo_check.py `
  'assets/规格单/愚者牌面-规格.md' `
  'assets/规格单/愚者-线稿-v1-生成包.md'
git commit -m "docs: freeze fool line art generation package"
```

---

### Task 5: Generate Three T1 Candidates with gpt-image-2

**Files:**
- Create: `assets/02-线稿/愚者-线稿-v1-c1.png`
- Create: `assets/02-线稿/愚者-线稿-v1-c2.png`
- Create: `assets/02-线稿/愚者-线稿-v1-c3.png`

**Interfaces:**
- Consumes: `FOOL-COMP-01` and the exact prompt in `愚者-线稿-v1-生成包.md`。
- Produces: three independent gpt-image-2 outputs generated from the same original reference and identical prompt.

- [ ] **Step 1: Read the art and image-generation instructions before the first call**

Read completely: `AGENTS.md`, `.agents/skills/game-ui-art/SKILL.md`, `docs/产品定义.md`, `docs/art-direction.md`, `docs/prompts.md`, `docs/review-framework.md`, `docs/技法库.md`, `docs/视觉元素库.md`, the Fool specification, the generation package, and the current image-generation skill.

- [ ] **Step 2: Generate candidate c1**

Invoke Codex gpt-image-2 with exactly one `referenced_image_paths` entry:

```text
assets/00-参考图/画风/愚者-迎光停步-构图导引-v1.png
```

Use the complete English prompt from `assets/规格单/愚者-线稿-v1-生成包.md` without additions or omissions. Save the reported local output as `assets/02-线稿/愚者-线稿-v1-c1.png`.

- [ ] **Step 3: Generate candidates c2 and c3 independently**

Repeat Step 2 twice from the same composition-guide original and the same prompt. Do not use c1 as the input to c2, and do not use c2 as the input to c3. Save as `c2.png` and `c3.png`.

- [ ] **Step 4: Verify objective file properties**

Run:

```powershell
@'
from pathlib import Path
from PIL import Image

for number in (1, 2, 3):
    path = Path(f"assets/02-线稿/愚者-线稿-v1-c{number}.png")
    with Image.open(path) as image:
        print(path, image.size, image.mode)
        assert image.size == (1024, 1536)
        assert image.format == "PNG"
'@ | python -
```

Expected: three lines report `(1024, 1536)` and no assertion fails. If the built-in generator cannot guarantee exact size, preserve the untouched original outputs, create correctly padded/cropped 1024×1536 delivery copies without stretching, and record that normalization in the pre-screen report.

- [ ] **Step 5: Commit the untouched candidates**

```powershell
git add -- 'assets/02-线稿/愚者-线稿-v1-c1.png' `
  'assets/02-线稿/愚者-线稿-v1-c2.png' `
  'assets/02-线稿/愚者-线稿-v1-c3.png'
git commit -m "art: generate fool line art v1 candidates"
```

---

### Task 6: Pre-Screen and Hand Candidates to the User

**Files:**
- Create: `assets/规格单/愚者-线稿-v1-预筛.md`
- Create after user choice: `assets/规格单/愚者-线稿-v1-选择记录.md`
- Create after user choice: `assets/02-线稿/愚者-线稿-v1.png`

**Interfaces:**
- Consumes: c1, c2, c3 and the approved Fool specification.
- Produces: a factual pre-screen result, individual full-image previews, and one user-approved line-art original for T2/T6.

- [ ] **Step 1: Run objective checks on every candidate**

Run:

```powershell
python scripts/gate_check.py 'assets/02-线稿/愚者-线稿-v1-c1.png' --type card --config 'assets/01-风格锚/圣经参数.json'
python scripts/gate_check.py 'assets/02-线稿/愚者-线稿-v1-c2.png' --type card --config 'assets/01-风格锚/圣经参数.json'
python scripts/gate_check.py 'assets/02-线稿/愚者-线稿-v1-c3.png' --type card --config 'assets/01-风格锚/圣经参数.json'
```

Expected: each report states verifiable dimensions and margins; uncalibrated fields remain explicitly uncalibrated rather than being treated as a pass.

- [ ] **Step 2: Inspect each original separately**

Open c1, c2, and c3 individually at original detail. For each, answer yes/no for: 2:3 frame; blank 12% title zone; six required RWS symbols; stable non-fall stance; right-third traveler and upper-left light; adult female read; Eternal Star Traveler clothing; hands/face/dog anatomy; no generated text; no forbidden style or motif.

- [ ] **Step 3: Write the pre-screen report**

Use the exact headings below:

```markdown
# 愚者线稿 v1 · 预筛

- 依据：产品定义 v1.0；风格圣经 v0.1 draft-unfrozen；愚者牌面 Hero 规格；愚者线稿 v1 生成包。
- 范围：只淘汰明确不可修候选，不做审美排名，不替代 B 关或用户终审。

## c1

## c2

## c3
```

Under each candidate heading, write exactly six factual lines in this order: `客观检查` with the actual gate result; `结构职责` with yes/no and a named region; `六项符号` with yes/no and every missing symbol or `无`; `安全区与文字` with yes/no and visible evidence; `手脸犬与交叠` with yes/no and a named region; `结论` with either `进入用户挑图` or `淘汰`. The report may contain only observed facts; do not leave empty fields or generic descriptions.

- [ ] **Step 4: Show only qualifying candidates individually**

Display each qualifying original directly in the conversation with its exact path and candidate number. Do not create a ranking and do not use `contact_sheet.py` for the choice. Ask the user to select one candidate or request a prompt-level revision.

- [ ] **Step 5: Handle the user checkpoint**

If the user selects c1, c2, or c3, copy the exact selected candidate path to `assets/02-线稿/愚者-线稿-v1.png`; do not edit or regenerate it. Write `愚者-线稿-v1-选择记录.md` with the selected candidate, user confirmation date, approved path, and the statement that approval only authorizes T2/T6.

If all candidates are rejected, do not copy any approved line art. Record the dominant single failure, revise the generation package, increment to `v2`, and restart Task 5 at `c1` with no candidate used as an edit source.

- [ ] **Step 6: Verify and commit the selection checkpoint**

Run:

```powershell
python -m unittest tests.test_create_fool_composition_guide tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
git diff --check
```

Expected: all tests pass; repository check passes; gate self-test passes; diff check is silent.

After a selection:

```powershell
git add -- 'assets/规格单/愚者-线稿-v1-预筛.md' `
  'assets/规格单/愚者-线稿-v1-选择记录.md' `
  'assets/02-线稿/愚者-线稿-v1.png'
git commit -m "art: approve fool line art v1"
```

Before user selection, commit only the completed pre-screen report and pause at the checkpoint.

---

## Completion Criteria

- `FOOL-RWS-01`, `FOOL-JWS-01`, and `FOOL-COMP-01` exist, are fingerprinted, and pass repository validation.
- T1 generation package names `FOOL-COMP-01` as the only attached image and contains the complete fixed geometry and NOT list.
- c1, c2, and c3 are independent outputs from the same guide and prompt.
- Every qualifying candidate is shown individually; no ranking or contact sheet is used for selection.
- The selected original is copied unchanged to `assets/02-线稿/愚者-线稿-v1.png` and has a user confirmation record.
- No T2/T6 coloring, T7 shard overlay, B gate, remaining-card production, or style-bible freeze is claimed by this plan.
