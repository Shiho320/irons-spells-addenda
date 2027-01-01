# 内容明细：物品、配方、属性与成就

> 由旧版 README 的「模组内容」章节迁移而来，按版本从新到旧排列。
> 验证记录见 [validation.md](validation.md)，设计说明见 [design-notes.md](design-notes.md)，
> 版本历史见 [../CHANGELOG.md](../CHANGELOG.md)。返回 [README](../README.md)。

> 按版本从新到旧整理；每个物品下分别列出获取方式、属性、材质/模型与相关成就。
> 详细配方截图、模型预览和生成脚本见对应小节与本目录。

<a id="ink-cauldron"></a>

## 1.2.0-beta-2：Iron's Spells 4.x 兼容（测试预览）

> `1.2.0-beta-2` 不新增玩法内容，配方、属性、进度与机器规则均与 beta-1 相同。
> 编译目标更新为 Iron's Spells 'n Spellbooks `1.21.1-4.0.1` + Skillcasting `1.21.1-1.0.1`，
> 同一 JAR 继续兼容 `1.21.1-3.16.5`。
> 中英文发布说明见 [release_notes/1.2.0-beta-2.md](release_notes/1.2.0-beta-2.md)，
> 跨版本验证见 [validation.md](validation.md)。
> 下方保留 beta-1 的机器与物品明细；4.x 下本体炼金锅升级配方默认值与 3.16.5 相同。

## 1.2.0-beta-1：雷霆炼金锅与红石机器接口（测试预览）

> 这是 1.2.0 的首个测试预览版，仅保证 Iron's Spells 'n Spellbooks `1.21.1-3.16.5`。
> 名称、注册 ID、配方和进度细节暂定；方块外观与简洁界面复用原版材质，音效和粒子也暂用原版。
> 正式 1.2.0 发布前还有美术与玩法验收。中英文发布说明见
> [release_notes/1.2.0-beta-1.md](release_notes/1.2.0-beta-1.md)。
> [1.2.0 决策记录](1.2.0_decisions.md) 保留了最初的两格方案，当前预览版采用下述九格布局。

### 获取与放置

两件方块物品都在「铁魔法：补遗」创造页。以下是 `1.2.0-beta-1` 暂用的有序工作台配方，每次合成 1 个。

| 方块 | 第一排 | 第二排 | 第三排 |
| --- | --- | --- | --- |
| [雷霆炼金锅 / Thunder Cauldron](../src/main/resources/data/irons_spells_addenda/recipe/thunder_cauldron.json) | 空、漏斗、空 | 铜锭、炼金锅、铜锭 | 铁锭、铁锭、铁锭 |
| [红石机器接口 / Redstone Interface](../src/main/resources/data/irons_spells_addenda/recipe/redstone_interface.json) | 铜锭、红石粉、铜锭 | 空、平滑石头、空 | 空、空、空 |

- 主机 `irons_spells_addenda:thunder_cauldron` 消耗 1 个本体炼金锅 `irons_spellbooks:alchemist_cauldron`。
  单格、无朝向，可并排放置。右击打开界面，不需要火源、燃料、经验或雷雨天气。
- 接口 `irons_spells_addenda:redstone_interface` 只能贴在主机的四个水平侧面，拆除主机后随之掉落。
  一台主机可接多个接口，任意一个收到信号就暂停新批次、冻结正在加工的进度；全部断电后继续。
  接口只控制它所朝向的主机，不传物品或流体。暂停时仍可进料、装瓶、取成品、切模式、改目标、清罐和排水。
- 首次获得主机解锁「**胸有成墨 / Think in Ink**」（`thunder_cauldron`），父节点是 `addenda_root`。
  JEI 信息页介绍两种模式和回收概率，升级配方仍在本体炼金锅分类下。

### 墨水升级

新放置的主机默认处于墨水模式。左侧 **3×3 通用输入格**都能放本体墨水瓶和升级材料，可提前放好各档材料。
空玻璃瓶有独立槽位，右侧 5 个成品槽按品质收纳瓶装墨水。
目标必须高于输入墨水品质，空罐时也能预选。未选目标时可以照常倒墨、装瓶，但不启动升级。

| 本体 3.16.5 / 4.0.1 默认升级 | 每批材料（1 份） | 输入 → 输出 |
| --- | --- | --- |
| 普通 → 卓越 | 铜锭 `#c:ingots/copper` | 1000 → 250 mB |
| 卓越 → 稀有 | 铁锭 `#c:ingots/iron` | 1000 → 250 mB |
| 稀有 → 史诗 | 金锭 `#c:ingots/gold` | 1000 → 250 mB |
| 史诗 → 传说 | 紫水晶碎片 `#c:gems/amethyst` | 1000 → 250 mB |

机器从服务端读取实际材料、液量和产物。只接受一种墨水加一个材料、产出一种更高档墨水的配方。
带副产物、多个输出或特殊容器的配方，以及药剂、血瓶等仍需使用本体炼金锅。
选定目标后，机器一次只运行一个当前可用的配方。九格内符合该配方的材料合并计数，最多并行 4 批。
每批 100 tick（正常速度下 5 秒），分别显示进度。

- **混合投料**：机器优先继续正在加工的配方。墨水或材料不够、无法升到目标品质，或产物放不下时，
  会跳过该配方，检查其他候选。确认能开工才按需倒墨，其他材料保留。中途换成另一条配方时重新计时。
