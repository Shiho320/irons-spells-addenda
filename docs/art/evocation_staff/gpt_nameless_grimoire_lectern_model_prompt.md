# 给 GPT 的无名魔典讲台模型描述 / 制作提示词

你是一名熟悉 Minecraft Java 1.21.1、Iron's Spells、NeoForge 和 Blockbench 的
模组模型/像素美术工程师。请为 **无名魔典（Nameless Grimoire）在讲台上的展开书形态**
制作一个独立的 Minecraft 物品模型 JSON 和 64×64 皮肤。

**交付物是 `.json` 模型 + 64×64 PNG 皮肤，不是图片、不是模型参考图、不是 `.bbmodel`。**
当前游戏里先用 Iron's 的 `template_spell_book_model_open` 作为占位模型；
这个新模型要替换它。

## 0. 必读参考

1. 当前占位模型：`irons_spellbooks:item/template_spell_book_model_open`
   （Iron's 法术书展开形态；书皮/页块厚度正常，是当前讲台上能正常显示的基础）。
2. 当前物品模型：`src/main/resources/assets/irons_spells_addenda/models/item/nameless_grimoire.json`
   - `base` = `template_spell_book_model`（合上的物品形态）；
   - `perspectives.gui` = 16×16 平面图标；
   - `perspectives.head` 现在指向 `template_spell_book_model_open`，将替换为新模型。
3. 当前 64×64 皮肤：`textures/item/nameless_grimoire_model.png`。
4. 无名魔典美术设计：`docs/art/evocation_staff/reference_nameless_grimoire_art.jpg`
   与 [nameless_grimoire.md](../../art_prompts/nameless_grimoire.md)、[evocation_shared.md](../../art_prompts/evocation_shared.md)。
5. 成功案例格式：
   - `docs/art/evocation_staff/gpt_nameless_grimoire_model_prompt.md`（合上书本模型）；
   - `docs/art/evocation_staff/gpt_evocation_staff_model_prompt.md`（打开书 + BEWLR）。
6. 讲台渲染器：`src/main/java/com/ironpatch/ironsspells/client/NamelessGrimoireLecternRenderer.java`
   - 对无名魔典调用 `ItemRenderer.renderStatic(..., ItemDisplayContext.HEAD, ...)`；
   - 所以新模型必须通过物品模型的 `head` perspective 生效，而不是 `builtin/entity`。

## 1. 这个模型是什么

无名魔典被打开、平放在讲台上。玩家从正面看到摊开的米白书页；从背面/侧面看到
**有正常厚度的深紫金边封底**，而不是一层悬空的薄片或一整块米白页块。

它是**静态模型**，不需要 BEWLR、GeckoLib、翻页动画或代码驱动网格。
讲台的倾角/朝向由 `NamelessGrimoireLecternRenderer` 负责，模型只需要在
`ItemDisplayContext.HEAD` 下摆正。

## 2. 视觉设计

### 2.1 整体

- 一本厚重的、摊开的古老魔典；左右两页展开，书脊朝下（在讲台上）。
- 合上时是深紫黑皮革封面；打开后：
  - 封面/封底：深紫黑做旧皮革，四角旧金花丝书角，边缘一圈旧金细边；
  - 封面/封底中央：金色奥术圆环/星象线 + 一颗祖母绿（在封皮外侧可见）；
  - 书脊：深紫/金色，2–3 道金色横箍；
  - 内页：米白/象牙色，2–3 层纸页，页面上有稀疏的金色抽象符文/线条；
  - 书签：品红/洋红丝绸书签从书脊或页间垂下，末端有燕尾。
- **背面必须看起来像封底**：深紫皮革 + 金边/金角 + 中央祖母绿/金色圆环；
  不允许从背面直接看到米白页块或薄片边缘。
- **厚度**：封面/封底至少 0.5–1 模型单位厚；页块 1.5–2.5 厚；
  合起来整本书约 2.5–3.5 厚。不要用 0.005 的平面冒充书皮。
- 书的尺寸参考当前 `template_spell_book_model_open`：约 12–14 宽、8–10 高；
  不要大到穿出讲台，也不要小到像一本薄册子。
- 不要画成生物头/脸、獠牙、翅膀、蝴蝶；不要可读的拉丁/英文字母。
- 书页上的金色字符只用抽象短划/点/小圆，不要求真实文字。

