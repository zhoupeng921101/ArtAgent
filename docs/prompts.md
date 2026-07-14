# gpt-image-2 提示词模板库

## 组装规则

每次请求都由三层组成：① 1–3 张同套系、已批准用于生成且用途明确的参考图；② 当前版本文本约束锚；③ 以下资产模板正文。模型没有跨请求记忆，参考、工艺、几何、NOT 清单与 preserve list 每次都要重述。

参考图主控风格，文字负责限定页面职责、结构和禁区。不得用竞品截图直接要求复制品牌特征。需抠图的 UI 元件用纯白底生成后本地抠图。

## 第三方原始整屏隔离

`参考图清单.json` 中 `TP-UI-01` 至 `TP-UI-07` 是第三方原始竞品整屏，仅作审查／取证，状态统一为 `generation_input_status=raw-fullscreen-forbidden`；不得直接挂载到 gpt-image-2 的生成或编辑请求，也不得称为“参考图主控”输入。

生成请求只能挂自产定稿锚，或另行裁切／遮罩、单独登记指纹且 `generation_input_status=approved` 的局部参考。当前没有此类获批局部参考，因此继续使用自产定稿锚与已批准文本转译约束；不得在本任务中创建裁切图来绕过隔离。首页生成同时固定“中央大卡（展示）→碎片 pill（精确进度）→寻找碎片 PLAY（唯一主行动）”，审查证据不得改变结构或行动语义。

## T0 · 暂定风格锚提取

用途：从获准参考图中提取可验证的共同规律，不直接生产成品。

```text
Study the attached approved references as a set. Produce one neutral presentation board showing only reproducible visual attributes: palette roles, edge treatment, corner language, material response, lighting direction, shadow length, ornament density and illustration/UI separation. Keep equal sample sizes and a clean grid.
Geometry: orthographic samples, no perspective distortion, no product screen mockup, no card text.
NOT: no copied logos or characters, no invented occult sigils, no neon, no pure-black outlines, no gothic horror, no unsupported numeric measurements, no style mixing beyond the references.
```

## T1 · 干净线稿／结构稿

用途：先验证轮廓、比例、层级和安全区；只挂已批准线稿类参考。

```text
Create clean production structure art for [asset], using confident single-weight warm-gray lines on pure white. Show all required layers and safe zones clearly; keep decorative detail subordinate to function.
Geometry: [exact canvas/aspect], centered orthographic view, fixed margins [values], symmetric elements truly symmetric, no cropping, no perspective unless specified.
NOT: no color rendering, no texture, no gradients, no shadows, no sketchy duplicate lines, no lettering, no watermark, no gothic horror, no neon occult symbols.
```

## T2 · 参考图主导上色

用途：在结构批准后按同套系样板上色。

```text
Color the attached approved structure art for [asset], led by the attached approved same-family style references. Preserve the exact silhouette, proportions, safe zones and layer boundaries. Use a soft upper-left key light, restrained warm highlights, short contact shadows and the declared palette roles.
Geometry: exact [aspect/canvas], no silhouette growth, no shifted controls, no cropped edges, preserve all placement geometry.
NOT: no redesign, no extra ornaments, no plastic 3D treatment on hand-painted card art, no pure-black outlines, no neon, no high-saturation purple field, no text, no watermark.
```

## T3 · 白底单体 UI 元件

用途：按钮、徽章、进度胶囊、面板边框等可抠图单件。

```text
Render one isolated [UI component] in polished casual-mobile soft 2.5D, on an absolutely pure white background. Rounded controlled silhouette, upper-left light, thin top highlight, restrained lower dark band and short contact shadow. Leave declared label/icon zones empty.
Geometry: front-facing orthographic view, exact [width:height], centered with at least [margin] clear white space, no crop, no perspective, nine-slice stretch zones visually calm.
NOT: no scene, no hands, no mockup phone, no transparency claim, no checkerboard, no text, no logo, no neon, no black outline, no long shadow, no excessive bevel or tiny filigree.
```

## T4 · 温和 2.5D PLAY 主按钮

用途：首页唯一高饱和主行动件。

