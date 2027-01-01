# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与[语义化版本](https://semver.org/lang/zh-CN/)。
早期版本的日期没有记录，只保留版本号；构建数据来自当时的发布包。

## [1.2.0-beta-2] - 2027-01-01

> 中英文发布说明：[docs/release_notes/1.2.0-beta-2.md](docs/release_notes/1.2.0-beta-2.md)

### Changed

- **适配 Iron's Spells 'n Spellbooks 4.0.1**：编译目标更新为 `1.21.1-4.0.1`，
  并加入 4.0 新增的强制前置 Skillcasting（本构建使用 `1.21.1-1.0.1`）与 Iron's Lib `1.21.1-2.5.1`。
  属性注册表、法术容器、法术等级事件、法术伤害源、圣击等级钩子与亲和提示均改用 4.x API：
  冷却缩减/施法时间缩减属性来自 `SkillcastingAttributes`，法术书与皇冠使用 4.x 物品组件，
  神圣打击等级通过 `BuildCastContextEvent.Level` 调整。
- **同一 JAR 继续兼容 Iron's Spells 3.16.5**：运行时检测已安装版本，3.x 时走反射调用
  `ISpellContainer`、`ModifySpellLevelEvent`、旧 `SpellDamageSource` 与旧 `AffinityData`。
  `neoforge.mods.toml` 的 Iron's 最低版本仍为 `1.21.1-3.16.5` 且不设上限；`skillcasting` 声明为可选依赖，
  3.x 玩家不需要安装。九顶皇冠在 3.x 仍会在物品原型上得到单格法术容器，首个 tick 只作为旧存档兜底。
- 雷霆炼金锅的墨水档位、卷轴品质读取与清洗概率，法杖属性，法术书觉醒继承和神圣打击等级/进度判定均沿用原数值与行为；
  未新增或移除物品、方块、配方与进度。
- **雷霆卷册按 Iron's 版本切换装备加成**：Iron's 低于 4.0 时保持 +10% 雷霆法术强度与 +200 最大法力值；
  Iron's 4.0 及以上时移除雷霆法术强度，改为 +25% Spell Projectile Speed 与 +200 最大法力值。
- 版本号升至 `1.2.0-beta-2`（1.2.0 系列第二个测试预览版）。

### Build

- JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）；编译依赖：
  Iron's Spells `1.21.1-4.0.1`、Skillcasting `1.21.1-1.0.1`、Iron's Lib `1.21.1-2.5.1`、
  GeckoLib 4.9.3、PlayerAnimator 2.0.4+1.21.1、Curios 9.5.1+1.21.1、JEI 19.25.1.328。
- 2027-01-01 打包 `irons_spells_addenda-1.21.1-1.2.0-beta-2.jar`：345,952 字节 / 331 条目 / 94 个 class。
- SHA-256：`583dab0c20a1795a25978f72dd9f9257ed678b7c848e7f2dc2cb513a8fb8dad2`。
- `validate_assets.py --jar ...` 共 1187 条 `[ok]` 全部通过；末影权杖、三把 AI 杖和魔网杖胚的其余五个专项校验器也全部通过。
- 4.0.1 + Skillcasting 隔离测试服启动成功，加载 1553 个配方与 1606 个进度，
  `CAULDRON PASS: 291 checks`；新增的跨版本兼容矩阵在 4.0.1 与 3.16.5 上各通过 124 项检查。
  3.16.5 使用 Iron's Lib 2.3.0、GeckoLib 4.7.5.1、PlayerAnimator 2.0.1、不含 Skillcasting，单独验证旧 api 包的反射路径。

## [1.2.0-beta-1] - 2026-12-29

> 中英文发布说明：[docs/release_notes/1.2.0-beta-1.md](docs/release_notes/1.2.0-beta-1.md)

### Added

- **1.2.0 首个测试预览版**：新增雷霆炼金锅（`thunder_cauldron`）和红石机器接口（`redstone_interface`）。
  主机有 9 个通用输入格、1 个独立空瓶槽和 5 个分档成品槽。九格可放墨水瓶和升级材料，切到卷轴清洗后可放卷轴、水瓶和水桶。
  未选目标也能倒墨；选定目标后一次只运行一个可用的服务端配方，跨格合计匹配材料，最多四批独立计时，中间墨水自动回流。
  卷轴清洗与墨水升级共用并行上限，默认最多同时洗 4 张。同格堆叠也能并行，每张独立计时、判定成败，成功才扣水。
  接口只控制所附主机；任一接口收到信号时暂停加工，装瓶与物品、流体输入仍可运行。
