# 设计说明与已知限制

> 由旧版 README 的「设计说明与已知限制」章节迁移而来，保留当时的实现取舍与未完成项。
> 验证记录见 [validation.md](validation.md)，返回 [README](../README.md)。

## 刻意设计

**进度与仪式**

- **觉醒音效**复用充能核心使用环节的音效，不额外叠加自定义音效；视觉闪电与电火花粒子补充反馈。
- **觉醒仪式只替换法术书槽中的铜壳书卷**，不支持副手、背包或一次觉醒多本。
- **「十万伏特」由装备触发**（`curios:equip_curio`），只认“装备进法术书栏”这个动作。
- **「近战法师」不要求击杀**：只要求主手神圣十字造成一次直接近战伤害；格挡、弹射物、法术与宠物击杀不算。
- **「物理超度」按减免前伤害判定**：取单次神圣打击的护甲/吸收减免前数值，完全格挡不计。
- **神圣打击 +1 可以超过等级上限**：有意强化神圣十字的专精定位，与本体亲和类加成一致。
- **火焰上限 8 处**：觉醒仪式在玩家脚下生成火焰，限制数量以避免大范围破坏。

**法杖**

- **副手不生效**：所有法杖属性固定为 `MAINHAND`，与本体法杖一致；不额外实现副手加成。
- **只接受主世界原木**：下界木材与猩红/炽焰主题关联，不适合神圣/自然法杖；
  `#minecraft:logs_that_burn` 排除下界菌柄/菌核。
- **花环手杖/落樱手杖的晶体是装饰**：全亮代码模型，不影响属性；加成来自 `StaffTier`。
- **落樱手杖是独立物品皮肤**：与花环手杖共用属性、取景、杖身几何与晶体网格，
  只能通过锻造台互转；“变出花田的魔法”只认花环手杖。
- **末影权杖是混合 BEWLR**：静态 baked body 负责 40.4 单位的长杖轮廓，
  3×3×3 浮空末影之眼由代码绘制并只做 Y 轴上下浮动；不做全代码化杖身。
- **藤蔓用斜向藤条近似**：原版模型只允许 0 / ±22.5 / ±45 的元素旋转，做不出真正螺旋；
  花环的 13 段 22.5° 弧段利用“弦方向 = 弧中点切线”落在合法角度上。
- **末影权杖手柄偏细**：当前 body 用 1.52 单位握把；模型已验收可用，
  后续如做美术优化可参考 [ender_scepter.md](art_prompts/ender_scepter.md)（手柄进一步加长、收细到 1.8–2.0）。
- **无名魔典不是法术书**：它是普通 `Item`，没有 `SpellContainer`，不进 Curios 法术书栏；
  主手右击只提示「你无法解读书上的文字……」，不施法；魔典法杖才是施法道具。
- **魔典法杖是混合 BEWLR**：`builtin/entity` 外壳 + 53 元素静态 body（64×64 图集）+
  代码驱动的打开书页/符文/链条（64×64 page 图集）；书头是打开的书，不再用合上的书。
- **无名魔典使用 Iron's 书本模板**：`neoforge:separate_transforms`，`base` =
  `template_spell_book_model` + 64×64 皮肤，`perspectives.gui` = 16×16 平面图标。
- **0.4.3 三把 AI 杖是无学派彩蛋**：不加入任何八学派 `school_staves/*` 标签，
  不影响「万法皆通」；三把杖都只做「body + 一个全亮动态部件」，
  不做整杖旋转/缩放，也不新增进度/成就。
- **三把 AI 杖的 body 都是静态 baked JSON**：鲸汐的蓝宝石、白龙杖的紫晶 + 短链、
  双星杖的四角星分别由 BEWLR 绘制；鲸汐的铃/鲸尾坠、双星杖的猫尾保持静态。
- **AI 杖的 GUI 统一为 45° 平面对角线**：手部/地面/固定视角沿用 `ice_staff`，
  GUI 统一 `rotation [0, 0, -45]`，按各自头宽缩放到 0.56–0.62 并居中；
  与花环/魔典法杖的 2D 取景角度一致，不再用会让杖身竖起来的 3D 侧转。

