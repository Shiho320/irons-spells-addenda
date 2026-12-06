# 验证与验收记录

> 本文集中记录构建、资源、模型、配方、属性和进度的验证结果，供发布前复核。
> 功能与物品说明见 [content.md](content.md)；美术 brief 见 [art-prompts.md](art-prompts.md)；
> 法杖代码驱动方案见 [irons_staff_models/code_driven_staff_models.md](irons_staff_models/code_driven_staff_models.md)。
>
> **1.0.0 命名迁移**：mod id / 资源命名空间从 `irons_spells_patch` 改为
> `irons_spells_addenda`，显示名改为「铁魔法：补遗 / Iron's Spells: Addenda」。
> 旧存档/旧命令中的 `irons_spells_patch:*` 不再有效；0.4.x 的历史构建记录保留旧命名空间。

## 当前构建

| 项目 | 值 |
| --- | --- |
| 构建产物 | `build/libs/irons_spells_addenda-1.21.1-1.0.0.jar` |
| 大小 | 208,536 字节 |
| SHA-256 | `e7f65f10c93ae6e8d507f9112f09184c1279b0fc81175fbfb1829934d219c413` |
| JAR 条目 | 212 |
| 构建环境 | JDK 21.0.3、Gradle 9.2.1、NeoForge 21.1.265 |
| 目标环境 | Minecraft 1.21.1、NeoForge 21.1.266、Iron's Spells 1.21.1-3.16.3 |

> 2026-12-06 基于新的双许可证元数据（`neoforge.mods.toml`）重新构建；上表为本次构建结果。

当前构建包含 0.4.0 的**末影权杖**：`builtin/entity` 外壳、44 元素 baked body、
代码驱动的 3×3×3 浮空末影之眼（`EnderScepterRenderer` / `EnderScepterEyeModel`，只做上下浮动）
和 16×16 眼睛贴图。

当前构建还包含 0.4.0 唤魔学派的**无名魔典 / 魔典法杖**：
无名魔典是普通 `Item`（不是法术书），使用 Iron's `template_spell_book_model` 的
`neoforge:separate_transforms` 模型 + 16×16 图标 + 64×64 皮肤；
魔典法杖是 `StaffItem`，混合 BEWLR：`builtin/entity` 外壳 + 53 元素静态 body +
64×64 body / page 图集 + 代码驱动的打开书页/符文/链条。

当前构建还包含 0.4.3 的**三把 AI 娘化彩蛋法杖**：
鲸汐法杖（`deepseek_staff`）、白龙应声杖（`gpt_staff`）、双星猫耳杖（`gemini_staff`）。
三把都是无学派 `StaffItem`，`builtin/entity` 外壳 + 64×64 baked body +
一个代码驱动全亮部件（蓝宝石 / 紫晶 + 短链 / 四角星），
加入 `#irons_spellbooks:staff`，不进 `#curios:spellbook`，也不进八学派收藏标签。
三把杖共享基底 **魔网杖胚**（`weave_staff_blank`）：`UNCOMMON` 材料，
不是 `StaffItem`、不能施法、不进 staff 标签；16×16 图标 + `item/generated` 模型。

`0.4.1` 新增**高位法印（High Seal）**：通过 NeoForge 全局战利品修饰符
`neoforge:add_table` 给高位唤魔者（Archevoker）追加专用战利品表，固定掉落 1 个，
不受抢夺影响；16×16 图标 + `item/generated` 模型。
同时新增**唤魔者魔典配方**（四角唤魔符文、三边奥术锭、中心无名魔典、顶部高位法印或不死图腾），
并把无名魔典接入 Iron's 的 `#irons_spellbooks:add_to_lectern_and_bookshelf`
和 `ILecternPlaceable` 讲台展开书渲染。

## 静态与资源验证

```powershell
python -B tools/validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.0.0.jar
python -B tools/validate_ender_scepter.py --jar build\libs\irons_spells_addenda-1.21.1-1.0.0.jar
python -B tools/validate_deepseek_staff.py
python -B tools/validate_gpt_staff.py
python -B tools/validate_gemini_staff.py
python -B tools/validate_weave_staff_blank.py
```

以上命令在当前构建上均通过：

