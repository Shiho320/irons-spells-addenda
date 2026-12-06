# 美术制作提示词：铜壳书卷 / 雷霆卷册 / 神圣十字 / 材料 / 花环 / 花环手杖 / 末影权杖 / 无名魔典 / 魔典法杖 / 高位法印 / 魔网杖胚

> 用途：把这些物品的“初版贴图/模型”升级成正式版时，可以直接把下面的提示词交给其它图像生成模型
> （Midjourney / DALL·E / 即梦 / Stable Diffusion 等），或交给画师作为 brief。
> 生成结果再按本文最后的流程落回 `src/main/resources/assets/irons_spells_addenda/`。
>
> 前置风格基准：**Iron's Spells 'n Spellbooks 原版法术书物品图标**（16×16 像素画）、
> **原版 64×64 书本模型皮肤**（闭合 `template_spell_book_model` / 展开
> `template_spell_book_model_open` 共用一张 UV 图），以及**原版 32×32 法杖皮肤 +
> `gui_light: front` 的 3D 物品栏模型**。
>
> 0.4.0 末影权杖已切换为混合 BEWLR（长杖身 baked body + 代码驱动的浮动末影之眼）；
> 正式美术方案见第 6 节。0.4.0 还包含唤魔学派的无名魔典 / 魔典法杖，
> 新版模型/贴图已接入：无名魔典是 16×16 图标 + 64×64 皮肤 + Iron's 书本模板；
> 魔典法杖是打开的书 + 混合 BEWLR（53 元素 body + 64×64 body/page 图集 + 代码驱动书页/符文/链条）。
> 0.4.1 新增「高位法印（High Seal）」：灾厄宰相授予高位唤魔者的奖章；
> 初版 16×16 图标已实现，正式美术 brief 见第 9 节。
> 0.4.3 新增 AI 三把杖的共享基底「魔网杖胚（Weave Staff Blank）」；
> 初版 16×16 图标已实现，正式美术 brief 见第 10 节。

---

## 0. 两本书共用的硬性约束

> 神圣十字的贴图/模型约束不同（32×32 贴图 + 3D 模型），见第 3 节；本节只适用于两本书。

| 项目 | 约束 |
| --- | --- |
| 物品图标 | 16×16 PNG，透明背景；实心像素、硬边，禁止抗锯齿/羽化 |
| 模型皮肤 | 64×64 PNG；3D 几何与 UV 沿用本体模板，不要改 UV 布局 |
| 描边 | 轮廓 1px 深色描边（近黑），不要发光描边 |
| 明暗 | 同一色相 3–4 阶硬边色块，最多 1px 高光；禁止平滑渐变/柔光 |
| 页芯 | 灰白纸层 + 1px 深灰页线，位于书本下侧/前侧 |
| 金属件 | 包角、铆钉、书脊横带；金属用 3 色（高光/本色/暗部） |
| 禁止 | 文字、字母、水印、背景、投影、3D 渲染感、写实照片、过多噪点、超过约 14 种颜色 |

**通用负向提示词（negative prompt）：**

```
text, letters, watermark, logo, background, drop shadow, smooth gradient, glow,
blur, anti-aliasing, 3D render, photorealistic, detailed illustration, painting,
soft shading, bokeh, noise, dithering, isometric room, multiple objects
```

**像素画生成建议：** 图像模型很难直接稳定输出 16×16。推荐让模型生成 512×512 以上的
“pixel art item sprite / inventory icon”描述图，再**最近邻降采样**到 16×16（模型皮肤
降到 64×64），最后手动修描描边与页芯。不要用双线性插值。

---

## 1. 铜壳书卷（Copper-Shell Tome，物品 ID `copper_tome`）

### 1.1 设计概念

以 Iron's Spellbooks 原版铁箍书卷的 16×16 图标轮廓与 64×64 UV 皮肤为基础，保持相同的
整体大小和书本结构。将封面与书脊的深色皮革/铁色区域改为**有光泽的铜**，用硬边色阶表现
铜面反光；保留原版灰白页芯、近黑描边与少量铁灰结构细节，不额外添加布带或闪电图案。
当前成品使用 `--copper-brightness 0.35`，整体呈偏暗的深棕铜色（下表的色值即该亮度下的实际生成色值）。

与合成配方的呼应：6 铜锭 = 铜色封面与书脊；1 铁箍书卷 = 原版书本轮廓、页芯和模型基础。

### 1.2 调色板（可直接给模型/画师）

| 用途 | 颜色 |
| --- | --- |
| 铜壳主色 | `#502516` |
| 铜壳高光 | `#854732` |
| 铜壳亮边 | `#ac6858` |
| 局部镜面亮点 | `#ca9488` |
| 铜壳暗部 | `#2b130b` |
| 铜壳最深 | `#100705` |
| 页芯亮 | `#eaefe5` |
| 页芯主色 | `#bcc4c9` |
| 页芯暗/页线 | `#77808e` |
| 描边 | `#121425` |

### 1.3 16×16 图标构图 description（给画师）

- 直接沿用原版铁箍书卷的**合拢书本轮廓与像素占位**，不放大或改形。
- 将封面和书脊换成铜色硬边色块：暗铜阴影、铜色本体、少量浅铜色反光；保留原版近黑描边与铁灰结构像素。
- 左下保留原版灰白页芯层次与深灰页线；不添加蓝布带、闪电或额外符文。

**中文提示词：**

```
16x16 像素画，沿用 Iron's Spellbooks 原版铁箍书卷的合拢书本轮廓和大小，
将封面与书脊换成有光泽的铜色硬边色块，少量浅铜色像素表现反光，保留灰白页芯、
铁灰细节和深色描边，不加布带或闪电，无渐变无抗锯齿，透明背景，单个物品
```

**English prompt：**

```
16x16 pixel art using the exact low, wide silhouette and footprint of Iron's Spellbooks'
iron spellbook icon, with the cover and spine recolored as polished copper using crisp
hard-edged copper highlights and shadows, retain the grey-white page block and dark outline,
no strap or lightning, no gradients or anti-aliasing, transparent background, single item
```

### 1.4 64×64 模型皮肤 description（给画师）

本体模板的关键 UV 区域（64×64 画布，坐标单位=像素）：

| 区域 | 范围 | 画什么 |
| --- | --- | --- |
| 封面板 A（可视主封面） | `(0,9)–(10,15)` | 沿用原版皮肤分区，铜色本体与硬边高光 |
| 封面板 B（背封面） | `(11,9)–(20,15)` | 同色铜面，略压暗 |
| 书脊 | `(10,21)–(11,31)` | 铜色横向明暗层次，表现抛光金属反光 |
| 页芯带 | `(12,16)–(31,20)` | 沿用原版灰白纸层与深灰页线 |
| 封面边缘/书口 | 其余小块 | 保持原版 UV 结构，用暗铜和铁灰像素描边 |
| 内侧不可见面 | — | 任意纯色（不透明即可） |

注意：沿用原版铁箍书卷的 64×64 皮肤和模板 UV，主封面板在渲染时会翻转；
以原版皮肤的分区和轮廓为准，不改 UV 或几何尺寸。

**中文提示词：**

```
64x64 Minecraft 法术书 UV 皮肤，以 Iron's Spellbooks 原版铁箍书卷为底，保持原有分区、
几何与尺寸；将封面和书脊绘为有光泽的铜色硬边色阶，保留灰白页芯与铁灰细节，
无布带、无闪电、无渐变，透明背景
```

**English prompt：**

```
64x64 pixel-art UV skin based on the original Iron's Spellbooks iron spellbook atlas,
keep its exact layout and proportions, recolor cover panels and spine as polished copper
with crisp hard-edged highlights and shadows, retain grey-white pages and small iron-grey
details, no strap or lightning, no gradients, transparent background
```

---

## 2. 雷霆卷册（Thunder Tome，物品 ID `thunder_spell_book`）

