# 魔典法杖（Grimoire Staff）：配方、设定与造型

> 状态：0.4.0 已实现。文首是确定版；§0–§8 保留为设计过程
> （v2 里的中间物叫「异文魔典」，正式定名为「无名魔典」）。
> 物品 ID：`irons_spells_addenda:nameless_grimoire`（无名魔典 / Nameless Grimoire）；
> `irons_spells_addenda:evocation_staff`（魔典法杖 / Grimoire Staff）。
> 参考图：[reference_grimoire_staff.jpg](reference_grimoire_staff.jpg)。
> 相关：[配方方案集](evocation_staff_recipe_ideas.md)、[美术提示词索引](../../art_prompts/README.md)、
> [原版法杖模型参考](../../irons_staff_models/README.md)。

![参考图：黑金魔典 + 深色杖身（角色的翅膀和蓝色蝴蝶不属于法杖）](reference_grimoire_staff.jpg)

> 艺术设计参考（Gemini）：[无名魔典](reference_nameless_grimoire_art.jpg)、
> [魔典法杖](reference_arcane_grimoire_staff_art.jpg)。
> 法杖参考图里的书是打开的，**杖头就是打开的书**；无名魔典物品本身是合上的书。
> 两者共用封面/金饰/宝石/书签的设计语言。
> 正式魔典法杖按 [grimoire_staff.md](../../art_prompts/grimoire_staff.md) 的混合 BEWLR 提示词制作；
> §5 的 v2 配色/金饰细节是旧版，以参考图和该提示词为准。

## 确定版（0.4.0 已实现）

> 这一节是最终实现；下面的 §0–§8 是设计过程（中间物在 v2 里叫「异文魔典」，
> 正式定名「无名魔典」）。配方、数值与物品行为以本节为准。

### 物品

| 物品 | ID | 类型 / 稀有度 | 说明 |
| --- | --- | --- | --- |
| 无名魔典 / Nameless Grimoire | `irons_spells_addenda:nameless_grimoire` | `Item`，`UNCOMMON`，`stacksTo(1)` | 不是法术书，没有法术槽，不进 `#curios:spellbook` |
| 魔典法杖 / Grimoire Staff | `irons_spells_addenda:evocation_staff` | `StaffItem`，`RARE`，`stacksTo(1)`，防火 | 加入 `#irons_spellbooks:staff`；主手施法 |

### 配方

**无名魔典（工作台 3×3）**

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

**魔典法杖（工作台 3×3）**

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

### 属性（主手）

| 属性 | 数值 |
| --- | --- |
| 唤魔法术强度 | +15% |
| 法术强度 | +5% |
| 法术冷却缩减 | +10% |
| 攻击伤害 | 5 |
| 攻击速度 | 1.0 |

- `StaffTier`：攻击加成 `4.0`（1 基础 + 4 = 5）、攻速修正 `-3.0`（4 基础 - 3 = 1.0）；
  三条属性都用 `ADD_MULTIPLIED_BASE`，全部作用于 `MAINHAND`。
- `Rarity.RARE`、堆叠 1、防火；继承 `StaffItem`，加入 `#irons_spellbooks:staff`。

### 右键行为

- 主手手持无名魔典右击：动作栏提示 **「你无法解读书上的文字……」**；
  不施法、不打开 GUI、不消耗物品。
- 实现：`NamelessGrimoire#use`，语言键
  `message.irons_spells_addenda.nameless_grimoire.unreadable`。
- 它不是法术书：没有 `SpellContainer`，不进 Curios 法术书栏；魔典法杖才是施法道具。

### 资源与代码

- 物品类：`NamelessGrimoire`、`EvocationStaff`；注册：`ModItems`；创造页：`ModCreativeTabs`；
  法杖手臂姿态：`ClientSetup`（沿用 `ClientStaffItemExtensions`）。
- 配方：`data/irons_spells_addenda/recipe/nameless_grimoire.json`、
  `evocation_staff.json`。
- 进度：`data/irons_spells_addenda/advancement/nameless_grimoire.json`、
  `evocation_staff.json`。
