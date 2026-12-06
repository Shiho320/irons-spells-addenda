# 给 GPT 的白龙应声杖模型制作提示词（代码驱动 BEWLR）

> 状态：**0.4.3 已实装**；本文保留为模型制作提示词与接入记录。
> 当前实现见 [gpt_staff_design.md](gpt_staff_design.md) 与
> [preview/gpt_staff_model.png](../../preview/gpt_staff_model.png)。
> 最终 GUI 取景统一为 `[0, 0, -45]`、缩放 0.62；本文中的 0.68–0.72 是制作时的中间值。

你是一名熟悉 Minecraft Java 1.21.1、NeoForge 客户端渲染、Iron's Spells 和像素美术的
模组模型/代码工程师。请在工作区 `D:\Desktop\AI干活！\铁魔法：补遗` 里直接实现
**白龙应声杖（Staff of the Answering Wyrm，`irons_spells_addenda:gpt_staff`）** 的代码驱动模型，
并完成让它在游戏内可见、可主手施法所需的最小接入。

完成后报告改动文件、body 长度/元素数、动态部件参数、验证结果、预览路径和未确认项。

> **本次只做这一把。** 另外两把 AI 杖（`deepseek_staff`、`gemini_staff`）由各自的任务负责；
> 不要修改它们的文件，也不要改现有法杖（`ender_scepter`、`evocation_staff`、`wreath_staff`、
> `holy_cross` 等）的模型/数值/注册。
>
> 共享文件（`ModItems`、`ClientSetup`、`ModCreativeTabs`、`#irons_spellbooks:staff` 标签、
> 语言文件）**只追加本杖条目**，保留现有条目和顺序，不要重排或格式化其他人的内容。
> 如果发现同名条目已存在，先读现有实现，复用，不要重复注册。
> 三把杖建议按顺序接入，避免共享文件并发修改。

## 0. 必读参考

1. **美术图（造型、配色、部件位置的最高依据）**：
   [gpt_staff.jpg](gpt_staff.jpg)
   - 这是单张插画设定图，不是正交三视图；**不要按像素 1:1 放样**。
   - 如果当前会话无法读取图片，就按本文的文字规格和设计稿执行；
     不要凭印象增删部件。
   - 插画的龙头/双角约占全图 30%，游戏内按下面的 40 单位规格做，
     头/翼总宽不要超过 11.5 单位；否则手持时会像一把扇子。

   ![白龙应声杖美术图](gpt_staff.jpg)

2. **设计稿**：[gpt_staff_design.md](gpt_staff_design.md)
   - 物品 ID、名称、属性、配方以设计稿为准。
   - 设计稿的造型描述与 JPG 基本一致；细节冲突时以 JPG 为准（尤其是玫瑰在右角、
     紫晶挂在右角银扣、翅膀在银托下方）。
   - 设计稿只写了施法时间/冷却两条属性；攻击/攻速按标准施法杖 **5 / 1.0** 补。
3. **代码驱动原理**：
   [code_driven_staff_models.md](../../irons_staff_models/code_driven_staff_models.md)
   的 0–2、4、5.2、6 节。混合 BEWLR = `builtin/entity` 外壳 + baked body +
   代码驱动的发光/摆动部件。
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

- `gpt_staff.json`：`parent: "builtin/entity"`，只保留 `display`；
- `gpt_staff_body.json`：静态 baked body，负责双角、银托、玫瑰、翅膀、黑色编绳握把、
  深紫杖身、白色缠带、龙尾钩；
- 代码驱动：**右角垂下的紫晶 + 短链**（全亮、绕挂点轻摆）；
- `GptStaffRenderer` 绘制 body + 动态部件；
- `GptStaffClientExtensions` 继承 `ClientStaffItemExtensions`，保留手臂姿态；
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
| 底部 / 顶部 | 底部 y≈-15.0（钩尖），顶部 y≈25.0（角尖） |
| 中轴 | x = z = 8；正面朝 +Z；左右以 x=8 对称（玫瑰/紫晶略偏右） |
| 握把直径 | **1.7–1.9**；黑色编绳段略粗 |
| 头/翼总宽 | **10.5–11.5**（双角尖距 9.5–10.5；翼展 10.5–11.0） |
| 厚度 | 双角 1.2–1.5；翼膜 0.15–0.25；握把 1.8–2.0 |
| body 元素数 | 60–90 个较合适；翅膀不要用几十个薄片硬堆，细节靠贴图 |

**y 轴分段**（允许 ±0.5 微调，总长和头/翼宽必须守住）：

