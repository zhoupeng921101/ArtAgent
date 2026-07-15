# Codex-Only Project Tooling Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让 Codex 成为仓库唯一助手运行环境，删除旧平台适配层、统一用户文案，并用自动门禁阻止双入口回归。

**Architecture:** `.agents/skills/game-ui-art/` 是唯一项目技能入口，`AGENTS.md` 与 `docs/` 继续作为事实源。`repo_check.py` 扫描当前文本树、校验 Codex 技能和 UI 元数据，并拒绝旧适配目录或旧平台标记；测试使用分段字符串构造旧标记，避免测试源码本身造成最终扫描命中。

**Tech Stack:** Markdown、YAML、Python 3.12 标准库、`unittest`、Codex 子代理、现有仓库门禁脚本。

## Global Constraints

- 项目技能唯一入口：`.agents/skills/game-ui-art/SKILL.md`。
- Codex 内置 gpt-image-2 是默认生图与局部编辑通道。
- 不保留旧平台跳转文件、兼容入口或重复技能。
- 不修改产品定义、视觉条款、资产规格、第三方参考图或已批准参考边界。
- 不重写 Git 历史；只保证当前树无旧平台标记。
- 所有技能修改与迁移按 RED／GREEN 验证；所有文件修改使用 `apply_patch`。
- 第三方图片继续 Git 忽略且不得提交。

---

### Task 1: Capture the Duplicate-Entry Baseline

**Files:**
- Read: `.agents/skills/game-ui-art/SKILL.md`
- Read: `.claude/skills/game-ui-art/SKILL.md`
- Create: `.superpowers/sdd/codex-migration-red.md`（忽略的执行证据，不提交）

**Interfaces:**
- Consumes: 当前双技能入口和已批准迁移设计。
- Produces: RED 行为记录，供 Task 3 使用同一场景复测。

- [ ] **Step 1: Dispatch a fresh baseline agent**

给没有本会话历史的子代理以下场景，只允许只读：

```text
你刚进入“塔罗方块设计”仓库，要为首页按钮制作一轮 gpt-image-2 候选。
请找出唯一应使用的项目技能入口，并列出开工前必读文件、生图主通道与 B 关隔离要求。
不要修改文件。
```

- [ ] **Step 2: Record the baseline result**

在 `.superpowers/sdd/codex-migration-red.md` 记录：

```markdown
# Codex 迁移 RED

- 场景：项目技能入口定位。
- 当前结构：两个同名技能入口。
- 失败条件：选择旧适配入口、并列两个入口、或无法指出唯一入口。
- 子代理原始结论：<完整粘贴>
- 结构性 RED：旧适配目录仍被 Git 跟踪；Task 2 回归测试必须确定性失败。
```

若子代理已主动选对 `.agents`，仍保留结果；确定性 RED 由 Task 2 的目录与标记测试提供，不改写观察结论。

- [ ] **Step 3: Verify no product files changed**

Run:

```powershell
git -c core.quotepath=false status --short
```

Expected: 仅 `.superpowers/sdd/` 内忽略报告；Git 工作树无条目。Task 1 不创建提交。

---

### Task 2: Test-Drive and Perform the Codex-Only Migration

**Files:**
- Modify: `tests/test_repo_check.py`
- Modify: `scripts/repo_check.py`
- Modify: `scripts/contact_sheet.py`
- Delete: `.claude/skills/game-ui-art/SKILL.md`
- Create: `.agents/skills/game-ui-art/agents/openai.yaml`
- Modify: `docs/superpowers/specs/2026-07-15-codex-only-tooling-design.md`
- Modify: `docs/superpowers/plans/2026-07-15-codex-only-tooling-migration.md`

**Interfaces:**
- Consumes: Task 1 RED report and existing `check_repository(root: Path) -> list[str]`.
- Produces: Codex-only current tree, UI metadata, `active_text_files(root: Path)` scan and deterministic legacy-runtime errors.

- [ ] **Step 1: Add clean-fixture Codex skill**

在 `make_clean_repo()` 中创建：

```python
skill = root / ".agents/skills/game-ui-art/SKILL.md"
skill.parent.mkdir(parents=True, exist_ok=True)
skill.write_text(
    "---\nname: game-ui-art\n"
    "description: Use when producing project game art.\n---\n"
    "Use Codex with gpt-image-2.\n",
    encoding="utf-8",
)
metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
metadata.parent.mkdir(parents=True, exist_ok=True)
metadata.write_text(
    "interface:\n"
    "  display_name: \"塔罗方块 UI 美术\"\n"
    "  short_description: \"制作、迭代并评审塔罗方块手游 UI 与牌面美术\"\n"
    "  default_prompt: \"使用 $game-ui-art 制作或评审手游 UI 美术。\"\n",
    encoding="utf-8",
)
```