- **连续升级**：中间墨水先攒在输出罐。瓶装原料用完后，只要够下一档的一批、材料齐全且输入罐能接收，就会继续升级。
  例如目标选「传说」时，64 瓶普通墨水可炼出 250 mB 史诗墨水，32 瓶卓越墨水可炼出 500 mB 史诗墨水。
  史诗墨水会留在罐里，攒够 1000 mB 后再用紫水晶碎片升到传说。只有目标墨水才自动装瓶。
  输入罐有墨水且目标有效时，鼠标悬停在空输入格可查看配方示例。完成后目标保留，原料补齐可继续下一轮。
- **示例**：选「稀有」，将 16 瓶普通墨水（4000 mB）、4 个铜锭和 1 个铁锭一起放进九格。
  机器先用铜锭炼出 1000 mB 卓越墨水，待其回流后再用铁锭炼出 1 瓶稀有墨水，无需手动换料。
- **从普通炼到传说**：按默认配方，1 瓶传说墨水共需 256 瓶普通墨水、64 个铜锭、16 个铁锭、4 个金锭和
  1 个紫水晶碎片。目标可以一直选「传说」，各档材料可预先放在不同输入格。
  默认容量下，普通墨水分 4 组、每组 64 瓶投入，补下一组前取走空瓶。输出罐已有史诗墨水时，
  一组中暂时装不进输入罐的墨水会留在原瓶里，等整组加工完再扣除并退回空瓶。
  也可用管道分 16 次、每次 4000 mB 供普通墨水，另备装成品的玻璃瓶。为给后续管道进料留出空间，
  机器会攒够 4000 mB 稀有墨水再升史诗。
- **中断**：切模式会清除目标，改目标或取消目标会停止当前批次。罐内液体和槽内物品保留，
  中间墨水不会因中断而自动装瓶。切模式后不合用的旧物品可以取走，不会被新模式消耗。

### 卷轴清洗

切到「卷轴清洗」后，九个通用输入格都能放本体普通卷轴 `irons_spellbooks:scroll`、水瓶或水桶，位置不限。
默认最多同时清洗 **4 张**，同一格内堆叠的卷轴也能并行。每张单独计时 100 tick（正常速度下 5 秒），
完成时按本体 `scrollRecycleChance`（默认 50%）**逐张独立判定**。成功消耗卷轴和 250 mB 水，
产出 250 mB 墨水，品质取决于卷轴第一个法术在当前等级的稀有度；失败只消耗卷轴。

每路开工前需留出 250 mB 水和一份产出空间。例如只剩 500 mB 水时，最多同时清洗 2 张。
有空瓶且成品槽放得下时，不同品质的卷轴也可一起清洗。未装瓶的墨水只能在输出罐存放一种品质，
暂时放不下产物的卷轴会留在输入格等候。

水瓶补 250 mB（成功 1 次），空瓶回到玻璃瓶槽；水桶补 1000 mB（成功 4 次），空桶优先退给放入的玩家，
无玩家或背包放不下时掉在主机旁。内部余水独立计数，切模式不丢失。「排水」只清除余水。

### 罐、瓶与自动化

- 输入、输出各一个墨水罐，每个罐同时只装一种品质。墨水瓶倒入输入罐后空瓶回到玻璃瓶槽。
  每装 1 瓶消耗 250 mB 墨水与 1 个空瓶，成品按五档品质分槽，每槽最多 64 瓶。
  空瓶不足或对应成品槽已满时，墨水留在罐内。
- 手动清罐会先装出所有整瓶，**只有不足 250 mB 的零头会被丢弃**。空瓶或成品槽空间不足时不能清罐。
- 主机各面权限一致。漏斗与物品管道可按当前模式插入原料和空瓶，只能取出瓶装成品。
  流体管道可向输入罐注墨、向内部余水补水，不能抽取任何液体。

服务端配置 `config/irons_spells_addenda-server.toml` 的 `[thunderCauldron]` 节只开放三项：

| 配置键 | 默认值 | 范围 | 作用 |
| --- | --- | --- | --- |
| `tankCapacity` | 4000 | 250～16000 mB | 两个墨水罐共用容量上限，最多 64 瓶，确保一组空瓶足以清罐 |
| `waterCapacity` | 4000 | 250～32000 mB | 内部余水上限 |
| `parallelBatches` | 4 | 1～4 | 墨水升级与卷轴清洗共用的并行上限 |

## 1.1.1-hotfix：苍雷之冠调整（2026-12-24）

> 苍雷之冠的专属效果改为常态 +10% 移动速度与 +10% 攻击速度，雷雨天两项均提升至 +20%；
> 移除 1.1.1 的全部伤害加成。其余内容与 1.1.1 相同，中英文发布说明见
> [release_notes/1.1.1-hotfix.md](release_notes/1.1.1-hotfix.md)。

## 1.1.1：成就树、绯红金属锭与相关调整（已完成）

> 1.1.1 新增本模组第一棵独立的成就树「铁魔法：补遗」，共 12 个成就；
> 同时实装绯红金属锭，补上堕天使之冠的锻造配方，调整苍雷之冠的常态/雷雨数值，
> 并把神圣金锭图标换为候选 A「Faceted Holy Light」。
> 验证记录见 [validation.md](validation.md)，中英文发布说明见
> [release_notes/1.1.1.md](release_notes/1.1.1.md)。

