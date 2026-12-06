# 给 GPT 的鲸汐法杖模型制作提示词（代码驱动 BEWLR）

> 状态：**0.4.3 已实装**；本文保留为模型制作提示词与接入记录。
> 当前实现见 [deepseek_staff_design.md](deepseek_staff_design.md) 与
> [preview/deepseek_staff_model.png](../../preview/deepseek_staff_model.png)。
> 最终 GUI 取景统一为 `[0, 0, -45]`、缩放 0.58；本文中的 0.70–0.72 是制作时的中间值。

你是一名熟悉 Minecraft Java 1.21.1、NeoForge 客户端渲染、Iron's Spells 和像素美术的
模组模型/代码工程师。请在工作区 `D:\Desktop\AI干活！\铁魔法：补遗` 里直接实现
**鲸汐法杖（Whale-Tide Staff，`irons_spells_addenda:deepseek_staff`）** 的代码驱动模型，
并完成让它在游戏内可见、可主手施法所需的最小接入。

完成后报告改动文件、body 长度/元素数、动态部件参数、验证结果、预览路径和未确认项。

> **本次只做这一把。** 另外两把 AI 杖（`gpt_staff`、`gemini_staff`）由各自的任务负责；
> 不要修改它们的文件，也不要改现有法杖（`ender_scepter`、`evocation_staff`、`wreath_staff`、
> `holy_cross` 等）的模型/数值/注册。
>
> 共享文件（`ModItems`、`ClientSetup`、`ModCreativeTabs`、`#irons_spellbooks:staff` 标签、
> 语言文件）**只追加本杖条目**，保留现有条目和顺序，不要重排或格式化其他人的内容。
> 如果发现同名条目已存在，先读现有实现，复用，不要重复注册。
> 三把杖建议按顺序接入，避免共享文件并发修改。

## 0. 必读参考

1. **美术图（造型、配色、部件位置的最高依据）**：
   [deepseek_staff.jpg](deepseek_staff.jpg)
   - 这是单张插画设定图，不是正交三视图；**不要按像素 1:1 放样**。
   - 如果当前会话无法读取图片，就按本文的文字规格和设计稿执行；
     不要凭印象增删部件。
   - 插画的头部（鲸尾 + 环）占全图约 35%，游戏内按下面的 40 单位规格做，
     头宽不要超过 9 单位；否则手持时会像扇子。

   ![鲸汐法杖美术图](deepseek_staff.jpg)

2. **设计稿**：[deepseek_staff_design.md](deepseek_staff_design.md)
   - 物品 ID、名称、属性、配方以设计稿为准。
   - **设计稿 §3 的造型描述是 Gemini 出图前的早期版本，与 JPG 冲突时以 JPG 为准**：
     - 设计稿里的「玛丽珍鞋杖尾」在 JPG 里不存在；JPG 的杖尾是
       **深蓝多面宝石坠 + 银色小锚**。
     - 设计稿里的「蓝白斜条纹握把」在 JPG 里是 **下段蓝白螺旋条纹 + 上段白色蕾丝包覆**。
     - JPG 的环是**素面蓝环**，没有设计稿里说的金色刻度/星点；不要加刻度。
     - JPG 的蝴蝶结下挂着**银色小铃**，右侧另挂**银色小鲸尾坠**；设计稿只写了铃。
   - 设计稿里的物品数据（属性、配方、语言键）仍然有效。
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

- `deepseek_staff.json`：`parent: "builtin/entity"`，只保留 `display`；
- `deepseek_staff_body.json`：静态 baked body，负责鲸尾、环、蝴蝶结、蕾丝领、
  杖身、螺旋下段、杖尾宝石与小锚；
- 代码驱动：**环心蓝宝石**（全亮、轻微呼吸），可选**小铃 + 鲸尾坠**轻摆；
- `DeepseekStaffRenderer` 绘制 body + 动态部件；
- `DeepseekStaffClientExtensions` 继承 `ClientStaffItemExtensions`，保留手臂姿态；
- 新物品接入：物品类、`ModItems`、`#irons_spellbooks:staff`、主创造页/装备页、
  中英语言键、3×3 配方、主手属性。