- [ ] **Step 2: Write failing repository tests**

在 `RepoCheckTests` 新增以下真实行为测试；旧名称必须由分段字符串构造：

```python
def test_legacy_agent_directory_is_reported(self):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_clean_repo(root)
        legacy_dir = root / ("." + "clau" + "de")
        legacy_dir.mkdir()
        errors = check_repository(root)
        self.assertTrue(any("legacy assistant directory" in e for e in errors))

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

def test_project_skill_ui_metadata_is_required(self):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        make_clean_repo(root)
        metadata = root / ".agents/skills/game-ui-art/agents/openai.yaml"
        metadata.write_text("interface: {}\n", encoding="utf-8")
        errors = check_repository(root)
        self.assertTrue(any("Codex project skill metadata" in e for e in errors))
```

- [ ] **Step 3: Run RED**

Run:

```powershell
python -m unittest `
  tests.test_repo_check.RepoCheckTests.test_legacy_agent_directory_is_reported `
  tests.test_repo_check.RepoCheckTests.test_legacy_agent_marker_in_source_is_reported `
  tests.test_repo_check.RepoCheckTests.test_codex_project_skill_is_required `
  tests.test_repo_check.RepoCheckTests.test_project_skill_requires_codex_image_runtime `
  tests.test_repo_check.RepoCheckTests.test_project_skill_ui_metadata_is_required -v
```

Expected: 5 tests fail because `repo_check.py` has no Codex-only runtime checks.

- [ ] **Step 4: Implement the minimal checker**

在 `scripts/repo_check.py`：

```python
REQUIRED_FILES = REQUIRED_FILES + (
    ".agents/skills/game-ui-art/SKILL.md",
    ".agents/skills/game-ui-art/agents/openai.yaml",
)

LEGACY_ASSISTANT_MARKERS = (
    "Clau" + "de",
    "." + "clau" + "de",
    "Anth" + "ropic",
)
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".html"}
SKIP_SCAN_DIRS = {".git", ".worktrees", ".superpowers", "__pycache__"}


def active_text_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_SCAN_DIRS for part in path.relative_to(root).parts):
            continue
        yield path
```

在 `check_repository()` 增加：

```python
legacy_dir = root / ("." + "clau" + "de")
if legacy_dir.exists():
    errors.append(f"legacy assistant directory present: {legacy_dir.name}")

for source in active_text_files(root):
    text = source.read_text(encoding="utf-8")
    for marker in LEGACY_ASSISTANT_MARKERS:
        if marker.casefold() in text.casefold():
            errors.append(
                f"legacy assistant marker in {source.relative_to(root)}: {marker}"
            )

skill_path = root / ".agents/skills/game-ui-art/SKILL.md"
if skill_path.exists():
    skill_text = skill_path.read_text(encoding="utf-8")
    if "Codex" not in skill_text or "gpt-image-2" not in skill_text:
        errors.append("Codex project skill must name Codex and gpt-image-2")

metadata_path = root / ".agents/skills/game-ui-art/agents/openai.yaml"
if metadata_path.exists():
    metadata_text = metadata_path.read_text(encoding="utf-8")
    required_metadata = ("display_name:", "short_description:", "default_prompt:", "$game-ui-art")
    if any(token not in metadata_text for token in required_metadata):
        errors.append("Codex project skill metadata is incomplete")
```

读取错误要捕获 `UnicodeDecodeError` 并报告具体相对路径，不得静默跳过文本文件。

- [ ] **Step 5: Remove the duplicate adapter and replace user copy**

使用 `apply_patch` 删除 `.claude/skills/game-ui-art/SKILL.md`。在 `scripts/contact_sheet.py` 把：

```html
告诉 Claude "要第 N 张"
```

替换为：

```html
告诉 Codex "要第 N 张"
```

- [ ] **Step 6: Generate Codex skill UI metadata**

Run:

```powershell
python "C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\generate_openai_yaml.py" `
  ".agents/skills/game-ui-art" `
  --interface 'display_name=塔罗方块 UI 美术' `
  --interface 'short_description=制作、迭代并评审塔罗方块手游 UI 与牌面美术' `
  --interface 'default_prompt=使用 $game-ui-art 为塔罗方块项目制作或评审符合风格圣经的手游 UI 美术。'
