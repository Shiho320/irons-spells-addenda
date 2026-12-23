# 唤魔学派法杖：合成配方点子

> 状态：设计稿（0.4.0 第二阶段，尚未实现）。本文只讨论配方、材料与获取路径；
> 模型、贴图与进度细节等主配方定下来后再补。
> 物品 ID 占位：`irons_spells_addenda:evocation_staff`；初版名称候选：尖牙权杖 / Fang Scepter、唤魔权杖 / Evoker's Scepter；
> 新主推名称：魔典法杖 / Grimoire Staff。
> 目标：配方或设计必须和**灾厄村民**和/或**唤魔学派**的整体特征对上；获取难度控制在中期——不碰头颅、不碰后期物品。
> 数据来源：Iron's Spells `1.21.1-3.16.3` 的物品、配方、掉落表、结构与 Minecraft 1.21.1 原版；整合包若改过数值，以实际为准。
> 相关文档：[末影权杖配方记录](../ender_scepter/ender_scepter_recipe_ideas.md)、[美术提示词索引](../../art_prompts/README.md)、
> [原版法杖模型参考](../../irons_staff_models/README.md)、[验证记录](../../validation.md)。

> 下面 7 个方案是备选，不是要求全部实现；通常只选 1 个主配方（+ 可选 prestige 变体）。

> **2026-12-02 实现：无名魔典 / 魔典法杖已完成（0.4.0）**，最终配方、属性、右键提示与资源见
> [grimoire_staff_design.md](grimoire_staff_design.md) 的「确定版」。设计阶段中间物叫「异文魔典」，
> 正式定名「无名魔典」；v2 不使用唤魔獠牙/恼鬼残翼/白羽，也不使用 1.21 的不祥之瓶。
> 下面的 A–G 保留为初版设计记录，其中 A/D/G 依赖的獠牙/残翼掉落按新设定不再推荐，B 仅 1.21。

## 0. 初版结论（A–G）

> 新主推见上方的魔典法杖；A 是初版的简化版，但依赖獠牙掉落，按新设定只保留为记录。

- **初版主推 A「尖牙权杖」**：1 只唤魔者掉 2 颗「唤魔獠牙」（按 3.1 的建议掉率），再加 1 个唤魔符文和 1 根长者手杖。
  中期、单新掉落、配方一眼看懂；獠牙就是唤魔学派「尖牙」系法术的实体化，也是原版唤魔者最醒目的攻击。
  **（按新设定，尖牙是召唤物，不能做成掉落；A 只保留为设计记录。）**
- **不想加新掉落就选 B「不祥权杖」**：掠夺者队长掉的不祥之瓶 + 绿宝石 + 长者手杖 + 唤魔符文。
  更早、更便宜，灾厄味最直接，但不需要打唤魔者。
- **想更「高位唤魔者」就选 C「高位法印杖」**：唤魔者要塞的高位唤魔者掉「高位法印」。
  仍然只是主世界结构，但结构更稀有、战斗更硬，适合往后放半档。
- **想做召唤/恼鬼主题就选 D「恼鬼杖」**：恼鬼掉「恼鬼残翼」。造型最飘，但刷恼鬼略烦。
- **E 府邸纹饰杖只建议做 prestige**：林地府邸的恼鬼纹饰 + 不死图腾，RNG 和消耗都偏高。
- **F 仪式版**：不做最终配方，做「空咒杖 + 击杀唤魔者」的觉醒，类似雷霆卷册的仪式。
- **G 两阶**：想做「学徒 → 权杖」进度线时再上，工作量翻倍。
- **红线**：不碰任何头颅；不碰下界合金/远古残骸/鞘翅/龙鳞/龙蛋/潜影壳/末地石；
  不吃唤魔者魔典（1% 唯一书）；不吃唤魔升级法球；不把不死图腾当主配方材料。

## 1. 唤魔学派与灾厄村民的素材库

### 1.1 唤魔学派是什么

Iron's 的唤魔学派共 17 个法术，按功能可以分成三组：

| 组 | 代表法术（中/英 ID） | 对配方的意义 |
| --- | --- | --- |
| 尖牙 | 唤魔尖牙（`fang_strike`）、尖牙漩涡（`fang_swirl`）、尖牙之环（`fang_ward`） | 尖牙是学派最直观的视觉符号；原版唤魔者也用尖牙攻击 |
| 召唤/造物 | 召唤恼鬼（`summon_vex`）、召唤骏马（`summon_horse`）、苦力怕之环（`chain_creeper`）、替罪羊（`scapegoat`） | 对应「召唤伤害」属性、恼鬼残翼等材料 |
| 诡术/功能 | 护盾术（`shield`）、隐身术（`invisibility`）、迟缓（`slow`）、呼啸之风（`gust`）、投掷（`throw`）、幽冥锤（`spectral_hammer`）、万箭齐发（`arrow_volley`）、烟火四射（`firecracker`） | 对应冷却缩减/施法速度；书、墨水、金饰都说得通 |

另外：

- 学派 Focus 是**绿宝石**：`#irons_spellbooks:evocation_focus` 里只有 `minecraft:emerald`；
  唤魔符文就是 8 个绿宝石 + 1 个空白符文。
- Iron's 官方描述是 “magical trickery and conjuration”，攻、防、辅助都沾一点，是覆盖面最广的学派。
- 彩蛋法术 Wololo 也在唤魔学派——如果要做彩蛋进度，可以从这里下手。

> 结论：唤魔学派的配方锚点应该是 **绿宝石 + 尖牙 + 召唤物 + 诡术**，而不是「随便加点紫色魔法」。

### 1.2 灾厄村民能提供什么

