# Rebuild Tarot Block Blast Design/Art Repository Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Safely retire the old design layer and rebuild this repository around the approved “温柔星夜” classic 8×8 Block Blast plus 22-card Major Arcana restoration product.

**Architecture:** Preserve Git history, production scripts, the Codex art skill, and large raw reference libraries; replace every active product, visual, prompt, review, specification, and ledger source with a small hierarchy whose authority is `产品定义 → 风格圣经 → 规格单 → 台账`. Add an automated repository checker so stale decisions, broken links, uncalibrated parameters presented as final, and missing required files fail verification.

**Tech Stack:** Markdown, JSON, Python 3.12 standard library, Pillow-backed existing scripts, Git, PowerShell on Windows 10.

## Global Constraints

- Approved design spec: `docs/superpowers/specs/2026-07-14-tarot-block-blast-design-reset-design.md`.
- Scope is design/art production only; do not create Unity, game runtime, backend, or store-integration code.
- Preserve `scripts/`, `.agents/skills/game-ui-art/`, Git history, and raw libraries/archives under `assets/`; raw libraries must remain outside version control.
- Product facts: overseas iOS/Android, women 18–35, 2–4 person team, classic 8×8 endless Block Blast, no rotation, pure out-of-match tarot theme.
- Meta facts: 22 Major Arcana in Rider–Waite–Smith order, deterministic stardust, linear Fool-to-World journey, 12–16 crystal shards per card, 8–10 week completion target.
- Monetization: opt-in rewarded ads only; purchases are cosmetic only; no forced ads, paid progression, premium currency, pass, gacha, narrative cast, room decoration, or personalized divination in v1.
- Visual facts: 温柔星夜, card-first home, twilight-velvet board, soft 2.5D UI chrome, hand-painted 2D tarot cards, provisional palette from spec §7.2.
- Never invent calibrated gate thresholds. The v0.1 Bible and JSON must state `draft-unfrozen`; palette and density remain provisional/uncalibrated until the four hero assets and external review exist.
- Use `apply_patch` for content edits and tracked-file deletion. Do not recursively delete or move raw material directories.
- Do not stage or commit `assets/时光公主/`, unpacked libraries, `*.rar`, or `.superpowers/brainstorm/`.

---

## File Map

### Active sources to create or replace

- `AGENTS.md` — project entry point, role, fixed product decisions, production rules, and directory map.
- `README.md` — short non-technical orientation and next milestone.
- `docs/产品定义.md` — sole product/gameplay/economy/UI authority.
- `docs/art-direction.md` — art-director charter, four gates, freeze rules, and specification template.
- `docs/prompts.md` — gpt-image-2 assembly rules and asset-specific prompt templates.
- `docs/review-framework.md` — candidate pre-screen, isolated B gate, first-impression test, and report format.
- `docs/技法库.md` — empty reusable-technique registry with a card template; no old project judgments.
- `docs/视觉元素库.md` — RWS Major Arcana symbol dictionary and gentle-redraw safety rules for the new direction.
- `.agents/skills/game-ui-art/SKILL.md` — Codex adapter pointing only to new active sources.
- `assets/01-风格锚/风格锚.md` — provisional English generation anchor and reference-selection rules.
- `assets/01-风格锚/风格圣经.md` — v0.1 draft clauses S-01 through S-15.
- `assets/01-风格锚/圣经参数.json` — machine-readable draft metadata; calibrated checks omitted.
- `assets/规格单/愚者牌面-规格.md` — first tarot hero specification.
- `assets/规格单/首页卡牌模块-规格.md` — home hero module specification.
- `assets/规格单/基础棋盘套件-规格.md` — board/tile/HUD hero specification.
- `assets/规格单/结算修复面板-规格.md` — result/restoration hero specification.
- `assets/台账.md` — empty production ledger and exact entry template.
- `.gitignore` — raw libraries, archives, and visual-companion output exclusions.

### Validation files to add

- `scripts/repo_check.py` — active-source link, legacy-term, required-file, ignore-rule, and draft-config checker.
- `tests/test_repo_check.py` — isolated temporary-repository tests for the checker.

### Old active sources to remove

- `设计文档/裁决方案.md`
- `设计文档/辩论记录.md`
- `设计文档/对标调研-原始材料.md`
- `设计文档/对标组合-推荐稿.md`
- `docs/chatgpt-web.md`

