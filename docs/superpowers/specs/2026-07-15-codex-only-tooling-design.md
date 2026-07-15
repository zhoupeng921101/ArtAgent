# Codex 单一执行环境迁移设计

日期：2026-07-15  
状态：待用户书面审核

## 1. 目标

将仓库从“双平台适配”收敛为 Codex 单一执行环境。迁移完成后，Codex 负责设计、美术生产、生图、脚本、隔离评审与制度维护；仓库不再保留 Claude Code 兼容层、入口或用户文案。

## 2. 唯一入口与事实源

- 项目技能唯一入口：`.agents/skills/game-ui-art/SKILL.md`。
- 项目规则继续由 `AGENTS.md`、`docs/产品定义.md`、`docs/art-direction.md`、`docs/prompts.md`、`docs/review-framework.md`、`docs/技法库.md` 与 `docs/视觉元素库.md` 提供。
- `.agents` 技能只负责把 Codex 能力接入上述事实源，不复制第二套产品或视觉规则。
- Codex 内置 gpt-image-2 是默认生图与局部编辑通道；API 脚本只作已有密钥条件下的批量备用通道。

## 3. 删除与替换范围

- 删除 `.claude/` 下的项目技能适配层，不保留跳转文件、软兼容或重复技能。
- 将生产工具中的用户提示“告诉 Claude”替换为“告诉 Codex”。
- 全仓当前树清除 `Claude`、`.claude` 与 `Anthropic` 的活跃引用；Git 历史不改写。
- 不修改产品定义、视觉条款、资产规格、第三方参考图或已批准的参考边界。

## 4. 防回归门禁

扩展 `scripts/repo_check.py` 与 `tests/test_repo_check.py`：

- `.claude/` 目录存在即失败。
- 活跃 Markdown、Python、JSON 与项目技能中出现 `Claude`、`.claude` 或 `Anthropic` 即失败。
- `.agents/skills/game-ui-art/SKILL.md` 必须存在，并明确使用 Codex 与 gpt-image-2。
- 检查器应排除 `.git/`、原始二进制素材和运行时缓存，避免扫描历史对象或图片字节。
- 错误信息必须指出文件与命中的旧平台标记。

迁移规格与实施计划在执行期间可以描述旧平台；最终提交前必须重写为 Codex 当前态，保证当前树的全仓扫描为零命中。

## 5. 技能迁移验证

按技能编写规范执行 RED／GREEN：

1. RED：在双技能入口仍存在时，给独立子代理一个项目美术任务定位场景；若其选择 `.claude`、并列两个入口或无法指出唯一入口即记为失败。同时先写仓库回归测试，使旧适配目录和旧助手文案在迁移前产生确定性失败。
2. GREEN：删除旧适配层后，用全新子代理执行同类定位场景；它必须只选择 `.agents/skills/game-ui-art/SKILL.md`，并正确指出必读事实源、生图通道与 B 关隔离要求。
3. 独立审查者只看最终树和测试证据，确认没有通过隐藏兼容文件恢复双入口。

## 6. 不做范围

- 不重写 Git 历史中的旧名称。
- 不创建个人级 Codex 插件或把项目技能安装到用户全局目录。
- 不改变美术流水线、产品玩法、风格圣经或 Hero 资产规格。
- 不生成或编辑图片。

## 7. 验收

- 当前 Git 树中不存在 `.claude/`。
- 当前 Git 树对 `Claude|\.claude|Anthropic` 的大小写不敏感搜索为零命中。
- `.agents/skills/game-ui-art/SKILL.md` 是唯一项目技能入口。
- 候选预览页提示用户“告诉 Codex”。
- 技能 RED／GREEN 验证成立。
- 仓库单元测试、`repo_check.py`、`gate_check.py --selftest` 与 `git diff --check` 全部通过。
- 第三方图片继续保持 Git 忽略且未跟踪。
