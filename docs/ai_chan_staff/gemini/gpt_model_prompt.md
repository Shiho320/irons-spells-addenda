# 给 GPT 的双星猫耳杖模型制作提示词（代码驱动 BEWLR）

> 状态：**0.4.3 已实装**；本文保留为模型制作提示词与接入记录。
> 当前实现见 [gemini_staff_design.md](gemini_staff_design.md) 与
> [preview/gemini_staff_model.png](../../preview/gemini_staff_model.png)。
> 最终 GUI 取景统一为 `[0, 0, -45]`、缩放 0.56；本文中的 0.68–0.72 是制作时的中间值。

你是一名熟悉 Minecraft Java 1.21.1、NeoForge 客户端渲染、Iron's Spells 和像素美术的
模组模型/代码工程师。请在工作区 `D:\Desktop\AI干活！\铁魔法：补遗` 里直接实现
**双星猫耳杖（Twin-Star Neko Staff，`irons_spells_addenda:gemini_staff`）** 的代码驱动模型，
并完成让它在游戏内可见、可主手施法所需的最小接入。

完成后报告改动文件、body 长度/元素数、动态部件参数、验证结果、预览路径和未确认项。

> **本次只做这一把。** 另外两把 AI 杖（`deepseek_staff`、`gpt_staff`）由各自的任务负责；
> 不要修改它们的文件，也不要改现有法杖（`ender_scepter`、`evocation_staff`、`wreath_staff`、
> `holy_cross` 等）的模型/数值/注册。
>
> 共享文件（`ModItems`、`ClientSetup`、`ModCreativeTabs`、`#irons_spellbooks:staff` 标签、
> 语言文件）**只追加本杖条目**，保留现有条目和顺序，不要重排或格式化其他人的内容。
> 如果发现同名条目已存在，先读现有实现，复用，不要重复注册。
> 三把杖建议按顺序接入，避免共享文件并发修改。

## 0. 必读参考

1. **美术图（造型、配色、部件位置的最高依据）**：
   [gemini_staff.jpg](gemini_staff.jpg)
   - 这是单张插画设定图，不是正交三视图；**不要按像素 1:1 放样**。
   - 如果当前会话无法读取图片，就按本文的文字规格和设计稿执行；
     不要凭印象增删部件。
   - 插画的头部（猫耳 + 四角星）约占全图 20–25%，游戏内按下面的 40 单位规格做，
     头宽不要超过 9.5 单位；否则手持时会像一把扇子。

   ![双星猫耳杖美术图](gemini_staff.jpg)

2. **设计稿**：[gemini_staff_design.md](gemini_staff_design.md)
   - 物品 ID、名称、属性、配方、调色板以设计稿为准。
   - **设计稿 §3 的结构表是出图前的版本，与 JPG 冲突时以 JPG 为准**：
     - 设计稿把杖尾写成「厚底靴箍 + 整根猫尾杖尾」；JPG 的底部是
       **黑紫圆盘底座 + 一圈蓝紫发光环**，猫尾从下段**侧面**卷出，不是整根杖尾。
     - JPG 的猫耳更大、更毛绒，内耳是粉白绒毛；星核心是**四角星棱镜 + 金色斜边框**。
     - JPG 的金色星链从领口斜绕到中段；设计稿的「腿环」在 JPG 里是
       深紫皮革束带 + 金扣 + 小星坠。
   - 设计稿的调色板、y 分段和物品数据仍然可用（按下面的 40 单位换算）。
3. **代码驱动原理**：
   [code_driven_staff_models.md](../../irons_staff_models/code_driven_staff_models.md)
   的 0–2、4、5.2、6 节。混合 BEWLR = `builtin/entity` 外壳 + baked body +
   代码驱动的发光/浮动部件。
4. **成功案例**：
   - [末影权杖模型提示词](../../ender_scepter/gpt_ender_scepter_model_prompt.md)
   - [魔典法杖模型提示词](../../evocation_staff/gpt_evocation_staff_model_prompt.md)
   - 代码：`client/EnderScepterRenderer.java`、`client/EnderScepterClientExtensions.java`、
     `client/EvocationStaffRenderer.java`、`client/ClientSetup.java`。
5. **原版法杖长度参考**（docs/irons_staff_models）：
   - `graybeard_staff`：y `-15..25`，**40** 单位；
   - `ice_staff`：y `-16..24`，**40** 单位；
   - `artificer_cane`：y `-15..24`，**39** 单位；
   - 本附属 `ender_scepter_body`：**40.41**；`wreath_staff_body`：**41.87**；
     `evocation_staff_body`：**38.23**。
   - **目标：body 总长 40–41 单位，底部 y≈-15，顶部 y≈25。**
