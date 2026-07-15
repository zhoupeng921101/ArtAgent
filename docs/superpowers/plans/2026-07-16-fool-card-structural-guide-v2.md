# Fool Card Structural Guide v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the ineffective prompt-only vertical compensation with a registered low-position structural guide, then produce and pre-screen one v4 Fool line-art batch.

**Architecture:** Preserve the historical v1 guide and add a separate deterministic v2 renderer whose geometry is directly tested. Register the resulting `FOOL-COMP-02`, switch only the Fool T1 route to it, freeze one v4 prompt, generate three independent originals, and stop at the user-selection checkpoint.

**Tech Stack:** Python 3.12, Pillow, `unittest`, project `repo_check.py` and `gate_check.py`, Codex built-in `gpt-image-2`, Git.

## Global Constraints

- Canvas: 1024×1536 RGB PNG, pure white background, portrait 2:3.
- Card title divider: `y=1352` (about 88% H); the centered area below it must remain completely white.
- Structural-guide face center: `(737, 722)` (about 72% W, 47% H); final generated face acceptance remains 32–48% H.
- Figure envelope: approximately x=58–86% W, y=43–80% H; feet around 80% H; dog around x=78–93% W, y=70–82% H.
- `FOOL-COMP-02` becomes the sole T1 image; `FOOL-COMP-01` stays registered as archived evidence.
- RWS/Jessie references remain T2/T6-only; Time Princess remains excluded from Fool character, clothing, pose, and card composition.
- Never use v1–v3 candidates, v4 candidates, or any prior generated output as a generation input; no chained edits or API/CLI fallback.
- Keep v3's single-weight medium-dark warm-gray line rule near `#6F6873`, about 3–4 px at 1024 px width, and its complete NOT list.

---

### Task 13: Render and Test `FOOL-COMP-02`

**Files:**
- Create: `scripts/create_fool_structural_guide_v2.py`
- Create: `tests/test_create_fool_structural_guide_v2.py`
- Create: `assets/00-参考图/画风/愚者-迎光停步-结构导引-v2.png`

**Interfaces:**
- Consumes: the approved structural-guide design and Pillow.
- Produces: `render_guide(output: Path) -> None` plus exported geometry constants used by tests.

- [ ] **Step 1: Write the failing renderer tests**

The test module must import `WIDTH`, `HEIGHT`, `FACE_CENTER`, `TITLE_TOP`, `FIGURE_BOUNDS`, `DOG_BOUNDS`, and `render_guide`. It must contain these concrete assertions:

```python
def test_geometry_constants_are_the_approved_values(self):
    self.assertEqual((1024, 1536), (WIDTH, HEIGHT))
    self.assertEqual((737, 722), FACE_CENTER)
    self.assertEqual(1352, TITLE_TOP)
    self.assertEqual((594, 660, 881, 1229), FIGURE_BOUNDS)
    self.assertEqual((799, 1075, 952, 1260), DOG_BOUNDS)

def test_output_is_rgb_png_and_title_center_is_white(self):
    render_guide(output)
    with Image.open(output) as image:
        self.assertEqual("PNG", image.format)
        self.assertEqual("RGB", image.mode)
        self.assertEqual((1024, 1536), image.size)
        title_center = image.crop((120, 1365, 904, 1480))
        self.assertEqual(((255, 255), (255, 255), (255, 255)), title_center.getextrema())

def test_face_figure_dog_cliff_and_light_regions_are_drawn(self):
    render_guide(output)
    with Image.open(output) as image:
        for box in ((700, 680, 775, 765), (594, 660, 881, 1229),
                    (799, 1075, 952, 1260), (70, 1050, 950, 1350),
                    (120, 120, 430, 600)):
            crop = image.crop(box)
            white = Image.new("RGB", crop.size, (255, 255, 255))
            self.assertIsNotNone(ImageChops.difference(crop, white).getbbox())
```

- [ ] **Step 2: Run the focused tests and capture RED**

Run: `python -m unittest tests.test_create_fool_structural_guide_v2 -v`

