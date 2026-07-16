# Fool Card Coloring Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce one user-approved, gate-verified, hand-painted 2D Fool Major Arcana card from the approved v4 line art.

**Architecture:** Use two non-chain stages. First, generate three independent T2 color-and-light studies from the byte-approved line art plus the registered RWS and Jessie references, stop for user color selection, then encode the selected direction as text. Second, generate T6 painterly candidates again from the approved line art and registered references, complete human refinement and A/B/C/D gates, and only then register the finished card.

**Tech Stack:** Codex built-in `gpt-image-2`, local PNG assets, Python 3.12, Pillow, `scripts/gate_check.py`, `scripts/repo_check.py`, `scripts/mockup_compose.py`, Git.

## Global Constraints

- Worktree: `C:\Users\Administrator\Desktop\塔罗方块\其他\塔罗方块设计\.worktrees\fool-card-line-art` on branch `codex/fool-card-line-art`.
- Approved structure original: `assets/02-线稿/愚者-线稿-v4.png`, SHA-256 `75119a25d3d9fbb36d817f1e80d21832b7e7011fd65f6811d5d8113b648c7f0e`.
- Every T2 and T6 candidate starts independently from the approved structure original; never attach any prior candidate or generation output to a later generation request.
- Every generation request attaches exactly these three files: the approved line art, `FOOL-RWS-01`, and `FOOL-JWS-01`.
- Preserve exact `1024×1536` portrait 2:3 card structure, face center at `32–48% H`, at least `5%` critical-detail margins, and a completely empty bottom title-safe band of at least `12% H`.
- Preserve the right-third young female traveler, stable feet, white rose, friendly small dog, travel bundle, cliff, distant mountains, upper-left rising light, unified frame, and approved clothing design.
- No card title, letters, numerals, pseudo-text, watermark, copied competitor composition, Time Princess character/clothing/page design, photoreal face, anime exaggeration, plastic 3D, pure-black outline, gothic horror, gore, five-pointed star, explicit religious emblem, or neon occult sigil.
- The style bible remains `v0.1 draft-unfrozen`; this Fool card is one Hero sample and does not authorize production of the other 21 cards.
- User chooses candidates from direct original previews; agents do not rank candidates and contact sheets do not replace original previews.
- B gate is prompt-isolated and must be executed by a subagent that has not seen any generation prompt.

---

### Task 1: Freeze the T2 Coloring Package

**Files:**
- Create: `assets/规格单/愚者-上色-v1-生成包.md`
- Verify: `assets/02-线稿/愚者-线稿-v4.png`
- Verify: `assets/01-风格锚/参考图清单.json`

**Interfaces:**
- Consumes: approved line-art SHA-256, `FOOL-RWS-01`, `FOOL-JWS-01`, T2 template, approved coloring design.
- Produces: one frozen prompt whose UTF-8 text is reused without changes for T2 c1–c3.

- [ ] **Step 1: Verify the three inputs before writing the package**

Run:

```powershell
Get-FileHash 'assets/02-线稿/愚者-线稿-v4.png' -Algorithm SHA256
$m = Get-Content -Raw -Encoding UTF8 'assets/01-风格锚/参考图清单.json' | ConvertFrom-Json
$m.references | Where-Object { $_.id -in @('FOOL-RWS-01','FOOL-JWS-01') } | Select-Object id,path,sha256
```

Expected: line-art hash is `75119a25d3d9fbb36d817f1e80d21832b7e7011fd65f6811d5d8113b648c7f0e`; both reference records resolve to existing files with registered hashes.

- [ ] **Step 2: Write the generation package with this exact prompt**