### 2.1 设计概念

铜壳书卷在**雷雨天**吸收充能核心后觉醒：铜壳变成**深蓝雷霆皮革**，青白色闪电贯穿封面，
包角变为黄铜色，布带可以保留（作为“由铜壳书卷转化而来”的视觉线索，推荐保留）。

### 2.2 调色板

| 用途 | 颜色 |
| --- | --- |
| 封面主色 | `#2d3f6f` |
| 封面高光 | `#3f5792` |
| 封面暗部 | `#1f2c4f` |
| 封面最深 | `#151e38` |
| 黄铜高光 | `#f7d779` |
| 黄铜本色 | `#cb9737` |
| 黄铜暗部 | `#69451d` |
| 闪电主色 | `#7bd3ff` |
| 闪电高光 | `#eefcff` |
| 页芯亮/主/暗 | `#eaefe5` / `#bcc4c9` / `#77808e` |
| 描边 | `#121425` |

### 2.3 构图 description

- 16×16：沿用原版法术书的斜视轮廓和德鲁伊书卷的书页厚度，用原版贴图的深蓝、黄铜、灰白调色板；保留黄铜包角和布带，
  右侧及下缘露出分层灰白书页。封面中央的原版青白锯齿闪电（8 个白色 + 8 个青色像素）整体下移 1 像素，
  并在封面平面内顺时针旋转 22°（由 `preview_thunder_bolt_angles.py` 预览选定）；保持硬边色块和透明背景，
  不添加新的图案。
- 64×64：沿用与原版铁箍书卷相同的模型几何与尺寸。深蓝封面配黄铜包角和书脊；
  页芯侧边用多道灰白/深灰像素强化纸页层次。展开页 `(12,16)–(31,20)` 保留纸色与页线，
  并加入少量浅蓝分叉电弧，像雷电瓶中的电流。

**中文提示词（16×16 图标）：**

```
16x16 像素画，Minecraft 物品图标，原版法术书斜视角的合拢魔法书，
使用原版贴图的深蓝色皮革与黄铜配色，青白色**锯齿闪电**徽记位于封面中央，
闪电保留原版的青白配色和锯齿形态，并在封面平面内顺时针旋转约 22°，保留黄铜包角和布带，
右侧与下缘露出与德鲁伊书卷相近厚度的分层灰白纸页，
深色 1px 描边，硬边像素色块，无渐变无发光，透明背景，
与 Minecraft 魔法模组法术书图标风格一致，单物体
```

**English prompt（16×16 icon）：**

```
16x16 pixel art, Minecraft inventory item icon, a closed spellbook at the original oblique angle
using the original icon's deep navy, brass, and grey-white palette,
a cyan-white jagged lightning bolt centered on the cover,
brass corner caps and cloth strap, layered grey-white pages along the right and lower edges
with thickness comparable to the Druidic Spell Book,
hard 1px dark outline,
flat hard-edged shading, no gradients, no glow,
transparent background, matching a Minecraft magic mod's spellbook icons, single object
```

**中文提示词（64×64 模型皮肤）：**

```
64x64 Minecraft 法术书 UV 皮肤，深蓝封面、黄铜包角与书脊、分层灰白页芯，展开内页上
有少量浅蓝色分叉电弧，保留可辨识的纸页线条，硬边像素色块，无渐变，透明背景
```

**English prompt（64×64 skin）：**

```
64x64 pixel-art texture atlas for a Minecraft spellbook item model, unfolded UV skin,
deep blue leather cover panels, a cyan-white lightning bolt across the main cover, brass
corner caps and spine bands, layered cream-grey page edges, a few pale-blue branching
electrical arcs on the open-page area while keeping paper lines visible, hard-edged flat
pixel shading, no gradients or glow, transparent background, single flat unwrapped texture sheet
```

---

## 3. 神圣十字（Holy Cross，物品 ID `holy_cross`）

### 3.1 设计概念

一柄西式教堂十字架造型的金质法杖：深色胡桃木杆上装金箍与金色柄尾，杆顶接一具
**金色拉丁十字**（竖梁长、横梁短）；十字正反两面各嵌三块象牙珐琅片，
横梁两端与十字顶端各有一个 45° 旋转的菱形尖饰；十字交叉处由方形金框固定一枚**刻面绿宝石**。
整体要“华丽但仍是武器”，不要做成纯装饰的祭坛十字。

与合成配方的呼应：金锭 = 十字与金箍；奥术锭 = 紫蓝珐琅反光；绿宝石 = 中央宝石；
神圣珍珠 = 象牙/圣光质感。

### 3.2 调色板

| 用途 | 颜色 |
| --- | --- |
| 金深/描边 | `#412507` |
| 金暗 | `#77490f` |
| 金主色 | `#c68f25` |
| 金亮 | `#eebe53` |
| 金高光 | `#ffe594` |
| 象牙深/描边 | `#796443` |
| 象牙暗 | `#aa946c` |
| 象牙主色 | `#e0d1ae` |
| 象牙亮 | `#f7eed5` |
| 象牙高光 | `#fffbec` |
| 胡桃木深 | `#26170d` |
| 胡桃木主色 | `#5b3c24` |
| 胡桃木亮 | `#795331` |
| 绿宝石深 | `#053019` |
| 绿宝石主色 | `#1cac5b` |
| 绿宝石亮 | `#5ceb98` |
| 绿宝石高光 | `#ccffe4` |

### 3.3 32×32 贴图构图（给画师）

- 画布 32×32；未使用的右下角区域用深金色 `#412507` 填充，保证整张图不透明并避免 mipmap 边缘发黑；
  实际只使用左上/左下的 14×14 金色区、右上 14×14 象牙区、左下 14×14 木纹区，
  以及右侧 8×8 的金亮/金暗/绿宝石区；具体分区见 `tools/generate_holy_cross_assets.py` 的 `TILES`。
- 金色区：1px 深色描边 + 1px 高光/暗边，内部用斜向明暗与少量硬边亮点表现锻金；
- 象牙区：2px 金色边框 + 奶油色渐变（上亮下暗），少量 1px 高光；
- 木纹区：竖向深浅条纹 + 少量深色木节，1px 近黑描边；
- 绿宝石区：矩形刻面宝石，深绿描边、亮绿斜面、浅绿高光，不要平滑渐变。

**中文提示词（32×32 法杖贴图）：**

```
32x32 Minecraft 法杖物品贴图，深色胡桃木杆配金色包箍，金色拉丁十字与象牙珐琅嵌片，
十字交叉处一枚刻面绿宝石、顶端一枚菱形金饰，像素画硬边色块，金色用斜向明暗表现锻金质感，未使用区域填深金色，
整体不透明，无渐变无抗锯齿，单个法杖或可平铺的材质分区，Iron's Spellbooks 原版 32x32 法杖皮肤风格
```

**English prompt（32×32 staff texture）：**

```
32x32 pixel-art Minecraft staff texture, dark walnut haft with gold binding rings, a gilded
Latin cross with ivory enamel inlays, a faceted emerald at the crossing and a diamond finial
at the top, hard-edged flat pixel shading, diagonal gold highlights suggesting hammered metal,
unused areas filled with deep gold, fully opaque, no anti-aliasing or gradients, Iron's
Spellbooks 32x32 staff skin style, single staff or tileable material patches
```

### 3.4 3D 模型要求（Blockbench 重制时）

- 模型坐标：竖直沿 Y 轴，杆底约 `y=-15`，杆顶十字下缘 `y=12`，十字顶 `y=24`，
  顶端菱形饰顶约 `y=26`；宝石位于交叉处 `y≈17–19.5`；贴图尺寸 32×32。
