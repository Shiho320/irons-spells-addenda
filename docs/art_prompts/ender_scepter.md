# 末影权杖（Ender Scepter，物品 ID `ender_scepter`）

> 返回 [美术提示词索引](README.md)

> 本文件是正式版美术 brief。当前运行时已经切换为**混合 BEWLR**：静态 body + 代码驱动的浮动末影之眼；
> 实现细节见 [`irons_staff_models/code_driven_staff_models.md`](../irons_staff_models/code_driven_staff_models.md) 5.2 节。
> 正式美术的目标是在保留现有设计语言的前提下，把整体轮廓从早期的**短粗型**改成
> **手柄加长、杖身收细的细长型**。

## 设计概念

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

## 比例与结构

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

## 调色板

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

## 材质与贴图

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

## 3D / BEWLR 要求

- 外壳 `models/item/ender_scepter.json`：`parent: "builtin/entity"`，只保留 `display`；
- body `models/item/ender_scepter_body.json`：静态长杖身，**不要写 `display`**，外层取景由 shell 负责；
- 元素坐标必须在 **[-16, 32]**，旋转角只用 **0 / ±22.5 / ±45**，每个元素六面 UV；
- body 不要包含眼睛；眼睛由 `EnderScepterRenderer` 在托座上方绘制；
- 手部/地面/固定视角沿用本体 `ice_staff` 的 `display`；GUI 缩放约 0.72 并居中，图标长度接近其他法杖；
- 眼睛只做轻微 Y 轴上下浮动（不做缩放/旋转）；body 保留附魔光效，眼睛全亮且不参与世界光照；
- 若把 body 做得更长，保持眼睛中心在 body 顶部托座口沿上方约 0.8 单位，不要被花瓣穿模。

## 提示词（可直接给图像模型）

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

## 落地流程

1. 按上文「调色板」和「材质与贴图」重画 `ender_scepter.png`（body）与 `ender_scepter_eye.png`（眼睛）；
2. 需要改 body 几何时，修改 `tools/generate_ender_scepter_assets.py` 的 `make_body_model()`，
   重新生成 `ender_scepter_body.json` 和预览；不要手改运行时 JSON 后忘记同步生成器；
3. 改眼睛动画/位置时，调整 `EnderScepterRenderer` 的 `EYE_X/EYE_Y/EYE_Z` 与 bob 幅度；
4. 跑 `python tools\validate_ender_scepter.py --jar <jar>` 和 `python tools\validate_assets.py --jar <jar>`；
5. 进游戏确认 GUI、第一/第三人称、地面/展示框和附魔光效；离线预览不能替代客户端目视验收。

与配方/成就的呼应：末影之眼 = 悬浮眼睛，末地烛 = 杖尾，紫颂花 = 杖头的紫色+白色花瓣，
龙鳞 = 护片与握把金色箍环旁的暗紫鳞片，匠师之杖 = 整体权杖轮廓。
