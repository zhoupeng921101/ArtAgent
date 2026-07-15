# Codex 单一环境当前态设计

日期：2026-07-15
状态：已实施

## 1. 当前目标

仓库只保留 Codex 项目技能入口。Codex 承担设计、美术生产、生图、脚本、隔离评审与制度维护；当前树不保留旧助手入口、兼容层或用户文案。

## 2. 唯一入口与事实源

- 项目技能唯一入口：`.agents/skills/game-ui-art/SKILL.md`。
- 唯一性通过枚举当前活跃树中所有文件确定；文件名按 `skill.md`、技能父目录名按 `game-ui-art` 分别做大小写不敏感识别，不依赖操作系统 glob 的大小写语义。
- 规范入口只接受精确拼写 `.agents/skills/game-ui-art/SKILL.md`；任何路径或大小写变体均是重复入口。
- 界面元数据：`.agents/skills/game-ui-art/agents/openai.yaml`。
- 项目规则继续由 `AGENTS.md`、`docs/产品定义.md`、`docs/art-direction.md`、`docs/prompts.md`、`docs/review-framework.md`、`docs/技法库.md` 与 `docs/视觉元素库.md` 提供。
- `.agents` 技能只负责把 Codex 能力接入上述事实源，不复制第二套产品或视觉规则。
- Codex 内置 gpt-image-2 是默认生图与局部编辑通道；API 脚本只作已有密钥条件下的批量备用通道。

## 3. 当前树结构

- 旧适配目录及重复入口已删除，不保留跳转文件、软兼容或隐藏副本。
- 候选预览页的用户提示统一为“告诉 Codex”。
- Git 历史不改写；门禁只约束当前活跃树。

## 4. 防回归门禁

`scripts/repo_check.py` 实施以下检查：

- Codex 技能与界面元数据文件必须存在。
- 项目技能必须明确命名 Codex 与 gpt-image-2。
- 界面元数据顶层只允许 `interface`、`dependencies` 与 `policy`，三者均不得重复；重复或未支持字段都必须报告字段名与相对路径。
- `interface` 顶层 key 规范化 plain、双引号、单引号及冒号前空格后必须恰好出现一次；其区块内每个非空非注释缩进行都必须是可识别字段，不得静默跳过畸形、未知或重复字段。
- `display_name`、`short_description` 与 `default_prompt` 字段 key 采用同一规范化规则并各恰好出现一次，值必须是双引号单行字符串；错误必须报告元数据相对路径与行号。
- `short_description` 长度为 25–64 字符；`default_prompt` 必须包含独立 `$game-ui-art` 令牌，令牌相邻字符不得为 Unicode 字母数字、下划线或连字符。
- YAML 文档标记 `---` 与 `...` 只允许位于顶层；任何缩进文档标记均非法。
- 当前活跃树中除规范入口外的任何 `game-ui-art/SKILL.md` 都是重复项目技能入口。
- 项目技能必须以精确材料名列出 B 关的“审查框架”与“四-B 清单”。
- 旧适配目录存在即失败。
- 活跃 Markdown、Python、JSON、YAML 与 HTML 文本中出现三个分段构造的历史运行时标记即失败。
- 扫描排除 `.git`、`.worktrees`、`.superpowers` 与 `__pycache__`，不读取历史对象、执行证据或运行时缓存。
- 任一受检文本无法按 UTF-8 解码时，错误必须指出具体相对路径，不得静默跳过。

## 5. 验证设计

- 五个聚焦回归测试先证明缺失 Codex-only 检查时的 RED，再验证最小实现的 GREEN。
- 额外回归测试证明非 UTF-8 活跃文本会被确定性报告。
- 仓库验收要求单元测试、`repo_check.py`、`gate_check.py --selftest` 与 `git diff --check 777f09ec6f35d19b48f9828dd3dab38b292e0d44..HEAD` 全部通过。
- 当前树对三个历史标记的大小写不敏感搜索必须零命中。

## 6. 范围边界

- 不修改产品定义、视觉条款、资产规格、第三方参考图或已批准的参考边界。
- 不生成或编辑图片。
- 第三方原图继续保持 Git 忽略且未跟踪。