| 素材/来源 | 出处 | 和唤魔的关系 |
| --- | --- | --- |
| 绿宝石 | 村民交易、山地 | 唤魔 Focus；灾厄村民的「货币」 |
| 唤魔者 | 林地府邸、袭击 | 尖牙、恼鬼、不死图腾；唤魔学派的原型 |
| 不死图腾 | 唤魔者 100% 掉落 | 金 + 绿宝石；灾厄最标志性的掉落 |
| 不祥之瓶 | 掠夺者队长 100%（不在袭击中）、试炼密室宝库 | 1.21 的袭击开关；灾厄线最顺手的材料 |
| 不祥旗帜 | 掠夺者队长、前哨站 | 灾厄指挥旗；但 Java 版是带图案的白色旗帜，不是独立 ID |
| 恼鬼 | 唤魔者召唤 | 唤魔学派的「召唤物」代表 |
| 林地府邸 | 黑森林；制图师可用绿宝石 + 指南针换地图 | 唤魔者、卫道士、恼鬼纹饰 |
| 前哨站/袭击 | 掠夺者、卫道士、劫掠兽 | 弩、铁斧、灾厄旗帜 |
| 唤魔者要塞（Iron's） | 主世界丘陵/森林/沙漠/平原/热带草原，结构间距 85 区块 | 高位唤魔者、唤魔符文、唤魔者魔典 |
| 高位唤魔者（Iron's） | 唤魔者要塞的塔里 | 50% 唤魔符文（玩家击杀）、0–8 奥术源质、1 张随机唤魔学派卷轴、1–3 份墨水 |
| 唤魔符文（Iron's） | 8 绿宝石 + 空白符文；或高位唤魔者 50% | 学派符文；也是高位唤魔者套装的材料 |
| 唤魔者魔典（Iron's） | 唤魔者/高位唤魔者 1%（抢夺可到约 4%） | 唯一法术书；**不要当材料** |

> 不祥旗帜在 Java 版是 `minecraft:white_banner` 加图案/名称，不是 `minecraft:ominous_banner` 这样的独立物品。
> 想拿它做配方就得写组件判断，成本高；直接用不祥之瓶代替。

> 另外几个灾厄村民不适合当主材料：卫道士（铁斧/绿宝石，和唤魔无关）、劫掠兽（鞍不可合成）、
> 女巫（不是灾厄村民，掉落也没有唤魔味）、幻术师（Java 生存不自然生成，不能当门控）。

### 1.3 和现有法杖的分工

| 法杖 | 学派 | 阶段 | 定位 |
| --- | --- | --- | --- |
| 花环手杖 / 落樱手杖 | 自然 | 早中期 | 便宜、法力回复、自然强度 |
| 神圣十字 | 神圣 | 中期 | 慢重、近战/神圣打击 |
| 末影权杖 | 末影 | 后期（打龙 + 外岛） | 快轻、法术抗性、施法速度 |
| **唤魔法杖（本文）** | 唤魔 | **中期（灾厄村民）** | 尖牙/召唤、冷却缩减，玩法最像「法术机关枪」 |

唤魔杖不需要比末影权杖更强；它只要在「中期、灾厄村民、尖牙/召唤」这三个词上站住，就有存在感。

## 2. 门控与难度

### 2.1 只靠材料门控，不锁维度

原版 `minecraft:crafting_shaped` 只检查 3×3 网格，不检查玩家维度、进度或是否打过袭击。
所以「打过唤魔者才能做」只能靠**材料**：

1. **材料门控（推荐）**：配方里放一种「没打唤魔者就拿不到」的材料，比如唤魔獠牙、高位法印。
2. **战利品门控**：把关键部件塞进府邸/要塞箱子，或让唤魔者必掉；工作量比纯配方大。
3. **自定义配方/菜单**：`Recipe#matches` 拿不到玩家上下文，要自己写菜单，成本高，不建议为一把杖这么做。
4. **配方书/JEI 隐藏**：只影响看不看得见，不影响合不合得成，不能当门控。

### 2.2 材料阶段表

| 材料 | 中文 | 最早获取 | 门控强度 | 备注 |
| --- | --- | --- | --- | --- |
| `minecraft:emerald` | 绿宝石 | 村庄交易/山地 | 无 | 唤魔 Focus；8 个合 1 个唤魔符文 |
| `minecraft:emerald_block` | 绿宝石块 | 9 绿宝石 | 无 | 只适合 prestige/高位版 |
| `minecraft:book` | 书 | 甘蔗/村庄 | 无 | 魔典/诡术；廉价 |
| `minecraft:gold_ingot` | 金锭 | 矿洞/下界 | 无 | 图腾配色/灾厄金饰 |
| `minecraft:dark_oak_log` | 深色橡木原木 | 黑森林/府邸/前哨 | 无（生物群系） | 府邸/灾厄建筑；做杖身 |
| `minecraft:ominous_bottle` | 不祥之瓶 | 掠夺者队长 100%（不在袭击中）；试炼密室宝库 | 中期，易刷 | 喝了会触发袭击；做材料会消耗 |
| `minecraft:totem_of_undying` | 不死图腾 | 唤魔者 100% | 中期，消耗大 | 不建议主配方；prestige 可以 |
| `minecraft:vex_armor_trim_smithing_template` | 恼鬼盔甲纹饰 | 林地府邸随机箱子（约 50%） | 中期 RNG | 可复制；prestige |
| `irons_spellbooks:evocation_rune` | 唤魔符文 | 8 绿宝石 + 空白符文；或高位唤魔者 50% | 中期 | 学派符文；和套装抢材料 |
| `irons_spellbooks:blank_rune` | 空白符文 | 魔法结构箱子（地下墓穴/战场/法师塔/试炼密室等） | 中期 | 所有符文的前置 |
| `irons_spellbooks:arcane_essence` | 奥术源质 | 法师怪掉落/战利品 | 早期 | 通用魔法材料 |
| `irons_spellbooks:rare_ink` | 稀有墨水 | 法师怪掉落 | 早期 | 魔典/墨水主题 |
| `irons_spellbooks:graybeard_staff` | 长者手杖 | 木铲 + 铁锭 + 奥术源质 | 早期 | 最便宜的基底 |
| `irons_spellbooks:artificer_cane` | 匠师之杖 | 绯红木板 + 紫水晶 + 金锭 | 早期（需下界木材） | 风格基底 |
| `irons_spellbooks:evoker_spell_book` | 唤魔者魔典 | 唤魔者/高位唤魔者 1% | 稀有 RNG | **不要当材料** |
| `irons_spellbooks:evocation_upgrade_orb` | 唤魔升级法球 | 8 符文 + 升级法球 | 昂贵 | **不要当材料** |
| `irons_spellbooks:archevoker_helmet` 等 | 高位唤魔者套装 | 巫师基底 + 符文 + 源质 | 可合成 | **不要当材料** |

### 2.3 难度红线

