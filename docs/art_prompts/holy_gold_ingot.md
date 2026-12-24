# 神圣金锭（Holy Gold Ingot，物品 ID `holy_gold_ingot`）

> 返回 [美术提示词索引](README.md) · 候选原图与说明见[候选目录](../art/holy_gold_ingot_candidates/README.md)

> 1.1.1 起实装图标采用 **Candidate A / Faceted Holy Light**
> （[holy_gold_ingot_candidate_a.png](../art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png)）。
> 它仍是 16×16 透明背景的斜置 3/4 金锭；浅圣金/象牙金的顶部与短端上，一条长倒角从
> 紫水晶、淡紫、长春花蓝过渡到右端的奥术蓝。
> 当前贴图与候选 A 原图逐像素一致，`minecraft:item/generated` 平面图标；下面是后续优化用的 brief。

## 设定与用途

- **定位**：纯合成材料，`UNCOMMON`、堆叠 64、无额外效果；用于神圣十字与神圣金冠等神圣线合成。
- **视觉主题**：**Faceted Holy Light（多面圣光）**。轮廓和倒角沿用
  [配方参考图](../art/holy_cross/reference_holy_gold_ingot_recipe.png) 里的金锭；
  左上与短端保持圣洁的浅金/象牙白，长边则像在圣光下折出一层从紫水晶到奥术蓝的珠光反射。
- **不要画成**：十字、宝石、圆球、光环、文字；也不要把整块锭画成紫水晶、蓝宝石、
  彩虹糖果或纯蓝金属。它必须仍读作**浅金/白金色的神圣金锭**，彩色只出现在长倒角的反光里。

## 视觉概念（Candidate A 定稿）

- **轮廓**：透明背景的 16×16 斜置长锭，约 14×12 像素；斜置 3/4 视角，
  长倒角每约三列抬升一行，左下有一小段锭身短尾；1px 深棕描边。
- **顶部与短端**：左上高光是大片象牙白 `#FFFBEC` 与浅圣金 `#FFE594`，
  往暗处过渡为亮金 `#EEBE53`、主金 `#C68F25`、暖金阴影 `#A06614`；
  高光保持暖色，不变成冷蓝。
- **长倒角（珠光渐变）**：从左上往右下依次是香槟/蜜桃金（`#FFE18D` / `#F3C178`）、
  桃粉与珍珠反光（`#F8CEC9` / `#FFE7CA`）、紫水晶与兰花紫（`#D49FEA` / `#E0A1D3`）、
  淡紫（`#C9BBF7`）、长春花蓝（`#A7B2F3` / `#8FA9EF`），到右端的奥术蓝
  （`#6DB9EB` / `#579BE2` / `#5689DB`）；色阶以 1px 为步进，仍是硬边像素，不是抗锯齿渐变。
- **下缘与阴影**：下缘映出压暗的紫罗兰与蓝灰（`#443349` / `#403D54` / `#3E3751`），
  右下保留深色轮廓；左下短尾是暖棕暗部（`#754524` / `#5D3A32` / `#55353C`）。
- **图标规则**：16×16 像素画、硬边像素、透明背景；无平滑渐变、无抗锯齿、无半透明外发光、
  无文字或水印，也不要添加十字、宝石或光环。

## 调色板

初版共使用 **96 种不透明色**和透明背景。主色阶沿用原神圣金锭的 8 个锚点：

| 用途 | 颜色 |
| --- | --- |
| 深描边 | `#412507` |
| 暗金 | `#77500f` |
| 暖金阴影 | `#a06614` |
| 主金 | `#c68f25` |
| 过渡中金 | `#deab39` |
| 亮金 | `#eebe53` |
| 浅圣金 | `#ffe594` |
| 象牙高光 | `#fffbec` |

长倒角的珠光色阶（由暖到冷的主要锚点）：