- 语言：`assets/irons_spells_addenda/lang/{zh_cn,en_us}.json`。
- 贴图/模型（新版已接入）：
  - 无名魔典：`textures/item/nameless_grimoire.png`（16×16 图标）、
    `textures/item/nameless_grimoire_model.png`（64×64 皮肤）、
    `models/item/nameless_grimoire.json`（`neoforge:separate_transforms` +
    Iron's `template_spell_book_model` + GUI 平面图标）；
  - 魔典法杖：`textures/item/evocation_staff.png`（64×64 body 图集）、
    `textures/item/evocation_staff_pages.png`（64×64 书页/符文/链条图集）、
    `models/item/evocation_staff.json`（`builtin/entity` 外壳）、
    `models/item/evocation_staff_body.json`（53 元素静态 body）。
- 客户端：
  - `client/EvocationStaffRenderer.java`（BEWLR：body + 书页/符文/链条）；
  - `client/EvocationStaffPageModel.java`（打开书页网格）；
  - `client/EvocationStaffOrnaments.java`（符文/链条）；
  - `client/EvocationStaffClientExtensions.java`（保留 Iron's 手臂姿态 + BEWLR）；
  - `ClientSetup` 注册 body 额外模型和客户端扩展；`EvocationStaff#hasCustomRendering` 为 `true`。
- 生成器：`tools/generate_evocation_staff_assets.py`、`tools/generate_nameless_grimoire_assets.py`。
- 预览：`docs/preview/nameless_grimoire_icon.png`、`nameless_grimoire_model.png`、
  `evocation_staff_model.png`、`evocation_staff_firstperson.png`、
  `evocation_staff_gui_slot.png`、`evocation_staff_texture.png`、`evocation_staff_pages.png`。
- 正式美术 brief：[grimoire_staff.md](../../art_prompts/grimoire_staff.md)；
  共用设定与参考图见 [evocation_shared.md](../../art_prompts/evocation_shared.md)。

### 0.4.1 后续（未实现）

- 无名魔典 → 唤魔者魔典（`irons_spellbooks:evoker_spell_book`）的合成配方；
  这会改变无名魔典「不能当法术书」的定位，需要重新评估。
- 无名魔典可放进雕纹书架和讲台；需要加入对应的物品标签
  （如 `#minecraft:bookshelf_books` / `#minecraft:lectern_books`），
  并确认平铺图标方向。
- 这两项只记录，不在 0.4.0 实现。

## 0. 设计过程结论（v2）

> 最终配方/数值见上方确定版；本节以下保留为设计过程。

- **两步配方**：先做「异文魔典」，再和杖身、金锭、唤魔符文组装成魔典法杖。
- **不再有新掉落**：不用唤魔獠牙、不用恼鬼残翼、不用白羽；所有材料都是 1.20.1 已有的物品 + 两个新合成物。
- **门槛**：1 个唤魔符文（8 绿宝石 + 空白符文）+ 1 瓶稀有墨水 + 1 颗绿宝石；不需要打唤魔者。
- **设定**：书上是玩家看不懂的字迹；它不能当法术书，但能作为唤魔学派的「导魔体」；
  装到杖上、压上符文后，玩家才能借它催动唤魔法力。
- **造型**：黑皮书 + 金边/金角 + 绿宝石核心 + 一圈金色异文字符 + 金链/金箍 + 深色杖身 + 紫丝带；
  **没有翅膀，没有獠牙**。

## 1. 这次改了什么

| 反馈 | 调整 |
| --- | --- |
| 白羽看起来是角色的翅膀，不是法杖配件 | 删除白羽；法杖不再有翼；参考图只取书、金饰、宝石、杖身和紫/白点缀 |
| 尖牙是召唤物，做成掉落不合适 | 删除 `evoker_fang` 掉落；不再用尖牙做书扣 |
| 「魔典书壳」名字/配方有调整空间 | 改名「异文魔典 / Unread Grimoire」；配方加入绿宝石、稀有墨水、金锭 |
| 需要体现「玩家看不懂、不能当法术书、但能导魔」的设定 | 新增 §2 设定；异文魔典是普通物品，没有法术槽；最终法杖才是施法道具 |