- 竖梁宽 2.5、横梁高 2.5、横梁宽 9，正反两面象牙嵌片各 1.7 宽；
- 横梁两端与十字顶端各一个 45° 菱形尖饰；
- 绿宝石 2.6 宽 × 2.6 高，位于交叉处，正反两面由 3.2×3.2 的金框包围；
- 避免可见面共面重叠（z-fighting）；
- **物品栏渲染不要用平面图标**：导出时保留 `gui_light: "front"`，`display` 块直接复制本体
  `ice_staff.json` 的 `gui` / 第三人称 / 第一人称 / 地面 / 固定视角变换；
  这样物品栏里是与本体法杖一致的斜置 3D 法杖。
- 如果重制模型，保留 `assets/irons_spells_addenda/models/item/holy_cross.json` 的路径，
  并确认 `textures["0"]` 指向 `irons_spells_addenda:item/holy_cross`。

---

## 4. 0.2.1 材料图标（神圣金锭 / 黄金十字架）

### 4.1 神圣金锭（Holy Gold Ingot，物品 ID `holy_gold_ingot`）

**构图：** 16×16 透明背景的 3/4 视角金锭，轮廓接近原版金锭但更偏**浅圣金/象牙金**；
左上方为 1px 象牙白高光，右下为暖金阴影，整体不要出现十字图案（十字属于黄金十字架）。
图标需要和原版金锭一眼区分，但仍是“金锭”而不是金块/金粒。

**调色板：**

| 用途 | 颜色 |
| --- | --- |
| 深描边 | `#412507` |
| 暗金 | `#77500f` |
| 暖金阴影 | `#a06614` |
| 主金 | `#c68f25` |
| 亮金 | `#eebe53` |
| 浅圣金 | `#ffe594` |
| 象牙高光 | `#fffbec` |

**提示词（English）：**
```
16x16 pixel art inventory icon of a single pale holy gold ingot, chunky isometric
ingot silhouette, warm ivory-gold palette, 1px dark outline, hard-edged 3-4 tone
shading, tiny ivory highlight on the upper-left face, transparent background,
Minecraft item sprite, no cross symbol, no text, no glow, no anti-aliasing
```

### 4.2 黄金十字架（Golden Cross，物品 ID `golden_cross`）

**构图：** 16×16 透明背景的拉丁十字，4px 宽的金色十字梁 + 1px 深色轮廓；
十字头要**尽量大**（约 14×12 像素，占据图标绝大部分），因为设定上它是神圣十字顶部的完整
十字架。交叉处嵌 2×2 绿宝石（左上亮、右下暗），十字下方接一小段**紫色握柄**与金色箍环，
呼应神圣十字顶端的十字头。不要画成完整的法杖，也不要加长杆。

**调色板：**

| 用途 | 颜色 |
| --- | --- |
| 深描边 | `#412507` |
| 暗金 | `#77500f` |
| 主金 | `#c68f25` |
| 亮金 | `#eebe53` |
| 浅金 | `#ffe594` |
| 绿宝石暗部 | `#0b6031` |
| 绿宝石亮部 | `#5ceb98` |
| 紫柄暗部 | `#451f69` |
| 紫柄亮部 | `#aa7ad6` |

**提示词（English）：**
```
16x16 pixel art inventory icon of a large ornate golden Latin cross with a tiny
emerald set at the centre and a short amethyst-purple grip below, the cross head
filling most of the icon (about 14x12 px), 4px gold beams, 1px dark outline,
hard-edged 3-4 tone gold shading, pale highlights on top and left, transparent
background, Minecraft item sprite, no text, no long staff shaft, no glow,
no anti-aliasing
```

**通用负向提示词：** 复用第 0 节，并追加 `long staff, full weapon, floating cross, jewel shine, gradient gold`。

### 4.3 花环 / 魔法花环（Wreath / Magic Wreath，物品 ID `wreath` / `magic_wreath`）

**图标（16×16）：** 一个中空的花冠环，绿色藤叶约 2px 厚，环上点缀白色铃兰与蓝色矢车菊；
魔法版把蓝花换成紫罗兰/青色花并加少量青色闪光。环中心必须保持透明，不能画成实心花团。

**头部模型（32×32 贴图，3 个 16×16 图块）：** 不再使用 armor layer。头部外观是一个由
14 段叶环 + 4 朵花组成的小型 3D 模型，绕头部上半圈；贴图左上 16×16 为叶环，右上为铃兰，
左下为矢车菊，右下留空。叶块可以铺满图块，花块保留透明背景，让花形从方块中透出来。

**提示词（English，图标）：**
```
16x16 pixel art inventory icon of a hollow floral wreath ring, woven green vines,
white lily-of-the-valley flowers and blue cornflowers, transparent centre,
hard-edged pixel art, 1px dark outline, Minecraft item sprite, no text, no glow
```

**提示词（English，3D 头部贴图）：**
```
32x32 Minecraft entity texture for a small 3D floral wreath head model, three 16x16
tiles: green woven leaf sprig, white lily-of-the-valley bells, blue cornflowers,
transparent background around the flowers, hard-edged pixel art, no text
```

魔法花环版本把蓝/白花替换为紫罗兰/青色花，并加少量青色 `#7fe7ff` 闪光；结构不变。

## 5. 0.3.0 花环手杖（Wreath Staff，物品 ID `wreath_staff`）

> **0.3.1 更新：** 运行时的花环手杖已切换为**代码驱动模型实验版**
> （`builtin/entity` + BEWLR，烘焙杖身 + 晶体 `ModelPart`，静态），
> 几何与贴图由 `tools/generate_wreath_staff_gpt_model.py` 生成，
> 验收与配色见 [`staff_acceptance/README.md`](staff_acceptance/README.md)。
> 本节保留的是 0.3.0 Blockbench 版的美术 brief 与历史流程；
> 其中的 `.bbmodel`、转换脚本输出路径都已改为存档目录，不会再覆盖运行时资源。

设计基准图：[reference_wreath_staff_concept.jpg](wreath_staff/reference_wreath_staff_concept.jpg)（用户提供）。
实际模型以 Blockbench 工程 **[wreath_staff/wreath_staff_java/wreath_staff.bbmodel](wreath_staff/wreath_staff_java/README.md)** 为准，
运行时模型与 128×128 图集都由它转换而来。

### 5.1 设计概念

一柄**弯曲的植物法杖**：木质杖身由根枝状木段拼成，中上段收细，缠着青绿藤蔓；
顶端盘成一圈**开口花环**，环心悬浮一枚淡紫/青白刻面晶体；杖身与花环上点缀薰衣草色小花与叶片。
总高约 40 个模型单位，与本体长者手杖 / 冰霜法杖同高。

与配方的呼应：紫水晶簇 = 晶体，魔法花环 = 盘成杖头的藤蔓花环，矢车菊 = 薰衣草色小花，
长者手杖 + 主世界原木 = 木杖本体。

### 5.2 Blockbench 工程要求

- 工程格式：**Java Block/Item**（`meta.model_format = java_block`），分辨率 **128×128**；
- 预算：≤ **205 个立方体**（当前 201 个）、≤ 1230 个导出四边形（当前 1186）、
  一张 128×128 图集（16,384 像素）；当前总高 40.23 单位；
- **只用 0 / ±22.5 / ±45 的旋转角**（可以绕 X 或 Z 轴斜置元素），这是原版模型解析器的硬性限制；
- 所有元素 `from` / `to` 的每个分量必须在 **[-16, 32]** 内；
- 七个显示槽（`gui`、第三人称左右手、第一人称左右手、`ground`、`fixed`）的 Display 参数在
  Blockbench 里调好后导出，转换脚本会原样沿用；`front_gui_light` 打开（导出为 `gui_light: front`）；
- 若新增图块，保持 128×128 图集布局并让 UV 落在网格内（转换为 Java 时 UV 除以 8）。

### 5.3 转换与打包

```powershell
python tools\convert_wreath_staff_bbmodel.py
python tools\preview_wreath_staff_bbmodel.py
```

第一个脚本会：

