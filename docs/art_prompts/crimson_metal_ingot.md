# 绯红金属锭（Crimson Metal Ingot，物品 ID `crimson_metal_ingot`）

> 返回 [美术提示词索引](README.md) · 候选原图与说明见[候选目录](../art/crimson_metal_ingot_candidates/README.md)

> 1.1.1 新增材料。合成配方与神圣金锭的相对位置相同：四角是奥术源质，
> 四边是铁锭，中心是猩红精华瓶（`irons_spellbooks:blood_vial`）。
> 它用来在锻造台把闪耀金冠锻成堕天使之冠（猩红符文 + 闪耀金冠 + 绯红金属锭），
> 也是后续「堕天十字」的材料。
> 已实装图标为 **Candidate B**（[crimson_metal_ingot_candidate_b.png](../art/crimson_metal_ingot_candidates/crimson_metal_ingot_candidate_b.png)），
> 由 `tools/generate_crimson_metal_ingot_assets.py` 按相同像素复现；
> 当前使用 `minecraft:item/generated` 平面图标，下面是继续优化时使用的 brief。

## 设定与用途

- **定位**：纯合成材料，`UNCOMMON`、堆叠 64；不是 Curios、不是护甲，没有属性、工具提示或法术槽。
  主创造页与 Iron's materials 页可见。
- **来历**：把铁锭放进奥术源质的反应阵，再以猩红精华淬火，得到一块暗绯红的金属锭。
  奥术反应阵在锭体内部留下了**紫红色的奥术反应带**——它既是手工合成的固态金属，
  又是奥术源质与猩红能量凝结的载体，不是血滴或宝石。
- **用途**：堕天使之冠的锻造添加材料，以及后续「堕天十字」（猩红法杖）的材料。
  底色承接猩红精华的暗红色阶，品红与紫红反应带则呼应配方里的奥术源质；
  与神圣金锭的浅金/象牙色形成一金一红的对照。

## 视觉概念（Candidate B 定稿）

- **一句话**：一块 3/4 视角的暗绯红金属锭，锭身中部偏右下的受光带里插着一条洋红与紫红色的奥术反应带，
  读作奥术源质反应阵留下的凝结核心。
- **轮廓**：沿用神圣金锭的斜置锭形（16×16 中约 16×12 像素的占位），
  三点小尖顶、斜置锭身和左下的短尾都保留，一眼能认出是“锭”而不是锭块或宝石。
- **主体与光影**：
  - 主体是偏哑光的暗绯红 `C`；右侧、底部和左下短尾压入酒红阴影 `D` 与深紫红暗部 `B`；
  - 最外圈是 1px 的黑紫色描边 `A`；
  - 左上受光面由玫瑰红高光 `E` 过渡到浅玫瑰亮面 `F`，中部偏右下形成一条浅玫瑰色亮带；
  - **奥术反应带**：亮带里交错着 13 个奥术洋红像素 `G`（`#C44FA3`），
    在左下受光面与高光带里都有分布；另有 1 个暗紫像素 `H`（`#6B3A73`）嵌在锭体左中部。
    `G` / `H` 是完全不透明的实心像素，属于金属本身，不是外发光、独立宝石、符文或眼睛；
  - 整体仍是有限色阶、硬边像素的金属锭；品红只点缀在反应带里，不要大面积铺开。
- **不要画成**：血滴、血瓶、流动的血液、红色或紫色宝石、矿石块、带发光裂纹的魔法矿石、
  带骷髅/十字/眼睛的装饰锭；金红色、橙红或亮猩红也不合适，它应保持暗绯红与紫红反应带的冷硬色调。
- **图标规则**：透明背景、16×16 像素画、无渐变、无抗锯齿、无半透明外发光、无文字或水印。

## 调色板

Candidate B 共使用 8 种不透明色和透明背景；下表符号与生成器中的 `PALETTE` 一致：

| 符号 | 用途 | 色值 | 像素数 |
| --- | --- | --- | --- |
| A | 最深描边 / 黑紫 | `#271222` | 22 |
| B | 深酒红暗部 | `#50122A` | 17 |
| C | 哑光绯红金属主体 | `#7E1F3F` | 41 |
| D | 酒红阴影 | `#55142D` | 15 |
| E | 玫瑰红高光 | `#AA3858` | 12 |
| F | 浅玫瑰亮面 | `#D8869D` | 14 |
| G | 奥术洋红反应带 | `#C44FA3` | 13 |
| H | 奥术紫反应暗点 | `#6B3A73` | 1 |

