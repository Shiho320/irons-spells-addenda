# 内容明细：物品、配方、属性与成就

> 由旧版 README 的「模组内容」章节迁移而来，按版本从新到旧排列。
> 验证记录见 [validation.md](validation.md)，设计说明见 [design-notes.md](design-notes.md)，
> 版本历史见 [../CHANGELOG.md](../CHANGELOG.md)。返回 [README](../README.md)。

> 按版本从新到旧整理；每个物品下分别列出获取方式、属性、材质/模型与相关成就。
> 详细配方截图、模型预览和生成脚本见对应小节与本目录。

## 0.4.3 AI 娘化彩蛋法杖（已完成）

三把法杖都以社区 AI 娘化形象为设计主题，定位是**无学派彩蛋杖**：不占八学派主线，
不参与「万法皆通」的判定，也不新增进度/成就。三把都是 `StaffItem`、`RARE`、
堆叠 1、防火、可附魔，属性只在主手生效，均加入 `#irons_spellbooks:staff`，
并可在 3×3 工作台用共享的**魔网杖胚**改造获得。

| 法杖 | 物品 ID | 主手加成 | 战斗 |
| --- | --- | --- | --- |
| 鲸汐法杖 / Whale-Tide Staff | `deepseek_staff` | 最大法力值 +100、法力值恢复 +25%、法术强度 +5% | 5 / 1.0 |
| 白龙应声杖 / Staff of the Answering Wyrm | `gpt_staff` | 施法时间缩减 +15%、法术冷却缩减 +5% | 5 / 1.0 |
| 双星猫耳杖 / Twin-Star Neko Staff | `gemini_staff` | 法术强度 +10%、法术抗性 +10%、移动速度 +10% | 5 / 1.0 |

三把杖的模型都是混合 BEWLR：`builtin/entity` 外壳 + 64×64 baked body +
一个全亮代码驱动部件；body 长度按铁魔法原版法杖控制在 **40 单位**左右
（原版 `graybeard_staff` / `ice_staff` 均为 40，末影权杖 40.41）。
模型细节、动态部件和取景由 `ClientSetup` 注册的
`DeepseekStaffRenderer` / `GptStaffRenderer` / `GeminiStaffRenderer` 与各自的
`*StaffClientExtensions` 负责，不使用 GeckoLib。三把杖的 GUI 取景统一为
`rotation [0, 0, -45]`、缩放 0.58 / 0.62 / 0.56 并居中，与花环/魔典法杖的
45° 对角线一致，不再使用会让杖身竖起来的 3D 侧转。

![AI 杖 GUI 调整前后对比](preview/ai_staff_gui_compare.png)

### 魔网杖胚（Weave Staff Blank，`irons_spells_addenda:weave_staff_blank`）

> 物品介绍：「一张还没织完的魔网，等着被三句不同的咒语点亮。它还不是法杖。」

![魔网杖胚图标](preview/weave_staff_blank_icon.png)

- `UNCOMMON`、堆叠 1；**纯材料**，不是 `StaffItem`，不能施法，没有学派/属性/法术槽；
- 不进 `#irons_spellbooks:staff`；主创造页 + Iron's materials 页，不进装备页；
- 三把 AI 杖的共享基底：同一张魔网，三次微调；AI 三把杖的配方只把 `S` 键从
  长者手杖换成它，pattern 和主题材料都不变。

**合成**

```text
空          奥术源质    空
线          木棍        线
空          紫水晶碎片  空
```

- `irons_spellbooks:arcane_essence` ×1、`minecraft:string` ×2、
  `minecraft:stick` ×1、`minecraft:amethyst_shard` ×1；
- 产物：`irons_spells_addenda:weave_staff_blank` ×1。

### 鲸汐法杖（Whale-Tide Staff，`irons_spells_addenda:deepseek_staff`）

> 物品介绍：「鲸尾冠下嵌着一枚深海色的宝石；握住它时，潮声会替你把咒语想得更深。」

![鲸汐法杖 3D 预览](preview/deepseek_staff_model.png)

**获取/合成**

```text
海晶碎片    海洋之心    海晶碎片
青金石      魔网杖胚    青金石
空          鹦鹉螺壳    空
```

