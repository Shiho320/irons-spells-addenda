# 给 GPT 的无名魔典模型制作提示词

你是一名熟悉 Minecraft Java 1.21.1、Iron's Spells、NeoForge 客户端渲染和像素美术的
模组模型/代码工程师。请在当前项目根目录里直接实现一版
**无名魔典（Nameless Grimoire）** 的书本模型、16×16 物品栏图标和 64×64 书本皮肤，
完成后报告改动文件、验证结果和预览路径。

## 0. 必读参考

1. 美术参考图：[reference_nameless_grimoire_art.jpg](reference_nameless_grimoire_art.jpg)
   （深紫黑做旧皮革、金书角、中央祖母绿、金色奥术圆环/字符、品红书签、米白书页）。
2. 成功案例与提示词格式：[../ender_scepter/gpt_ender_scepter_model_prompt.md](../ender_scepter/gpt_ender_scepter_model_prompt.md)
   （直接实现、技术约束、验收标准、报告格式）。
3. Iron's 原版法术书风格：
   - [两本书共用的硬性约束](../../art_prompts/books_shared.md)、[铜壳书卷的书本模型说明](../../art_prompts/copper_shell_tome.md)、
     [通用落地流程](../../art_prompts/workflow.md)；
   - **本模组 `assets/irons_spells_addenda/models/item/copper_tome.json`**：这是 Iron's 书本风格
     的标准写法（`neoforge:separate_transforms` + `template_spell_book_model` + GUI 16×16 图标），
     请优先照这个结构实现；
   - Iron's 的 `template_spell_book_model`（闭合）与 `template_spell_book_model_open`（展开）。
4. 当前实现：
   - 模型：`src/main/resources/assets/irons_spells_addenda/models/item/nameless_grimoire.json`
     （当前只是 `item/generated`）；
   - 图标：`src/main/resources/assets/irons_spells_addenda/textures/item/nameless_grimoire.png`（16×16）；
   - 生成器：`tools/generate_evocation_staff_assets.py`；
   - 校验：`tools/validate_assets.py`。
5. 设定：无名魔典是一本玩家看不懂的魔典，不是法术书；物品本身是**合上的书**。

## 1. 目标

把当前平面图标升级为 Iron's 原版法术书风格的物品：

- 16×16 物品栏图标（保持可读：深紫书、金书角、中央祖母绿、品红书签）；
- 64×64 书本皮肤（按 Iron's `template_spell_book_model` 的闭合书本 UV 布局：
  封面、封底、书脊、书页侧边）；
- `models/item/nameless_grimoire.json` 用 `neoforge:separate_transforms`：
  - `base` 使用 Iron's `irons_spellbooks:item/template_spell_book_model`（闭合书本 3D 模型）；
  - `perspectives.gui` 使用 `minecraft:item/generated` + 16×16 图标；
  - 手持/地面/展示框显示 3D 书本，GUI 显示平面图标；
- 更新生成器 + 预览：`docs/preview/nameless_grimoire_icon.png`、`..._model.png`、
  `..._texture.png`、`..._gui_slot.png`（可选）；
- **直接写文件，不要只给图片/设计文字。**

> 如果确实想要自定义 3D 书本几何，可以额外写一个 `nameless_grimoire_model.json` 并让 `base`
> 指向它；但必须保持与 Iron's 模板一致的 64×64 UV 分区/比例，并优先使用模板。

## 2. 技术约束（必须遵守）

### 2.1 文件结构

`models/item/nameless_grimoire.json` 参考 `copper_tome.json`：

```json
{
  "parent": "minecraft:item/handheld",
  "loader": "neoforge:separate_transforms",
  "base": {
    "parent": "irons_spellbooks:item/template_spell_book_model",
    "textures": {
      "book": "irons_spells_addenda:item/nameless_grimoire_model",
      "particle": "irons_spells_addenda:item/nameless_grimoire_model"
    }
  },
  "perspectives": {
    "gui": {
      "parent": "minecraft:item/generated",
      "textures": {
        "layer0": "irons_spells_addenda:item/nameless_grimoire"
      }
    }
  }
}
```

