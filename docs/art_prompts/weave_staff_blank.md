# 魔网杖胚（Weave Staff Blank，物品 ID `weave_staff_blank`）

> 返回 [美术提示词索引](README.md)

> 0.4.3 新增材料：**魔网杖胚 / Weave Staff Blank**（`irons_spells_addenda:weave_staff_blank`）。
> 它是三把 AI 彩蛋法杖（鲸汐 / 白龙应声 / 双星猫耳）的共享基底，替换原来的长者手杖。
> 定位是**材料**，不是可施法的法杖：没有学派、没有属性、没有法术槽。
> 初版 16×16 图标已实现（`tools/generate_weave_staff_blank_assets.py`）；
> 下面是交给画师/图像模型细化正式美术的 brief。
> 设计讨论见 [ai_staff_intermediate_ideas.md](../art/ai_chan_staff/ai_staff_intermediate_ideas.md)。

## 设定与用途

- **来历**：一张还没织完的魔网。线是导魔的经线，紫水晶是网心的魔力结晶，
  奥术源质让它「能记住咒语」；它还没有被任何学派命名，所以是无学派的素体。
- **设定双关**：魔网 = 魔法网络 + 神经网络；杖胚 = base model / checkpoint；
  三把 AI 杖是同一张网的三种「微调」，不是三根互不相关的木棍。
- **用途**：与三把 AI 杖现有的主题材料合成，分别得到
  `deepseek_staff` / `gpt_staff` / `gemini_staff`；
  它是三份配方里的 `S` 键，替换 `irons_spellbooks:graybeard_staff`。
- **定位**：纯材料，不是 `StaffItem`，不进 `#irons_spellbooks:staff`，
  不能施法、没有耐久/属性/法术槽；只进主创造页和 Iron's materials 页。

## 视觉概念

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

## 16×16 图标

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

## 提示词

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

## 资源与落地流程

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
