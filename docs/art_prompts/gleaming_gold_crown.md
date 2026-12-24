# 闪耀金冠（Gleaming Gold Crown，`gleaming_gold_crown`）与皇冠系列共用基底规范

> 返回 [美术提示词索引](README.md)

> 1.1.0 皇冠线的第一步：用奥术源质洗掉黯淡皇冠的负面，再用金锭把它重新镀成
> **闪耀金冠**；随后用各学派符文与材料把它铸成余烬、寒霜、精灵、苍雷、神圣金、唤魔者、守望者、堕天使八顶学派皇冠。
> 当前已实现九顶 Curios `head` 头饰、初版 16×16 图标、96×96 头饰贴图、两层冠带模型；
> 其中闪耀金冠与七顶学派皇冠在 1.1.0 已有锻造配方，堕天使之冠的配方于 1.1.1 补上。
> 本文件是闪耀金冠的正式美术 brief（原汇总第 11.1–11.6 节），也是八顶学派皇冠共用的结构底稿：
> 下面的「基底必须保留的特征」「96×96 头饰贴图」的 UV 布局、「模型与渲染规格」和「生成与落地流程」
> 对八顶学派皇冠同样适用；各学派的材质色板与提示词见各自的文档（文末列表）。
>
> **本文件的硬性前提：以铁魔法原版「黯淡皇冠 / Tarnished Crown」为基底。**
> 不是另画一顶无关的金色王冠，也不是复刻本体开发物品 `gold_crown`（Iron 的皇冠）。
> 原版参考（只作对照，不复制像素、不提交进仓库）：
> `assets/irons_spellbooks/models/item/tarnished_helmet.json`（物品模型）、
> `assets/irons_spellbooks/textures/item/tarnished_crown.png`（16×16 物品栏图标）、
> `assets/irons_spellbooks/textures/models/armor/tarnished.png`（96×96 头盔贴图）、
> `assets/irons_spellbooks/geo/tarnished_armor.geo.json`（Geo 头盔模型）。
>
> 初版可对照：[物品栏图标](../preview/gleaming_gold_crown_icon.png)、
> [头饰贴图展开](../preview/gleaming_gold_crown_head_texture.png)、
> [佩戴预览](../preview/gleaming_gold_crown_worn.png)。

## 基底必须保留的特征

- **同一个皇冠被重新镀金**：保留黯淡皇冠的剪影比例、尖角节奏、中心轴和深色外轮廓；
  变化的只是表面材质——灰黑/银灰的黯淡金属变成有层次的暖金色。
- **物品图标**：沿用黯淡皇冠 16×16 图标的像素占位与 13×8 左右的外轮廓
  （左、右尖角、中央竖轴、底部尖端不变）。只在原有轮廓内重绘金阶，
  必要时在轮廓外保留 1–3 个 1px 暖白闪光，但不要改主体形状。
- **头饰贴图**：沿用 96×96 画布和原版头盔贴图的 8 个 9×9 图块位置；
  它必须读作**两层开口冠带**（较高的内层金冠 + 一圈细外环），不是完整头盔。
- **与开发物品 `gold_crown` 区分**：后者本来就是金色；闪耀金冠要保留黯淡皇冠
  标志性的尖锐剪影、重描边和中心暖白高光，并带少量“洗去黯淡后”的洁净闪光。
- **不改变玩法定位**：Curios `head` 头饰、无护甲、不占头盔栏、不是 `ArmorItem`；
  不需要制作护甲层（armor layer）贴图。

## 调色板（可直接给模型/画师）

| 用途 | 颜色 |
| --- | --- |
| 最深描边/缝隙 | `#4F250A` |
| 深暗部 | `#7A4211` |
| 暗部金 | `#A36019` |
| 金色本体 | `#CC8824` |
| 亮金 | `#ECB036` |
| 浅金高光 | `#FFD86C` |
| 暖白高光/中心 | `#FFF6CD` |
| 闪光（可选） | `#FFFDEC` |

正式版可以微调色值，但建议保持 **6–8 档暖金色阶**：深褐描边、至少两档暗金、
两档亮金、一档暖白；金属高光用硬边色块，不要用白色柔光或模糊光晕。