**花环与材料**

- **花环是纯头饰**：没有护甲值/耐久，不是 `ArmorItem`，只能进 Curios `head` 栏。
- **佩戴位置上移 1 像素**：`WreathHeadRenderer` 整体上移，让叶环落在头顶。
- **0.2.1 材料是纯合成材料**：神圣金锭/黄金十字架没有额外效果，只用于神圣十字。

**皇冠头饰（1.1.0）**

- **九顶皇冠都是纯头饰**：Curios `head` 槽、0 护甲、不实现 `Equipable`；
  +150 最大法力值 / +25% 法力值恢复走 Curios 物品属性，1 个法术槽用
  `IPresetSpellContainer` 预设，和铁魔法黯淡皇冠的正面效果一致，不带攻击伤害惩罚。
- **学派皇冠复用同一底冠**：`SchoolCrownItem` 继承 `GleamingGoldCrownItem`，
  在 Curios 属性表里再加 +10% 对应学派法术强度（`ADD_MULTIPLIED_BASE`）；
  八顶已实装学派皇冠都沿用闪耀金冠的剪影、96×96 UV 和两层模型，但不单独建模；
  色彩由锻造材料或材质来源决定：余烬之冠取灰烬源质与炽焰符文的炭黑 / 灰烬 / 余烬橙，
  寒霜之冠取永冻碎片与冰霜符文的深蓝 / 亮冰蓝 / 冰白，精灵花冠取魔法花环与自然符文的
  叶绿 / 紫花 / 青花高光，苍雷之冠取闪电符文与充能核心的蓝紫 / 电光青，神圣金冠取
  神圣符文与圣金锭的白金/象牙色，唤魔者之冠取唤魔符文与高位法印的深绿 / 紫 / 金，
  守望者之冠取末影符文与 E 版虚空回响的深靛紫 / 紫晶 / 薄荷青，堕天使之冠取猩红精华
  （`blood_vial`）暗红瓶液里的深酒红 / 血红 / 玫瑰红高光。
- **免疫实现对齐铁魔法戒指**：余烬之冠由 `CrownImmunityHandler` 监听
  `LivingIncomingDamageEvent`，按 `#minecraft:is_fire` 取消伤害并 `clearFire()`，
  同焰护之戒；寒霜之冠在 `curioTick` 中每 tick 将冻结值归零并允许细雪行走，
  同冰护之戒；精灵花冠在 `curioTick` 中每 tick 移除中毒效果，同毒护之戒。
  三顶都只检查 Curios `head` 槽位，不再使用自建 damage type 标签。
  冰/毒两顶不直接取消冰霜或毒云法术伤害，这与对应戒指的效果一致。