### 成就树：铁魔法：补遗

根节点「铁魔法：补遗」没有父节点，单独形成进度树标签页，玩家进入世界后由
`minecraft:tick` 默认解锁。根节点使用原版书架贴图作背景，图标为书与笔
（`minecraft:writable_book`）；其余节点使用对应物品图标。

| 进度 ID | 成就 | 英文名 | 父节点 | 解锁条件 | 描述（中 / 英） |
| --- | --- | --- | --- | --- | --- |
| `addenda_root` | 铁魔法：补遗 | Iron's Spells: Addenda | 无（根节点） | 默认解锁 | 把咒语书漏掉的页，补回去。<br>Fill in the pages the spellbook left out. |
| `tarnished_crown` | 折戟沉沙铁未销 | Broken Halberd, Iron Unrusted | `addenda_root` | 获取黯淡皇冠（`irons_spellbooks:tarnished_helmet`） | 获取黯淡皇冠。<br>Obtain the Tarnished Crown. |
| `gleaming_gold_crown` | 自将磨洗认前朝 | Washed and Polished, a Relic of a Bygone Age | `tarnished_crown` | 获取闪耀金冠（`irons_spells_addenda:gleaming_gold_crown`） | 用金锭和奥术源质让褪色的皇冠重放光芒。<br>Use a gold ingot and arcane essence to make the tarnished crown gleam again. |
| `ember_crown` | 余烬长燃 | Embers Ever Burning | `gleaming_gold_crown` | 获取余烬之冠（`irons_spells_addenda:ember_crown`） | 用灰烬源质锻造闪耀金冠。<br>Forge a Gleaming Gold Crown with Cinder Essence. |
| `frost_crown` | 寒霜之冠 | Frost Crown | `gleaming_gold_crown` | 获取寒霜之冠（`irons_spells_addenda:frost_crown`） | （暂时还没有想好）<br>Coming soon... |
| `sylvan_crown` | 精灵花冠 | Sylvan Crown | `gleaming_gold_crown` | 获取精灵花冠（`irons_spells_addenda:sylvan_crown`） | （暂时还没有想好）<br>Coming soon... |
| `thunder_crown` | 苍雷之冠 | Thunder Crown | `gleaming_gold_crown` | 获取苍雷之冠（`irons_spells_addenda:thunder_crown`） | （暂时还没有想好）<br>Coming soon... |
| `holy_gold_crown` | 神圣金冠 | Holy Gold Crown | `gleaming_gold_crown` | 获取神圣金冠（`irons_spells_addenda:holy_gold_crown`） | （暂时还没有想好）<br>Coming soon... |
| `evoker_crown` | 唤魔者之冠 | Evoker Crown | `gleaming_gold_crown` | 获取唤魔者之冠（`irons_spells_addenda:evoker_crown`） | （暂时还没有想好）<br>Coming soon... |
| `watcher_crown` | 守望者之冠 | Watcher Crown | `gleaming_gold_crown` | 获取守望者之冠（`irons_spells_addenda:watcher_crown`） | （暂时还没有想好）<br>Coming soon... |
| `fallen_angel_crown` | 堕天使之冠 | Fallen Angel Crown | `gleaming_gold_crown` | 获取堕天使之冠（`irons_spells_addenda:fallen_angel_crown`） | （暂时还没有想好）<br>Coming soon... |
| `void_echo` | 虚空涟漪 | Ripple in the Void | `addenda_root` | 获取虚空回响（`irons_spells_addenda:void_echo`） | 向虚空扔出一块紫水晶碎片，收集来自虚空的回响。<br>Throw an amethyst shard into the void and collect the echo it sends back. |

- 进度 JSON 位于 `data/irons_spells_addenda/advancement/`；除根节点的 `minecraft:tick` 外，
  其余 11 条物品条件都是
  `minecraft:inventory_changed` 的 `conditions.items` 判定，与现有进度一致。
- 框架：根节点、折戟沉沙铁未销、虚空涟漪为 `task`，自将磨洗认前朝、余烬长燃与
  七顶学派皇冠的成就为 `goal`；十二条进度都 `hidden: false`、`show_toast: true`、`announce_to_chat: true`。
- 寒霜之冠、精灵花冠、苍雷之冠、神圣金冠、唤魔者之冠、守望者之冠、堕天使之冠七条成就是占位：
  成就名暂时直接采用物品名，中英文描述统一为「（暂时还没有想好）」/ `Coming soon...`。
- 折戟沉沙铁未销、自将磨洗认前朝两个成就名取自杜牧《赤壁》：
  「折戟沉沙铁未销，自将磨洗认前朝。」原文用字如此。
- 中英文标题与描述写在 `assets/irons_spells_addenda/lang/zh_cn.json` / `en_us.json`。

### 绯红金属锭（Crimson Metal Ingot，`irons_spells_addenda:crimson_metal_ingot`）

![绯红金属锭图标](preview/crimson_metal_ingot_icon.png)

- `UNCOMMON`、堆叠 64；纯合成材料，不是 Curios / 装备，没有额外效果或法术槽；
  主创造页与 Iron's materials 页可见。