## 2. 设定：为什么玩家需要一本看不懂的书

- **唤魔者可以空手施法**：挥动双手就能召出尖牙、恼鬼和护盾；玩家没有这种能力。
- **高位唤魔者的笔记是玩家看不懂的字母**：玩家能拿到/看到这些字迹，但读不出来。
- **笔记不能直接当法术书用**：它没有法术槽，不能装备到 Curios 的法术书栏，也不能让玩家学会法术。
- **但字迹本身能导魔**：玩家把字迹抄进自己的魔典，做成一本「读不懂、但能牵动唤魔法力」的书。
  书能导魔，却没有杖身作为「把手」，法力会散掉；所以要把它固定到杖头，再用唤魔符文压住。
- **结果**：异文魔典是法杖的「核心」，魔典法杖才是玩家的施法道具。
  玩家仍然读不懂书，但握住杖身时，字迹会顺着杖尖亮起来。

游戏表现：

- `unread_grimoire` 是普通 `Item`，`stacksTo(1)`，没有法术槽，不进 `#curios:spellbook`；
  右键只提示「你读不懂这些字迹」，不做任何施法。
- `evocation_staff` 是 `StaffItem`，正常施法；书只是它的合成核心和造型主体。
- 这样既保住了「玩家不能空手施法」的设定，也解释了为什么法杖需要一本书。

## 3. 配方

> 以下是 v2 设计过程（中间物「异文魔典」，正式名「无名魔典」）；
> 最终配方以文首「确定版」和实际代码为准。

### 3.1 异文魔典（Unread Grimoire，`unread_grimoire`）

```
皮革      黑染料     皮革
金锭      书         金锭
皮革      绿宝石     稀有墨水
```

- `minecraft:leather` ×3：黑色皮革封面
- `minecraft:black_dye` ×1：染黑
- `minecraft:gold_ingot` ×2：书角/书扣
- `minecraft:book` ×1：书页
- `minecraft:emerald` ×1：封面核心；绿宝石是 Iron's 官方唤魔 Focus，也是灾厄村民的「货币」
- `irons_spellbooks:rare_ink` ×1：抄上去的、玩家看不懂的字迹
- 产物：`irons_spells_addenda:unread_grimoire` ×1

这一步不需要打唤魔者，中期就能做（稀有墨水来自法师怪）；它是法杖的「半成品」，也是 JEI 里的目标提示。

> 变体：
> - 稀有墨水 → `minecraft:ink_sac`：更早，但少一点「魔法墨水」的味道。
> - 绿宝石 → `minecraft:emerald_block`：更贵、更「灾厄」，但收益只是造型，不建议。
> - 如果以后能把高位唤魔者的研究日志做成可获得物品，可以用它替换稀有墨水；现在不依赖它。

### 3.2 魔典法杖（Grimoire Staff，`evocation_staff`）

```
空         异文魔典    金锭
金锭       匠师之杖    金锭
空         唤魔符文    空
```

- `irons_spells_addenda:unread_grimoire` ×1：异文魔典，法杖的核心
- `minecraft:gold_ingot` ×3：书扣、金箍、短链
- `irons_spellbooks:artificer_cane` ×1：杖身（金/紫水晶/绯红木，和黑金配色搭）
- `irons_spellbooks:evocation_rune` ×1：封印/钥匙
- 产物：`irons_spells_addenda:evocation_staff` 魔典法杖 ×1

> 变体：
> - 匠师之杖 → 长者手杖：便宜，但黑金配色弱一点。
> - 3 金锭 → 2 金锭 + `minecraft:chain`：更「把书锁在杖上」的视觉，但配方会更怪。
> - 如果想让门槛更硬，把唤魔符文换成 2 个符文；不建议，会和唤魔者套装抢材料。

### 3.3 材料 → 部件 → 主题