Move the dated market research to `docs/研究归档/市场调研-塔罗题材女性向消除-2026-07.md`; archive status must be stated at its top, and no active document may cite it as binding law.

---

### Task 1: Capture the Pre-Reset State and Establish the Rebuild Branch

**Files:**
- Preserve: all current tracked/staged design files
- Preserve untracked on disk only: `assets/时光公主/`, `assets/switchcraft-解包素材.rar`, unpacked raw libraries
- Include in snapshot: `docs/superpowers/plans/2026-07-15-rebuild-design-art-repository.md`

**Interfaces:**
- Consumes: approved spec commit `77946f23` and current dirty index/worktree.
- Produces: recoverable branch `codex/archive-pre-reset-20260715` and active branch `codex/rebuild-design-repository`.

- [ ] **Step 1: Record the current state without changing it**

Run:

```powershell
git -c core.quotepath=false status --short --branch
git log -3 --oneline --decorate
```

Expected: current branch contains commit `77946f23`; status may contain old design deletions, staged `.agents`, raw assets, and `.superpowers/`.

- [ ] **Step 2: Create the archive branch**

Run:

```powershell
git switch -c codex/archive-pre-reset-20260715
```

Expected: `Switched to a new branch 'codex/archive-pre-reset-20260715'`.

- [ ] **Step 3: Remove raw libraries and archives from the index without deleting their files**

Run each command only when its path appears as staged:

```powershell
git restore --staged -- "assets/时光公主"
git restore --staged -- "assets/switchcraft-解包素材.rar"
```

Also unstage any path matched by `assets/*-解包素材/` or `*.rar`; never use `Remove-Item` on these paths.

Expected: raw paths change from `A` to `??` or disappear if already ignored; files remain on disk.

- [ ] **Step 4: Stage only tracked design state, the Codex skill, and this plan**

Run:

```powershell
git add -u
git add -- ".agents/skills/game-ui-art/SKILL.md" "docs/superpowers/plans/2026-07-15-rebuild-design-art-repository.md"
git -c core.quotepath=false diff --cached --name-only
```

Expected: no `assets/时光公主/`, unpacked library, `.rar`, or `.superpowers/brainstorm/` path appears.

- [ ] **Step 5: Commit the archive snapshot**

Run:

```powershell
git commit -m "chore: archive pre-reset design state"
```

Expected: commit succeeds and the raw libraries remain untracked on disk.

- [ ] **Step 6: Create the active rebuild branch**

Run:

```powershell
git switch -c codex/rebuild-design-repository
git branch --show-current
```

Expected: `codex/rebuild-design-repository`.

---

### Task 2: Ignore Raw Material and Scaffold the Clean Active Tree

**Files:**
- Modify: `.gitignore`
- Create: `docs/研究归档/.gitkeep`
- Create: `assets/00-参考图/画风/.gitkeep`
- Create: `assets/00-参考图/对标/.gitkeep`
- Create: `assets/规格单/.gitkeep`
- Create: `assets/02-线稿/.gitkeep`
- Create: `assets/03-候选/.gitkeep`
- Create: `assets/04-成品/.gitkeep`
- Create: `assets/05-整屏样机/.gitkeep`
- Remove with `apply_patch`: the five old active design files listed in File Map
- Move: `docs/市场调研-塔罗题材女性向消除.md` → `docs/研究归档/市场调研-塔罗题材女性向消除-2026-07.md`

**Interfaces:**
- Consumes: archive branch from Task 1.
- Produces: a clean directory skeleton and reliable raw-material exclusions used by all later tasks.

- [ ] **Step 1: Extend `.gitignore` with exact exclusions**

Append these entries, preserving existing unpacked-library rules:

```gitignore
# Additional raw reference libraries and archives
assets/时光公主/
*.rar

# Browser-based brainstorming output
.superpowers/brainstorm/
```

- [ ] **Step 2: Create the tracked empty-directory markers**

Use `apply_patch` to add each `.gitkeep` listed above as a zero-content file.

- [ ] **Step 3: Archive the dated market research**

Move the file with a single-file `Move-Item -LiteralPath` operation. Add this exact notice immediately below its title:

```markdown
> 归档资料：保留 2026-07 调研背景，不是当前产品、玩法或视觉裁决的事实源。
```

