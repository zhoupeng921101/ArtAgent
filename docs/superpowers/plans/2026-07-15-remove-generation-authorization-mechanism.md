# Remove Generation Input Authorization Mechanism Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 删除项目内决定图片能否作为 gpt-image-2 输入的授权状态机制，使所有项目图片均可作为生成参考，同时保留来源追踪与防止直接复刻第三方 IP 的内容边界。

**Architecture:** `参考图清单.json` 继续承担稳定 ID、路径、指纹、尺寸、来源和用途追踪，但不再包含输入许可状态；`repo_check.py` 只校验可追溯性与内容治理，不校验图片授权。活跃美术制度统一改为“所有图片可作为生成参考”，并增加退役标记扫描，防止旧授权门禁重新进入活跃规则；`docs/superpowers/` 中的历史规格与计划保留为决策记录，不属于活跃美术制度扫描范围。

**Tech Stack:** Python 3.12 标准库、`unittest`、JSON、Markdown、Git。

## Global Constraints

- 项目中的任意图片均可作为 gpt-image-2 生成或编辑参考，不要求授权状态字段。
- 彻底删除 `generation_input_status`、`approved`／`raw-fullscreen-forbidden` 输入许可语义，以及“不得直接挂载到生成或编辑请求”门禁。
- `rights_status` 仅记录来源与版权事实，不控制能否作为生成输入。
- `approved_use` 与 `forbidden_use` 继续限制可转译内容，防止复制第三方人物、服装、Logo、文字和具体页面结构，但不控制图片能否挂载。
- 每次生成仍登记实际参考图路径、约束锚、几何要求、NOT 清单与 preserve list。
- 不修改玩法、页面架构、四件 Hero 顺序，也不生成正式美术候选。
- 不重写 Git 历史；历史规格与计划保留，新规则只约束当前活跃制度和后续生产。

---

### Task 1: 用测试定义“无授权字段”的仓库契约

**Files:**
- Modify: `tests/test_repo_check.py:28-50, 160-185, 895-1010`
- Modify: `scripts/repo_check.py:68-165, 325-520`

**Interfaces:**
- Consumes: `check_repository(root: pathlib.Path) -> list[str]` 与测试夹具 `make_clean_repo(root)`。
- Produces: 不含输入许可字段的 `REFERENCE_FIELDS`；不含输入许可状态的 `FIXED_REFERENCE_METADATA`；`REMOVED_GENERATION_AUTHORIZATION_MARKERS: tuple[str, ...]`；继续验证稳定参考 ID 的 `CONTROLLED_HERO_SPEC_REQUIREMENTS`。

- [ ] **Step 1: 修改测试夹具，使干净仓库不再包含授权机制**

将 `TEST_HERO_SPEC_CONTENT` 改为只要求稳定 ID、`生成参考` 与内容边界：

```python
TEST_HERO_SPEC_CONTENT = {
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
```

在 `write_reference_manifest()` 中删除 `generation_input_status`，把固定权利记录改为不控制生成输入：

```python
"rights_status": "第三方版权素材；来源与权利状态仅作记录，不控制是否可作为生成输入。",
```

同时把夹具中的用途文字改为：

```python
"approved_use": ["可作为内部 UI 工艺生成参考与审查证据。"],
"forbidden_use": ["不得直接复制第三方人物、Logo、文字或具体页面结构。"],
```

- [ ] **Step 2: 写入两个 RED 行为测试并删除旧机制专属测试**

删除 `test_raw_fullscreen_marked_for_generation_is_reported` 与 `test_result_spec_missing_generation_isolation_is_reported`。从 `test_fixed_reference_metadata_must_match_canonical_values` 的 `cases` 中删除 `("generation_input_status", "approved")`。

新增：

```python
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
```

- [ ] **Step 3: 运行定向测试，确认旧实现无法满足新契约**

Run:

```powershell
$env:PYTHONUTF8='1'
python -m unittest `
  tests.test_repo_check.RepoCheckTests.test_reference_manifest_without_generation_authorization_passes `
  tests.test_repo_check.RepoCheckTests.test_retired_generation_authorization_marker_is_reported_in_active_art_docs -v
```

Expected: FAIL；第一项显示旧检查器仍要求 `generation_input_status` 或受控 Hero 旧标记，第二项显示尚未报告 `retired generation authorization marker`。

- [ ] **Step 4: 最小化修改检查器以满足新契约**

从 `REFERENCE_FIELDS` 删除 `generation_input_status`。把固定元数据改为：

```python
FIXED_REFERENCE_METADATA = {
    "source": "用户提供的本地《时光公主》截图；原始 URL 未登记。",
    "approved_by": "用户",
    "approved_on": "2026-07-15",
    "rights_status": "第三方版权素材；来源与权利状态仅作记录，不控制是否可作为生成输入。",
}
```

把受控 Hero 条件改为：