- **苍雷、神圣、唤魔、守望者、堕天使的实现**：
  - 苍雷之冠的移动速度与攻击速度由 `ThunderCrownItem.curioTick` 维持临时属性修饰符：
    常态 +10%，`level.isThundering()` 时切换为 +20%（天气变化时移除旧修饰符并按新数值重加）。
    移速使用 `Attributes.MOVEMENT_SPEED`（`ADD_MULTIPLIED_BASE`）；攻速使用急迫效果修改的
    `Attributes.ATTACK_SPEED`（`ADD_MULTIPLIED_TOTAL`，+10% / +20% 对应急迫 I / II 的攻速加成），
    而不是攻击伤害。1.1.1-hotfix 移除了原 `ThunderCrownHandler` 在 `LivingDamageEvent.Pre`
    中施加的全部伤害加成；
  - 神圣金冠通过 `ModAttributes` 注册可同步玩家属性 `villager_reputation`，佩戴时 +75；
    `VillagerReputationMixin` 在 `Villager.updateSpecialPrices` 中加入该属性值；
  - 唤魔者之冠通过 Curios 的 `getFortuneLevel` / `getLootingLevel` 钩子各返回 +1，
    对应 Artifacts 迷信之帽（抢夺）与幸运围巾（时运）的效果语义。
  - 守望者之冠把最近一次安全站立的地面（维度 + 坐标）记在玩家持久化数据里；
    跌到世界最低建筑高度以下时传送回该点，找不到有效落点时在水平 32 格内寻找
    可站立地表。传送后重置下落距离，触发 `CHORUS_FRUIT_TELEPORT` 与
    `REVERSE_PORTAL` 表现，并给皇冠加上 60 秒冷却；皇冠本身不消耗，冷却不经过
    Curios 属性逻辑，所以 +10% 末影法术强度等效果照常保留。
    漂浮效果由 `MobEffectEvent.Applicable` 拒绝新施加、`curioTick` 清理已有效果；
    创造/旁观模式不触发。相较 Artifacts 紫颂图腾的随机传送，这里改用
    **最后安全地面**，避免在末地虚空中随机落点仍可能悬空。
  - 堕天使之冠用 `FallenAngelCrownHandler` 在 `LivingDamageEvent.Post` 中读取最终实际伤害，
    当伤害来源实体是佩戴者、目标不是佩戴者本人时，以 `wearer.heal(damage * 0.15F)`
    回复 15%；`FallenAngelCrownItem` 保存 `LIFESTEAL_FRACTION` 常量，治疗受最大生命值限制。
    任意能追溯到佩戴者的攻击/法术伤害都适用，以最终实际伤害作为治疗基数。
- **头饰模型不依赖 GeckoLib**：`CrownHeadModel` 用两层开口冠带（内层尖角冠、
  外层细环）直接绘制四边形；贴图沿用黯淡皇冠头盔的 96×96 UV 布局，便于对照。
- **头饰单位换算**：`CrownHeadModel` 的坐标与 `ModelPart` 一样是头像素单位
  （1/16 方块）。因为直接提交 `VertexConsumer` 绕过了 `ModelPart` 的内部除以 16，
  `CrownCurioRenderer` 会在头部枢轴变换后显式缩放 `1/16`；否则头饰会被放大 16 倍
  并悬在头顶上方。
- **物品栏图标沿用原版轮廓、重绘金阶**：保留黯淡皇冠图标的辨识度，
  深色描边、白金光芯与额外三点闪光用来区分原版金冠。
- **锻造沿用原版组件继承**：`minecraft:smithing_transform` 只复制基底的组件修改；
  黯淡皇冠的护甲属性是物品默认属性，不会作为组件带到闪耀金冠。
  第二条升级（闪耀金冠 → 学派皇冠）同样继承基底的组件修改（含法术槽）。
  法术槽、附魔、自定义名称仍由原版锻造继承，需在游戏内验收时再确认。
- **佩戴音效统一**：`GleamingGoldCrownItem.getEquipSound` 返回
  `SoundEvents.ARMOR_EQUIP_DIAMOND`（音量与音高均为 1.0），所有学派皇冠子类继承该实现，
  戴冠时使用钻石盔甲的装备音效。Curios 9.5.1 的 `ICurioItem.onEquipFromUse` 默认实现
  会调用空的 `defaultInstance`、不会取到物品的 `getEquipSound`，因此基类同时覆写
  `onEquipFromUse`，把当前皇冠 `getEquipSound` 返回的 `SoundInfo` 实际播放出来。

**虚空回响（1.1.0）**

- **来源与定位**：把紫水晶碎片丢入虚空，碎片在世界底部以下转化为虚空回响
  `irons_spells_addenda:void_echo`，保留整组数量并向上漂浮。它是 `RARE`、堆叠 64、
  防火的纯材料，不是装备；现已用于守望者之冠的锻造配方。