- **不用任何头颅**：用户明确不要；原版也没有「唤魔者头颅」这种物品。
- **不用后期物品**：下界合金、远古残骸、鞘翅、龙鳞/龙息/龙蛋、潜影壳、末地石、紫颂花、重锤/重核、监守者/远古城市、附魔金苹果。
- **不用 1% RNG 的唯一物品**：唤魔者魔典既稀有又是法术书，吃了太可惜。
- **不用可合成的高位唤魔者套装当材料**：它能直接合成，等于绕开门控，而且吃装备很怪。
- **不把不死图腾/恼鬼纹饰当唯一门控**：最多 prestige。
- **不把不祥旗帜当配方材料**：组件匹配麻烦。
- **一把法杖最多消耗 1 只唤魔者或 1 座要塞**：不要把「刷 3 只唤魔者」当默认成本。

### 2.4 材料叙事 → 属性

| 材料 | 适合对应的属性/效果 |
| --- | --- |
| 绿宝石 | 唤魔法术强度（Focus） |
| 唤魔獠牙 | 尖牙法术等级、召唤伤害、攻击伤害 |
| 书 / 稀有墨水 | 冷却缩减、施法速度、最大法力值 |
| 金锭 | 法术抗性、护甲/生命 |
| 不祥之瓶 | 爆发/不祥主题、召唤伤害 |
| 恼鬼残翼 | 召唤伤害、施法时移动速度 |
| 高位法印 | 更高唤魔强度、唤魔法术抗性 |
| 深色橡木 | 杖身，不直接给属性 |

### 2.5 不建议使用的材料

| 材料 | 为什么不用 |
| --- | --- |
| 任何头颅 | 用户红线；也不符合唤魔学派 |
| 不死图腾 | 一次性保命道具，做主配方心理成本太高 |
| 唤魔者魔典 | 1% 唯一法术书；它本身是法术书 |
| 唤魔升级法球 | 8 符文 + 升级法球，比法杖还贵 |
| 高位唤魔者套装 | 可合成，不能当门控 |
| 不祥旗帜 | 不是独立 ID；组件匹配麻烦 |
| 恼鬼纹饰 | 府邸 RNG；只适合 prestige |
| 下界合金/末地材料 | 后期/其它学派门控 |
| 重锤/重核/监守者 | 1.21 试炼密室/远古城市内容，和灾厄无关 |
| 紫水晶/青金石/红石 | 没有唤魔/灾厄叙事，纯填充 |

## 3. 配方方案

### 方案 A：尖牙权杖（Fang Scepter）——主推

**门控**：1 只唤魔者（林地府邸/袭击）+ 1 个唤魔符文。

```
唤魔獠牙   绿宝石      唤魔獠牙
书         长者手杖    书
金锭       唤魔符文    金锭
```

- `irons_spells_addenda:evoker_fang` 唤魔獠牙 ×2（新掉落，见 3.1）
- `minecraft:emerald` 绿宝石 ×1
- `minecraft:book` 书 ×2
- `minecraft:gold_ingot` 金锭 ×2
- `irons_spellbooks:graybeard_staff` 长者手杖 ×1
- `irons_spellbooks:evocation_rune` 唤魔符文 ×1
- 产物：`irons_spells_addenda:evocation_staff` 尖牙权杖 ×1

**为什么贴合**

- 獠牙 = 唤魔学派最标志性的「尖牙」系（唤魔尖牙/尖牙漩涡/尖牙之环），也是原版唤魔者最醒目的攻击；
- 绿宝石 = Iron's 官方唤魔 Focus；
- 书 = 唤魔者魔典/诡术；金锭 = 不死图腾的配色；
- 唤魔符文把配方钉在唤魔学派，而不是「随便一把魔法杖」。

**优点**

- 单新掉落、单配方，工作量最小；
- A 版按掉 2 颗獠牙设计，一只唤魔者就够；林地府邸和袭击里都能遇到唤魔者；
- 不消耗图腾/魔典/升级法球，不和现有装备抢关键材料；
- 材料 6 种，3×3 一眼看懂；基底是最便宜的长者手杖。

**缺点**

- 必须找到并击败一只唤魔者；对纯新手来说，府邸/袭击不是「路过就有」；
- 需要 1 个空白符文（魔法结构战利品）来合唤魔符文；
- 书/金锭略微「填充」；如果觉得不够味，把书换成稀有墨水（见变体）。

**变体**

- **墨水版**：2 本书 → 1 本书 + 1 稀有墨水；更像「魔典」，但多一种材料。
- **匠师版**：长者手杖 → 匠师之杖；金/紫水晶/绯红木更贵，造型更「权杖」。
- **不对称版**（不推荐）：只放 1 颗獠牙，省材料但视觉弱。

**造型提示**：深色橡木/胡桃木杖身，金箍，顶端两枚白色獠牙相对弯成冠，中间嵌一颗绿宝石；杖身挂一小片书页或墨水瓶。

### 方案 B：不祥权杖（Ominous Scepter）——零新增掉落的平民版

**门控**：1 个掠夺者队长（不祥之瓶）+ 1 个唤魔符文；不需要打唤魔者。

```
绿宝石      不祥之瓶     绿宝石
书          长者手杖     书
金锭        唤魔符文     金锭
```

- `minecraft:emerald` ×2
- `minecraft:ominous_bottle` ×1
- `minecraft:book` ×2
- `minecraft:gold_ingot` ×2
- `irons_spellbooks:graybeard_staff` ×1
- `irons_spellbooks:evocation_rune` ×1
- 产物：`irons_spells_addenda:evocation_staff` ×1

**为什么贴合**

- 不祥之瓶是 1.21 灾厄线的核心物品：掠夺者队长必掉，喝下触发袭击；
- 绿宝石 Focus + 金锭（图腾配色）+ 书，整体还是「灾厄魔法」的调子；
- 不需要打唤魔者，适合作为「路过前哨站就能起步」的版本。

**优点**

- 零新增掉落，纯原版 + Iron's 材料；
- 掠夺者队长在前哨站/巡逻队就能刷，比府邸稳定；
- 成本低：2 绿宝石 + 8 绿宝石（符文）+ 长者手杖；
- 如果以后想加 A，B 可以保留为「另一个配方」，或直接替换。

**缺点**

