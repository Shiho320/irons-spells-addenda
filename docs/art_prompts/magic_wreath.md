# 魔法花环（Magic Wreath，物品 ID `magic_wreath`）

> 返回 [美术提示词索引](README.md) · 结构、UV 与头部模型见 [wreath.md](wreath.md)；
> 本文件只拆出魔法花环的配色变体提示词。

魔法花环与花环共用同一个 16×16 图标、32×32 头部贴图和 3D 头部模型规范
（中空叶环、透明中心、14 段叶环 + 4 朵花、左上叶环 / 右上与左下花朵 / 右下留空）。
把白色铃兰换成紫罗兰色/青色花，并加少量青色 `#7fe7ff` 闪光；叶环仍为绿色藤叶，结构不变。

**提示词（English，图标）：**

```text
16x16 pixel art inventory icon of a hollow floral wreath ring, woven green vines,
violet and cyan flowers, a few tiny cyan #7fe7ff glints, transparent centre,
hard-edged pixel art, 1px dark outline, Minecraft item sprite, no text, no glow
```

**提示词（English，3D 头部贴图）：**

```text
32x32 Minecraft entity texture for a small 3D floral wreath head model, three 16x16
tiles: green woven leaf sprig, violet flowers, cyan flowers, transparent background
around the flowers, hard-edged pixel art, no text
```
