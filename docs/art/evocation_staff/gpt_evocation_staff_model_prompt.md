# 给 GPT 的魔典法杖模型制作提示词（混合 BEWLR）

你是一名熟悉 Minecraft Java 1.21.1、Iron's Spells、NeoForge 客户端渲染和像素美术的
模组模型/代码工程师。请在当前项目根目录里直接实现一版
**魔典法杖（Grimoire Staff）** 的混合 BEWLR 模型：
`builtin/entity` 外壳 + baked static body + 代码驱动的打开书页/符文/链条。
完成后报告改动文件、验证结果和预览路径。

## 0. 必读参考

1. 魔典法杖美术参考图：
   [../evocation_staff/reference_arcane_grimoire_staff_art.jpg](../evocation_staff/reference_arcane_grimoire_staff_art.jpg)
   （杖头**打开的书**、紫蓝色奥术金属托座、中央绿宝石、两侧短链、金环、
   深色木杖、紫缠带、品红丝带、银蓝杖尾）。
2. 无名魔典美术参考图：
   [../evocation_staff/reference_nameless_grimoire_art.jpg](../evocation_staff/reference_nameless_grimoire_art.jpg)
   （封面设计语言：深紫皮革、金书角、祖母绿、金色奥术圆环/字符、品红书签）。
   **注意：无名魔典物品本身是合上的书；魔典法杖的杖头是打开的书。**
   两者共用封面/金饰/宝石/书签的设计语言；杖头的打开书页要有米白书页、金色符文、
   金色书页角、品红书签。
3. 成功案例与提示词格式：
   [gpt_ender_scepter_model_prompt.md](../ender_scepter/gpt_ender_scepter_model_prompt.md)
   （混合 BEWLR 的写法、技术约束、验收、报告格式）。
4. 代码驱动法杖原理：
   [irons_staff_models/code_driven_staff_models.md](../../irons_staff_models/code_driven_staff_models.md)
   5.2 节（末影权杖已完成的混合 BEWLR 切换）。
5. 当前实现：
   - 外壳/静态模型：`src/main/resources/assets/irons_spells_addenda/models/item/evocation_staff.json`
     （当前是普通 3D JSON，需要改成 `builtin/entity` 外壳）；
   - 贴图：`src/main/resources/assets/irons_spells_addenda/textures/item/evocation_staff.png`
     （32×32，可以升级到 64×64）；
   - 生成器：`tools/generate_evocation_staff_assets.py`；
   - 物品类：`src/main/java/com/ironpatch/ironsspells/item/EvocationStaff.java`；
   - 客户端：`src/main/java/com/ironpatch/ironsspells/client/ClientSetup.java`；
   - 可参考的 BEWLR：`client/EnderScepterRenderer.java`、`client/EnderScepterEyeModel.java`、
     `client/EnderScepterClientExtensions.java`；
   - 校验：`tools/validate_assets.py`。
6. 美术 brief：[grimoire_staff.md](../../art_prompts/grimoire_staff.md) 与 [evocation_shared.md](../../art_prompts/evocation_shared.md)。
   注意：旧版粗略提示词曾把杖头写成合上的书；**以本提示词为准：杖头是打开的书，
   并且要改成混合 BEWLR。**

## 1. 目标

把当前静态法杖升级为混合 BEWLR：

- `evocation_staff.json`：`parent: "builtin/entity"`，只保留 `display`；不要 elements/textures；
- `evocation_staff_body.json`：静态 baked body：
  - 杖尾、杖身、握把、金箍/紫蓝金属箍、紫蓝金属托座、中央绿宝石、短链、
    打开书本的封面/封底/书脊/底部书页块；
  - **不包含**会动的书页/符文（这些由代码绘制）；
  - 无 `display`；坐标每个分量在 `[-16, 32]`；旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；UV 在 0–16 模型网格；
  - `texture_size: [64, 64]`（推荐；打开书本细节多，32×32 会糊）；
  - `gui_light: "front"`。
- 代码驱动部分（不进入 body JSON）：
  - 3–5 层可翻动的书页（page fan / page meshes），绕书脊旋转；
  - 6–12 个悬浮的金色/绿色符文或小页片；
  - 可选：短链轻微摆动、书本轻微上下浮动；
  - 不要做整把杖的缩放/旋转；body 完全静态。
- `EvocationStaffRenderer`（BEWLR）绘制 body + 代码驱动部分；
  `EvocationStaffPageModel` / `EvocationStaffRuneModel` 等自定义网格
  （参考 `EnderScepterEyeModel` 的顶点/面提交方式）。
- 杖头是**打开的书**：左右两页展开，米白书页、金色符文、金色书页角、品红书签；
  封面/封底为深紫皮革 + 金书角 + 中央祖母绿/金色奥术圆环（打开时可见于封面/封底/
  书脊/托座，不要挡住书页）；托座中央绿宝石、两侧短链、金环；
- 杖身：深色木、紫缠带、品红长丝带、银蓝杖尾。
- **直接写文件，不要只给图片/设计文字。**

## 2. 技术约束（必须遵守）

### 2.1 外壳 / body / 代码驱动

- `evocation_staff.json`：
  - `parent: "builtin/entity"`，只保留 `display`；不要加 elements/textures；
  - `display` 沿用现有 `ice_staff` 的视角/缩放，GUI 取景要能看清打开的书；
    可以沿用当前 `evocation_staff.json` 的 `display`（GUI 旋转 `[-13, 35, 65]` 左右）。
