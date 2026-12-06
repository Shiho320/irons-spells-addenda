# 给 GPT 的末影权杖模型制作提示词

你是一名熟悉 Minecraft Java 1.21.1、Iron's Spells、NeoForge 客户端渲染和像素美术的
模组模型/代码工程师。请在工作区 `D:\Desktop\AI干活！\铁魔法：补遗` 里直接实现一版
**末影权杖（Ender Scepter）** 的混合 BEWLR 模型，完成后报告改动文件、验证结果和预览路径。

## 0. 必读参考

1. 美术参考图：[reference_ender_scepter_art.jpg](reference_ender_scepter_art.jpg)
   （长柄紫色权杖、金色箍环、紫色+白色的紫颂花花瓣状杖头、悬浮绿色末影之眼、浅色末地烛杖尾）。
2. 代码驱动法杖原理与混合方案：
   [irons_staff_models/code_driven_staff_models.md](../irons_staff_models/code_driven_staff_models.md)
   的 5.2 节（末影权杖已完成的混合切换）以及第 3 节 Pyrium 分析。
3. 当前正式美术 brief：[art-prompts.md](../art-prompts.md) 第 6 节。
4. 当前实现：
   - 外壳：`src/main/resources/assets/irons_spells_addenda/models/item/ender_scepter.json`
   - 静态 body：`src/main/resources/assets/irons_spells_addenda/models/item/ender_scepter_body.json`
   - body 图集：`src/main/resources/assets/irons_spells_addenda/textures/item/ender_scepter.png`
   - 眼睛贴图：`src/main/resources/assets/irons_spells_addenda/textures/item/ender_scepter_eye.png`
   - 生成器：`tools/generate_ender_scepter_assets.py`
   - BEWLR：`src/main/java/com/ironpatch/ironsspells/client/EnderScepterRenderer.java`
   - 眼睛网格：`src/main/java/com/ironpatch/ironsspells/client/EnderScepterEyeModel.java`
   - 校验器：`tools/validate_ender_scepter.py`

## 1. 目标

把当前末影权杖的 body 几何/贴图改成更贴近参考图的**细长、优雅、有机感**版本：

- 保留现有设计语言和功能：深紫/虚空色杖身、金色箍环、龙鳞/紫颂纹样、
  金色/紫色托座、悬浮的绿色末影之眼、浅色末地烛杖尾、`builtin/entity` 外壳 + baked body +
  代码驱动眼睛的混合结构。
- 参考图的主要特征：
  - 整体是一柄**长而细**的权杖，长度与其他法杖基本一致（约 40–42 模型单位）；
  - 深紫近黑的细杖身，金色/黄铜色箍环分段，握把下段有深色皮革/鳞片缠绕；
  - 杖头上段是**紫色紫颂花花瓣**层层叠起的托座；
  - 三片**紫色+白色的紫颂花花瓣**（白色是花瓣浅色边缘，不是象牙）从托座两侧和后方伸出，尖端向上/向外弯；
  - 中心悬浮一枚**绿色末影之眼**（绿色虹膜、黑色竖瞳、少量高光）；
  - 杖尾是末地烛浅米色的小尖头，带金色箍。
- 只做**末影之眼上下浮动**这一种动态效果；body 完全静态。

## 2. 技术与结构约束（必须遵守）

### 2.1 外壳 / body / 眼睛

- `ender_scepter.json` 继续保持 `parent: "builtin/entity"`，只保留 `display`；不要加 elements/textures。
- `ender_scepter_body.json` 是静态 body：
  - **不要写 `display`**（外层 shell 负责取景，body 再加 display 会双重变换）；
  - 坐标每个分量必须在 `[-16, 32]`；
  - 元素旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；
  - 使用 32×32 body 图集 `assets/irons_spells_addenda/textures/item/ender_scepter.png`；
  - `gui_light: "front"`，`texture_size: [32, 32]`。
- 眼睛继续由代码绘制：
  - `EnderScepterEyeModel` 的立方体保持 **3×3×3**（与炽金法杖浮空法球的最大层同尺寸）；
  - 16×16 `ender_scepter_eye.png`；可以按参考图重画，但必须保持绿色虹膜 + 黑色竖瞳可读；
  - 全亮 `0xF000F0`；body 保留附魔光效。

### 2.2 长度 / 粗细 / 位置

- body 总长保持约 **40–42** 模型单位（当前 40.8，接近冰霜法杖的 40）；
- 握把/杖身视觉上要更细：
  - 目标握把直径约 **1.8–2.0** 模型单位；
  - 杖身最细处约 **1.6–1.8**；
  - 不要做成短粗棒；
- 杖头（含紫颂花瓣）宽度约 **7–10** 模型单位；
- 眼睛中心保持在 body 托座口沿上方约 **0.8–1.0** 单位；
- `EnderScepterRenderer` 中眼睛位置常量、body 顶部托座位置要对齐；不要让花瓣或眼睛穿模。

### 2.3 动画（只做上下浮动）

修改 `EnderScepterRenderer`：

- 保留 partial tick；
- 只保留 **Y 轴上下浮动**：`Mth.sin(ticks * <合适频率>) * 约 0.35–0.5 模型单位`；
- **删除**当前实现中的缩放呼吸（pulse）和 Y 轴旋转（spin）；
- 眼睛继续全亮渲染；
- body 完全静态，不做任何动画。

### 2.4 不能改动的部分