1. 读取 `docs/wreath_staff/wreath_staff_java/wreath_staff.bbmodel`（含内嵌 base64 图集）；
2. 把每个立方体转成原版模型元素：`from` / `to` 原样保留，旋转取单轴 + 原点，
   面 UV 除以 `128/16`，六面全保留（物品模型不需要 `cullface`），贴图统一指向 `#0`；
3. 从工程里解出图集，写到
   `assets/irons_spells_addenda/textures/item/wreath_staff.png`；
4. 模型写到 `assets/irons_spells_addenda/models/item/wreath_staff.json`，
   `display` 沿用 Blockbench 导出的 `docs/wreath_staff/wreath_staff_java/assets/.../wreath_staff_botanical.json`。

第二个脚本用 `tools/holy_cross_render.py` 渲染 GUI 图标、3/4 视角、第三人称与第一人称预览到
`docs/preview/wreath_staff_*.png`。

### 5.4 贴图提示词（重画 128×128 图集时）

**中文：**

```
128x128 Minecraft 法杖图集：深棕/焦糖色木质纹理（含树根状竖纹与年轮）、
青绿色藤蔓编织带（带浅色高光与深色缝隙）、薰衣草色五瓣小花（花瓣根部深、尖端浅，青白花心）、
细长叶片、淡紫与青白刻面晶体（深色描边 + 白色高光）、少量苔藓色斑点；
像素风硬边色块，无文字无水印，可无缝拼接，Iron's Spellbooks 法杖贴图风格
```

**English：**

```
128x128 Minecraft staff atlas: dark walnut and caramel wood grain (root-like vertical strands,
end-grain rings), teal braided vine bands with pale highlights and dark crevices, lavender
five-petal blossoms (deep petal roots, pale tips, cyan-white hearts), slim leaves, pale lavender
and cyan faceted crystal faces with dark rims and white glints, a few moss specks; crisp
hand-painted pixel art, tileable patches, no text, Iron's Spellbooks staff texture style
```

### 5.5 历史版本

32×32 / 64×64 皮肤的「裁切卡片」模型（11 / 15 元素）与「细长方块 + 256 图集」模型是被本工程取代的
早期尝试。`tools/generate_wreath_staff_assets.py` 仍能重绘 15 元素的卡片版，但它会覆盖运行时模型，
只建议在需要对比时使用（先备份 `models/item/wreath_staff.json` 与对应贴图）。

## 6. 0.4.0 末影权杖（Ender Scepter，物品 ID `ender_scepter`）

> 本节是正式版美术 brief。当前运行时已经切换为**混合 BEWLR**：静态 body + 代码驱动的浮动末影之眼；
> 实现细节见 [`irons_staff_models/code_driven_staff_models.md`](irons_staff_models/code_driven_staff_models.md) 5.2 节。
> 正式美术的目标是在保留现有设计语言的前提下，把整体轮廓从早期的**短粗型**改成
> **手柄加长、杖身收细的细长型**。

### 6.1 设计概念

末影学派法杖，正式名称**末影权杖 / Ender Scepter**，成就**终末加冕者 / The End-Crowned**。
整体是一柄**细长的末地权杖**：深紫/虚空色长杖身，杖身中上段以金色箍环和龙鳞护片分段；
顶部是紫色+白色的紫颂花花瓣形成的托座，花瓣上方悬浮一枚**末影之眼**，杖尾收在末地烛底座中。

保留的现有设计：

- 深紫/虚空色杖身与紫罗兰高光；
- 金色箍环、紫白紫颂花瓣托座与龙鳞护片；
- 花瓣上方**悬浮的末影之眼**（3×3×3，绿色虹膜、黑色竖瞳、全亮渲染）；
- 末地烛杖尾与紫颂/末地风格的暗紫细节；
- 混合 BEWLR 的分层方式：静态 body 负责轮廓和长度，代码驱动的 Eye 负责发光与浮动。

本次主要变化：

- **轮廓从短粗改成细长**：总长约 **40–42** 模型单位，与其他法杖基本一致；
- **手柄加长**：握把有效长度约 16–20 单位，视觉上明确是“长柄权杖”而不是短棒；
- **杖身收细**：握把直径约 **1.4–1.8** 单位、杖身最细处约 **1.3–1.6** 单位；
- 头部保持紧凑（宽约 5–7 单位），避免短粗版的大块头，让悬浮眼睛成为视觉焦点。

> 当前运行版 body 长 40.41、握把 1.52；比例已经比早期目标更细，正式美术可以在此基础上
> 重点细化紫色+白色紫颂花瓣的层次、花瓣白色边缘的曲线和贴图色阶。

### 6.2 比例与结构

| 部件 | 目标尺寸 / 位置 | 说明 |
| --- | --- | --- |
| 总长 | 40–42 模型单位 | 与冰霜法杖（约 40）、长者手杖（约 40）同高 |
| 握把直径 | 约 1.4–1.8 | 细长型的关键；当前实现约 1.52 |
| 杖身最细处 | 约 1.3–1.6 | 中上段收细，靠金色箍环分段 |
| 握把有效长度 | 16–20 | 下段可略粗，上段渐细 |
| 头部宽度 | 5–7 | 紫白紫颂花瓣托座，不要做成大块花冠 |
| 悬浮眼 | 3×3×3 | 与炽金法杖法球的最大层同尺寸 |
| 眼底到托座口沿 | 约 0.8 | 保留明确空隙，读作“悬浮” |
| 末地烛杖尾 | 1.5–2.0 高 | 冷白/米黄色，金色底座包边 |

结构顺序（从下到上）：末地烛杖尾 → 金色尾座 → 深紫握把（2–3 道金箍）→ 细长杖身 →
金色托座 + 龙鳞护片 → 三片紫白紫颂花瓣 → 悬浮末影之眼。

### 6.3 调色板

| 用途 | 颜色 |
| --- | --- |
| 虚空最深 | `#0d0712` |
| 虚空暗部 | `#1a1022` |
| 深紫主色 | `#2a1638` |
| 深紫高光 | `#3a1f4a` |
| 紫罗兰暗 | `#3a1f5a` |
| 紫罗兰主色 | `#6b3f8f` |
| 紫罗兰亮 | `#a06bb0` |
| 金暗 | `#77490f` |
| 金主色 | `#c68f25` |
| 金亮 | `#eebe53` |
| 金高光 | `#ffe594` |
| 龙鳞暗 | `#231230` |
| 龙鳞主色 | `#3b1f4e` |
| 龙鳞亮 | `#5b3570` |
| 龙鳞高光 | `#805094` |
| 眼暗 | `#041412` |
| 眼环 | `#0f6b5c` |
| 眼主色 | `#1fa88a` |
| 眼亮 | `#7ef0cf` |
| 眼高光 | `#d2fff5` |
| 末地烛暗 | `#867f6e` |
| 末地烛主色 | `#d8d2c0` |
| 末地烛高光 | `#fffbe8` |
| 皮革/握把暗 | `#1a1022` |
| 皮革/握把主色 | `#2b1936` |

### 6.4 材质与贴图

**body 图集：32×32 PNG，透明背景，非发光材质。**

当前图集分区（0–16 模型 UV 对应 0–32 像素）：

| 图块 | 像素范围 | 内容 |
| --- | --- | --- |
| shaft | `(0,0)–(6,16)` | 深紫竖向木纹/虚空纹理，暗边 + 少量紫罗兰火花 |
| gold | `(6,0)–(10,8)` | 金色斜向硬边高光，用于箍环与托座 |
| scale | `(10,0)–(16,8)` | 龙鳞三排叠片，暗紫底 + 浅紫鳞缘 |
| end_rod | `(0,16)–(4,24)` | 冷白/米黄末地烛竖纹 |
| grip | `(4,16)–(8,24)` | 深色皮革握把 + 斜向金线缠绕 |
| accent | `(8,16)–(12,20)` | 紫罗兰宝石/符文小块 |
| dark | `(12,16)–(16,20)` | 近黑内衬/托座内部 |

