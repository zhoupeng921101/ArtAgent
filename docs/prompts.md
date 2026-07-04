# 提示词模板库

所有模板中 `[...]` 为待填空。提示词用英文写（生图模型对英文最稳），图内文字可用中文。
每条生成提示词 = **风格锚前缀 + 模板正文**，风格锚一次都不能省——模型没有跨请求记忆，漏一次就漂一次。
**唯一例外：T1 线稿只取风格锚中的线条特征描述**（不带色板/光照/气质字段，否则会污染黑白线稿）。

## T0 · 风格锚提取（执行代理自己看图完成，不用生图模型）

直接查看参考图，按下面框架输出风格锚，存到 `assets/01-风格锚/<名称>.md`（后续扩充为
风格圣经，见 docs/art-direction.md 第二节），请用户确认后才投产：

```
Art style anchor: [媒介与渲染方式，如 hand-painted 2D mobile game art,
soft cel shading with painterly texture], [线条特征，如 clean dark-brown
outlines of uniform weight], [色板：5-7 个具名颜色带 hex，如 warm muted
palette (antique gold #C9A227, deep teal #1F4E5F, parchment #EFE3C6,
oxblood #6E1E2B, ink #2B2B2B)], [光照，如 soft ambient lighting],
[细节密度，如 medium detail density], [气质，如 whimsical mystical mood].
NOT photorealistic, NOT 3D render, NOT neon, NOT anime, no lens effects.
```

要点：只描述风格不描述主体；80–120 词；**禁止项（NOT 列表）必须写**；
色板 hex 从参考图实际取色。风格锚文件里同时记录：参考图路径、提取日期、已定稿基准图列表。

## T1 · 干净线稿

```
[风格锚中仅线条部分]
Clean black and white line art of [主体], outline only.
Uniform bold line weight, smooth confident strokes, all shapes fully
CLOSED (no gaps in outlines), no shading, no hatching, no gradients,
no gray fills, no solid black areas. Pure white background, high contrast.
```

要点：闭合线条是重点（开放线条会让上色阶段区域判断混乱）；**构图尽量在线稿阶段定稿**，
这是两段式流程的最大价值——线稿阶段人工改动成本最低。

## T2 · 线稿上色（edits：第一张传线稿，可再传一张已定稿成品做风格参考）

```
[风格锚前缀]
Colorize this line art. PRESERVE the exact linework: do not redraw, move,
thicken, or erase any lines. Keep the original composition, proportions
and all details unchanged. Flat cel-shaded coloring using ONLY this palette:
[色板 hex 列表]. Soft ambient light, minimal shading,
no new elements, no background change.
```

注意：gpt-image 系是"重绘式"编辑，线条必然轻微漂移；约束句能显著缓解但不能根除。
同时传成品参考图时加一句：`Color it in the same style and palette as the second image.`

## T3 · 单个图标 / UI 元件（白底出图，之后 remove_bg.py 抠透明）

```
[风格锚前缀]
Game UI icon asset: a single [法术书/金币袋/生命药水...], one object only.
Perfectly centered, fills about 80% of the canvas, equal padding on all sides.
Clean vector-like shapes, strong silhouette, reads clearly at 64px.
On a solid pure white background (#FFFFFF). No drop shadow, no cast shadow,
no reflection, no ground plane, no text, no border, no extra elements.
```

批量同风格小图标：一次出 **3×3 网格**（"9 icons in a 3x3 grid, equal cell size"）再切图，
比逐个生成风格更统一。

## T4 · 按钮（含文字）

```
[风格锚前缀]
Mobile game UI button asset: a rounded rectangle button labeled "[开始]"
in bold game font, text perfectly centered and legible, ensure the text
appears exactly once and is spelled correctly.
[金色浮雕边缘/蓝色宝石质感...], front-facing, no perspective tilt.
Single button only, centered, on a solid pure white background.
No drop shadow outside the button shape, no extra decorations.
```

图内文字规则：放引号里；生僻词逐字母拼写；小号密集文字建议 quality=high；
整套 UI 想字体统一的话，最稳还是生成无字底钮 + 后期排版。

## T5 · 九宫格面板 / 边框