**本次不做**：进度/成就、音效、法术预设、法术书、粒子系统大改、另外两把 AI 杖。
**不要改设计稿、美术图、README、现有配方/进度**；只新增本杖的模型与接入文件。
**模型是验收重点；配方/属性是让物品可用的最小数据，不要求额外玩法。**

## 2. 造型规格（以 JPG 为准）

### 2.1 总体比例

| 项 | 目标 |
| --- | --- |
| body 总长 | **40.0–40.6** 模型单位 |
| 底部 / 顶部 | 底部 y≈-15.4（锚），顶部 y≈25.0（鲸尾尖） |
| 中轴 | x = z = 8；正面朝 +Z；左右以 x=8 对称 |
| 握把直径 | **1.5–1.7**；不要细于 1.3 |
| 杖头最宽 | **8.8–9.0**（鲸尾展开）；回声环外径 **7.4–7.8** |
| 头/尾厚度 | 鲸尾 1.0–1.3；环 0.8–0.9；蝴蝶结 1.2–1.4 |
| body 元素数 | 60–85 个较合适；细节优先靠贴图，不要用几百个盒子堆 |

**y 轴分段**（允许 ±0.5 微调，总长和头宽必须守住）：

| 部件 | y 范围 | 尺寸 / 备注 |
| --- | --- | --- |
| 银色小锚 | -15.4..-14.4 | 宽 1.6，银 + 金环；可略低于 -15 |
| 深蓝宝石杖尾 | -14.8..-12.4 | 宽 1.9，八面/梨形；银帽 |
| 金银箍环 | -12.4..-11.0 | 2–3 道，直径 1.9 |
| 蓝白螺旋下段 | -11.0..-5.5 | 直径 1.5；白 + 浅蓝螺旋 |
| 金色过渡箍 | -5.5..-5.0 | 一道金箍 |
| 藏青杖身 | -5.0..4.0 | 直径 1.55；3 个金色四瓣小花印 |
| 白色蕾丝上段 | 4.0..8.2 | 直径 1.55；下缘扇贝形 + 金箍 |
| 蕾丝领 | 7.4..9.8 | 直径 4.4；两层，每层 8 褶 |
| 大蝴蝶结 | 8.4..12.2 | 宽 4.6；藏青缎带 + 金边 |
| 银铃 / 鲸尾坠 | 7.0..8.6 | 铃 1.0；坠 1.3；挂链 0.8–1.2 |
| 回声环 | 10.9..18.7 | 外径 7.4–7.8，管 0.85 |
| 环心宝石 | 12.8..16.8 | 2.9 宽 × 4.0 高 × 0.85 厚 |
| 鲸尾基部小蓝结 | 18.2..19.6 | 宽 2.4 |
| 鲸尾 | 18.8..25.0 | 展开 8.8；两片镜像 |

### 2.2 从上到下

#### 2.2.1 鲸尾冠

- 两片镜像的鲸尾叶，中央有浅凹口；顶端尖、向外上方展开，整体像鲸鱼尾鳍。
- 每片用 **3 段盒子**折出上翘弧线，只用 0°/±22.5°/±45°；不要写 67.5°/90°。
- 尾叶顶面深藏青 `#232B4A`；腹面是浅蓝白 `#D9E6F5`，沿后缘有一条金色细边 `#C9A86A`；
  贴图里每片加 2–3 条白色鳍条，从根部放射到后缘。
- 中央尾柄宽 1.1–1.2，向下接环顶；尾柄与环顶之间系一个小号蓝结（`#7E9BD0`，金边），
  结宽 2.4，两条短飘带 1.4，是鳍根小蝴蝶结的缩小版。
- 不要做成鱼尾、海豚尾、牛角、龙翼；两片尾叶不要一高一低。

#### 2.2.2 回声环

- 八段式空心圆环：上/下/左/右四段直段 + 四个 45° 斜段；外径 7.4–7.8，管径 0.85，
  z 厚度 0.8–0.9；环面正对 +Z。
- 环体是**素面蓝环**：主色 `#7E9BD0`，内侧压暗 `#5C77A8`，外侧 1px 浅蓝高光
  `#A9C4E8`；**不要加金色刻度、星点、齿轮或表盘**——JPG 上是干净的蓝环。
- 环顶留一个小缺口给尾柄；环底与蕾丝领之间加一根 0.8 宽的**深蓝短颈**，藏在蝴蝶结后面，
  避免环看起来悬空。