| 阶段 | 代表色 |
| --- | --- |
| 蜜桃金 / 香槟 | `#FFE18D`、`#F3C178`、`#FFDC83` |
| 桃粉 / 珍珠 | `#F8CEC9`、`#FFE7CA`、`#F8DEED` |
| 紫水晶 / 兰花紫 | `#D49FEA`、`#E0A1D3`、`#BC81DE` |
| 淡紫 / 长春花蓝 | `#C9BBF7`、`#A7B2F3`、`#8FA9EF` |
| 奥术蓝 | `#6DB9EB`、`#579BE2`、`#5689DB` |
| 下缘压暗的紫 / 蓝灰 | `#443349`、`#403D54`、`#3E3751` |

## 提示词

**中文：16×16 物品图标**

```text
Minecraft 16x16 像素画物品图标，神圣金锭（Holy Gold Ingot）：一块斜置的 3/4 视角长条金锭，
轮廓与倒角沿用参考配方图里的金锭。顶部和左侧短端是浅圣金与象牙白高光，亮金过渡到暖金阴影，
最外圈是 1 像素深棕描边。长倒角从左到右依次反射出香槟金、蜜桃与珍珠色、紫水晶、淡紫、
长春花蓝，到右端变为奥术蓝；下缘映出压暗的紫罗兰与蓝灰。整体仍是浅金/白金色的神圣金锭，
彩色只是长倒角上的珠光反射，不是整块彩色宝石。透明背景、硬边像素、逐像素阶梯色阶、
无平滑渐变、无抗锯齿、无半透明、无外发光、无文字、无水印。不要十字、宝石、圆球、光环；
不要画成紫水晶、蓝宝石、彩虹糖果或纯蓝金属锭，不要背景、多个物品或拼图。
```

**English prompt: 16x16 item icon**

```text
Minecraft 16x16 pixel-art item icon: a single diagonal 3/4 Holy Gold Ingot. Keep the
long ingot silhouette and hard faceted bevel from the gold ingots in the recipe
reference. The top and short left end are pale holy gold with warm ivory highlights;
the long bevel shifts from champagne and peach-gold through peach, pearl and lilac
glints into amethyst, periwinkle and finally arcane blue at the right end. The lower
rim picks up muted violet and blue-grey reflections, with a 1px dark brown outline.
The ingot must still read as a pale gold / white-gold holy ingot with an iridescent
reflective bevel, not an amethyst, sapphire, rainbow candy or fully blue metal bar.
Transparent background, hard-edged pixels, stepped pixel colours (not a smooth
gradient), no anti-aliasing, no translucent pixels, no glow halo, no cross, gem, orb,
text or watermark, no background scene, no multiple items, no collage or grid.
```

**negative prompt**

```text
cross symbol, gem, orb, bright glow halo, sparkling aura, rainbow candy, candy colors,
purple metal bar, blue metal bar, soft gradient, airbrush, blur, anti-aliasing, translucent pixels,
photorealistic, 3D render, background scene, multiple items, collage, grid,
text, letters, watermark, logo, skull, face, creature, wing
```

## 资源与落地流程

1. 候选生成器 `tools/generate_holy_gold_ingot_candidates.py` 生成
   [候选 A](../art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png) 与候选 B；
   当前实装的是候选 A，`FACETED_ROWS` 与 `BEVEL_SHEEN` 是它的像素来源；
2. `tools/generate_material_assets.py` 导入同一个 `make_faceted_holy_light()`，写出
   `src/main/resources/assets/irons_spells_addenda/textures/item/holy_gold_ingot.png` 与
   [docs/preview/holy_gold_ingot_icon.png](../preview/holy_gold_ingot_icon.png)；
   当前保持 16×16 图标 + `minecraft:item/generated` 模型；
3. 运行 `python -B tools/validate_assets.py --jar build/libs/irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`，
   确认贴图与候选 A 逐像素一致（96 种不透明色、透明背景）以及模型、语言、配方检查全部通过；
4. 在创造页与 Iron's materials 页确认新图标在物品栏、掉落物中的可读性。