```
[风格锚前缀]
Game UI panel frame asset: an ornate decorative rectangular frame,
[雕花金属/藤蔓木质...] corners and edges, the center area completely EMPTY
(plain flat fill) for nine-slice scaling. Symmetrical left-right AND
top-bottom. Uniform border thickness on all four sides. Centered,
on a solid pure white background, no drop shadow, no text.
```

模型不懂"九宫格切片"，只能靠"四角对称、边厚均匀、中心留空"逼近，切片仍需人工。

## T6 · 塔罗牌面

```
[风格锚前缀]
Tarot card illustration, portrait orientation 2:3. Ornate [Art Nouveau
gold-leaf...] border frame with intricate corners, PERFECTLY SYMMETRICAL
left and right. Inside the frame: [该卡主体与象征物，见下方牌义提示].
In the symbolic tradition of Rider-Waite-Smith tarot, reimagined in the
anchor style. Vertical centered composition, main figure on the central axis.
Leave a clear empty banner area at the bottom (about 12% of card height)
for the card title — do NOT render any text or letters anywhere.
Keep all important details away from the outer 5% of the edges.
```

- 尺寸 1024×1536（2:3，接近塔罗 70×120mm）。
- **牌名区留白不渲染文字**，后期用真实字体统一排版——这是整套牌字体一致的唯一可靠办法。
- 牌义符号学：模型对韦特（RWS）体系先验很强，提示词写全公认符号
  （愚者=悬崖边回望的旅人+小狗+行囊；塔=雷击高塔+坠落人影+皇冠...）。
- 进阶（边框像素级一致）：先定稿一张"空框模板"（中心纯色留空），
  之后每张卡用 edits 把画芯合成进模板，而不是每次重画边框。

## T7 · 卡背

```
[风格锚前缀]
Tarot card back design, portrait 2:3. Perfectly symmetrical ornamental
pattern, mirrored left-right AND rotationally symmetric (looks identical
upside down). [星空曼陀罗/金线几何...]. No text, no letters, no figures
with a clear "up" direction. Keep pattern away from the outer 5% edges.
```

卡背必须 180° 旋转对称，否则逆位抽牌穿帮。

## T8 · 迭代修复（改图必用此模板，且**永远从原图出发**，禁止拿上一轮输出继续改）

```
[原图作为 edits 输入]
Change ONLY: [唯一一处要改的内容].
Keep everything else EXACTLY the same: composition, palette, line weight,
all other elements, background. Do not add or remove anything.
```

一次只改一处；要改多处就分多轮，每轮都从当前定稿原图出发。

**Codex 局部编辑模式适用本模板**：框选/mask 要改的区域，提示词只写改动项 + preserve list。
注意 gpt-image-2 的 mask 是"提示词式"软约束，不保证像素级贴合 mask 边缘——
改完仍要打开新旧两图对比，确认非目标区域未被动。

## 失败模式速查

| 症状 | 补救 |
|---|---|
| 假透明（画了棋盘格/无 alpha） | gpt-image-2 根本不支持透明。出纯白底 + `remove_bg.py`；发光/半透明边缘用双底渲染法：白底黑底各出一张 → `python scripts/dual_bg_alpha.py 白底.png 黑底.png -o 透明.png` |
| 风格漂移（第 20 张和第 1 张不像一套） | 检查是否漏贴风格锚；edits 挂 1–2 张定稿参考图；重述 preserve list |
| 画面越来越黄/暖（"尿黄滤镜"） | 提示词加 `neutral white balance, no warm filter, no sepia tint`；避免 cinematic/golden hour 字眼；**开新会话**重传原图（同会话连续生成会累积暖化） |
| 多轮编辑后变糙（复印件效应） | 永远从原始定稿出发，不做输出→输入链式编辑 |
| 图内文字乱码 | 引号+全大写；逐字母拼写；或不渲染文字改后期排版 |
| 改 A 动了 B | T8 模板 + 显式 preserve list |
| 凭空多出杂物 | 结尾挂约束串 `no extra elements, no text, no watermark, no border` |
| 线稿有灰调/大黑块 | 提示词强调 `no shading, no gray fills, no solid black areas` |