| 部件 | y 范围 | 尺寸 / 备注 |
| --- | --- | --- |
| 龙尾钩 | -15.0..-10.8 | 钩尖银，钩身深紫；3 片淡紫鳞 |
| 深紫杖身 | -10.8..-3.0 | 直径 1.7；两道白缠带 |
| 黑色编绳握把 | -3.0..6.0 | 直径 1.8–2.0；上下银环 |
| 银托/翼根 | 5.2..13.8 | 宽 3.2–3.6；Y 形银托 |
| 蝙蝠翼 | 5.2..11.8 | 翼展 10.5–11.0；淡紫翼膜 + 银骨 |
| 白玫瑰 | 14.8..17.8 | 直径 2.8–3.2；右角下段 |
| 紫晶 + 短链 | 17.8..21.5 | 晶 1.5×2.8；挂右角银扣 |
| 双角 | 13.0..25.0 | 角尖距 9.5–10.5；乳白 + 淡紫阴影 |

### 2.2 从上到下

#### 2.2.1 双角

- 两支向上外弯、再向内收的龙角；顶尖相对，角尖之间留 **1.2–1.8** 的空隙。
- 每支角用 **3–4 段盒子**折出弧线，只用 0°/±22.5°/±45°；不要写 67.5°/90°。
- 乳白主体 `#F2EDF7`，背光面压淡紫灰 `#B9AECB` / `#827993`；角尖最亮 `#FBF8FF`。
- 角根直径 1.5–1.7，向角尖收细到 0.5–0.7；不要做成牛角/羊角/恶魔角，
  也不要两支完全平行——中间要留出紫晶的位置。
- 右角上段（y≈21）套一个银色小扣 `#B9C4D4`，紫晶从扣下垂下来。

#### 2.2.2 银托

- y 11.2–13.8，宽 3.2–3.6，厚 1.8–2.2；做成 Y 形/三叉形银托，
  把两支角根包住；银色 `#B9C4D4`，暗面 `#7C8CA6`，少量高光 `#E3E8F0`。
- 银托下方接握把顶端的银环（y≈5.0–5.6），中间是可看见的黑色编绳握把。
- 玫瑰/紫晶的链条可以挂在银托或角根的小环上；不要让链条穿过角。

#### 2.2.3 白玫瑰

- 在**右角**下段、银托上方：x≈9.8–10.6，y 14.8–17.8，直径 2.8–3.2。
- 乳白/象牙 `#F7F3F8`，花瓣暗面 `#D9D2E2`，银灰折痕 `#A9A0B8`；
  3–4 层扁平的宽缎花瓣，彼此压住，中心略凹；不要做成真玫瑰花蕾或粉色玫瑰。
- 玫瑰下方可垂一条短银链（4–6 个 0.3 的小环），挂到银托；链是静态的，
  不要和紫晶的链条混在一起。

#### 2.2.4 紫晶与短链（代码驱动）

- 位置：右角银扣下方，晶体中心约 `(10.2, 19.8, 8.3)`；
  链从银扣（y≈21.2）垂到晶体顶部（y≈21.0），2–3 个 0.3–0.4 的银链环。
- 晶体：菱形双锥，宽 1.5、高 2.8、厚 0.8；主色 `#AD8AE1`，亮面 `#D9C2F7`，
  暗面 `#7E5BC4`，左上 1–2 个白高光；顶端银帽 + 小环。
- **全亮渲染**（`0xF000F0`），绕挂点做 **±5° 的 Z 轴摆动**（可选叠加 ±3° X 轴），
  周期 3–4 秒；不做整圈旋转、不做缩放呼吸（或只做 ±2% 的极轻呼吸）。
- **紫晶 + 2–3 个短链环做成一个动态组**，整组绕右角银扣（约 `(10.2, 21.2, 8.3)`）
  摆动；不要只让晶体摆而链条不动，否则会脱节。
- 自定义网格 8–12 面即可；16×16 `gpt_staff_crystal.png`。

#### 2.2.5 蝙蝠翼

- 从银托两侧向下外展开，y 5.2–11.8，总翼展 10.5–11.0；左右镜像。
- 每侧 3 片翼膜 + 银骨：翼膜浅藤紫 `#CDC1E2`，暗面 `#B6A6D6`，
  银骨/翼爪 `#B9C4D4`；下缘是扇贝形/尖角形，不要羽毛。
- 翼膜用 **0.15–0.25 厚的薄片**，不要零厚度（避免 z-fighting）；
  扇贝边画在贴图里，不要用几十个小三角形堆。
