# 两本书共用的硬性约束

> 返回 [美术提示词索引](README.md)

> 神圣十字的贴图/模型约束不同（32×32 贴图 + 3D 模型），见 [holy_cross.md](holy_cross.md)；本文件只适用于两本书。

| 项目 | 约束 |
| --- | --- |
| 物品图标 | 16×16 PNG，透明背景；实心像素、硬边，禁止抗锯齿/羽化 |
| 模型皮肤 | 64×64 PNG；3D 几何与 UV 沿用本体模板，不要改 UV 布局 |
| 描边 | 轮廓 1px 深色描边（近黑），不要发光描边 |
| 明暗 | 同一色相 3–4 阶硬边色块，最多 1px 高光；禁止平滑渐变/柔光 |
| 页芯 | 灰白纸层 + 1px 深灰页线，位于书本下侧/前侧 |
| 金属件 | 包角、铆钉、书脊横带；金属用 3 色（高光/本色/暗部） |
| 禁止 | 文字、字母、水印、背景、投影、3D 渲染感、写实照片、过多噪点、超过约 14 种颜色 |

**通用负向提示词（negative prompt）：**

```
text, letters, watermark, logo, background, drop shadow, smooth gradient, glow,
blur, anti-aliasing, 3D render, photorealistic, detailed illustration, painting,
soft shading, bokeh, noise, dithering, isometric room, multiple objects
```

**像素画生成建议：** 图像模型很难直接稳定输出 16×16。推荐让模型生成 512×512 以上的
“pixel art item sprite / inventory icon”描述图，再**最近邻降采样**到 16×16（模型皮肤
降到 64×64），最后手动修描描边与页芯。不要用双线性插值。