6. **当前实现**：
   - `src/main/java/com/ironpatch/ironsspells/registry/ModItems.java`
   - `src/main/java/com/ironpatch/ironsspells/registry/ModCreativeTabs.java`
   - `src/main/java/com/ironpatch/ironsspells/client/ClientSetup.java`
   - `src/main/resources/data/irons_spellbooks/tags/item/staff.json`
   - 生成器样例：`tools/generate_ender_scepter_assets.py`
   - 校验：`tools/validate_assets.py`

## 1. 目标与范围

把这把杖做成和末影权杖/魔典法杖同规格的**混合 BEWLR**：

- `gemini_staff.json`：`parent: "builtin/entity"`，只保留 `display`；
- `gemini_staff_body.json`：静态 baked body，负责猫耳、领口/披肩、星链、皮革束带、
  红金宝石箍、白色螺旋缠带、圆盘底座、毛绒猫尾；
- 代码驱动：**四角星棱镜**（全亮、轻微上下浮动/呼吸），可选**猫尾**轻摆；
- `GeminiStaffRenderer` 绘制 body + 动态部件；
- `GeminiStaffClientExtensions` 继承 `ClientStaffItemExtensions`，保留手臂姿态；
- 新物品接入：物品类、`ModItems`、`#irons_spellbooks:staff`、主创造页/装备页、
  中英语言键、3×3 配方、主手属性。

**本次不做**：进度/成就、音效、法术预设、法术书、粒子系统大改、另外两把 AI 杖。
**不要改设计稿、美术图、README、现有配方/进度**；只新增本杖的模型与接入文件。
**模型是验收重点；配方/属性是让物品可用的最小数据，不要求额外玩法。**

## 2. 造型规格（以 JPG 为准）

### 2.1 总体比例

| 项 | 目标 |
| --- | --- |
| body 总长 | **40.0–41.0** 模型单位 |
| 底部 / 顶部 | 底部 y≈-15.0（底座），顶部 y≈25.0（猫耳尖） |
| 中轴 | x = z = 8；正面朝 +Z；猫尾在右侧 |
| 握把直径 | **1.5–1.7**；白缠段略粗 1.7–1.8 |
| 杖头最宽 | **9.0–9.5**（两耳尖距）；四角星 4.2–4.5 |
| 底座直径 | **3.2–3.5**（最底一圈）；高 3.6–4.0 |
| 厚度 | 猫耳 1.2–1.5；星 0.9–1.0；领口 1.8–2.2 |
| body 元素数 | 70–100 个较合适；毛绒/星链细节靠贴图，不要用几百个盒子 |

**y 轴分段**（允许 ±0.5 微调，总长和头宽必须守住）：

| 部件 | y 范围 | 尺寸 / 备注 |
| --- | --- | --- |
| 圆盘底座 | -15.0..-11.2 | 直径 3.2–3.5；黑紫 + 发光环 |
| 白色螺旋缠带 | -11.2..-6.8 | 直径 1.7–1.8；白/淡紫斜缠 |
| 金色宝石箍 | -6.8..-4.8 | 宽 2.0；红红金三颗宝石 |
| 深蓝紫杖身 | -4.8..12.8 | 直径 1.55；金色星链 + 皮革束带 |
| 领口/披肩 | 12.8..17.6 | 宽 6.4–7.0；深蓝紫 + 白紫袖片 |
| 猫耳 | 17.8..25.0 | 耳尖距 9.0–9.5；外紫内粉 |
| 四角星 | 18.4..22.8 | 4.2–4.5；中心 y≈20.6 |
| 猫尾 | -8.5..3.0 | 侧面卷出；粉紫渐变 |

### 2.2 从上到下

#### 2.2.1 猫耳

- 两支向外上方张开的立体猫耳，耳尖距 9.0–9.5；每支耳用 2–3 段盒子，
  外倾 22.5°；不要做成真正的猫头，只是耳形冠。
- 外耳廓薰衣草紫 `#8C6AE6`，亮面 `#A78BFA`，暗面 `#6D4FC4`；
  内耳柔粉 `#F29CD8`，亮部 `#F7B8E6`；耳缘有毛绒锯齿，用贴图表现，
  不要用几十个小三角堆。