- 没有唤魔者参与，和「唤魔学派」的联系主要靠绿宝石/符文，味道比 A 淡；
- 不祥之瓶本身是袭击开关，做材料等于放弃一次袭击；
- 10 个绿宝石（含符文），对「中期法杖」来说略便宜，可能压过花环手杖的定位；
- 如果整合包把不祥之瓶改了来源，门控会失效。

**变体**

- **加料版**：加 1 个奥术源质或 1 瓶稀有墨水，把成本抬到和 A 接近。
- **双瓶版**：不祥之瓶 ×2，强调「把不祥封进杖里」；瓶子是消耗品，摆两个占格子。
- **唤魔版**：把 1 个绿宝石换成唤魔獠牙，变成 A/B 的中间态。

**造型提示**：深色杖身，顶端一颗绿色玻璃瓶，瓶口用金箍封住，瓶内黑绿色不祥烟雾；两侧嵌绿宝石碎片。

### 方案 C：高位法印杖（Archevoker's Sigil）——要塞线

**门控**：找到唤魔者要塞 + 击败高位唤魔者 + 1 个唤魔符文。

```
绿宝石      高位法印     绿宝石
书          匠师之杖     书
金锭        唤魔符文     金锭
```

- `minecraft:emerald` ×2
- `irons_spells_addenda:archevoker_sigil` 高位法印 ×1（新掉落，见 3.1）
- `minecraft:book` ×2
- `minecraft:gold_ingot` ×2
- `irons_spellbooks:artificer_cane` ×1
- `irons_spellbooks:evocation_rune` ×1
- 产物：`irons_spells_addenda:evocation_staff` ×1

**为什么贴合**

- 高位唤魔者是 Iron's 的「精英唤魔者」，要塞塔里刷；法印就是它的指挥信物；
- 匠师之杖（金/紫水晶/绯红木）比长者手杖更「权杖」，配高位身份；
- 绿宝石 + 符文继续锁唤魔学派。

**优点**

- 唤魔味道最正：要塞 + 高位唤魔者 + 法印；
- 仍然只是主世界结构，不需要末地/下界合金；
- 要塞有箱子、有敌对灾厄村民，探索回报不止法印；
- 适合做「0.4.0 第二阶段的正统法杖」，把 A 留给更轻的路线。

**缺点**

- 唤魔者要塞间距 85 区块，没有制图师地图，纯靠探索/`/locate`；
- 高位唤魔者会放唤魔法术，战斗比普通唤魔者硬；
- 多一个新掉落 + 一个更贵的基底；
- 2 绿宝石 + 8 绿宝石（符文）= 10 绿宝石，和 B 同价，但结构风险高很多。

**变体**

- **绿宝石块版**：2 绿宝石 → 1 绿宝石块，更「高位」，但总成本 +7 绿宝石。
- **长者版**：匠师之杖 → 长者手杖，降成本，但权杖感弱。
- **符文替代版**：高位法印 + 2 唤魔符文，强调「高位」，但和套装抢符文更凶。

**造型提示**：高而直的深色杖身，顶端一枚环形法印托着绿宝石块，法印边缘有灾厄金饰；杖身缠高位唤魔者的深色布条。

### 方案 D：恼鬼杖（Vex Staff）——召唤线

**门控**：1 只唤魔者 + 2 只恼鬼（残翼）。

```
恼鬼残翼    绿宝石      恼鬼残翼
书          长者手杖    书
金锭        唤魔符文    金锭
```

- `irons_spells_addenda:vex_wing` 恼鬼残翼 ×2（新掉落，见 3.1）
- `minecraft:emerald` ×1
- `minecraft:book` ×2
- `minecraft:gold_ingot` ×2
- `irons_spellbooks:graybeard_staff` ×1
- `irons_spellbooks:evocation_rune` ×1
- 产物：`irons_spells_addenda:evocation_staff` ×1

**为什么贴合**

- 召唤恼鬼是唤魔学派的招牌召唤术，恼鬼也是唤魔者最烦人的召唤物；
- 残翼做杖头两侧的「浮翼」，和尖牙版形成两种完全不同的轮廓；
- 如果法杖给「召唤伤害」，材料叙事最顺。

**优点**

- 造型辨识度最高：两片苍白残翼托着绿宝石，可以做轻微浮动；
- 不依赖新结构；唤魔者一次召 3 只恼鬼，够 2 片翅膀；
- 和「召唤伤害」属性天然对应。

**缺点**

- 刷恼鬼烦：会飞、会穿墙、有时限；唤魔者死后要赶在恼鬼消失前杀；
- 如果 Iron's 的召唤恼鬼用的是自定义实体，掉落表要单独处理；
- 残翼是「生物部件」，虽然不是头颅，但接受度要看美术；
- 比 A 多一步「刷恼鬼」，不算难，但体感不如下矿井打一只唤魔者直接。

**变体**

- **单翼版**：1 片残翼 + 1 颗獠牙，混合 A/D，造型更「杂」。
- **恼鬼之环版**：4 片残翼围 1 绿宝石，成本翻倍，适合 prestige。
- **风筝版**：残翼 + 线 + 绿宝石，玩「召唤/操控」梗，但线没有实际用途。

**造型提示**：细长深色杖身，顶端两片半透明的苍白残翼向两侧展开，中间悬一颗绿宝石；杖尾挂一枚小铃铛/骨片。

### 方案 E：府邸纹饰杖（Mansion Trim Staff）——prestige，不建议主配方

**门控**：林地府邸（恼鬼纹饰）+ 唤魔者（不死图腾）+ 唤魔符文。

```
恼鬼盔甲纹饰  绿宝石块   恼鬼盔甲纹饰
书            匠师之杖   书
不死图腾      唤魔符文   金锭
```

- `minecraft:vex_armor_trim_smithing_template` ×2
- `minecraft:emerald_block` ×1
- `minecraft:book` ×2
- `minecraft:gold_ingot` ×1
- `irons_spellbooks:artificer_cane` ×1
- `minecraft:totem_of_undying` ×1
- `irons_spellbooks:evocation_rune` ×1
- 产物：`irons_spells_addenda:evocation_staff` ×1

**为什么贴合**

- 林地府邸 + 唤魔者 + 恼鬼纹饰 + 不死图腾，几乎把灾厄村民的「全家桶」凑齐了；
- 适合做「收藏/展示」向的法杖，而不是第一把。