- [ ] **Step 4: Delete obsolete active design documents**

Use `apply_patch` delete operations for:

```text
设计文档/裁决方案.md
设计文档/辩论记录.md
设计文档/对标调研-原始材料.md
设计文档/对标组合-推荐稿.md
docs/chatgpt-web.md
```

Do not delete the `设计文档/` directory recursively; let Git leave it absent when empty.

- [ ] **Step 5: Verify scaffold and ignore behavior**

Run:

```powershell
git check-ignore -v "assets/时光公主/150350.png"
git check-ignore -v "assets/switchcraft-解包素材.rar"
git check-ignore -v ".superpowers/brainstorm/126-1784041382/content/visual-style.html"
Get-ChildItem "assets/00-参考图","assets/规格单","assets/05-整屏样机" -Force
```

Expected: all three example paths are ignored; each new directory contains `.gitkeep`.

- [ ] **Step 6: Commit the clean skeleton**

Run:

```powershell
git add -- .gitignore docs assets 设计文档
git commit -m "chore: scaffold clean design repository"
```

Expected: only scaffold, archive move, and obsolete-document deletion are committed.

---

### Task 3: Rebuild the Product Entry Points and Source-of-Truth Contract

**Files:**
- Modify: `AGENTS.md`
- Modify: `README.md`
- Create: `docs/产品定义.md`
- Modify: `.agents/skills/game-ui-art/SKILL.md`

**Interfaces:**
- Consumes: approved spec §§1–6 and directory skeleton from Task 2.
- Produces: product and workflow entry points that every later art document cites.

- [ ] **Step 1: Rewrite `docs/产品定义.md` as the highest product authority**

Use these exact top-level sections and facts:

```markdown
# 产品定义
## 1. 产品定位
## 2. 固定规则：经典 8×8 Block Blast
## 3. 核心循环
## 4. 22 张大阿卡那修复
## 5. 星尘经济原则
## 6. 页面架构
## 7. 广告与内购边界
## 8. 首版非目标
## 9. 成功指标与待原型校准项
```

Copy all approved facts from spec §§1–6 without introducing numeric stardust costs. State RWS ordering explicitly: Strength VIII, Justice XI. State that final score-to-stardust values require a playable prototype and are not part of this repository.

- [ ] **Step 2: Rewrite `AGENTS.md` as the operational entry point**

It must contain:

- project summary and quality target;
- fixed product decisions from Global Constraints;
- authority order `产品定义 → 风格圣经 → 规格单 → 台账`;
- mandatory pre-task reads: `docs/产品定义.md`, `docs/art-direction.md`, `docs/prompts.md`, `docs/review-framework.md`, `docs/技法库.md`;
- pipeline and four hero assets;
- gpt-image-2 white-background, no chain-edit, reference-first, no generated card-title rules;
- isolated B-gate discipline;
- new directory map and filename pattern;
- explicit prohibition on reviving old order gameplay, old “寻找碎片” chain, or old style clauses without a new product decision.

- [ ] **Step 3: Rewrite `README.md` for a new collaborator**

Keep it under 120 lines. Lead with the outcome: this is a design/art production repository for a classic Block Blast game whose out-of-match meta restores 22 Major Arcana cards. Include “current milestone: v0.1 legislation and four hero assets”, quick commands for starting a spec, generating a candidate, running a gate, and recording a final asset.

- [ ] **Step 4: Rewrite the Codex art skill adapter**

`.agents/skills/game-ui-art/SKILL.md` must point only to:

```text
AGENTS.md
docs/产品定义.md
docs/art-direction.md
docs/prompts.md
docs/review-framework.md
docs/技法库.md
```

Retain the Codex native image-generation path and isolated B-gate instruction. Remove the deleted `docs/chatgpt-web.md` reference and every old product decision.

- [ ] **Step 5: Verify product facts and legacy absence**

Run:

```powershell
rg -n "经典 8×8|22 张|Rider|Strength VIII|Justice XI|温柔星夜|暮色丝绒" AGENTS.md README.md docs/产品定义.md
rg -n "订单玩法|寻找碎片|牌扇.*订单|全局深色底.*果冻" AGENTS.md README.md docs/产品定义.md .agents/skills/game-ui-art/SKILL.md
```

Expected: the first command finds the new facts; the second command returns no matches.

- [ ] **Step 6: Commit product entry points**

