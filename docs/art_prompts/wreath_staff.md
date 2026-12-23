# 花环手杖（Wreath Staff，物品 ID `wreath_staff`）

> 返回 [美术提示词索引](README.md)

> **0.3.1 更新：** 运行时的花环手杖已切换为**代码驱动模型实验版**
> （`builtin/entity` + BEWLR，烘焙杖身 + 晶体 `ModelPart`，静态），
> 几何与贴图由 `tools/generate_wreath_staff_gpt_model.py` 生成，
> 验收与配色见 [`staff_acceptance/README.md`](../art/staff_acceptance/README.md)。
> 本文件保留的是 0.3.0 Blockbench 版的美术 brief 与历史流程；
> 其中的 `.bbmodel`、转换脚本输出路径都已改为存档目录，不会再覆盖运行时资源。

设计基准图：[reference_wreath_staff_concept.jpg](../art/wreath_staff/reference_wreath_staff_concept.jpg)（用户提供）。
实际模型以 Blockbench 工程 **[wreath_staff/wreath_staff_java/wreath_staff.bbmodel](../art/wreath_staff/wreath_staff_java/README.md)** 为准，
运行时模型与 128×128 图集都由它转换而来。

## 设计概念

一柄**弯曲的植物法杖**：木质杖身由根枝状木段拼成，中上段收细，缠着青绿藤蔓；
顶端盘成一圈**开口花环**，环心悬浮一枚淡紫/青白刻面晶体；杖身与花环上点缀薰衣草色小花与叶片。
总高约 40 个模型单位，与本体长者手杖 / 冰霜法杖同高。

与配方的呼应：紫水晶簇 = 晶体，魔法花环 = 盘成杖头的藤蔓花环，矢车菊 = 薰衣草色小花，
长者手杖 + 主世界原木 = 木杖本体。

## Blockbench 工程要求

- 工程格式：**Java Block/Item**（`meta.model_format = java_block`），分辨率 **128×128**；
- 预算：≤ **205 个立方体**（当前 201 个）、≤ 1230 个导出四边形（当前 1186）、
  一张 128×128 图集（16,384 像素）；当前总高 40.23 单位；
- **只用 0 / ±22.5 / ±45 的旋转角**（可以绕 X 或 Z 轴斜置元素），这是原版模型解析器的硬性限制；
- 所有元素 `from` / `to` 的每个分量必须在 **[-16, 32]** 内；
- 七个显示槽（`gui`、第三人称左右手、第一人称左右手、`ground`、`fixed`）的 Display 参数在
  Blockbench 里调好后导出，转换脚本会原样沿用；`front_gui_light` 打开（导出为 `gui_light: front`）；
- 若新增图块，保持 128×128 图集布局并让 UV 落在网格内（转换为 Java 时 UV 除以 8）。

## 转换与打包

```powershell
python tools\convert_wreath_staff_bbmodel.py
python tools\preview_wreath_staff_bbmodel.py
```

第一个脚本会：

1. 读取 `docs/art/wreath_staff/wreath_staff_java/wreath_staff.bbmodel`（含内嵌 base64 图集）；
2. 把每个立方体转成原版模型元素：`from` / `to` 原样保留，旋转取单轴 + 原点，
   面 UV 除以 `128/16`，六面全保留（物品模型不需要 `cullface`），贴图统一指向 `#0`；
3. 从工程里解出图集，写到
   `assets/irons_spells_addenda/textures/item/wreath_staff.png`；
4. 模型写到 `assets/irons_spells_addenda/models/item/wreath_staff.json`，
   `display` 沿用 Blockbench 导出的 `docs/art/wreath_staff/wreath_staff_java/assets/.../wreath_staff_botanical.json`。

第二个脚本用 `tools/holy_cross_render.py` 渲染 GUI 图标、3/4 视角、第三人称与第一人称预览到
`docs/preview/wreath_staff_*.png`。

## 贴图提示词（重画 128×128 图集时）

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

## 历史版本

32×32 / 64×64 皮肤的「裁切卡片」模型（11 / 15 元素）与「细长方块 + 256 图集」模型是被本工程取代的
早期尝试。`tools/generate_wreath_staff_assets.py` 仍能重绘 15 元素的卡片版，但它会覆盖运行时模型，
只建议在需要对比时使用（先备份 `models/item/wreath_staff.json` 与对应贴图）。