- 左耳下段（x≈5.8，y 20.0–22.5）缠一圈深紫缎带 `#251F42`，
  打一个小蝴蝶结，结心一枚金色四角星发夹 `#E6C57A`（0.8–1.0）。
- 耳的根部接领口；耳与星之间留 0.3–0.6 的空隙，读作「星悬在双耳之间」。

#### 2.2.2 四角星棱镜（代码驱动）

- 中心 `(8.0, 20.6, 8.55)`；四角星宽/高 4.2–4.5，厚 0.9–1.0。
- 星形是**四个尖角的鸢形/菱形星**（上、下、左、右），不是五角星、不是普通菱形；
  金色斜边框 `#E6C57A` 宽 0.25–0.35，包住星芒。
- 星面是棱镜虹彩：左上/上尖 `#62C6FF`（青），中心 `#A67BFF`（紫），
  右下/下尖 `#F28CEB`（粉），中间可有白 `#F6F4FC` 高光；不同切面用 3–4 个色块，
  不要做成平滑渐变贴图。
- **全亮渲染**（`0xF000F0`），上下浮动 ±0.15 模型单位，缩放呼吸 ±3%，
  周期 3–4 秒；不做整圈旋转（会破坏四角星剪影）。
- 星是动态部件，不要放进 body；body 里只保留耳/领口，星可以「悬浮」，
  但不要离双耳太远（中心在耳间，边缘不超出耳尖）。
- 自定义网格建议：两层 45° 交叠的扁四棱锥/菱形棱柱 + 金色边框；
  8–16 个面即可，贴图 32×32 `gemini_staff_star.png`。

#### 2.2.3 领口与披肩

- y 12.8–17.6，宽 6.4–7.0；深蓝紫 `#251F42` 领口，金色滚边 `#E6C57A`；
  领面散落 4–6 颗金色小星（0.3–0.5）。
- 领口正中一枚金色五角星胸针（1.0–1.2），星下悬一颗紫色水滴宝石 `#A67BFF`（0.6）。
- 两侧白紫宽袖片：白色 `#F6F4FC` / 淡紫 `#D6CEEB`，向外下垂 4.0–4.5，
  边缘紫色滚边 `#8C6AE6`；不要做成完整袖子，只是两片短披肩。
- 领口包住杖身，背面也要有金边；不要只做正面薄片。
- 领口下缘接杖身，杖身从领口中心穿出。

#### 2.2.4 杖身、星链与皮革束带

- 深蓝紫杖身：y -4.8..12.8，直径 1.55；主色 `#251F42`，暗面 `#1B1633`，
  亮面 `#3A3160`；竖向细纹。
- **金色星链**：从领口下缘（y≈12.2）斜绕到 y≈3.0，6–8 个 0.3 的小链环 +
  4–5 颗 0.5 的金色小星；链子贴在杖身表面（z≈8.9），不要悬空太远。
- **深紫皮革束带**：y 1.0–2.4，宽 1.6–1.8，绕杖一圈；深紫 `#1B1633`，
  金色小方扣 `#E6C57A`；右侧垂一颗 0.5 的金色小星坠（x≈9.2，y 0.2–1.0）。
- 星链/束带是 body 的静态细节；不要做成动态（星核已经动了）。

#### 2.2.5 宝石箍

- y -6.8..-4.8，宽 2.0，金色 `#E6C57A` 箍；正面嵌 3 颗菱形宝石：
  左玫红 `#E6538C`、中玫红 `#E6538C`、右琥珀金 `#F5B841`；
  每颗 0.7–0.9，金色包边；背面可以只做金箍，不要重复三颗宝石。
- 这是「异色双瞳」在法杖上的转译，红红金三颗，不要改成蓝/绿。

#### 2.2.6 白色螺旋缠带

- y -11.2..-6.8，直径 1.7–1.8；白色 `#F6F4FC` 与淡紫 `#D6CEEB` 的斜向螺旋缠带，
  宽 0.8–1.0；可加 1–2 道极细的金/紫线。
- 缠带上下各接一道深紫/金箍，和宝石箍、底座分开。

#### 2.2.7 圆盘底座

- y -15.0..-11.2；黑紫 `#1B1633` 两层圆盘：上层直径 2.6，下层 3.4；
  底座边缘一圈淡紫 `#8C6AE6` 细边。
- 最底一圈是一道**蓝紫发光环** `#8A6BFF`（y≈-14.6），可以用：
  - 一个 0.15 厚的发光薄环（推荐，放在 body 里用亮色贴图）；
  - 或单独的全亮 mesh（如果简单）。
