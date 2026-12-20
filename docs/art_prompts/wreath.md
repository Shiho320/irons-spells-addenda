# 花环（Wreath，物品 ID `wreath`）

> 返回 [美术提示词索引](README.md) · 与 [魔法花环](magic_wreath.md) 共用结构；本文件是标准花环的提示词。

**图标（16×16）：** 一个中空的花冠环，绿色藤叶约 2px 厚，环上点缀白色铃兰与蓝色矢车菊；
环中心必须保持透明，不能画成实心花团。

**头部模型（32×32 贴图，3 个 16×16 图块）：** 不再使用 armor layer。头部外观是一个由
14 段叶环 + 4 朵花组成的小型 3D 模型，绕头部上半圈；贴图左上 16×16 为叶环，右上为铃兰，
左下为矢车菊，右下留空。叶块可以铺满图块，花块保留透明背景，让花形从方块中透出来。

**提示词（English，图标）：**

```text
16x16 pixel art inventory icon of a hollow floral wreath ring, woven green vines,
white lily-of-the-valley flowers and blue cornflowers, transparent centre,
hard-edged pixel art, 1px dark outline, Minecraft item sprite, no text, no glow
```

**提示词（English，3D 头部贴图）：**

```text
32x32 Minecraft entity texture for a small 3D floral wreath head model, three 16x16
tiles: green woven leaf sprig, white lily-of-the-valley bells, blue cornflowers,
transparent background around the flowers, hard-edged pixel art, no text
```

魔法花环把蓝/白花换成紫罗兰/青色花，并加少量青色 `#7fe7ff` 闪光；结构不变，
见 [magic_wreath.md](magic_wreath.md)。