- 环心宝石的 4 个金爪从环内缘伸到宝石边框；金爪宽 0.25，`#C9A86A`。

#### 2.2.3 环心宝石（代码驱动）

- 竖椭圆：宽 2.9、高 4.0、厚 0.85；中心 `(8.0, 14.8, 8.55)`。
- 主色 `#2F5FA8`，中间亮面 `#6FA3E8`，左上 1–2 个高光面 `#A9C9FF`；
  背面压暗到 `#24477E`；金边框 + 4 个金爪，爪尖略压住宝石边缘。
- **全亮渲染**（`0xF000F0` / `15728880`），呼吸缩放 ±4%，周期 2.4–3.2 秒；
  不做旋转、不悬浮、不脱离金爪。
- 宝石是动态部件，不要画进 body JSON；body 里只保留金爪/金边框，并给宝石留 0.1 的间隙。
- 自定义网格 8–12 面（上下锥台 + 中间棱柱）即可，不需要高面数。

#### 2.2.4 蝴蝶结、银铃与鲸尾坠

- 大蝴蝶结：宽 4.6、高 2.8–3.2、厚 1.2–1.4；两条环状结耳 + 中央结心 + 两条燕尾飘带
  （飘带垂到 y≈7.2）。藏青缎带 `#1F2A44`，边缘金色细线 `#C9A86A`；结心可嵌一颗
  0.8 的小蓝宝石。
- 银铃：直径 1.0，银 `#B9C4D4` + 金箍 `#C9A86A`；挂在结心下方 0.8 的细链上，
  铃口朝下；铃舌可以用 0.2 的小方块表示。
- 鲸尾坠：银色小鲸尾 1.3 宽，挂在右侧 1.2 的细链上（x≈9.4），y 7.0–8.2；
  这是 JPG 里铃右侧的银色小坠，不要漏。
- 蝴蝶结在蕾丝领前方（z≈9.0），蕾丝领在后方（z≈8.4），避免穿模。
- 可选动态：铃 + 鲸尾坠绕各自挂点轻摆 ±4°；如果实现成本高，保持静态也可，
  但要在报告里说明。宝石的动态是必做，铃/坠不是。

#### 2.2.5 蕾丝领

- 两层白色荷叶边：外层直径 4.4、内层 3.8；每层 8 个褶，褶高 0.5–0.7。
- 主色珍珠白 `#F6F8FC`，褶影 `#D8DEE9`；边缘 1px 香槟金细边 `#C9A86A`。
- 材质是女仆头饰/围裙的蕾丝，不是金属领；不要用灰色渐变。
- 领口正中可加一个 0.8 宽的藏青小结；如果和大蝴蝶结打架就删掉。

#### 2.2.6 杖身

- **白色蕾丝上段**：y 4.0–8.2，直径 1.55；白色/浅蓝白蕾丝纹理，下缘一圈扇贝形花边，
  底端一道金箍；和蕾丝领之间留 0.2 的暗缝，读作两件织物。
- **藏青杖身**：y -5.0..4.0，直径 1.55；深藏青漆木 `#232B4A`，竖向细木纹；
  3 个金色四瓣小花印（y≈-4.0、-0.5、3.0），每个 1.0 大；不要排满。
- **蓝白螺旋下段**：y -11.0..-5.5，直径 1.5；白色 `#F2F4F8` 与浅蓝 `#A9C7E8`
  相间的斜向螺旋条纹，条纹宽 0.7–0.9；上端金箍 `#C9A86A`，下端接金银箍环。
- 杖身中段可微微收细，但握把不要细于 1.3。

#### 2.2.7 杖尾

- 金银箍环：y -12.4..-11.0，2–3 道，直径 1.9；香槟金 + 银蓝交替。
- 深蓝宝石杖尾：y -14.8..-12.4，宽 1.9、厚 1.7；八面/梨形，主色 `#2A3550`，
  亮面 `#3E4A78`/`#6C82B8`；顶端一圈银帽。
- 银色小锚：y -15.4..-14.4，宽 1.6；锚环 + 短柄 + 两片锚爪，银色 `#B9C4D4`，
  锚环/柄上可有一点金色 `#C9A86A`；锚是 JPG 的识别点，不要省略。
- 杖尾整体是「宝石坠 + 小锚」，**不要做玛丽珍鞋**。