- **获取**：工作台 3×3，四角奥术源质、四边铁锭、中心猩红精华瓶；与神圣金锭的相对位置相同：

  ```text
  奥术源质    铁锭        奥术源质
  铁锭        猩红精华瓶  铁锭
  奥术源质    铁锭        奥术源质
  ```

  `irons_spellbooks:arcane_essence` ×4 + `minecraft:iron_ingot` ×4 +
  `irons_spellbooks:blood_vial` ×1 → `irons_spells_addenda:crimson_metal_ingot` ×1。
- **用途**：与猩红符文、闪耀金冠在锻造台合成为**堕天使之冠**：
  `irons_spellbooks:blood_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:crimson_metal_ingot` → `irons_spells_addenda:fallen_angel_crown`；
  也是后续「堕天十字」（猩红法杖）的材料。
- **初版图标（候选 B）**：16×16 硬边像素，沿用神圣金锭的斜置锭形；暗绯红金属主体配
  酒红阴影、浅玫瑰高光，锭身中部偏右下的受光带里嵌着洋红与紫红色的奥术反应带
  （`#C44FA3` / `#6B3A73`）；8 种不透明色与透明背景。由
  `tools/generate_crimson_metal_ingot_assets.py` 生成，预览为
  [crimson_metal_ingot_icon.png](preview/crimson_metal_ingot_icon.png)；
  设计 brief、调色板与中英文提示词见
  [crimson_metal_ingot.md](art_prompts/crimson_metal_ingot.md)。

## 1.1.0：黯淡皇冠锻造升级与虚空回响（已完成）

> 1.1.0 已实装九顶皇冠：**闪耀金冠**，以及炽焰/冰霜/自然/雷霆/神圣/唤魔/末影/猩红八顶学派皇冠
> **余烬之冠 / 寒霜之冠 / 精灵花冠 / 苍雷之冠 / 神圣金冠 / 唤魔者之冠 / 守望者之冠 / 堕天使之冠**。
> 同时已实装材料**虚空回响 / Void Echo**：把紫水晶碎片丢入虚空，它会转化为虚空回响并向上漂浮。
> 1.1.0 正式版已完成；当时没有进度、堕天使之冠也没有配方的缺口已在 1.1.1 补齐。
> 以下只列当前已实装物品，规划见 [roadmap.md](roadmap.md)。

### 共同规则

九顶皇冠都是 `RARE`、堆叠 1、**Curios `head` 头饰**，不是 `ArmorItem`/`Equipable`，
不进头盔栏、无护甲值，主创造页可见。它们共享以下基础效果：

- +150 最大法力值、+25% 法力值恢复、1 个法术槽位；不含黯淡皇冠的 -15% 攻击伤害；
- 法术槽沿用铁魔法 `IPresetSpellContainer` 的 `create(1, true, true)` 写法，随物品创建自动初始化；
- 学派皇冠在基础效果上再加 +10% 对应学派法术强度（`ADD_MULTIPLIED_BASE`）：
  余烬=炽焰、寒霜=冰霜、精灵花冠=自然、苍雷=雷霆、神圣金冠=神圣、唤魔者之冠=唤魔、守望者之冠=末影、堕天使之冠=猩红（`SchoolCrownItem`）。
- 余烬、寒霜、精灵花冠三顶的免疫实现分别对齐铁魔法本体的焰护之戒、冰护之戒、毒护之戒。
- 九顶皇冠的佩戴音效统一为钻石盔甲的装备音效（`ARMOR_EQUIP_DIAMOND`）。

### 闪耀金冠（Gleaming Gold Crown，`irons_spells_addenda:gleaming_gold_crown`）

![闪耀金冠图标](preview/gleaming_gold_crown_icon.png)

- 基础通用金冠，没有学派法术强度与专属免疫；
- 佩戴时 +150 最大法力值、+25% 法力值恢复、1 个法术槽位。

**合成**

```text
奥术源质    黯淡皇冠    金锭
```

- `irons_spellbooks:arcane_essence` + `irons_spellbooks:tarnished_helmet` +
  `minecraft:gold_ingot`，在锻造台合成（`minecraft:smithing_transform`）；
- 锻造台会继承基底上修改过的组件（法术槽、附魔、自定义名称等）；
  黯淡皇冠的护甲属性来自物品默认属性，不会作为组件被复制过来。

**初版材质与模型**

![闪耀金冠佩戴预览](preview/gleaming_gold_crown_worn.png)

- 物品栏图标 16×16：沿用黯淡皇冠图标的轮廓，重新绘制金阶、深色描边与三点闪光；
- 头饰贴图 96×96：沿用铁魔法黯淡皇冠头盔贴图的 UV 布局，内层是带尖角的金冠带，
  外层是一圈细金环；像素为自绘金阶，不包含铁魔法原版贴图文件；
- 头饰模型 `CrownHeadModel`：两层 9×9 面片组成的开口冠带，只画四个侧面，
  不占头盔槽；由 `CrownCurioRenderer` 在 Curios `head` 槽、头部枢轴处绘制；
- 贴图和预览由 `tools/generate_gleaming_gold_crown_assets.py` 生成：
  [图标](preview/gleaming_gold_crown_icon.png)、
  [头饰贴图展开](preview/gleaming_gold_crown_head_texture.png)、
  [佩戴预览](preview/gleaming_gold_crown_worn.png)。正式美术提示词见
  [gleaming_gold_crown.md](art_prompts/gleaming_gold_crown.md)。