- 每侧翼骨 2–3 根：一根沿上缘、一根斜向翼尖、一根在翼根；
  翼尖可加 0.3 的小银爪。
- 翅膀不能挡住玫瑰/紫晶的正面视线；翼根在银托后方（z≈7.4），
  翼尖略向前（z≈8.2）。

#### 2.2.6 黑色编绳握把

- y -3.0..6.0，直径 1.8–2.0；黑色/近黑 `#1E1B24`，编绳高光 `#2E2836`。
- 贴图做斜向菱形编绳/皮条交叉；上下各一道银环 `#B9C4D4`（y≈5.2、y≈-2.8）。
- 握把是主要握持区，长度 8–9 单位；不要做成光滑黑柱，编绳纹理要清楚。
- 银托/翼根从握把顶端接出；不要用金饰，这把杖的金属是银/白，不是金。

#### 2.2.7 深紫杖身与白缠带

- y -10.8..-3.0，直径 1.7；深紫灰木 `#4A4058`，暗面 `#3A3244`，
  亮面 `#655B76`；可有轻微不规则/木纹，但不要弯折。
- 两道白色缠带 `#F6F3FA`：y≈-4.2 和 y≈-8.2，各 1.4–1.6 高，
  斜向缠绕 2–3 圈；缠带边缘可有淡紫阴影 `#D6CEEB`。
- 杖身下端接银色箍环（y≈-10.8），再接龙尾钩。

#### 2.2.8 龙尾钩

- y -15.0..-10.8；从杖身下端向前/向上回卷成钩，像白龙尾尖。
- 深紫木/鳞 `#3A3244` / `#4A4058`；钩尖包银 `#B9C4D4`，钩背有 3 片
  淡紫菱形鳞 `#B6A6D6`（各 0.6–0.8），从下往上排。
- 用 3–4 段盒子 + 45° 旋转做出回卷；钩尖不要超出 y=-15 太多，
  总长控制在 41 以内；不要做成镰刀/刀刃。

### 2.3 调色板

| 用途 | 色名 | 参考 hex |
| --- | --- | --- |
| 角主体、玫瑰亮面 | 乳白 | `#F2EDF7` / `#F7F3F8` |
| 角阴影、玫瑰暗面 | 淡紫灰 | `#B9AECB` / `#D9D2E2` |
| 翼膜 | 浅藤紫 | `#CDC1E2` / `#B6A6D6` |
| 银托、翼骨、链条、钩尖 | 银 | `#B9C4D4` / `#7C8CA6` / `#E3E8F0` |
| 编绳握把 | 近黑 | `#1E1B24` / `#2E2836` |
| 杖身、钩身 | 深紫灰木 | `#4A4058` / `#3A3244` / `#655B76` |
| 白缠带 | 冷白 | `#F6F3FA` |
| 紫晶 | 淡紫晶 | `#AD8AE1` / `#D9C2F7` / `#7E5BC4` |
| 白玫瑰折痕 | 银灰 | `#A9A0B8` |

> 金属是银/白，不要用暖金；整体保持乳白/淡紫/银/深紫，不要红、橙、绿。

### 2.4 贴图与图标

- body 图集：**64×64** PNG，透明背景；硬边像素风，1px 深色描边；
  不要把插画的柔和渐变直接缩小。
- 建议图块：

| 图块 | 像素范围 | 内容 |
| --- | --- | --- |
| `horn` | (0,0)–(16,16) | 乳白角 + 淡紫节缝 |
| `wing` | (16,0)–(32,16) | 浅藤紫翼膜 + 银骨边缘 |
| `silver` | (32,0)–(40,8) | 银托/银环/链条/钩尖 |
| `braid` | (40,0)–(48,16) | 黑色编绳/菱形皮条 |
| `shaft` | (0,16)–(8,40) | 深紫木纹 + 暗面 |
| `ribbon` | (8,16)–(16,24) | 白缠带 + 淡紫阴影 |
| `rose` | (16,16)–(32,32) | 白玫瑰花瓣 + 银灰折痕 |
| `scale` | (32,16)–(40,24) | 淡紫菱形鳞 |
| `accent` | (40,16)–(48,24) | 银扣/小环/高光 |

- 紫晶单独一张 **16×16** `gpt_staff_crystal.png`，全亮渲染；
  贴图画切面/高光，不要画外发光光晕。
- **不需要单独的 16×16 物品图标**：GUI 由 BEWLR 的 3D 模型承担。