Run:

```powershell
git add -- AGENTS.md README.md docs/产品定义.md .agents/skills/game-ui-art/SKILL.md
git commit -m "docs: establish new tarot block blast product truth"
```

---

### Task 4: Rebuild Art Governance, Prompting, Review, and Element Law

**Files:**
- Modify: `docs/art-direction.md`
- Modify: `docs/prompts.md`
- Modify: `docs/review-framework.md`
- Modify: `docs/技法库.md`
- Modify: `docs/视觉元素库.md`

**Interfaces:**
- Consumes: `docs/产品定义.md` from Task 3.
- Produces: process law used by the Bible, specifications, generation, and review tasks.

- [ ] **Step 1: Rewrite `docs/art-direction.md`**

Required sections:

```markdown
# 美术总监职能代理 · 章程与验收
## 1. 职责与禁止事项
## 2. 视觉立法与版本冻结
## 3. 规格单模板
## 4. A/B/C/D 四道关
## 5. 人工精修
## 6. 台账与首过率
## 7. 四件样板资产计划
## 8. 诚实上限
```

Retain no-scoring, no-ranking, no-self-certification, and user true-device final review. Replace old hero assets with 愚者牌面、首页卡牌模块、基础棋盘套件、结算修复面板. State that v0.1 can cite the approved spec for product decisions but visual parameters require local reference-image evidence before v1.0.

- [ ] **Step 2: Rewrite `docs/prompts.md`**

Keep the three-layer generation assembly: 1–3 same-family reference images + text constraint anchor + asset template. Define these complete templates:

- T0 provisional anchor extraction;
- T1 clean line/structure art;
- T2 reference-led coloring;
- T3 white-background single UI component;
- T4 soft-2.5D PLAY button;
- T5 twilight-velvet board and five-tile set;
- T6 hand-painted 2D Major Arcana card with no generated title;
- T7 crystal-shard restoration overlay;
- T8 single-change repair from the current approved original.

Every template must repeat the relevant NOT list and geometry requirements. T5 must forbid star texture crossing grid cells and any change to 8×8 placement geometry. T6 must preserve the 2:3 card ratio, title safe zone, RWS symbols, and gentle non-horror redraw. T8 must contain an explicit preserve list.

- [ ] **Step 3: Rewrite `docs/review-framework.md`**

Include gate questions for role, authority baseline, and source; visual axes for hierarchy, silhouette, color, material/light, density, set cohesion, board readability, and restoration comprehension; AI-art defect checks; exact report format with verdict, 1–2 core improvements, P0/P1/P2 list, correct choices, technique cards, and write-back routing. Preserve isolated B-gate and first-impression testing.

- [ ] **Step 4: Reset `docs/技法库.md`**

Remove all old J-cards. Keep only purpose, accumulation rule, and this exact reusable template:

```markdown
## J-XX · <技法名>
- 适用资产:
- 问题信号:
- 操作方法:
- 验收方法:
- 来源与日期:
```

- [ ] **Step 5: Rewrite `docs/视觉元素库.md`**

Provide:

- approved motifs: eight-point star, crescent/moon phases, sparse constellation dots/lines, crystal facets, archive seals, ribbon labels;
- forbidden motifs: pentagram/inverted pentagram, explicit religious emblems, skull/horror gore, neon occult sigils, copied competitor IP marks;
- 22-card RWS quick reference in exact Fool-to-World order with Strength VIII and Justice XI;
- one gentle-redraw sentence per sensitive card (Death, Devil, Tower, Lovers, Hierophant, Judgement);
- five tile center marks `◇ ○ + ✦ △` and color-blind usage rules;
- crystal-shard geometry: 12–16 irregular pieces, no classic jigsaw knobs, seams read as constellation lines.

- [ ] **Step 6: Verify governance consistency**

Run:

```powershell
rg -n "愚者牌面|首页卡牌模块|基础棋盘套件|结算修复面板" docs/art-direction.md
rg -n "T0|T1|T2|T3|T4|T5|T6|T7|T8" docs/prompts.md
rg -n "隔离|素人第一眼|P0|P1|P2" docs/review-framework.md
rg -n "J-0[1-9]|订单|寻找碎片" docs/技法库.md docs/视觉元素库.md
```

Expected: first three commands find all required terms; final command returns no matches.

- [ ] **Step 7: Commit governance documents**