| 材料 | 对应部件 | 灾厄/唤魔联系 |
| --- | --- | --- |
| 皮革 + 黑染料 | 黑色书封面 | 灾厄村民的深色书卷/法袍；黑书是「禁书」的视觉 |
| 书 | 书页 | 唤魔者魔典（Grimoire of Evokation）的「空白版」 |
| 金锭 | 书角、书扣、金箍、短链 | 不死图腾的金饰；灾厄金饰 |
| 绿宝石 | 封面核心 | 唤魔 Focus；灾厄村民的货币 |
| 稀有墨水 | 看不懂的字迹 | 高位唤魔者的笔记；玩家抄下来的异文 |
| 唤魔符文 | 封印/钥匙 | 唤魔学派符文；8 绿宝石 + 空白符文 |
| 匠师之杖 | 杖身 | Iron's 的施法杖基底 |

> 为什么不是紫水晶：参考图的紫宝石很好看，但绿宝石同时承担「唤魔 Focus + 灾厄货币 + 配方里的唤魔身份」，
> 比紫水晶更贴学派。紫色保留在书的内衬、丝带和图标阴影里就够了。

## 4. 获取难度与 1.20.1 移植

| 材料/机制 | 1.20.1 | 备注 |
| --- | --- | --- |
| 皮革/黑染料/金锭/书/绿宝石 | ✓ | 原版 |
| 稀有墨水 | ✓ | Iron's 1.20.1 的墨水系统；没有就换卓越墨水/墨囊 |
| 匠师之杖 | ✓ | Iron's 1.20.1 有；若 ID 不同，换长者手杖 |
| 唤魔符文 | ✓ | Iron's 1.20.1 的符文系统；8 绿宝石 + 空白符文 |
| 异文魔典/魔典法杖 | ✓ | 纯合成，不依赖版本内容 |
| 唤魔獠牙（旧方案） | — | 已取消：尖牙是召唤物，不做物品 |
| 不祥之瓶 | ✗ | 1.21 才有；本方案不使用 |
| 试炼密室/重锤/重核/微风棒 | ✗ | 1.21 才有；本方案不使用 |

- 总成本：8 绿宝石（符文）+ 1 绿宝石（封面）+ 稀有墨水 + 书 + 5 金锭 + 3 皮革 + 黑染料 + 匠师之杖。
- 不需要打唤魔者；符文可以自己合（8 绿宝石 + 空白符文），也可以从高位唤魔者身上拿（50%）。
- 没有新掉落，没有头颅，没有后期物品；1.20.1 移植时只需要换掉可能不同的 Iron's ID。
- 如果移植到 1.20.1 Forge，不需要处理战利品修改器（本方案没有掉落物），这是它比 A/G 省事的地方。

## 5. 造型

### 5.1 整体

- 一根深色杖身，顶端是一本**打开的书**；书是视觉主体，杖是把手。没有翅膀、没有獠牙。
- 主色：近黑书皮 + 金色书角/字符 + 绿宝石核心 + 象牙白书页 + 深紫内衬/丝带；
  正式版托座/金箍是紫蓝色奥术金属，杖尾是银蓝色。
- 参考图只取「打开的书当杖头、黑金/紫蓝配色、宝石、深色杖身、紫色内衬」；
  角色的白色翅膀、蓝色蝴蝶、军装都不属于法杖。蓝色蝴蝶最多做成施法时的短时粒子。

> §5 是 v2 造型过程；正式造型以 Gemini 参考图和
> [evocation_shared.md](../../art_prompts/evocation_shared.md) 的参考图与 [grimoire_staff.md](../../art_prompts/grimoire_staff.md) 的 GPT 提示词为准：
> 杖头是打开的书，托座是紫蓝金属 + 短链，杖尾是银蓝色；不是合上的书、不是金书扣。

部件关系（从上到下）：

```text
        [打开的书：米白书页 + 金色符文 + 封面/封底/金角/绿宝石]
                    |
        [紫蓝金属托座 / 绿宝石 / 短链 / 金环]
                    |
        [黑檀杖身 + 深紫丝带/握把]
                    |
        [银蓝杖尾]
```

### 5.2 杖头：打开的异文魔典

- 杖头是**打开的书**：左右两页展开，约 9×7×3 模型单位；书脊朝下卡在紫蓝金属托座里；
  封面/封底在书页两侧/背后，封面设计语言与无名魔典一致。