- **参考 Create 的暗影钢**：行为对照 Create 1.21.1-6.0.10 的
  `ChromaticCompoundItem` / `ShadowSteelItem`。`VoidEchoConversionHandler` 监听
  `EntityTickEvent.Post`：物品必须在世界最低建筑高度以下，且
  `y - deltaY < minBuildHeight - 10`（与 Create 同样要求 10 格裕量），
  才把 `minecraft:amethyst_shard` 换为等量 `void_echo`；不像普通合成那样使用配方 JSON。
  转化后初速度 `(fallDistance + 3) / 50` 格/tick、无重力，并延长物品寿命，
  向上漂回掉落前的高度附近，玩家可在漂回时接住。
- **表现**：转化时播放 `AMETHYST_BLOCK_RESONATE` 并产生 `END_ROD` /
  `REVERSE_PORTAL` 粒子；`VoidEchoItem.onEntityItemUpdate` 在服务端持续
  `setNoGravity(true)`，在客户端按低概率生成向上漂的 `END_ROD`（偶尔
  `REVERSE_PORTAL`）尾迹。这样从任何途径得到的虚空回响都无重力，不会落地。
- **初版图标（E 版）**：16×16 中空紫晶回声环，紫水晶环壳围出透明虚空核心，
  核心中悬着薄荷青/青绿色回声；共 10 种不透明色。配色和构图见
  [void_echo.md](art_prompts/void_echo.md)；来源为
  [候选 E](art/void_echo_candidates/void_echo_e.png)，
  由 `tools/generate_void_echo_assets.py` 生成。

## 1.1.0 皇冠：守望者之冠

- **已经实装**：末影符文 + 闪耀金冠 + 虚空回响在锻造台合成，物品 ID
  `irons_spells_addenda:watcher_crown`，中文名「守望者之冠」/ 英文名 Watcher Crown。
- **虚空保护不消耗皇冠**：跌入虚空后返回最后安全地面；触发后只有皇冠物品进入
  60 秒冷却，+10% 末影法术强度等 Curios 佩戴效果不受冷却影响。这是原方向
  「掉入虚空时传送 + 免疫漂浮」的落地实现；保命思路参考 Artifacts 紫颂图腾
  （`chorus_totem` 的 `DeathProtectionTeleport`），但本皇冠改为更早的世界底部以下触发，
  并使用可验证的最后安全地面，而不是触发致死结算或随机传送。
- **漂浮免疫**：新施加的漂浮效果被 `MobEffectEvent.Applicable` 拒绝，已存在的
  漂浮效果由 `WatcherCrownItem.curioTick` 每 tick 移除。
- **初版美术**：沿用皇冠系 16×16 图标、96×96 头饰 UV 与两层冠带模型，配色来自
  末影符文与 E 版虚空回响；预览见 [图标](preview/watcher_crown_icon.png)、
  [头饰贴图](preview/watcher_crown_head_texture.png)、
  [佩戴预览](preview/watcher_crown_worn.png)，提示词见
[watcher_crown.md](art_prompts/watcher_crown.md)。

## 1.1.0 皇冠：堕天使之冠

- **已经实装**：物品 ID `irons_spells_addenda:fallen_angel_crown`，中文名「堕天使之冠」/
  英文名 Fallen Angel Crown；+10% 猩红法术强度来自 `AttributeRegistry.BLOOD_SPELL_POWER`，
  与其余学派皇冠共享闪耀金冠的 Curios 属性与 1 个法术槽位。
- **吸血 15%**：`FallenAngelCrownHandler` 监听 `LivingDamageEvent.Post`，读取最终实际伤害，
  在伤害来源是佩戴者且目标不是佩戴者本人时回复 `finalDamage * 0.15F`；
  不额外增加攻击力，不是吸血附魔，治疗不会超过最大生命值。
- **配方（1.1.1 补齐）**：猩红符文 + 闪耀金冠 + 绯红金属锭，在锻造台合成。
  绯红金属锭的配方相对位置与神圣金锭相同：四角奥术源质、四边铁锭、中心猩红精华瓶；
  它同时也是后续堕天十字（猩红法杖）的材料。