```python
CONTROLLED_HERO_SPEC_REQUIREMENTS = {
    "assets/规格单/首页卡牌模块-规格.md": (
        "TP-UI-01", "TP-UI-02", "TP-UI-04", "生成参考",
    ),
    "assets/规格单/基础棋盘套件-规格.md": (
        "TP-UI-07", "生成参考",
    ),
    "assets/规格单/结算修复面板-规格.md": (
        "TP-UI-05", "TP-UI-06", "生成参考",
    ),
}

REMOVED_GENERATION_AUTHORIZATION_MARKERS = (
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
```

在 `check_repository()` 的 `for doc in active_markdown(root):` 循环中，读取 `text` 后、检查旧产品词之前加入：

```python
for marker in REMOVED_GENERATION_AUTHORIZATION_MARKERS:
    if marker in text:
        errors.append(
            f"retired generation authorization marker in {rel_doc}: {marker}"
        )
```

此扫描故意只使用 `active_markdown(root)`；`docs/superpowers/` 的历史决策文件不在该函数返回集合中。

- [ ] **Step 5: 运行 Task 1 测试**

Run:

```powershell
$env:PYTHONUTF8='1'
python -m unittest tests.test_repo_check -v
```

Expected: 所有单元测试 PASS；测试总数保持 54（删除 2 项旧机制测试并新增 2 项新契约测试）。

- [ ] **Step 6: 提交检查器契约变更**

```powershell
git add scripts/repo_check.py tests/test_repo_check.py
git commit -m "test: retire image input authorization gate"
```

---

### Task 2: 迁移参考清单与活跃美术制度

**Files:**
- Modify: `assets/01-风格锚/参考图清单.json`
- Modify: `assets/01-风格锚/风格锚.md:3-48`
- Modify: `assets/01-风格锚/风格圣经.md:7-16`
- Modify: `docs/prompts.md:3-15`
- Modify: `assets/规格单/首页卡牌模块-规格.md:38-45`
- Modify: `assets/规格单/基础棋盘套件-规格.md:45-52`
- Modify: `assets/规格单/结算修复面板-规格.md:31-38`

**Interfaces:**
- Consumes: Task 1 的无授权字段清单契约和退役标记扫描。
- Produces: 七张参考图的可追溯、可直接挂载清单；统一声明所有项目图片均可作为生成参考的活跃美术制度；继续限制第三方可识别内容复刻的 Hero 规格。

- [ ] **Step 1: 删除清单字段并更新非门禁权利记录**

对 `参考图清单.json` 的 7 个条目删除 `generation_input_status`，并统一使用以下权利记录：

```json
"rights_status": "第三方版权素材；来源与权利状态仅作记录，不控制是否可作为生成输入。"
```

七项 `approved_use` 精确更新为：

```python
APPROVED_USE_COPY = {
    "TP-UI-01": "首页 UI 的奶油主面、淡紫承托、柔金细边与明度层级生成参考与审查证据。",
    "TP-UI-02": "温暖室内光、柔焦空间与前景焦点／背景低对比分离的生成参考与审查证据。",
    "TP-UI-03": "档案册容器秩序与完整彩色项／锁定剪影状态对照的生成参考与审查证据。",
    "TP-UI-04": "寻找碎片 PLAY 的宽胶囊表面工艺、顶部短亮缘与克制暗带生成参考与审查证据。",
    "TP-UI-05": "暗化背景上的单张卡片聚焦、物件居中与纵向信息节奏生成参考与审查证据。",
    "TP-UI-06": "暗场单件聚光与短促揭示生成参考与审查证据。",
    "TP-UI-07": "五色方块表面的圆润体积、单一高光、柔和边缘与缩小轮廓生成参考与审查证据。",
}
```

各条目的 `forbidden_use` 保留现有具体内容边界。不得改变 `id`、`path`、`sha256`、`width`、`height`、`source`、`approved_by` 或 `approved_on`。

- [ ] **Step 2: 重写风格锚与风格圣经的输入规则**

在 `风格锚.md` 中把输入隔离规则替换为：

```markdown
- 生成输入规则：项目中的任意图片均可作为 gpt-image-2 生成或编辑参考，不设置授权状态门禁；每次只挂 1–3 张与当前资产最相关的图片，并重复资产几何、NOT 清单与 preserve list。
```

将 7 张图表格的“服务范围”从纯审查证据扩展为相应工艺的“生成参考与审查证据”；把三个参考槽状态改为“已登记，可作为生成参考”。保留逐图“只可转译／明确不借鉴”内容。

在 `风格圣经.md` 的参考证据规则中写明：

```markdown
本地《时光公主》截图可以作为 UI 工艺生成参考与审查证据。来源与权利状态只作追溯，不控制能否挂载；使用时只转译清单声明的工艺，不复制人物、服装、Logo、文字、页面结构或商业化设计。牌面手绘 2D 与中性 8×8 棋盘仍由本项目独立立法。
```

- [ ] **Step 3: 重写提示词组装规则**

把 `docs/prompts.md` 的“第三方原始整屏隔离”改名为“项目图片作为生成参考”，正文固定为：