```text
Create one premium soft-2.5D PLAY button for a warm celestial casual mobile game, isolated on pure white. Soft-gold face, cream top glint, restrained violet underside, rounded pill silhouette and a confident but short press depth. Keep a large empty center label zone for real typography added later.
Geometry: wide pill [ratio], perfectly centered and horizontally symmetric, minimum [margin] white border, front view, stable nine-slice center, optional small star accent outside the label safe zone only.
NOT: no generated letters, no fake PLAY text, no gem-encrusted frame, no aggressive casino shine, no neon yellow, no pure black, no long cast shadow, no perspective tilt, no extra buttons.
```

## T5 · 暮色丝绒棋盘与五色方块套件

用途：基础 8×8 棋盘、方块、托盘与可读性样板。

```text
Design a front-facing classic 8×8 block-blast board kit in a low-saturation twilight-velvet violet-gray stage, plus five equal-size rounded-square tile samples in jewel violet, lake blue, rose, soft gold and sage green. Tiles use the same upper-left light, top highlight, lower dark band and cell footprint. Add one low-contrast center mark per family: ◇ ○ + ✦ △.
Geometry: exactly 8 columns by 8 rows, identical square cells, fixed gutters, no warped perspective, no change to placement footprint, no tile protrusion across cell boundaries; show the five tile samples at exactly equal scale.
NOT: no star texture, constellation line or rune crossing grid cells; no change to 8×8 placement geometry; no checkerboard noise, no candy jelly translucency, no fixed fruit theme, no black grid, no neon, no particles hiding cell edges, no text, no score UI inside the board.
```

## T6 · 手绘 2D 大阿卡那牌面

用途：统一框体内的单张 Major Arcana 插画。

```text
Create a hand-painted 2D Major Arcana illustration for [card], led by the attached approved card-art references. Preserve the essential Rider–Waite–Smith recognition symbols listed in the specification, redrawn with gentle, healing, non-horror emotion. Use atmospheric depth and elegant simplified shapes, not plastic 3D cartoon rendering.
Geometry: exact portrait 2:3 card ratio, fixed unified frame, consistent character scale, protected blank title safe zone at the bottom, critical face/hands/symbols outside trim and shard seams, no crop.
NOT: no generated card title, letters or numerals; no photoreal face, no anime exaggeration, no gothic horror, no gore, no explicit religious emblem, no neon occult sigil, no black outline, no copied competitor composition, no watermark.
```

## T7 · 星晶裂片修复遮罩

用途：覆盖牌面的确定性 12–16 节点修复层。

```text
Create a separate restoration-overlay design for the attached approved card frame: 12–16 irregular crystal facets with sparse constellation-like seam lines. Unrestored pieces read as low-value translucent violet veils; restored pieces become clear with restrained cream-gold edge light. The full illustration must remain increasingly legible as nodes clear.
Geometry: overlay matches the exact 2:3 inner-card bounds, seams meet cleanly, no classic jigsaw knobs, no tiny slivers, no seam through the face, both hands or the primary recognition symbol; provide a clean mask-oriented front view.
NOT: no puzzle-piece tabs, no broken-glass violence, no thick black cracks, no random shard count, no extra card frame, no title text, no neon glow, no particles covering the artwork, no perspective.
```

## T8 · 从当前批准原图做单点修复

用途：只改一个明确问题；每次重新挂当前批准原图，禁止以上一轮输出继续编辑。

```text
Edit the attached CURRENT APPROVED ORIGINAL of [asset]. Make exactly one change: [single target change] in [precise region]. Match the original edge, palette, light and material perfectly.
Preserve list: preserve canvas size and aspect; preserve every pixel outside the target region as closely as possible; preserve silhouette, layout, safe zones, typography blanks, character identity, hands/face unless targeted, palette roles, upper-left lighting, shadow length, ornament density and all interaction geometry.
Geometry: target boundary [description], no crop, no scale shift, no perspective shift, no moved controls.
NOT: no global restyle, no added decoration, no text generation, no sharpening halo, no blur accumulation, no color cast, no changes outside the target, no chain-edit source.
```

## 输出登记

提示词实质变化时版本加一并从 c1 开始；同提示词重出只续候选号。每次请求记录参考图路径、约束锚版本、模板编号、允许变化与 preserve list，避免无法复现的“凭感觉重出”。