**优点**

- 灾厄味最浓；纹饰和绿宝石块一眼就是「府邸战利品」；
- 可以做成隐藏挑战/皮肤，给收集党一个目标；
- 纹饰可复制，理论上不是一次性。

**缺点**

- 纹饰是府邸随机箱子（约 50%），要 2 个就得开很多箱子或复制（7 钻石/次）；
- 不死图腾是保命道具，吃掉心理成本高；
- 9 绿宝石（块）+ 8 绿宝石（符文）+ 图腾 + 2 纹饰，成本远高于 A/B；
- 材料 7 种，3×3 已经有点挤；
- 对「难度不要过高」的要求来说，这个方案超标。

**建议**：只作为 prestige 皮肤/隐藏挑战，不要做唯一配方。如果一定要用，把纹饰减到 1 个、图腾改成可选。

**造型提示**：厚重的深色橡木杖身，纹饰沿杖身包一圈，顶端绿宝石块 + 图腾金片；整体像「府邸权杖」而不是轻便法杖。

### 方案 F：仪式·以牙还牙（Ritual）——不做最终配方

**思路**：先做一把「空咒杖」，再让唤魔者的死完成最后一步。

**F-1 空咒杖（`irons_spells_addenda:hex_staff_blank`）**

```
深色橡木   绿宝石      深色橡木
金锭       木棍        金锭
书         深色橡木    书
```

- `minecraft:dark_oak_log` ×3
- `minecraft:emerald` ×1
- `minecraft:gold_ingot` ×2
- `minecraft:stick` ×1
- `minecraft:book` ×2
- 产物：`irons_spells_addenda:hex_staff_blank` ×1

**F-2 觉醒**

手持空咒杖参与击杀唤魔者：唤魔者死亡时，空咒杖吸收獠牙，变成尖牙权杖；消耗空咒杖，播放尖牙粒子/音效，给一条提示。

**为什么贴合**

- 用唤魔者的死给杖「开光」，比单纯把獠牙摆进 3×3 更有仪式感；
- 和雷霆卷册的「雷雨天右击地面」是同一套设计语言（本模组已有的先例）；
- 不需要新增掉落，唤魔者本身就是钥匙。

**优点**

- 叙事最强；一把「没做完的杖」+ 一次击杀，比配方更有记忆点；
- 不需要新掉落，减少战利品表工作；
- 空咒杖可以提前做，降低「找到唤魔者之前无事可做」的空窗。

**缺点**

- 需要事件处理（`LivingDeathEvent` + 替换主手物品 + 粒子/音效）；
- 只认击杀者，多人联机时归属要写清楚；
- 玩家可能不知道要「拿着空杖杀唤魔者」，需要 tooltip/JEI 提示；
- 创造模式/测试时不好复现，需要额外命令或调试手段。

**变体**

- **要求法杖补刀**：必须用空咒杖造成最后一击，仪式感更强，但容易失败。
- **要求林地府邸**：只在府邸内击杀才生效，门控更硬，但限制太死。
- **反向**：先做尖牙权杖，再用唤魔者之血「升级」，那就是另一条线了。

**造型提示**：空咒杖是未完成的深色杖身，顶端只有一个空的金托；觉醒后金托里长出两颗獠牙和绿宝石。

### 方案 G：两阶·学徒咒杖（Apprentice → Scepter）——想做进度线时

**G-1 学徒咒杖（`irons_spells_addenda:apprentice_hex_staff`）**

```
空         绿宝石      空
书         长者手杖    书
金锭       深色橡木    金锭
```

- `minecraft:emerald` ×1
- `minecraft:book` ×2
- `minecraft:gold_ingot` ×2
- `minecraft:dark_oak_log` ×1
- `irons_spellbooks:graybeard_staff` ×1
- 产物：`irons_spells_addenda:apprentice_hex_staff` ×1

**G-2 锻造台升级**

| 模板 | 基底 | 添加物 | 产物 |
| --- | --- | --- | --- |
| `irons_spellbooks:evocation_rune` | 学徒咒杖 | `irons_spells_addenda:evoker_fang` | 尖牙权杖 |

- 用唤魔符文当模板，和 Iron's 的高位唤魔者套装（同样是符文当模板）保持一致；
- 最终只吃 1 颗獠牙 + 1 个符文，比 A 的 2 颗獠牙更省。

**为什么贴合**

- 学徒 → 权杖，正好对应「唤魔学派覆盖面最广、从戏法到高阶法术」的设定；
- 锻造台升级比再写一个 3×3 更有「成长」感；
- 和落樱手杖的锻造台转换、Iron's 的套装升级是同一套操作。

**优点**

- 前期就能做学徒杖，先给一点唤魔强度；
- 最终升级目标明确，玩家知道该去刷什么；
- 锻造台只吃 1 獠牙，比 A 友好。

**缺点**

- 两个物品、两条配方、两套图标/语言键，工作量翻倍；
- 学徒杖是「半成品」，如果玩家直接走 A，它就没人做；
- 需要决定学徒杖是否也能施法/是否有属性；如果太强，会抢最终杖的位置。

**建议**：只在明确想做「唤魔学派进度线」时使用；否则 A 的单配方更干净。

**造型提示**：学徒杖是素木 + 金箍 + 一颗小绿宝石；升级后金箍裂开，长出獠牙和更大的绿宝石。

### 3.1 新增物品/掉落占位

| 物品 | 占位 ID | 来源 | 建议掉率 | 用途 |
| --- | --- | --- | --- | --- |
| 唤魔獠牙 / Evoker Fang（已取消） | `irons_spells_addenda:evoker_fang` | — | —（尖牙是召唤物，不做物品） | 初版 A、G |
| 恼鬼残翼 / Vex Wing（仅记录） | `irons_spells_addenda:vex_wing` | `minecraft:vex` | —（仅记录；恼鬼是召唤物） | 初版 D |
| 高位法印 / Archevoker's Sigil | `irons_spells_addenda:archevoker_sigil` | `irons_spellbooks:archevoker` | 1 个，100% | C |
| 空咒杖 / Blank Hex Staff | `irons_spells_addenda:hex_staff_blank` | 合成 | — | F |
| 学徒咒杖 / Apprentice Hex Staff | `irons_spells_addenda:apprentice_hex_staff` | 合成 | — | G |
| 无名魔典 / Nameless Grimoire | `irons_spells_addenda:nameless_grimoire` | 合成 | — | H（已实现） |