```text
Color the attached CURRENT APPROVED FINAL LINE ART for The Fool Major Arcana as a premium hand-painted 2D casual-mobile card illustration. Image 1 is the immutable structure original: preserve its exact card frame, silhouette, proportions, placements, safe zones and layer boundaries. Image 2 is FOOL-RWS-01 and may guide only the recognition relationship among the traveler, real white rose, friendly small dog, travel bundle, cliff, distant mountains and rising light; do not copy its person, clothing, pose details or full composition. Image 3 is FOOL-JWS-01 and may guide only soft painted shapes, mature approachable facial treatment, restrained warm light and genuinely quiet areas; do not copy its character identity or full composition.

Palette and lighting: create a low-saturation blue-violet dawn atmosphere with gray-violet distant mountains and light mist. The traveler wears a moon-cream long tunic, a muted gray-violet short mantle, practical warm brown-gray short boots and a travel bundle with only minimal soft-gold piping. Keep the real white rose clearly white. Render the small dog in warm ivory or light gray-brown so it separates from the tunic. Separate the feet from the cliff using sage-gray and violet-gray values. Use one gentle warm upper-left rising light, restrained rim light, soft short scene shadows and atmospheric depth. Soft gold is scarce and appears only in the rising light, tiny clothing piping and restrained frame light; never make it metallic UI chrome.

Detail hierarchy: highest finish on face, both hands, white rose and dog; medium finish on clothing and cliff; simplified quiet background. Keep the emotion calm curiosity, trust, healing mystery and a hopeful new beginning, never danger. Preserve the approved right-third young female traveler looking toward the upper-left light with both feet stable. Preserve the approved cream long tunic, low-saturation violet short mantle, minimal soft-gold piping and practical short boots.

Geometry: exact 1024×1536 portrait 2:3; preserve every approved contour and relative anchor from Image 1; face center stays within y=32–48% H; title divider stays at y=88% H; no illustration, texture, ornament or mark below it; bottom title-safe band remains completely empty and occupies at least 12% H; face, both hands, white rose, dog head and traveler-cliff relationship stay at least 5% from trim; no crop, no silhouette growth, no moved figure, no shifted frame, no expanded clothing, no perspective distortion.

Rendering: elegant hand-painted 2D illustration with soft controlled edges, gentle opaque color shapes, selective small brush detail and atmospheric depth. Retain readable line structure without pure-black outlines. The card must remain legible when reduced to a central home-screen collection card.

NOT: no redesign, no extra ornament, no added celestial symbol, no generated card title, no letters, no numerals, no pseudo-text, no watermark, no photoreal face, no anime exaggeration, no plastic 3D, no candy gloss, no pure-black outline, no large high-saturation purple field, no neon, no lens flare, no gothic horror, no gore, no fall or near-fall pose, no aggressive dog, no five-pointed star, no explicit religious emblem, no occult magic circle, no copied RWS character design or full composition, no copied Jessie character identity or full composition, no Time Princess character, clothing, logo or page design.

Before finalizing, verify that the approved structure has not moved, all six recognition elements remain visible, the face remains in the approved band, the title-safe band remains blank, and no text-like mark exists anywhere.
```

- [ ] **Step 3: Verify package completeness**

Run:

```powershell
rg -n "CURRENT APPROVED FINAL LINE ART|FOOL-RWS-01|FOOL-JWS-01|1024×1536|32–48%|12% H|5%|no generated card title|no Time Princess" 'assets/规格单/愚者-上色-v1-生成包.md'
git diff --check
```

Expected: every required token is found; `git diff --check` produces no errors.

- [ ] **Step 4: Commit the frozen package**

```powershell
git add -- 'assets/规格单/愚者-上色-v1-生成包.md'
git commit -m "docs: freeze fool coloring v1 package"
```

Expected: one commit containing only the generation package.

---

### Task 2: Generate Three Independent T2 Candidates

**Files:**
- Create: `assets/03-候选/愚者-上色-v1-c1.png`
- Create: `assets/03-候选/愚者-上色-v1-c2.png`
- Create: `assets/03-候选/愚者-上色-v1-c3.png`

**Interfaces:**
- Consumes: frozen prompt from Task 1 and exactly the three registered source images.
- Produces: three independently generated PNG originals with unique hashes.

