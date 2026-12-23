# 高位法印（High Seal，物品 ID `high_seal`）

> 返回 [美术提示词索引](README.md)

> 0.4.1 新增材料：**高位法印 / High Seal**（`irons_spells_addenda:high_seal`）。
> 玩家击杀高位唤魔者（Archevoker）100% 掉落 1 个，不受抢夺影响；
> 用于后续「唤魔者魔典」合成和皇冠线，是材料而不是装备。
> 初版 16×16 图标已实现（`tools/generate_high_seal_assets.py`）；
> 下面是交给其他图像/模型模型细化正式美术的 brief。

## 设定与用途

- **来历**：灾厄宰相（Calamity Chancellor）授予最优秀唤魔者的奖章/法印。
  高位唤魔者佩戴它，因此能极大增幅唤魔法术的强度——这也是「高位」的由来。
- **掉落**：玩家击杀之后通过 NeoForge 全局战利品修饰符 `neoforge:add_table` 追加专用战利品表，
  固定 1 个，不经过抢夺附魔；条件为 `irons_spellbooks:archevoker` + `minecraft:killed_by_player`，
  非玩家击杀不掉。
- **用途**：
  - 0.4.1 计划：与无名魔典等材料合成 `irons_spellbooks:evoker_spell_book`（唤魔者魔典）；
  - 后续皇冠线的材料之一。
- **定位**：纯材料，不是 Curios、不是护甲、不给玩家属性；
  「增幅唤魔法术」是它作为高位唤魔者奖章的设定，不直接作用于玩家。

## 视觉概念

![高位法印设计参考（Gemini）](../art/evocation_staff/reference_high_seal_art.jpg)

- **主体**：一块厚重、略旧的**八角形黑石/黑铁法印**（奖章/印信），不是普通宝石或硬币。
- **结构**：
  - 八角形厚金边（做旧黄铜/旧金）包住整块黑石；
  - 黑石面上环绕中央祖母绿一圈金色异文字符/灾厄纹样；
  - 中央一颗大的竖向祖母绿（切面感），右侧一颗小的祖母绿/绿色符文；
  - 顶部是**紫色多面宝石/环扣**，下方用金色冠齿/连接件与法印相连；
  - 参考图不是绸带蝴蝶结，而是紫色宝石/环状饰件。
- **材质与颜色**：
  - 黑石/暗铁：`#16111D` / `#271E2F` / `#3D2F48`；
  - 旧金/黄铜：`#4C2F0B` / `#7A4E12` / `#BB8227` / `#E7B54B` / `#FFE296`；
  - 唤魔祖母绿：`#052F1A` / `#095C31` / `#1FA85E` / `#5BE399`；
  - 顶部紫宝石：`#261136` / `#5B2B85` / `#8B50BE` / `#BE8CE6`。
- **不要画成**：唤魔者的头、脸、獠牙、翅膀、蝴蝶、眼睛怪物；
  也不要把「灾厄宰相」画成一个具体人物。它是**奖章/印信**，不是生物。

## 16×16 图标

- 透明背景，八角形主体占 12×12 左右；顶部紫色宝石/环扣占 4×3。
- **可读性优先**：16×16 里只保留
  1. 黑色八角石牌；
  2. 一圈旧金厚边；
  3. 中央祖母绿（4×4）；
  4. 顶部紫色多面宝石/环扣 + 金色连接件；
  5. 右侧小绿宝石 + 2–3 个金色异文刻痕。
- 硬边像素、1px 深色描边、有限色板、无抗锯齿、无渐变、无发光、无写实高光。
- 不要写字/拉丁字母/水印；金色纹样用抽象短划和点。
- 当前初版参考：`docs/preview/high_seal_icon.png`。

## 3D 模型建议（可选）

初版用 `item/generated` 平面图标即可；如果要做正式 3D 物品模型：

- 一枚约 **7×7×1.5–2** 模型单位的八角形/圆形厚奖章；
- 外圈旧金边略高于黑铁面，中央祖母绿凸起 0.3–0.5 单位；
- 顶部紫绸带 + 金扣；背面可以是平的黑铁，不做复杂结构；
- 金色纹样尽量用 64×64 贴图画，不要堆高面数；
- 普通 `minecraft:item` 模型 + `display` 即可，不需要 BEWLR/GeckoLib；
- `gui_light: "front"`，GUI 用 16×16 图标或 3D 模型均可，优先保持和材料图标一致。

## 提示词

**中文：16×16 图标**

```text
Minecraft 16x16 像素画物品图标，一枚授予高位唤魔者的八角形黑石法印：
厚实的旧金八角包边，黑石面上一圈金色异文字符/灾厄纹样，
中央一颗大的竖向祖母绿（切面感），右侧一颗小祖母绿/绿色符文，
顶部一个紫色多面宝石/环扣，用金色冠齿与法印连接；
硬边像素、1px 深色描边、有限色板、透明背景、无抗锯齿、无渐变、无发光、
无写实高光；不要画脸/头/獠牙/翅膀/蝴蝶，不要可读文字、水印或背景场景。
```

**English: 16x16 icon**

```text
Minecraft 16x16 pixel-art item icon: an octagonal black-stone seal awarded to elite evokers.
A thick antique-gold octagonal rim, a ring of abstract gold illager runes on the black stone,
a large vertical faceted emerald in the centre, a small green gem/rune on the right,
and a faceted purple gem/loop at the top joined by gold crown fittings.
Hard-edged pixels, 1px dark outline, limited palette, transparent background,
no anti-aliasing, no gradients, no glow, no realistic highlights, no readable text, no watermark,
no face, no head, no fangs, no wings, no butterflies, no background scene.
```

**中文：3D 模型参考**

```text
Minecraft 物品模型参考图：一枚 7×7×2 模型单位的八角形黑石法印，
厚旧金包边、黑石面金色异文字符、中央凸起的竖向祖母绿、右侧小绿宝石，
顶部紫色多面宝石/环扣和金色冠齿；正面/3-4 视角/背面各一个，
像素风、硬边、低面数、无写实渲染、无场景、无文字、无水印；
不要画成生物头、脸、獠牙或翅膀。
```

**English: 3D model reference**

```text
Minecraft item model reference: an octagonal black-stone seal about 7 x 7 x 2 model units,
thick antique gold rim, gold illager runes on the black stone, a raised vertical emerald,
a small green gem on the right, a faceted purple gem/loop and gold crown fittings at the top.
Front, 3/4 and back views; pixel-art style, hard edges, low-poly, no realistic rendering,
no scene, no readable text, no watermark; not a creature head, face, fangs or wings.
```

**negative prompt**

```text
face, creature head, illager head, fangs, wings, feathers, butterflies, readable text,
soft gradient, glow halo, blur, anti-aliasing, photorealistic, 3D render, background scene, watermark, logo
```

## 落地流程

1. 改 `tools/generate_high_seal_assets.py` 的调色板/像素布局，重新生成
   `textures/item/high_seal.png` 和 `docs/preview/high_seal_icon.png`；
2. 保持 16×16 图标 + `models/item/high_seal.json`（`item/generated`）；
   如果做正式 3D，再改模型 JSON/贴图并更新 `display`；
3. 跑 `python tools\validate_assets.py --jar build\libs\irons_spells_patch-1.21.1-0.4.1.jar`；
4. 进游戏确认：图标在物品栏/掉落物/创造页里可读，击杀高位唤魔者固定掉 1 个，
   且抢夺等级不改变数量；
5. 0.4.1 的唤魔者魔典配方和皇冠线只记录在计划中，本物品先作为材料入库。