## 16×16 物品栏图标（正式版）

给画师/模型的构图说明：

- 画布 16×16、透明背景；主体沿用黯淡皇冠图标的 13×8 像素占位，不放大、不换角度；
- 描边：外轮廓和像素缝隙保留 1px 深褐到近黑的描边，右/下缘压暗，保留原版深色剪影的
  可读性；
- 金色主体：上部和左侧用亮金/浅金，中心和竖轴用暖白，下部和右侧用暗金收边；
- 中心高光：中心保留一枚 1–2px 的暖白色菱形/十字高光，让图标在 16px 下先读到
  “亮芯”，再读到“金冠”；
- 闪光：可在轮廓外保留 1–3 个 1px 的暖白小闪光（参考初版的三点闪光），
  但不要扩大主体、不要把闪光连成新的轮廓；
- 不要添加蓝色/紫色大宝石、文字、符文、阴影背景、边框或盘子。

**中文提示词：16×16 图标**

```text
Minecraft 16x16 像素画物品图标，以 Iron's Spells 'n Spellbooks 原版黯淡皇冠
（Tarnished Crown）的 16x16 图标为基底，严格沿用它的 13x8 皇冠剪影、中心竖轴、
左右尖角、底部尖端和像素占位；把原本灰黑、银灰的黯淡金属整体重绘为有光泽的暖金色：
深褐到近黑的 1px 描边，暗部金、金色本体、亮金到暖白高光，中心保留一枚暖白色菱形高光，
可在轮廓外保留 1-3 个 1px 暖白小闪光；透明背景、硬边像素、有限色板、
不要渐变、不要抗锯齿、不要柔光或外发光、不要文字、不要水印、不要背景、不要多个物品；
不要画成普通的圆环王冠，不要添加大颗蓝紫宝石，不要改变皇冠的剪影。
```

**English prompt: 16x16 icon**

```text
Minecraft 16x16 pixel-art item icon based on Iron's Spellbooks' Tarnished Crown icon.
Keep the exact 13x8 crown silhouette, central vertical axis, left and right points,
lower point, and pixel footprint. Recolor the tarnished grey metal as polished warm gold:
a 1px dark brown/near-black outline, deep gold shadows, mid gold body, bright gold and
warm-white highlights, with a warm-white diamond highlight at the centre. You may add
one to three 1px warm-white glints outside the silhouette, but do not enlarge the crown.
Transparent background, hard-edged pixels, limited palette, no gradients, no anti-aliasing,
no soft glow, no text, no watermark, no background, single item. Do not draw a generic
round royal crown, do not add large blue or purple gems, and do not change the silhouette.
```

## 96×96 头饰贴图（正式版）

**UV 布局（给画师）**

画布固定 96×96、透明背景；每个图块 9×9，图块起点（左上角）如下：

| 层 | 北 / 正面 | 东 / 右侧 | 南 / 背面 | 西 / 左侧 |
| --- | --- | --- | --- | --- |
| 内层（高冠带） | `(9,6)` | `(0,6)` | `(27,6)` | `(18,6)` |
| 外层（细金环） | `(45,6)` | `(36,6)` | `(63,6)` | `(54,6)` |

画法约定（必须与当前 `CrownHeadModel` 配套）：

- **内层图块**：行号 0–5（从上往下数）内有像素，行 6–8 保持透明。
  正面图块：中央和左右共 3 个尖角 + 3 行冠带 + 下缘垂点；
  侧面图块：中央 1 个尖角 + 3 行冠带 + 下缘垂点；
  背面图块：2 个对称尖角 + 3 行冠带 + 下缘垂点。
- **外层图块**：只在行号 3 画一条贯穿 9px 的细金环，其余像素透明；
  它叠在内层冠带中段的外侧，形成一圈更亮的细边。
- **上下方向**：每张图块的上缘对应冠带顶部，下缘对应底部；不要把图案旋转 90°。
- **透明区域**：除上述 8 个 9×9 图块外，96×96 其余区域必须透明，不要铺满画布。
- **不要画**：完整头盔罩、面罩、头发、脸部、耳朵、护颈、顶部/底部封盖；
  这里只需要绕头的两层冠带。