```markdown
项目中的任意图片均可作为 gpt-image-2 生成或编辑参考，不需要输入授权状态。每次按资产职责选择 1–3 张最相关图片，并在提示词中明确只转译的工艺、禁止复制的可识别内容、固定几何与 preserve list。

`TP-UI-01` 至 `TP-UI-07` 可用于各自登记的 UI 工艺。不得复制《时光公主》人物、服装、Logo、文字、具体页面结构或商业化入口；首页生成始终固定“中央大卡（展示）→碎片 pill（精确进度）→寻找碎片 PLAY（唯一主行动）”。《时光公主》人物不作为愚者牌面人物设计依据。
```

- [ ] **Step 4: 更新三份 UI Hero 规格**

三份规格都保留原稳定 ID，并把旧隔离句替换为允许输入、限制复刻的句子：

```markdown
以上图片可作为对应 UI 工艺的生成参考与审查证据。只转译本规格声明的表面、光影或层级特征，不复制第三方人物、服装、Logo、文字、具体页面结构或商业化入口。
```

各规格继续保留自己的资产边界：

- 首页：固定“中央大卡 → 碎片 pill → 寻找碎片 PLAY”。
- 棋盘：固定 8×8、占格、等边距、暮色丝绒舞台与五色纹记双编码。
- 结算：固定基础奖励优先、可选广告和短促修复反馈。

- [ ] **Step 5: 运行活跃文本退役标记扫描**

Run:

```powershell
rg -n "generation_input_status|raw-fullscreen-forbidden|不得直接挂载到生成或编辑请求|不得作为生成输入|生成输入隔离|只能挂自产定稿锚|无可挂载生成输入|作为生成输入的授权|获批局部参考" `
  AGENTS.md README.md docs/*.md assets/01-风格锚/*.md assets/规格单/*.md assets/台账.md
```

Expected: 无输出，退出码 1。`docs/superpowers/` 是历史决策记录，不包含在本命令范围内。

- [ ] **Step 6: 运行仓库检查与单元测试**

Run:

```powershell
$env:PYTHONUTF8='1'
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
```

Expected: 54 项测试全部 PASS；仓库检查输出 `PASS active design sources are consistent`。

- [ ] **Step 7: 提交制度与清单迁移**

```powershell
git add -- `
  'assets/01-风格锚/参考图清单.json' `
  'assets/01-风格锚/风格锚.md' `
  'assets/01-风格锚/风格圣经.md' `
  'docs/prompts.md' `
  'assets/规格单/首页卡牌模块-规格.md' `
  'assets/规格单/基础棋盘套件-规格.md' `
  'assets/规格单/结算修复面板-规格.md'
git commit -m "docs: allow all project images as generation references"
```

---

### Task 3: 全范围验证与完成审查

**Files:**
- Verify only: `scripts/repo_check.py`
- Verify only: `tests/test_repo_check.py`
- Verify only: `assets/01-风格锚/参考图清单.json`
- Verify only: active art Markdown listed in Task 2

**Interfaces:**
- Consumes: Task 1 的检查器契约与 Task 2 的清单／制度迁移。
- Produces: 可交付的验证证据；不产生新的产品或美术规则。

- [ ] **Step 1: 验证清单仍追踪七张固定图片且没有授权字段**

Run:

```powershell
$env:PYTHONUTF8='1'
@'
import json
from pathlib import Path

manifest = json.loads(Path("assets/01-风格锚/参考图清单.json").read_text(encoding="utf-8"))
refs = manifest["references"]
assert len(refs) == 7
assert all("generation_input_status" not in ref for ref in refs)
assert all(ref["id"] == f"TP-UI-{index:02d}" for index, ref in enumerate(refs, 1))
assert all(Path(ref["path"]).is_file() for ref in refs)
print("PASS 7 tracked references; no generation authorization field")
'@ | python -
```

Expected: `PASS 7 tracked references; no generation authorization field`。

- [ ] **Step 2: 运行全部自动验证**

Run:

```powershell
$env:PYTHONUTF8='1'
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
git diff --check 472cb19d..HEAD
```

Expected:

- 54 项单元测试全部 PASS。
- 仓库检查输出 `PASS active design sources are consistent`。
- 色差自检 6 项 PASS，并输出 `自检通过`。
- `git diff --check` 无输出，退出码 0。

- [ ] **Step 3: 核对提交范围与工作树状态**

Run:

```powershell
git status --short --branch
git log --oneline 472cb19d..HEAD
```

Expected: 工作树干净；范围内只有已批准规格／实施计划、检查器／测试迁移和清单／制度迁移，不包含正式美术候选或无关文件。

- [ ] **Step 4: 请求独立代码审查**

向审查者提供设计规格、实施计划与 `472cb19d..HEAD`，要求逐项确认：

```text
1. 当前实现是否彻底删除 generation_input_status 及输入许可语义；
2. 任意项目图片是否不再被授权状态阻止作为生成参考；
3. 来源、指纹、尺寸、用途列表与第三方内容边界是否仍受校验；
4. 活跃美术制度是否无旧门禁，历史决策记录是否保持可追溯；
5. 是否存在 Critical、Important 或 Minor 问题。
```

Expected: 审查结论 `Ready to merge: Yes`，且没有未解决的 Critical 或 Important 问题；Minor 问题需修复或经用户明确接受后才能完成。