Run:

```powershell
git add -- docs/art-direction.md docs/prompts.md docs/review-framework.md docs/技法库.md docs/视觉元素库.md
git commit -m "docs: rebuild art production governance"
```

---

### Task 5: Establish the v0.1 Style Anchor, Bible, and Draft Gate Metadata

**Files:**
- Modify: `assets/01-风格锚/风格锚.md`
- Modify: `assets/01-风格锚/风格圣经.md`
- Modify: `assets/01-风格锚/圣经参数.json`

**Interfaces:**
- Consumes: product law from Task 3 and visual/process law from Task 4.
- Produces: the only active style authority and generation anchor used by all hero specifications.

- [ ] **Step 1: Write the provisional generation anchor**

`风格锚.md` must state `v0.1 draft-unfrozen`, list an empty approved-reference set, and include this English anchor as the starting hypothesis:

```text
Art style anchor: polished cozy celestial mobile-casual art for women,
soft dimensional 2.5D UI chrome with rounded bevels, a bright top-left edge,
a restrained darker bottom rim, short soft contact shadows, and sparse warm-gold accents;
hand-painted 2D tarot illustrations with elegant silhouettes, gentle expressions,
moon-cream highlights, muted lavender-indigo atmosphere, and quiet areas around the focal figure.
The gameplay board is neutral twilight velvet: low-saturation purple-gray cells,
clean placement geometry, and readable jewel-colored rounded tiles.
NOT gothic horror, NOT grimdark, NOT neon occult, NOT photorealistic CGI,
NOT flat corporate vector, NOT anime, no pure-black outlines, no lens flare,
no dense filigree covering controls, no star texture crossing board cells.
```

Also define per-asset reference slots, all currently “待新参考图入库”: card, home chrome, board/tile, result/restoration.

- [ ] **Step 2: Write Bible v0.1 clauses S-01 through S-15**

Use these exact clause subjects:

1. S-01 provisional palette tokens.
2. S-02 soft gold is reserved for PLAY, key progress, and full-card restoration.
3. S-03 UI chrome is soft 2.5D; tarot is hand-painted 2D.
4. S-04 single top-left light and short soft shadows.
5. S-05 twilight-velvet low-saturation board with two purple-gray values.
6. S-06 fixed rounded-square tile geometry and top/bottom volume cues.
7. S-07 five tile color families plus `◇ ○ + ✦ △` dual encoding.
8. S-08 card-first home with one gold PLAY action.
9. S-09 12–16 irregular crystal shards and constellation seams.
10. S-10 serif atmosphere type versus rounded functional type.
11. S-11 approved celestial/archive motif whitelist.
12. S-12 forbidden horror, neon occult, religious, and copied-IP motifs.
13. S-13 cosmetic skins cannot alter geometry or readability.
14. S-14 card 2:3 ratio, safe zones, RWS symbols, and post-set title text.
15. S-15 archive complete/current/locked state hierarchy.

Each clause must cite the approved design spec section. Visual-number fields must additionally say `待新参考图与 hero asset 实测；v1.0 前不得作为最终阈值`.

- [ ] **Step 3: Replace `圣经参数.json` with explicit draft metadata**

Write exactly this structure:

```json
{
  "schema_version": 1,
  "bible_version": "v0.1",
  "status": "draft-unfrozen",
  "palette_status": "provisional",
  "palette_provisional": [
    "#312A5C",
    "#574A82",
    "#F2E8CC",
    "#D8B45C",
    "#FFF7E8",
    "#24223C",
    "#2B2946",
    "#9E76C3"
  ],
  "forbidden": ["#000000", "#39FF14", "#FF00FF", "#00FFF7"],
  "density_anchor_status": "uncalibrated"
}
```

Do not add `palette`, `deltaE_max`, `gray_contrast_min`, `density_anchor`, `sym_max`, or `margin_pct`; the current gate script will SKIP absent calibrated checks rather than fake a pass.

- [ ] **Step 4: Validate JSON and gate behavior**

Run:

```powershell
Get-Content -Raw -Encoding UTF8 "assets/01-风格锚/圣经参数.json" | ConvertFrom-Json | Format-List
python scripts/gate_check.py --selftest
rg -n '"palette"|"density_anchor"|"deltaE_max"' "assets/01-风格锚/圣经参数.json"
```

