# 【兜底通道】ChatGPT 网页自动化操作手册（仅 Claude Code 环境）

> **注意：本项目生图主通道是 Codex 内置 gpt-image-2**（见 AGENTS.md）。本手册只在
> Claude Code 环境需要兜底生图、且 Chrome 扩展可用时使用；Codex 环境请忽略本文件。

用 Chrome 扩展工具（`mcp__claude-in-chrome__*`）驱动 chatgpt.com 生图。
用户的 ChatGPT 订阅背后就是 gpt-image-2（Images 2.0），无需 API key。

## 前置检查

1. 用 ToolSearch 一次性加载浏览器工具：
   `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__find`
2. `tabs_context_mcp` 确认扩展已连接。**没连接就不要硬试**，直接降级到通道 B（剪贴板半自动）。
3. 打开 chatgpt.com，确认已登录。没登录让用户先登录，不要代输账号密码。

## 生图操作流

1. **每个新资产开新会话**（点 New chat）。同一会话连续生图会累积暖色漂移；
   同一资产的小修可以留在同会话，但超过 2–3 轮就开新会话重传原图。
2. 需要参考图/线稿时，用 file_upload 把图片附到输入框。
3. 上传基准参考图（圣经基准图集 1–3 张），把完整提示词（约束锚 + 模板正文）填入输入框发送。
   可以在提示词里带上比例要求（如 "portrait 2:3"）。
4. **等待生成**：Instant 模式通常数秒~十几秒出图，Thinking 模式约 15–30 秒或更久。
   以页面实际渲染完成为准轮询（read_page / 截图），不要按固定时长干等，
   也不要在生成中发下一条消息打断。
5. **下载**：悬停生成图，点图片上的下载按钮 → 文件落到
   `C:\Users\Administrator\Downloads`。然后用 PowerShell 把 Downloads 里
   最新的图片文件移动并改名到**当前阶段目录**（线稿→`assets\02-线稿\`，
   上色→`assets\03-候选\`），命名遵循 AGENTS.md 的
   `<资产名>-<阶段>-v<版本>-c<候选号>` 规则：
   ```powershell
   $f = Get-ChildItem "$env:USERPROFILE\Downloads" -File |
        Where-Object {$_.Extension -in '.png','.jpg','.webp'} |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
   Move-Item $f.FullName "assets\03-候选\愚者-上色-v1-c1.png"
   ```
   移动前核对文件的 LastWriteTime 是最近一两分钟，别搬走用户以前下载的图。
6. 多候选：同一提示词重发 2–3 次（或让 ChatGPT "generate 3 variations"），
   收满候选后用户直接逐张预览挑图。

## 注意

- ChatGPT 网页没有 quality/size 参数可调，比例只能在提示词里要求，
  实际输出比例可能不精确——重要尺寸后期裁切。
- 触发内容审核被拒时，改写提示词规避（通常是人物/神秘学词汇误伤），
  或降级通道 B 让用户手动处理。
- 页面结构随版本变化，以实际 read_page/截图为准找按钮，别依赖记忆中的选择器。
- 免费/Plus 有生图频率限制，命中限制就把剩余任务转通道 B 或暂停等待。