- 新增服务端配置 `[thunderCauldron]`：两罐共用容量 `tankCapacity`、余水上限 `waterCapacity`
  （默认均为 4000 mB，墨水范围 250～16000，余水范围 250～32000）和并行批数 `parallelBatches`（默认 4，范围 1～4）。
- 新增首次获得主机的进度「胸有成墨 / Think in Ink」、中英文界面与可选 JEI 信息页。
  名称、工作台配方与进度均为暂定，方块和界面美术、音效先用占位方案。
  现有玩法与容量限制见[机器说明](docs/content.md#ink-cauldron)。

### Changed

- 版本号升至 `1.2.0-beta-1`（1.2.0 首个测试预览版）。本版本用于功能测试与反馈收集，
  名称、注册 ID、工作台配方、进度细节、模型、界面和音效仍可能调整，正式 1.2.0 发布前继续验收。
  平台保持 Minecraft 1.21.1 / NeoForge 21.1，
  Iron's Spells 'n Spellbooks 只保证本地编译使用的 `1.21.1-3.16.5`。
- 源代码许可证由 **MIT + NO CLAUDE License 1.0（MITNC-1.0，`LicenseRef-MITNC-1.0`）**升级为
  **MIT + No Capture License 1.1（MITNC-1.1，`LicenseRef-MITNC-1.1`）**。新许可证改为按行为标准定义
  Excluded Party（典型为 Anthropic），并保留文本与数据挖掘权利；美术资源仍为 All Rights Reserved。
  README、CONTRIBUTING、LICENSE-ASSETS 与 `neoforge.mods.toml` 的许可说明已同步。
- 重构 [CONTRIBUTING.md](CONTRIBUTING.md) 的 MITNC-1.1 限制说明：第一段只描述许可证限制，第二段为
  「针对开发者的特别注明」，明确 Anthropic 属于 Excluded Party，禁止使用 Claude 模型、Claude Code 等
  Anthropic 公司开发的模型或产品参与本仓库，PR 中发现使用痕迹将直接拒绝，并说明 Excluded Party 范围会实时更新。
  第三段为 Claude Agent（主智能体）及其子智能体（subagents，子代理）、Claude Code、Claude Managed Agents
  等 Anthropic 智能体／AI 爬虫的限制说明：采用中性条款与明确的主体限定，说明相关访问、采集请求将被拒绝，
  并注明本段不针对其他 AI 工具。
  新增内容同步的英文版 [CONTRIBUTING.en.md](CONTRIBUTING.en.md)，两份指南顶部互链，README 的贡献区已加入入口。

### Build

- JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）。
- 2026-12-29 打包 `irons_spells_addenda-1.21.1-1.2.0-beta-1.jar`：331,624 字节 / 323 条目 / 87 个 class。
- SHA-256：`45953951050b425869a08f7975ebf749d2faf91d67f94f821fb5462941de9b39`。
- `validate_assets.py --jar ...` 共 1175 项检查全部通过；其余五个专项校验器也全部通过。
- 隔离测试服启动成功，`Loaded 1551 recipes`、`Loaded 1603 advancements`，`CAULDRON PASS: 291 checks`。
  离线启动时有 Mojang 公钥和 Iron's Lib 联网失败日志，不涉及配方或进度解析。

## [1.1.1-hotfix] - 2026-12-24

> 中英文发布说明：[docs/release_notes/1.1.1-hotfix.md](docs/release_notes/1.1.1-hotfix.md)

### Changed

- **苍雷之冠效果调整**：常态下移动速度 +10%、攻击速度 +10%，雷雨天两项加成均提升至 +20%；
  移除原来 +20% / +40% 的“全部伤害”加成。移速与攻速都由 `ThunderCrownItem.curioTick` 的
  临时属性修饰符提供：移速继续使用 `Attributes.MOVEMENT_SPEED`（`ADD_MULTIPLIED_BASE`），
  攻速使用急迫（Haste）修改的 `Attributes.ATTACK_SPEED`（`ADD_MULTIPLIED_TOTAL`）；
  天气变化时移除旧修饰符并按新值重加，离开头饰槽或卸下时移除。`ThunderCrownHandler`
  及它在 `LivingDamageEvent.Pre` 中施加的全部伤害加成已删除。配方（闪电符文 + 闪耀金冠 + 充能核心）、
  +10% 雷霆法术强度与其他属性不变；中英文 tooltip 已同步。
- 版本号升至 `1.1.1-hotfix`；README、内容明细、设计说明、路线图、验证记录与发布说明同步更新。
  `validate_assets.py` 的苍雷之冠检查改为 +10% / +20% 的移速、攻速（含急迫同款攻速属性）及中英文文案，
  JAR 检查确认旧的 `ThunderCrownHandler` 不再打包。
- 源代码许可证由 MIT 改为 **MIT + NO CLAUDE License 1.0（MITNC-1.0，SPDX：`LicenseRef-MITNC-1.0`）**：
  继续允许使用、修改、合并、发布、分发、再许可和销售，但排除 Anthropic, PBC 及其关联方；
  美术资源仍为 All Rights Reserved。README、CONTRIBUTING 与 `neoforge.mods.toml` 的许可说明已同步，
  构建的 jar 也会附带 `LICENSE` 与 `LICENSE-ASSETS`。
- `CONTRIBUTING.md` 新增贡献提醒：依照 MITNC-1.0，请勿使用 Claude 大模型、Claude Code 等
  Anthropic 公司开发的模型及产品访问、处理或再分发本仓库作品。

### Build

- JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）。
- 2026-12-24 打包 `irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`：269,007 字节 / 287 条目 / 71 个 class。
- SHA-256：`3c315d8d852b7404c3b8574bd1fdcd0a339f58a7cc16d075ea001c5b13ad1b6b`。
- `validate_assets.py --jar ...` 共 1113 项检查全部通过；其余五个专项校验器也全部通过。
- 开发服务端启动成功，`Loaded 1549 recipes`、`Loaded 1508 advancements`；
  `tools/smoke_test_server.py` 89 项全部通过。
- 2026-12-25 以同一版本号 `1.1.1-hotfix` 重新打包（仅许可证及元数据变更）：
  `irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`，270,163 字节 / 287 条目 / 71 个 class。
- SHA-256：`e0d5d108f88ffee8a65bb0eb7f17d8b5ca7fb4c90cd5a9fdee7770b5d243c18a`。
- `validate_assets.py --jar ...` 共 1113 项检查全部通过；其余五个专项校验器也全部通过。

## [1.1.1] - 2026-12-23

> 中英文发布说明：[docs/release_notes/1.1.1.md](docs/release_notes/1.1.1.md)

### Added

- 新增本模组第一棵独立成就树 **「铁魔法：补遗 / Iron's Spells: Addenda」**，共 12 个进度：
  - 根节点「铁魔法：补遗 / Iron's Spells: Addenda」：没有父节点，进入世界后默认解锁
    （`minecraft:tick`），描述「把咒语书漏掉的页，补回去。」；
  - 「折戟沉沙铁未销 / Broken Halberd, Iron Unrusted」：父节点为根节点，
    获取黯淡皇冠（`irons_spellbooks:tarnished_helmet`）解锁，描述「获取黯淡皇冠。」；
  - 「自将磨洗认前朝 / Washed and Polished, a Relic of a Bygone Age」：父节点为
    「折戟沉沙铁未销」，获取闪耀金冠（`irons_spells_addenda:gleaming_gold_crown`）解锁，
    描述「用金锭和奥术源质让褪色的皇冠重放光芒。」；
  - 「余烬长燃 / Embers Ever Burning」：父节点为「自将磨洗认前朝」，获取余烬之冠
    （`irons_spells_addenda:ember_crown`）解锁，描述「用灰烬源质锻造闪耀金冠。」；
  - 其余七顶学派皇冠各新增一条占位成就（`frost_crown` / `sylvan_crown` / `thunder_crown` /
    `holy_gold_crown` / `evoker_crown` / `watcher_crown` / `fallen_angel_crown`）：父节点均为
    「自将磨洗认前朝」，获取对应皇冠解锁；成就名暂用物品名，描述统一为「（暂时还没有想好）」
    / `Coming soon...`；
  - 「虚空涟漪 / Ripple in the Void」：父节点为根节点，获取虚空回响
    （`irons_spells_addenda:void_echo`）解锁，描述
    「向虚空扔出一块紫水晶碎片，收集来自虚空的回响。」
  - 除根节点外的 11 条物品进度都用 `minecraft:inventory_changed` 的 `conditions.items` 判定；根节点使用书架背景
    与书与笔图标，其余节点用对应物品图标。中英文标题与描述均已补齐；两个诗名取自杜牧《赤壁》
    「折戟沉沙铁未销，自将磨洗认前朝」。
- 新增合成材料 **绯红金属锭 / Crimson Metal Ingot**
  （`irons_spells_addenda:crimson_metal_ingot`）：`UNCOMMON`、堆叠 64、无额外效果的纯材料；
  主创造页与 Iron's materials 页可见。
  - 工作台 3×3 配方与神圣金锭相对位置相同：4 个奥术源质在四角、4 个铁锭在四边、
    中心 1 个猩红精华瓶（`irons_spellbooks:blood_vial`）→ 1 个绯红金属锭。
  - 初版 16×16 图标、`minecraft:item/generated` 模型与 256×256 预览；实装图标采用
    **候选 B**（与 `docs/art/crimson_metal_ingot_candidates/crimson_metal_ingot_candidate_b.png`
    逐像素一致）：沿用神圣金锭的斜置锭形，暗绯红金属主体上嵌着奥术洋红/紫红反应带。生成器为
    `tools/generate_crimson_metal_ingot_assets.py`，设计 brief 与中英文提示词见
    [docs/art_prompts/crimson_metal_ingot.md](docs/art_prompts/crimson_metal_ingot.md)。
- 补上**堕天使之冠**的锻造配方：猩红符文（`irons_spellbooks:blood_rune`）+ 闪耀金冠 +
  绯红金属锭 → 堕天使之冠（`minecraft:smithing_transform`）。绯红金属锭同时也是后续
  「堕天十字」（猩红法杖）的材料。

### Changed

- 版本号升至 `1.1.1`；`neoforge.mods.toml` 简介、README、内容明细、路线图、设计说明、
  工具说明与验证记录同步更新，路线图不再保留已完成的 1.1.1 计划内容。
- `validate_assets.py` 新增绯红金属锭（图标调色板、模型、注册、创造页、语言、配方）、
  堕天使之冠锻造配方、成就树（父节点、图标、框架、触发条件、中英文案）与 1.1.1 元数据检查，
  并更新九顶皇冠「全部有配方」的断言；`smoke_test_server.py` 的材料检查加入绯红金属锭；
  另新增苍雷之冠 20% / 40% 常量、天气切换与中英文 tooltip 检查，
  以及神圣金锭候选 A 贴图/预览的逐像素与 96 色板检查。
- 堕天使之冠、皇冠线相关文档与美术 brief 不再写「暂无配方」；诗名用字核对无误。
- **苍雷之冠效果调整**：常态下移动速度 +20%、造成的全部伤害 +20%；雷雨天两项加成均提升至 +40%
  （`ThunderCrownItem` 的 `curioTick` 按天气切换移速修饰符并常驻，`ThunderCrownHandler`
  不再只限雷雨天）。配方（闪电符文 + 闪耀金冠 + 充能核心）、+10% 雷霆法术强度与其他属性不变；
  中英文 tooltip 已同步。
- **神圣金锭图标更新**：1.1.1 起采用候选 A「Faceted Holy Light」
  （`docs/art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png`，与贴图逐像素一致）：
  沿用配方参考图的斜置锭形与倒角，顶部/短端保持浅圣金与象牙金，长倒角从紫水晶、淡紫、
  长春花蓝过渡到右端的奥术蓝，96 种不透明色与透明背景。只换图标，配方、数值及黄金十字架图标不变；
  `tools/generate_material_assets.py` 导入候选生成器的 `make_faceted_holy_light()` 复现贴图，
  提示词与调色板见 [docs/art_prompts/holy_gold_ingot.md](docs/art_prompts/holy_gold_ingot.md)。

### Build

- JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）。
- 2026-12-23 重新打包 `irons_spells_addenda-1.21.1-1.1.1.jar`（含神圣金锭候选 A 图标、12 节点成就树与各项 1.1.1 调整）：
  266,389 字节 / 286 条目 / 72 个 class。
- SHA-256：`99f6829423a696756a03c1c905f66fb522fcc5b40d046ee85d303a56d42510b4`。
- `validate_assets.py --jar ...` 共 1112 项检查全部通过；其余五个专项校验器也全部通过。
- 开发服务端启动成功，`Loaded 1549 recipes`、`Loaded 1508 advancements`（相比 1.1.0 各 +2 / +12）；
  `tools/smoke_test_server.py` 89 项全部通过（材料检查新增绯红金属锭 3 项）。

## [1.1.0] - 2026-12-20

### Added

- 黯淡皇冠锻造线已实装九顶 Curios `head` 头饰，均无护甲、不占头盔栏，共享
  +150 最大法力值、+25% 法力值恢复与 1 个法术槽位：
  - 闪耀金冠 `gleaming_gold_crown`：去除黯淡皇冠 -15% 攻击伤害的通用金冠；
  - 余烬之冠 `ember_crown`（炽焰）：+10% 炽焰法术强度，免疫火焰伤害并熄灭火焰；
  - 寒霜之冠 `frost_crown`（冰霜）：+10% 冰霜法术强度，免疫冰冻伤害；
  - 精灵花冠 `sylvan_crown`（自然）：+10% 自然法术强度，免疫中毒伤害；
  - 苍雷之冠 `thunder_crown`（雷霆）：+10% 雷霆法术强度；雷雨天移动速度 +10%、
    造成的全部伤害 +10%；
  - 神圣金冠 `holy_gold_crown`（神圣）：+10% 神圣法术强度；佩戴时村民声望 +75；
  - 唤魔者之冠 `evoker_crown`（唤魔）：+10% 唤魔法术强度；佩戴时额外 +1 级时运与抢夺；
  - 守望者之冠 `watcher_crown`（末影）：+10% 末影法术强度；佩戴时免疫漂浮，
    坠入虚空时传送回最后安全地面并进入 60 秒物品冷却，皇冠本身不消耗；
  - 堕天使之冠 `fallen_angel_crown`（猩红）：+10% 猩红法术强度；造成伤害的 15% 回复生命值。
- 八条锻造台配方：奥术源质 + 黯淡皇冠 + 金锭 → 闪耀金冠；炽焰/冰霜/自然/雷霆/神圣/唤魔/末影符文 +
  闪耀金冠 + 灰烬源质/永冻碎片/魔法花环/充能核心/神圣金锭/高位法印/虚空回响 → 对应学派皇冠。
  堕天使之冠当前**不加配方**，只能从创造物品栏或命令获得。
- 三顶学派皇冠的免疫实现对齐铁魔法本体戒指：余烬之冠同焰护之戒，在
  `LivingIncomingDamageEvent` 中取消 `#minecraft:is_fire` 并熄灭火焰；寒霜之冠同冰护之戒，
  在 `curioTick` 中清零冻结值并允许细雪行走；精灵花冠同毒护之戒，在 `curioTick` 中移除中毒效果。
  三条免疫不再使用自建 damage type 标签，提示文案与本体戒指一致。
- 苍雷之冠的雷雨效果：`ThunderCrownHandler` 在 `LivingDamageEvent.Pre` 中给佩戴者的全部伤害 +10%；
  `ThunderCrownItem` 在 `curioTick` 中通过临时移动速度修饰符提供 +10% 移动速度，天气条件直接为 `thunder`；
- 神圣金冠声望：新增可同步玩家属性 `irons_spells_addenda:villager_reputation`；
  佩戴时通过 Curios 获得 +75，并由 `VillagerReputationMixin` 在 `Villager#updateSpecialPrices`
  中加入交易声望；
- 唤魔者之冠：通过 Curios 的 `getFortuneLevel` / `getLootingLevel` 钩子提供 +1 时运与 +1 抢夺。
- 守望者之冠的效果：`WatcherCrownHandler` 在 `PlayerTickEvent.Post` 中跟踪最后安全地面
  （玩家持久化数据，按维度记录）；低于世界最低建筑高度时传送并清除下落距离，记录无效时
  在 32 格内寻找可站立地表。`MobEffectEvent.Applicable` 拒绝新的漂浮效果，
  `WatcherCrownItem.curioTick` 移除已存在的漂浮效果；救回时播放 `CHORUS_FRUIT_TELEPORT`
  并在起点/落点生成 `REVERSE_PORTAL`，有中英文救回消息；创造/旁观模式不触发。
  与闪耀金冠、虚空回响、末影符文在锻造台合成：`ender_rune` + `gleaming_gold_crown` + `void_echo` → `watcher_crown`。
- 堕天使之冠的效果：`FallenAngelCrownHandler` 在 `LivingDamageEvent.Post` 中读取最终实际伤害，
  当来源实体是佩戴者且目标不是本人时调用 `heal(damage * 0.15F)`；近战、投射物与可追溯到佩戴者的
  法术伤害都覆盖，治疗受最大生命值限制。配色取自 Iron's 的猩红精华（`irons_spellbooks:blood_vial`）
  的暗红色阶：`#321E21` / `#420000` / `#5B0716` / `#802D4E` / `#8C2538` / `#B74C60`，
  并以提亮得到的 `#D494A0` / `#DFAEB7` 做中心宝石与闪光高光。
- `irons_spells_addenda.mixins.json`、`VillagerReputationMixin` 与 `ModAttributes` 已加入并注册，
  对应 Artifacts 村民草帽/紫颂图腾等效果参考的设计记录。
- 九顶皇冠初版美术：16×16 物品栏图标、沿用黯淡皇冠头盔 UV 布局的 96×96 头饰贴图、
  共用两层开口冠带模型与 `CrownCurioRenderer` 佩戴渲染。八顶学派皇冠按各自材质来源配色，
  除神圣金冠外不再保留原版金阶主体；守望者之冠取末影符文与 E 版虚空回响的深靛紫/紫晶/薄荷青，
  堕天使之冠取猩红精华的暗红色阶。
- `tools/generate_gleaming_gold_crown_assets.py` 已扩展为皇冠家族生成器，
  同时生成九顶皇冠的图标、贴图、物品模型与离线佩戴预览。
- 新增材料**虚空回响 / Void Echo**（`irons_spells_addenda:void_echo`）：`RARE`、堆叠 64、防火，
  不是 Curios / 装备；主创造页与 Iron's materials 页可见，用来锻造守望者之冠。
  - 将紫水晶碎片（`minecraft:amethyst_shard`）丢入虚空，物品越过世界底部并继续下落约 10 格后，
    转化为等量虚空回响；参考 Create 6.0.10 的 Chromatic Compound → Shadow Steel，
    以 `(fallDistance + 3) / 50` 格/tick 的初速度无重力向上漂浮，延长物品寿命并回到掉落高度附近。
  - 转化时播放 `AMETHYST_BLOCK_RESONATE`、产生 `END_ROD` / `REVERSE_PORTAL` 粒子；
    转化后的掉落物保留稀疏的 `END_ROD` / `REVERSE_PORTAL` 上浮尾迹。
  - 16×16 图标为候选 E：中空紫晶回声环围着透明虚空核心，核心中悬着薄荷青/青绿色回声；
    `item/generated` 模型与 `docs/preview/void_echo_icon.png` 预览由
    `tools/generate_void_echo_assets.py` 生成。完整设计想法与中英文正式美术提示词见
    [docs/art_prompts/void_echo.md](docs/art_prompts/void_echo.md)。
- 新增可选 **JEI 信息页兼容**：`AddendaJeiPlugin` 通过 `IRecipeRegistration.addItemStackInfo`
  为虚空回响注册「用途」信息页（与 Iron's 原版龙鳞、灰烬源质等 guide 信息同一做法），
  中英文文案写明紫水晶碎片落入虚空约 10 格后的转化获取方式。
  未安装 JEI 时不加载该插件；编译期需要 JEI jar（已加入 `setup-libs.ps1` 与 `libs/README.md`）。
- `docs/art_prompts/` 新增皇冠系列文档：以黯淡皇冠为基底的闪耀金冠正式美术提示词
  （16×16 图标、96×96 头饰贴图、模型/渲染规格与落地流程），以及八顶学派皇冠的独立材质配色文档；
  守望者之冠与堕天使之冠的提示词也已补齐。

### Changed

- 「魔法图书馆」与「万法皆通」两条八学派收藏挑战改为要求**物品栏内同时集齐**
  八件对应物品后才获得：每条成就只保留一个 `minecraft:inventory_changed` criterion，
  并在 `conditions.items` 中同时列出八个学派标签。不再按「曾经拥有」逐件累计；
  法术书也不能再通过 Curios `spellbook` 槽的装备判定获得。
  中英文成就描述同步注明「物品栏内同时集齐」。
- 九顶皇冠的佩戴音效统一改为钻石盔甲的装备音效（`SoundEvents.ARMOR_EQUIP_DIAMOND`）：
  `GleamingGoldCrownItem` 同时覆写 `getEquipSound` 与 Curios 实际调用的 `onEquipFromUse`，
  后者播放前者返回的 `SoundInfo`（修复仅覆写 `getEquipSound` 时仍播放默认通用音效的问题）。
- 将 Holy Cross、Ender Scepter、evocation_staff、wreath_staff、deepseek_staff、gpt_staff、
  gemini_staff 的 `display.ground` 对齐到 Iron's 3.16.5 的法杖地面预设：
  `rotation: [0, 0, -45]`、`translation: [1, 6.25, 0]`、`scale: [0.5, 0.5, 0.5]`；
  Sakura Staff 通过父模型继承同一 ground 值。此前 Holy Cross 与 Ender Scepter 因仍保留
  旧 ground 而各有一项校验失败，现已全部通过。
- 将 `docs/art-prompts.md` 按物品拆分为 `docs/art_prompts/` 目录下的独立文档：每件物品一个文件，
  两本书的共用约束、唤魔学派共用设定、皇冠系列共用基底规范与通用落地流程单独成文；
  `docs/art-prompts.md` 保留为入口页，仓库内的美术 brief 链接已改到新文档。
- 版本号定为 `1.1.0`；README、内容明细、路线图、设计说明和验证文档同步到 1.1.0 的范围。
- 仓库公开整理：新增 `LICENSE`（代码 MIT）与 `LICENSE-ASSETS`（美术 All Rights Reserved）。
- README 拆分：版本记录移入本文件，物品/配方明细移入 [docs/content.md](docs/content.md)，
  计划移入 [docs/roadmap.md](docs/roadmap.md)，设计取舍移入 [docs/design-notes.md](docs/design-notes.md)。
- 从 Iron's Spells 提取的模型/贴图、AI 娘设定图不再随仓库分发；文档中的相关链接已清理。
- 修复文档中的失效链接与本机绝对路径。

### Fixed

- 闪耀金冠头饰在 Curios 渲染时漏做模型像素到方块单位的 `/16` 换算，
  导致头饰放大 16 倍并悬在玩家头顶上方；`CrownCurioRenderer` 现在按
  `ModelPart` 的规则缩放，校验器也增加了对应检查。

### Build

- JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）。
- 2026-12-20 构建 `irons_spells_addenda-1.21.1-1.1.0.jar`：
  258,090 字节 / 270 条目 / 72 个 class。
- SHA-256：`ed5a243effd09e9ff915e7aa43edf14e9fc94282a4b413175428842ec6039ea6`。
- 开发服务端启动成功，`Loaded 1547 recipes`；`tools/smoke_test_server.py` 86 项全部通过，
  包含九顶皇冠的显示名、法术槽与 Curios `head` 标签；未安装 JEI 时启动正常，
  安装 JEI 19.25.1.328 后启动与冒烟测试通过。

## [1.0.0] - 2026-12-06

### Changed

- 显示名改为 **铁魔法：补遗 / Iron's Spells: Addenda**。
- mod id / 资源命名空间从 `irons_spells_patch` 改为 `irons_spells_addenda`。
- 旧存档中的 `irons_spells_patch:*` 物品在 1.0.0 中失效（breaking rename）。

### Content

- 保留 0.4.3 的全部内容：铜壳书卷 / 雷霆卷册、神圣十字线、花环线、末影权杖、
  无名魔典 / 魔典法杖、高位法印与唤魔者魔典配方、八学派收藏成就、
  三把 AI 娘彩蛋法杖与魔网杖胚。

### Build

- JDK 21、Gradle 9.2.1、NeoForge 21.1.265（目标 21.1.266）。
- 2026-12-06 基于新的双许可证元数据重新构建。
- 发布包 `irons_spells_addenda-1.21.1-1.0.0.jar`：208,536 字节 / 212 条目 / 53 个 class。
- SHA-256：`e7f65f10c93ae6e8d507f9112f09184c1279b0fc81175fbfb1829934d219c413`。

## [0.4.3] - 日期未记录

### Added

- 鲸汐法杖 `deepseek_staff`：最大法力 +100、法力恢复 +25%、法术强度 +5%。
- 白龙应声杖 `gpt_staff`：吟唱缩减 +15%、冷却缩减 +5%。
- 双星猫耳杖 `gemini_staff`：法术强度 +10%、法术抗性 +10%、移动速度 +10%。
- 魔网杖胚 `weave_staff_blank`：三把 AI 杖的共享合成基底，纯材料。

### Build

- 207,550 字节 / 212 条目；SHA-256 `f18fcb7243f5e01ef7bdeadf0e979259208a80be33fa0c3b987c7cf2d13b8ac7`
  （旧命名空间 `irons_spells_patch`）。

## [0.4.2] - 日期未记录

### Added

- 挑战成就「魔法图书馆 / Magic Library」：集齐八学派法术书。
- 挑战成就「万法皆通 / Master of All Magic」：集齐八学派法杖。

### Build

- 146,337 字节 / 178 条目；SHA-256 `d58bb9f98f7758f9a8bcbede52d523ff4dbb042d0677061c92c0aa1d32822340`
  （旧命名空间）。

## [0.4.1] - 日期未记录

### Added

- 高位法印 `high_seal`：玩家击杀高位唤魔者固定掉落 1 个，不受抢夺影响。
- 唤魔者魔典配方：高位法印 / 不死图腾二选一。
- 无名魔典加入讲台与雕纹书架标签；潜行右击可取回。

### Build

- 140,099 字节 / 158 条目；SHA-256 `35e19d447868837c15298b5233324ce7caad5836d2e95ab777f45f69235c2924`
  （旧命名空间）。

## [0.4.0] - 日期未记录

### Added

- 末影权杖 `ender_scepter`：混合 BEWLR，代码驱动的浮动末影之眼。
- 无名魔典 `nameless_grimoire`：材料书，不能当法术书使用。
- 魔典法杖 `evocation_staff`：打开的书 + 代码驱动书页/符文/链条。

### Build

- 128,308 字节 / 137 条目；SHA-256 `2f70b048d4ad07023af68d436d75bdd36783fc45b18c122d879bb43d616a8b3f`
  （旧命名空间）。

## [0.3.2] - 日期未记录

### Changed

- 花环手杖与落樱手杖的模型、配色、晶体与资源重新验收并重新打包；无新增物品。

## [0.3.1] - 日期未记录

### Added

- 落樱手杖 `sakura_wreath_staff`，与花环手杖可通过锻造台互转。
- 成就「秒速五厘米 / 5 Centimeters per Second」。

## [0.3.0] - 日期未记录

### Added

- 花环手杖 `wreath_staff`，代码驱动的烘焙杖身 + 晶体网格。
- 成就「变出花田的魔法 / Magic to Conjure a Flower Field」。

## [0.2.2] - 日期未记录

### Added

- 花环 `wreath` 与魔法花环 `magic_wreath`，装备到 Curios 头饰栏。

## [0.2.1] - 日期未记录

### Added

- 神圣金锭 `holy_gold_ingot`、黄金十字架 `golden_cross`。
- 神圣十字 `holy_cross` 的新配方与对应进度。

## [0.2.0] 及更早 - 日期未记录

### Added

- 铜壳书卷 `copper_tome`、雷霆卷册 `thunder_spell_book`。
- 神圣十字 `holy_cross` 与基础进度线。