**中文提示词：96×96 头饰 UV 贴图**

```text
Minecraft 96x96 头饰 UV 贴图，以 Iron's Spells 'n Spellbooks 原版黯淡皇冠的 96x96
头盔贴图为布局基底，保留 8 个 9x9 图块的位置和画布尺寸：
内层北 (9,6)、东 (0,6)、南 (27,6)、西 (18,6)；
外层北 (45,6)、东 (36,6)、南 (63,6)、西 (54,6)。
只重绘图块内像素，其余区域透明。内层是较高的尖角金冠带：正面 3 个尖角、侧面 1 个尖角、
背面 2 个对称尖角，带 3 行横向金带和下缘垂点；外层是只在第 4 行（行号 3）贯穿的
一条细金环。整体使用深褐描边、暗金、金色本体、亮金、暖白高光的硬边色阶，
金属高光干净利落；透明背景、硬边像素、有限色板，不要渐变、不要抗锯齿、不要柔光、
不要文字、不要水印、不要背景、不要多个贴图；
不要画成完整头盔、面罩、头发或角色头部，不要改变 96x96 分区，不要把非图块区域填满。
```

**English prompt: 96x96 headwear texture**

```text
Minecraft 96x96 headwear UV texture based on the layout of Iron's Spellbooks'
Tarnished Crown helmet texture. Keep the exact 96x96 canvas and the eight 9x9 tile
positions: inner north (9,6), east (0,6), south (27,6), west (18,6); outer north
(45,6), east (36,6), south (63,6), west (54,6). Repaint only inside those tiles and
leave all other pixels transparent. The inner layer is a taller pointed gold crown band:
three prongs on the front, one central prong on each side, two symmetric prongs on the
back, with three horizontal gold band rows and small lower drops. The outer layer is a
single thin gold ring drawn only on row 3 of each outer tile. Use hard-edged warm-gold
values: dark brown outline, deep gold, mid gold, bright gold, and warm-white highlights.
Transparent background, hard pixels, limited palette, no gradients, no anti-aliasing,
no soft glow, no text, no watermark, no background, single texture.
Do not draw a full helmet, face mask, hair, head, top/bottom caps, or fill the unused
canvas; do not change the UV layout.
```

**通用负向提示词（negative prompt）**

```text
full helmet, face mask, face, head, hair, ears, neck guard, top cap, bottom cap,
silver grey tarnish, cold grey metal, blue gem, purple gem, big gem, round royal crown,
generic crown, changed silhouette, oversized crown, floating crown, above the head,
soft gradient, glow halo, bloom, blur, anti-aliasing, background scene, text, letters,
watermark, logo, multiple items, collage, grid, filled UV canvas
```

## 模型与渲染规格（给建模/程序）

- **模型**：当前为 `CrownHeadModel.java` 绘制的两层开口冠带，不是 GeckoLib 护甲。
  只画北/东/南/西四个侧面，顶面和底面开放；内层与外层共用 9×9 图块的高度映射。
- **当前几何基准（模型像素，1/16 方块）**：内层半宽 `4.55`、外层半宽 `4.85`；
  顶部 `-9.24`，每行高 `0.72`，底部 `-2.76`；玩家头部为 8×8×8 像素。
  头饰比头略宽、略高于头顶，底部止于眉毛上方，不能遮脸。
- **单位换算**：`ModelPart` 提交方块顶点时会除以 16；`CrownHeadModel` 直接调用
  `VertexConsumer`，所以 `CrownCurioRenderer` 在头部枢轴变换后显式
  `scale(1.0F / 16.0F)`。正式版无论用现有几何还是重做网格，都必须保持这层换算，
  否则会再次出现“放大 16 倍、悬在头顶上方”的问题。
- **如果正式版重做模型**：保持“开口两层冠带”和头顶佩戴的定位；可以增加少量
  立体尖角或前后高低差，但必须同步更新 `CrownHeadModel.java` 中的 UV/几何常量、
  `tools/generate_gleaming_gold_crown_assets.py` 的预览几何，并重新核对与头部的
  相对尺寸（建议内层半宽不超过 5.0、外层不超过 5.3，底缘不低过眉线）。