- 封面/封底：近黑（`#1E1B24`），边缘一圈金色细框，四角有金色书角；中央是金色太阳/罗盘状浮雕，
  中心嵌一颗方形绿宝石；打开时在书页两侧/背后可见。
- **异文字符**：封面/书页上有金色字符（8–12 个），模拟「玩家看不懂的字迹」；
  16×16 图标/贴图里只画 2–3 个金色点/短划，不要糊成一团。
- 书脊：金色/深紫，2–3 道凸起的箍；左右两页露出 2–3 层米白纸页，夹一条深紫色/品红书签带。
- 书扣：一条金色短链/书扣从书脊或书口连到杖头托座，把书「绑」在杖上；不需要獠牙。
- 可选：封面右下角一个很小的金色菱形/书角纹章（不要做成翅膀）；一条紫色丝带从书页间垂下来。

### 5.3 金链与金箍

- 配方里的 3 个金锭可以对应：书扣 1、托座/金箍 1、短链 1。
- 短链做 2–3 个链环，从书脊下端连到杖头；不要做太长，避免挡住书页。
- 金箍在杖头下方 1–2 道，和书脊的金色呼应。

### 5.4 杖身

- 深色木/黑檀质感，1.6–1.8 单位粗，总长约 40 单位；上端紫蓝金属托座，下端银蓝杖尾。
- 握把处缠深紫色布条/皮革，和书的内衬呼应；可以加一条细紫丝带垂下来。
- 杖尾做银蓝色尖锥，或一颗很小的绿宝石镶嵌；不要再加第二个大宝石，避免抢封面核心。

### 5.5 图标（16×16）

- 以「打开的书 + 金色书角 + 中央绿宝石 + 一圈金色字符」为主；书略微倾斜，
  杖杆从书下延伸到右下角。
- 书封面占图标上半 2/3，宝石在中心偏上；字符只画 2–3 个金色点/短划。
- 书扣/短链画成 1–2 个金色像素，不要和字符混在一起。
- **不要画翅膀**；翅膀是角色的，不是法杖的。

### 5.6 调色板

| 部位 | 颜色 | 参考 hex |
| --- | --- | --- |
| 书封面 | 近黑 | `#1E1B24` / `#2A2430` |
| 书内衬/丝带 | 深紫 | `#4B3A6B` / `#6A4C93` |
| 金饰/书角/字符 | 暖金 | `#D9A441` / `#F0C96A` |
| 绿宝石核心 | 唤魔绿 | `#2FBF71` / `#1E8F55` |
| 书页 | 象牙白 | `#F2EDE4` / `#CFC7BA` |
| 杖身 | 黑檀 | `#241C18` / `#3A2A20` |

### 5.7 可选特效

- 施法时从书页间飞出 2–3 只蓝色蝴蝶粒子（呼应参考图），只做短时粒子，不做常驻模型。
- 施放唤魔法术时，封面/书页上的金色字符短暂发亮；不需要整本书发光。
- 已实现混合 BEWLR：打开的书页轻微翻动/轻颤，金色符文上下浮动，短链轻摆；
  body 保持静态，书页/符文/链条由 `EvocationStaffRenderer` 绘制。

### 5.8 给画师/模型的短提示词

```text
A dark fantasy grimoire staff: an open black leather grimoire mounted upright on a dark wooden shaft,
two ivory pages with gold runes and gold page-corner protectors, a magenta bookmark,
dark purple covers with gold corner fittings and a gold sunburst rosette/emerald,
a purple-blue arcane-metal cradle with a central emerald and two short chains,
gold bands, a dark purple grip wrap with a magenta ribbon, a silver-blue pointed ferrule,
16x16 pixel-art item icon, clean silhouette, black/gold/emerald/ivory/magenta palette,
no wings, no fangs, no butterflies in the model.
```

## 6. 属性/进度建议

- 建议三条属性：+15% 唤魔强度、+5% 法术强度、+10% 冷却缩减。
- 如果想让「魔典」感更强，可以把冷却缩减换成 +20 最大法力值；
  但冷却缩减更贴唤魔学派「尖牙/护盾/召唤」的高频玩法。
