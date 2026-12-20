# 寒霜之冠（Frost Crown，`frost_crown`）

> 返回 [美术提示词索引](README.md) · 皇冠共用基底、UV 布局与落地流程见 [gleaming_gold_crown.md](gleaming_gold_crown.md)

本文件是八顶学派皇冠中的 **冰霜学派** 材质变体。必须沿用闪耀金冠的黯淡皇冠系剪影、
16×16 图标占位、96×96 八图块 UV 和两层冠带模型，只把整套色阶改为自己的锻造材料色：
**永冻碎片（`irons_spellbooks:permafrost_shard`）+ 冰霜符文**。本皇冠不再保留闪耀金冠的金色主体。

| 色阶含义 | 寒霜之冠 |
| --- | --- |
| K 最深描边 | `#0B1B2E` |
| D 暗部 | `#0F2C4A` |
| S 阴影 / 灰烬 | `#1A5E96` |
| M 暗过渡 | `#42B8F4` |
| B 主体 | `#139CFF` |
| H 高光 | `#87CDF1` |
| W 中心宝石 | `#F1FAFF` |
| X 闪光 | `#FFFFFF` |

**中文提示词：学派皇冠材质配色（以闪耀金冠为结构底稿）**

```text
以已经完成的闪耀金冠 16x16 图标和 96x96 头饰贴图为结构底稿，严格保持黯淡皇冠系剪影、
像素占位、UV 图块位置和两层冠带不变；把整套色阶改成上表的寒霜之冠材质配色。
寒霜之冠要读作深蓝与冰白晶体。本皇冠不再保留闪耀金冠的金色主体。
保留 1px 深色描边、透明背景和硬边像素；不要渐变、不要抗锯齿、不要外发光、不要文字、
不要背景，不要改变皇冠形状或增加新的宝石。
```

**English prompt: school crown material palette (using the Gleaming Gold Crown as structure)**

```text
Use the finished Gleaming Gold Crown 16x16 icon and 96x96 headwear texture as a
structural base; keep the Tarnished Crown silhouette family, pixel footprint, UV
tile positions and the two crown bands unchanged. Replace the whole ramp with the
Frost Crown material palette from the table above.
Frost Crown should read as deep ice blue with snow-white crystal. Keep the 1px dark outline, transparent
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

初版预览：[图标](../preview/frost_crown_icon.png)、[头饰贴图](../preview/frost_crown_head_texture.png)、[佩戴预览](../preview/frost_crown_worn.png)。
