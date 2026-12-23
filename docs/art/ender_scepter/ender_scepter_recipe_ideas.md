# 末影学派法杖：合成配方点子

> 状态：0.4.0 已实现。文首是确定版；其余 7 个方案保留为设计过程记录。
> 物品 ID：`irons_spells_addenda:ender_scepter`；正式名称：末影权杖 / Ender Scepter；成就：终末加冕者 / The End-Crowned。
> 实现方式沿用现有 `WreathStaff` / `HolyCrossStaff` 的 `StaffTier` + `ExtendedSwordItem` 流程。
> 数据来源：Iron's Spells `1.21.1-3.16.3` 的掉落表/配方与 Minecraft 1.21.1 原版配方；整合包若改过数值，以实际为准。
> 正式美术 brief 见 [ender_scepter.md](../../art_prompts/ender_scepter.md)；代码驱动实现见
> [irons_staff_models/code_driven_staff_models.md](../../irons_staff_models/code_driven_staff_models.md) 5.2 节。

> 下面 7 个方案是备选，不是要求全部实现；通常只选 1 个主配方（+ 可选 prestige 变体）。

## 确定版（0.4.0 已实现）

> 下面 7 个方案保留为设计过程记录；实际采用并已实现的是这一版。

**配方（工作台 3×3）**

```
空        紫颂花        末影之眼
龙鳞      匠师之杖      紫颂花
末地烛    龙鳞          空
```

- `minecraft:chorus_flower` 紫颂花 ×2
- `minecraft:ender_eye` 末影之眼 ×1
- `irons_spellbooks:dragonskin` 龙鳞 ×2
- `irons_spellbooks:artificer_cane` 匠师之杖 ×1
- `minecraft:end_rod` 末地烛 ×1
- 产物：`irons_spells_addenda:ender_scepter` 末影权杖 ×1

![确定版配方（游戏内截图）](reference_ender_scepter_recipe.png)

**属性（主手）**

| 属性 | 数值 |
| --- | --- |
| 末影法术强度 | +15% |
| 法术强度 | +5% |
| 法术抗性 | +10% |
| 法术吟唱缩减 | +10% |
| 攻击伤害 | 8 |
| 攻击速度 | 1.5 |

- `Rarity.EPIC`、堆叠 1、防火、可附魔；
- 继承 `StaffItem` → `CastingItem`，加入 `#irons_spellbooks:staff` 标签，不是法术书；
- 主手属性由 `StaffTier` + `ExtendedSwordItem.createAttributes(...)` 生成；
- 进度「终末加冕者 / The End-Crowned」，上游为铁魔法原版「精工匠造的魔杖」（`staff_artificer`）。

**权杖模型与渲染**

- `ender_scepter.json` 是 `builtin/entity` 外壳，只保留外层 `display`；
- `ender_scepter_body.json` 是 44 元素的 baked body（32×32 贴图，总长约 40.41、握把约 1.52），
  包括细长深紫杖身、紫白紫颂花瓣托座、龙鳞护片与末地烛杖尾；
- `EnderScepterRenderer`（BEWLR）通过 `ItemRenderer.render` 画 body，再画一个代码驱动的
  3×3×3 末影之眼；眼睛使用 16×16 `ender_scepter_eye.png`，悬浮在托座上方约 0.8 单位处，
  带 partial tick 的**仅 Y 轴上下浮动**（±0.4 模型单位），不做缩放/旋转，全亮渲染；
- `gui_light`、手部/地面/固定视角沿用本体 `ice_staff` 的 `display`；
- 物品栏 `gui` 缩放 0.72 并把投影居中，图标长度接近其他法杖；实测槽位取景见
  [`preview/ender_scepter_gui_slot.png`](../../preview/ender_scepter_gui_slot.png)；
- `EnderScepterClientExtensions` 继承本体 `ClientStaffItemExtensions`，保留法杖手臂姿态并缓存 BEWLR；
  body 通过 `ModelEvent.RegisterAdditional` 注册。

> 这一版即 [code_driven_staff_models.md](../../irons_staff_models/code_driven_staff_models.md)
> 5.2 的混合方案：静态 body 负责与其他法杖一致的长度/轮廓，代码驱动的 Eye 负责发光和浮动/呼吸动画。

> 原版 Iron's 法杖的模型/贴图/取景参考：[irons_staff_models/README.md](../../irons_staff_models/README.md)。

![末影权杖物品栏视图](../../preview/ender_scepter_icon.png)
![末影权杖 3D 模型](../../preview/ender_scepter_model.png)

## 0. 先说结论

> 以下是设计阶段的备选结论；实际采用并已实现的是文首的「确定版」。