### 2.3 调色板

| 用途 | 色名 | 参考 hex |
| --- | --- | --- |
| 鲸尾顶面、藏青杖身、缎带暗部 | 深海藏青 | `#1F2A44` / `#232B4A` |
| 回声环主色 | 雾蓝 | `#7E9BD0` |
| 环内侧/暗面 | 深雾蓝 | `#5C77A8` |
| 鲸尾腹面、高光 | 浅鲸蓝 | `#A9C4E8` / `#D9E6F5` |
| 蕾丝/衬衫/螺旋白 | 珍珠白 | `#F6F8FC` |
| 蕾丝阴影 | 蕾丝影 | `#D8DEE9` |
| 金边、金箍、金爪、小花印 | 香槟金 | `#C9A86A` / `#E6CE96` |
| 宝石主色 | 深瞳蓝 | `#2F5FA8` |
| 宝石亮面/高光 | 宝石蓝 | `#6FA3E8` / `#A9C9FF` |
| 银铃、小锚、银帽 | 银蓝 | `#B9C4D4` / `#7C8CA6` |

> 金是浅香槟金，不是暖黄金；宝石是蓝宝石，不是紫水晶；整体禁用红、紫、橙。

### 2.4 贴图与图标

- body 图集：**64×64** PNG，透明背景；硬边像素风，1px 深色描边，
  不要把插画的柔和渐变直接缩小。
- 建议图块（可微调，但保持语义）：

| 图块 | 像素范围 | 内容 |
| --- | --- | --- |
| `shaft` | (0,0)–(8,24) | 藏青漆木竖纹 + 金线 |
| `lace` | (8,0)–(24,12) | 白蕾丝 + 褶影 + 金边 |
| `navy` | (24,0)–(36,12) | 缎带/小结/藏青暗部 |
| `gold` | (36,0)–(44,8) | 香槟金、金爪、金箍 |
| `silver` | (44,0)–(52,8) | 银蓝、铃、锚 |
| `fluke` | (0,24)–(24,40) | 鲸尾深藏青 → 浅蓝腹面 + 白鳍条 |
| `spiral` | (24,24)–(36,32) | 蓝白螺旋条纹 |
| `accent` | (36,24)–(44,32) | 金色四瓣小花、宝石边框 |

- 宝石单独一张 **16×16** `deepseek_staff_gem.png`，全亮渲染；
  贴图里画切面/高光，不要画外发光光晕，避免叠加过曝。
- **不需要单独的 16×16 物品图标**：GUI 由 BEWLR 的 3D 模型承担。
  JEI/预览如需图标，用生成器输出 `docs/preview/deepseek_staff_gui_slot.png`。

## 3. 技术约束（必须遵守）

### 3.1 外壳 / body

- `assets/irons_spells_addenda/models/item/deepseek_staff.json`：
  - `parent: "builtin/entity"`；
  - **只保留 `display`**，不要 elements/textures；
  - `display` 沿用 `ice_staff` 的手部/地面/固定视角；GUI 从 `[-13,128,65]` / 0.75
    起调，缩放到 **0.70–0.72** 并居中；如果竖向模型在 GUI 里超出槽位，
    再加 `[0, 0, -45]` 的 Z 旋转。
- `deepseek_staff_body.json`：
  - **不要写 `display`**（外层 shell 已经应用取景，body 再写会双重变换）；
  - 坐标每个分量必须在 `[-16, 32]`；
  - 旋转角只能是 **0 / ±22.5 / ±45**；
  - 每个元素六个面都要有 UV，texture 为 `#0`；
  - `texture_size: [64, 64]`；`gui_light: "front"`；
  - body 不包含宝石；铃/鲸尾坠可以静态放进 body，也可以做成动态小部件，但宝石必须单独。
- body 的总包围盒：y 从约 `-15.4` 到 `25.0`，总长 **≤40.6**；
  x 控制在 **3.4–12.6**（头宽 9），z 控制在 **5.5–10.5**，最厚处 ≤2.5。

### 3.2 动态宝石（必做）