- `base` 负责手持/地面/展示框的 3D 书本；`perspectives.gui` 负责 16×16 平面图标；
- 不要写反：**不是** `base` 放图标、`perspectives` 放 3D 模型；
- 不需要 `head` 视角（物品不是戴在头上的书）；如果需要，用闭合模板，不要用展开模板；
- 如果自定义 `nameless_grimoire_model.json`，它要遵守：
  - 坐标每个分量在 `[-16, 32]`；旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；UV 在 0–16 模型网格；
  - `texture_size: [64, 64]`，贴图 `textures/item/nameless_grimoire_model.png`；
  - `gui_light: "front"`；`display` 可以留给 `base`/`perspectives` 处理。

### 2.2 64×64 皮肤

- 按 Iron's `template_spell_book_model` 的 UV 分区画：封面、封底、书脊、书页侧边/页芯；
- 合上的厚书：深紫黑做旧皮革、金书角/花丝包边、中央祖母绿 + 金色底座、
  金色奥术圆环/抽象字符、品红书签、米白书页边缘；
- 封面/书脊/书页的色块要能对上模板的 UV；先在模板/铜壳书卷的皮肤上画出分区再上色；
- 不要在封面上写可读的拉丁/英文字母；用抽象金色字符；
- 不要写实皮革纹理/照片质感；保持 Iron's 书本皮肤的硬边色块。

### 2.3 16×16 图标

- 透明背景，硬边像素、1px 深色描边、有限色板、无抗锯齿/渐变/发光；
- 能读出：深紫书、金书角、中央祖母绿、品红书签；
- 参考当前 `nameless_grimoire.png` 的构图，但按新皮肤调整颜色/细节；
- 不要画桌子/蜡烛/墨水瓶/羽毛笔/手/背景；不要翅膀、羽毛、獠牙、蝴蝶；
- 书必须是合上的，不要画成打开的书。

### 2.4 不能改动的部分

- 物品 ID `irons_spells_addenda:nameless_grimoire`、配方、进度、属性、右键行为、语言键保持不变；
- 不要把无名魔典改成法术书/Curios 法术书/带 `SpellContainer` 的物品；
- 不引入新依赖；
- 不删除/重命名现有公开类。

## 3. 颜色

- 书封面暗 `#1E1B24` / 主色 `#2A1B3D` / 亮 `#4B2A6B`；
- 金 `#A6771F` / `#D9A441` / `#F0C96A`；
- 祖母绿 `#1E8F55` / `#2FBF71` / `#7FE3A8`；
- 书页象牙 `#F2EDE4` / 阴影 `#CFC7BA`；
- 品红书签 `#C2185B` / `#E91E63`；
- 墨色字迹 `#0F0A14`。

## 4. 实施步骤

1. 阅读参考图、成功案例、`copper_tome.json` 和 Iron's `template_spell_book_model` 的 UV；
2. 修改 `tools/generate_evocation_staff_assets.py`（或新增 `generate_nameless_grimoire_assets.py`）：
   生成 16×16 图标、64×64 皮肤、外层 `separate_transforms` JSON、预览；
3. 生成并检查：图标 16×16、皮肤 64×64、外层 JSON 的 base/perspectives 正确；
4. 运行 `python tools\validate_assets.py`；不要自行构建最终 JAR，Lead 会构建；
5. 报告：改动文件、皮肤/图标/预览路径、验证输出、未在客户端目视确认的点。

## 5. 验收标准

- `nameless_grimoire.json` 是 `neoforge:separate_transforms`，`base` 用 Iron's 闭合书本模板，
  `perspectives.gui` 用 16×16 图标；
- 64×64 皮肤按模板 UV 画，3D 书本在手持/地面/展示框显示为合上的厚书；
- 16×16 图标可读；
- `validate_assets.py` 通过；
- 不改物品 ID/配方/进度/属性/右键行为/语言键；
- 直接写文件，不要只给设计文字。