## 3. 技术约束（必须遵守）

### 3.1 外壳 / body

- `assets/irons_spells_addenda/models/item/gpt_staff.json`：
  - `parent: "builtin/entity"`；
  - **只保留 `display`**，不要 elements/textures；
  - `display` 沿用 `ice_staff` 的手部/地面/固定视角；GUI 从 `[-13,128,65]` / 0.75
    起调，缩放到 **0.68–0.72** 并居中；如果朝向不理想，再加 `[0,0,-45]` 的 Z 旋转。
- `gpt_staff_body.json`：
  - **不要写 `display`**；
  - 坐标每个分量必须在 `[-16, 32]`；
  - 旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；
  - `texture_size: [64, 64]`；`gui_light: "front"`；
  - body 不包含紫晶和短链（动态）；玫瑰链可以静态放在 body。
- body 总包围盒：y 从约 `-15.0` 到 `25.0`，总长 **≤41.0**；
  x 最宽不超过 **2.2–13.8**（翼展 11.0）；z 控制在 **5.5–11.0**，最厚处 ≤2.5。

### 3.2 动态紫晶（必做）

- 自定义网格 `GptStaffCrystalModel`（或等价）：
  - 8–12 面菱形双锥，尺寸 1.5×2.8×0.8 模型单位；
  - 16×16 `gpt_staff_crystal.png`；全亮 `0xF000F0`；
  - 位置中心约 `(10.2, 19.8, 8.3)`，渲染时除以 16；
  - 绕挂点（约 `(10.2, 21.2, 8.3)`）做 Z 轴 ±5° 摆动，周期 3–4 秒；
  - 用 partial tick；不整圈旋转；不脱离银扣。
- 渲染器 `GptStaffRenderer extends BlockEntityWithoutLevelRenderer`：
  - 参考 `EnderScepterRenderer`：构造器缓存 body baked model；
  - `renderByItem` 先 `translate(0.5,0.5,0.5)` 抵消原版平移；
  - GUI 用 `Lighting.setupForEntityInInventory()` + 全亮 + `endBatch()` +
    `setupFor3DItems()`；
  - 非 GUI 处理左右手 `ItemDisplayContext`；
  - 先 `itemRenderer.render(...body)`，再 `translate(-0.5,-0.5,-0.5)`，
    按模型单位平移、`scale(1/16)` 画紫晶 + 短链；
  - body 保留附魔光效；紫晶全亮。
- **紫晶 + 2–3 个短链环是一个动态组**，整组绕右角银扣 `(10.2, 21.2, 8.3)` 摆动；
  银扣留在 body。链条顶端必须始终贴着银扣，摆动时不能脱离、不能穿过右角。
- 如果实现成本高，可以只做紫晶的极小幅摆动（±3°）并把链条静态放在 body，
  但此时摆动轴要放在链条下端，且必须在报告里说明；优先做整组摆动。
- `GptStaff#hasCustomRendering()` 返回 `true`；
- `GptStaffClientExtensions extends ClientStaffItemExtensions`，懒加载并缓存 renderer；
- **不要用 GeckoLib，不要引入新依赖。**

### 3.3 物品接入（新物品）

任务开始时代码中没有 `gpt_staff`；现已注册并实装。以下保留为接入记录：
如果重跑，先搜索确认，已存在则复用，不要重复注册。

- 物品类 `src/main/java/com/ironpatch/ironsspells/item/GptStaff.java`：
  - 继承 `StaffItem`；`hasCustomRendering()` 返回 `true`；
  - `TIER`：
    - `AttributeRegistry.CAST_TIME_REDUCTION` +0.15，`Operation.ADD_MULTIPLIED_BASE`；
    - `AttributeRegistry.COOLDOWN_REDUCTION` +0.05，`Operation.ADD_MULTIPLIED_BASE`；
    - 攻击伤害 `+4.0F`、攻速 `-3.0F`（工具提示显示 5 / 1.0）；
  - tooltip 键 `tooltip.irons_spells_addenda.gpt_staff.desc`。
- `ModItems` 追加：
  - `gpt_staff`，`Rarity.RARE`、`stacksTo(1)`、`fireResistant()`、
    `attributes(ExtendedSwordItem.createAttributes(GptStaff.TIER))`。
- 标签：`data/irons_spellbooks/tags/item/staff.json` 追加
  `irons_spells_addenda:gpt_staff`。