正式重画时保留同样的图块语义即可，不必逐像素复刻；关键是：**金色只用于箍环和托座，
白色只做紫颂花瓣的浅色边缘，杖身以深紫为主，龙鳞只出现在护片和局部，不要把整根杖画成金色**。

**眼睛贴图：16×16 PNG，可带透明圆角/裁切。**

- 外圈深绿/墨绿，内圈亮绿虹膜，中央为 1–2 像素宽的黑色竖瞳；
- 左上保留 1–2 个高光像素，右下压暗；
- 游戏内以全亮 `0xF000F0` 渲染，贴图本身不要画发光光晕，避免叠加后过曝；
- 眼睛是 3×3×3 的立方体网格，六个面都使用这张贴图，因此要保证四边图案在旋转时仍可读。

### 6.5 3D / BEWLR 要求

- 外壳 `models/item/ender_scepter.json`：`parent: "builtin/entity"`，只保留 `display`；
- body `models/item/ender_scepter_body.json`：静态长杖身，**不要写 `display`**，外层取景由 shell 负责；
- 元素坐标必须在 **[-16, 32]**，旋转角只用 **0 / ±22.5 / ±45**，每个元素六面 UV；
- body 不要包含眼睛；眼睛由 `EnderScepterRenderer` 在托座上方绘制；
- 手部/地面/固定视角沿用本体 `ice_staff` 的 `display`；GUI 缩放约 0.72 并居中，图标长度接近其他法杖；
- 眼睛只做轻微 Y 轴上下浮动（不做缩放/旋转）；body 保留附魔光效，眼睛全亮且不参与世界光照；
- 若把 body 做得更长，保持眼睛中心在 body 顶部托座口沿上方约 0.8 单位，不要被花瓣穿模。

### 6.6 提示词（可直接给图像模型）

**中文：**

```
Minecraft 像素风长柄末影权杖，32x32 像素贴图，透明背景，单个物品；
深紫/虚空色细长杖身，握把明显加长、直径收细，金色箍环分段，
杖身中上段有少量紫色龙鳞护片；顶部是紫色+白色紫颂花花瓣托座，
托座上方悬浮一枚绿色末影之眼（黑色竖瞳、亮绿虹膜、少量高光），
眼睛与托座之间留出明确空隙；杖尾是冷白/米黄色末地烛；
铁魔法 Iron's Spellbooks 法杖的硬边像素风，深色 1px 描边，
无渐变、无抗锯齿、无发光光晕、无文字、无水印
```

**English:**

```
Minecraft pixel-art long-handled Ender scepter, 32x32 texture atlas, transparent background,
single item; long slender dark-violet/void shaft with an extended thin grip and gold ferrules,
a few purple dragon-scale fins on the upper shaft, a purple-and-white chorus-petal cradle at the top,
a floating green Eye of Ender above the cradle (black vertical pupil, bright green iris, tiny
specular pixels), a clear air gap between the Eye and the cradle, pale End Rod pommel;
Iron's Spellbooks staff style, crisp hard-edged pixels, dark 1px outline, no gradients,
no anti-aliasing, no glow halo, no text, no watermark
```

**眼睛单独生成时：**

```
16x16 pixel-art Eye of Ender texture for a floating cube: dark teal rim, bright green iris,
black vertical slit pupil, one pale highlight in the upper-left, crisp pixels, transparent
corners, no outer glow, no background, no text
```

**negative prompt：**

```
text, letters, watermark, logo, background, drop shadow, soft gradient, glow halo, blur,
anti-aliasing, 3D render, photorealistic, thick club, short wand, oversized head,
multiple eyes, extra objects
```

### 6.7 落地流程

1. 按 6.3 / 6.4 重画 `ender_scepter.png`（body）与 `ender_scepter_eye.png`（眼睛）；
2. 需要改 body 几何时，修改 `tools/generate_ender_scepter_assets.py` 的 `make_body_model()`，
   重新生成 `ender_scepter_body.json` 和预览；不要手改运行时 JSON 后忘记同步生成器；
3. 改眼睛动画/位置时，调整 `EnderScepterRenderer` 的 `EYE_X/EYE_Y/EYE_Z` 与 bob 幅度；
4. 跑 `python tools\validate_ender_scepter.py --jar <jar>` 和 `python tools\validate_assets.py --jar <jar>`；
5. 进游戏确认 GUI、第一/第三人称、地面/展示框和附魔光效；离线预览不能替代客户端目视验收。

与配方/成就的呼应：末影之眼 = 悬浮眼睛，末地烛 = 杖尾，紫颂花 = 杖头的紫色+白色花瓣，
龙鳞 = 护片与握把金色箍环旁的暗紫鳞片，匠师之杖 = 整体权杖轮廓。

## 7. 落地流程（生成结果 → 游戏内）

1. 生成 512×512 或更大的“pixel art item sprite / texture atlas”候选图。
2. 用**最近邻**缩放到目标尺寸：书本图标 16×16、书本模型皮肤 64×64、
   神圣十字与花环手杖贴图均为 32×32（花环手杖保留透明裁切区域）。
3. 对照 0 节约束手动修描：补 1px 描边、统一色阶、清理页芯、确认没有半透明羽化。
4. 覆盖以下文件（文件名必须一致）：
   - 铜壳书卷：`textures/item/copper_tome.png`、`textures/item/spell_book_models/copper_tome.png`
   - 雷霆卷册：`textures/item/thunder_spell_book.png`、`textures/item/spell_book_models/thunder_spell_book.png`
   - 神圣十字：`textures/item/holy_cross.png`、`models/item/holy_cross.json`
   - 花环手杖：`textures/item/wreath_staff.png`、`models/item/wreath_staff.json`
   - 末影权杖：`textures/item/ender_scepter.png`、`textures/item/ender_scepter_eye.png`、
     `models/item/ender_scepter_body.json`、`models/item/ender_scepter.json`（外壳）
5. `tools/generate_assets.py` 一次生成两本书的贴图与预览：铜壳书卷基于原版铁箍书卷贴图重新着色，
   雷霆卷册的物品栏图标沿用原版法术书的斜视轮廓与书页厚度，模型皮肤沿用原有 UV 分区。
   `--copper-brightness` 可在 `0`–`1.5`（实际建议 `0.1`–`1.5`）间调节铜色亮度，默认 `0.35`（当前成品）；
   只改变铜色，不会改变页芯与铁灰细节。书脊 UV 很窄（10 像素横跨书脊宽度、2 像素沿长度），建议用 10 级平滑的圆脊明暗（暗边→浅脊）表现自然的装订起伏，封面顶边保持统一铜色平涂。
   `--copper-output-dir build/copper-preview` 可将铜壳候选贴图和预览写入独立目录，不覆盖正式资源。
   神圣十字由 `tools/generate_holy_cross_assets.py` 生成贴图、模型和预览；0.2.1 的两件材料
   由 `tools/generate_material_assets.py` 生成 16×16 图标和放大预览；0.2.2 的花环
   由 `tools/generate_wreath_assets.py` 生成图标、32×32 头部模型贴图和放大预览；0.3.0 的花环手杖
   由 `tools/generate_wreath_staff_assets.py` 生成 32×32 贴图、模型和物品栏/3/4 视角预览。
   若手工替换正式贴图/模型，需同步修改对应脚本以免之后重新生成时覆盖。
6. 跑一遍静态检查与构建：

   ```powershell
   .\gradlew.bat build --offline
   python tools\validate_assets.py --jar build\libs\irons_spells_patch-1.21.1-0.4.0.jar
   ```

7. 进游戏验收：
   - 创造模式/物品栏里 16×16 图标是否清晰、与本体法术书并排是否协调；
   - 手持/掉落时的合拢模型、头部视角的展开模型 UV 是否错位；
   - 两本书在 Curios 法术书槽中的装备外观是否区分明显（铜色 vs 深蓝）；
   - 神圣十字 / 花环手杖在物品栏中是否呈现与本体法杖一致的 3D 斜置视角，
     十字/花环与宝石/浆果是否可辨识，主手时是否显示本体法杖的手臂姿态。