- `minecraft:heart_of_the_sea` ×1、`minecraft:prismarine_shard` ×2、
  `minecraft:lapis_lazuli` ×2、`minecraft:nautilus_shell` ×1、
  `irons_spells_addenda:weave_staff_blank` ×1；
- 产物：`irons_spells_addenda:deepseek_staff` ×1。

**模型**

- 84 元素 baked body，总长 **40.40**，头宽 8.95；64×64 body 图集；
- 鲸尾冠、素面蓝回声环、两层蕾丝领、藏青缎带结与银铃/鲸尾坠、白蕾丝上段、
  藏青杖身 + 金花印、蓝白螺旋下段、宝石杖尾 + 银色小锚；
- 环心蓝宝石（2.9×4.0×0.85）由 `DeepseekStaffRenderer` 全亮绘制，呼吸 ±4%；
  宝石不悬浮，金爪留在 body；
- 设计稿见 [deepseek_staff_design.md](ai_chan_staff/deepseek/deepseek_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](ai_chan_staff/deepseek/gpt_model_prompt.md)。

### 白龙应声杖（Staff of the Answering Wyrm，`irons_spells_addenda:gpt_staff`）

> 物品介绍：「我问她，最后一个字该念多久。她解下一只耳坠，系在了我的杖上。」

![白龙应声杖 3D 预览](preview/gpt_staff_model.png)

**获取/合成**

```text
山羊角      白色羊毛    山羊角
空          铁粒        紫水晶碎片
空          魔网杖胚    空
```

- `minecraft:goat_horn` ×2、`minecraft:white_wool` ×1、
  `minecraft:iron_nugget` ×1、`minecraft:amethyst_shard` ×1、
  `irons_spells_addenda:weave_staff_blank` ×1；
- 产物：`irons_spells_addenda:gpt_staff` ×1。

**模型**

- 71 元素 baked body，总长 **40.23**，双角/翼总宽 10.80；64×64 body 图集；
- 乳白双角、Y 形银托、右角白玫瑰与银扣垂下的紫晶短链、淡紫蝙蝠翼、
  黑色编绳握把、深紫杖身 + 两道白缠带、三片淡紫鳞的龙尾钩；
- 紫晶 + 短链为代码驱动组，绕右角银扣做 ±5° 摆动，全亮渲染；
- 设计稿见 [gpt_staff_design.md](ai_chan_staff/gpt/gpt_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](ai_chan_staff/gpt/gpt_model_prompt.md)。

### 双星猫耳杖（Twin-Star Neko Staff，`irons_spells_addenda:gemini_staff`）

> 物品介绍：「紫粉猫耳之间浮着一枚折射星光的四角棱镜；异色双瞳会替你平衡每一种学派的魔力。」

![双星猫耳杖 3D 预览](preview/gemini_staff_model.png)

**获取/合成**

```text
紫水晶碎片    海晶砂粒    紫水晶碎片
金粒          魔网杖胚    金粒
粉红花簇      兔子脚      粉红花簇
```

- `minecraft:amethyst_shard` ×2、`minecraft:prismarine_crystals` ×1、
  `minecraft:gold_nugget` ×2、`minecraft:pink_petals` ×2、
  `minecraft:rabbit_foot` ×1、`irons_spells_addenda:weave_staff_blank` ×1；
- 产物：`irons_spells_addenda:gemini_staff` ×1。

**模型**

- 93 元素 baked body，总长 **40.24**，双耳尖距 9.40；64×64 body 图集；
- 薰衣草紫外耳 + 粉色内耳、左耳紫蝴蝶结 + 金星发夹、四角星棱镜、
  深蓝紫星领 + 白紫披肩 + 金星胸针、金色星链、皮革束带 + 星坠、
  红红金宝石箍、白色螺旋缠带、黑紫圆盘底座 + 发光环、粉紫毛绒猫尾；
- 四角星（4.2×4.2×0.9）由 `GeminiStaffRenderer` 全亮绘制，上下浮动 ±0.15、
  呼吸 ±3%，不旋转；
- 设计稿见 [gemini_staff_design.md](ai_chan_staff/gemini/gemini_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](ai_chan_staff/gemini/gpt_model_prompt.md)。


## 0.4.2 八学派收藏成就