> 按新设定，唤魔尖牙是召唤物，不做掉落；A/G 的獠牙、D 的恼鬼残翼都只保留为设计记录。
> H（新主推）不使用任何新掉落；它的中间物「无名魔典」是纯合成，详见 [grimoire_staff_design.md](grimoire_staff_design.md)。

**关于恼鬼残翼**

> 仅记录：按新设定，恼鬼也是召唤物，不建议做成掉落物；D 只保留为设计记录。

- 原版恼鬼由唤魔者召唤，一次 3 只；如果 Iron's 的 `summon_vex` 召唤的也是 `minecraft:vex`，同一条掉落表就能覆盖。
- 如果 Iron's 用的是自定义召唤物，需要单独处理；最省事的做法是给 `minecraft:vex` 和 Iron's 的召唤物都挂同一条掉落。
- 如果坚持要做（不推荐），掉率给 100%，不要让玩家和概率搏斗；但按新设定，恼鬼是召唤物，最好不做掉落。

**关于高位法印**

- 高位唤魔者本身已经是「要塞 + 战斗」的双重门控，法印再做成概率掉就会很折磨；建议 100%。
- 如果担心太容易，可以把「要塞」本身做难（比如加守卫），而不是砍掉率。

## 4. 对比表

| 方案 | 门控（最早） | 关键材料 | 新增掉落 | 额外物品 | 成本 | 实现成本 | 推荐度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **H 魔典法杖** | 无需打唤魔者（符文可合成） | 无名魔典 + 奥术锭 + 符文 | 无 | 无名魔典 | 中低 | 低 | ★★★ 已实现 |
| A 尖牙权杖 | 1 只唤魔者 | 獠牙 + 符文 + 绿宝石 | 獠牙 | 无 | 中低 | 低 | ★ 需獠牙掉落（仅记录） |
| B 不祥权杖 | 掠夺者队长 | 不祥之瓶 + 符文 + 绿宝石 | 无 | 无 | 低 | 最低 | ★★ 1.21 限定 |
| C 高位法印杖 | 唤魔者要塞 + 高位唤魔者 | 法印 + 符文 + 绿宝石 | 法印 | 无 | 中 | 中 | ★★ 后期向 |
| D 恼鬼杖 | 唤魔者 + 2 恼鬼 | 残翼 + 符文 + 绿宝石 | 残翼 | 无 | 中 | 中 | ★ 需残翼掉落（仅记录） |
| E 府邸纹饰杖 | 府邸 + 唤魔者 | 纹饰 + 图腾 + 绿宝石块 | 无 | 无 | 高 | 低 | ★ prestige |
| F 仪式杖 | 唤魔者 | 空咒杖 + 击杀 | 无 | 空咒杖 | 低 | 中 | ★★ 彩蛋 |
| G 两阶 | 唤魔者 + 符文 | 学徒杖 + 獠牙 | 獠牙 | 学徒杖 | 中 | 中高 | ★ 需獠牙掉落（仅记录） |

> 难度对照：H 已实现（无名魔典 + 奥术锭 + 符文，无新掉落，也不需要打唤魔者）；
> A/D/G 依赖獠牙/残翼掉落，按新设定只保留为设计记录；B 是 1.21 限定；E 是 prestige；F 是仪式。
> H 的总成本约 10 绿宝石（符文 + 2 个封面宝石）+ 附魔书 + 墨囊；A 约 9 绿宝石 + 1 只唤魔者；B/C 约 10 绿宝石 + 1 个队长/1 座要塞。

## 5. 推荐组合

### 5.1 如果 0.4.0 第二阶段只做一把

**选 H：魔典法杖**（两步配方，详见 [grimoire_staff_design.md](grimoire_staff_design.md)）。

理由：

- 无名魔典可以提前做，实际门槛是「唤魔符文 + 附魔书 + 墨囊 + 2 绿宝石」，不需要打唤魔者；
- 配方里的每种材料都能在模型上找到对应部件（书、金饰、绿宝石、符文、杖身），比 A 更像「在做法杖」；
- 无新掉落、无白羽/獠牙，1.20.1 可移植；
- 设定上解释了「玩家不能空手施法，需要一本读不懂的魔典导魔」。

**A 的处理**：A 依赖「唤魔獠牙」掉落；按新设定尖牙是召唤物，不做物品，所以 A 只保留为设计记录，不再推荐。

### 5.2 如果不想加任何掉落

**选 B：不祥权杖。**

- 零新增物品，纯原版 + Iron's 材料；
- 掠夺者队长比唤魔者好找，适合作为「第一步」；
- 代价是唤魔味道淡一点，且不祥之瓶是袭击开关。
- **注意**：不祥之瓶是 1.21 内容；如果要移植 1.20.1，B 不可用，改用 H。

### 5.3 如果想更「高位唤魔者」

**选 C：高位法印杖。**

- 要塞 + 高位唤魔者，是「唤魔学派精英」的叙事顶点；
- 仍然只是主世界，不违反「难度不要过高」；
- 适合放在 0.4.0 之后，或作为 H 之后的第二把（C 的法印/要塞线比 H 更晚）。

### 5.4 prestige / 彩蛋

- **E 府邸纹饰杖**：只做皮肤/隐藏挑战，不做唯一配方。
- **F 仪式杖**：如果喜欢雷霆卷册那套仪式，可以做；否则 H 的两步配方更直接。
- **G 两阶**：依赖「唤魔獠牙」掉落，按新设定不推荐；如果以后改成不用獠牙的升级材料，再考虑。

### 5.5 不建议作为主配方

- **不死图腾**：保命道具，吃掉心疼；最多 prestige。
- **唤魔者魔典**：1% 唯一书，吃了太可惜。
- **唤魔升级法球**：8 符文 + 升级法球，比法杖贵。
- **高位唤魔者套装**：可合成，不能当门控。
- **不祥旗帜**：不是独立 ID。
- **唤魔獠牙/恼鬼残翼**：尖牙/恼鬼是召唤物，不做掉落；A/D/G 只保留为设计记录。
- **任何头颅/后期材料**：违反需求。

