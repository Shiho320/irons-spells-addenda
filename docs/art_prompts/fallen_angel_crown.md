# 堕天使之冠（Fallen Angel Crown，`fallen_angel_crown`）

> 返回 [美术提示词索引](README.md) · 皇冠共用基底、UV 布局与落地流程见 [gleaming_gold_crown.md](gleaming_gold_crown.md)

本文件是八顶学派皇冠中的 **猩红学派** 材质变体（1.1.0 实装时新增，原汇总未包含）。
必须沿用闪耀金冠的黯淡皇冠系剪影、16×16 图标占位、96×96 八图块 UV 和两层冠带模型，
只把整套色阶改为猩红精华的暗红色：**Iron's 的 `irons_spellbooks:blood_vial`（游戏内显示名「猩红精华瓶」）
中的深酒红、血红与玫瑰红高光**。本皇冠不再保留闪耀金冠的金色主体。

1.1.1 起可用锻造台合成：**猩红符文 + 闪耀金冠 + 绯红金属锭**（`blood_rune` +
`gleaming_gold_crown` + `crimson_metal_ingot`）→ 堕天使之冠；绯红金属锭也是后续
「堕天十字」（猩红法杖）的材料。

| 色阶含义 | 堕天使之冠 |
| --- | --- |
| K 最深描边 | `#321E21` |
| D 暗部 | `#420000` |
| S 阴影 / 过渡 | `#5B0716` |
| M 暗过渡 | `#802D4E` |
| B 主体 | `#8C2538` |
| H 高光 | `#B74C60` |
| W 中心宝石 | `#D494A0` |
| X 闪光 | `#DFAEB7` |

`K` / `D` / `S` / `M` / `B` / `H` 直接取自 `blood_vial.png` 的暗红色阶；
`W` / `X` 由 `H` 与白色混合得到的浅玫瑰高光，用来保持皇冠中心宝石、冠带与三点闪光的可读性。
整体应当读作**暗红血液与酒红晶面的王冠**，不是正红、橙红或金红。

**中文提示词：学派皇冠材质配色（以闪耀金冠为结构底稿）**

```text
以已经完成的闪耀金冠 16x16 图标和 96x96 头饰贴图为结构底稿，严格保持黯淡皇冠系剪影、
像素占位、UV 图块位置和两层冠带不变；把整套色阶改成上表的堕天使之冠材质配色。
堕天使之冠要读作猩红精华的暗红血色：深酒红与血红为主体，暗部压到黑红，左上受光处用
暗玫瑰红与浅玫瑰高光；中心宝石与三点闪光用浅玫瑰色。不要保留闪耀金冠的金色主体。
保留 1px 深色描边、透明背景和硬边像素；不要渐变、不要抗锯齿、不要外发光、不要文字、
不要背景，不要改变皇冠形状或增加新的宝石。
```

**English prompt: school crown material palette (using the Gleaming Gold Crown as structure)**

```text
Use the finished Gleaming Gold Crown 16x16 icon and 96x96 headwear texture as a
structural base; keep the Tarnished Crown silhouette family, pixel footprint, UV
tile positions and the two crown bands unchanged. Replace the whole ramp with the
Fallen Angel Crown material palette from the table above.
Fallen Angel Crown should read as the dark blood reds of Crimson Essence: deep wine
red and blood crimson body, near-black red shadows, muted rose highlights on the
upper-left, pale rose centre gem and sparkles. Do not keep the Gleaming Gold
Crown's gold body. Keep the 1px dark outline, transparent background and
hard-edged pixels. No gradients, anti-aliasing, glow, text, background, changed
crown shape, or extra gems.
```

**negative prompt**

```text
full helmet, face mask, face, head, hair, ears, neck guard, top cap, bottom cap,
round royal crown, generic crown, changed silhouette, oversized crown, floating crown,
above the head, soft gradient, glow halo, bloom, blur, anti-aliasing, background scene,
text, letters, watermark, logo, multiple items, collage, grid, filled UV canvas,
extra gems, gold body, warm gold, bright orange, fresh scarlet, neon red
```

初版预览：[图标](../preview/fallen_angel_crown_icon.png)、[头饰贴图](../preview/fallen_angel_crown_head_texture.png)、[佩戴预览](../preview/fallen_angel_crown_worn.png)。
