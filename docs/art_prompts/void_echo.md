# 虚空回响（Void Echo，物品 ID `void_echo`）

> 返回 [美术提示词索引](README.md)

> 1.1.0 新增材料：将紫水晶碎片丢入虚空，碎片在世界底部以下转化为
> **虚空回响 / Void Echo**，保留堆叠数量，以无重力状态向上漂浮回来。
> 行为参考 Create 1.21.1-6.0.10 的暗影钢（Chromatic Compound → Shadow Steel）：
> 物品越过世界底部并继续下落后转化，掉落距离决定上升初速度。
> 初版 16×16 图标已采用候选 E（[void_echo_e.png](../art/void_echo_candidates/void_echo_e.png)），
> 并通过 `tools/generate_void_echo_assets.py` 落地；当前使用 `minecraft:item/generated`
> 平面图标，下面是交给画师/图像模型细化正式美术的 brief 与设计想法。

## 设定与用途

- **来历**：一块紫水晶碎片跌进虚空，本应像普通掉落物一样消失；它却在被吞没的地方
  留下了一声“回应”，以更轻、更冷、中间被掏空的形态从虚空中浮返。不是另一种紫水晶矿石，
  也不是人造宝石，而是**碎片本身在虚空中留下的回声**。
- **用途**：已用于末影学派**守望者之冠**的锻造（`ender_rune` + 闪耀金冠 + 虚空回响）；
  后续也可能用于「暗影刺客」；获取方式已经确定为紫水晶碎片落入虚空转化，不需要配方。
- **定位**：纯材料，`RARE`、堆叠 64、防火；不是 Curios、不是护甲、没有属性或法术槽。
  主创造页与 Iron's materials 页可见。
- **获取表现的设定**：转化时紫水晶的共鸣声（`AMETHYST_BLOCK_RESONATE`）是它“回响”的听觉线索；
  物品无重力地向上漂浮，并以 `(fallDistance + 3) / 50` 的初速度尝试回到掉落的原高度。
  所以它的图标要读作**轻盈、悬浮、冷寂的晶体回声**，而不是沉重的金属或矿石块。

## 视觉概念（候选 E 定稿）

- **一句话**：一只被虚空掏空的紫晶回声环——紫水晶环壳围出透明的虚空核心，
  核心中悬着一小段薄荷青/青绿色的回声。
- **主体**：竖直的**中空紫晶回声环**，轮廓像一枚上下收束的晶体坠饰：顶部有中央小尖峰，
  两侧略向外张，底部收尖，整体约 12×14 像素。保留紫水晶的紫色晶面与左上受光；
  不要改成实心紫水晶、圆球宝珠或方形矿物块。它是从紫水晶碎片转化来的，
  但比普通紫水晶更轻、更冷，中间被掏空。
- **中空核心**：环壳围出的中央区域是**真正透明的镂空**（露出物品栏底色），
  不是不透明的纯黑裂缝，也不是填满的球体。透明核心中只悬着一小段薄荷青/深青的
  **回声纹**：由 `E` / `T` / `t` 三阶青色像素交错组成，像被圈住的一缕声波或小小漩涡。
  它是“回响”的主要图形线索，比紫晶外壳更冷、更亮；不要画成瞳孔、写实眼睛或音符。
- **紫晶环壳**：主体用紫晶紫（`p`），左上受光面用淡紫高光（`L`）和接近白色的
  顶端高光（`W`）；右侧、底部用深靛紫（`v` / `V`）压暗。环的内缘有一圈蓝灰（`b`）
  到深青（`t`）的过渡晶面，像虚空从环壳内侧向外渗出的冷光。
- **轮廓与光影**：最外圈是 1px 最深虚空靛描边（`K`）；硬边像素、有限色阶、
  无抗锯齿、无渐变、无半透明外发光。左侧和顶部的淡紫高光明确，底部与右侧沉入深紫。
- **浮空感（游戏内）**：掉落物实体无重力、向上飘回；客户端有稀疏的 `END_ROD` 尾迹，
  转化瞬间有 `REVERSE_PORTAL` 粒子与紫水晶共鸣声。图标本身不需要画粒子或运动线，
  “悬浮感”交给游戏内表现。
- **不要画成**：实心紫水晶、圆球宝珠、写实切面宝石、写实眼睛/瞳孔、生物头脸、翅膀、
  金色或银色镶边、正圆法阵、黑洞吸积盘、音符/声波条形图、可读文字或背景星空。
- **如果未来升级 3D（可选，不在当前落地范围）**：保持中空紫晶环壳与悬浮的薄荷青回声，
  壳厚约 2–3 像素；中央保留真实孔隙，回声可做极薄的悬浮晶片或留给粒子效果。
  当前先用 16×16 平面图标。

## 调色板

候选 E 共使用 10 种不透明色和透明背景。下表沿用 `tools/generate_void_echo_assets.py`
中的调色板符号：