- **最省事、最稳的主配方**：方案 B「龙鳞末影杖」——打完末影龙就能做，单配方，材料全是末地标志物，材料种类少、成本适中。
- **如果想让法杖更后期**：方案 C「末影龙心 → 末影权杖」——龙心打完龙做，杖身要外岛材料，两段式，叙事最完整。
- **如果要做“必须到外岛”的硬门控**：方案 E「末地城杖头」——把杖头做成末地城战利品，没有杖头就合不了。
- **龙蛋/龙首只建议做 prestige 变体**，不要做成唯一配方；龙蛋每世界只有一个，吃了就没了。
- **不要用末影珍珠/末影之眼/末地水晶/末影符文当唯一门控**：这些都能在进末地之前拿到。

## 1. 门控原则

### 1.1 配方本身不能锁维度

原版 `minecraft:crafting_shaped` 只检查 3×3 网格，不检查玩家在哪个维度、有没有进度。所以“进入末地后才能得到”实际上要靠**材料门控**：

1. **材料门控（推荐）**：配方里至少放一种“进末地之前拿不到”的材料。玩家在 JEI 里能提前看到配方，但凑不齐材料。
2. **战利品门控（硬门控）**：把关键部件做成末地城/末地船战利品，或末影龙掉落。没有部件就合不了；这是最接近“锁进度”的做法，但要多写战利品表。
3. **自定义配方类型/菜单**：理论上可以在配方匹配时检查玩家维度或进度，但 `Recipe#matches` 拿不到玩家上下文，需要自定义合成菜单，成本高，不建议为一把法杖这么做。
4. **配方书/JEI 隐藏**：只影响“看不看得见”，不影响“合不合得成”，不能当门控。

### 1.2 材料获取阶段表

| 材料 | 最早获取阶段 | 是否硬门控 | 备注 |
| --- | --- | --- | --- |
| `minecraft:end_stone` 末地石 | 进入末地 | 是（但一进末地就能挖） | 原版只生成在末地 |
| `minecraft:ender_pearl` 末影珍珠 | 主世界/下界 | 否 | 末影人、猪灵交易 |
| `minecraft:ender_eye` 末影之眼 | 主世界合成 | 否 | 珍珠 + 烈焰粉 |
| `minecraft:end_crystal` 末地水晶 | 主世界合成 | 否 | 玻璃 + 末影之眼 + 恶魂之泪 |
| `minecraft:dragon_breath` 龙息 | 末地，打龙过程中 | 是 | 玻璃瓶收集；可复活龙再刷 |
| `irons_spellbooks:dragonskin` 龙鳞 | 末地，击杀末影龙 | 是 | 每次 6–10 个，抢夺更多 |
| `minecraft:dragon_egg` 龙蛋 | 末地，首次击杀末影龙 | 是（唯一） | 每世界一个，复活龙不再掉 |
| `minecraft:chorus_fruit` 紫颂果 | 末地外岛 | 是（正常流程） | 可种在末地石上，但种子本身来自外岛 |
| `minecraft:popped_chorus_fruit` 爆裂紫颂果 | 外岛（熔炼紫颂果） | 是 | 末地烛/紫珀的中间材料 |
| `minecraft:chorus_flower` 紫颂花 | 外岛 | 是 | 长在紫颂植物顶端，可直接破坏获得 |
| `minecraft:shulker_shell` 潜影壳 | 外岛末地城 | 是 | 潜影贝掉落，通常要打几只 |
| `minecraft:end_rod` 末地烛 | 外岛（爆裂紫颂果 + 烈焰棒） | 是 | 1 烈焰棒 + 1 爆裂紫颂果 → 4 末地烛 |
| `minecraft:purpur_block` 紫珀块 | 外岛（爆裂紫颂果） | 是 | 4 爆裂紫颂果 → 4 紫珀块 |
| `minecraft:dragon_head` 龙首 | 外岛末地船 | 是 | 稀有 trophy |
| `minecraft:elytra` 鞘翅 | 外岛末地船 | 是 | 不建议拿来合成 |
| `irons_spellbooks:ender_rune` 末影符文 | 任意（8 个末影珍珠 + 1 个空白符文） | 否 | 空白符文来自魔法结构战利品 |
| `irons_spellbooks:ender_upgrade_orb` 末影升级法球 | 任意（8 个末影符文 + 1 个空白升级法球） | 否 | 很贵，但不是末地门控 |
| `irons_spellbooks:portal_frame` 传送门框架 | 任意（秘银 + 奥术锭 + 珍珠） | 否 | 主题合适，但不能单独当门控 |

> 结论：真正能当门控的只有**末地石**（进末地）、**龙息/龙鳞/龙蛋**（打龙）、**外岛材料**（紫颂/潜影/末地烛/紫珀/龙首）。末影珍珠、末影之眼、末地水晶、末影符文都只是“末地风味”，不是门控。

### 1.3 龙鳞的竞争关系

Iron's 的 `dragonskin_spell_book`（龙鳞法术书）要 **6 个龙鳞 + 2 个黑曜石（`#c:obsidians`，含哭泣的黑曜石）+ 1 本颓残之书**。末影龙一次掉 **6–10 个龙鳞**。所以：