- [ ] **Step 1: Generate c1 from the approved original**

Use Codex built-in `gpt-image-2` once with the exact frozen prompt and these exact image paths, in this order:

```text
assets/02-线稿/愚者-线稿-v4.png
assets/00-参考图/画风/RWS-愚者-符号参考.png
assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png
```

Save the untouched output as `assets/03-候选/愚者-上色-v1-c1.png`.

- [ ] **Step 2: Generate c2 independently**

Repeat the same built-in generation call from the same three source images and exact frozen prompt. Do not attach c1. Save the untouched output as `assets/03-候选/愚者-上色-v1-c2.png`.

- [ ] **Step 3: Generate c3 independently**

Repeat the same built-in generation call from the same three source images and exact frozen prompt. Do not attach c1 or c2. Save the untouched output as `assets/03-候选/愚者-上色-v1-c3.png`.

- [ ] **Step 4: Verify PNG identity, dimensions and independence**

Run:

```powershell
@'
from pathlib import Path
from PIL import Image
import hashlib

paths = [Path(f"assets/03-候选/愚者-上色-v1-c{i}.png") for i in range(1, 4)]
hashes = []
for path in paths:
    with Image.open(path) as image:
        print(path.name, image.size, image.mode)
    hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
print("unique_hashes", len(set(hashes)))
assert all(Image.open(path).size == (1024, 1536) for path in paths)
assert len(set(hashes)) == 3
'@ | python -
```

Expected: all three images are `(1024, 1536)` and `unique_hashes 3`. If the built-in channel returns a different portrait resolution, preserve the untouched originals, record the actual dimensions, and apply the documented built-in-channel size exception rather than resampling them silently.

- [ ] **Step 5: Commit the untouched candidates**

```powershell
git add -- 'assets/03-候选/愚者-上色-v1-c1.png' 'assets/03-候选/愚者-上色-v1-c2.png' 'assets/03-候选/愚者-上色-v1-c3.png'
git commit -m "art: generate fool coloring v1 candidates"
```

Expected: one commit containing only the three untouched image outputs.

---

### Task 3: Pre-Screen T2 and Stop for User Color Selection

**Files:**
- Create: `assets/规格单/愚者-上色-v1-预筛.md`
- Inspect: `assets/03-候选/愚者-上色-v1-c1.png`
- Inspect: `assets/03-候选/愚者-上色-v1-c2.png`
- Inspect: `assets/03-候选/愚者-上色-v1-c3.png`

**Interfaces:**
- Consumes: three untouched T2 candidates.
- Produces: factual pass/return records and a set of direct original previews; no ranking.

- [ ] **Step 1: Run objective A-gate probes on every candidate**

```powershell
$files = 1..3 | ForEach-Object { "assets/03-候选/愚者-上色-v1-c$_.png" }
foreach ($f in $files) {
  python scripts/gate_check.py $f --type card --config 'assets/01-风格锚/圣经参数.json'
}
```

Expected: dimensions and calibrated checks report individually; uncalibrated checks say `SKIP`, not invented PASS values.

- [ ] **Step 2: Inspect all three originals at full resolution**

For each original, record only visible facts for:

```text
structure preserved; six RWS elements visible; title band blank; face band; 5% margins;
no text-like mark; face/hands/dog/rose integrity; hand-painted 2D; no plastic 3D;
no prohibited symbol; no copied reference identity or composition.
```

Return only candidates with a fatal failure. Do not rank the survivors.

- [ ] **Step 3: Write the pre-screen record**

For each c1–c3, use this exact checklist and replace each choice with the observed result rather than leaving an empty field:

```markdown
## c1
- 结论：保留或退回（二选一）
- A 关事实：逐行记录脚本报告的尺寸、每项已校准 PASS/FAIL 与每项未校准 SKIP
- 结构：是或否（二选一）｜区域：写出实际可见区域｜依据：愚者规格 §2–3；S-14
- 六项符号：是或否（二选一）｜区域：逐项写出旅人、白玫瑰、小犬、包袱、悬崖、远山／柔光的位置｜依据：愚者规格 §3
- 标题与文字：是／否｜区域：底部标题带／全图｜依据：愚者规格 §2；S-10；S-14
- 手绘工艺：是或否（二选一）｜区域：写出实际可见区域｜依据：S-03
- AI 硬伤：是或否（二选一）｜区域：写出实际可见区域；没有则写“无”｜依据：审查框架 §2、§4

## c2
- 结论：保留或退回（二选一）
- A 关事实：逐行记录脚本报告的尺寸、每项已校准 PASS/FAIL 与每项未校准 SKIP
- 结构：是或否（二选一）｜区域：写出实际可见区域｜依据：愚者规格 §2–3；S-14
- 六项符号：是或否（二选一）｜区域：逐项写出旅人、白玫瑰、小犬、包袱、悬崖、远山／柔光的位置｜依据：愚者规格 §3
- 标题与文字：是／否｜区域：底部标题带／全图｜依据：愚者规格 §2；S-10；S-14
- 手绘工艺：是或否（二选一）｜区域：写出实际可见区域｜依据：S-03
- AI 硬伤：是或否（二选一）｜区域：写出实际可见区域；没有则写“无”｜依据：审查框架 §2、§4

## c3
- 结论：保留或退回（二选一）
- A 关事实：逐行记录脚本报告的尺寸、每项已校准 PASS/FAIL 与每项未校准 SKIP
- 结构：是或否（二选一）｜区域：写出实际可见区域｜依据：愚者规格 §2–3；S-14
- 六项符号：是或否（二选一）｜区域：逐项写出旅人、白玫瑰、小犬、包袱、悬崖、远山／柔光的位置｜依据：愚者规格 §3
- 标题与文字：是／否｜区域：底部标题带／全图｜依据：愚者规格 §2；S-10；S-14
- 手绘工艺：是或否（二选一）｜区域：写出实际可见区域｜依据：S-03
- AI 硬伤：是或否（二选一）｜区域：写出实际可见区域；没有则写“无”｜依据：审查框架 §2、§4
```

- [ ] **Step 4: Commit the factual pre-screen**

```powershell
git add -- 'assets/规格单/愚者-上色-v1-预筛.md'
git commit -m "docs: pre-screen fool coloring v1 candidates"
```

Expected: one commit containing only the pre-screen record.

- [ ] **Step 5: Present direct original previews and stop**

Show each surviving image directly at its absolute path with neutral labels `c1`, `c2`, `c3`. State that the choice freezes only palette, light, value separation and background density. Ask the user to choose one candidate. Do not continue to T6 until the user selects.

---

### Task 4: Register the Selected T2 Direction

**Files:**
- Create: `assets/规格单/愚者-上色-v1-选择记录.md`

**Interfaces:**
- Consumes: the user's explicit candidate selection and the selected file's actual SHA-256.
- Produces: four literal fields used as the only T6 color-direction source: `palette_anchor`, `light_anchor`, `value_anchor`, `density_anchor`.

- [ ] **Step 1: Verify the selected source hash**

```powershell
$userChoice = 'c1' # 当且仅当用户选择 c2 或 c3 时，将本行字面值改成 c2 或 c3
$selectedPath = "assets/03-候选/愚者-上色-v1-$userChoice.png"
Get-FileHash $selectedPath -Algorithm SHA256
```

Expected: one actual SHA-256 value for the untouched file explicitly named by the user.

- [ ] **Step 2: Write the selection record**

Record the user date, selected filename, actual hash, and these four fields as complete literal sentences derived only from the visible selected image:

```text
palette_anchor: the exact dominant environment, tunic, mantle, dog, cliff and soft-gold color roles.
light_anchor: the exact direction, warmth, edge-light restraint and shadow softness.
value_anchor: the exact traveler/background and dog/tunic separation.
density_anchor: the exact face/hands/rose/dog priority and quiet-background treatment.
```