| 符号 | 用途 | 色值 |
| --- | --- | --- |
| K | 最深描边 / 虚空轮廓 | `#150C2B` |
| v | 深紫暗部 | `#332054` |
| V | 紫晶阴影 | `#593485` |
| p | 紫晶主体 | `#9253C7` |
| L | 薰衣草高光 | `#D391F6` |
| W | 顶端最亮淡紫白高光 | `#F5DDFF` |
| b | 环壳内缘蓝灰阴影 | `#496588` |
| t | 回声暗部深青 | `#388480` |
| T | 薄荷青回声 | `#74CFBA` |
| E | 回声最亮薄荷白 | `#C3FFDF` |

初版图标只使用这 10 种不透明色和透明背景，没有渐变、半透明像素或抗锯齿。

## 16×16 图标构图

- 透明背景；紫色环壳占画布中央，约在 x=2–13、y=1–14 之间。顶部中央有一根小尖峰，
  中上段向两侧张开，底部收尖，留出透明的环形核心。
- 1px 深靛黑描边（K）；环壳主体用 p，左上和顶端依次加 L / W；右侧和底端用
  v / V 压暗；环壳内缘以 b 过渡，并点入少量 t / T 青色晶面。
- 中央透明核心约在 x=6–10、y=6–10 之间；只在其间放一小段 `E` / `T` / `t`
  组成的薄荷青回声纹，周围保留至少 1px 的透明留白。不要把核心填成黑色或实心宝石。
- 可读性优先级：**中空紫晶环壳剪影 > 中心薄荷青回声 > 紫色晶面层次 > 顶端高光**。
- 初版参考：[void_echo_icon.png](../preview/void_echo_icon.png)（由候选 E 放大而来）。

## 提示词

**中文：16×16 物品图标**

```text
Minecraft 16x16 像素画物品图标，虚空回响（Void Echo）：一只被虚空掏空的紫晶回声环。
紫水晶环壳围出真正透明、镂空的虚空核心，环壳上下收束，顶部有中央小尖峰，底部收尖；
紫色晶面左上有淡紫高光，右侧和底部沉入深靛紫，1 像素最深虚空靛描边。
环壳内缘有少量蓝灰与深青色晶面过渡；透明核心中只悬着一小段由薄荷青、青绿、深青
像素组成的回旋回声纹，像被圈住的一缕声波。透明背景、硬边像素、有限冷紫色与薄荷青
色板、无抗锯齿、无渐变、无半透明、无外发光、无文字、无水印。
不要画成实心紫水晶、圆球宝珠、写实切面宝石、写实眼睛或瞳孔、生物、翅膀、
金色或银色镶边、正圆法阵、黑洞吸积盘、音符、声波条形图或背景场景；
不要照抄原版紫水晶碎片或原版回响碎片的配色与轮廓。
```

**English: 16x16 item icon**

```text
Minecraft 16x16 pixel-art item icon: Void Echo, a hollowed amethyst echo ring.
A violet amethyst crystal ring shell surrounds a truly transparent void core; the
shell narrows top and bottom, with a small central top spike and a tapered tip.
Upper-left lilac highlights, deep indigo-violet shadow on the right and bottom,
and a 1px deepest void-indigo outline. A little blue-grey and dark-teal shading
runs along the inner rim. Suspended inside the transparent core is one small
mint-teal echo mark made from pale mint, teal and dark teal pixels, like a tiny
coiled sound-wave swirl. Transparent background, hard-edged pixels, limited
cold-violet and mint-teal palette, no anti-aliasing, no gradients, no translucent
pixels, no outer glow, no text, no watermark.
Do not draw a solid amethyst gem, round orb, realistic cut gem, realistic eye or
pupil, creature, wings, gold or silver trim, a perfect-circle magic circle,
black-hole accretion disk, musical notes, sound-bar chart, or background scene.
Do not copy the vanilla amethyst shard or vanilla echo shard silhouette and colours.
```

**negative prompt**

```text
solid gemstone, solid crystal, filled centre, round orb, eyeball, pupil, face, creature,
wing, feather, gold, silver, warm colors, portal, black hole, accretion disk,
sound bars, music notes, readable text, logo, watermark, soft gradient, glow halo,
blur, anti-aliasing, semi-transparent pixels, photorealistic, 3D render, background scene,
multiple items, collage, grid, vanilla echo shard, teal-brown shard
```

## 资源与落地流程

1. 改 `tools/generate_void_echo_assets.py` 的 `ROWS` / `PALETTE`，重新生成
   `src/main/resources/assets/irons_spells_addenda/textures/item/void_echo.png`、
   同目录的 `models/item/void_echo.json` 和 `docs/preview/void_echo_icon.png`；
2. 当前保持 16×16 图标 + `minecraft:item/generated` 模型；不要为了画外发光、渐变或
   半透明而改变原版物品图标的硬边与透明背景规则；
3. 在开发服务端把一组紫水晶碎片丢入虚空，确认它转化为虚空回响、保留数量并且
   无重力向上漂浮；`tools/smoke_test_server.py` 已包含该检查；
4. 运行 `python -B tools\validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`，
   确认 `void_echo` 的模型、贴图、中英文名称、注册与转换逻辑检查通过；
5. 用主创造页和 Iron's materials 页确认新图标在物品栏、掉落物和创造页中的可读性。