## 6. 实现备忘

> 本节多数内容是初版 A 的实现记录（含已取消的獠牙掉落）。新主推 H 的实现见
> [grimoire_staff_design.md](grimoire_staff_design.md)。

### 6.1 方案 A 的配方 JSON

> **初版 A，现不推荐**：依赖唤魔獠牙掉落；按新设定尖牙是召唤物，不做物品。
> 新主推见 [grimoire_staff_design.md](grimoire_staff_design.md)。

`data/irons_spells_addenda/recipe/evocation_staff.json`：

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "FEF",
    "BSB",
    "GRG"
  ],
  "key": {
    "F": { "item": "irons_spells_addenda:evoker_fang" },
    "E": { "item": "minecraft:emerald" },
    "B": { "item": "minecraft:book" },
    "S": { "item": "irons_spellbooks:graybeard_staff" },
    "G": { "item": "minecraft:gold_ingot" },
    "R": { "item": "irons_spellbooks:evocation_rune" }
  },
  "result": {
    "id": "irons_spells_addenda:evocation_staff",
    "count": 1
  }
}
```

> 1.21.1 的配方 `result` 用 `id`，不是旧版的 `item`；现有末影权杖/花环手杖配方也是这个格式。

### 6.2 唤魔獠牙的掉落

> **已取消（2026-12-02）**：尖牙是召唤物，不做物品；本节只保留为初版 A 的记录，不要实现。
> 新主推 H 没有任何新掉落。

**做法一：代码掉落（最省事）**

在 `LivingDeathEvent` 里判断 `event.getEntity() instanceof Evoker` 且击杀者是玩家，
直接 `spawnAtLocation(new ItemStack(ModItems.EVOKER_FANG.get(), 2))`。

- 优点：不用写数据包，逻辑一眼看懂；
- 缺点：抢夺/掉落条件要自己写，和 Iron's 的战利品风格不统一。

**做法二：战利品表 + 全局修改器（更规范）**

`data/irons_spells_addenda/loot_table/entities/evoker_fang.json`：

```json
{
  "type": "minecraft:entity",
  "pools": [
    {
      "rolls": 1,
      "entries": [
        {
          "type": "minecraft:item",
          "name": "irons_spells_addenda:evoker_fang",
          "functions": [
            { "function": "minecraft:set_count", "count": 2 },
            {
              "function": "minecraft:enchanted_count_increase",
              "enchantment": "minecraft:looting",
              "count": {
                "type": "minecraft:uniform",
                "min": 0.0,
                "max": 1.0
              }
            }
          ]
        }
      ]
    }
  ]
}
```

`data/irons_spells_addenda/loot_modifiers/evoker_fang.json`：

```json
{
  "type": "neoforge:add_table",
  "conditions": [
    {
      "condition": "minecraft:entity_properties",
      "entity": "this",
      "predicate": { "type": "minecraft:evoker" }
    },
    { "condition": "minecraft:killed_by_player" }
  ],
  "table": "irons_spells_addenda:entities/evoker_fang"
}
```

再在 `data/neoforge/loot_modifiers/global_loot_modifiers.json` 里登记：

```json
{
  "replace": false,
  "entries": [
    "irons_spells_addenda:evoker_fang"
  ]
}
```

> Iron's 自己用的是 `irons_spellbooks:append_loot`；如果不想依赖它的序列化器，
> 用 NeoForge 的 `neoforge:add_table` 更稳。多个模组的 `global_loot_modifiers.json` 条目会叠加，`replace` 保持 `false`。

### 6.3 物品、标签与属性

**注册**

- 物品 ID：`irons_spells_addenda:evocation_staff`；
- 继承 `StaffItem`；
- `Rarity.RARE`（如果 C 走独立变体，再单独注册 `EPIC` 物品）、`stacksTo(1)`、`fireResistant()`；
- `attributes(ExtendedSwordItem.createAttributes(TIER))`；
- 加入 `data/irons_spellbooks/tags/item/staff.json` 的 `values`；
- 不进 `#curios:spellbook`（它不是法术书）。

**建议属性（方案 A）**

| 属性 | 数值 | 说明 |
| --- | --- | --- |
| 唤魔法术强度 | +15% | 学派主属性 |
| 法术强度 | +5% | 通用 |
| 法术冷却缩减 | +10% | 尖牙/护盾/召唤更频繁 |
| 攻击伤害 | 6 | 1 基础 + 5 |
| 攻击速度 | 1.2 | 4 基础 - 2.8 |

- `StaffTier` 里的三条 `AttributeContainer` 都用 `ADD_MULTIPLIED_BASE`；
- 如果不想给冷却缩减，可以换成 `+10% 召唤伤害`（`AttributeRegistry.SUMMON_DAMAGE`）；但它只对召唤物有效，泛用性低。

**可选特殊效果：+1 唤魔尖牙等级**

- 主手时给 `SpellRegistry.FANG_STRIKE_SPELL` +1 级，和神圣十字给神圣打击 +1 是同一套做法；
- 实现参考 `HolyCrossLevelHandler`：监听 `ModifySpellLevelEvent`，判断法术是 `FANG_STRIKE_SPELL` 且主手是这把杖；
- tooltip 可以复用 `AffinityData` 的显示，和神圣十字保持一致；
- 如果觉得太强，就不做，换成 `+10% 召唤伤害`。

**代码骨架**

```java
public static final StaffTier TIER = new StaffTier(
        5.0F,
        -2.8F,
        new AttributeContainer(
                AttributeRegistry.EVOCATION_SPELL_POWER,
                0.15D,
                Operation.ADD_MULTIPLIED_BASE),
        new AttributeContainer(
                AttributeRegistry.SPELL_POWER,
                0.05D,
                Operation.ADD_MULTIPLIED_BASE),
        new AttributeContainer(
                AttributeRegistry.COOLDOWN_REDUCTION,
                0.10D,
                Operation.ADD_MULTIPLIED_BASE));
```

### 6.4 进度建议