- **初版美术**：沿用皇冠系 16×16 图标、96×96 头饰 UV 与两层冠带模型；颜色取
  `irons_spellbooks:blood_vial`（猩红精华瓶）的暗红色阶：`#321E21` / `#420000` /
  `#5B0716` / `#802D4E` / `#8C2538` / `#B74C60`，两个浅玫瑰色 `#D494A0` / `#DFAEB7`
  由 `#B74C60` 提亮得到。预览见 [图标](preview/fallen_angel_crown_icon.png)、
  [头饰贴图](preview/fallen_angel_crown_head_texture.png)、
  [佩戴预览](preview/fallen_angel_crown_worn.png)，提示词见
  [fallen_angel_crown.md](art_prompts/fallen_angel_crown.md)。

## 1.1.1 成就树：铁魔法：补遗

- **独立标签页**：根节点 `addenda_root` 没有 `parent`，使用原版书架贴图作背景，
  图标为书与笔；玩家进入世界后由 `minecraft:tick` 触发默认解锁，不依赖任何物品。
- **层级与条件**：根节点下分两支——黯淡皇冠 → 闪耀金冠 → 余烬之冠，以及虚空回响。
  十二个成就都只有一条 criterion：根节点是 `minecraft:tick`，十一个物品成就是
  `minecraft:inventory_changed`（`conditions.items`）；父节点决定树上的位置，不另写解锁逻辑。
- **文案与诗句**：折戟沉沙铁未销、自将磨洗认前朝取自杜牧《赤壁》；
  英文名保留「折戟 / 磨洗 / 前朝」的意象（Broken Halberd, Iron Unrusted /
  Washed and Polished, a Relic of a Bygone Age），不自创与原诗无关的梗。
- **皇冠线延伸**：余烬长燃接在自将磨洗认前朝之后，获取余烬之冠（`ember_crown`）解锁；
  描述「用灰烬源质锻造闪耀金冠。」按原文保留，英文为 Forge a Gleaming Gold Crown with Cinder Essence.
- **其余七顶学派皇冠**：寒霜之冠、精灵花冠、苍雷之冠、神圣金冠、唤魔者之冠、守望者之冠、
  堕天使之冠的成就父节点均为「自将磨洗认前朝」，获取对应皇冠解锁；名称暂用物品名，
  中英文描述统一为占位文案「（暂时还没有想好）」/ Coming soon...，之后可逐条替换为正式文案。
- **展示**：十二条进度都 `hidden: false`、`show_toast: true`、`announce_to_chat: true`；
  自将磨洗认前朝、余烬长燃与七顶学派皇冠的成就用 `goal` 框，其余为 `task`。

## 1.1.1 绯红金属锭

- **定位**：`UNCOMMON`、堆叠 64 的纯合成材料，普通 `Item`；主创造页与 Iron's materials 页可见。
- **配方**：沿用神圣金锭 `["AGA", "GPG", "AGA"]` 的相对位置，把金锭换为铁锭、神圣珍珠换为
  猩红精华瓶（`irons_spellbooks:blood_vial`）：四角奥术源质、四边铁锭、中心猩红精华瓶。
- **用途**：与猩红符文、闪耀金冠在锻造台合成堕天使之冠；也是后续堕天十字的材料。
- **初版图标（候选 B）**：沿用神圣金锭的斜置锭形，暗绯红金属主体上嵌着由奥术洋红
  `#C44FA3` 与少量暗紫 `#6B3A73` 像素组成的奥术反应带，用色阶和浅玫瑰亮面表现金属反光；
  生成器为 `tools/generate_crimson_metal_ingot_assets.py`，与候选 B 原图逐像素一致，
  提示词与调色板见 [crimson_metal_ingot.md](art_prompts/crimson_metal_ingot.md)。

## 1.1.1 神圣金锭图标

- **采用候选 A「Faceted Holy Light」**：1.1.1 将神圣金锭的实装图标换为候选 A；沿用配方参考图里
  的斜置 3/4 锭形与倒角，顶部/短端保持浅圣金与象牙金，长倒角从紫水晶、淡紫、长春花蓝
  过渡到右端的奥术蓝，共 96 种不透明色和透明背景。贴图与
  `docs/art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png` 逐像素一致。