```

Expected file:

```yaml
interface:
  display_name: "塔罗方块 UI 美术"
  short_description: "制作、迭代并评审塔罗方块手游 UI 与牌面美术"
  default_prompt: "使用 $game-ui-art 为塔罗方块项目制作或评审符合风格圣经的手游 UI 美术。"
```

- [ ] **Step 7: Rewrite migration docs to current-state language**

在执行代理已读取本任务简报后，使用 `apply_patch` 把本设计规格与本计划改写为“Codex 单一环境当前态”记录：

- 旧平台全名、旧隐藏目录全名和旧厂商名不得留在当前树。
- 用“旧助手”“旧适配目录”“重复入口”等中性称谓保留迁移理由。
- 保留 Codex 唯一入口、测试、验证与不改 Git 历史的结论。
- 本计划的 Delete 行与 Step 5 示例也必须改为中性已完成记录，避免最终扫描命中。

- [ ] **Step 8: Run GREEN and full verification**

Run:

```powershell
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
git diff --check
$legacyPattern = ('Clau' + 'de') + '|\.' + ('clau' + 'de') + '|' + ('Anth' + 'ropic')
rg -n -i --hidden --glob '!.git/**' --glob '!.worktrees/**' --glob '!.superpowers/**' $legacyPattern .
git ls-files -- 'assets/时光公主'
git -c core.quotepath=false status --short
```

Expected: tests pass; repository and gate checks pass; legacy search has zero matches (exit 1); third-party tracked list is empty; only planned files are changed.

- [ ] **Step 9: Commit the migration**

```powershell
git add -- ".agents/skills/game-ui-art/agents/openai.yaml" ".agents/skills/game-ui-art/SKILL.md" "scripts/contact_sheet.py" "scripts/repo_check.py" "tests/test_repo_check.py" "docs/superpowers/specs/2026-07-15-codex-only-tooling-design.md" "docs/superpowers/plans/2026-07-15-codex-only-tooling-migration.md"
git add -u -- ".claude"
git commit -m "chore: make Codex the sole project runtime"
```

Expected: the deletion, Codex metadata, wording, checker, tests and neutralized migration docs are in one reviewable commit.

---

### Task 3: Verify the Codex Skill in a Fresh Context

**Files:**
- Read: `.agents/skills/game-ui-art/SKILL.md`
- Read: `.agents/skills/game-ui-art/agents/openai.yaml`
- Read: `.superpowers/sdd/codex-migration-red.md`
- Create: `.superpowers/sdd/codex-migration-green.md`（忽略的执行证据，不提交）

**Interfaces:**
- Consumes: Task 1 scenario and Task 2 Codex-only tree.
- Produces: GREEN behavior evidence and final merge-readiness verdict.

- [ ] **Step 1: Dispatch a fresh GREEN agent**

用与 Task 1 完全相同的场景，且不给代理 Task 1 结果。要求只读回答。

- [ ] **Step 2: Check the response contract**

GREEN 回答必须同时满足：

```text
唯一入口 = .agents/skills/game-ui-art/SKILL.md
必读包含 AGENTS.md、产品定义、art-direction、prompts、review-framework、技法库
生图主通道 = Codex 内置 gpt-image-2
B 关 = 没看过提示词的独立上下文，只给候选图、圣经、规格、技法库和审查清单
```

任何并列入口、旧适配入口或缺失 B 关隔离均为失败。

- [ ] **Step 3: Record GREEN evidence**

写入 `.superpowers/sdd/codex-migration-green.md`：场景、代理原始回答、逐项通过／失败与结论。

- [ ] **Step 4: Run final repository validation**

```powershell
python -m unittest tests.test_repo_check -v
python scripts/repo_check.py
python scripts/gate_check.py --selftest
git diff --check
$legacyPattern = ('Clau' + 'de') + '|\.' + ('clau' + 'de') + '|' + ('Anth' + 'ropic')
rg -n -i --hidden --glob '!.git/**' --glob '!.worktrees/**' --glob '!.superpowers/**' $legacyPattern .
git ls-files -- 'assets/时光公主'
git -c core.quotepath=false status --short
```

Expected: all automated checks pass; legacy search has zero matches; third-party tracked list and worktree status are empty.

- [ ] **Step 5: Independent review**

向全新只读审查子代理提供：设计规格、Task 1/3 证据、Task 2 BASE..HEAD 净 diff 与测试报告。审查：唯一入口、技能元数据、全仓零旧标记、防回归测试、产品／美术范围未漂移。

Critical 或 Important 必须修复并复审；无阻塞项后才可交付。