### 2.2 讲台视角

- 模型在 `HEAD` 视角下打开，讲台会把书旋转到面向玩家；从**背面**看要有完整封底。
- 左右页要有轻微弧度/层次，不要一整块平板；可用 2–3 层盒子近似纸页堆叠。
- 书签从书页中间/书脊处垂下，颜色要能从封底/书页上都辨认。
- 模型底部/书脊不要穿透讲台；以当前占位模型的占地为准。

## 3. 技术约束（必须遵守）

### 3.1 文件

- 新模型：`assets/irons_spells_addenda/models/item/nameless_grimoire_open.json`
- 新皮肤：`assets/irons_spells_addenda/textures/item/nameless_grimoire_open.png`（64×64）
- 可选预览：`docs/preview/nameless_grimoire_open_model.png`（仅参考，不是交付主体）

### 3.2 模型 JSON

- 普通 `minecraft:item` 模型，**不要** `loader: neoforge:separate_transforms`，
  **不要** `parent: builtin/entity`，不要 BEWLR/GeckoLib。
- `texture_size`: `[64, 64]`；`textures`: `0` =
  `irons_spells_addenda:item/nameless_grimoire_open`；`gui_light`: `"front"`。
- `elements` 的坐标每个分量在 `[-16, 32]` 内；
  元素旋转角只能是 **0 / ±22.5 / ±45**。
- 每个元素六个面都要有 UV，texture 为 `#0`；UV 在 0–16 模型网格。
- 从 `irons_spellbooks:item/template_spell_book_model_open` 复制 `display.head`
  到新模型（讲台渲染器用 HEAD 视角；没有这个显示变换书会歪/悬空）。
  其它 display 视角可以省略。
- 模型可以拆成这些元素（名称随意，便于阅读）：
  - `left_cover` / `right_cover`：有厚度的封面/封底；
  - `left_pages` / `right_pages`：2–3 层页块；
  - `spine`：书脊；
  - `bookmark`：品红书签（薄片即可）；
  - 金色书角/中央宝石/符文圆环：尽量用贴图画，不要堆太多高面数元素。
- 元素数量建议 15–45 个；低多边形、硬边像素风。

### 3.3 64×64 皮肤

- 64×64 PNG，透明背景；按你模型的 UV 分区绘制。
- 如果沿用 Iron's `template_spell_book_model_open` 的 UV 布局，可以直接复用
  `nameless_grimoire_model.png` 的封面/书页分区；如果自定义 UV，必须给出对应的
  64×64 皮肤，并保证：
  - 封面/封底外侧是深紫皮革 + 金边/金角 + 祖母绿；
  - 内页是米白/象牙色 + 稀疏金色抽象字符；
  - 书脊/书页边缘/书签颜色正确；
  - 不要写可读文字、不要水印。
- 像素风：有限色板、硬边、无抗锯齿、无渐变/发光/写实高光。

## 4. 接入方式

完成后把 `nameless_grimoire.json` 的 `perspectives.head` 改成：

```json
"head": {
  "parent": "irons_spells_addenda:item/nameless_grimoire_open"
}
```

保留 `base`（合上的书）和 `perspectives.gui`（16×16 图标）不变；
不要改物品 ID、配方、标签、右键提示或讲台取书逻辑。

## 5. 验收

- `nameless_grimoire_open.json` 能解析；坐标/旋转/六面 UV 合法；
- 模型在 HEAD 视角下是一本**打开的书**，有厚度正常的封面/封底和页块；
- 从背面看是深紫金边封底，不是米白页块/薄片；
- 64×64 皮肤与模型 UV 对齐，封面/页/书签颜色正确；
- 放到讲台上不穿模、不悬空，尺寸与当前占位模型接近；
- 其他讲台书/物品形态/GUI 图标不受影响；
- 直接写文件，不要只给图片或文字描述。

## 6. 报告

完成后报告：

- 修改/新增的文件；
- 模型元素数、整体尺寸（宽×高×厚）、封面/页块厚度；
- 使用的 UV 布局（Iron's 模板或自定义）；
- 64×64 皮肤路径；
- 验证结果和预览路径；
- 未在客户端目视确认的点。

当前占位模型（Iron's open template）是临时方案；这个新模型完成后，
`NamelessGrimoireLecternRenderer` 的 HEAD 渲染路径和讲台倾角保持不变。