- 法杖用 **1 个龙鳞**：一次龙掉落通常够“法术书 + 法杖”（6 + 1 = 7，掉 7 以上即可；掉 6 就再打一条）。
- 法杖用 **2 个龙鳞**：总共 8 个，只有掉 8–10 或打第二条龙才够两件都做。
- 法杖用 **3 个以上**：基本要打第二条龙，适合“长期目标”，不适合 0.4.0 的第一把末影法杖。

> 这是很好的“取舍点”：玩家要想清楚先做龙鳞法术书还是先做末影法杖。但不要默认让玩家必须打两条龙，除非你明确想做长线。

### 1.4 材料叙事 → 属性/能力

末影学派在 Iron's 里偏**传送/空间/龙息**（Teleport、Portal、Evasion、Dragon's Breath 等），所以配方用紫颂果、末影之眼、末地水晶、龙息都能对上。配方里的材料最好和法杖的计划属性对得上，不然玩家会觉得“为什么龙鳞给施法速度”。可以按下面这张表挑材料：

| 材料 | 适合对应的属性/能力 |
| --- | --- |
| 龙鳞 | 法术抗性、护甲、最大生命 |
| 龙息 | 龙息法术、火焰/范围伤害 |
| 末影之眼 | 传送、回响、施法距离 |
| 紫颂果/爆裂紫颂果 | 传送、闪避、虚空抗性 |
| 潜影壳 | 法术抗性、护盾、防御 |
| 末地烛 | 施法速度、空间锚点 |
| 末影符文 | 末影法术强度 |
| 末地水晶 | 传送锚点、爆发/充能 |
| 龙蛋/龙首 | 最大法力、prestige 效果 |

> 如果法杖只是“+末影法术强度 / +法术抗性”，方案 B 的龙鳞 + 末影之眼已经够用；如果要做“传送/折跃”特化，方案 G 的末地水晶 + 紫颂果更贴。

## 2. 配方方案

### 方案 A：末地石杖（End Stone Staff）——进末地即可

**门控**：进入末地（末地石）；不要求打龙。

```
末地石      末影之眼    末地石
末影珍珠    长者手杖    末影珍珠
末地石      末影之眼    末地石
```

- `minecraft:end_stone` ×4
- `minecraft:ender_eye` ×2
- `minecraft:ender_pearl` ×2
- `irons_spellbooks:graybeard_staff` ×1

**为什么能门控**：末地石只生成在末地；玩家必须至少进过一次末地才能挖到。末影珍珠/末影之眼可以提前准备，所以真正的锁只有末地石。

**优点**

- 门槛最低，进末地就能做；适合做“末影学派入门杖”。
- 材料简单，配方一眼看懂。
- 不消耗龙鳞，不影响龙鳞法术书。

**缺点**

- 只要进末地就能拿到，对“0.4.0 的末影法杖”来说太早，撑不起后期法杖的定位。
- 除了末地石，其他材料都没有末地门槛；如果整合包里末地石可以通过其他方式获得，门控就失效了。
- 造型容易变成“末地石 + 眼睛”的拼装感。

**建议**：只在你想做“两阶末影法杖”（入门 → 龙鳞）时使用；否则跳过。

**造型提示**：末地石打磨的短杖，杖头嵌两颗末影之眼，杖身有末影珍珠的紫色裂纹。

---

### 方案 B：龙鳞末影杖（Dragonscale Ender Scepter）——打完龙即可【主推】

**门控**：击杀末影龙（龙鳞 + 龙息）。

```
龙息        龙鳞        龙息
末地石      长者手杖    末地石
末影之眼    龙鳞        末影之眼
```

- `minecraft:dragon_breath` ×2
- `irons_spellbooks:dragonskin` ×2
- `minecraft:end_stone` ×2
- `minecraft:ender_eye` ×2
- `irons_spellbooks:graybeard_staff` ×1

**为什么能门控**

- `dragonskin` 只从末影龙掉落（6–10 个/次），进末地之前拿不到。
- `dragon_breath` 主要在打龙过程中用玻璃瓶收集；龙死后云会逐渐散去，通常要复活龙再刷，但第一次拿必须打龙。
- 末地石、末影之眼是末地风味；末影之眼可以提前准备，不构成门控。

**优点**

- 一条配方、一个门槛，最容易实现；不需要新物品、新战利品表。
- 材料全是末地标志物：龙鳞、龙息、末地石、末影之眼。
- 成本适中：2 龙鳞 + 2 龙息，打完一条龙就能凑齐法杖本身；和龙鳞法术书形成取舍，但不至于强制打第二条龙（掉 8+ 即可两件都做）。
- 造型方向明确：龙鳞做握柄/护手，龙息瓶做杖头核心，末地石做杖身，末影之眼做两侧焦点。

**缺点**

- 不要求外岛；如果你希望法杖比“打完龙”更后期，这个方案不够晚。
- 2 个龙鳞会和龙鳞法术书抢材料；如果玩家先做了法术书，掉 6–7 个时还得再打一条龙。
- 龙息收集比较繁琐；2 瓶不算多，但需要提前准备玻璃瓶。