Expected: import failure because `scripts.create_fool_structural_guide_v2` does not exist.

- [ ] **Step 3: Implement the deterministic renderer**

The renderer must export exactly:

```python
WIDTH, HEIGHT = 1024, 1536
FACE_CENTER = (737, 722)
TITLE_TOP = 1352
FIGURE_BOUNDS = (594, 660, 881, 1229)
DOG_BOUNDS = (799, 1075, 952, 1260)
```

Use `Image.new("RGB", ..., (255, 255, 255))` and `ImageDraw`. Draw a 5%-margin front card frame; a divider at `TITLE_TOP`; a closed low compact figure made from a head ellipse centered on `FACE_CENTER`, shoulder/torso/gown polygons, two legs ending near y=1229, two arms, simplified hands, rose, staff and bundle; a separate dog within `DOG_BOUNDS`; a lower-half cliff that ends above `TITLE_TOP`; upper-left light and mid-lower mountains. Use medium warm-gray structure lines and lighter violet-gray auxiliary lines. Do not draw text, coordinates, facial features, hair, decoration, or any pixels in the centered title-safe crop.

- [ ] **Step 4: Generate the canonical PNG and run GREEN**

Run:

```powershell
python scripts/create_fool_structural_guide_v2.py
python -m unittest tests.test_create_fool_structural_guide_v2 tests.test_create_fool_composition_guide -v
git diff --check
```

Expected: all focused tests pass; the PNG is 1024×1536 RGB; diff check is silent.

- [ ] **Step 5: Inspect the PNG and commit**

Open the canonical PNG at original detail and verify the closed figure reads lower and smaller than v1, all required regions are visible, and the title zone is empty. Commit only the renderer, test, and PNG:

```powershell
git add -- 'scripts/create_fool_structural_guide_v2.py' `
  'tests/test_create_fool_structural_guide_v2.py' `
  'assets/00-参考图/画风/愚者-迎光停步-结构导引-v2.png'
git commit -m 'art: add fool structural composition guide v2'
```

### Task 14: Register and Route `FOOL-COMP-02`

**Files:**
- Modify: `assets/01-风格锚/参考图清单.json`
- Modify: `assets/规格单/愚者牌面-规格.md`
- Modify: `scripts/repo_check.py`
- Modify: `tests/test_repo_check.py`

**Interfaces:**
- Consumes: the exact PNG fingerprint from Task 13.
- Produces: repository validation and Fool T1 routing that require `FOOL-COMP-02`.

- [ ] **Step 1: Add a controlled-spec test for the new route and capture RED**

Update the controlled Fool fixture so it contains both historical `FOOL-COMP-01` and active `FOOL-COMP-02`, then add a test that removes only `FOOL-COMP-02` and asserts `repo_check.py` reports the missing token. Run:

`python -m unittest tests.test_repo_check.RepositoryCheckTests.test_controlled_hero_specs_require_registered_reference_ids -v`

Expected: FAIL until the production requirement is changed.

- [ ] **Step 2: Register the new reference with its actual fingerprint**

Append one manifest object with ID `FOOL-COMP-02`, the exact new path, actual SHA-256, width 1024, height 1536, project-owned source, user approval date 2026-07-16, approved T1 blocking use, forbidden use as finished art/style reference, and project-owned rights status. Keep `FOOL-COMP-01` unchanged.

- [ ] **Step 3: Switch the active route without weakening historical evidence**

Change the Fool specification to state:

```markdown
- T1 唯一挂载：`FOOL-COMP-02`。
- `FOOL-COMP-01` 保留为归档构图证据，不再进入后续生成请求。
```

Change `CONTROLLED_HERO_SPEC_REQUIREMENTS` so the Fool tuple requires both IDs and the active-route words `T1`, `唯一挂载`, `归档`, and `T2/T6`.

- [ ] **Step 4: Run GREEN and repository validation**

Run:

```powershell
python -m unittest tests.test_create_fool_structural_guide_v2 tests.test_repo_check -v
python scripts/repo_check.py
git diff --check
```

Expected: all tests and repository validation pass; diff check is silent.