- `validate_assets.py`：JSON / 模型链 / 模板 UV / 贴图尺寸 / 语言键 / 标签 / 配方 / 进度 /
  Curios 数据 / 客户端注册 / JAR 内容全部通过，JAR 共 212 个条目；
- `validate_ender_scepter.py`：末影权杖专项检查全部通过，包括：
  - `ender_scepter.json` 是 `builtin/entity` 外壳，没有自带几何/贴图；
  - `ender_scepter_body.json` 有 44 个元素、坐标落在 `[-16, 32]`、合法旋转、六面 UV，
    总长约 40.41 模型单位、握把约 1.52 单位；
  - body 使用 32×32 `ender_scepter.png`，浮空眼使用 16×16 `ender_scepter_eye.png`；
  - 外壳手部/地面/固定视角与 `ice_staff` 一致，GUI 缩放 0.72，轮廓长度接近其他法杖图标；
  - 眼睛只做 Y 轴上下浮动（±0.4 模型单位），没有缩放/旋转；
  - `EnderScepterRenderer` / `EnderScepterEyeModel` / `EnderScepterClientExtensions` 均在客户端包；
  - `hasCustomRendering`、body 额外模型注册、BEWLR 注册、配方、进度、标签、中英文名和
    `EnderScepter.TIER` 属性常量均在 JAR 中核对。
- `validate_deepseek_staff.py`：84 元素 body，总长 40.40、头宽 8.95；
  16×16 蓝宝石贴图、环心宝石网格、GUI 槽位、配方、staff 标签、中英语言、注册引用通过。
- `validate_gpt_staff.py`：71 元素 body，总长 40.23、总宽 10.80、握把 1.85；
  紫晶 8 面、摆动周期 72 tick、16×16 槽位在两个极值都可见、配方/标签/语言/注册引用通过。
- `validate_gemini_staff.py`：93 元素 body，总长 40.24、耳尖距 9.40、底座 3.4；
  24 面四角星、72 tick 周期、耳/星间隙 0.396–0.407、16×16 槽位 144 个半 tick 采样可见、
  配方/标签/语言/注册引用通过。
- `validate_weave_staff_blank.py`：16×16 硬切边图标、`item/generated` 模型、
  `A/S/W/M` 配方、三把 AI 杖的 `S` 键、注册/创造页/语言通过；魔网杖胚不在 staff 标签内。

`docs/irons_staff_models/` 中的 8 把原版法杖模型 + 1 个炽金杖身组件、11 张原版贴图也与
Iron's jar 逐字节比对一致；这是参考素材校验，不属于运行时资源。

## 1.0.0 重命名与最终构建

| 项 | 内容 |
| --- | --- |
| 旧显示名 / ID | 铁魔法：补漏 / Iron's Spells: Patch；`irons_spells_patch` |
| 新显示名 / ID | **铁魔法：补遗 / Iron's Spells: Addenda**；**`irons_spells_addenda`** |
| 版本 | `1.0.0` |
| JAR | `build/libs/irons_spells_addenda-1.21.1-1.0.0.jar`；208,536 字节 / 212 条目 / SHA-256 `e7f65f10c93ae6e8d507f9112f09184c1279b0fc81175fbfb1829934d219c413` |
| 改名范围 | `assets/irons_spells_addenda`、`data/irons_spells_addenda`、物品/配方/进度/战利品修饰符/标签/语言键、Java 主类 `IronsSpellsAddenda`、生成器与校验器 |
| 不变 | Java 包 `com.ironpatch.ironsspells`、mod 数值/配方材料/模型/行为 |
| 兼容性 | **breaking rename**：旧 `irons_spells_patch:*` 物品/命令在 1.0.0 中失效；旧存档物品会变成 invalid item |

**1.0.0 验证**

- `gradlew build` 通过，JAR 共 212 个条目；
- `validate_assets.py`、`validate_ender_scepter.py`、`validate_weave_staff_blank.py`
  和三把 AI 杖专项全部通过；
- 开发服务器 Mod List 显示 **铁魔法：补遗 1.0.0 (irons_spells_addenda)**；
  `Loaded 1539 recipes`、`Loaded 1496 advancements`；