**可选变体**

- **降成本版**：龙鳞 ×1、龙息 ×2、末地石 ×3、末影之眼 ×2；对应 3×3 为 `龙息/龙鳞/龙息`、`末地石/长者手杖/末地石`、`末影之眼/末地石/末影之眼`。一条龙掉 7+ 就能同时做法术书和法杖。
- **加外岛版**：把 2 个末地石换成 `minecraft:purpur_block`，2 个末影之眼换成 `minecraft:popped_chorus_fruit`，门控变成“打完龙 + 到外岛”。
- **加防御版**：把 1 个末影之眼换成 `minecraft:shulker_shell`，强调法术抗性，但门控也随之外岛化。

**造型提示**：深紫黑色杖身，杖头是两片龙鳞夹着龙息瓶，鳞片边缘泛紫光，杖尾嵌一颗末影之眼。

---

### 方案 C：双阶·末影龙心（Dragonheart Core → Ender Scepter）——打龙 → 外岛【长线推荐】

**门控**：第一阶段打完龙；第二阶段到外岛。

#### C-1 末影龙心（`irons_spells_addenda:dragonheart_core`）

```
末地石      龙鳞        末地石
龙息        末影之眼    龙息
末地石      龙鳞        末地石
```

- `minecraft:end_stone` ×4
- `irons_spellbooks:dragonskin` ×2
- `minecraft:dragon_breath` ×2
- `minecraft:ender_eye` ×1
- 产物：`irons_spells_addenda:dragonheart_core` ×1

#### C-2 末影权杖

```
末地石      末影龙心    末地石
潜影壳      长者手杖    潜影壳
紫珀块      爆裂紫颂果  紫珀块
```

- `minecraft:end_stone` ×2
- `irons_spells_addenda:dragonheart_core` ×1
- `minecraft:shulker_shell` ×2
- `irons_spellbooks:graybeard_staff` ×1
- `minecraft:purpur_block` ×2
- `minecraft:popped_chorus_fruit` ×1

**为什么能门控**

- 龙心要龙鳞 + 龙息，必须打完龙。
- 第二阶段的潜影壳、紫珀块、爆裂紫颂果都来自外岛，正常流程要打完龙、通过折跃门/鞘翅过去。
- 所以最终法杖是“打完龙 + 到过外岛”才能拿到，比方案 B 晚一个阶段。

**优点**

- 两段式叙事完整：先取龙心，再用末地城材料做杖身；适合做进度链。
- 中间物品“末影龙心”可以单独做图标/贴图，JEI 里能提前看到，作为长线目标很醒目。
- 和现有神圣十字的“神圣金锭 → 黄金十字架 → 神圣十字”链条同一套设计语言。
- 最终配方消耗的是龙心，不再额外吃龙鳞；龙心可以看作把龙鳞“封装”了，材料利用率高。

**缺点**

- 多一个物品、多一条配方、多一套图标/语言键，工作量比方案 B 大。
- 第二阶段强制外岛；如果玩家不想打末地城，法杖就卡住。
- 龙心如果丢了/被烧了，要再打一条龙（龙鳞/龙息可复活刷，但麻烦）。建议给龙心防火（`fireResistant`），避免打龙后被岩浆烧掉。
- 总成本偏高：2 龙鳞 + 2 龙息 + 6 末地石 + 1 末影之眼（做龙心）+ 2 潜影壳 + 2 紫珀块 + 1 爆裂紫颂果（做杖身）。

**可选变体：锻造台版 C-2b**

如果不想写第二个 3×3，可以把 C-2 改成锻造台：

| 模板 | 基底 | 添加物 | 产物 |
| --- | --- | --- | --- |
| `irons_spellbooks:ender_rune` | `irons_spellbooks:graybeard_staff` | `irons_spells_addenda:dragonheart_core` | 末影权杖 |

- 优点：少一个 3×3，升级感更强，和落樱手杖的锻造台转换同一套操作。
- 缺点：锻造模板会被消耗；模板用末影符文有点“工具化”，不如 3×3 有仪式感。
- 如果坚持锻造台，建议把模板换成自定义的“末地城锻造模板”（外岛战利品），门控会更硬，但工作量更大。

**造型提示**：龙心是一颗被龙鳞包住的紫色心脏，悬浮在杖头；第二阶段用潜影壳做护手、紫珀做杖身、爆裂紫颂果做能量核心。

---

### 方案 D：末地城权杖（End City Scepter）——外岛

**门控**：到达末地外岛/末地城（潜影壳、末地烛、紫珀块、爆裂紫颂果）。

```
潜影壳      末地烛      潜影壳
紫珀块      末影符文    紫珀块
爆裂紫颂果  末影之眼    爆裂紫颂果
```

- `minecraft:shulker_shell` ×2
- `minecraft:end_rod` ×1
- `minecraft:purpur_block` ×2
- `irons_spellbooks:ender_rune` ×1
- `minecraft:popped_chorus_fruit` ×2
- `minecraft:ender_eye` ×1