- **只换图标**：神圣金锭的名称、配方与用途不变，黄金十字架图标不变；
  `tools/generate_material_assets.py` 导入候选生成器的 `make_faceted_holy_light()` 复现贴图，
  设计 brief 与提示词见 [holy_gold_ingot.md](art_prompts/holy_gold_ingot.md)。

## 已知限制

- **魔网杖胚图标是初版**：16×16 像素画已可用，正式美术可按
  [weave_staff_blank.md](art_prompts/weave_staff_blank.md) 重画。
- **三把 AI 杖暂无进度/成就**：按彩蛋定位不新增进度，也不影响 0.4.2 的收藏成就。
- **0.4.2 游戏内验收待做**：两个挑战成就已改为「物品栏内同时集齐八件」判定，
  只做了静态/构建校验，尚未由真实玩家在游戏内实际收集验证；当前判定不涉及 Curios 装备路径。
- **高位法印掉落尚未实机验证**：战利品表/全局修饰符静态校验通过，但还没有在服务端实际击杀高位唤魔者确认。
- 讲台展开模型已做离线预览。游戏内摆放效果和潜行右键取书尚待客户端确认。
- 花环手杖/落樱手杖的杖身与晶体是静态装饰，暂无呼吸/旋转动画；不影响正式使用。
- 神圣十字、花环、书本文本等资源检查为静态/软件渲染检查，最终观感以游戏内为准。
- 1.1.0 九顶皇冠是初版：图标、头饰贴图与两层冠带模型只做了离线预览、
  静态校验和开发服务端物品检查，客户端佩戴观感尚未目视验收；锻造配方也还没在
  游戏内用真实玩家合成过。三顶学派皇冠的免疫实现以及苍雷的移速与攻速、神圣金冠的
  村民声望、唤魔者之冠的时运/抢夺钩子只做了编译、静态校验和服务端加载检查，
  尚未在游戏内用真实玩家验证。守望者之冠的虚空保护、60 秒冷却、安全点回传与
  漂浮免疫也仅通过编译、静态校验和服务端加载检查，尚未用真实玩家实际坠入虚空验证；
  堕天使之冠的 15% 吸血只通过编译、静态校验和服务端加载检查，尚未用真实玩家实际攻击验证。
- **1.1.1 尚未实机验收**：十二枚新成就的默认解锁、父节点显示与 toast 只做了静态校验；
  绯红金属锭和堕天使之冠的配方尚未由真实玩家在合成台 / 锻造台实际合成；
  绯红金属锭图标只做过离线预览，客户端观感以游戏内为准。
- **1.1.1-hotfix 尚未实机验收**：苍雷之冠的 +10% / +20% 移速与攻速、晴天与雷雨切换、
  离槽清理已通过编译、静态校验与开发服务端加载检查，尚未由真实玩家实机确认属性面板。
- **虚空回响**：初版图标已改为候选 E；开发服务端在末地做过真实掉落测试：紫水晶碎片从
  y=200 跌入虚空后转为虚空回响，count=2 保留，约 17.5 秒后已上浮回 y≈199。
  客户端粒子/音效听感与真实玩家手动抛掷尚未验收；如今已作为守望者之冠的锻造材料。
- 高位法印已接入专用战利品表；其它物品暂无战利品表与 `UniqueSpellBook` 式法术预设
  （两本书和法杖都只提供合成/施法基础行为）。
- 目前只有中/英文本地化，其它语言回退英文。
- Curios `head` 槽由 `player_head.json` 补充；若其它模组也开放 head 槽，
  Curios 会合并槽位（Curios 兼容行为，不由本模组控制）。
- 花环佩戴高度以“上移 1 像素”为准，实际观感建议进游戏确认。
- 后续微调贴图/模型仍可按 [art_prompts 索引](art_prompts/README.md) 与对应生成器更新；
  更新后重新构建并跑 [validation.md](validation.md) 中的检查。