- RCON 用新 ID 确认：
  - `weave_staff_blank` 显示名 **Weave Staff Blank**，不在 `#irons_spellbooks:staff` /
    `#curios:spellbook`（材料，不是法杖）；
  - `deepseek_staff` / `gpt_staff` / `gemini_staff` 显示名正确、均在 staff 标签、
    不在 spellbook 标签；
  - `wreath` 等旧物品在新命名空间下仍正常。
- 旧测试世界里的 `irons_spells_patch:*` 物品会报 invalid item，这是重命名后的预期结果；
  正式发布建议使用新世界，或用 1.0.0 的 ID 重新获取物品。
- 1.0.0 发布时 BEWLR 的客户端目视验收尚未完成；后续已完成，见「客户端与渲染」。

## 0.4.3 三把 AI 娘化彩蛋法杖（历史）

> 以下为 0.4.3 历史记录；1.0.0 保留了这些内容，但物品 ID 已迁移为
> `irons_spells_addenda`。0.4.3 当时实际使用旧命名空间 `irons_spells_patch`；
> 表中 ID 按 1.0.0 命名空间展示，旧版实际为 `irons_spells_patch:*`。

| 检查项 | 鲸汐法杖 | 白龙应声杖 | 双星猫耳杖 |
| --- | --- | --- | --- |
| ID | `deepseek_staff` | `gpt_staff` | `gemini_staff` |
| 稀有度/堆叠 | `RARE` / 1 / 防火 | 同左 | 同左 |
| 主手加成 | 最大法力 +100、回蓝 +25%、法强 +5% | 吟唱缩减 +15%、冷却缩减 +5% | 法强 +10%、法抗 +10%、移速 +10% |
| 战斗 | 5 / 1.0 | 5 / 1.0 | 5 / 1.0 |
| 外壳 | `builtin/entity`，只有 display | 同左 | 同左 |
| body | 84 元素，40.40 单位，64×64 图集 | 71 元素，40.23 单位，64×64 图集 | 93 元素，40.24 单位，64×64 图集 |
| 动态部件 | 环心蓝宝石 2.9×4.0×0.85，呼吸 ±4% | 紫晶 1.5×2.8×0.8 + 短链，绕银扣 ±5° | 四角星 4.2×4.2×0.9，浮动 ±0.15、呼吸 ±3% |
| 客户端 | `DeepseekStaffRenderer` / `DeepseekStaffGemModel` / `DeepseekStaffClientExtensions` | `GptStaffRenderer` / `GptStaffCrystalModel` / `GptStaffClientExtensions` | `GeminiStaffRenderer` / `GeminiStaffStarModel` / `GeminiStaffClientExtensions` |
| 标签 | `#irons_spellbooks:staff`，不在 `#curios:spellbook` | 同左 | 同左 |
| 配方 | 海洋之心 + 2 海晶碎片 + 2 青金石 + 鹦鹉螺壳 + **魔网杖胚** | 2 山羊角 + 白色羊毛 + 铁粒 + 紫水晶碎片 + **魔网杖胚** | 2 紫水晶碎片 + 海晶砂粒 + 2 金粒 + 2 粉红花簇 + 兔子脚 + **魔网杖胚** |
| 专项校验 | `validate_deepseek_staff.py` 通过 | `validate_gpt_staff.py` 通过 | `validate_gemini_staff.py` 通过 |

三把杖共享的基底：

| 检查项 | 魔网杖胚 / Weave Staff Blank |
| --- | --- |
| ID / 类型 | `weave_staff_blank`；普通 `Item`（材料），不是 `StaffItem`、不能施法 |
| 稀有度/堆叠 | `UNCOMMON` / 1；不进 `#irons_spellbooks:staff` |
| 配方 | `A/S/W/M`：奥术源质 + 线×2 + 木棍 + 紫水晶碎片 |
| 图标 | 16×16 硬切边；深色斜杆 + 空心银蓝环 + 紫水晶 + 线头 |
| 创造页 | 主创造页 + Iron's materials 页；不在 equipment 页 |
| 专项校验 | `validate_weave_staff_blank.py` 通过 |