- 底座是「星靴/星盘」的转译，不是鞋；不要做鞋跟/鞋带。
- 底座要能平稳放在地面上，最底面 y=-15；不要悬空。

#### 2.2.8 毛绒猫尾

- 从下段杖身右侧（约 `(9.6, -8.5, 8.8)`）卷出，向右上方弯到
  `(10.8, 2.5, 9.2)`；3–4 段盒子，22.5°/45° 折线；不要穿过杖身/底座。
- 基部薰衣草紫 `#8C6AE6`，中段 `#A78BFA`，尾尖粉 `#F29CD8` / `#F7B8E6`；
  贴图做毛绒锯齿/蓬松边缘，不要做成光滑管子。
- 尾根直径 1.6–1.8，尾尖 1.2–1.4；整体宽度约 3.0，长度约 11–12。
- 尾巴是这把杖的重要剪影，放在右侧、略靠后（z≈8.8），不要被杖身完全挡住。
- 可选动态：绕尾根做 ±3° 的 Z 轴轻摆；如果实现成本高，保持静态，
  但要在报告中说明。四角星的动态是必做，尾巴不是。

### 2.3 调色板

| 用途 | 色名 | 参考 hex |
| --- | --- | --- |
| 轮廓、底座、皮革束带 | 深靛夜 | `#1B1633` |
| 杖身、领口、缎带 | 靛紫 | `#251F42` |
| 猫耳外侧、猫尾基部 | 薰衣草紫 | `#8C6AE6` |
| 耳亮面、尾巴中段 | 丁香紫 | `#A78BFA` |
| 内耳、尾尖 | 樱粉紫 | `#F29CD8` / `#F7B8E6` |
| 披肩/缠带白 | 星云白 | `#F6F4FC` |
| 白织物阴影 | 淡紫灰 | `#D6CEEB` |
| 四角星青 | 棱镜青 | `#62C6FF` |
| 四角星紫 | 棱镜紫 | `#A67BFF` |
| 四角星粉 | 棱镜粉 | `#F28CEB` |
| 金边/星链/扣 | 香槟金 | `#E6C57A` / `#F3DCA6` |
| 异瞳红/金 | 玫瑰红 / 琥珀金 | `#E6538C` / `#F5B841` |
| 底座发光环 | 星辉紫 | `#8A6BFF` |

> 整体是紫/白/青粉虹彩 + 香槟金；不要红橙大面积、不要绿色、不要暖黄金。

### 2.4 贴图与图标

- body 图集：**64×64** PNG，透明背景；硬边像素风，1px 深色描边；
  不要把插画的柔和渐变直接缩小。
- 建议图块：

| 图块 | 像素范围 | 内容 |
| --- | --- | --- |
| `ear` | (0,0)–(16,12) | 外耳紫 + 内耳粉 + 毛绒边 |
| `cape` | (16,0)–(32,12) | 深蓝紫领口 + 金边 + 小金星星点 |
| `white` | (32,0)–(44,12) | 白/淡紫袖片、缠带 |
| `gold` | (44,0)–(52,8) | 金边/星链/扣/星胸针 |
| `shaft` | (0,16)–(8,40) | 深蓝紫杖身 + 暗面 |
| `wrap` | (8,16)–(16,28) | 白/淡紫螺旋 |
| `tail` | (16,16)–(28,32) | 粉紫渐变 + 毛绒边 |
| `base` | (28,16)–(36,24) | 黑紫底座 + 发光环 |
| `gem` | (36,16)–(44,24) | 红/金宝石 + 金包边 |

- 四角星单独一张 **32×32** `gemini_staff_star.png`，全亮渲染；
  贴图里画青/紫/粉切面和金色边框高光，不要画外发光光晕。
- **不需要单独的 16×16 物品图标**：GUI 由 BEWLR 的 3D 模型承担。

## 3. 技术约束（必须遵守）

### 3.1 外壳 / body

- `assets/irons_spells_addenda/models/item/gemini_staff.json`：
  - `parent: "builtin/entity"`；
  - **只保留 `display`**，不要 elements/textures；
  - `display` 沿用 `ice_staff` 的手部/地面/固定视角；GUI 从 `[-13,128,65]` / 0.75
    起调，缩放到 **0.68–0.72** 并居中；如果竖向模型超出槽位，
    再加 `[0,0,-45]` 的 Z 旋转。
