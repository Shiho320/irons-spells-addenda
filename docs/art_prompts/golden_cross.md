# 黄金十字架（Golden Cross，物品 ID `golden_cross`）

> 返回 [美术提示词索引](README.md)

**构图：** 16×16 透明背景的拉丁十字，4px 宽的金色十字梁 + 1px 深色轮廓；
十字头要**尽量大**（约 14×12 像素，占据图标绝大部分），因为设定上它是神圣十字顶部的完整
十字架。交叉处嵌 2×2 绿宝石（左上亮、右下暗），十字下方接一小段**紫色握柄**与金色箍环，
呼应神圣十字顶端的十字头。不要画成完整的法杖，也不要加长杆。

**调色板：**

| 用途 | 颜色 |
| --- | --- |
| 深描边 | `#412507` |
| 暗金 | `#77500f` |
| 主金 | `#c68f25` |
| 亮金 | `#eebe53` |
| 浅金 | `#ffe594` |
| 绿宝石暗部 | `#0b6031` |
| 绿宝石亮部 | `#5ceb98` |
| 紫柄暗部 | `#451f69` |
| 紫柄亮部 | `#aa7ad6` |

**提示词（English）：**
```
16x16 pixel art inventory icon of a large ornate golden Latin cross with a tiny
emerald set at the centre and a short amethyst-purple grip below, the cross head
filling most of the icon (about 14x12 px), 4px gold beams, 1px dark outline,
hard-edged 3-4 tone gold shading, pale highlights on top and left, transparent
background, Minecraft item sprite, no text, no long staff shaft, no glow,
no anti-aliasing
```

**通用负向提示词：** 复用 [两本书共用的硬性约束与通用负向提示词](books_shared.md)，并追加 `long staff, full weapon, floating cross, jewel shine, gradient gold`。