- **美术可只替换贴图**：如果沿用当前几何，正式版 96×96 贴图可原位替换，
  不需要改 Java 或物品模型；替换后重建并进游戏复看佩戴效果。

## 生成与落地流程

1. **生成方式**：推荐先用原版黯淡皇冠贴图/图标作参考（image-to-image 或
   结构 ControlNet 一类保持轮廓），让图像模型输出 1024px 以上的大图；
   再分别用**最近邻降采样**到 16×16 和 96×96，手工修描描边、像素占位和 UV 分区。
   不要用双线性/双三次插值直接缩到小尺寸。
2. **图标**：覆盖 `src/main/resources/assets/irons_spells_addenda/textures/item/gleaming_gold_crown.png`，
   或修改 `tools/generate_gleaming_gold_crown_assets.py` 后重新运行生成器；
   后者会同时刷新图标/贴图预览，推荐优先走生成器。
3. **头饰贴图**：覆盖 `src/main/resources/assets/irons_spells_addenda/textures/models/gleaming_gold_crown.png`，
   或同步修改生成器里的 `INNER_FACES` / `OUTER_FACES` / `INNER_TILES` / `OUTER_TILES`。
   若改了图块位置或行占用，必须同步改 `CrownHeadModel.java` 的 UV 常量。
4. **不要**把铁魔法原版的 `tarnished_crown.png` 或 `tarnished.png` 直接复制进本仓库，
   也不要只做灰色→金色的自动色相替换；正式版应是原创金阶，保留黯淡皇冠的结构记忆。
5. **校验**：
   - `python tools\validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`；
   - 确认 16×16/96×96 尺寸、透明通道、8 个图块位置和物品模型 JSON 未被破坏。
6. **游戏内验收**：
   - 图标在物品栏、掉落物和创造页可读；
   - 佩戴后冠带在头顶，不被放大、不悬空、不遮脸；
   - 正面/背面/左右侧视角检查两层冠带、透明缺口、内外层遮挡与法线明暗；
   - 用锻造台实际合成一次，确认法术槽、附魔、自定义名称等继承符合预期。

## 学派皇冠材质变体

八顶学派皇冠都沿用本文件的黯淡皇冠剪影、16×16 图标占位、96×96 八图块 UV 与两层冠带模型，
只把整套色阶改为各自的材质色。除神圣金冠外，其余七顶不再保留闪耀金冠的金色主体；神圣金冠的白金色来自
神圣金锭本身，不是直接沿用闪耀金冠的原版金阶。正式版可以在保留基底约束的前提下再拉开造型差异。

| 学派 | 皇冠 | 材质来源 | 文档 |
| --- | --- | --- | --- |
| 炽焰 | 余烬之冠（Ember Crown） | 灰烬源质 + 炽焰符文 | [ember_crown.md](ember_crown.md) |
| 冰霜 | 寒霜之冠（Frost Crown） | 永冻碎片 + 冰霜符文 | [frost_crown.md](frost_crown.md) |
| 自然 | 精灵花冠（Sylvan Crown） | 魔法花环 + 自然符文 | [sylvan_crown.md](sylvan_crown.md) |
| 雷霆 | 苍雷之冠（Thunder Crown） | 闪电符文 + 充能核心 | [thunder_crown.md](thunder_crown.md) |
| 神圣 | 神圣金冠（Holy Gold Crown） | 神圣符文 + 神圣金锭 | [holy_gold_crown.md](holy_gold_crown.md) |
| 唤魔 | 唤魔者之冠（Evoker Crown） | 唤魔符文 + 高位法印 | [evoker_crown.md](evoker_crown.md) |
| 末影 | 守望者之冠（Watcher Crown） | 末影符文 + 虚空回响（E 版） | [watcher_crown.md](watcher_crown.md) |
| 猩红 | 堕天使之冠（Fallen Angel Crown） | 猩红精华（`blood_vial`）的暗红色阶；1.1.1 起用绯红金属锭锻造 | [fallen_angel_crown.md](fallen_angel_crown.md) |