- **不再给 +1 唤魔尖牙**：尖牙是召唤物，不是法杖上的部件，这个加成没有视觉/设定依据。
- 进度「异文入手 / Unread」：获得异文魔典；上游 `staff_artificer`；frame `task`。
- 进度「魔典入手 / The Grimoire」：获得魔典法杖；上游「异文入手」；frame `goal`。
- tooltip：
  - 异文魔典：「书页上写满了你一个字母也认不出的字迹。它不能当作法术书，但字里行间似乎有唤魔学派的法力在流动。」
  - 魔典法杖：「异文魔典被金箍固定在杖头。你仍然读不懂它，但握住杖身时，那些字迹会顺着杖尖亮起来。」

## 7. 实现备忘

> 以下是 v2 设计过程的示例 ID/JSON（`unread_grimoire` 是设计阶段名）；
> 最终实现（`nameless_grimoire` / `evocation_staff`）见文首「确定版」和实际代码。

### 7.1 物品

- `unread_grimoire`：`Item`，`stacksTo(1)`，`Rarity.UNCOMMON`；
  不是 `SpellBook`/`CastingItem`，不进 `#curios:spellbook`，没有法术槽；
  右键只显示一条「你读不懂这些字迹」的提示（可选）。
- `evocation_staff`：`StaffItem`，`Rarity.RARE`，`stacksTo(1)`，`fireResistant()`；
  `StaffTier` 用 §6 的三条属性；加入 `#irons_spellbooks:staff`。

### 7.2 配方 JSON

`data/irons_spells_addenda/recipe/unread_grimoire.json`：

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "LBL",
    "GCG",
    "LEI"
  ],
  "key": {
    "L": { "item": "minecraft:leather" },
    "B": { "item": "minecraft:black_dye" },
    "G": { "item": "minecraft:gold_ingot" },
    "C": { "item": "minecraft:book" },
    "E": { "item": "minecraft:emerald" },
    "I": { "item": "irons_spellbooks:rare_ink" }
  },
  "result": {
    "id": "irons_spells_addenda:unread_grimoire",
    "count": 1
  }
}
```

`data/irons_spells_addenda/recipe/evocation_staff.json`：

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    " CG",
    "GSG",
    " R "
  ],
  "key": {
    "C": { "item": "irons_spells_addenda:unread_grimoire" },
    "G": { "item": "minecraft:gold_ingot" },
    "S": { "item": "irons_spellbooks:artificer_cane" },
    "R": { "item": "irons_spellbooks:evocation_rune" }
  },
  "result": {
    "id": "irons_spells_addenda:evocation_staff",
    "count": 1
  }
}
```

> 注意：魔典法杖的 pattern 是 `" CG" / "GSG" / " R "`：左上空、中上异文魔典、右上金锭；
> 中间行金锭、杖、金锭；底行只有符文。这个配方没有任何掉落物，1.20.1 移植时不用写战利品表。

### 7.3 模型

- 已实现：`builtin/entity` 外壳 + 53 元素静态 body + 64×64 body/page 图集 +
  代码驱动的打开书页/符文/链条；`gui_light: front`，display 沿用 `ice_staff`。
- 元素数控制在 40–70 个；书页/符文/链条用低面数自定义网格，细节用贴图。
- 书页/符文/链条由 BEWLR 绘制，参考 `EnderScepterRenderer` 的混合方案。
- 图标单独 16×16；不要直接把 3D 模型缩小当图标。

## 8. 待确认

1. 书的名字：**异文魔典** / 灾厄秘典 / 无名魔典 / 唤魔异典？现在用「异文魔典 / Unread Grimoire」。
2. 封面宝石：**绿宝石**（唤魔 Focus）还是紫水晶（更贴参考图）？现在按绿宝石设计，紫色留给内衬/丝带。
3. 墨水：**稀有墨水**（魔法味）还是普通墨囊（更早）？
4. 金饰：**3 金锭**（书扣/金箍/短链）还是 2 金锭 + 锁链？
5. 属性：**冷却缩减**还是 +20 最大法力值？
6. 要不要右键读书的「你读不懂」提示？现在建议做，成本很低。
