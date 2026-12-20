# 苍雷之冠（Thunder Crown，`thunder_crown`）

> 返回 [美术提示词索引](README.md) · 皇冠共用基底、UV 布局与落地流程见 [gleaming_gold_crown.md](gleaming_gold_crown.md)

本文件是八顶学派皇冠中的 **雷霆学派** 材质变体。必须沿用闪耀金冠的黯淡皇冠系剪影、
16×16 图标占位、96×96 八图块 UV 和两层冠带模型，只把整套色阶改为自己的锻造材料色：
**闪电符文 + 充能核心（`irons_spellbooks:energized_core`）**。本皇冠不再保留闪耀金冠的金色主体。

| 色阶含义 | 苍雷之冠 |
| --- | --- |
| K 最深描边 | `#0F1020` |
| D 暗部 | `#1E2342` |
| S 阴影 / 过渡 | `#3A3F78` |
| M 暗过渡 | `#5C5AA5` |
| B 主体 | `#6F6CC2` |
| H 高光 | `#C2C0FF` |
| W 中心宝石 | `#F4F3FF` |
| X 闪光 | `#7FE7FF` |

**中文提示词：学派皇冠材质配色（以闪耀金冠为结构底稿）**

```text
以已经完成的闪耀金冠 16x16 图标和 96x96 头饰贴图为结构底稿，严格保持黯淡皇冠系剪影、
像素占位、UV 图块位置和两层冠带不变；把整套色阶改成上表的苍雷之冠材质配色。
苍雷之冠要读作闪电符文的蓝紫与充能核心的电光青。本皇冠不再保留闪耀金冠的金色主体。
保留 1px 深色描边、透明背景和硬边像素；不要渐变、不要抗锯齿、不要外发光、不要文字、
不要背景，不要改变皇冠形状或增加新的宝石。
```

**English prompt: school crown material palette (using the Gleaming Gold Crown as structure)**

```text
Use the finished Gleaming Gold Crown 16x16 icon and 96x96 headwear texture as a
structural base; keep the Tarnished Crown silhouette family, pixel footprint, UV
tile positions and the two crown bands unchanged. Replace the whole ramp with the
Thunder Crown material palette from the table above.
Thunder Crown should read as lightning-rune blue-violet with energized-core cyan. Keep the 1px dark outline, transparent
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

初版预览：[图标](../preview/thunder_crown_icon.png)、[头饰贴图](../preview/thunder_crown_head_texture.png)、[佩戴预览](../preview/thunder_crown_worn.png)。