### 余烬之冠（Ember Crown，`irons_spells_addenda:ember_crown`，炽焰）

![余烬之冠图标](preview/ember_crown_icon.png)

- 基础效果 + **+10% 炽焰法术强度**；
- 专属效果：**免疫火焰伤害**。按焰护之戒（Fireward Ring）的实现，取消
  `#minecraft:is_fire`（火焰、营火、燃烧、岩浆、热地板、火球等）伤害并熄灭身上的火；
- 合成：`irons_spellbooks:fire_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spellbooks:cinder_essence`（锻造台，模板 / 基底 / 添加）；
- 初版材质：沿用闪耀金冠的剪影、96×96 UV 与两层模型，但**不再保留金色主体**；
  整套配色取自灰烬源质与炽焰符文：炭黑/灰烬描边（`#0A0707` / `#1E1212` / `#4A3333`）、
  暗红余烬（`#562A00` / `#993500`）、炽橙（`#C16D0B`）与火焰稻草黄高光
  （`#FFE6A0` / `#FFF2A9`）；
- 佩戴预览：[ember_crown_worn.png](preview/ember_crown_worn.png)。

### 寒霜之冠（Frost Crown，`irons_spells_addenda:frost_crown`，冰霜）

![寒霜之冠图标](preview/frost_crown_icon.png)

- 基础效果 + **+10% 冰霜法术强度**；
- 专属效果：**免疫冰冻伤害**。按冰护之戒（Frostward Ring）的实现，佩戴时每 tick
  将冻结值归零，并可在细雪上行走；不直接取消冰霜法术的伤害；
- 合成：`irons_spellbooks:ice_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spellbooks:permafrost_shard`（锻造台）；
- 初版材质：沿用同一剪影和 UV，但**不再保留金色主体**；整套配色取自永冻碎片与冰霜符文：
  深蓝描边（`#0B1B2E` / `#0F2C4A`）、冰蓝主体（`#1A5E96` / `#42B8F4` / `#139CFF`）、
  浅冰蓝高光（`#87CDF1`）与冰白（`#F1FAFF` / `#FFFFFF`）；
- 佩戴预览：[frost_crown_worn.png](preview/frost_crown_worn.png)。

### 精灵花冠（Sylvan Crown，`irons_spells_addenda:sylvan_crown`，自然）

![精灵花冠图标](preview/sylvan_crown_icon.png)

- 基础效果 + **+10% 自然法术强度**；
- 专属效果：**免疫中毒伤害**。按毒护之戒（Poisonward Ring）的实现，佩戴时每 tick
  移除中毒效果；不直接取消毒云法术的伤害；
- 合成：`irons_spellbooks:nature_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:magic_wreath`（锻造台）；
- 初版材质：沿用同一剪影和 UV，但**不再保留金色主体**；整套配色取自魔法花环与自然符文：
  深绿描边（`#0F2821` / `#184036`）、叶绿主体（`#2C6C56` / `#4C9C7E`）、
  浅叶高光（`#7ECCAA`）、魔法花环紫（`#B78CFF`）与青色花光/闪光（`#7FE7FF`）；
- 佩戴预览：[sylvan_crown_worn.png](preview/sylvan_crown_worn.png)。

**免疫实现（对齐铁魔法戒指）**

- 余烬之冠跟随焰护之戒：`event/CrownImmunityHandler` 监听 `LivingIncomingDamageEvent`，
  在 Curios `head` 槽位检查 `#minecraft:is_fire`，取消伤害并调用 `clearFire()`；
- 寒霜之冠跟随冰护之戒：`SchoolCrownItem.curioTick` 每 tick 调用 `setTicksFrozen(0)`，
  并通过 `canWalkOnPowderedSnow` 允许细雪行走；
- 精灵花冠跟随毒护之戒：`SchoolCrownItem.curioTick` 每 tick 从佩戴者身上移除
  `MobEffects.POISON`；
- 三条免疫不再使用自建 `damage_type` 标签；`SchoolCrownItem` 通过 `Ward` 类型区分
  `FIRE` / `FROST` / `POISON`，物品提示沿用铁魔法戒指的措辞。
- 前三顶通过 `Ward` 枚举实现，后五顶由 `SchoolCrownItem` 子类实现；八顶学派皇冠都共用
  `CrownHeadModel` 与 `CrownCurioRenderer`，配色由各自锻造材料决定。

### 苍雷之冠（Thunder Crown，`irons_spells_addenda:thunder_crown`，雷霆）

![苍雷之冠图标](preview/thunder_crown_icon.png)

- 基础效果 + **+10% 雷霆法术强度**；
- 专属效果：佩戴时常态下**移动速度 +10%**、**攻击速度 +10%**；雷雨天（世界天气为 `thunder`）
  这两项加成均提升至 **+20%**；卸下皇冠后效果消失（1.1.1-hotfix 平衡调整）。
  攻击速度是与急迫（`haste`）相同的 `Attributes.ATTACK_SPEED` 属性，不是攻击伤害；
  1.1.1 的“造成的全部伤害 +20% / 雷雨天 +40%”加成已移除；