- 创造页：主创造页 + Iron's `spellbook_equipment` 页，各追加一个本杖条目。
- 语言：
  - 名称：`白龙应声杖` / `Staff of the Answering Wyrm`；
  - tooltip：`我问她，最后一个字该念多久。她解下一只耳坠，系在了我的杖上。`
    / `I asked her how long the last syllable should last. She unfastened an earring and tied it to my staff.`
- 配方：`data/irons_spells_addenda/recipe/gpt_staff.json`，3×3：

```text
山羊角      白色羊毛    山羊角
空          铁粒        紫水晶碎片
空          长者手杖    空
```

  - `G` = `minecraft:goat_horn`，`W` = `minecraft:white_wool`，
    `I` = `minecraft:iron_nugget`，`A` = `minecraft:amethyst_shard`，
    `S` = `irons_spellbooks:graybeard_staff`；pattern 为 `["GWG"," IA"," S "]`。
- 不做进度/成就；不要修改现有物品的配方或数值。

### 3.4 资源、生成器与预览

- 新增/修改：
  - `models/item/gpt_staff.json`（shell）
  - `models/item/gpt_staff_body.json`（body）
  - `textures/item/gpt_staff.png`（64×64）
  - `textures/item/gpt_staff_crystal.png`（16×16）
  - `client/GptStaffRenderer.java`
  - `client/GptStaffClientExtensions.java`
  - `client/GptStaffCrystalModel.java`（或等价）
  - `tools/generate_gpt_staff_assets.py`
- 生成器参考 `tools/generate_ender_scepter_assets.py`：
  - 输出 shell/body/贴图/预览；body 用生成器函数生成，不要只手写运行时 JSON；
  - 预览输出：
    - `docs/preview/gpt_staff_model.png`（3/4 视角，512×512）
    - `docs/preview/gpt_staff_firstperson.png`
    - `docs/preview/gpt_staff_texture.png`
    - `docs/preview/gpt_staff_crystal.png`
    - `docs/preview/gpt_staff_gui_slot.png`
  - 可以复用 `tools/holy_cross_render.py` / `tools/gui_slot_preview.py`。
- 注册：
  - `ClientSetup.registerAdditionalModels` 追加 `GptStaffRenderer.BODY_MODEL`；
  - `ClientSetup.registerClientExtensions` 追加
    `event.registerItem(new GptStaffClientExtensions(), ModItems.GPT_STAFF.get());`
  - **不要**把这把杖加进通用 `staffPose` 列表。

## 4. 验收标准

- [ ] body 总长 **40.0–41.0**，底部 y≈-15.0，顶部 y≈25.0；握把直径 **1.7–1.9**；
      头/翼总宽 **≤11.5**；包围盒在 `[-16,32]`。
- [ ] JPG 的部件都在：两支乳白龙角、银托、右角白玫瑰、右角银扣垂下的紫晶短链、
      一对淡紫蝙蝠翼、黑色编绳握把、深紫杖身 + 两道白缠带、3 片淡紫鳞的龙尾钩。
- [ ] 紫晶全亮、绕挂点 ±5° 摆动、不脱离银扣；body 完全静态；玫瑰链静态。
- [ ] `gpt_staff.json` 是 `builtin/entity` 外壳，只有 display；
      `gpt_staff_body.json` 无 display，坐标/旋转/UV 合法。
- [ ] GUI、第一/第三人称、地面、展示框不穿模、不超出槽位；附魔光效可见。
- [ ] 物品能在创造页取出、主手施法；标签/语言齐全；配方按设计稿接入
      （如未做，在报告中说明）。
- [ ] 没有修改另外两把 AI 杖或现有法杖的模型/数值/注册。
- [ ] `python tools\validate_assets.py` 通过（如新增检查，不要削弱现有检查）。

## 5. 实施顺序与报告

1. 读 JPG、设计稿、`code_driven_staff_models.md`、`EnderScepterRenderer` 和生成器；
2. 先写生成器，跑出 shell/body/贴图/预览；检查长度、头/翼宽、握把直径；
3. 再写 renderer / client extension；确认紫晶与右角银扣对齐；
4. 接入物品、标签、创造页、语言、配方；
5. 跑生成器与校验；可以跑 `gradlew build` 验证编译，但不要改版本号/发布最终 JAR；
6. 最终回复列出：
   - 新增/修改的文件；
   - body 元素数、实际包围盒/总长、握把直径、头/翼宽；
   - 紫晶尺寸/中心/挂点/摆动幅度；
   - 验证输出摘要；
   - 预览图路径；
   - 尚未在客户端目视确认的点。

完成后请直接在工作区写文件并汇报，不要只给设计文字。