Also state: the selected image is a T2 direction reference only, is not a finished asset, and must not be attached as a T6 edit source.

- [ ] **Step 3: Commit the selection evidence**

```powershell
git add -- 'assets/规格单/愚者-上色-v1-选择记录.md'
git commit -m "docs: select fool coloring direction"
```

---

### Task 5: Freeze and Generate T6 Painterly Candidates

**Files:**
- Create: `assets/规格单/愚者-牌面-v1-生成包.md`
- Create: `assets/03-候选/愚者-牌面-v1-c1.png`
- Create: `assets/03-候选/愚者-牌面-v1-c2.png`
- Create: `assets/03-候选/愚者-牌面-v1-c3.png`

**Interfaces:**
- Consumes: approved line art, registered RWS/Jessie references, and the four literal text anchors from Task 4.
- Produces: one frozen T6 prompt and three independent painterly candidates.

- [ ] **Step 1: Write the T6 package from controlled inputs**

Read the frozen prompt verbatim from `assets/规格单/愚者-上色-v1-生成包.md`. Copy it into the T6 package, replace only its `Palette and lighting` and `Detail hierarchy` paragraphs with the four literal anchors from `assets/规格单/愚者-上色-v1-选择记录.md`, retain every geometry/preserve/NOT paragraph verbatim, and add this exact finish paragraph:

```text
Finish to premium first-party casual-mobile Hero-sample quality: refined but natural face and hands, a botanically readable real white rose, anatomically coherent friendly dog, clean garment overlaps, controlled painterly edges, atmospheric separation across cliff, traveler, mountains and dawn, and a unified hand-painted frame. Preserve enough line structure for clarity but integrate it into painted edges. Do not add micro-decoration or sharpen the quiet background.
```

Verify that the package contains all four literal anchor field values and contains no unresolved template marker.

- [ ] **Step 2: Commit the frozen T6 package**

```powershell
git add -- 'assets/规格单/愚者-牌面-v1-生成包.md'
git commit -m "docs: freeze fool card v1 painterly package"
```

- [ ] **Step 3: Generate c1–c3 independently**

Make three separate built-in `gpt-image-2` calls. Each call uses the exact frozen T6 prompt and exactly these original image paths: `assets/02-线稿/愚者-线稿-v4.png`, `assets/00-参考图/画风/RWS-愚者-符号参考.png`, and `assets/00-参考图/画风/Jessie-We-Give-Thee-Thanks-绘本参考.png`. Never attach a T2 candidate or earlier T6 output. Save untouched outputs as the three declared T6 paths.

- [ ] **Step 4: Verify dimensions and unique hashes**

Run:

```powershell
@'
from pathlib import Path
from PIL import Image
import hashlib

paths = [Path(f"assets/03-候选/愚者-牌面-v1-c{i}.png") for i in range(1, 4)]
hashes = []
for path in paths:
    with Image.open(path) as image:
        print(path.name, image.size, image.mode)
    hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
print("unique_hashes", len(set(hashes)))
assert len(set(hashes)) == 3
'@ | python -
```

Expected: three portrait images, three unique hashes, and no silent resampling. Record actual built-in-channel dimensions if they differ from `1024×1536`.

- [ ] **Step 5: Commit the untouched T6 candidates**

```powershell
git add -- 'assets/03-候选/愚者-牌面-v1-c1.png' 'assets/03-候选/愚者-牌面-v1-c2.png' 'assets/03-候选/愚者-牌面-v1-c3.png'
git commit -m "art: generate fool card v1 painterly candidates"
```

---

### Task 6: Pre-Screen T6 and Select the Refinement Original

**Files:**
- Create: `assets/规格单/愚者-牌面-v1-预筛.md`
- Create after user choice: `assets/规格单/愚者-牌面-v1-选择记录.md`