Expected: JSON parses; gate self-test prints `自检通过`; final search returns no matches.

- [ ] **Step 5: Commit the draft style law**

Run:

```powershell
git add -- assets/01-风格锚
git commit -m "docs: establish warm celestial style bible v0.1"
```

---

### Task 6: Create the Four Hero Specifications and Empty Ledger

**Files:**
- Create: `assets/规格单/愚者牌面-规格.md`
- Create: `assets/规格单/首页卡牌模块-规格.md`
- Create: `assets/规格单/基础棋盘套件-规格.md`
- Create: `assets/规格单/结算修复面板-规格.md`
- Modify: `assets/台账.md`

**Interfaces:**
- Consumes: Bible clauses S-01 through S-15 from Task 5.
- Produces: exact work orders for the first legislation sprint and the ledger schema used after final approval.

- [ ] **Step 1: Write `愚者牌面-规格.md`**

Required values:

- type `card`, Bible `v0.1 draft-unfrozen`;
- generation/delivery master `1024×1536 PNG`, portrait 2:3;
- no generated title or Roman numeral; bottom 12% title-safe zone for post typography;
- important detail safe margin 5%; face/focal band 32–48% from top;
- RWS symbols: youthful traveler, small companion dog, white rose, travel bundle, cliff edge, rising light;
- gentle redraw: hopeful departure, no fall, injury, dread, or photoreal danger;
- 12–16 crystal-shard overlay is a separate layer/mockup, not baked into final card art;
- states: line art, colored candidate, human-polished final, restoration mockup;
- A gate type `card`, min side `1024`; B gate checks symbols, safe zones, 2D hand-painted treatment, and no text.

- [ ] **Step 2: Write `首页卡牌模块-规格.md`**

Required values:

- type `integrated-screen-reference`; portrait reference canvas `1170×2532`;
- central current card, shard overlay, exact progress, single gold PLAY, bottom navigation;
- PLAY is the only high-saturation gold action; card click opens details;
- required states: current partial, shard-node reached, card complete, next-card handoff;
- production reminder: screen mockup goes to `05-整屏样机/`; card, shard overlay, button, icons, and bars are separate production assets and cannot be cut from the mockup;
- mandatory isolated first-impression test before B gate: identify current goal and start action within 3 seconds.

- [ ] **Step 3: Write `基础棋盘套件-规格.md`**

Required values:

- reference screen `1170×2532`; board master `1024×1024`; tile masters `256×256 RGBA` after white-background removal;
- fixed 8×8 placement geometry, no rotation control, three-piece tray;
- board colors provisionally `#24223C` and `#2B2946`, no texture crossing cells;
- five tile families: amethyst `◇`, lake blue `○`, rose `+`, soft gold `✦`, sage `△`;
- normal, placement-preview, clearing, and color-blind-high-mark states;
- HUD contains best, score, pause only;
- engineering reminders: grid/tile slicing and state animation are user/team work; art must keep equal padding and identical occupied bounds.

- [ ] **Step 4: Write `结算修复面板-规格.md`**

Required values:

- portrait reference canvas `1170×2532`; panel master `768×1024`; separate RGBA component exports;
- score, clear statistics, base stardust, one optional double-reward action, continue action;
- states: no ad available, ad ready, ad cancelled/failed, reward confirmed, shard node reached, full-card completion;
- ad action visually secondary to confirmed base reward; failure cannot imply lost base reward;
- shard lighting uses a short warm-gold pulse and does not alter unearned shards;
- full-card completion is the only state allowed to use the maximum gold/glow budget.

- [ ] **Step 5: Reset `assets/台账.md`**

The ledger must contain no asset entries. Include fields:

```markdown
## <资产名> v<版本>
- 日期:
- 阶段:
- 文件:
- 规格单:
- 圣经版本:
- 参考图:
- 生成通道:
- 完整提示词:
- 人工精修:
- A 关:
- B 关:
- 素人第一眼测试:
- 真机终审:
- 拒稿与返工:
```

Also retain cycle summaries for first-pass rate, ten-asset family review, and external review.

- [ ] **Step 6: Verify all specifications cite the draft Bible and correct output locations**

Run:

```powershell
rg -n "v0.1 draft-unfrozen|S-0|S-1" assets/规格单
rg -n "05-整屏样机|04-成品|02-线稿|03-候选" assets/规格单 assets/台账.md
rg -n "^## .* v[0-9]" assets/台账.md
```