- 物品 ID `irons_spells_addenda:ender_scepter`、配方、成就、语言键、属性数值保持不变；
- 不改 `EnderScepter.java` 的属性和 `hasCustomRendering`；
- 不改 `ClientSetup` 的注册结构，除非现有 BEWLR 结构确实需要修正；
- 不引入 GeckoLib 或新的依赖；
- 不把 `builtin/entity` 改回普通 JSON；
- 不删除/重命名现有公开类。

## 3. 模型设计建议

以下是建议做法，不是逐像素硬性规定；请以参考图的轮廓和气质为准，保持低多边形 Minecraft 像素风。

### 3.1 body 分段

从下到上：

1. **杖尾**：末地烛浅米色小尖头 + 金色箍环（约 1.5–2.0 高）；
2. **下段握把**：深紫近黑，细，直径 1.8–2.0，带深色皮革/鳞片缠绕；
3. **金箍**：2–4 道金/黄铜色箍环，间隔不等；
4. **中上段杖身**：深紫，略收细；贴图上有紫颂/龙鳞菱形纹理或小鳞片；
5. **杖头冠座**：深紫/紫色花瓣状托座，层层向上展开；
6. **紫颂花花瓣**：三片长花瓣，分别在左、右、后方；紫色主体 + 白色边缘，用 2–3 段盒子 + 合法旋转近似弯曲；
7. **中央托座口沿**：为悬浮眼睛留出 0.8–1.0 单位空隙；
8. **眼睛**：代码绘制，不进入 body JSON。

### 3.2 颜色

保持现有深紫 + 金 + 龙鳞色，并突出参考图的**紫色+白色紫颂花花瓣**层次：

- 虚空最深 `#0d0712`，深紫 `#2a1638` / `#3a1f4a`；
- 紫颂花瓣主体 `#6b3f8f` / `#a06bb0`，边缘浅色 `#d8d2c0` / `#f2ecd8`；
- 金 `#c68f25` / `#eebe53` / `#ffe594`；
- 龙鳞 `#3b1f4e` / `#5b3570`；
- 花瓣浅边/末地烛 `#d8d2c0` / `#f2ecd8` / `#fffbe8`；
- 眼睛深绿/亮绿见当前 `ender_scepter_eye.png`；黑色竖瞳。

### 3.3 body 图集

保持 32×32，可以调整/增加图块，但 UV 必须落在 0–16 模型网格；建议：

- 深紫杖身（竖向纹理/菱形鳞片）；
- 金箍（斜向硬边高光）；
- 深紫龙鳞/花瓣（多层叠片）；
- 紫颂花瓣白色边缘（冷白/米色，带暗边）；
- 末地烛（浅米色竖纹）；
- 握把皮革（深色 + 金线）。

### 3.4 预览

生成器需要继续输出：

- `docs/preview/ender_scepter_icon.png`（GUI 取景，256×256）；
- `docs/preview/ender_scepter_model.png`（3/4 视角，512×512）；
- `docs/preview/ender_scepter_gui_slot.png`（16 px 槽位）；
- `docs/preview/ender_scepter_texture.png`（body 贴图放大）；
- `docs/preview/ender_scepter_eye_texture.png`（眼睛贴图放大）。

预览可以用现有 `tools/holy_cross_render.py` 和 `tools/gui_slot_preview.py` 做 body + 眼睛的
离线合成（当前生成器已经这样做）；实际游戏内眼睛由 BEWLR 绘制。

## 4. 实施步骤

1. 阅读参考图和 `code_driven_staff_models.md` 5.2 节、当前生成器和 BEWLR；
2. 修改 `tools/generate_ender_scepter_assets.py`：
   - 重写 `make_body_model()` 的几何/UV；
   - 必要时调整 `make_texture()` / `make_eye_texture()` 和 TILES；
   - 保持 `make_shell_model()`、外壳 display、GUI 缩放（约 0.72）；
   - 继续生成预览；
3. 运行 `python tools\generate_ender_scepter_assets.py`；
4. 修改 `EnderScepterRenderer`：只保留眼睛上下浮动，删除 pulse/spin；
5. 必要时调整 `EnderScepterEyeModel` 的眼睛贴图/尺寸/位置（保持 3×3×3）；
6. 更新 `tools/validate_ender_scepter.py` 中因 body 元素数量/名称/握把宽度而变化的检查，
   但不要削弱坐标、旋转、六面、UV、长度等硬性检查；
7. 运行并报告：
   - `python tools\validate_ender_scepter.py`
   - `python tools\validate_assets.py`
   - 若需要，再用 `--jar` 检查构建产物；**不要自行构建最终 JAR**，Lead 会在你完成后构建；
8. 在最终回复中列出：
   - 修改/新增的文件；
   - body 元素数、长度、握把直径、眼睛尺寸/浮动幅度；
   - 验证输出摘要；
   - 预览图路径；
   - 仍未在游戏客户端目视确认的点。

## 5. 验收标准

- 新 body 从参考图能看出：**长细紫色杖身 + 金箍 + 紫白紫颂花瓣托座 + 三片长花瓣 + 浅色末地烛杖尾**；
- 眼睛是绿色、黑色竖瞳、3×3×3，悬浮在托座上方且不接触 body；
- 只做上下浮动，没有缩放/旋转；
- `ender_scepter.json` 仍是 `builtin/entity` 外壳；body 无 display；body 坐标/旋转/UV 全部合法；
- 长度约 40–42，握把明显比当前 2.2 更细（1.8–2.0）；
- `validate_ender_scepter.py` 和 `validate_assets.py` 通过；
- 不改变物品 ID、配方、成就、属性、语言键。

完成后请直接在工作区写入文件并汇报，不要只给设计文字。