- `gemini_staff_body.json`：
  - **不要写 `display`**；
  - 坐标每个分量必须在 `[-16, 32]`；
  - 旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；
  - `texture_size: [64, 64]`；`gui_light: "front"`；
  - body 不包含四角星（动态）；猫尾如做动态也移出 body。
- body 总包围盒：y 从约 `-15.0` 到 `25.0`，总长 **≤41.0**；
  x 最宽不超过 **3.0–13.0**（头宽 9.5 + 尾巴右伸）；z 控制在 **5.5–11.0**。

### 3.2 动态四角星（必做）

- 自定义网格 `GeminiStaffStarModel`（或等价）：
  - 四角星棱镜，4.2×4.2×0.9 模型单位；金色边框 + 4 个星尖；
  - 32×32 `gemini_staff_star.png`；全亮 `0xF000F0`；
  - 中心 `(8.0, 20.6, 8.55)`；渲染时除以 16；
  - 上下浮动 ±0.15 单位，缩放呼吸 ±3%，周期 3–4 秒；用 partial tick 驱动，
    不要用 `System.currentTimeMillis()`；不旋转；
  - 星尖不能穿进猫耳；与耳根留 0.3–0.6 的空隙。
- 渲染器 `GeminiStaffRenderer extends BlockEntityWithoutLevelRenderer`：
  - 参考 `EnderScepterRenderer`：构造器缓存 body baked model；
  - `renderByItem` 先 `translate(0.5,0.5,0.5)` 抵消原版平移；
  - GUI 用 `Lighting.setupForEntityInInventory()` + 全亮 + `endBatch()` +
    `setupFor3DItems()`；
  - 非 GUI 处理左右手 `ItemDisplayContext`；
  - 先 `itemRenderer.render(...body)`，再 `translate(-0.5,-0.5,-0.5)`，
    按模型单位平移、`scale(1/16)` 画四角星；
  - body 保留附魔光效；星全亮。
- 可选猫尾动态：绕尾根 `(9.6, -8.5, 8.8)` 做 Z 轴 ±3° 轻摆，用 partial tick；
  如果做，尾巴必须从 body 移到自定义网格/ModelPart，并保持根部不脱节。不做也可。
- `GeminiStaff#hasCustomRendering()` 返回 `true`；
- `GeminiStaffClientExtensions extends ClientStaffItemExtensions`，懒加载并缓存 renderer；
- **不要用 GeckoLib，不要引入新依赖。**

### 3.3 物品接入（新物品）

任务开始时代码中没有 `gemini_staff`；现已注册并实装。以下保留为接入记录：
如果重跑，先搜索确认，已存在则复用，不要重复注册。

- 物品类 `src/main/java/com/ironpatch/ironsspells/item/GeminiStaff.java`：
  - 继承 `StaffItem`；`hasCustomRendering()` 返回 `true`；
  - `TIER`：
    - `AttributeRegistry.SPELL_POWER` +0.10，`Operation.ADD_MULTIPLIED_BASE`；
    - `AttributeRegistry.SPELL_RESIST` +0.10，`Operation.ADD_MULTIPLIED_BASE`；
    - `Attributes.MOVEMENT_SPEED` +0.10，`Operation.ADD_MULTIPLIED_BASE`；
      若 `ExtendedSwordItem.createAttributes` 对原版属性有兼容问题，
      在物品类里单独追加这一条修饰符，但数值不变；
    - 攻击伤害 `+4.0F`、攻速 `-3.0F`（工具提示显示 5 / 1.0）。
  - tooltip 键 `tooltip.irons_spells_addenda.gemini_staff.desc`。
- `ModItems` 追加：
  - `gemini_staff`，`Rarity.RARE`、`stacksTo(1)`、`fireResistant()`、
    `attributes(ExtendedSwordItem.createAttributes(GeminiStaff.TIER))`。
- 标签：`data/irons_spellbooks/tags/item/staff.json` 追加
  `irons_spells_addenda:gemini_staff`。
- 创造页：主创造页 + Iron's `spellbook_equipment` 页，各追加一个本杖条目。
- 语言：
  - 名称：`双星猫耳杖` / `Twin-Star Neko Staff`；
  - tooltip：`紫粉猫耳之间浮着一枚折射星光的四角棱镜；异色双瞳会替你平衡每一种学派的魔力。`
    / `A four-pointed prism floats between lavender cat ears; twin mismatched eyes balance the flow of every school.`
- 配方：`data/irons_spells_addenda/recipe/gemini_staff.json`，3×3：