**Interfaces:**
- Consumes: three untouched T6 candidates and user selection.
- Produces: one explicitly approved current refinement original with a recorded hash.

- [ ] **Step 1: Run A-gate probes and full-resolution visual checks**

For each T6 c1–c3, run:

```powershell
python scripts/gate_check.py 'assets/03-候选/愚者-牌面-v1-c1.png' --type card --config 'assets/01-风格锚/圣经参数.json'
python scripts/gate_check.py 'assets/03-候选/愚者-牌面-v1-c2.png' --type card --config 'assets/01-风格锚/圣经参数.json'
python scripts/gate_check.py 'assets/03-候选/愚者-牌面-v1-c3.png' --type card --config 'assets/01-风格锚/圣经参数.json'
```

Then inspect each original and record, without ranking: structure preservation; all six RWS elements; blank 12% title band; face in 32–48%; 5% margins; no text-like marks; face, hands, dog, rose and feet integrity; hand-painted 2D; no prohibited symbol; atmospheric separation across cliff/traveler/mountains/dawn; consistent painted edges; and legibility at home-card scale.

- [ ] **Step 2: Commit the T6 pre-screen**

```powershell
git add -- 'assets/规格单/愚者-牌面-v1-预筛.md'
git commit -m "docs: pre-screen fool card v1 candidates"
```

- [ ] **Step 3: Show surviving originals and stop for user selection**

Display each survivor directly. Ask the user to select the base for refinement; do not infer a winner.

- [ ] **Step 4: Record the selected current original**

After selection, record filename, hash, approval date, visible strengths, and any user-requested single-point refinements. State explicitly that this is the current original for T8, not yet the final card.

- [ ] **Step 5: Commit the selection record**

```powershell
git add -- 'assets/规格单/愚者-牌面-v1-选择记录.md'
git commit -m "docs: select fool card refinement original"
```

---

### Task 7: Refine, Gate and Isolate-Review the Selected Card

**Files:**
- Create or receive: `assets/03-候选/愚者-牌面-v2.png`
- Create: `assets/规格单/愚者-牌面-v2-精修记录.md`
- Create: `assets/规格单/愚者-牌面-v2-评审包.md`
- Create: `assets/规格单/愚者-牌面-v2-B关评审.md`

**Interfaces:**
- Consumes: user-selected current original and at most one clearly bounded T8 change per generation request.
- Produces: a refined candidate with A-gate evidence and an isolated B-gate decision.

- [ ] **Step 1: Perform refinement without chained edits**

If the user manually refines the image, preserve their returned file byte-for-byte as `愚者-牌面-v2.png` and record their changes. If generation refinement is requested, each T8 call must attach the current user-approved original, name exactly one target region and one change, and preserve every other region. Never use an unapproved intermediate output as the next source.

- [ ] **Step 2: Run A gate on the refined file**

```powershell
python scripts/gate_check.py 'assets/03-候选/愚者-牌面-v2.png' --type card --config 'assets/01-风格锚/圣经参数.json'
python scripts/repo_check.py
python -m unittest discover -s tests -v
```

Expected: calibrated A-gate checks PASS, uncalibrated checks SKIP, repository check passes, all tests pass. Any calibrated FAIL stops before B gate.

- [ ] **Step 3: Write the prompt-hidden B-gate review package**

Include only absolute paths to the refined candidate, style bible, Fool specification, technique library, review framework and `art-direction.md` §4. Do not include or mention any generation prompt, T2/T6 package, candidate ranking or generation history.

- [ ] **Step 4: Dispatch an isolated review subagent**

The subagent must not inherit generation-prompt context. Require the exact `docs/review-framework.md` §7 report format, each relevant B-axis as yes/no with a named region and clause number, and at most two core improvements.

- [ ] **Step 5: Resolve B-gate findings**

P0/P1 findings return to Step 1 with a new approved-original decision. P2 findings are documented for user/manual cleanup. A clean or user-accepted conditional result proceeds to Task 8.

