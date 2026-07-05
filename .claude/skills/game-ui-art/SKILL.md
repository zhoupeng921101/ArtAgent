---
name: game-ui-art
description: 用 gpt-image-2 生成手机游戏 UI 美术素材的流水线。当用户要生图、出图、提取画风、做风格锚/风格圣经、画线稿、上色、做图标/按钮/边框/面板/卡牌/塔罗牌美术、抠图去背景、全家福巡检、改图迭代、评审验收素材时使用。
---

# 手游 UI 美术流水线（Claude Code 适配层）

**本项目的执行主环境是 Codex**（内置 gpt-image-2 生图与局部编辑）；Claude Code 侧
主要承担设计、评审、脚本与制度维护。唯一事实源：

- [AGENTS.md](../../../AGENTS.md) —— 角色、流水线、铁律、脚本总览（先读）
- [docs/art-direction.md](../../../docs/art-direction.md) —— 章程、圣经/规格单模板、四道关验收、外审制度
- [docs/prompts.md](../../../docs/prompts.md) —— 全部提示词模板（T0-T8）与失败模式速查
- [docs/review-framework.md](../../../docs/review-framework.md) —— 审查框架（预筛/B 关轴系与教学化输出）
- 脚本在 `scripts/`（仓库根）

按上述文件执行即可，本文件只补 Claude Code 环境特有的两点：

## 1. Claude Code 侧的生图通道（仅当用户明确要在这边生图时）

- **A · ChatGPT 网页自动化**：Chrome 扩展已连接时可用，手册见
  [docs/chatgpt-web.md](../../../docs/chatgpt-web.md)
- **B · 剪贴板半自动**：`Set-Clipboard` 完整提示词 → 用户去 ChatGPT 粘贴生成 →
  结果存当前阶段目录（线稿→`assets/02-线稿/`，上色→`assets/03-候选/`）
- **C · API**：`python scripts/api_gen.py`（需 OPENAI_API_KEY）

正常情况下生图发生在 Codex，这三条只是兜底。

## 2. B 关隔离评审的 Claude Code 实现

用 Agent 工具起子代理：只传候选图路径、`assets/01-风格锚/风格圣经.md`、该资产规格单、
`docs/技法库.md`（**禁止**传生图提示词、台账、当轮对话内容），按 art-direction.md
四-B 清单逐条返回 是/否 + 指认区域 + 条款编号。
