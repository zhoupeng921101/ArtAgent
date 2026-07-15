# Codex 单一环境迁移实施记录

**目标：** 让 Codex 成为仓库唯一助手运行环境，清理重复入口，统一用户文案，并以自动门禁防止回归。

**当前架构：** `.agents/skills/game-ui-art/` 是唯一项目技能入口，`AGENTS.md` 与 `docs/` 继续作为事实源。`repo_check.py` 扫描当前活跃文本树、校验 Codex 技能和 UI 元数据，并拒绝旧适配目录或历史运行时标记。

**技术栈：** Markdown、YAML、Python 3.12 标准库、`unittest`、Codex 项目技能和现有仓库门禁脚本。

## 全局约束

- 项目技能唯一入口是 `.agents/skills/game-ui-art/SKILL.md`。
- Codex 内置 gpt-image-2 是默认生图与局部编辑通道。
- 不保留旧助手跳转文件、兼容入口或重复技能。
- 不修改产品定义、视觉条款、资产规格、图片或参考清单。
- 不改写 Git 历史；只保证当前树无历史运行时标记。
- 代码行为按 RED→GREEN 验证；所有手工文件修改使用 `apply_patch`。
- 第三方原图继续 Git 忽略且不得提交。

---

## 已完成记录

### 1. 结构性 RED 基线

- 新协作者在行为上能够选中 `.agents` 项目技能。
- 旧适配目录仍受 Git 跟踪，因此结构上存在重复入口，RED 成立。
- 基线证据保存在忽略的 `.superpowers/sdd/` 执行目录中，不纳入产品文件或提交。

### 2. 测试先行

- `make_clean_repo()` 创建 Codex 项目技能与完整 UI 元数据。
- 五个聚焦回归测试分别覆盖：旧适配目录、源码历史标记、缺少 Codex 项目技能、技能未命名 Codex 图像运行时、UI 元数据不完整。
- 五项测试在产品实现前全部因缺失目标行为失败。
- 另一项测试覆盖受检文本的 UTF-8 解码失败，要求返回具体相对路径而不是崩溃。
- 元数据强化回归先证明旧检查无法拒绝过短／过长短描述、三个未用双引号的 interface 字段，以及仅在其他字段出现 `$game-ui-art` 的无效默认提示词。
- 独立审查回归先证明旧检查会接受未支持的顶层 metadata 字段，也无法发现活跃树其他路径中的第二个 `game-ui-art/SKILL.md`。
- 终审回归证明重复 `interface`、`dependencies` 或 `policy` 顶层字段可绕过旧检查，并覆盖大小写变体 `skill.md`／`Skill.Md` 在大小写敏感文件系统上的遗漏。
- B 关材料回归要求项目技能同时包含精确名称“审查框架”与“四-B 清单”。
- 最终接口回归覆盖双引号／单引号／冒号前空格字段 key 的语义重复、未知与畸形缩进行、缩进 YAML 文档标记，以及三种包含 `$game-ui-art` 子串但不构成独立令牌的默认提示词。
- 规范格式回归进一步覆盖 block scalar、Tab、单／四空格缩进、固定字段乱序、`...` 前置、重复 `---`、多文档、额外顶层／缩进行，并把先前接受的 quoted/spaced key 改为拒绝。

### 3. 最小检查器实现

- `REQUIRED_FILES` 包含 Codex 项目技能和 `agents/openai.yaml`。
- `active_text_files(root: Path)` 扫描 Markdown、Python、JSON、YAML 与 HTML，排除 Git 数据、worktree 容器、执行证据与运行时缓存。
- 三个历史运行时标记在代码和测试中都通过分段字符串构造，避免当前树自我命中。
- 旧适配目录、活跃文本历史标记、技能内容和 UI 元数据都产生确定性错误。
- 所有受检文本按 UTF-8 读取；解码错误会报告具体相对路径。
- 元数据校验器不依赖 PyYAML，也不尝试通用 YAML key 规范化；它只接受 skill-creator 生成器的项目规范子集。
- 校验器至多剥离一个精确首行 `---` 与一个精确末行 `...`，随后要求剩余内容恰好四行：plain `interface:`，以及两个空格缩进、固定顺序的 `display_name`、`short_description`、`default_prompt`。
- 三字段值必须为可由 JSON 解码的双引号单行字符串；Tab、不一致缩进、quoted/spaced key、block scalar、空行、注释、多文档与任何额外内容都产生包含相对路径和原因的格式错误。
- 本项目 `agents/openai.yaml` 不使用 `dependencies` 或 `policy`，出现任一字段即偏离规范四行格式并失败。
- `short_description` 按 Python 字符数计算必须为 25–64；`default_prompt` 通过有边界正则匹配独立 `$game-ui-art`，前后 Unicode 字母数字、下划线或连字符都会使匹配失败。
- `project_skill_entries(root: Path)` 枚举当前活跃树全部文件，使用 `casefold()` 同时识别 `skill.md` 文件名与 `game-ui-art` 父目录名的大小写变体，排除 `.git`、`.worktrees`、`.superpowers` 与 `__pycache__`；只有大小写与路径均精确匹配 `.agents/skills/game-ui-art/SKILL.md` 的入口合法。

### 4. 当前树收敛

- 重复技能适配文件已删除，旧适配目录下不创建跳转、兼容或隐藏文件。
- `scripts/contact_sheet.py` 的用户提示已统一为“告诉 Codex”。
- `agents/openai.yaml` 由标准技能元数据生成器原样创建，当前 interface 为：
  - `display_name`：“塔罗方块 UI 美术”。
  - `short_description`：“制作、迭代并评审塔罗方块手游 UI、塔罗牌面与方块美术”，Python 字符数为 27。
  - `default_prompt`：“使用 `$game-ui-art` 为塔罗方块项目制作或评审符合风格圣经的手游 UI 美术。”
- 设计规格和本记录使用中性当前态语言，不在活跃树保留历史全名。
- 项目技能的 B 关材料固定写为“候选图、风格圣经、资产规格单、技法库、审查框架与四-B 清单”。

### 5. 验证契约

交付前必须同时满足：

1. `python -m unittest tests.test_repo_check -v` 零失败。
2. `python scripts/repo_check.py` 通过。
3. `python scripts/gate_check.py --selftest` 通过。
4. `git diff --check 777f09ec6f35d19b48f9828dd3dab38b292e0d44..HEAD` 通过。
5. 当前树对三个分段历史标记的大小写不敏感搜索零命中。
6. `git ls-files -- 'assets/时光公主'` 输出为空。
7. Git 状态只包含本次计划内文件，不包含产品、视觉、资产规格、图片或参考清单变更。

### 6. 后续独立验证

- 全新只读上下文应只选择 `.agents/skills/game-ui-art/SKILL.md`，并准确说明必读事实源、Codex 内置 gpt-image-2 主通道与 B 关隔离要求。
- 独立审查只看最终树、RED/GREEN 证据、净 diff 与测试报告，确认唯一入口、元数据、零历史标记、防回归测试和产品／美术范围未漂移。
