# Register Time Princess Style References Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把本地《时光公主》素材登记为“温柔星夜”v0.1 的受控 UI 工艺参考，并把借鉴边界写入风格圣经与三件相关 Hero 规格单。

**Architecture:** `风格锚.md` 负责记录每张参考图的路径、用途与禁用范围；`风格圣经.md` 只把可观察工艺写成证据注，不把参考截图直接升级为硬阈值；三份 Hero 规格单负责把引用落实到单资产生产。原始图片继续位于被 Git 忽略的 `assets/时光公主/`，不复制、不提交，牌面和棋盘布局参考槽仍诚实标记为未满足。

**Tech Stack:** Markdown、JSON、Python 3.12 `unittest`、现有 `scripts/repo_check.py` 与 `scripts/gate_check.py`。

## Global Constraints

- 《时光公主》只参考女性向柔和氛围、圆润 2.5D UI、奶油／淡紫层叠、柔金细边、局部柔光和单焦点揭示。
- 不复制人物、服装、徽记、礼盒、文字、页面布局、商业化结构或可识别 IP 构图。
- 塔罗牌面继续手绘 2D；《时光公主》人物不进入牌面参考槽。
- 基础棋盘继续保持固定 8×8、中性低饱和与可换肤；`150483.png` 只服务方块表面工艺，不服务棋盘布局。
- 风格圣经与 `圣经参数.json` 继续保持 `v0.1 draft-unfrozen`、`provisional`、`uncalibrated`。
- 不新增 `palette`、`deltaE_max`、`gray_contrast_min`、`density_anchor`、`sym_max` 或 `margin_pct` 校准字段。
- 只允许制作四件 Hero 样板，不得量产其余 21 张牌或外观套装。
- 原始参考图留在 `assets/时光公主/`，继续被 Git 忽略，不复制到跟踪目录。

---

### Task 1: Register the Approved Reference Set in the Style Anchor

**Files:**
- Modify: `assets/01-风格锚/风格锚.md`

**Interfaces:**
- Consumes: approved design `docs/superpowers/specs/2026-07-15-time-princess-style-reference-design.md`.
- Produces: per-image reference roles consumed by the Bible and Hero specifications.

- [ ] **Step 1: Replace the empty approved-set statement**

Replace:

```markdown
- 已批准参考图集合：空。新参考图必须登记来源、用途、可复用范围与批准状态后才可进入本集合。
```

with:

```markdown
- 已批准参考图集合：本地《时光公主》UI 工艺参考 7 张；原图位于 Git 忽略目录，只登记路径与可借鉴范围，不提交第三方图片。
- 参考边界：只借鉴女性向柔和氛围与 UI 工艺；不复制人物、IP、页面结构、商业化入口或原图文字。
```

- [ ] **Step 2: Add the controlled reference table**

Insert before `## 文本约束锚（起始假设）`:

```markdown
## 已批准参考图

| 路径 | 服务范围 | 只借鉴 | 明确不借鉴 |
|---|---|---|---|
| `assets/时光公主/150350.png` | 首页 chrome／弹层 | 奶油主面、淡紫承托、柔金细边、背景压暗后的单弹层聚焦 | 角色、书本、原首页入口、红点、具体信封构图 |
| `assets/时光公主/150352.png` | 首页环境 | 温暖室内光、柔焦空间、前景金色焦点与背景低对比分离 | 原场景物件、入口布局、角色、社交条 |
| `assets/时光公主/150407.png` | 档案册状态 | 书页容器、规则网格、完整彩色项与锁定剪影对照 | 猫咪、星级、原网格尺寸、书页花纹 |
| `assets/时光公主/150413.png` | PLAY／进度焦点 | 宽胶囊轮廓、顶部短亮缘、克制暗带、中央进度焦点 | 人物、礼物、活动页布局、紫蓝渐变配方 |
| `assets/时光公主/150427.png` | 结算确认 | 暗化背景上的单张卡片聚焦、物件居中与纵向信息节奏 | 服装、标签、星级、具体卡框与文字 |
| `assets/时光公主/150429.png` | 修复揭示 | 暗场单件聚光与短促揭示 | 礼盒、成就标、长光束、黑场强反差、密集闪点 |
| `assets/时光公主/150483.png` | 方块表面工艺 | 小物件的圆润体积、单一高光、柔和边缘与清楚轮廓 | 背包格、道具语义、布局、品牌图标 |

《时光公主》人物不进入牌面参考槽；任何生成请求不得把其人物、服装、徽记或页面构图作为复制目标。
```