| 进度 | 上游 | 触发 | 说明 |
| --- | --- | --- | --- |
| 以牙还牙 / Fang for a Fang | `irons_spellbooks:irons_spellbooks/staff_artificer` | `inventory_changed` 获得尖牙权杖 | 和末影权杖同一条法杖分支 |
| 灾厄的馈赠 / Ill-Gotten Gains | `minecraft:adventure/voluntary_exile` | 获得尖牙权杖（B 线） | 袭击线专用；如果不用 B 可以不做 |
| 高位法印 / The High Sigil | `irons_spellbooks:irons_spellbooks/staff_artificer` | 获得高位法印（C 线） | 要塞线的前置进度 |

- 框架用 `goal`（A）或 `challenge`（C/E）；
- 图标用对应物品本身；
- `inventory_changed` 只认「获得」，不认「合成动作」；如果要「必须自己合成」，得自定义 criterion。

### 6.5 本地化与 tooltip

`zh_cn.json` / `en_us.json` 至少加：

```json
"item.irons_spells_addenda.evocation_staff": "尖牙权杖",
"item.irons_spells_addenda.evoker_fang": "唤魔獠牙",
"tooltip.irons_spells_addenda.evocation_staff.desc": "两枚獠牙咬住一颗绿宝石，杖身还留着灾厄村民的墨迹。",
"advancements.irons_spells_addenda.evocation_staff.title": "以牙还牙",
"advancements.irons_spells_addenda.evocation_staff.description": "用唤魔者的獠牙与唤魔符文，为自己做一把尖牙权杖。"
```

- 英文对应 `Fang Scepter` / `Evoker Fang` / `Fang for a Fang`；
- 如果 C 线也要做，另加 `archevoker_sigil`、`高位法印` 等键。

### 6.6 模型与美术

- **先做 3D JSON**（神圣十字同款：`gui_light: front`，`display` 沿用 `ice_staff`），32×32 贴图；不要一上来就 BEWLR。
- 如果以后想做「獠牙开合/残翼浮动」，再升级成 BEWLR；参考现有 `EnderScepterRenderer` 的混合方案。
- 调色板建议：深橡木棕、金色、绿宝石绿、骨白、灾厄墨绿/黑。
- 造型要点：杖头是「獠牙冠 + 绿宝石」，杖身挂书页/墨水瓶；和花环（藤蔓）、神圣十字（十字）、末影（眼）区分开。
- 正式美术 brief 已拆分为独立文档（见 [美术提示词索引](../../art_prompts/README.md)）；在模型定稿前不要写死生成器。

### 6.7 平衡检查清单

- [ ] 配方里至少有一种材料需要打唤魔者/高位唤魔者/掠夺者队长。
- [ ] 没有头颅、没有后期物品、没有 1% 唯一物品。
- [ ] 一只唤魔者（或一座要塞）就够做一把，不需要刷第二只。
- [ ] 没有把不死图腾/唤魔者魔典/升级法球当主配方材料。
- [ ] 材料种类 ≤ 7，3×3 一眼看懂。
- [ ] 基底是最便宜的长者手杖（或明确说明为什么用匠师之杖）。
- [ ] 总绿宝石消耗 ≤ 12（含符文；prestige 例外）。
- [ ] 有对应的中/英文本地化、进度和 tooltip。
- [ ] JEI 里能看到配方；玩家知道该去府邸/要塞/前哨站找什么。
- [ ] 不和花环手杖/神圣十字/末影权杖的属性定位重叠。

### 6.8 建议实现顺序

1. H 已实现（0.4.0）：无名魔典 + 魔典法杖，详见 [grimoire_staff_design.md](grimoire_staff_design.md)；
2. 新主推 H 不做獠牙掉落；如果只实现 H，跳过这一步。A/G 的獠牙掉落只保留为记录，不要实现；
3. 加进度「以牙还牙」，跑一次 `inventory_changed`；
4. 做 32×32 图标 + 3D JSON，先在 GUI/手持取景里确认；
5. 用开发服务器的 `RecipeManager` 做一次真实 3×3 匹配测试（参考 `tools/smoke_test_server.py`）；
6. 再决定要不要加 C/G；如果要，先做物品/图标/语言键，再做配方/掉落。

## 7. 待确认

> 以下问题针对初版 A–G；新主推 H 的待确认见
> [grimoire_staff_design.md](grimoire_staff_design.md) §8。

1. **主配方**：A（獠牙）还是 B（不祥之瓶）？这决定要不要新增掉落。
2. **是否接受新增掉落**：獠牙 / 残翼 / 法印，三个里选几个？
3. **阶段**：这把杖应该和花环手杖同档（早中期），还是和神圣十字同档（中期），还是比神圣十字晚半档（要塞线）？
4. **特殊效果**：只给属性，还是也给「+1 唤魔尖牙」？后者会明显强化尖牙流。
5. **名字**：尖牙权杖 / 唤魔权杖 / 其他？英文 `Fang Scepter` / `Evoker's Scepter`？
6. **是否要两阶**：G 的学徒杖值不值得多一个物品？
7. **是否要仪式**：F 的「空咒杖 + 击杀唤魔者」要不要做？
8. **美术方向**：獠牙冠还是残翼？这决定模型是「静态 3D JSON」还是「BEWLR 浮动」。

## 8. 参考数据

- Iron's 唤魔学派法术：`io/redspace/ironsspellbooks/spells/evocation/`（17 个）；
- 唤魔符文配方：`data/irons_spellbooks/recipe/evocation_rune.json`（8 绿宝石 + 空白符文）；
- 高位唤魔者掉落：`data/irons_spellbooks/loot_table/entities/archevoker.json`；
- 唤魔者额外掉落：`data/irons_spellbooks/loot_table/entities/additional_evoker_loot.json`（魔典 1%）；
- 唤魔者要塞：`data/irons_spellbooks/worldgen/structure/evoker_fort.json`（间距 85，丘陵/森林/沙漠/平原/热带草原）；
- 法杖标签：`data/irons_spellbooks/tags/item/staff.json`；
- 唤魔 Focus：`data/irons_spellbooks/tags/item/evocation_focus.json`（只有绿宝石）；
- 原版：不祥之瓶（掠夺者队长 100%）、恼鬼盔甲纹饰（林地府邸箱子约 50%）、不死图腾（唤魔者 100%）；
- 相关 wiki：[Vex Armor Trim](https://minecraft.wiki/w/Vex_Armor_Trim)、[Ominous Bottle](https://minecraft.wiki/w/Ominous_Bottle)。