- 三把杖的 body 坐标都在 `[-16, 32]`，旋转只用 0 / ±22.5 / ±45，六面 UV 齐全；
- 三把杖的手部/地面/固定视角沿用 `ice_staff`；GUI 统一 `rotation [0, 0, -45]`，
  缩放分别为 0.58 / 0.62 / 0.56，居中后与原版花环/魔典杖的 45° 取景一致；
  前后对照见 [ai_staff_gui_compare.png](preview/ai_staff_gui_compare.png)；
- 三把杖都是一把主手 `StaffItem` + 一个全亮动态部件，body 完全静态；
- 三把杖都没有进度/成就，也不加入任何 `school_staves/*` 标签；
- 以上为 0.4.3 当时的静态/构建校验；BEWLR 的客户端目视验收已在 2026-12-06 完成（见「客户端与渲染」）。

## 0.4.2 八学派收藏成就

| 检查项 | 结果 |
| --- | --- |
| 成就 | `eight_school_books` / `eight_school_staves`，均为 `frame: challenge`；parent 分别为 `spell_book_diamond`（附魔法术书）/ `staff_artificer`（匠师之杖） |
| 法术书判定 | 八学派 × 2 criterion：`inventory_changed` 与 `curios:equip_curio`；8 个 OR 组，支持背包/Curios 装备任一 |
| 法杖判定 | 八学派 × 1 个 `inventory_changed`；自然法杖标签同时接受花环手杖/落樱手杖 |
| 标签 | `school_books/*` 与 `school_staves/*` 共 16 个，`replace:false` |
| 名称 | 「魔法图书馆 / Magic Library」「万法皆通 / Master of All Magic」；中英文齐全 |
| 语义 | criterion 永久完成，支持分批收集，不要求八件同时在身上 |
| 物品映射 | 已按任务书确认（神圣=村庄书、末影=龙皮、火焰=焰金、神圣法杖=神圣十字） |
| 静态校验 | `validate_assets.py` 的 0.4.2 专项检查全部通过 |
| 设计/验收 | [achievements/0.4.2_eight_school_collections.md](achievements/0.4.2_eight_school_collections.md) |

> 0.4.3 历史包为 207,550 字节 / 212 条目 / SHA-256 `f18fcb7243f5e01ef7bdeadf0e979259208a80be33fa0c3b987c7cf2d13b8ac7`（旧命名空间）；
> 0.4.2 定稿包的历史数据为 146,337 字节 / 178 条目 / SHA-256 `d58bb9f98f7758f9a8bcbede52d523ff4dbb042d0677061c92c0aa1d32822340`；
> 0.4.1 定稿包的历史数据为 140,099 字节 / 158 条目 / SHA-256 `35e19d447868837c15298b5233324ce7caad5836d2e95ab777f45f69235c2924`。

## 0.4.1 高位法印（High Seal）

| 检查项 | 结果 |
| --- | --- |
| 物品 | `high_seal`，`RARE`、堆叠 64、防火；`HighSealItem` 只加 lore tooltip，不是 Curios / 护甲 / 法术书 |
| 掉落 | 全局修饰符 `neoforge:add_table` + 专用战利品表 `irons_spells_addenda:entities/high_seal_from_archevoker`；条件 `irons_spellbooks:archevoker` + `minecraft:killed_by_player`；1 次 roll、1 个物品、无抢夺函数 |
| 唤魔者魔典配方 | `RTR / AGA / RAR`：4 唤魔符文 + 3 奥术锭 + 1 高位法印/不死图腾 + 1 无名魔典 → `irons_spellbooks:evoker_spell_book` |
| 讲台/书架 | `NamelessGrimoireLecternRenderer` 以 HEAD 渲染 `nameless_grimoire_open`（GPT 64×64 皮书/书页，继承 open template 厚度），其他书委托原版；`ILecternPlaceable.getPages` 提供 `illageralt` 页面；普通右击提示，潜行右击直接取回且无动作栏提示 |
| 美术 | 16×16 图标、硬切边、透明背景；`item/generated` 模型；生成器 `tools/generate_high_seal_assets.py` |
| 创造页 | 主创造页 + Iron's materials 页均包含 `high_seal` |
| 无名魔典定位 | 材料/书本，不是装备、法术书或 Curios；主创造页 + Iron's materials 页，**不在 equipment 页** |
| 语言 | 中/英名称与 Calamity Chancellor lore tooltip 齐全 |
| 皇冠线 | 远期内容，不在 0.4.1 范围；高位法印先作为材料入库 |
| 静态校验 | `validate_assets.py` 的 `high_seal` / 配方 / 讲台 / 材料分类专项检查全部通过 |