- [ ] **Step 3: Update each reference-slot status**

Replace the four rows under `## 分资产参考槽` with:

```markdown
| 牌面插画 | 愚者牌面、后续大阿卡那 | 待独立手绘 2D 参考入库；《时光公主》人物禁用 | 手绘 2D、人物尺度、框体与安静区可分辨 |
| 首页 chrome | 首页卡牌模块、通用 UI | 已登记 `150350`、`150352`、`150413` | 女性向柔和 2.5D、奶油／淡紫层叠、单一主行动与低密度 chrome |
| 棋盘／方块 | 基础棋盘套件、后续皮肤 | 方块表面部分满足：`150483`；棋盘布局仍待独立参考 | 中性棋盘、固定占格、五色双编码；仅借鉴方块表面工艺 |
| 结算／修复 | 结算修复面板、星晶反馈 | 已登记 `150427`、`150429` | 单焦点确认、短促聚光、基础奖励优先与低闪点密度 |
```

- [ ] **Step 4: Verify all seven references exist and remain ignored**

Run:

```powershell
$refs = '150350.png','150352.png','150407.png','150413.png','150427.png','150429.png','150483.png'
$refs | ForEach-Object { if (-not (Test-Path -LiteralPath "assets/时光公主/$_")) { throw "missing reference: $_" } }
$refs | ForEach-Object { git check-ignore -q -- "assets/时光公主/$_"; if ($LASTEXITCODE -ne 0) { throw "reference is not ignored: $_" } }
rg -n "150350|150352|150407|150413|150427|150429|150483|人物不进入牌面参考槽" "assets/01-风格锚/风格锚.md"
```

Expected: all seven files exist, every path is ignored, and the search prints every approved reference plus the card-art prohibition.

- [ ] **Step 5: Commit the reference registry**

```powershell
git add -- "assets/01-风格锚/风格锚.md"
git commit -m "docs: register Time Princess style references"
```

---

### Task 2: Add Reference Evidence to the Draft Bible

**Files:**
- Modify: `assets/01-风格锚/风格圣经.md`
- Verify only: `assets/01-风格锚/圣经参数.json`

**Interfaces:**
- Consumes: registered reference roles from Task 1.
- Produces: evidence notes that specifications may cite without converting screenshots into calibrated gates.

- [ ] **Step 1: Add the reference-evidence rule**

Insert after `## 使用方式` and its existing paragraph:

```markdown
## 参考证据规则

本地《时光公主》截图仅为 UI 工艺证据，路径与使用边界见 `风格锚.md`。它们可以支持奶油／淡紫层叠、柔和 2.5D、短高光、单焦点揭示和状态对照，但不能证明本项目的最终色值、面积占比、圆角、阴影、密度或对比阈值，也不能作为人物、服装、页面结构和商业化设计的复制依据。

牌面手绘 2D 与中性 8×8 棋盘仍属于本项目独立立法；当前参考集合没有满足牌面插画或棋盘布局的参考槽。
```

- [ ] **Step 2: Add evidence notes to S-01 through S-04**

Append these bullets to the matching clauses, after their existing `依据` line and before `校准` where present:

```markdown
- 参考证据：`150350`、`150352` 支持奶油主面、淡紫承托与暖光方向；不直接采样原图高饱和粉紫或写入最终色值。
```

under S-01;

```markdown
- 参考证据：参考图普遍使用金色与强光，本项目反向收敛为稀缺强调，只保留其“关键焦点更亮”的层级原则。
```

under S-02;