- 合成：`irons_spellbooks:lightning_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spellbooks:energized_core`（锻造台）；
- 初版材质：沿用同一剪影和 UV，但**不再保留金色主体**；整套配色取自闪电符文与充能核心：
  深靛描边/暗部（`#0F1020` / `#1E2342` / `#3A3F78`）、蓝紫主体（`#5C5AA5` / `#6F6CC2`）、
  淡紫高光（`#C2C0FF` / `#F4F3FF`）与电光青闪光（`#7FE7FF`）；
- 佩戴预览：[thunder_crown_worn.png](preview/thunder_crown_worn.png)。

### 神圣金冠（Holy Gold Crown，`irons_spells_addenda:holy_gold_crown`，神圣）

![神圣金冠图标](preview/holy_gold_crown_icon.png)

- 基础效果 + **+10% 神圣法术强度**；
- 专属效果：佩戴时**村民声望 +75**，从而降低村民交易价格；
- 合成：`irons_spellbooks:holy_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:holy_gold_ingot`（锻造台）；
- 初版材质：沿用同一剪影和 UV；整套配色取自神圣符文与神圣金锭的白金/象牙/圣金色阶——
  深褐描边（`#2A1C0C` / `#5A3A0E` / `#80601A`）、圣金主体（`#C68F25` / `#EEBE53`）、
  象牙高光（`#FFFBEC`）与圣白/圣光（`#FFFFFF` / `#FFFDE1`）。这里保留金色是因为锻造材料
  本身就是神圣金锭，不是直接沿用闪耀金冠的金色色阶；
- 佩戴预览：[holy_gold_crown_worn.png](preview/holy_gold_crown_worn.png)。

### 唤魔者之冠（Evoker Crown，`irons_spells_addenda:evoker_crown`，唤魔）

![唤魔者之冠图标](preview/evoker_crown_icon.png)

- 基础效果 + **+10% 唤魔法术强度**；
- 专属效果：佩戴时额外获得 **+1 级时运**与 **+1 级抢夺**（与工具附魔叠加）；
- 合成：`irons_spellbooks:evocation_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:high_seal`（锻造台）；
- 初版材质：沿用同一剪影和 UV；整套配色取自唤魔符文与高位法印的深绿/紫/金：
  暗绿描边（`#120F18` / `#1C3A2C` / `#2E6A4A`）、紫罗兰主体（`#7F5AB8`）、
  圣金高光（`#DDB14A`）、白色高光（`#F4F0FF`）与浅金闪光（`#FFE594`）；
- 佩戴预览：[evoker_crown_worn.png](preview/evoker_crown_worn.png)。

### 守望者之冠（Watcher Crown，`irons_spells_addenda:watcher_crown`，末影）

![守望者之冠图标](preview/watcher_crown_icon.png)

- 基础效果 + **+10% 末影法术强度**；
- 专属效果：**虚空保护与漂浮免疫**。佩戴时免疫漂浮效果（新的漂浮效果不会生效，
  已存在的漂浮效果会被移除）；当玩家掉到当前维度最低建筑高度以下时，传送到最近一次
  安全站立的位置（没有记录或该位置已不可用时，在 32 格内寻找可站立的地表），
  并清除下落距离。触发后皇冠不消耗，而是进入 **60 秒物品冷却**；冷却期间学派加成
  等佩戴属性照常生效。创造/旁观模式不触发；
- 合成：`irons_spellbooks:ender_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:void_echo`（锻造台）；
- 初版材质：沿用同一剪影和 UV；整套配色取自末影符文与 E 版虚空回响的深靛紫、紫晶与薄荷青：
  虚空靛描边（`#150C2B` / `#332054` / `#593485`）、紫晶主体（`#7446A6` / `#9253C7`）、
  紫罗兰高光（`#D391F6`）、薄荷青中心宝石（`#C3FFDF`）与回声青光（`#74CFBA`）；
- 佩戴预览：[watcher_crown_worn.png](preview/watcher_crown_worn.png)；
- 美术 brief：[watcher_crown.md](art_prompts/watcher_crown.md)。

### 堕天使之冠（Fallen Angel Crown，`irons_spells_addenda:fallen_angel_crown`，猩红）

![堕天使之冠图标](preview/fallen_angel_crown_icon.png)

- 基础效果 + **+10% 猩红法术强度**；
- 专属效果：**造成伤害的 15% 转化为生命回复**。`FallenAngelCrownHandler` 在
  `LivingDamageEvent.Post` 中读取最终实际伤害（已过护甲、药水和其它减伤），
  若伤害来源的实体是佩戴者且目标不是佩戴者本人，就为佩戴者 `heal` 该次伤害的 15%；
  治疗不会超过最大生命值。近战、投射物及能追溯到佩戴者的法术伤害都覆盖；
- **合成**（1.1.1 起）：`irons_spellbooks:blood_rune` + `irons_spells_addenda:gleaming_gold_crown` +
  `irons_spells_addenda:crimson_metal_ingot`（锻造台）；绯红金属锭的合成见 1.1.1 小节；
- 初版材质：沿用同一剪影和 UV；整套配色取自 Iron's 的猩红精华（`blood_vial`，
  游戏内显示名「猩红精华瓶」）中的暗红色阶：
  深酒红描边（`#321E21` / `#420000` / `#5B0716` / `#802D4E`）、
  血红主体（`#8C2538`）、玫瑰红高光（`#B74C60`），以及浅玫瑰中心宝石/闪光
  （`#D494A0` / `#DFAEB7`，由玫瑰高光提亮得到）；