暗绯红钢面占绝大多数；`G` 只用于高光带与左下亮面里的奥术反应色，`H` 只有 1 个像素。
初版预览：[crimson_metal_ingot_icon.png](../preview/crimson_metal_ingot_icon.png)。

## 提示词

**中文：16×16 物品图标**

```text
Minecraft 16x16 像素画物品图标，绯红金属锭（Crimson Metal Ingot）：一块 3/4 视角的斜置金属锭，
轮廓参考神圣金锭的锭形。主体是偏哑光的暗绯红金属，右侧和底部压入酒红与深紫红阴影，
最外圈是 1 像素黑紫描边。左上受光面从玫瑰红高光过渡到浅玫瑰色亮面；锭身中部偏右下的
受光带里嵌着一条奥术反应带，由奥术洋红像素与浅玫瑰色像素交错组成，并点有 1 个暗紫像素
作为反应暗点。整体读作一块凝聚了奥术源质与猩红能量的固态金属锭，品红/紫红是金属里的
实心颜料，不是独立宝石、符文、眼睛、发光裂纹或外发光。透明背景、硬边像素、有限色阶、
无渐变、无抗锯齿、无半透明、无文字、无水印。不要画成血滴、血瓶、流动的血液、红宝石、
矿石块、发光魔法矿或带骷髅、十字、眼睛装饰的锭；不要金红色、橙红色或亮猩红色，
不要背景、不要多个物品、不要拼图。
```

**English: 16x16 item icon**

```text
Minecraft 16x16 pixel-art item icon: a Crimson Metal Ingot, a diagonal 3/4 ingot
with the Holy Gold Ingot silhouette. The body is matte dark crimson metal, shaded
with wine and deep plum shadows on the right and bottom, and a 1px black-plum
outline. The upper-left face grades from rose-crimson highlights to pale dusty
rose. A bright band crosses the middle-right of the ingot: arcane magenta pixels
interleave with pale rose pixels to form an arcane reaction band, with one dark
purple pixel as the reaction's dark core. It must read as a solid metal ingot
that has condensed arcane essence and crimson energy; the magenta and purple
pixels are opaque paint inside the metal, not a separate gemstone, rune, eye,
glowing crack, or outer glow. Transparent background, hard pixels, limited
palette, no gradients, no anti-aliasing, no translucent pixels, no text, no
watermark. Do not draw a blood drop, blood vial, flowing blood, ruby, ore chunk,
glowing magic ore, or an ingot decorated with a skull, cross, or eye. Avoid
gold-red, orange-red, or bright scarlet; no background scene, no multiple items,
no collage or grid.
```

**negative prompt**

```text
blood drop, blood vial, liquid, dripping blood, blood vessel, red gemstone, ruby, ore chunk,
purple gemstone, skull, cross symbol, eye, face, creature, wing, gold, gold-red, orange,
bright scarlet, neon red, glowing crack, glowing rune, magic portal, neon purple glow,
gradient, glow halo, bloom, blur, anti-aliasing, translucent pixels,
photorealistic, 3D render, background scene, multiple items, collage, grid,
text, letters, watermark, logo
```

## 资源与落地流程

1. 改 `tools/generate_crimson_metal_ingot_assets.py` 的 `ROWS` / `PALETTE`，重新生成
   `src/main/resources/assets/irons_spells_addenda/textures/item/crimson_metal_ingot.png`、
   `src/main/resources/assets/irons_spells_addenda/models/item/crimson_metal_ingot.json`
   与 [docs/preview/crimson_metal_ingot_icon.png](../preview/crimson_metal_ingot_icon.png)；
2. 当前实装图标与候选 B 原图逐像素一致，预览为 256×256 最近邻放大；
   当前保持 16×16 图标 + `minecraft:item/generated` 模型，不要为外发光/渐变/半透明破坏原版物品图标规则；
3. 运行 `python -B tools/validate_assets.py --jar build/libs/irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`，
   确认 `crimson_metal_ingot` 的图标调色板、候选 B 像素一致性、模型、中英文名、注册、配方
   与堕天使之冠配方都通过；
4. 在创造页与 Iron's materials 页确认新图标在物品栏、掉落物中的可读性。