- 自定义网格 `DeepseekStaffGemModel`（或等价的静态渲染辅助类）：
  - 8–12 个面，竖椭圆/棱柱，尺寸 2.9×4.0×0.85 模型单位；
  - 16×16 `deepseek_staff_gem.png`；全亮 `0xF000F0`；
  - 位置中心 `(8.0, 14.8, 8.55)`，渲染时除以 16 转成 block 单位；
  - 呼吸缩放 ±4%，周期 2.4–3.2 秒；只用 partial tick，不用 `System.currentTimeMillis()`；
  - 不旋转、不悬浮、不脱离金爪。
- 渲染器 `DeepseekStaffRenderer extends BlockEntityWithoutLevelRenderer`：
  - 参考 `EnderScepterRenderer`：构造器缓存 body baked model；
  - `renderByItem` 先 `translate(0.5,0.5,0.5)` 抵消原版平移；
  - GUI 用 `Lighting.setupForEntityInInventory()` + 全亮 + `endBatch()` +
    `setupFor3DItems()`；
  - 非 GUI 处理左右手 `ItemDisplayContext`；
  - 先 `itemRenderer.render(stack, context, leftHand, pose, buffer, light, overlay, body)`
    画 body；再 `translate(-0.5,-0.5,-0.5)` 回到 item 空间，按模型单位平移、
    `scale(1/16)` 后画宝石；
  - body 保留附魔光效；宝石全亮、不参与世界光照。
- `DeepseekStaff#hasCustomRendering()` 返回 `true`；
- `DeepseekStaffClientExtensions extends ClientStaffItemExtensions`，懒加载并缓存 renderer；
- **不要用 GeckoLib，不要引入新依赖。**

### 3.3 可选动态：铃 / 鲸尾坠

- 如果做：把铃 + 挂链 + 鲸尾坠做成一个小组，绕挂点（约 `(8.0, 8.9, 9.2)`）
  做 X/Z 各 ±4° 的轻摆，周期 3–4 秒；用 partial tick；全亮或正常光照均可（银色不需要全亮）。
- 如果不做：把铃/坠静态放进 body，报告里写明「铃/坠未做动态」。
- 宝石的动态不能省。

### 3.4 物品接入（新物品）

任务开始时代码中没有 `deepseek_staff`；现已注册并实装。以下保留为接入记录：
如果重跑，先搜索确认，已存在则复用，不要重复注册。

- 物品类 `src/main/java/com/ironpatch/ironsspells/item/DeepseekStaff.java`：
  - 继承 `StaffItem`；`hasCustomRendering()` 返回 `true`；
  - `TIER`：
    - `AttributeRegistry.MAX_MANA` +100.0，`Operation.ADDITION`；
    - `AttributeRegistry.MANA_REGEN` +0.25，`Operation.ADD_MULTIPLIED_BASE`；
    - `AttributeRegistry.SPELL_POWER` +0.05，`Operation.ADD_MULTIPLIED_BASE`；
    - 攻击伤害 `+4.0F`、攻速 `-3.0F`（工具提示显示 5 / 1.0）；
  - tooltip 键 `tooltip.irons_spells_addenda.deepseek_staff.desc`。
  - 如果 `ExtendedSwordItem.createAttributes` 对 `MAX_MANA` 这类非百分比属性不兼容，
    在物品类里单独追加这条修饰符，数值不变。
- `ModItems` 追加：
  - `deepseek_staff`，`Rarity.RARE`、`stacksTo(1)`、`fireResistant()`、
    `attributes(ExtendedSwordItem.createAttributes(DeepseekStaff.TIER))`。
- 标签：`data/irons_spellbooks/tags/item/staff.json` 追加
  `irons_spells_addenda:deepseek_staff`。
- 创造页：主创造页 + Iron's `spellbook_equipment` 页，各追加一个本杖条目。
- 语言：`zh_cn.json` / `en_us.json` 追加：
  - 名称：`鲸汐法杖` / `Whale-Tide Staff`；
  - tooltip：`鲸尾冠下嵌着一枚深海色的宝石；握住它时，潮声会替你把咒语想得更深。`
    / `A deep-sea gem lies beneath a whale-fluke crown. Hold it, and the tide will think the rest of the spell for you.`
- 配方：`data/irons_spells_addenda/recipe/deepseek_staff.json`，3×3：