- 佩戴预览：[fallen_angel_crown_worn.png](preview/fallen_angel_crown_worn.png)；
- 美术 brief：[fallen_angel_crown.md](art_prompts/fallen_angel_crown.md)。

**苍雷、神圣、唤魔、守望者、堕天使的实现**

- **苍雷之冠**：`ThunderCrownItem.curioTick` 在 `head` 槽始终维持两条临时属性修饰符：
  移速用 `Attributes.MOVEMENT_SPEED`（`ADD_MULTIPLIED_BASE`），攻速用与急迫效果相同的
  `Attributes.ATTACK_SPEED`（`ADD_MULTIPLIED_TOTAL`）。常态为 +10%，`level.isThundering()`
  时切换为 +20%，天气变化时移除旧修饰符并按新值重加，离开头饰槽或卸下时移除。
  原有的 `ThunderCrownHandler` 与 `LivingDamageEvent.Pre` 全部伤害加成已移除；
- **神圣金冠**：`ModAttributes` 注册可同步的玩家属性
  `irons_spells_addenda:villager_reputation`（0–1024），神圣金冠在 Curios `head` 槽以
  `ADD_VALUE` 提供 +75；`VillagerReputationMixin` 在 `Villager#updateSpecialPrices` 中把该属性
  加到村民声望。参考 Artifacts 村民草帽的同一注入点，但不依赖 Artifacts；
- **唤魔者之冠**：`EvokerCrownItem` 覆写 Curios 的 `getFortuneLevel` / `getLootingLevel`，
  在 `head` 槽各返回 1；Curios 自带的附魔/战利品 mixin 会把这两个等级加入时运与抢夺计算。
  效果语义参考 Artifacts 的迷信之帽与幸运围巾。
- **守望者之冠**：`WatcherCrownHandler` 在 `PlayerTickEvent.Post` 中跟随末影学派头饰，
  把玩家最后站立的地面（所在维度 + 坐标）记入玩家持久化数据；坠入虚空时用
  `teleportTo` 返回该点，重置下落距离，播放 `CHORUS_FRUIT_TELEPORT` 并在起点/落点生成
  `REVERSE_PORTAL` 粒子，再给皇冠添加 60 秒冷却。漂浮免疫由
  `MobEffectEvent.Applicable` 拒绝新效果与 `WatcherCrownItem.curioTick` 移除已有效果组成；
  救回后 60 秒冷却期间 `SchoolCrownItem` 的属性修饰符仍由 Curios 正常应用。
- **堕天使之冠**：`FallenAngelCrownHandler` 在 `LivingDamageEvent.Post` 中检查最终伤害来源；
  佩戴者造成伤害后回复最终伤害的 15%。`FallenAngelCrownItem` 提供 `LIFESTEAL_FRACTION`
  常量与 `SchoolCrownItem` 的属性接入，+10% 猩红法术强度由 `AttributeRegistry.BLOOD_SPELL_POWER` 提供；
  1.1.1 起其配方 JSON 为 `fallen_angel_crown.json`（猩红符文 / 闪耀金冠 / 绯红金属锭）。

### 虚空回响（Void Echo，`irons_spells_addenda:void_echo`）

![虚空回响图标](preview/void_echo_icon.png)

- `RARE`、堆叠 64、防火；纯材料，不是 Curios / 装备，没有属性或法术槽；
  主创造页与 Iron's materials 页可见。
- **获取**：将 `minecraft:amethyst_shard` 丢入虚空（例如末地等能接触虚空的维度）。物品越过世界最低建筑高度并继续下落约 10 格后，
  转化为等量的虚空回响，向上漂浮并回到掉落高度附近；可在漂回时接住。转化不需要配方。
- **实现**：`VoidEchoConversionHandler` 在 `EntityTickEvent.Post` 中检测下落的紫水晶碎片，
  条件与初速度参考 Create 6.0.10 的 Chromatic Compound → Shadow Steel：
  `(fallDistance + 3) / 50` 格/tick 的上升速度、无重力；`VoidEchoItem` 持续保持无重力，
  转化时播放紫水晶共鸣声并产生 `END_ROD` / `REVERSE_PORTAL` 粒子，掉落物上升时带稀疏尾迹。
  转化后的堆叠数量不变，并在延长生存时间后等待玩家接取。
- **用途**：已用于**守望者之冠**（末影学派）的锻造材料；
  与末影符文、闪耀金冠一起在锻造台合成。后续也可能用于「暗影刺客」，但尚未确定。
- **初版材质（E 版）**：16×16 图标是一只中空的紫晶回声环：紫水晶环壳围着透明的虚空核心，
  核心中悬着薄荷青/青绿色的回声，环壳内缘点缀蓝灰与青色晶面；
  十种不透明色为 `#150C2B` / `#332054` / `#593485` / `#9253C7` / `#D391F6` /
  `#F5DDFF` / `#496588` / `#388480` / `#74CFBA` / `#C3FFDF`。
  图标使用 `minecraft:item/generated` 模型，由 `tools/generate_void_echo_assets.py` 生成；
  来源为 [候选 E](art/void_echo_candidates/void_echo_e.png)；正式美术 brief 与设计想法见
  [void_echo.md](art_prompts/void_echo.md)。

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
- 设计稿见 [deepseek_staff_design.md](art/ai_chan_staff/deepseek/deepseek_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](art/ai_chan_staff/deepseek/gpt_model_prompt.md)。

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
- 设计稿见 [gpt_staff_design.md](art/ai_chan_staff/gpt/gpt_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](art/ai_chan_staff/gpt/gpt_model_prompt.md)。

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
- 设计稿见 [gemini_staff_design.md](art/ai_chan_staff/gemini/gemini_staff_design.md)，
  模型提示词见 [gpt_model_prompt.md](art/ai_chan_staff/gemini/gpt_model_prompt.md)。