- [ ] **Step 6: Commit refinement and gate evidence**

```powershell
git add -- 'assets/03-候选/愚者-牌面-v2.png' 'assets/规格单/愚者-牌面-v2-精修记录.md' 'assets/规格单/愚者-牌面-v2-评审包.md' 'assets/规格单/愚者-牌面-v2-B关评审.md'
git commit -m "art: refine and review fool card"
```

---

### Task 8: Complete C/D Gates and Register the Finished Fool Card

**Files:**
- Create: `assets/05-整屏样机/愚者-牌面-v2-首页样机.png`
- Create: `assets/05-整屏样机/愚者-牌面-v2-真机对标.png`
- Create: `assets/04-成品/愚者-牌面-v2.png`
- Modify: `assets/台账.md`

**Interfaces:**
- Consumes: A-pass/B-pass refined candidate, current home-card module, registered benchmark image, and user device review.
- Produces: the final card asset and complete ledger evidence.

- [ ] **Step 1: Compose C-gate same-family and home-screen mockups**

Place the refined card into the central home-card position at the target `1170×2532` screen size without changing the source art. Check unified frame, title-safe area, card shrink-legibility, star-crystal compatibility and soft-gold role against the home card and restoration panel.

- [ ] **Step 2: Compose the D-gate benchmark view**

First list `assets/00-参考图/对标/`. If it still contains only `.gitkeep`, record D gate as `待真实对标图`, stop before finished-directory registration, and ask the user to provide or approve one benchmark screenshot. When an approved benchmark exists, run:

```powershell
$bench = Get-ChildItem 'assets/00-参考图/对标' -File | Where-Object Name -ne '.gitkeep' | Select-Object -First 1 -ExpandProperty FullName
if (-not $bench) { throw 'No approved benchmark screenshot is registered' }
python scripts/mockup_compose.py 'assets/05-整屏样机/愚者-牌面-v2-首页样机.png' --bench $bench -o 'assets/05-整屏样机/愚者-牌面-v2-真机对标.png'
```

Expected: one side-by-side PNG made from the approved mockup and registered benchmark; no fabricated D-gate pass.

- [ ] **Step 3: Obtain user true-device final approval**

Show the source candidate, home mockup and benchmark comparison. Ask the user to inspect title space, character/rose/dog recognition, brightness and visual fatigue on the target device. Record the user's explicit approval; do not substitute the B-gate result.

- [ ] **Step 4: Copy the approved bytes into the finished directory**

```powershell
Copy-Item -LiteralPath 'assets/03-候选/愚者-牌面-v2.png' -Destination 'assets/04-成品/愚者-牌面-v2.png'
Get-FileHash 'assets/03-候选/愚者-牌面-v2.png','assets/04-成品/愚者-牌面-v2.png' -Algorithm SHA256
```

Expected: source and finished file hashes are byte-identical.

- [ ] **Step 5: Add the complete ledger row**

Record asset name/version, specification, all three references, A/B/C/D results, human refinement, final user approval date, finished path, SHA-256 and the statement that this one Hero sample does not freeze the style bible by itself.

- [ ] **Step 6: Run the completion audit**

```powershell
python scripts/repo_check.py
python -m unittest discover -s tests -v
python scripts/gate_check.py 'assets/04-成品/愚者-牌面-v2.png' --type card --config 'assets/01-风格锚/圣经参数.json'
git diff --check
git status --short
```

Expected: repository check passes, all tests pass, calibrated card gates pass, no whitespace error, and only the intended final registration changes remain.

- [ ] **Step 7: Commit the finished Fool card**

```powershell
git add -- 'assets/05-整屏样机/愚者-牌面-v2-首页样机.png' 'assets/05-整屏样机/愚者-牌面-v2-真机对标.png' 'assets/04-成品/愚者-牌面-v2.png' 'assets/台账.md'
git commit -m "art: finalize fool card hero sample"
```

Expected: one final commit containing the approved finished card, mockups and ledger evidence.