- 两个**挑战级**成就：
  - `irons_spells_addenda:eight_school_books`：**魔法图书馆 / Magic Library**，
    位于附魔法术书成就（`spell_book_diamond`）之后；
  - `irons_spells_addenda:eight_school_staves`：**万法皆通 / Master of All Magic**，
    位于匠师之杖成就（`staff_artificer`）之后。
- 法术书同时认**物品栏**与 **Curios spellbook 槽**（每学派 inventory OR equip）；
  法杖认物品栏；每条 criterion 永久完成，因此支持分批收集。
- 八学派：火焰、冰霜、闪电、神圣、末影、鲜血、唤魔、自然。
- 物品表、JSON 结构、Curios 判定与验收：
  [0.4.2 八学派收藏成就](achievements/0.4.2_eight_school_collections.md)。

## 0.4.1 高位法印 / 唤魔者魔典

### 高位法印（High Seal，`irons_spells_addenda:high_seal`）

> 物品介绍：「灾厄宰相授予最优秀唤魔者的奖章，蕴藏着极强的唤魔法力。」

**获取**

- 仅玩家击杀**高位唤魔者**（`irons_spellbooks:archevoker`）时固定掉落 **1 个**；
- 通过 NeoForge 全局战利品修饰符 `neoforge:add_table` 追加专用战利品表；
  固定 1 个，不受抢夺附魔影响；条件为 `irons_spellbooks:archevoker` + `minecraft:killed_by_player`，
  非玩家击杀不掉；
- 不需要额外掉落物或头颅。

**属性/用途**

- `Rarity.RARE`、堆叠 64、防火；纯材料，不是 Curios / 护甲 / 法术书，不给玩家属性；
- 0.4.1 已接入：作为**唤魔者魔典**（`irons_spellbooks:evoker_spell_book`）合成材料之一；
- 后续皇冠线的材料之一；
- 设定：灾厄宰相授予高位唤魔者的奖章，解释高位唤魔者为什么能极大增幅唤魔法术；
  物品本身只是奖章/法印，不直接给玩家 buff。

**材质与模型**

- 16×16 图标 + `item/generated` 模型；贴图 `textures/item/high_seal.png`；
- 初版生成器 `tools/generate_high_seal_assets.py`；预览 `docs/preview/high_seal_icon.png`；
- 初版造型：八角形黑石牌 + 厚旧金边 + 金色异文字符 +
  中央大祖母绿 + 右侧小绿宝石 + 顶部紫色多面宝石/环扣 + 金色冠齿；
- 设计参考：[Gemini 高位法印概念图](evocation_staff/reference_high_seal_art.jpg)；
- 正式美术 brief：[art-prompts.md](art-prompts.md) 第 9 节；
- 暂无成就/进度；皇冠线为远期内容，不在 0.4.1 范围。

![高位法印图标](preview/high_seal_icon.png)

### 唤魔者魔典合成

工作台 3×3：

```
唤魔符文   高位法印/不死图腾   唤魔符文
奥术锭     无名魔典            奥术锭
唤魔符文   奥术锭              唤魔符文
```

- `irons_spellbooks:evocation_rune` 唤魔符文 ×4（四角）
- `irons_spellbooks:arcane_ingot` 奥术锭 ×3（左、右、下）
- 顶部：`#irons_spells_addenda:evoker_spell_book_top`，包含
  `irons_spells_addenda:high_seal` **或** `minecraft:totem_of_undying`
- 中心：`irons_spells_addenda:nameless_grimoire` ×1
- 产物：`irons_spellbooks:evoker_spell_book` ×1

配方文件：`data/irons_spells_addenda/recipe/evoker_spell_book.json`；
顶部二选一标签：`data/irons_spells_addenda/tags/item/evoker_spell_book_top.json`。
高位唤魔者原本的稀有魔典掉落仍然保留，合成是另一条获取路线。

![唤魔者魔典配方](evocation_staff/reference_evoker_spell_book_recipe.png)

### 讲台 / 雕纹书架

- 无名魔典已加入 Iron's 的 `#irons_spellbooks:add_to_lectern_and_bookshelf`，
  原版 `#minecraft:bookshelf_books` / `#minecraft:lectern_books` 会引用该标签；