**为什么能门控**

- 潜影壳只从末地城的潜影贝掉落；末地烛、紫珀块要用爆裂紫颂果（外岛紫颂果熔炼）；爆裂紫颂果本身也来自外岛。
- 正常流程要先打完龙，才能通过折跃门/鞘翅到外岛；所以这是“外岛级”门控。
- 末影符文可以提前做，只是末影学派风味，不是门控。

**优点**

- 不消耗龙鳞，不和龙鳞法术书抢材料。
- 材料全是末地城视觉元素：潜影壳、末地烛、紫珀、爆裂紫颂果；造型很容易做出“末地城权杖”的感觉。
- 潜影壳天然适合“法术抗性”这个计划中的属性；末地烛/紫颂果适合“传送/空间”主题。
- 不需要新物品；一条配方就能实现外岛门控。

**缺点**

- 需要末地城 RNG：潜影壳要打潜影贝，2 个壳通常要清几只；如果整合包改了掉落，门控会变。
- 末影符文要 8 个末影珍珠 + 1 个空白符文，珍珠需求不小；如果不想让玩家刷珍珠，可以换成 `minecraft:ender_eye` 或 `irons_spellbooks:ender_upgrade_orb`（后者更贵）。
- 没有龙鳞/龙息，龙主题弱一些；更像“末地城法杖”而不是“末影龙法杖”。

**可选变体**

- **豪华版**：把末影符文换成 `irons_spellbooks:ender_upgrade_orb`（8 个末影符文 + 1 个空白升级法球），成本大幅提高，适合“末影学派精通”定位；但升级法球本身不是末地门控，且玩家可能更想把它用在盔甲上。
- **加龙版**：把 1 个末影之眼换成 `minecraft:dragon_breath`，变成“打龙 + 外岛”双门控。
- **加壳版**：潜影壳 ×4，相应减少 1 个紫珀块和 1 个爆裂紫颂果，强调防御，但刷壳会更累。

**造型提示**：紫珀杖身，两侧各一片潜影壳做护手，杖头是末地烛与末影符文，顶端悬浮一颗末影之眼。

---

### 方案 E：末地城杖头（End City Staff Head）——外岛战利品硬门控

**门控**：末地城战利品 + 外岛材料；没有杖头就合不了。

新增物品：`irons_spells_addenda:end_city_staff_head`（末地城杖头 / End City Staff Head）。

```
末地烛        末地城杖头    末地烛
潜影壳        长者手杖      潜影壳
紫珀块        爆裂紫颂果    紫珀块
```

- `minecraft:end_rod` ×2
- `irons_spells_addenda:end_city_staff_head` ×1
- `minecraft:shulker_shell` ×2
- `irons_spellbooks:graybeard_staff` ×1
- `minecraft:purpur_block` ×2
- `minecraft:popped_chorus_fruit` ×1

**为什么能门控**

- 杖头只放在末地城/末地船的战利品表里；玩家必须到外岛、找到末地城、开出杖头。
- 这是真正的“硬门控”：不是材料够不够的问题，而是有没有拿到关键部件。
- 其余末地材料也都是外岛材料，双保险。

**优点**

- 最符合“必须到达末地外岛后才能得到”的要求；探索感最强。
- 杖头可以单独做模型/图标，甚至做成“破损的杖头”，让玩家在末地城拼回完整法杖。
- 不消耗龙鳞/龙蛋，不会和现有龙鳞法术书抢资源。
- 可以给一个保底来源（例如每座末地城至少一个），避免纯 RNG 卡人。

**缺点**

- 需要写战利品表注入；Iron's 已经有 `additional_end_city_loot.json` 的先例，可以照它的结构做，但仍然是额外工作量。
- 需要新物品、图标、语言键，可能还要一个“破损/完整”的状态。
- 如果杖头能通过其他模组的战利品/交易获得，门控会被绕过；需要把来源控制死。
- 纯 RNG 会让非酋很难受；建议至少给一个保底来源（例如每座末地城/末地船至少一个）。

**实现提示**

- 参考 Iron's 的 `data/irons_spellbooks/loot_table/chests/additional_end_city_loot.json`，把杖头作为额外战利品池加入末地城箱子；
- 或者用 NeoForge 的全局战利品修改器（global loot modifier）给 `minecraft:chests/end_city_treasure` 追加；
- 如果不想碰战利品表，也可以让杖头从“末地城新增小 Boss”掉落，但那是另一条开发线。

**造型提示**：杖头是一块紫珀与末地烛构成的冠冕，中间嵌一颗潜影壳；拿到时是“断掉的杖头”，合成后接上长者手杖。

---

### 方案 F：龙蛋/龙首 prestige 变体——不建议做主配方

#### F-1 龙蛋之杖

```
龙息        龙鳞        龙息
末地石      龙蛋        末地石
紫颂花      长者手杖    紫颂花
```