```text
紫水晶碎片    海晶砂粒    紫水晶碎片
金粒          长者手杖    金粒
粉红花簇      兔子脚      粉红花簇
```

  - `A` = `minecraft:amethyst_shard`，`C` = `minecraft:prismarine_crystals`，
    `G` = `minecraft:gold_nugget`，`S` = `irons_spellbooks:graybeard_staff`，
    `P` = `minecraft:pink_petals`，`F` = `minecraft:rabbit_foot`；
    pattern 为 `["ACA","GSG","PFP"]`。
- 不做进度/成就；不要修改现有物品的配方或数值。

### 3.4 资源、生成器与预览

- 新增/修改：
  - `models/item/gemini_staff.json`（shell）
  - `models/item/gemini_staff_body.json`（body）
  - `textures/item/gemini_staff.png`（64×64）
  - `textures/item/gemini_staff_star.png`（32×32）
  - `client/GeminiStaffRenderer.java`
  - `client/GeminiStaffClientExtensions.java`
  - `client/GeminiStaffStarModel.java`（或等价）
  - `tools/generate_gemini_staff_assets.py`
- 生成器参考 `tools/generate_ender_scepter_assets.py`：
  - 输出 shell/body/贴图/预览；body 用生成器函数生成，不要只手写运行时 JSON；
  - 预览输出：
    - `docs/preview/gemini_staff_model.png`（3/4 视角，512×512）
    - `docs/preview/gemini_staff_firstperson.png`
    - `docs/preview/gemini_staff_texture.png`
    - `docs/preview/gemini_staff_star.png`
    - `docs/preview/gemini_staff_gui_slot.png`
  - 可以复用 `tools/holy_cross_render.py` / `tools/gui_slot_preview.py`。
- 注册：
  - `ClientSetup.registerAdditionalModels` 追加 `GeminiStaffRenderer.BODY_MODEL`；
  - `ClientSetup.registerClientExtensions` 追加
    `event.registerItem(new GeminiStaffClientExtensions(), ModItems.GEMINI_STAFF.get());`
  - **不要**把这把杖加进通用 `staffPose` 列表。

## 4. 验收标准

- [ ] body 总长 **40.0–41.0**，底部 y≈-15.0，顶部 y≈25.0；握把直径 **1.5–1.7**；
      头宽 **9.0–9.5**；包围盒在 `[-16,32]`。
- [ ] JPG 的部件都在：双猫耳（外紫内粉、毛绒边）、左耳紫蝴蝶结 + 金星发夹、
      四角星棱镜 + 金边框、深蓝紫星领 + 白紫披肩 + 金星胸针、
      金色星链、皮革束带 + 金星坠、红红金宝石箍、白色螺旋缠带、
      黑紫圆盘底座 + 蓝紫发光环、粉紫毛绒猫尾。
- [ ] 四角星全亮、轻微浮动/呼吸、不旋转、不穿猫耳；body 完全静态
      （猫尾可选动态）。
- [ ] `gemini_staff.json` 是 `builtin/entity` 外壳，只有 display；
      `gemini_staff_body.json` 无 display，坐标/旋转/UV 合法。
- [ ] GUI、第一/第三人称、地面、展示框不穿模、不超出槽位；附魔光效可见。
- [ ] 物品能在创造页取出、主手施法；标签/语言齐全；配方按设计稿接入
      （如未做，在报告中说明）。
- [ ] 没有修改另外两把 AI 杖或现有法杖的模型/数值/注册。
- [ ] `python tools\validate_assets.py` 通过（如新增检查，不要削弱现有检查）。

## 5. 实施顺序与报告

1. 读 JPG、设计稿、`code_driven_staff_models.md`、`EnderScepterRenderer` 和生成器；
2. 先写生成器，跑出 shell/body/贴图/预览；检查长度、头宽、底座直径；
3. 再写 renderer / client extension；确认四角星中心与双耳间距；
4. 接入物品、标签、创造页、语言、配方；
5. 跑生成器与校验；可以跑 `gradlew build` 验证编译，但不要改版本号/发布最终 JAR；
6. 最终回复列出：
   - 新增/修改的文件；
   - body 元素数、实际包围盒/总长、握把直径、头宽；
   - 四角星尺寸/中心/浮动幅度；猫尾是否动态；
   - 验证输出摘要；
   - 预览图路径；
   - 尚未在客户端目视确认的点。

完成后请直接在工作区写文件并汇报，不要只给设计文字。
