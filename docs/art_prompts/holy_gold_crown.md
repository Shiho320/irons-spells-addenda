# 神圣金冠（Holy Gold Crown，`holy_gold_crown`）

> 返回 [美术提示词索引](README.md) · 皇冠共用基底、UV 布局与落地流程见 [gleaming_gold_crown.md](gleaming_gold_crown.md)

本文件是八顶学派皇冠中的 **神圣学派** 材质变体。必须沿用闪耀金冠的黯淡皇冠系剪影、
16×16 图标占位、96×96 八图块 UV 和两层冠带模型，只把整套色阶改为自己的锻造材料色：
**神圣符文 + 神圣金锭（`irons_spells_addenda:holy_gold_ingot`）**。神圣金冠的白金色来自神圣金锭本身，不是直接沿用闪耀金冠的原版金阶。

| 色阶含义 | 神圣金冠 |
| --- | --- |
| K 最深描边 | `#2A1C0C` |
| D 暗部 | `#5A3A0E` |
| S 阴影 / 过渡 | `#80601A` |
| M 暗过渡 | `#C68F25` |
| B 主体 | `#EEBE53` |
| H 高光 | `#FFFBEC` |
| W 中心宝石 | `#FFFFFF` |
| X 闪光 | `#FFFDE1` |

**中文提示词：学派皇冠材质配色（以闪耀金冠为结构底稿）**

```text
以已经完成的闪耀金冠 16x16 图标和 96x96 头饰贴图为结构底稿，严格保持黯淡皇冠系剪影、
像素占位、UV 图块位置和两层冠带不变；把整套色阶改成上表的神圣金冠材质配色。
神圣金冠要读作神圣金锭与神圣符文的白金/象牙色，不要用回闪耀金冠的原版金色色阶；白金色来自神圣金锭本身，不是直接沿用闪耀金冠的原版金阶。
保留 1px 深色描边、透明背景和硬边像素；不要渐变、不要抗锯齿、不要外发光、不要文字、
不要背景，不要改变皇冠形状或增加新的宝石。
```

**English prompt: school crown material palette (using the Gleaming Gold Crown as structure)**

```text
Use the finished Gleaming Gold Crown 16x16 icon and 96x96 headwear texture as a
structural base; keep the Tarnished Crown silhouette family, pixel footprint, UV
tile positions and the two crown bands unchanged. Replace the whole ramp with the
Holy Gold Crown material palette from the table above.
Holy Gold Crown should read as white-gold/ivory from the holy gold ingot and holy rune (not the Gleaming Gold Crown's original gold ramp). Keep the 1px dark outline, transparent
background and hard-edged pixels. No gradients, anti-aliasing, glow, text,
background, changed crown shape, or extra gems.
```

**negative prompt**

```text
full helmet, face mask, face, head, hair, ears, neck guard, top cap, bottom cap,
round royal crown, generic crown, changed silhouette, oversized crown, floating crown,
above the head, soft gradient, glow halo, bloom, blur, anti-aliasing, background scene,
text, letters, watermark, logo, multiple items, collage, grid, filled UV canvas,
extra gems
```

初版预览：[图标](../preview/holy_gold_crown_icon.png)、[头饰贴图](../preview/holy_gold_crown_head_texture.png)、[佩戴预览](../preview/holy_gold_crown_worn.png)。