```markdown
- 参考证据：`150350`、`150413`、`150483` 支持圆润 2.5D chrome 与小物件体积；《时光公主》3D 人物不用于塔罗牌面。
```

under S-03;

```markdown
- 参考证据：`150350`、`150413`、`150427` 支持顶部短亮缘、局部柔光和短接触影；光影数值仍未校准。
```

under S-04.

- [ ] **Step 3: Add evidence notes to S-08 and S-15**

Append:

```markdown
- 参考证据：`150413` 只支持宽胶囊主按钮与中央进度焦点的工艺，不支持其人物、活动结构或原页面布局。
```

under S-08, and:

```markdown
- 参考证据：`150407` 支持完整彩色项与锁定剪影的状态对照，不复制猫咪、星级、书页花纹或原网格尺寸。
```

under S-15.

- [ ] **Step 4: Verify draft metadata did not acquire calibrated fields**

Run:

```powershell
$config = Get-Content -Raw -Encoding UTF8 "assets/01-风格锚/圣经参数.json" | ConvertFrom-Json
if ($config.status -ne 'draft-unfrozen') { throw 'status changed' }
if ($config.palette_status -ne 'provisional') { throw 'palette status changed' }
if ($config.density_anchor_status -ne 'uncalibrated') { throw 'density status changed' }
rg -n '^\s*"(palette|deltaE_max|gray_contrast_min|density_anchor|sym_max|margin_pct)"\s*:' "assets/01-风格锚/圣经参数.json"
```

Expected: the three status checks pass; the final search prints no matches and returns exit code 1.

- [ ] **Step 5: Commit the evidence notes**

```powershell
git add -- "assets/01-风格锚/风格圣经.md"
git commit -m "docs: cite Time Princess evidence in style bible"
```

---

### Task 3: Apply the Reference Boundaries to Hero Specifications

**Files:**
- Modify: `assets/规格单/首页卡牌模块-规格.md`
- Modify: `assets/规格单/基础棋盘套件-规格.md`
- Modify: `assets/规格单/结算修复面板-规格.md`

**Interfaces:**
- Consumes: Task 1 reference roles and Task 2 Bible evidence rules.
- Produces: exact reference inputs and NOT boundaries for the first three UI-oriented Hero assets.

- [ ] **Step 1: Add the home-module reference section**

Insert before `## 5. 门禁` in `首页卡牌模块-规格.md`:

```markdown
## 5. 批准参考与使用边界

- `assets/时光公主/150350.png`：只借鉴奶油／淡紫层叠、柔金细边与背景压暗后的单弹层聚焦。
- `assets/时光公主/150352.png`：只借鉴温暖室内光、柔焦空间与前景焦点／背景低对比分离。
- `assets/时光公主/150413.png`：只借鉴宽胶囊主按钮、顶部短亮缘、克制暗带与中央进度焦点。

不得复制参考图角色、书本、入口数量、活动结构、红点、礼物、原按钮配色或页面布局。首页仍只有中央牌、精确进度、唯一柔金 PLAY 与底栏。
```

Renumber the original `## 5. 门禁` to `## 6. 门禁`.

- [ ] **Step 2: Add the board-kit reference section**

Insert before `## 6. 门禁` in `基础棋盘套件-规格.md`:

```markdown
## 6. 批准参考与使用边界

- `assets/时光公主/150483.png`：只借鉴小型物件的圆润体积、单一高光、柔和边缘与缩小时仍清楚的轮廓。

该参考只服务五色方块表面工艺，不服务棋盘布局、道具语义、背包格或图标造型。棋盘布局参考槽仍未满足；8×8、固定占格、等边距、暮色丝绒舞台和 `◇ ○ + ✦ △` 双编码不得改变。
```

Renumber the original `## 6. 门禁` to `## 7. 门禁`.

- [ ] **Step 3: Add the result-panel reference section**

Insert before `## 5. 门禁` in `结算修复面板-规格.md`:

```markdown
## 5. 批准参考与使用边界

- `assets/时光公主/150427.png`：只借鉴暗化背景上的单张卡片聚焦、物件居中和纵向信息节奏。
- `assets/时光公主/150429.png`：只借鉴暗场中的单件聚光与短促揭示，并主动降低放射光束、闪点数量和黑场反差。

不得复制服装、礼盒、成就标、星级、标签、原卡框或文字。广告行动继续次于已确认基础奖励；只有整牌完成态可以使用最大金色／光晕预算。
```

Renumber the original `## 5. 门禁` to `## 6. 门禁`.

- [ ] **Step 4: Verify every path and boundary is present**

Run:

```powershell
rg -n "150350|150352|150413|不得复制" "assets/规格单/首页卡牌模块-规格.md"
rg -n "150483|只服务五色方块表面工艺|棋盘布局参考槽仍未满足" "assets/规格单/基础棋盘套件-规格.md"
rg -n "150427|150429|最大金色" "assets/规格单/结算修复面板-规格.md"
rg -n "时光公主" "assets/规格单/愚者牌面-规格.md"
```

Expected: the first three searches find every required reference and boundary; the final search prints no matches because the card specification does not use Time Princess character art.

- [ ] **Step 5: Commit the Hero specification updates**

```powershell
git add -- "assets/规格单/首页卡牌模块-规格.md" "assets/规格单/基础棋盘套件-规格.md" "assets/规格单/结算修复面板-规格.md"
git commit -m "docs: apply Time Princess references to hero specs"
```

---

### Task 4: Verify the Controlled-Reference Integration

**Files:**
- Verify: `assets/01-风格锚/风格锚.md`
- Verify: `assets/01-风格锚/风格圣经.md`
- Verify: `assets/01-风格锚/圣经参数.json`
- Verify: `assets/规格单/*.md`
- Verify: `scripts/repo_check.py`
- Verify: `tests/test_repo_check.py`

**Interfaces:**
- Consumes: complete documentation changes from Tasks 1–3.
- Produces: a clean, verified branch ready to begin reference-led Hero asset production.

- [ ] **Step 1: Run automated repository tests**

```powershell
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
```

Expected: 4 tests pass; repository checker prints `PASS active design sources are consistent`; gate self-test prints `自检通过`.

- [ ] **Step 2: Verify local-reference control**

```powershell
$refs = '150350.png','150352.png','150407.png','150413.png','150427.png','150429.png','150483.png'
$refs | ForEach-Object { if (-not (Test-Path -LiteralPath "assets/时光公主/$_")) { throw "missing reference: $_" } }
$refs | ForEach-Object { git check-ignore -q -- "assets/时光公主/$_"; if ($LASTEXITCODE -ne 0) { throw "reference is not ignored: $_" } }
git ls-files -- "assets/时光公主"
```

Expected: every reference exists and is ignored; `git ls-files` prints nothing, proving no raw third-party image is tracked.

- [ ] **Step 3: Verify IP and scope boundaries**

```powershell
rg -n "大眼 3D|人物不进入牌面参考槽|不得复制|只借鉴|棋盘布局参考槽仍未满足" "assets/01-风格锚" "assets/规格单"
rg -n "VIP|抽卡|付费商城|复制人物|复制角色" "assets/01-风格锚/风格圣经.md" "assets/规格单"
```

Expected: the first search finds explicit boundary statements; the second prints no active product rule that introduces Time Princess commercial systems.

- [ ] **Step 4: Verify draft status, links, and clean diff**

```powershell
$config = Get-Content -Raw -Encoding UTF8 "assets/01-风格锚/圣经参数.json" | ConvertFrom-Json
"$($config.status) | $($config.palette_status) | $($config.density_anchor_status)"
python scripts/repo_check.py
git diff --check
git -c core.quotepath=false status --short
```

Expected: `draft-unfrozen | provisional | uncalibrated`; checker and diff pass; status contains no uncommitted files.

- [ ] **Step 5: Do not create an empty verification commit**

If verification required a documentation fix, stage only the exact repaired files and commit:

```powershell
git commit -m "chore: finalize Time Princess reference registration"
```

If no fix was required, leave the three task commits as the complete implementation history.