- `minecraft:dragon_breath` ×2
- `irons_spellbooks:dragonskin` ×1
- `minecraft:end_stone` ×2
- `minecraft:dragon_egg` ×1
- `minecraft:chorus_flower` ×2
- `irons_spellbooks:graybeard_staff` ×1

**门控**：龙蛋（每世界一个）+ 紫颂花（外岛）+ 龙息/龙鳞。

**优点**

- 终极 trophy；龙蛋做杖头非常醒目。
- 适合做“挑战”进度，不是必经之路。

**缺点**

- 吃掉每世界唯一的龙蛋，很多玩家不会愿意；复活龙不会再掉龙蛋。
- 龙蛋的唯一性才是主要门槛；紫颂花本身只是外岛植物，可以换成爆裂紫颂果。
- 如果这是唯一配方，会把法杖变成“一次性收藏品”，不适合正常流程。

**建议**：只作为皮肤/变体，或者做成“仪式”：把龙蛋放在末地传送门中央的基岩台上，手持龙息右击法杖，龙蛋不消耗；具体交互另定。仪式比直接吃龙蛋更友好。

**造型提示**：龙蛋悬浮在杖头顶端，周围绕一圈紫颂花；杖身用末地石与龙鳞包边。

#### F-2 龙首之杖

```
龙息        龙首        龙息
末地石      长者手杖    末地石
紫珀块      末影之眼    紫珀块
```

- `minecraft:dragon_breath` ×2
- `minecraft:dragon_head` ×1
- `minecraft:end_stone` ×2
- `irons_spellbooks:graybeard_staff` ×1
- `minecraft:purpur_block` ×2
- `minecraft:ender_eye` ×1

**门控**：龙首（末地船）+ 龙息（打龙）+ 紫珀（外岛）。

**优点**：龙首法杖造型极强；龙首比龙蛋“可替代”（每个末地船都有一个，末地城多的话可以再拿）。

**缺点**：龙首是稀有 trophy，吃掉仍然心疼；如果末地城生成少，可能比龙蛋还难。

**建议**：如果美术上想做“龙首杖”，可以把它做成独立皮肤，不要和主配方绑死。

**造型提示**：龙首嵌在杖头顶端，两侧各一瓶龙息，紫珀做护手与杖身包边。

---

### 方案 G：折跃水晶杖（Warp Crystal Staff）——外岛 + 打龙

**门控**：外岛（末地烛/爆裂紫颂果）+ 打龙（龙息）。

```
末地烛        末地水晶      末地烛
爆裂紫颂果    龙息          爆裂紫颂果
末地石        长者手杖      末地石
```

- `minecraft:end_rod` ×2
- `minecraft:end_crystal` ×1
- `minecraft:popped_chorus_fruit` ×2
- `minecraft:dragon_breath` ×1
- `minecraft:end_stone` ×2
- `irons_spellbooks:graybeard_staff` ×1

**为什么能门控**

- 末地烛、爆裂紫颂果来自外岛；龙息来自打龙；所以是“打龙 + 外岛”双门控。
- 末地水晶本身可以提前合成（玻璃 + 末影之眼 + 恶魂之泪），不是门控；它负责“折跃/水晶”造型。

**优点**

- 末地水晶做杖头非常显眼，造型和现有法杖差异最大。
- 适合“传送/折跃/空间”主题；如果法杖计划给瞬移、闪避、传送门相关能力，材料叙事最顺。
- 不消耗龙鳞；龙息只要 1 瓶。

**缺点**

- 末地水晶也是复活末影龙的消耗品；吃掉一个虽然能做，但有些玩家会犹豫。
- 外岛材料 + 龙息，成本不低；如果法杖只是纯数值，可能不值。
- 和方案 D 的外岛材料重叠，二选一即可。

**可选变体**

- **传送门版**：把 1 个末地石换成 `irons_spellbooks:portal_frame`；它不增加末地门控，只是强化“传送门/空间”主题。
- **无龙息版**：如果不想让龙息进配方，把中间的龙息换成 `minecraft:ender_eye` 或 `irons_spellbooks:ender_rune`；门控就只剩外岛。

**造型提示**：两根末地烛做叉，中间悬浮末地水晶；杖身缠紫颂藤蔓，杖尾嵌末地石。

### 2.1 新增物品占位 ID

| 物品 | 占位 ID | 用途 |
| --- | --- | --- |
| 末影权杖 | `irons_spells_addenda:ender_scepter` | 最终法杖；所有方案共用 |
| 末影龙心 | `irons_spells_addenda:dragonheart_core` | 方案 C 的中间材料 |
| 末地城杖头 | `irons_spells_addenda:end_city_staff_head` | 方案 E 的战利品部件 |

> 这三个 ID 只是占位；如果最终名字改成“龙鳞末影杖”“末地城权杖”等，ID 可以跟着改，但不要和 Iron's 本体的 `dragonskin_spell_book` / `ender_rune` 等冲突。