- 100% 掉落逻辑目前只做战利品表/全局修饰符静态校验，未在服务端实际击杀 Archevoker 验证。
- 0.4.1 范围已完成；皇冠线为远期内容，客户端美术/模型目视验收仍待做。

## 0.4.0 唤魔学派（无名魔典 / 魔典法杖）

| 检查项 | 结果 |
| --- | --- |
| JAR 内容 | `NamelessGrimoire.class`、`EvocationStaff.class`、`EvocationStaffRenderer` / `EvocationStaffPageModel` / `EvocationStaffOrnaments` / `EvocationStaffClientExtensions`、两套模型/贴图、两条配方、两条进度齐全 |
| 无名魔典配方 | `LGL / EBE / LGK`：3 皮革 + 2 金锭 + 2 绿宝石 + 1 附魔书 + 1 墨囊 |
| 魔典法杖配方 | `" AI" / " SA" / "R  "`：2 奥术锭 + 无名魔典 + 长者手杖 + 唤魔符文 |
| 无名魔典行为 | `Item`、`UNCOMMON`、堆叠 1；不是 `SpellBook` / `CastingItem`，没有 `SpellContainer`，不在 `#curios:spellbook`；`use` 只发动作栏提示 |
| 魔典法杖属性 | `StaffTier`：+15% 唤魔法术强度、+5% 法术强度、+10% 法术冷却缩减；攻击加成 4.0（5）、攻速修正 -3.0（1.0）；`RARE`、防火 |
| 标签/姿态 | `#irons_spellbooks:staff` 含 `evocation_staff`；`EvocationStaffClientExtensions` 继承 `ClientStaffItemExtensions` 保留手臂姿态，并提供 BEWLR |
| 模型/贴图 | 无名魔典：`neoforge:separate_transforms` + Iron's `template_spell_book_model` + 16×16 图标 + 64×64 皮肤；魔典法杖：`builtin/entity` shell + 53 元素 body、64×64 body/pages 图集、代码驱动打开书页/符文/链条；GUI 旋转 `[0, 0, -45]`、缩放 0.58，打开的书页朝向 GUI 相机 |
| 进度 | `nameless_grimoire`（父 `staff_root`，`task`）、`evocation_staff`（父无名魔典，`goal`），均为 `inventory_changed` |
| 语言 | 中/英 item 名、tooltip、右键提示、进度标题/描述齐全 |
| 静态校验 | `validate_assets.py` 通过，0.4.0 最终包 137 条目；`validate_ender_scepter.py` 回归通过 |

- 新版美术已接入：无名魔典使用 Iron's 书本模板 + 64×64 皮肤；魔典法杖是打开的书 +
  混合 BEWLR（shell + body + 代码驱动书页/符文/链条）。
- 0.4.0 发布时尚未做客户端目视验收；BEWLR 书页/符文/链条动画、GUI/手持光照和附魔光效已在 2026-12-06 完成目视确认。
- 0.4.1 的唤魔者魔典配方、雕纹书架/讲台已实现；皇冠线仍待做。

## 0.3.2 模型验收（历史）

2026 年 11 月 29 日，**花环手杖**与**落樱手杖**通过 Minecraft Java 1.21.1 的模型解析、
离线视觉检查和 JAR 资源校验；当时未在游戏客户端实测持杖、光影和附魔效果。

| 交付项 | 验收结果 |
| --- | --- |
| 0.3.2 发布包 | 当时的大小 96,459 字节；当前构建已因 0.4.0 内容更新，见上方「当前构建」 |
| 验收基线 | 0.3.1 包，96,459 字节；模型解析和视觉验收基于该包 |
| 安装包完整性 | 81 个文件通过 CRC；24 个 Java 类和 56 个资源与构建输出逐字节一致 |
| 资源校验 | 主资源校验 433 项、末影权杖回归校验 64 项（当时） |