Expected: specifications cite v0.1 and relevant clauses/paths; the final command prints nothing because the ledger has no real asset entries.

- [ ] **Step 7: Commit specifications and ledger**

Run:

```powershell
git add -- assets/规格单 assets/台账.md
git commit -m "docs: specify four warm celestial hero assets"
```

---

### Task 7: Add Automated Active-Source Validation

**Files:**
- Create: `scripts/repo_check.py`
- Create: `tests/test_repo_check.py`

**Interfaces:**
- Produces: `check_repository(root: pathlib.Path) -> list[str]` and CLI exit code 0/1.
- Consumes: required paths and draft-config contract established by Tasks 2–6.

- [ ] **Step 1: Write failing unit tests**

Create `tests/test_repo_check.py` with these tests:

```python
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
```

- [ ] **Step 2: Run tests and verify they fail because the checker does not exist**

Run:

```powershell
python -m unittest tests.test_repo_check -v
```

Expected: `ModuleNotFoundError: No module named 'scripts.repo_check'`.

- [ ] **Step 3: Implement the minimal checker**

Create `scripts/repo_check.py`:

```python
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
```

- [ ] **Step 4: Run unit tests**

Run:

```powershell
python -m unittest tests.test_repo_check -v
```

Expected: 4 tests run, all `ok`.

- [ ] **Step 5: Run the checker on the rebuilt repository**

Run:

```powershell
python scripts/repo_check.py
```

Expected: `PASS active design sources are consistent`.

- [ ] **Step 6: Commit the checker**

Run:

```powershell
git add -- scripts/repo_check.py tests/test_repo_check.py
git commit -m "test: validate active design repository sources"
```

---

### Task 8: Perform Final Verification and Hand Off the Legislation Sprint

**Files:**
- Verify all active files from Tasks 2–7
- Modify only files required to fix verification failures

**Interfaces:**
- Consumes: complete rebuilt repository.
- Produces: verified design/art foundation ready to start the four hero assets, but not yet authorized for mass production.

- [ ] **Step 1: Run automated validation**

Run:

```powershell
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
```

Expected: 4 unit tests pass; repository checker passes; ΔE00 self-test prints `自检通过`.

- [ ] **Step 2: Confirm the active tree has no old decisions**

Run:

```powershell
rg -n "订单玩法|寻找碎片|牌扇.*订单|全局深色底\+固定果冻方块" AGENTS.md README.md docs/产品定义.md docs/art-direction.md docs/prompts.md docs/review-framework.md docs/技法库.md docs/视觉元素库.md assets/01-风格锚 assets/规格单 assets/台账.md
```

Expected: no matches. Archived research and `docs/superpowers/` are intentionally outside this scan.

- [ ] **Step 3: Confirm draft status and empty production directories**

Run:

```powershell
Get-Content -Raw -Encoding UTF8 "assets/01-风格锚/圣经参数.json" | ConvertFrom-Json | Select-Object status,palette_status,density_anchor_status
Get-ChildItem "assets/02-线稿","assets/03-候选","assets/04-成品" -File -Recurse | Where-Object { $_.Name -ne '.gitkeep' }
```

Expected: `draft-unfrozen`, `provisional`, `uncalibrated`; the second command prints nothing.

- [ ] **Step 4: Confirm raw libraries are present but ignored**

Run:

```powershell
Test-Path "assets/时光公主"
Test-Path "assets/switchcraft-解包素材.rar"
git check-ignore -v "assets/时光公主/150350.png" "assets/switchcraft-解包素材.rar"
```

Expected: existing raw paths return `True` when present and are ignored by Git.

- [ ] **Step 5: Review the diff and commit any verification-only fixes**

Run:

```powershell
git -c core.quotepath=false status --short
git diff --check
```

If verification required fixes, stage only those exact files and commit:

```powershell
git commit -m "chore: finalize design repository reset"
```

If no fixes were required, do not create an empty commit.

- [ ] **Step 6: Report the next authorized milestone**

Hand off with:

- branch name `codex/rebuild-design-repository`;
- verification outputs;
- link to `docs/产品定义.md` and the four specifications;
- explicit status: “v0.1 未冻结，只允许制作四件样板资产，不得量产其余 21 张牌或外观套装。”