### 自定义模型（可选）

如果想脱离本体的模板自己建模：保留物品 JSON 里的 `neoforge:separate_transforms` 结构，
把 `base.parent` / `perspectives.head.parent` 换成本模组自己的 model JSON，并继续用
`64×64`（或任意）皮肤。GUI 视角保持 `item/generated` 平面图标即可。建模软件推荐
Blockbench，导出时勾选 “Pixel Art UV”、贴图尺寸 64×64。

## 8. 0.4.0 唤魔学派：无名魔典 / 魔典法杖

> 本节是 0.4.0 唤魔学派两件物品的美术 brief。新版美术已接入：
> 无名魔典 = 16×16 图标 + 64×64 皮肤 + Iron's `template_spell_book_model`；
> 魔典法杖 = `builtin/entity` 外壳 + 53 元素 body（64×64 图集）+
> 代码驱动的打开书页/符文/链条（64×64 page 图集）。
> 当前只剩客户端目视验收和局部微调。
> 配方：无名魔典 = 3 皮革 + 2 金锭 + 2 绿宝石 + 1 附魔书 + 1 墨囊；
> 魔典法杖 = 2 奥术锭 + 1 无名魔典 + 1 长者手杖 + 1 唤魔符文。
> 实现/预览：`tools/generate_evocation_staff_assets.py`、
> `tools/generate_nameless_grimoire_assets.py`；
> `docs/preview/nameless_grimoire_icon.png`、`nameless_grimoire_model.png`、
> `evocation_staff_model.png`、`evocation_staff_firstperson.png`、
> `evocation_staff_gui_slot.png`、`evocation_staff_texture.png`、`evocation_staff_pages.png`。
> Gemini 艺术设计参考见 8.9；GPT 模型提示词见 8.10–8.11。

### 8.1 设计概念与设定

- **无名魔典 / Nameless Grimoire**：一本写满玩家看不懂的字迹的魔典。
  它不是法术书，不能存法术，也不是 Curios 法术书；右键只提示「你无法解读书上的文字……」。
- **魔典法杖 / Grimoire Staff**：把无名魔典固定在长者手杖上，用 2 个奥术锭做书扣/金箍/短链，
  用唤魔符文做封印；它才是玩家的施法道具。
- **设定**：唤魔者可以空手施法，玩家不能；高位唤魔者的笔记是玩家看不懂的字母；
  玩家只能把字迹抄进自己的魔典，再用杖把法力「导」出来。
- **视觉关键词**：黑紫皮书 + 金书角 + 绿宝石 + 金色异文字符 + 紫蓝色奥术金属箍/链 +
  深色木杖 + 品红书签；**没有翅膀，没有獠牙**。
  - 参考图里的白色翅膀属于角色，不是法杖配件；不要画到法杖上。
  - 唤魔尖牙是召唤物，不是物品；法杖上不要做獠牙书扣。
  - 蓝色蝴蝶只做施法时的短时粒子，不做常驻模型。
- **书的状态**：无名魔典物品是**合上的书**；魔典法杖的杖头是**打开的书**（左右两页展开）。
  两者共用封面/金饰/宝石/书签的设计语言；不要因为物品是合上的就把杖头也做成合上的。

### 8.2 比例与结构

| 部件 | 目标尺寸 / 位置 | 说明 |
| --- | --- | --- |
| 总长 | 约 32–34 模型单位 | 书头 + 杖身 24.5；打开的书更宽，重心更高 |
| 书头 | 约 9×7×3 | **打开的书**：左右两页展开，书脊朝下卡在托座里 |
| 封面/封底 | 各约 4×7 | 深紫皮革 + 金书角 + 祖母绿/金色奥术圆环；打开时在书页两侧/背后 |
| 书页 | 左右各 3–4 宽 | 米白，2–3 层，金色符文，夹一条品红书签 |
| 书脊 | 0.6×7×3 | 金色/深紫，2 道凸起箍，书脊朝下 |
| 杖身 | 1.4×24.5 | 深色木，握把约 4 单位 |
| 金箍/短链 | 2 道箍 + 2–3 环链 | 紫蓝色奥术金属（对应 2 个奥术锭） |
| 绿宝石 | 封面/封底 1 + 托座 1 | 2 个绿宝石对应配方 |
| 符文封印 | 书头下方 2×0.6 | 绿色小牌，对应唤魔符文 |
| 握把 | 1.6×4 | 深紫布条 + 品红丝带 |

结构顺序（从上到下）：打开的书页 + 封面/封底/书脊/金角/绿宝石/书签 →
金托座 + 短链 + 符文封印 → 紫蓝金箍 → 深色木杖身（紫布握把、品红丝带）→ 奥术金属杖尾。

### 8.3 调色板

| 用途 | 颜色 |
| --- | --- |
| 书封面暗 | `#1E1B24` |
| 书封面主色 | `#2A1B3D` |
| 书封面亮 | `#4B2A6B` |
| 书内衬/握把 | `#4B3A6B` / `#6A4C93` |
| 金饰暗 | `#A6771F` |
| 金饰主色 | `#D9A441` |
| 金饰亮 | `#F0C96A` |
| 绿宝石暗 | `#1E8F55` |
| 绿宝石主色 | `#2FBF71` |
| 绿宝石亮 | `#7FE3A8` |
| 书页象牙 | `#F2EDE4` |
| 书页阴影 | `#CFC7BA` |
| 奥术金属暗 | `#3A2F5C` |
| 奥术金属主色 | `#5A4B8C` |
| 奥术金属亮 | `#8A7BC8` |
| 品红书签 | `#C2185B` / `#E91E63` |
| 墨色字迹 | `#0F0A14` |

### 8.4 无名魔典 16×16 图标

- 构图：深紫黑皮书占满 2–13 格；金书角在四角；封面中央一条品红书签从上到下，
  尾端伸出书外；书页在底部露出 2–3 层米白；封面左右各一颗 2×2 绿宝石；
  封面有 3–5 个墨色小字符（读不懂的字迹）。
- 描边：1px 深色描边；透明背景；不要画翅膀/蝴蝶/法杖。
- 识别点：品红书签 + 两颗绿宝石 + 金书角；在 16×16 和物品栏里都要能读出来。
- 参考文件：`textures/item/nameless_grimoire.png`；
  预览 `docs/preview/nameless_grimoire_icon.png`。

### 8.5 魔典法杖：打开的书 / 3D 模型 / 混合 BEWLR

- **新版已实现**：`builtin/entity` 外壳 + 53 元素静态 body + 代码驱动的打开书页/符文/链条；
  body 使用 64×64 图集，书页/符文/链条使用 64×64 page 图集。
- **body**：打开的书（左右页展开）+ 紫蓝金属托座/绿宝石/短链 + 木杖 + 紫缠带 + 品红丝带 +
  银蓝杖尾；书页/符文不进入 body JSON。
- **模型规则**：shell 只有 `display`；body 无 `display`；坐标 `[-16, 32]`；
  旋转 0/±22.5/±45；六面 UV；UV 0–16；`gui_light: front`。
- **客户端**：`EvocationStaffRenderer` / `EvocationStaffPageModel` /
  `EvocationStaffOrnaments` / `EvocationStaffClientExtensions`；`ClientSetup` 注册 body 额外模型。
- **预览**：`docs/preview/evocation_staff_model.png`、`evocation_staff_firstperson.png`、
  `evocation_staff_gui_slot.png`、`evocation_staff_texture.png`、`evocation_staff_pages.png`。
- **提示词**：[gpt_evocation_staff_model_prompt.md](evocation_staff/gpt_evocation_staff_model_prompt.md)（8.11）。

