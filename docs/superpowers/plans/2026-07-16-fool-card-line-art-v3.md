# Fool Card Line Art v3 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a third independent Fool line-art batch using the approved data-compensated geometry and higher-contrast single-weight line treatment, then pre-screen it for user selection.

**Architecture:** Freeze one v3 generation package from the approved design, make three independent built-in generations from the same sole composition guide, then apply objective A-gate checks and factual individual-image pre-screening. Failed candidates never become edit inputs; qualifying candidates are shown individually without ranking.

**Tech Stack:** Codex built-in `gpt-image-2`, project Markdown specs, Pillow-based `scripts/gate_check.py`, Git.

## Global Constraints

- Sole T1 reference: `FOOL-COMP-01`.
- Never attach v1/v2/v3 candidates or prior generated outputs as inputs; no chained edits.
- Canvas: 1024×1536 PNG, portrait 2:3.
- Final face acceptance band: 32–48% from top; generation compensation target: 42% H.
- Title divider: 88% H; bottom title-safe band: at least 12% H and completely empty.
- Line: single-weight medium-dark warm gray near `#6F6873`, approximately 3–4 px at 1024 px width, on pure white; no pale hairline, color, texture, gradient, shadow, or pure black.
- Preserve all approved subject, clothing, six-symbol, safety, routing, allowed-variation, and NOT constraints from v2.

---

### Task 10: Freeze the v3 generation package

**Files:**
- Create: `assets/规格单/愚者-线稿-v3-生成包.md`

**Interfaces:**
- Consumes: v2 package, v2 pre-screen, approved v3 design.
- Produces: one complete immutable English generation prompt and v3 candidate names.

- [ ] Copy every unchanged v2 subject/style/routing/NOT requirement into the v3 package.
- [ ] Replace only the failure record and corrective geometry/line wording: target 42% H, hard acceptance 32–48% H, divider 88% H, at least 12% blank band, warm-gray `#6F6873` near 3–4 px, no pale hairline.
- [ ] Reset names to `愚者-线稿-v3-c1.png`, `c2.png`, `c3.png`; explicitly forbid all prior candidates as inputs.
- [ ] Run `python scripts/repo_check.py` and `git diff --check`; both must pass.
- [ ] Commit only the v3 package with `docs: compensate fool line art v3 geometry and contrast`.

### Task 11: Generate three independent v3 candidates

**Files:**
- Create: `assets/02-线稿/愚者-线稿-v3-c1.png`
- Create: `assets/02-线稿/愚者-线稿-v3-c2.png`
- Create: `assets/02-线稿/愚者-线稿-v3-c3.png`

**Interfaces:**
- Consumes: complete v3 prompt and sole `FOOL-COMP-01` guide.
- Produces: three immutable independent original PNGs with traceable hashes.

- [ ] Make exactly three separate built-in `gpt-image-2` calls with the byte-identical prompt and sole guide.
- [ ] Save each built-in source unchanged to its exact v3 candidate path.
- [ ] Verify each is a valid 1024×1536 PNG, source/destination SHA-256 matches, and all three hashes differ.
- [ ] Commit exactly the three PNGs with `art: generate fool line art v3 candidates`.

### Task 12: A-gate and factual pre-screen

**Files:**
- Create: `assets/规格单/愚者-线稿-v3-预筛.md`
- Create after user choice: `assets/规格单/愚者-线稿-v3-选择记录.md`
- Create after user choice: `assets/02-线稿/愚者-线稿-v3.png`

**Interfaces:**
- Consumes: v3 c1/c2/c3 and frozen Fool specifications.
- Produces: factual qualification results and, after user choice, one unchanged approved line-art original.

- [ ] Run `gate_check.py --type card --config assets/01-风格锚/圣经参数.json` separately for c1/c2/c3; any FAIL is eliminated.
- [ ] Inspect each original separately for face band, 12% title band, six symbols, structure, anatomy, generated text, forbidden motifs, and line-only treatment.
- [ ] Write exactly six factual lines per candidate in the established order; conclude only `进入用户挑图` or `淘汰`.
- [ ] Show each qualifying original individually to the user without ranking or contact sheet.
- [ ] After selection, copy the exact chosen file unchanged to `愚者-线稿-v3.png`, record the user confirmation and T2/T6-only authorization, then run repository/gate self-tests and commit.

## Self-review

- All approved v3 requirements map to a task; no placeholders remain.
- File versions, candidate names, geometry values, line values, commands, and commit scopes are consistent across tasks.
- The plan stops at the user selection checkpoint and does not claim B-gate or final art approval.