## 0.4.2 八学派收藏成就

- 两个**挑战级**成就：
  - `irons_spells_addenda:eight_school_books`：**魔法图书馆 / Magic Library**，
    位于附魔法术书成就（`spell_book_diamond`）之后；
  - `irons_spells_addenda:eight_school_staves`：**万法皆通 / Master of All Magic**，
    位于匠师之杖成就（`staff_artificer`）之后。
- 两条挑战都要求在**物品栏内同时集齐**八件对应物品：物品栏里八学派各有一件才算数，
  只带过几件、存在箱子里或把法术书装备到 Curios 槽位都不计数；一旦获得则永久保留。
- 每条成就只有一条 `minecraft:inventory_changed` criterion，`conditions.items`
  同时列出八个学派标签，由原版触发器的多 predicate 分支扫描当前物品栏。
- 八学派：火焰、冰霜、闪电、神圣、末影、鲜血、唤魔、自然。
- 物品表、JSON 结构、判定与验收：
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
- 设计参考：[Gemini 高位法印概念图](art/evocation_staff/reference_high_seal_art.jpg)；
- 正式美术 brief：[high_seal.md](art_prompts/high_seal.md)；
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

![唤魔者魔典配方](art/evocation_staff/reference_evoker_spell_book_recipe.png)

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
  [gpt_nameless_grimoire_lectern_model_prompt.md](art/evocation_staff/gpt_nameless_grimoire_lectern_model_prompt.md)；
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
  模型已验收，可正式使用；美术 brief 存档见 [ender_scepter.md](art_prompts/ender_scepter.md)。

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
- 正式美术 brief：[无名魔典](art_prompts/nameless_grimoire.md)、[魔典法杖](art_prompts/grimoire_staff.md)；
  共用设定见 [evocation_shared.md](art_prompts/evocation_shared.md)。

![魔典法杖 3D 预览](preview/evocation_staff_model.png)
![魔典法杖第一人称预览](preview/evocation_staff_firstperson.png)
![魔典法杖 GUI 与末影权杖对比](preview/evocation_staff_gui_compare.png)

**成就**

| 成就 | 上游 | 解锁条件 | 描述 |
| --- | --- | --- | --- |
| 魔典法杖 / Grimoire Staff | 无名魔典 | 获得魔典法杖 | 把无名魔典固定在长者手杖上，让它替你导魔。 |

> 0.4.0 第二阶段已完成：新版美术/BEWLR 已接入并打包；末影权杖与花环/落樱模型已验收，
> 可正式使用；魔典法杖客户端目视验收待做。

> 艺术设计参考（Gemini）：[无名魔典](art/evocation_staff/reference_nameless_grimoire_art.jpg)、
> [魔典法杖](art/evocation_staff/reference_arcane_grimoire_staff_art.jpg)。
> 法杖参考图里的书是打开的，**杖头就是打开的书**；无名魔典物品本身是合上的书。
> 两者共用封面/金饰/宝石/书签的设计语言；正式魔典法杖已按 [grimoire_staff.md](art_prompts/grimoire_staff.md) 的混合 BEWLR 提示词制作。

## 0.3.2 花环 / 落樱模型验收

0.3.2 没有新增物品；它对花环手杖和落樱手杖的模型、配色、晶体与资源做了重新验收并重新打包。
两杖共用 159 个杖身元素、128×128 杖身图集和 64×64 晶体图集；晶体有 18 顶点、32 三角面。
两杖模型已验收，可正式使用。
完整验收数据和证据见 [validation.md](validation.md) 与
[staff_acceptance/README.md](art/staff_acceptance/README.md)。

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
- 旧的 201 元素 Blockbench 工程保留在 [wreath_staff/wreath_staff_java/](art/wreath_staff/wreath_staff_java/README.md)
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

![神圣金锭图标](preview/holy_gold_ingot_icon.png)

- **获取**：工作台 3×3，4 奥术源质 + 4 金锭 + 1 神圣珍珠；
- **属性**：纯材料，无效果；
- **材质**：16×16 图标，`tools/generate_material_assets.py` 生成。1.1.1 起采用候选 A
  「Faceted Holy Light」：浅圣金 / 象牙金主体，长倒角由紫水晶、淡紫、长春花蓝过渡到
  右端的奥术蓝，共 96 种不透明色与透明背景，与
  [候选 A](art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png) 逐像素一致；
  设计与提示词见 [holy_gold_ingot.md](art_prompts/holy_gold_ingot.md)。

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
- **属性**：10 个法术槽；装备时始终 +200 最大法力值。Iron's Spells 低于 4.0 时另有 +10% 雷霆法术强度；
  Iron's Spells 4.0 及以上时移除雷霆法术强度，改为 +25% Spell Projectile Speed；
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