### 8.6 无名魔典图标提示词（图像生成）

> 下面是无名魔典 16×16 图标的图像生成提示词，用来出图标贴图；
> 当前图标已由生成器产出，此提示词保留给出图参考。
> 正式的 3D 书本模型 JSON 见 8.10，魔典法杖的打开书/混合 BEWLR 见 8.11。
> 魔典法杖的旧图像提示词已移除，避免和「杖头是打开的书」冲突。

**中文：**

```text
Minecraft 16x16 像素画物品图标，一本深紫黑色皮革魔典，封面四角有金色书角，
封面中央一条品红色书签从顶部垂到书外，底部露出 2–3 层米白书页，
封面左右各嵌一颗 2x2 绿宝石，封面有几个墨色/金色的小字符；
硬边像素、1px 深色描边、透明背景、无渐变、无抗锯齿、无翅膀、无法杖、无成句文字、无水印
```

**English：**

```text
Minecraft 16x16 pixel-art item icon, a dark purple-black leather grimoire,
gold corner fittings, a magenta bookmark running from the top down past the book's bottom edge,
2-3 layers of ivory page edges at the bottom, one 2x2 emerald stud on each side of the cover,
a few dark-ink or gold glyphs on the cover; crisp hard-edged pixels, 1px dark outline,
transparent background, no gradients, no anti-aliasing, no wings, no staff, no readable text, no watermark
```

**negative prompt：**

```text
wings, feathers, fangs, fang clasp, butterflies in the model, soft gradient, glow halo, blur,
anti-aliasing, 3D render, photorealistic, readable text, watermark, logo, background
```

### 8.7 落地流程

1. 新版已经通过 8.10 / 8.11 的提示词产出并接入；后续改模型/贴图时继续用这两个生成器：
   `tools/generate_nameless_grimoire_assets.py`、
   `tools/generate_evocation_staff_assets.py`。
2. 保持 UV 在 0–16 模型空间；`texture_size` 与实际 PNG 尺寸一致（64×64）。
3. 跑 `.\gradlew.bat build --offline` 和
   `python tools\validate_assets.py --jar build\libs\irons_spells_patch-1.21.1-0.4.0.jar`。
4. 进游戏确认：物品栏图标、GUI 3D 视角、第一/第三人称、地面/展示框、
   右键「你无法解读书上的文字……」提示、打开书页/符文/链条动画。
5. 新版魔典法杖是混合 BEWLR（book pages/runes code-driven）；
   静态 body 保持不动，动画只在客户端渲染层。

### 8.8 0.4.1 后续（仅记录，未实现）

- **无名魔典 → 唤魔者魔典**：0.4.1 可能加入「无名魔典 + 某物 → `evoker_spell_book`」的配方；
  这会改变无名魔典的定位，需要重新评估它是否仍是「不能当法术书」的设定。
- **雕纹书架 / 讲台**：0.4.1 可能让无名魔典能放进雕纹书架和讲台；
  需要把它加入对应的物品标签（如 `#minecraft:bookshelf_books` / `#minecraft:lectern_books`），
  并确认讲台/书架上的平铺图标方向。
- 美术上如果要在书架上显示「书脊」，可以再做一个 `item/generated` 的书脊图标变体，
  或保持现在的 16×16 封面图标。

### 8.9 参考图（Gemini 艺术设计）

> 下面两张是 Gemini 生成的艺术设计，用来确定正式版的造型、材质和配色。
> 它们是写实/概念图，不是最终的 16×16 / 32×32 像素资源。
> **GPT 交付的是 Minecraft 模型 JSON（以及生成器/渲染器代码），不是图片**；
> 这两张只作为设计参考，正式提示词见 8.10 / 8.11。

![无名魔典艺术设计（Gemini）](evocation_staff/reference_nameless_grimoire_art.jpg)

**图1：无名魔典**

- 深紫黑做旧皮革、金色花丝书角、封面中央大祖母绿、金色奥术圆环/字符、品红丝带、米白书页；
- 正式模型/图标要把它转成 Iron's 原版法术书的像素风：16×16 图标 + 64×64 闭合书本皮肤；
- 不要照搬写实皮革纹理、烛光/桌面/墨水瓶，也不要把封面上的拉丁文原样画进去（用抽象金色字符代替）。

![魔典法杖艺术设计（Gemini）](evocation_staff/reference_arcane_grimoire_staff_art.jpg)

**图2：魔典法杖**

- 紫蓝色做旧奥术金属托座、中央绿宝石、两侧短链、金环、深色木杖、紫缠带、品红长丝带、银蓝杖尾；
- **注意**：图2 的书是打开的，**杖头就是打开的书**；图1 的无名魔典物品本身是合上的书。
  两者共用封面/金饰/宝石/书签的设计语言；正式模型是打开的书 + 混合 BEWLR（见 8.11）。
  图2 的金属托座、链条、金环、木杖、缠带、丝带和杖尾都保留。

### 8.10 无名魔典：GPT 模型 JSON 提示词

> 完整提示词：[gpt_nameless_grimoire_model_prompt.md](evocation_staff/gpt_nameless_grimoire_model_prompt.md)。
> 交付物是 `.json` 模型 + 16×16 图标 + 64×64 皮肤 + 生成器，不是图片。
> 关键：合上的书；`neoforge:separate_transforms`（`base` 用 Iron's
> `template_spell_book_model`，`perspectives.gui` 用 16×16 图标）；
> 不改物品 ID/配方/进度/属性/右键行为。

### 8.11 魔典法杖：GPT 模型 JSON 提示词（混合 BEWLR）

> 完整提示词：[gpt_evocation_staff_model_prompt.md](evocation_staff/gpt_evocation_staff_model_prompt.md)。
> 交付物是 `builtin/entity` 外壳 JSON + 静态 body JSON + 代码驱动书页/符文 + 生成器，不是图片。
> 关键：杖头是**打开的书**；body 无 `display`；书页/符文由 BEWLR 绘制；
> 不改物品 ID/配方/进度/属性/右键行为/语言键；不加 GeckoLib。

### 8.12 无名魔典讲台模型（交给 GPT）

> 讲台的 HEAD 视角继承 Iron's 的展开模型，书页和封皮共用原版几何，紫金封皮与象牙色书页使用专用贴图。
> 成品见[讲台对照预览](preview/nameless_grimoire_open_model.png)。早期独立模型的设计稿见
> [gpt_nameless_grimoire_lectern_model_prompt.md](evocation_staff/gpt_nameless_grimoire_lectern_model_prompt.md)。
>
> 旧的 64×32 讲台纹理和加厚 BookModel 方案保留作历史参考。

## 9. 0.4.1 高位法印（High Seal）

> 0.4.1 新增材料：**高位法印 / High Seal**（`irons_spells_addenda:high_seal`）。
> 玩家击杀高位唤魔者（Archevoker）100% 掉落 1 个，不受抢夺影响；
> 用于后续「唤魔者魔典」合成和皇冠线，是材料而不是装备。
> 初版 16×16 图标已实现（`tools/generate_high_seal_assets.py`）；
> 下面是交给其他图像/模型模型细化正式美术的 brief。

### 9.1 设定与用途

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

### 9.2 视觉概念

![高位法印设计参考（Gemini）](evocation_staff/reference_high_seal_art.jpg)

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

### 9.3 16×16 图标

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

### 9.4 3D 模型建议（可选）

初版用 `item/generated` 平面图标即可；如果要做正式 3D 物品模型：

- 一枚约 **7×7×1.5–2** 模型单位的八角形/圆形厚奖章；
- 外圈旧金边略高于黑铁面，中央祖母绿凸起 0.3–0.5 单位；
- 顶部紫绸带 + 金扣；背面可以是平的黑铁，不做复杂结构；
- 金色纹样尽量用 64×64 贴图画，不要堆高面数；
- 普通 `minecraft:item` 模型 + `display` 即可，不需要 BEWLR/GeckoLib；
- `gui_light: "front"`，GUI 用 16×16 图标或 3D 模型均可，优先保持和材料图标一致。

