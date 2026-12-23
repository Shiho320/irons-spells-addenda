# 魔典法杖（Grimoire Staff，物品 ID `evocation_staff`）

> 返回 [美术提示词索引](README.md) · 与无名魔典共用的设定、比例、调色板与参考图见 [evocation_shared.md](evocation_shared.md)

## 魔典法杖：打开的书 / 3D 模型 / 混合 BEWLR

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
- **提示词**：[gpt_evocation_staff_model_prompt.md](../art/evocation_staff/gpt_evocation_staff_model_prompt.md)（见下方「魔典法杖：GPT 模型 JSON 提示词」）。

## 魔典法杖：GPT 模型 JSON 提示词（混合 BEWLR）

> 完整提示词：[gpt_evocation_staff_model_prompt.md](../art/evocation_staff/gpt_evocation_staff_model_prompt.md)。
> 交付物是 `builtin/entity` 外壳 JSON + 静态 body JSON + 代码驱动书页/符文 + 生成器，不是图片。
> 关键：杖头是**打开的书**；body 无 `display`；书页/符文由 BEWLR 绘制；
> 不改物品 ID/配方/进度/属性/右键行为/语言键；不加 GeckoLib。