- [ ] **Step 5: Commit the four routing files**

Commit message: `art: register fool structural guide v2`.

### Task 15: Freeze the v4 Generation Package

**Files:**
- Create: `assets/规格单/愚者-线稿-v4-生成包.md`

**Interfaces:**
- Consumes: active `FOOL-COMP-02`, v3 prompt, v3 pre-screen, and approved design.
- Produces: one immutable complete English prompt and v4 candidate names.

- [ ] Record v3 evidence: A-gate passed at 46/34/39, title bands passed, faces remained 22–23%.
- [ ] Name only `FOOL-COMP-02` as the attached image and explicitly forbid `FOOL-COMP-01`, all candidates, and all historical outputs.
- [ ] Preserve the entire v3 subject, clothing, six-symbol, emotion, safety, medium-dark line, allowed-variation, and NOT constraints.
- [ ] Replace prompt-only compensation with: copy the attached guide's low compact closed figure envelope and relative scale exactly; do not normalize, enlarge, or raise the figure; preserve its face/feet/dog/cliff anchors; final face must be 32–48% and title divider 88% with at least 12% blank.
- [ ] Reset names to `愚者-线稿-v4-c1.png`, `c2.png`, `c3.png`; run `repo_check.py` and `git diff --check`; commit only this package with `docs: freeze fool line art v4 structural package`.

### Task 16: Generate Three Independent v4 Candidates

**Files:**
- Create: `assets/02-线稿/愚者-线稿-v4-c1.png`
- Create: `assets/02-线稿/愚者-线稿-v4-c2.png`
- Create: `assets/02-线稿/愚者-线稿-v4-c3.png`

**Interfaces:**
- Consumes: sole `FOOL-COMP-02` and the byte-identical complete v4 prompt.
- Produces: three traceable independent built-in originals.

- [ ] Make exactly three independent Codex built-in `gpt-image-2` calls; attach only `FOOL-COMP-02`; never attach any candidate or prior output.
- [ ] Copy each built-in output unchanged to the exact v4 path; verify PNG, 1024×1536, source/destination SHA-256 equality, and mutual difference.
- [ ] Commit exactly the three PNGs with `art: generate fool line art v4 candidates`; record sources, hashes, prompt fingerprint, failed no-output requests, and process boundaries without ranking or gate claims.

### Task 17: A-Gate, Pre-Screen, and User Checkpoint

**Files:**
- Create: `assets/规格单/愚者-线稿-v4-预筛.md`
- Create after user choice: `assets/规格单/愚者-线稿-v4-选择记录.md`
- Create after user choice: `assets/02-线稿/愚者-线稿-v4.png`

**Interfaces:**
- Consumes: v4 c1/c2/c3 and the frozen Fool specifications.
- Produces: factual qualification results and, after user choice, one unchanged approved line-art original.

- [ ] Run `gate_check.py --type card --config assets/01-风格锚/圣经参数.json` separately; any A-gate FAIL is eliminated.
- [ ] Inspect each original separately for actual 32–48% face center, at least 12% blank title band, all six symbols, right-third/upper-left/lower-half structure, anatomy/intersections, generated text, forbidden motifs, and line-only treatment.
- [ ] Write exactly six factual lines per candidate in the established order and conclude only `进入用户挑图` or `淘汰`; do not rank or call this B gate.
- [ ] Show every qualifying original individually to the user. After selection, copy it byte-for-byte to `愚者-线稿-v4.png`, record the 2026-07-16-or-later user confirmation and T2/T6-only authorization, verify repository/tests, and commit.
- [ ] If no candidate qualifies, stop automatic generation and request either a user-supplied manual structure draft or a new product-level focus-band ruling; do not create v5 automatically.

## Self-Review

- Every approved design requirement maps to a task; the historic guide remains reproducible and the active route is explicit.
- Geometry constants, file paths, reference IDs, version names, prompt routing, tests, and failure stop are consistent.
- No placeholder language remains; the plan stops at user choice and does not claim B-gate, coloring, final art, or style-bible freeze.