### 9.5 提示词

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

### 9.6 落地流程

1. 改 `tools/generate_high_seal_assets.py` 的调色板/像素布局，重新生成
   `textures/item/high_seal.png` 和 `docs/preview/high_seal_icon.png`；
2. 保持 16×16 图标 + `models/item/high_seal.json`（`item/generated`）；
   如果做正式 3D，再改模型 JSON/贴图并更新 `display`；
3. 跑 `python tools\validate_assets.py --jar build\libs\irons_spells_patch-1.21.1-0.4.1.jar`；
4. 进游戏确认：图标在物品栏/掉落物/创造页里可读，击杀高位唤魔者固定掉 1 个，
   且抢夺等级不改变数量；
5. 0.4.1 的唤魔者魔典配方和皇冠线只记录在计划中，本物品先作为材料入库。

## 10. 0.4.3 魔网杖胚（Weave Staff Blank，物品 ID `weave_staff_blank`）

> 0.4.3 新增材料：**魔网杖胚 / Weave Staff Blank**（`irons_spells_addenda:weave_staff_blank`）。
> 它是三把 AI 彩蛋法杖（鲸汐 / 白龙应声 / 双星猫耳）的共享基底，替换原来的长者手杖。
> 定位是**材料**，不是可施法的法杖：没有学派、没有属性、没有法术槽。
> 初版 16×16 图标已实现（`tools/generate_weave_staff_blank_assets.py`）；
> 下面是交给画师/图像模型细化正式美术的 brief。
> 设计讨论见 [ai_staff_intermediate_ideas.md](ai_chan_staff/ai_staff_intermediate_ideas.md)。

### 10.1 设定与用途

- **来历**：一张还没织完的魔网。线是导魔的经线，紫水晶是网心的魔力结晶，
  奥术源质让它「能记住咒语」；它还没有被任何学派命名，所以是无学派的素体。
- **设定双关**：魔网 = 魔法网络 + 神经网络；杖胚 = base model / checkpoint；
  三把 AI 杖是同一张网的三种「微调」，不是三根互不相关的木棍。
- **用途**：与三把 AI 杖现有的主题材料合成，分别得到
  `deepseek_staff` / `gpt_staff` / `gemini_staff`；
  它是三份配方里的 `S` 键，替换 `irons_spellbooks:graybeard_staff`。
- **定位**：纯材料，不是 `StaffItem`，不进 `#irons_spellbooks:staff`，
  不能施法、没有耐久/属性/法术槽；只进主创造页和 Iron's materials 页。

### 10.2 视觉概念

- **主体**：一根**未完成的深色木杖胚**，上段缠着银蓝色细线，线在顶端织成一个
  **空心环/网心**；环心留空，只点一颗淡蓝光点，表示「还没有被训练的输出层」。
- **结构**：
  - 深色木杆，2px 宽（16×16 图标里），右缘一道浅木高光；
  - 杆顶一个 5×5 的空心银蓝织线环，环心透明/深色，只留一颗淡蓝光点；
  - 环肩一颗小紫水晶（2×2 以内），呼应「网心的魔力结晶」；
  - 环右侧拖出一根**没织完的银色线头**（2–3px），这是「未完成」的关键；
  - 杆上可有一两段银线缠绕，但不要织满，保持「织到一半」。
- **材质与颜色**：
  - 木杆暗部 `#121620` / `#2B2A33`，木杆亮部 `#4A4552`；
  - 银蓝织线 `#B9C4D4`，网心光点 `#9CC8F0`；
  - 紫水晶 `#8C6AE6`；
  - 背景透明；整体冷色，不要暖金/红/绿。
- **不要画成**：成品法杖、鲸尾、龙角、猫耳、四角星、书本、眼睛、人物、
  电路板/屏幕/二进制、法阵/齿轮；它只是**一根还没装上杖头的素杆 + 一个空网环**。

### 10.3 16×16 图标

- 构图：木杆从左下（2,14）斜向右上（10,5），2px 宽；环在右上（10–14, 1–5），
  5×5 空心，环心一颗淡蓝点；紫水晶在环肩（14,0–1）；线头在右侧（15,4–6）。
- **可读性优先**：16×16 里只保留
  1. 深色斜杆；
  2. 银蓝空心环；
  3. 环心淡蓝点；
  4. 环肩紫水晶；
  5. 一根拖出来的银线头。
- 硬边像素、1px 深色描边、有限色板、透明背景、无抗锯齿、无渐变、无外发光；
- 不要画可读文字/水印；不要画背景场景；不要把环画成实心圆盘。
- 当前初版参考：`docs/preview/weave_staff_blank_icon.png`。

### 10.4 提示词

**中文：16×16 图标**

```text
Minecraft 16x16 像素画物品图标，一根未完成的「魔网杖胚」：
深色木杆从左下斜向右上，约两像素宽，右缘一道浅木高光；
杆顶是一个 5x5 的空心银蓝织线环，环心留空、只点一颗淡蓝光点，
环肩嵌一颗小紫水晶，环右侧拖出一根没织完的银色线头；
杆上可有一两段银线缠绕，但不要织满，整体要读作「还没装上杖头的素体」；
透明背景、硬边像素、1px 深色描边、有限色板、无抗锯齿、无渐变、无外发光、
无文字、无水印；不要画鲸尾、龙角、猫耳、四角星、书本、眼睛、人物、
电路板、屏幕或成品杖头。
```

**English: 16x16 icon**

```text
Minecraft 16x16 pixel-art item icon: an unfinished "weave staff blank".
A dark wooden haft runs from the lower-left to the upper-right, about two pixels wide,
with a pale wood highlight on its right edge. At the top is a 5x5 hollow silver-blue
woven loop; its centre is empty except for a single pale-blue pixel. A tiny amethyst
sits on the loop's shoulder, and one loose silver thread trails off to the right.
A short silver thread wraps the upper haft, but the weave is clearly unfinished.
Transparent background, hard-edged pixels, 1px dark outline, limited cool palette,
no anti-aliasing, no gradients, no outer glow, no text, no watermark.
Do not draw a whale tail, dragon horns, cat ears, four-point star, book, eye, character,
circuit board, screen, or a finished staff head.
```

**negative prompt**

```text
finished staff head, whale tail, dragon horns, cat ears, four-pointed star, book, eye,
character, face, hands, wings, butterfly, circuit board, screen, binary, gear, magic circle,
warm gold, red, green, soft gradient, glow halo, blur, anti-aliasing, background scene,
readable text, watermark, logo, multiple items, collage, grid
```

### 10.5 资源与落地流程

1. 改 `tools/generate_weave_staff_blank_assets.py` 的像素布局/调色板，重新生成
   `textures/item/weave_staff_blank.png` 和 `docs/preview/weave_staff_blank_icon.png`；
2. 保持 16×16 图标 + `models/item/weave_staff_blank.json`（`item/generated`）；
   它是材料，不需要 3D 模型/BEWLR；
3. 配方：`" A " / "SWS" / " M "`，A=`irons_spellbooks:arcane_essence`，
   S=`minecraft:string`，W=`minecraft:stick`，M=`minecraft:amethyst_shard`；
4. 三把 AI 杖的配方保留原 pattern，只把 `S` 的 item 改成
   `irons_spells_addenda:weave_staff_blank`；
5. 跑 `python tools\validate_weave_staff_blank.py`、
   `python tools\validate_deepseek_staff.py`、`validate_gpt_staff.py`、
   `validate_gemini_staff.py` 和 `python tools\validate_assets.py --jar <jar>`；
6. 进游戏确认：图标在物品栏/创造页/材料页可读，魔网杖胚能合成，
   三把 AI 杖仍能合成，且魔网杖胚不在 Iron's 的 `#irons_spellbooks:staff` 标签里。