```text
海晶碎片    海洋之心    海晶碎片
青金石      长者手杖    青金石
空          鹦鹉螺壳    空
```

  - `P` = `minecraft:prismarine_shard`，`H` = `minecraft:heart_of_the_sea`，
    `L` = `minecraft:lapis_lazuli`，`S` = `irons_spellbooks:graybeard_staff`，
    `N` = `minecraft:nautilus_shell`；pattern 为 `["PHP","LSL"," N "]`。
- 不做进度/成就；不要修改现有物品的配方或数值。

### 3.5 资源、生成器与预览

- 新增/修改：
  - `models/item/deepseek_staff.json`（shell）
  - `models/item/deepseek_staff_body.json`（body）
  - `textures/item/deepseek_staff.png`（64×64）
  - `textures/item/deepseek_staff_gem.png`（16×16）
  - `client/DeepseekStaffRenderer.java`
  - `client/DeepseekStaffClientExtensions.java`
  - `client/DeepseekStaffGemModel.java`（或等价）
  - `tools/generate_deepseek_staff_assets.py`
- 生成器参考 `tools/generate_ender_scepter_assets.py`：
  - 输出 shell/body/贴图/预览；body 用 `make_body_model()` 这类函数生成，
    不要只手写运行时 JSON 而忘记同步生成器；
  - 预览输出到：
    - `docs/preview/deepseek_staff_model.png`（3/4 视角，512×512）
    - `docs/preview/deepseek_staff_firstperson.png`
    - `docs/preview/deepseek_staff_texture.png`
    - `docs/preview/deepseek_staff_gem.png`
    - `docs/preview/deepseek_staff_gui_slot.png`
  - 可以复用 `tools/holy_cross_render.py` / `tools/gui_slot_preview.py` 的软件渲染。
- 注册：
  - `ClientSetup.registerAdditionalModels` 追加 `DeepseekStaffRenderer.BODY_MODEL`；
  - `ClientSetup.registerClientExtensions` 追加
    `event.registerItem(new DeepseekStaffClientExtensions(), ModItems.DEEPSEEK_STAFF.get());`
  - **不要**把这把杖加进通用 `staffPose` 列表；代码驱动杖使用自己的 extension。

## 4. 验收标准

- [ ] body 总长 **40.0–40.6**，底部 y≈-15.4，顶部 y≈25.0；握把直径 **1.5–1.7**；
      杖头最宽 **≤9.0**；包围盒在 `[-16,32]`。
- [ ] JPG 的部件都在：鲸尾冠、小蓝结、素面蓝环、金爪蓝宝石、大蝴蝶结、
      银铃、银色鲸尾坠、两层蕾丝领、白色蕾丝上段、藏青杖身 + 3 个金花印、
      蓝白螺旋下段、金银箍环、深蓝宝石杖尾、银色小锚。
- [ ] 宝石全亮、呼吸 ±4%，不旋转、不悬浮、不脱离金爪；body 完全静态
      （铃/坠可选动态）。
- [ ] `deepseek_staff.json` 是 `builtin/entity` 外壳，只有 display；
      `deepseek_staff_body.json` 无 display，坐标/旋转/UV 合法。
- [ ] GUI、第一/第三人称、地面、展示框不穿模、不超出槽位；附魔光效可见。
- [ ] 物品能在创造页取出、主手施法；标签/语言齐全；配方按设计稿接入
      （如未做，在报告中说明）。
- [ ] 没有修改另外两把 AI 杖或现有法杖的模型/数值/注册。
- [ ] `python tools\validate_assets.py` 通过（如新增检查，不要削弱现有检查）。

## 5. 实施顺序与报告

1. 读 JPG、设计稿、`code_driven_staff_models.md`、`EnderScepterRenderer` 和生成器；
2. 先写生成器，跑出 shell/body/贴图/预览；检查长度、头宽、握把直径；
3. 再写 renderer / client extension；确认宝石位置和金爪对齐；
4. 接入物品、标签、创造页、语言、配方；
5. 跑生成器与校验；可以跑 `gradlew build` 验证编译，但不要改版本号/发布最终 JAR；
6. 最终回复列出：
   - 新增/修改的文件；
   - body 元素数、实际包围盒/总长、握把直径、头宽；
   - 宝石的尺寸/中心/动画幅度；铃/坠是否动态；
   - 验证输出摘要；
   - 预览图路径；
   - 尚未在客户端目视确认的点。

完成后请直接在工作区写文件并汇报，不要只给设计文字。