- 讲台上的无名魔典与铁魔法法术书共用展开模型。左右书页各翘起 22.5°，封皮和页上的符号使用无名魔典的配色。
  [物品模型](../src/main/resources/assets/irons_spells_addenda/models/item/nameless_grimoire_open.json) ·
  [64×64 贴图](../src/main/resources/assets/irons_spells_addenda/textures/item/nameless_grimoire_open.png) ·
  [讲台对照预览](preview/nameless_grimoire_open_model.png)
- 无名魔典实现 `ILecternPlaceable`，`getPages` 返回 `illageralt` 字体的不可读页面；
- 普通右击放有无名魔典的讲台会提示「你无法解读书上的文字……」；
- 潜行右击会**直接取回无名魔典**，不打开讲台界面，也不发动作栏提示；
- 雕纹书架：使用无名魔典现有的 `item/generated`/书本模型和标签放置；
- 早期独立讲台模型的设计稿：
  [gpt_nameless_grimoire_lectern_model_prompt.md](evocation_staff/gpt_nameless_grimoire_lectern_model_prompt.md)；
- 旧 64×32 讲台纹理只作为历史参考，当前渲染路径不使用。

## 0.4.0 末影学派：末影权杖

### 末影权杖（Ender Scepter，`irons_spells_addenda:ender_scepter`）

> 物品介绍：「一把细长的深紫色权杖，紫白紫颂花瓣托着悬浮末影之眼。」

**属性（主手）**

| 属性 | 数值 |
| --- | --- |
| 末影法术强度 | +15% |
| 法术强度 | +5% |
| 法术抗性 | +10% |
| 法术吟唱缩减 | +10% |
| 攻击伤害 | 8 |
| 攻击速度 | 1.5 |

`Rarity.EPIC`、堆叠 1、防火、可附魔；使用 `StaffTier` + `ExtendedSwordItem.createAttributes(...)`，
全部作用于 `MAINHAND`。攻击伤害 8 = 玩家基础 1 + 物品 `+7`；攻击速度 1.5 = 玩家基础 4.0 + 物品 `-2.5`。

**获取/合成**

工作台 3×3：

```
空        紫颂花        末影之眼
龙鳞      匠师之杖      紫颂花
末地烛    龙鳞          空
```

- `minecraft:chorus_flower` ×2
- `minecraft:ender_eye` ×1
- `irons_spellbooks:dragonskin` ×2
- `irons_spellbooks:artificer_cane` ×1
- `minecraft:end_rod` ×1
- 产物：`irons_spells_addenda:ender_scepter` ×1

配方文件：`data/irons_spells_addenda/recipe/ender_scepter.json`。
龙鳞来自末影龙、紫颂花来自末地外岛，因此正常流程需要先进入末地、击败末影龙并到达外岛。

**材质与模型**

- 外壳：`models/item/ender_scepter.json`，`parent: "builtin/entity"`，只有 `display`；
- 静态 body：`ender_scepter_body.json`，44 个元素，32×32 贴图 `textures/item/ender_scepter.png`，
  总长约 **40.4** 模型单位、握把约 **1.52** 单位粗；与其他法杖长度基本一致；
  杖头由紫色+白色的紫颂花花瓣组成，白色部分是花瓣边缘，不是象牙；
- 浮动眼睛：3×3×3，由 `EnderScepterRenderer`（BEWLR）绘制；`EnderScepterEyeModel` 是自定义网格，
  使用 16×16 `textures/item/ender_scepter_eye.png`，悬浮在托座上方约 0.8 单位处；
  带 partial tick 的**仅 Y 轴上下浮动**（±0.4 模型单位），不做缩放/旋转，全亮渲染；
- 手部/地面/固定视角沿用本体 `ice_staff` 的 `display`；GUI 缩放 `0.72` 并居中，图标长度接近其他法杖；
- `EnderScepterClientExtensions` 继承 `ClientStaffItemExtensions`，保留法杖手臂姿态并缓存 BEWLR；
  body 通过 `ModelEvent.RegisterAdditional` 注册；
- 设计说明与代码驱动原理：[code_driven_staff_models.md](irons_staff_models/code_driven_staff_models.md) 5.2 节；
  模型已验收，可正式使用；美术 brief 存档见 [art-prompts.md](art-prompts.md) 第 6 节。