## 3. 对比表

| 方案 | 门控阶段 | 硬门控材料 | 龙鳞消耗 | 外岛依赖 | 新增物品 | 实现成本 | 推荐度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A 末地石杖 | 进末地 | 末地石 | 0 | 否 | 无 | 低 | 可选过渡 |
| B 龙鳞末影杖 | 打完龙 | 龙鳞 + 龙息 | 1–2 | 否 | 无 | 低 | ★★★ 主推 |
| C 双阶龙心 | 打龙 → 外岛 | 龙鳞 + 龙息 + 外岛材料 | 2 | 是 | 龙心 | 中 | ★★★ 长线 |
| D 末地城权杖 | 外岛 | 潜影壳/末地烛/紫珀/爆裂紫颂果 | 0 | 是 | 无 | 低–中 | ★★ 备选 |
| E 末地城杖头 | 外岛 + 战利品 | 杖头 + 外岛材料 | 0 | 是 | 杖头 | 高 | ★★ 硬门控 |
| F 龙蛋/龙首 | 打龙/外岛 | 龙蛋或龙首 | 0–1 | 是 | 无 | 低 | ★ prestige |
| G 折跃水晶杖 | 打龙 + 外岛 | 龙息 + 外岛材料 | 0 | 是 | 无 | 低–中 | ★★ 主题向 |

## 4. 推荐组合

### 4.1 如果 0.4.0 只做一把末影法杖

**选 B：龙鳞末影杖。**

理由：

- 单配方，不用新物品/战利品表，工作量最小。
- 龙鳞 + 龙息是真正的“打完龙”门控，满足需求。
- 材料成本适中：只做法杖的话一条龙就够；想做龙鳞法术书才可能要第二条龙。
- 造型/属性都好接：龙鳞 → 法术抗性，龙息 → 龙息/火焰，末影之眼 → 传送/回响。
- 后续如果想升级，可以再加 C 的龙心或 E 的杖头，不会推翻 B。

### 4.2 如果想让法杖明显更后期

**选 C：双阶·末影龙心。**

- 第一阶段打完龙就能做龙心，给玩家一个明确的中期目标；
- 第二阶段要外岛材料，最终法杖是“龙 + 外岛”双门控；
- 和现有神圣十字的两级材料链同一套语言，扩展性好；
- 如果嫌第二个 3×3 麻烦，用 C-2b 锻造台版。

### 4.3 如果“必须到外岛”是硬要求

**选 E：末地城杖头。**

- 杖头是硬门控，没有就是没有；
- 建议给一个保底来源（例如每座末地城至少一个），避免纯 RNG；
- 需要写战利品注入，参考 Iron's 的 `additional_end_city_loot.json`。

### 4.4 不建议作为主配方

- **A 末地石杖**：太早，撑不起末影法杖的后期定位；除非做两阶。
- **F 龙蛋/龙首**：消耗唯一 trophy，玩家心理成本太高；做成 prestige 皮肤/仪式即可。
- **用末影升级法球当门控**：它能在进末地前做出来，不是末地门控；而且 8 个末影符文 + 1 个空白升级法球太贵，玩家可能更想用在盔甲上。

## 5. 实现备忘

### 5.1 方案 B 的配方 JSON 示例

`data/irons_spells_addenda/recipe/ender_scepter.json`：

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "BKB",
    "ESE",
    "TKT"
  ],
  "key": {
    "B": { "item": "minecraft:dragon_breath" },
    "K": { "item": "irons_spellbooks:dragonskin" },
    "E": { "item": "minecraft:end_stone" },
    "S": { "item": "irons_spellbooks:graybeard_staff" },
    "T": { "item": "minecraft:ender_eye" }
  },
  "result": {
    "id": "irons_spells_addenda:ender_scepter",
    "count": 1
  }
}
```

### 5.2 方案 C-1 的龙心 JSON 示例

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "EKE",
    "BXB",
    "EKE"
  ],
  "key": {
    "E": { "item": "minecraft:end_stone" },
    "K": { "item": "irons_spellbooks:dragonskin" },
    "B": { "item": "minecraft:dragon_breath" },
    "X": { "item": "minecraft:ender_eye" }
  },
  "result": {
    "id": "irons_spells_addenda:dragonheart_core",
    "count": 1
  }
}
```

### 5.3 方案 C-2b 的锻造台 JSON 示例

```json
{
  "type": "minecraft:smithing_transform",
  "template": { "item": "irons_spellbooks:ender_rune" },
  "base": { "item": "irons_spellbooks:graybeard_staff" },
  "addition": { "item": "irons_spells_addenda:dragonheart_core" },
  "result": { "id": "irons_spells_addenda:ender_scepter", "count": 1 }
}
```

### 5.4 物品与标签