- 两杖共用 159 个杖身元素、842 个声明面；落樱的杖身和粒子材质解析到落樱贴图；
- 两套皮肤各有 128×128 杖身图集和 64×64 不透明晶体图集；透明掩膜逐像素一致；
- 晶体有 18 个顶点、32 个三角面、48 条共享边；22 个观察方向轮廓连续、无孔洞；
- 右手静止透视中，最宽可见切面上下底边夹角从 **10.88° 降至 0.00°**；
- 完整报告、清理记录与证据见 [staff_acceptance/README.md](staff_acceptance/README.md)
  和 [staff_acceptance/evidence/](staff_acceptance/evidence/README.md)。

## 配方、属性与进度验证

> 下列服务器 / RCON 记录来自 0.4.0 内容落地时的开发服务器验证；末影权杖后来切换为
> 混合 BEWLR 并正式定名时，本次没有重新启动服务器跑 RCON，BEWLR 只在客户端加载。
> 0.4.3 另做了一次开发服务器启动 + RCON 注册检查（见本节末尾）。
> 当前 JAR 的配方、进度、标签和语言名已由静态检查覆盖。

开发服务器（NeoForge 21.1.265）加载记录：

- `Loaded 1532 recipes`：0.2.1 新增神圣金锭 / 黄金十字架，0.2.2 新增花环 / 魔法花环，
  0.3.0 新增花环手杖，0.3.1 新增两条锻造台互转，0.4.0 新增末影权杖；
- `Loaded 1492 advancements`：天赐圣瑞 / 近战法师 / 物理超度、变出花田的魔法、秒速五厘米、
  终末加冕者，无父节点或解析错误；
- RCON 冒烟测试（`tools/smoke_test_server.py`）确认：
  - `copper_tome` / `thunder_spell_book` 显示名和法术容器正常，均在 `#curios:spellbook`；
  - `holy_cross` / `wreath_staff` / `sakura_wreath_staff` / `ender_scepter` 均在
    `#irons_spellbooks:staff`，且没有法术容器；
  - `ender_scepter` 的当前语言名为 **Ender Scepter**（静态检查；服务器记录见上方说明）；
  - 材料、花环、魔法花环的显示名和 Curios `head` 标签正常；
  - Wreath/Ender 的客户端渲染类都在 `client` 包，专用服务器不会加载。
- 0.3.0 花环手杖主手属性：+4 攻击伤害、-3.0 攻击速度、+15% 自然法术强度、+5% 法术强度、
  +20% 法力恢复；折算为 5.0 伤害 / 1.0 攻速；
- 0.4.0 末影权杖主手属性：+7 攻击伤害、-2.5 攻击速度、+15% 末影法术强度、+5% 法术强度、
  +10% 法术抗性、+10% 吟唱缩减；折算为 8 伤害 / 1.5 攻速；
- 神圣十字：+11 攻击伤害、-3.2 攻击速度、+15% 神圣法术强度、+5% 法术强度、+10% 吟唱缩减，
  主手时神圣打击等级 +1；近战/80 伤害两个自定义 criterion 可解析；
- 魔法花环：Curios `head` 槽返回 +5% 自然法术强度、+5% 受到治疗；
- 末影权杖配方在 Crafter 中实测产出 1 个 `irons_spells_addenda:ender_scepter`。

0.4.3 开发服务器（源码运行，启动时日志显示 `铁魔法：补漏 0.4.3`，旧名）另做了一次注册检查：

- `Loaded 1539 recipes`、`Loaded 1496 advancements`：新增的魔网杖胚配方和三把 AI 杖配方没有解析错误，
  也没有新增进度；
- RCON 逐把放入箱子后确认：
  - `weave_staff_blank` 能正常创建，显示名为 **Weave Staff Blank**；
  - 魔网杖胚不在 `#irons_spellbooks:staff`，也不在 `#curios:spellbook`（它是材料，不是法杖）；
  - `deepseek_staff` / `gpt_staff` / `gemini_staff` 三件都能正常创建；
  - 显示名分别为 **Whale-Tide Staff**、**Staff of the Answering Wyrm**、**Twin-Star Neko Staff**；
  - 三件都在 `#irons_spellbooks:staff`；
  - 三件都不在 `#curios:spellbook`（都不是法术书）。
- 旧测试世界里有一个已改名的 `irons_spells_addenda:ender_staff` 物品引用，服务端只记录一条
  `Tried to load invalid item` 警告；这是旧存档残留，和 0.4.3 新增内容无关。