![末影权杖物品栏预览](preview/ender_scepter_icon.png)
![末影权杖 3D 预览](preview/ender_scepter_model.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 终末加冕者 / The End-Crowned | 铁魔法：精工匠造的魔杖（`staff_artificer`） | 获得末影权杖 | 用龙鳞、紫颂花、末地烛与末影之眼重铸匠师之杖。 |

挑战类型，使用 `minecraft:inventory_changed` 触发，进度图标为末影权杖本身。

## 0.4.0 唤魔学派：无名魔典 / 魔典法杖

### 无名魔典（Nameless Grimoire，`irons_spells_addenda:nameless_grimoire`）

> 物品介绍：「书页上写满了你一个字母也认不出的字迹。」

**获取/合成**

工作台 3×3：

```
皮革      金锭      皮革
绿宝石    附魔书    绿宝石
皮革      金锭      墨囊
```

- `minecraft:leather` ×3
- `minecraft:gold_ingot` ×2
- `minecraft:emerald` ×2
- `minecraft:enchanted_book` ×1
- `minecraft:ink_sac` ×1
- 产物：`irons_spells_addenda:nameless_grimoire` ×1

**属性/行为**

- `Rarity.UNCOMMON`、堆叠 1、无耐久、无法术槽；**材料/书本，不是装备**，不进 `#curios:spellbook`；
- 创造页：主创造页 + Iron's materials 页；不在 equipment 页；
- 主手右击：动作栏提示「你无法解读书上的文字……」，不施法、不消耗；
- 设定：上面是玩家看不懂的字迹；它不能当法术书，但可以作为唤魔者魔典的中心材料或魔典法杖的导魔核心。

**材质与模型**

- 16×16 图标 + 64×64 皮肤；模型 `models/item/nameless_grimoire.json` 使用
  `neoforge:separate_transforms`，`base` = Iron's `template_spell_book_model`，
  `perspectives.gui` = 平面图标；
- 图标 `textures/item/nameless_grimoire.png`，皮肤 `textures/item/nameless_grimoire_model.png`；
- 生成器 `tools/generate_nameless_grimoire_assets.py`；预览
  `docs/preview/nameless_grimoire_icon.png`、`nameless_grimoire_model.png`、
  `nameless_grimoire_texture.png`、`nameless_grimoire_gui_slot.png`。

![无名魔典图标](preview/nameless_grimoire_icon.png)
![无名魔典模型预览](preview/nameless_grimoire_model.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 无名魔典 / Nameless Grimoire | 铁魔法：无魔杖，不巫师（`staff_root`） | 获得无名魔典 | 得到一本写满陌生文字的魔典。 |

### 魔典法杖（Grimoire Staff，`irons_spells_addenda:evocation_staff`）

> 物品介绍：「杖头的无名魔典仍在低语，但你依然读不懂它。」

**获取/合成**

工作台 3×3：

```
空         奥术锭     无名魔典
空         长者手杖    奥术锭
唤魔符文   空         空
```

- `irons_spellbooks:arcane_ingot` 奥术锭 ×2
- `irons_spells_addenda:nameless_grimoire` ×1
- `irons_spellbooks:graybeard_staff` 长者手杖 ×1
- `irons_spellbooks:evocation_rune` 唤魔符文 ×1
- 产物：`irons_spells_addenda:evocation_staff` ×1

**属性（主手）**

| 属性 | 数值 |
| --- | --- |
| 唤魔法术强度 | +15% |
| 法术强度 | +5% |
| 法术冷却缩减 | +10% |
| 攻击伤害 | 5 |
| 攻击速度 | 1.0 |

`Rarity.RARE`、堆叠 1、防火、可附魔；使用 `StaffTier` +
`ExtendedSwordItem.createAttributes(...)`，全部作用于 `MAINHAND`；属于 `StaffItem` /
`CastingItem`，加入 `#irons_spellbooks:staff`，不是法术书。

**材质与模型**

- **无名魔典**：16×16 图标 + 64×64 皮肤；`neoforge:separate_transforms`，
  `base` 使用 Iron's `template_spell_book_model`，`perspectives.gui` 显示平面图标；
- **魔典法杖**：混合 BEWLR——`builtin/entity` 外壳 + 53 元素静态 body（64×64 body 图集）+
  代码驱动的打开书页/符文/链条（64×64 page 图集）；手部/地面/固定视角沿用 `ice_staff`，
  GUI 单独使用 `[0, 0, -45]` / 0.58，打开书页朝向玩家；
- 客户端：`EvocationStaffRenderer` / `EvocationStaffPageModel` / `EvocationStaffOrnaments` /
  `EvocationStaffClientExtensions`；
- 预览：`docs/preview/evocation_staff_model.png`、`evocation_staff_firstperson.png`、
  `evocation_staff_gui_slot.png`、`evocation_staff_texture.png`、`evocation_staff_pages.png`；
  无名魔典：`nameless_grimoire_icon.png`、`nameless_grimoire_model.png`、
  `nameless_grimoire_texture.png`、`nameless_grimoire_gui_slot.png`；
- 生成器：`tools/generate_evocation_staff_assets.py`、`tools/generate_nameless_grimoire_assets.py`；
- 正式美术 brief：[art-prompts.md](art-prompts.md) 第 8 节（8.9–8.11）。

![魔典法杖 3D 预览](preview/evocation_staff_model.png)
![魔典法杖第一人称预览](preview/evocation_staff_firstperson.png)
![魔典法杖 GUI 与末影权杖对比](preview/evocation_staff_gui_compare.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 魔典法杖 / Grimoire Staff | 无名魔典 | 获得魔典法杖 | 把无名魔典固定在长者手杖上，让它替你导魔。 |

> 0.4.0 第二阶段已完成：新版美术/BEWLR 已接入并打包；末影权杖与花环/落樱模型已验收，
> 可正式使用；魔典法杖客户端目视验收待做。

> 艺术设计参考（Gemini）：[无名魔典](evocation_staff/reference_nameless_grimoire_art.jpg)、
> [魔典法杖](evocation_staff/reference_arcane_grimoire_staff_art.jpg)。
> 法杖参考图里的书是打开的，**杖头就是打开的书**；无名魔典物品本身是合上的书。
> 两者共用封面/金饰/宝石/书签的设计语言；正式魔典法杖已按 art-prompts 8.11 的混合 BEWLR 提示词制作。

## 0.3.2 花环 / 落樱模型验收

0.3.2 没有新增物品；它对花环手杖和落樱手杖的模型、配色、晶体与资源做了重新验收并重新打包。
两杖共用 159 个杖身元素、128×128 杖身图集和 64×64 晶体图集；晶体有 18 顶点、32 三角面。
两杖模型已验收，可正式使用。
完整验收数据和证据见 [validation.md](validation.md) 与
[staff_acceptance/README.md](staff_acceptance/README.md)。

## 0.3.1 落樱手杖

### 落樱手杖（Falling Cherry Blossom Staff，`sakura_wreath_staff`）

**属性**

复用花环手杖的 `WreathStaff.TIER`：+15% 自然法术强度、+5% 法术强度、+20% 法力值恢复，
5 攻击伤害 / 1.0 攻击速度；同样只作用于 `MAINHAND`。

**获取/转换**

锻造台（`minecraft:smithing_transform`）：

| 方向 | 模板 | 基底 | 添加物 | 产物 |
| --- | --- | --- | --- | --- |
| 花环 → 落樱 | 奥术源质 | 花环手杖 | 樱花树苗 | 落樱手杖 |
| 落樱 → 花环 | 奥术源质 | 落樱手杖 | `#irons_spells_addenda:wreath_flowers`（矢车菊 / 铃兰） | 花环手杖 |

**材质与模型**

- 杖身沿用花环手杖的 159 个元素，使用独立的 128×128 樱木/嫩枝图集；
- 环心晶体共用 32 三角面网格，使用独立的 64×64 玫瑰色晶体图集；
- 取景、手部姿态与花环手杖相同；由 `tools/generate_sakura_staff_assets.py` 生成。

![落樱手杖新旧模型对照](preview/sakura_wreath_staff_remodel.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 秒速五厘米 | 变出花田的魔法 | 获得落樱手杖 | 用魔法让花环手杖染上樱花的颜色。 |

## 0.3.0 花环手杖

### 花环手杖（Wreath Staff，`irons_spells_addenda:wreath_staff`）

**属性（主手）**

| 属性 | 数值 |
| --- | --- |
| 自然法术强度 | +15% |
| 法术强度 | +5% |
| 法力值恢复 | +20% |
| 攻击伤害 | 5 |
| 攻击速度 | 1.0 |

`Rarity.RARE`、堆叠 1、防火、可附魔；`WreathStaff.TIER` 通过 `StaffTier` 生成属性组件，
全部作用于 `MAINHAND`；属于 `StaffItem` / `CastingItem`，加入 `#irons_spellbooks:staff`，
不是法术书。

**合成**

工作台 3×3：

```
空        紫水晶簇  魔法花环
空        长者手杖  空
主世界原木 矢车菊   空
```

- `minecraft:amethyst_cluster` ×1
- `irons_spells_addenda:magic_wreath` ×1
- `irons_spellbooks:graybeard_staff` ×1
- `#minecraft:logs_that_burn` 任意主世界原木 ×1（不含下界菌柄 / 菌核）
- `minecraft:cornflower` ×1
- 产物：`irons_spells_addenda:wreath_staff` ×1

**材质与模型**

- 0.3.1 起为代码驱动模型：`wreath_staff.json` 是 `builtin/entity` 外壳；
  `WreathStaffRenderer` 绘制烘焙杖身（159 元素、128×128 图集）和环心晶体
  （32 三角面、64×64 不透明图集）；
- `WreathStaffClientExtensions` 继承 `ClientStaffItemExtensions`，手臂姿态不变；
  两把花环/落樱手杖共用同一渲染器与客户端扩展；
- `ClientSetup` 通过 `ModelEvent.RegisterAdditional` 注册烘焙杖身；
  晶体顶点、法线和 UV 在 `WreathStaffCrystalMesh` 中直接提交，不需要模型层；
- 旧的 201 元素 Blockbench 工程保留在 [wreath_staff/wreath_staff_java/](wreath_staff/wreath_staff_java/README.md)
  作为存档。

![花环手杖 3D 模型](preview/wreath_staff_model.png)
![花环手杖物品栏预览](preview/wreath_staff_icon.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 变出花田的魔法 | 铁魔法：无魔杖，不巫师（`staff_root`） | 获得花环手杖 | 做一把花环手杖。 |

> 「变出花田的魔法」只认花环手杖，不认落樱手杖；落樱手杖只能由花环手杖转换获得。

## 0.2.2 花环与魔法花环

两件头饰只能放进 Curios 的 `head` 栏，不是 `ArmorItem`，没有护甲值或耐久。

### 花环（Wreath，`irons_spells_addenda:wreath`）

- **获取**：工作台 3×3，4 铃兰（四角）+ 4 矢车菊（四边）；
- **属性**：`UNCOMMON`、堆叠 1、无效果，纯头饰；
- **材质与模型**：16×16 图标；头部由 `WreathHeadModel` 渲染，32×32 贴图
  （三块 16×16 图块：叶子 / 铃兰 / 矢车菊）；只走 Curios 头饰栏，不使用 armor layer；
- **成就**：无。

### 魔法花环（Magic Wreath，`irons_spells_addenda:magic_wreath`）

- **获取**：工作台 3×3，8 奥术源质围 1 个花环；
- **属性**：`RARE`、堆叠 1；Curios `head` 槽提供
  +5% 自然法术强度、+5% 受到治疗（均为 `ADD_MULTIPLIED_BASE`）；
- **材质与模型**：与花环共用 `WreathHeadModel`，独立 32×32 头部贴图；也是花环手杖的合成材料；
- **成就**：无。

> Curios 玩家实体数据通过 `data/irons_spells_addenda/curios/entities/player_head.json`
> 开放 `head` 槽；若其它模组也开放 head 槽，Curios 会合并槽位。

## 0.2.1 神圣金锭与黄金十字架

两件材料都是 `UNCOMMON`、堆叠 64、无额外效果，只用于神圣十字合成。

### 神圣金锭（Holy Gold Ingot，`irons_spells_addenda:holy_gold_ingot`）

- **获取**：工作台 3×3，4 奥术源质 + 4 金锭 + 1 神圣珍珠；
- **属性**：纯材料，无效果；
- **材质**：16×16 图标，`tools/generate_material_assets.py` 生成。

### 黄金十字架（Golden Cross，`irons_spells_addenda:golden_cross`）

- **获取**：工作台 3×3，4 神圣金锭围 1 绿宝石；
- **属性**：纯材料，无效果；
- **材质**：16×16 图标；造型为金质拉丁十字、中央绿宝石与短紫色握柄，十字头较大，
  用来表达“法杖顶端十字架部件”的定位。

## 0.2.0 及更早：铜壳书卷、雷霆卷册、神圣十字

### 铜壳书卷（Copper-Shell Tome，`irons_spells_addenda:copper_tome`）

- **获取**：工作台 3×3，6 铜锭 + 2 奥术布匹 + 1 铁箍书卷；
- **属性**：与铁箍书卷完全一致，6 个法术槽、`UNCOMMON`、防火、无属性加成；
  额外提示「似乎可以用某种方式让它激发出闪电的力量……」；
- **材质与模型**：16×16 图标；沿用原版书模板，64×64 模型皮肤为铜色重着色；
  装备在 Curios 法术书栏时由 `SpellBookCurioRenderer` 渲染书本；
- **成就**：有没有电摸一下 / Is It Live?（获得铜壳书卷；描述：给铁箍书卷加一层铜质书皮，看看怎样收集到闪电的力量……）。

### 雷霆卷册（Thunder Tome，`irons_spells_addenda:thunder_spell_book`）

- **获取/觉醒**：铜壳书卷装备在 Curios 法术书栏，手持充能核心，在雷雨天右击地面方块上表面；
  仪式有零伤害视觉闪电、点燃周围地面与 10 秒「超负荷」；
- **属性**：10 个法术槽；装备时 +10% 雷霆法术强度、+200 最大法力值；
- **材质与模型**：16×16 图标 + 64×64 觉醒书本皮肤；装备在 Curios 法术书栏时显示书本模型；
- **成就**：十万伏特 / One Hundred Thousand Volts Later（装备雷霆卷册；描述：用充能核心让铜壳书卷在雷雨天觉醒闪电的力量，并安全地度过转变过程）。

### 神圣十字（Holy Cross，`irons_spells_addenda:holy_cross`）

- **获取**：工作台 3×3，2 神圣金锭 + 1 黄金十字架 + 2 主世界原木：

  ```
  空        神圣金锭  黄金十字架
  空        原木      神圣金锭
  原木      空        空
  ```

- **属性（主手）**：

  | 属性 | 数值 |
  | --- | --- |
  | 神圣法术强度 | +15% |
  | 法术强度 | +5% |
  | 法术吟唱缩减 | +10% |
  | 攻击伤害 | 12 |
  | 攻击速度 | 0.8 |

  `Rarity.RARE`、堆叠 1、防火、可附魔；属于 `StaffItem` / `CastingItem`，
  主手时**神圣打击等级 +1**（可超过学习上限，与本体亲和加成一致；只在主手生效）。

- **材质与模型**：32×32 贴图；37 个元素的 3D JSON；深色胡桃木杆、金箍、金色拉丁十字、
  象牙珐琅嵌片、中央绿宝石与菱形尖饰；`gui_light: front`，`display` 完整沿用 `ice_staff`；
- **成就**：

  | 成就 | 上游 | 解锁条件 | 描述 |
  | --- | --- | --- | --- |
  | 天赐圣瑞 / Heaven-Sent Auspice | 无魔杖，不巫师 | 获得神圣十字 | 用黄金锻造一把沉重的神圣十字架。 |
  | 近战法师 / Blunt Force Magic | 天赐圣瑞 | 主手神圣十字造成一次直接近战伤害 | 手持神圣十字造成一次近战伤害 |
  | 物理超度 / Salvation by Smite | 近战法师 | 用神圣十字释放神圣打击，单次至少 80 点伤害 | 使用神圣十字释放神圣打击造成至少80点伤害 |

  「近战法师」不要求击杀或敌对目标；「物理超度」按护甲/吸收减免前伤害判定，
  完全格挡、法术、弹射物和宠物击杀都不算。判定逻辑在 `HolyCrossAdvancementHandler`。