- `evocation_staff_body.json`：
  - **不要写 `display`**（外层 shell 负责取景，body 再加 display 会双重变换）；
  - 坐标每个分量必须在 `[-16, 32]`；
  - 元素旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；
  - `texture_size: [64, 64]`，贴图 `textures/item/evocation_staff.png`（64×64）；
  - `gui_light: "front"`。
- 代码驱动：
  - 书页/符文不要放进 body JSON；
  - 书页用独立的自定义网格，绕书脊旋转；页数 3–5；
  - 符文/小页片用自定义网格或四边形，6–12 个，全亮 `0xF000F0`；
  - 贴图可以单独一张 `textures/item/evocation_staff_pages.png`（32×32 或 64×64），
    也可以复用 body 图集的一个区域；
  - BEWLR 使用 `partialTick`；动画要克制：书页缓慢翻动/轻颤，符文上下浮动，
    链条轻摆；不要做整杖旋转/缩放；
  - `EvocationStaff.java` 的 `hasCustomRendering()` 返回 `true`；
  - `ClientSetup` 注册 BEWLR/client extension、body 额外模型
    （参考 `EnderScepterClientExtensions` 和 `EnderScepterRenderer.BODY_MODEL` 的注册方式）；
  - 不加 GeckoLib/新依赖；不改物品 ID/配方/进度/属性/右键行为/语言键。

### 2.2 打开书本的几何

- 书头约 8–10 宽、6–8 高、3–4 厚；左右两页各 3–4 宽，向两侧展开；
- 书页米白/象牙色，页边有 2–3 层；金色书页角；品红书签从书脊/页面中间垂下；
- 封面/封底深紫皮革 + 金书角 + 中央祖母绿/金色奥术圆环；打开时封面在书页两侧/背后；
- 书脊朝下卡在紫蓝金属托座；托座中央绿宝石、两侧短链、金环；
- 不要在书页上写可读拉丁/英文；用抽象金色符文/线条；
- 不要翅膀、羽毛、獠牙、蝴蝶；金属托座的叶形/翼形轮廓不要做成真正的鸟翼/羽毛；
- **杖头是打开的书，不是合上的书**；无名魔典物品本身才是合上的书。
- 书页/符文与 body 不能穿模：书页的旋转轴在书脊，符文在书页外侧/上方。

### 2.3 贴图 / 预览

- body 贴图 64×64（推荐）；page/rune 贴图 32×32 或 64×64；
- 生成器继续输出：
  - `docs/preview/evocation_staff_model.png`（BEWLR 近似合成，3/4 视角）；
  - `docs/preview/evocation_staff_firstperson.png`；
  - `docs/preview/evocation_staff_texture.png`（body 贴图放大）；
  - `docs/preview/evocation_staff_pages.png`（书页/符文贴图放大）；
  - 可选 `docs/preview/evocation_staff_gui_slot.png`。
- 离线预览只做静态近似；实际游戏内书页/符文由 BEWLR 绘制。

## 3. 颜色

- 书封面暗 `#1E1B24` / 主色 `#2A1B3D` / 亮 `#4B2A6B`；
- 金 `#A6771F` / `#D9A441` / `#F0C96A`；
- 祖母绿 `#1E8F55` / `#2FBF71` / `#7FE3A8`；
- 书页象牙 `#F2EDE4` / 阴影 `#CFC7BA`；
- 品红书签 `#C2185B` / `#E91E63`；
- 紫蓝奥术金属 `#3A2F5C` / `#5A4B8C` / `#8A7BC8`；
- 深色木 `#241C18` / `#3A2A20`；
- 银蓝杖尾 `#4A5670` / `#6A7A9A` / `#A8B6D0`。

## 4. 实施步骤

1. 阅读参考图、成功案例、代码驱动文档/当前生成器/BEWLR；
2. 修改生成器：shell、body（打开书本的封面/封底/书脊/底部书页块、托座、链条、杖身）、
   page/rune 贴图/网格、预览；
3. 新增/修改 `EvocationStaffRenderer`、`EvocationStaffPageModel`、`EvocationStaffRuneModel`
   （或等价的自定义网格类）；更新 `ClientSetup`、`EvocationStaff.hasCustomRendering`；
4. 生成并检查：shell/body 无 display、body 坐标/旋转/UV 合法、贴图尺寸正确、
   书页/符文不穿模；
5. 运行 `python tools\validate_assets.py`；不要自行构建最终 JAR，Lead 会构建；
6. 报告：改动文件、body 元素数/尺寸、page/rune 数量/动画幅度、验证输出、预览路径、
   未在客户端目视确认的点。

## 5. 验收标准

- `evocation_staff.json` 是 `builtin/entity` 外壳，只有 `display`；
- `evocation_staff_body.json` 无 `display`，坐标/旋转/UV 全部合法；
- 杖头是**打开的书**（不是合上的书），书页/符文/链条由代码驱动；
- 托座/木杖/缠带/丝带/银蓝杖尾符合参考图；
- 物品 ID/配方/进度/属性/右键行为/语言键不变；
- `validate_assets.py` 通过；
- 直接写文件，不要只给设计文字。