## 客户端与渲染

> 2026-12-06 更新：混合 BEWLR 法杖（花环 / 落樱、末影权杖、魔典法杖、三把 AI 杖）
> 已完成游戏内目视验收；下面的条目是 1.0.0 发布时的待验收记录。

- **0.4.3 三把 AI 杖 BEWLR 未在游戏客户端目视实测**：当前只完成 body/贴图/槽位专项校验、
  离线预览和开发服务器 RCON 注册检查；蓝宝石呼吸、紫晶摆动、四角星浮动与
  GUI/手持光照、附魔光效建议进客户端确认。
- **末影权杖 BEWLR 未在游戏客户端目视实测**：当前只完成布局、资源、类打包和离线合成预览；
  浮动/呼吸/旋转动画与 GUI/手持光照建议进客户端确认。
- 花环手杖/落樱手杖的 BEWLR 和晶体网格此前也只做离线验证，未做完整客户端目视验收。
- 神圣十字、花环、材料、书本文本等资源检查为静态/软件渲染检查；最终观感以游戏内为准。
- 两本书暂无战利品表和 `UniqueSpellBook` 式法术预设；其它语言回退英文。
- Curios `head` 槽由 `player_head.json` 补充；若其它模组也开放 head 槽，Curios 会合并槽位。
- 花环佩戴高度按“上移 1 像素”处理，实际观感建议进游戏确认。

## 复现命令

```powershell
# 离线构建
$env:JAVA_HOME = 'C:\path\to\jdk-21'
.\gradlew.bat build --offline --no-daemon

# 静态检查
$jar = 'build\libs\irons_spells_addenda-1.21.1-1.0.0.jar'
python -B tools\validate_assets.py --jar $jar
python -B tools\validate_ender_scepter.py --jar $jar
python -B tools\validate_deepseek_staff.py
python -B tools\validate_gpt_staff.py
python -B tools\validate_gemini_staff.py
python -B tools\validate_weave_staff_blank.py
Get-FileHash -Algorithm SHA256 -LiteralPath $jar

# 花环/落樱代码模型检查
python -B tools\generate_wreath_staff_crystal.py --check
python -B tools\generate_sakura_staff_assets.py --check
python -B tools\preview_wreath_staff_crystal.py --verify
```

冒烟测试需要开发服务器和 RCON：把依赖 jar 复制到 `run/mods/`，在 `run/eula.txt` 写入
`eula=true`，在 `run/server.properties` 打开 RCON，然后：

```powershell
.\gradlew.bat runServer --offline
python tools\smoke_test_server.py
```

## 证据与相关文档

- 花环/落樱验收报告：[staff_acceptance/README.md](staff_acceptance/README.md)
- 验收证据与测量数据：[staff_acceptance/evidence/](staff_acceptance/evidence/README.md)
- Iron's 法杖参考模型：[irons_staff_models/README.md](irons_staff_models/README.md)
- 代码驱动法杖原理：[irons_staff_models/code_driven_staff_models.md](irons_staff_models/code_driven_staff_models.md)
- 美术 brief：[art-prompts.md](art-prompts.md)
- 末影权杖配方/设计记录：[ender_scepter/ender_scepter_recipe_ideas.md](ender_scepter/ender_scepter_recipe_ideas.md)
- 唤魔学派配方方案集：[evocation_staff/evocation_staff_recipe_ideas.md](evocation_staff/evocation_staff_recipe_ideas.md)
- 无名魔典 / 魔典法杖设计与实现记录：[evocation_staff/grimoire_staff_design.md](evocation_staff/grimoire_staff_design.md)
- 0.4.3 AI 杖设计与模型提示词：
  [deepseek](ai_chan_staff/deepseek/deepseek_staff_design.md) ·
  [gpt](ai_chan_staff/gpt/gpt_staff_design.md) ·
  [gemini](ai_chan_staff/gemini/gemini_staff_design.md)
- 0.4.3 中间材料选型：[ai_staff_intermediate_ideas.md](ai_chan_staff/ai_staff_intermediate_ideas.md)
- 魔网杖胚美术 brief：[art-prompts.md](art-prompts.md) 第 10 节