- 最终法杖：`irons_spells_addenda:ender_scepter`，`RARE` 或 `EPIC`，`stacksTo(1)`，防火，可附魔；
- 继承 `StaffItem` → `CastingItem`，带 `irons_spellbooks:casting_implement` 组件；
- 加入 `#irons_spellbooks:staff` 标签（`data/irons_spellbooks/tags/item/staff.json` 追加）；
- 不加入 `#curios:spellbook`，它不是法术书；
- 客户端注册 `ClientStaffItemExtensions` 手臂姿态；
- 属性用 `StaffTier` + `ExtendedSwordItem.createAttributes(...)`，全部 `MAINHAND`；
- 如果做法杖皮肤/变体，复用同一 `StaffTier` 与 `display`，只换模型/贴图（参考落樱手杖）。

### 5.5 进度建议

| 方案 | 进度标题（中/英） | 上游 | 触发 |
| --- | --- | --- | --- |
| B | 龙鳞加身 / Dragon-Scaled | `minecraft:end/kill_dragon` 或 `irons_spellbooks:irons_spellbooks/staff_root` | `inventory_changed` 获得末影权杖 |
| C-1 | 龙心 / Heart of the Dragon | `minecraft:end/kill_dragon` | 获得末影龙心 |
| C-2 | 末影权杖 / Staff of the End | C-1 | 获得末影权杖 |
| D | 末地城的拾荒者 / End City Scavenger | `minecraft:end/find_end_city` | 获得末地城权杖 |
| E | 失落的杖头 / The Lost Scepter Head | `minecraft:end/find_end_city` | 获得末地城杖头 |
| E-2 | 重铸权杖 / Reforge the Scepter | E | 获得末影权杖 |

- 如果上游用 `minecraft:end/kill_dragon`，进度树会自动挂在原版末地进度下，主题很顺；
- 如果想让进度集中在 Iron's 的“法杖”分支，用 `irons_spellbooks:irons_spellbooks/staff_root`；
- `inventory_changed` 只认“获得物品”，不认“合成动作”；如果要做“必须自己合成”，需要自定义 criterion，和神圣十字的近战/伤害进度类似。

### 5.6 配方书/JEI 的可见性

- 只要材料门控，JEI/REI 会显示配方；玩家在进末地前就能看到“需要龙鳞/龙息”，这其实是好事，能当目标提示。
- 原版配方书是否显示，取决于配方解锁进度；没有配方解锁进度时，可能不显示在配方书里，但工作台手动摆材料仍然能合。
- 如果你希望“看不见也合不了”，基本只能走战利品门控（方案 E）或自定义配方类型；不要指望配方书隐藏。

### 5.7 平衡检查清单

- [ ] 配方里至少有一种材料在目标阶段之前拿不到（末地石/龙鳞/龙息/外岛材料）。
- [ ] 没有把末影珍珠、末影之眼、末地水晶、末影符文当成唯一门控。
- [ ] 龙鳞总消耗 ≤ 2（除非明确要做长线），给龙鳞法术书留空间。
- [ ] 没有消耗每世界唯一的龙蛋/鞘翅（除非是 prestige 变体）。
- [ ] 配方不超过 6–7 种材料，3×3 图能一眼看懂。
- [ ] 基底优先用 `graybeard_staff`，复用现有施法/手臂姿态（龙蛋/龙首 prestige 变体也应保留杖身）。
- [ ] 有对应的进度与中/英文本地化。
- [ ] JEI 里能看到配方；玩家知道该去末地找什么。

### 5.8 建议实现顺序

1. 先实现方案 B：注册 `ender_scepter`、一条 3×3 配方、进度与中/英文本地化，跑通 `StaffTier` + 手臂姿态；
2. 用开发服务器的 `RecipeManager` 做一次真实 3×3 匹配测试（可参考 `tools/smoke_test_server.py`），确认龙鳞/龙息/末地石/末影之眼 + 长者手杖正好返回 `ender_scepter`；
3. 再决定是否加 C 的龙心或 E 的杖头；如果加，先做物品/图标/语言键，再做配方与战利品；
4. 最后做模型/贴图；如果是皮肤变体，复用 `StaffTier` 与 `display`。

## 6. 待确认

1. **时间点**：你想让法杖在“进末地”“打完龙”“到外岛”哪一档？这决定选 B、C 还是 E。
2. **是否接受新增中间物品**：C 的龙心、E 的杖头都需要新物品；B 不需要。
3. **是否接受战利品注入**：E 最硬，但要多写战利品表；B/C/D 都是纯配方。
4. **龙蛋/龙首**：是否接受消耗 trophy 做 prestige 变体？如果接受，F 可以做一条隐藏挑战线。
5. **法杖能力**：如果它带瞬移/闪避/传送门，G 的材料叙事最顺；如果它只是“末影法术强度 + 法术抗性”，B 就够了。
6. **是否用末影升级法球**：它可以做“豪华版”材料，但它不是末地门控，而且很贵；建议只做可选变体。
7. **命名**：`ender_scepter` 保留为物品 ID；正式名称已确定为「末影权杖」/ “Ender Scepter”，成就为「终末加冕者」/ “The End-Crowned”。
