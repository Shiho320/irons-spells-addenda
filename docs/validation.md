# 验证与验收记录

> 本文集中记录构建、资源、模型、配方、属性和进度的验证结果，供发布前复核。
> 功能与物品说明见 [content.md](content.md)；美术 brief 见 [art_prompts 索引](art_prompts/README.md)；
> 法杖代码驱动方案见 [irons_staff_models/code_driven_staff_models.md](irons_staff_models/code_driven_staff_models.md)。
>
> **1.0.0 命名迁移**：mod id / 资源命名空间从 `irons_spells_patch` 改为
> `irons_spells_addenda`，显示名改为「铁魔法：补遗 / Iron's Spells: Addenda」。
> 旧存档/旧命令中的 `irons_spells_patch:*` 不再有效；0.4.x 的历史构建记录保留旧命名空间。

## 当前构建（2027-01-01，1.2.0-beta-2 兼容性预览版）

| 项目 | 值 |
| --- | --- |
| 构建产物 | `build/libs/irons_spells_addenda-1.21.1-1.2.0-beta-2.jar` |
| 大小 | 345,952 字节 |
| SHA-256 | `583dab0c20a1795a25978f72dd9f9257ed678b7c848e7f2dc2cb513a8fb8dad2` |
| JAR 条目 | 331（94 个 class，未打包 `CauldronServerCheck` 与 `CompatMatrixCheck`） |
| 构建与实测 | JDK 21.0.13.1、Gradle 9.2.1、Minecraft 1.21.1、NeoForge 21.1.265、Iron's Spells 1.21.1-4.0.1 + Skillcasting 1.21.1-1.0.1、Iron's Lib 1.21.1-2.5.1 |

`build --offline` 成功。`validate_assets.py --jar` 全部通过（1187 条 `[ok]`），包括两件方块物品、
本体炼金锅消耗量、朝向与模型引用、掉落、语言参数、25 个进度、菜单注册、JEI 信息与版本元数据。
末影权杖、三把 AI 杖和魔网杖胚的专项校验也全部通过。

### Iron's Spells 4.x 与 3.x 兼容性

2027-01-01：`libs/` 已更新为 Iron's Spells `1.21.1-4.0.1`、Skillcasting `1.21.1-1.0.1`、
Iron's Lib `1.21.1-2.5.1` 与 GeckoLib 4.9.3，旧版 3.16.5 及其旧前置只保存在 `.work/` 下的隔离测试目录中，
不再进入编译类路径。`src/main/java/com/ironpatch/ironsspells/compat/` 负责单 JAR 的双版本运行：
`ModernBridge` 直接调用 4.x / Skillcasting，`IronCompat` 的嵌套 legacy 类只通过反射访问 3.x API，
因此 3.x 运行时不会加载任何 4.x 专属类。

- **4.0.1 + Skillcasting**：隔离测试服加载 Iron's Spells 4.0.1、Skillcasting 1.0.1、Iron's Lib 2.5.1、
  GeckoLib 4.9.3、PlayerAnimator 2.0.4 与 Curios 9.5.1，`Loaded 1553 recipes`、`Loaded 1606 advancements`；
  炼金锅行为检查输出 **`CAULDRON PASS: 291 checks`**，兼容矩阵输出 **`COMPAT PASS: 124 checks`**。
- **3.16.5**：隔离测试服加载 Iron's Spells 3.16.5、Iron's Lib 2.3.0、GeckoLib 4.7.5.1、PlayerAnimator 2.0.1 与 Curios，**不安装 Skillcasting**；
  启动日志确认走到 `3.x (legacy spell containers)` 分支，兼容矩阵同样输出 **`COMPAT PASS: 124 checks`**。
- [跨版本兼容矩阵](../tools/validation/CompatMatrixCheck.java) 覆盖：五档墨水瓶/流体识别与叠复概率；九顶皇冠在物品原型上就带有单格、需装备、进入法术轮盘的法术容器；
  八把法杖的攻击力/攻速与全部学派属性（4.x 的冷却缩减与施法时间缩减必须解析到 `skillcasting:*` 属性 ID）；
  雷霆卷册按版本切换的 +10% 雷霆法术强度 / +25% Spell Projectile Speed 属性与 +200 最大法力值；
  卷轴首个法术品质；铜壳书卷觉醒到雷霆卷册的法术、等级与锁定继承；神圣打击 +1 等级事件；
  `SpellDamageSource` 法术 ID 识别；以及亲和提示文本。两个版本各 124 项全部通过。
- 运行命令与依赖选择见 [libs/README.md](../libs/README.md) 和 [compat-matrix.init.gradle](../tools/validation/compat-matrix.init.gradle)。
  旧版测试目录通过 `--project-prop legacyLibsDir=.work/legacy/libs` 指定，不与 `libs/` 混用。

### 炼金锅与红石接口

2027-01-01 将版本号更新为 `1.2.0-beta-2` 后复跑隔离测试服。[隔离测试服](../tools/validation/cauldron.init.gradle) 从 `libs/` 加载依赖，使用独立世界与配置，
没有使用 `run/mods/` 中的旧版本体。服务端从开发源集启动，加载 1553 个配方和 1606 个进度。
  [服务器检查](../tools/validation/CauldronServerCheck.java) 在无人登录的隔离服上先触发本体法术配置同步，
 输出 **`CAULDRON PASS: 291 checks`** 后自动关闭。
离线启动时有 Mojang 公钥和 Iron's Lib 联网失败日志，不涉及配方或进度解析。

- 实际调用原版漏斗推送和抽取逻辑，验证只出成品、不抽输入和空瓶；检查六面标准能力、模拟注入、禁止抽液。
- 验证九格输入、跨格合计与扣料、切模式后的 Shift 快移、逐槽水桶归属，以及旧两格存档的空瓶和成品槽迁移。
- 混放不同档墨水与多种材料时，只推进一种可用配方。跳过用量不足、无法到达目标或产物装不下的配方；
  中途抽走材料换配方后重新计时。输出罐中 750 mB 中间墨水可与瓶装或管道补入的同档 250 mB 合并回流。
- 走 `BlockItem.place` 验证接口只能水平贴附、朝向正确，不能被物品组件改向。多接口控制仅影响所附主机，
  通电冻结独立进度但继续装瓶，断电续作；主机拆除时接口解体。
- 验证取消目标、保留中间品、切换目标后不消耗旧成品、持续供料时回流、重复加工、存档读写和拆放保液。
  两个 4000 mB 储罐在并行上限 4 和 1 下均完成普通到传说的炼制；按阶段补入材料，共消耗
  64000 mB 普通墨水、64 铜锭、16 铁锭、4 金锭和 1 紫水晶碎片。
- 预放各档材料并选「传说」，在并行上限 4 和 1 下，64 瓶普通墨水经过 1000 mB 稀有墨水炼出
  250 mB 史诗墨水，32 瓶卓越墨水经过 2000 mB 稀有墨水炼出 500 mB 史诗墨水。两组均在稀有阶段
  存读档，之后按原品质补料直至装出 1 瓶传说墨水，未提前装瓶或扣紫水晶碎片。
  另验证整组加工中取走预留墨水瓶、跨格补回、存读档恢复进度，以及管道间歇补入 16 罐普通墨水。
- 验证水瓶、水桶、排水、跨模式保留余水、卷轴首个法术稀有度和本体成功率为 0、1 时的实际消耗。
  验证清罐缺空瓶或成品槽不足时不扣墨，完整装瓶后只丢弃零头。
- 在并行上限 1～4 下验证卷轴清洗，覆盖同格堆叠、第五张排队、错峰加入、暂停与存读档、替换卷轴和旧单路存档续洗。
  成功率设为 50% 时用固定随机序列核对四张卷轴各判定一次，只有成功的卷轴扣水并产墨。
  验证混合品质分档装瓶、缺水、满罐、成品槽各剩一个空位和完工前取走空瓶，装不下的卷轴不消耗。
- 替换服务端配方后，750 mB 普通墨水和 1 个绿宝石可炼出 325 mB 稀有墨水，装一瓶后保留 75 mB。
  多输出、副产物和特殊容器被拒绝；恢复原配方后再次识别铜锭。

### 模型与待验收项

可编辑的 [主机](../src/main/resources/assets/irons_spells_addenda/models/block/thunder_cauldron.json)
与 [接口](../src/main/resources/assets/irons_spells_addenda/models/block/redstone_interface.json)
为静态 Java 方块模型，物品继承方块模型。Blockbench 5.2.2 中检查了多角度与物品栏显示，
并调整了接口第一人称双手的高度。`java-legacy` 结构预检无错误、无警告，父模型与原版材质均已在本地解析。

| 模型 | 编辑体块 | 单状态导出元素 / 声明面 | 原版材质（均 16×16、单帧、不透明） |
| --- | ---: | ---: | ---: |
| 雷霆炼金锅 | 13 | 13 / 54 | 5 张，1280 像素 |
| 红石机器接口 | 3 | 3 / 16 | 3 张，768 像素 |

两件共用磨制黑石材质，不包含自定义动画或额外的原版贴图副本。预览批次与游戏 FPS 未测量。
**未启动 Minecraft 客户端**，实际手持和放置、GUI 与 JEI 显示、多人同步和第三方管道互操作仍需游戏内确认。
 名称、配方、进度细节和美术音效暂定；本构建为 `1.2.0-beta-2` 测试预览版，
 用于功能测试与反馈收集，正式 1.2.0 发布前仍需继续验收。

## 历史构建（2026-12-29，1.2.0-beta-1 测试预览版）

| 项目 | 值 |
| --- | --- |
| 构建产物 | `build/libs/irons_spells_addenda-1.21.1-1.2.0-beta-1.jar` |
| 大小 | 331,624 字节 |
| SHA-256 | `45953951050b425869a08f7975ebf749d2faf91d67f94f821fb5462941de9b39` |
| JAR 条目 | 323（87 个 class） |
| 构建环境 | JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265、Iron's Spells 1.21.1-3.16.5 |

该版本只针对 Iron's 3.16.5 编译，`validate_assets.py --jar` 的 1175 条 `[ok]` 全部通过，
隔离服务端 `Loaded 1551 recipes`、`Loaded 1603 advancements`、`CAULDRON PASS: 291 checks`。
构建产物仍保留在本地 `build/libs/`，但不代表当前 4.x 兼容性；当前结果见上方。

## 历史构建（2026-12-25，1.1.1-hotfix，MITNC-1.1 重新打包）

| 项目 | 值 |
| --- | --- |
| 构建产物 | `build/libs/irons_spells_addenda-1.21.1-1.1.1-hotfix.jar` |
| 大小 | 270,163 字节 |
| SHA-256 | `e0d5d108f88ffee8a65bb0eb7f17d8b5ca7fb4c90cd5a9fdee7770b5d243c18a` |
| JAR 条目 | 287（71 个 class） |
| 构建环境 | JDK 21.0.13.1、Gradle 9.2.1、NeoForge 21.1.265 |
| 目标环境 | Minecraft 1.21.1、NeoForge 21.1.266、Iron's Spells 1.21.1-3.16.3 |

> 2026-12-24 的 1.1.1-hotfix：在 1.1.1 基础上把苍雷之冠改为常态 +10% 移动速度与 +10% 攻击速度，
> 雷雨天两项加成均提升至 +20%，并移除原先的全部伤害加成；1.1.1 的成就树、绯红金属锭、
> 九顶皇冠、虚空回响与可选 JEI 信息页等其余内容不变。源代码许可证为 MITNC-1.1（`LicenseRef-MITNC-1.1`），
> 构建的 jar 内附带 `LICENSE` 与 `LICENSE-ASSETS`。
> 构建用 `libs/` 的 Iron 3.16.5 编译，开发服务端运行 `run/mods/` 的 3.16.3。
> 开发服务端 `Loaded 1549 recipes`、`Loaded 1508 advancements`，`tools/smoke_test_server.py`
> 89 项全部通过；`validate_assets.py --jar ...` 1113 项全部通过。详见下方「1.1.1-hotfix」小节。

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

当前构建还包含 1.1.0 的**皇冠线九顶头饰**：闪耀金冠（`gleaming_gold_crown`）与
余烬之冠（`ember_crown`）、寒霜之冠（`frost_crown`）、精灵花冠（`sylvan_crown`）、
苍雷之冠（`thunder_crown`）、神圣金冠（`holy_gold_crown`）、唤魔者之冠（`evoker_crown`）、
守望者之冠（`watcher_crown`）与堕天使之冠（`fallen_angel_crown`）。
九顶都是 Curios `head` 头饰、0 护甲、+150 最大法力值 / +25% 法力值恢复 / 1 个法术槽位；
八顶学派皇冠另有 +10% 对应学派法术强度。余烬/寒霜/精灵的免疫对齐本体戒指；
苍雷之冠常态下提供 +10% 移速与 +10% 攻速，雷雨天两项均提升至 +20%；神圣金冠提供 +75 村民声望；
唤魔者之冠提供 +1 时运与 +1 抢夺；守望者之冠提供 +10% 末影法术强度、漂浮免疫与 60 秒冷却的虚空保护；
堕天使之冠把造成伤害的 15% 回复为生命值；1.1.1 起可用绯红金属锭在锻造台合成。
每顶都有 16×16 图标、96×96 头饰贴图与两层开口冠带模型，
共用的 96×96 UV 布局来自黯淡皇冠头盔贴图；八条学派配方全部可用（1.1.1 补齐堕天使之冠）。

当前构建还实装 1.1.0 的**虚空回响**（`void_echo`）：紫水晶碎片越过世界底部并继续下落
约 10 格后转化为等量的虚空回响，无重力向上漂浮，带有候选 E 的 16×16 中空紫晶回声环图标与
`item/generated` 模型；获取逻辑见下方「虚空回响」小节。1.1.1 的「虚空涟漪」成就在获取时解锁。

当前构建新增 1.1.1 的**成就树「铁魔法：补遗」**：默认解锁的根节点下接两条支线——
折戟沉沙铁未销 → 自将磨洗认前朝（获取黯淡皇冠 → 获取闪耀金冠）→ 余烬长燃（获取余烬之冠），
自将磨洗认前朝还下接其余七顶学派皇冠的占位成就（成就名暂用物品名，描述为「（暂时还没有想好）」/
`Coming soon...`），以及虚空涟漪（获取虚空回响）；
同时新增**绯红金属锭**（`crimson_metal_ingot`，与神圣金锭同位的工作台配方，把金锭换为铁锭、
神圣珍珠换为猩红精华瓶），并补齐堕天使之冠配方（猩红符文 + 闪耀金冠 + 绯红金属锭）。
神圣金锭图标换为候选 A「Faceted Holy Light」：浅圣金/象牙顶部配紫水晶到奥术蓝的长倒角珠光。

## 静态与资源验证（1.1.1-hotfix 历史记录）

```powershell
python -B tools/validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar
python -B tools/validate_ender_scepter.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar
python -B tools/validate_deepseek_staff.py
python -B tools/validate_gpt_staff.py
python -B tools/validate_gemini_staff.py
python -B tools/validate_weave_staff_blank.py
```

以上命令在当前构建上执行，**全部通过**。Iron's Spells 3.16.5 把原版法杖的
`display.ground` 改为 `rotation: [0, 0, -45]` 的斜放预设，并按模型调整 translation
（`ice_staff` 为 `[1, 6.25, 0]`）。本次已把 Holy Cross、Ender Scepter、evocation_staff、
wreath_staff（Sakura 继承）、deepseek_staff、gpt_staff、gemini_staff 的 `ground`
统一对齐到这一新值；`docs/irons_staff_models/` 的 3.16.3 快照仍只作为其它 display
上下文的参考，三个 AI 杖校验器已对 ground 覆盖为 3.16.5 的期望值。

- `validate_assets.py`：JSON / 模型链 / 模板 UV / 贴图尺寸 / 语言键 / 标签 / 配方 / 进度 /
  Curios 数据 / 客户端注册 / 九顶皇冠专项 / 戒指式免疫钩子 / 属性与 mixin / 虚空回响 /
  绯红金属锭与成就树 / 苍雷之冠数值 / 神圣金锭候选 A / JAR 内容检查共 1113 项：**1113 项全部通过**；
  其中 1.1.1-hotfix 校验了苍雷之冠的 +10% / +20% 移速与攻速常量、急迫同款的
  `ATTACK_SPEED` + `ADD_MULTIPLIED_TOTAL`、中英文 tooltip、旧 `ThunderCrownHandler` 已移除，
  以及 `1.1.1-hotfix` 版本与 MITNC 许可证文件已随 JAR 打包；JAR 共 287 个条目（71 个 class）；
- `validate_ender_scepter.py`：末影权杖专项检查全部通过，包括：
  - `ender_scepter.json` 是 `builtin/entity` 外壳，没有自带几何/贴图；
  - `ender_scepter_body.json` 有 44 个元素、坐标落在 `[-16, 32]`、合法旋转、六面 UV，
    总长约 40.41 模型单位、握把约 1.52 单位；
  - body 使用 32×32 `ender_scepter.png`，浮空眼使用 16×16 `ender_scepter_eye.png`；
  - 外壳手部/地面/固定视角与 3.16.5 `ice_staff` 一致（ground 为 `[0, 0, -45]` / `[1, 6.25, 0]`），
    GUI 缩放 0.72，轮廓长度接近其他法杖图标；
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

## 1.1.1-hotfix：苍雷之冠移速与攻速调整

> 2026-12-24 首次发布时的记录。2026-12-25 源代码许可证升级为 MITNC-1.1 后以同一版本号重新打包，
> 当前构建的大小与 SHA-256 见顶部「当前构建」。

| 检查项 | 结果 |
| --- | --- |
| 效果 | 常态移动速度 +10%、攻击速度 +10%；`level.isThundering()` 时两项均切换为 +20%。1.1.1 的全部伤害加成已移除；配方、+10% 雷霆法术强度与其他属性不变。 |
| 实现 | `ThunderCrownItem`：`MOVEMENT_SPEED_BONUS = 0.10D`、`THUNDER_MOVEMENT_SPEED_BONUS = 0.20D`、`ATTACK_SPEED_BONUS = 0.10D`、`THUNDER_ATTACK_SPEED_BONUS = 0.20D`。`curioTick` 在 `head` 槽维持两条临时属性修饰符：移速用 `Attributes.MOVEMENT_SPEED` + `ADD_MULTIPLIED_BASE`，攻速用与急迫效果相同的 `Attributes.ATTACK_SPEED` + `ADD_MULTIPLIED_TOTAL`（+10% / +20% 对应急迫 I / II 的攻速加成）；天气变化时移除旧值并按新值重加，离开头饰槽或卸下时移除。`ThunderCrownHandler` 及 `LivingDamageEvent.Pre` 注册已删除，JAR 内不再包含该类。 |
| 中英文 tooltip | zh_cn：`佩戴后，移动速度 +10%，攻击速度 +10%；雷雨天时这两项加成均提升至 +20%。`；en_us：`Grants +10% movement speed and +10% attack speed. During thunderstorms, both bonuses rise to +20%.` |
| 静态校验 | `validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`：**1113 项全部通过**，含上述 4 个常量、天气切换、急迫同款属性与运算、中英文文案、旧处理器移除和 JAR 的版本/许可证检查；JAR 287 个条目（71 个 class） |
| 构建 | `build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`：269,007 字节，SHA-256 `3c315d8d852b7404c3b8574bd1fdcd0a339f58a7cc16d075ea001c5b13ad1b6b` |
| 开发服务端 | `runServer` 启动成功，`Loaded 1549 recipes`、`Loaded 1508 advancements`；`smoke_test_server.py` **89 项全部通过**；日志无配方或进度解析错误 |
| 其他专项校验 | `validate_ender_scepter.py --jar ...`、`validate_deepseek_staff.py`、`validate_gpt_staff.py`、`validate_gemini_staff.py`、`validate_weave_staff_blank.py` 全部通过 |

**未验证 / 待确认**

- 苍雷之冠的 +10% / +20% 移速与攻速、晴天与雷雨切换、离开头饰槽和卸下后的属性清理
  已通过编译、静态校验与开发服务端加载，尚未由真实玩家在客户端属性面板中实测。

## 1.1.1：成就树、绯红金属锭与相关调整

> 以下为 1.1.1 发布时的验证记录；其中苍雷之冠的 +20% / +40% 移速与全部伤害加成已于 1.1.1-hotfix 调整并移除。

| 检查项 | 结果 |
| --- | --- |
| 成就树 | 新增 `addenda_root`、`tarnished_crown`、`gleaming_gold_crown`、`ember_crown`、`frost_crown`、`sylvan_crown`、`thunder_crown`、`holy_gold_crown`、`evoker_crown`、`watcher_crown`、`fallen_angel_crown`、`void_echo` 十二个进度 JSON，进度文件共 24 个；根节点无 `parent`、`minecraft:tick` 无条件默认解锁，使用书架背景（`minecraft:textures/block/bookshelf.png`）与书与笔图标 |
| 层级与条件 | `tarnished_crown` 的 parent 为 `addenda_root`，`minecraft:inventory_changed` 检查 `irons_spellbooks:tarnished_helmet`；`gleaming_gold_crown` 的 parent 为 `tarnished_crown`，检查 `irons_spells_addenda:gleaming_gold_crown`；`ember_crown` 以及七顶学派皇冠（`frost_crown`、`sylvan_crown`、`thunder_crown`、`holy_gold_crown`、`evoker_crown`、`watcher_crown`、`fallen_angel_crown`）的 parent 均为 `gleaming_gold_crown`，各自检查对应皇冠物品；`void_echo` 的 parent 为 `addenda_root`，检查 `irons_spells_addenda:void_echo`；十一个物品成就都是单一 criterion 的 `conditions.items` 判定 |
| 文案与展示 | zh_cn 标题为 铁魔法：补遗 / 折戟沉沙铁未销 / 自将磨洗认前朝 / 余烬长燃 / 寒霜之冠 / 精灵花冠 / 苍雷之冠 / 神圣金冠 / 唤魔者之冠 / 守望者之冠 / 堕天使之冠 / 虚空涟漪，描述按任务原文（七顶占位成就统一为「（暂时还没有想好）」）；en_us 对应 Iron's Spells: Addenda / Broken Halberd, Iron Unrusted / Washed and Polished, a Relic of a Bygone Age / Embers Ever Burning / Frost Crown / Sylvan Crown / Thunder Crown / Holy Gold Crown / Evoker Crown / Watcher Crown / Fallen Angel Crown / Ripple in the Void，七条占位描述为 `Coming soon...`；框架为 task / task / goal / goal / 七个 goal / task，十二者 `hidden: false`、`show_toast: true`、`announce_to_chat: true`；`validate_assets.py` 精确比对中英文标题与描述及翻译键 |
| 绯红金属锭 | `crimson_metal_ingot` / Crimson Metal Ingot / 绯红金属锭；`UNCOMMON`、堆叠 64；在 `ModItems` 注册为普通 `Item`，主创造页与 Iron's materials 页可见；无 Curios / 护甲 / 法术槽 |
| 绯红金属锭配方 | `minecraft:crafting_shaped`，`["AIA", "IBI", "AIA"]`：A 奥术源质（四角）、I 铁锭（四边）、B 猩红精华瓶（中心）；产物 1 个；与神圣金锭的 `["AGA", "GPG", "AGA"]` 同位置 |
| 堕天使之冠配方 | 新增 `fallen_angel_crown.json`：`minecraft:smithing_transform`，`irons_spellbooks:blood_rune`（模板）+ `irons_spells_addenda:gleaming_gold_crown`（基底）+ `irons_spells_addenda:crimson_metal_ingot`（添加）→ `irons_spells_addenda:fallen_angel_crown`；九顶皇冠的锻造配方现在全部存在并有断言 |
| 图标与美术 | 16×16 硬边图标，8 种不透明色 + 透明背景；实装为**候选 B**（`docs/art/crimson_metal_ingot_candidates/crimson_metal_ingot_candidate_b.png`，与贴图逐像素一致）：沿用神圣金锭的锭形，暗绯红金属主体（`#7E1F3F`）+ 酒红/黑紫阴影（`#50122A` / `#55142D` / `#271222`）+ 玫瑰高光（`#AA3858` / `#D8869D`）+ 奥术洋红/紫反应带（`#C44FA3` ×13 / `#6B3A73` ×1）；`item/generated` 模型、256×256 预览与可重复生成器 `tools/generate_crimson_metal_ingot_assets.py`；美术 brief `docs/art_prompts/crimson_metal_ingot.md` 含中英文提示词、negative prompt 与落地流程 |
| 神圣金锭图标 | 1.1.1 采用**候选 A「Faceted Holy Light」**（`docs/art/holy_gold_ingot_candidates/holy_gold_ingot_candidate_a.png`，与贴图逐像素一致；256×256 预览也与候选 A 预览一致）：浅圣金/象牙顶部（`#FFE594` / `#FFFBEC` / `#EEBE53`）、深棕描边（`#412507`），长倒角从紫水晶/淡紫（`#D49FEA` / `#C9BBF7`）经长春花蓝（`#A7B2F3` / `#8FA9EF`）过渡到奥术蓝（`#579BE2` / `#6DB9EB`）；96 种不透明色 + 透明背景。`tools/generate_material_assets.py` 导入候选生成器的 `make_faceted_holy_light()` 复现贴图；`tools/generate_holy_gold_ingot_candidates.py` 同时保留候选 A/B。名称、配方、数值与黄金十字架图标未改；美术 brief `docs/art_prompts/holy_gold_ingot.md` 已重写 |
| 苍雷之冠数值 | `ThunderCrownItem`：`MOVEMENT_SPEED_BONUS = 0.20D`、`THUNDER_MOVEMENT_SPEED_BONUS = 0.40D`、`ALL_DAMAGE_BONUS = 0.20D`、`THUNDER_ALL_DAMAGE_BONUS = 0.40D`；`curioTick` 在 `head` 槽始终维持临时移速修饰符，天气变化时移除旧修饰符并按新值重加，离槽/卸下时移除；`ThunderCrownHandler` 在 `LivingDamageEvent.Pre` 中按天气选择 +20% / +40%，不再整段跳过非雷雨天气。配方（闪电符文 + 闪耀金冠 + 充能核心）与其余属性未改；中英文 tooltip 已更新 |
| 静态校验 | `validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1.jar` **1112 项全部通过**（1.1.0 为 950 项，本次 +162，其中新增候选 B 像素一致性、苍雷之冠数值/文案、余烬长燃与七顶学派皇冠占位节点、神圣金锭候选 A 像素与 96 色板检查）；JAR 286 个条目、72 个 class |
| 构建 | `build/libs/irons_spells_addenda-1.21.1-1.1.1.jar`：266,389 字节，SHA-256 `99f6829423a696756a03c1c905f66fb522fcc5b40d046ee85d303a56d42510b4` |
| 开发服务端 | `runServer` 启动成功，`Loaded 1549 recipes`（1.1.0 的 1547 + 绯红金属锭 1 + 堕天使之冠 1）、`Loaded 1508 advancements`（1.1.0 的 1496 + 12）；`tools/smoke_test_server.py` **89 项全部通过**（含绯红金属锭召唤/显示名/非法术容器 3 项）；日志中没有配方、进度或数据包解析错误 |
| 其他专项校验 | `validate_ender_scepter.py --jar ...`、`validate_deepseek_staff.py`、`validate_gpt_staff.py`、`validate_gemini_staff.py`、`validate_weave_staff_blank.py` 全部通过 |

**未验证 / 待确认**

- 十二条新成就尚未在客户端成就界面实际打开：根节点自动解锁与 toast、两条支线的树形排布、
  图标显示与长标题换行只经过数据包加载（`Loaded 1508 advancements`）与静态校验。
- 绯红金属锭与堕天使之冠的合成只做了静态校验与服务端加载，未由真实玩家在工作台 / 锻造台操作。
- 绯红金属锭初版图标（候选 B）只做过离线预览与像素校色，未在客户端物品栏 / 创造页目视确认。
- 神圣金锭新图标（候选 A）只做过离线预览与像素/色板校验，未在客户端物品栏 / 创造页目视确认。
- 苍雷之冠的常态 +20% / 雷雨天 +40% 移速与伤害由 `validate_assets.py` 做源码常量与文案校验并随包编译，
  尚未由真实玩家在晴天转雷雨、卸下皇冠等场景中实测数值（该数值已被 1.1.1-hotfix 取代）。

## 1.1.0：黯淡皇冠锻造升级（九顶皇冠，1.1.0 发布时记录）

| 检查项 | 结果 |
| --- | --- |
| 物品 | 闪耀金冠、余烬之冠、寒霜之冠、精灵花冠、苍雷之冠、神圣金冠、唤魔者之冠、守望者之冠、堕天使之冠九件；均 `RARE`、堆叠 1；`GleamingGoldCrownItem`、`SchoolCrownItem` 及子类 `ThunderCrownItem` / `HolyGoldCrownItem` / `EvokerCrownItem` / `WatcherCrownItem` / `FallenAngelCrownItem` 实现 `ICurioItem` 与 `IPresetSpellContainer`，不实现 `Equipable`、不继承 `ArmorItem` |
| 佩戴音效 | `GleamingGoldCrownItem.getEquipSound` 返回 `SoundEvents.ARMOR_EQUIP_DIAMOND` 的 `ICurio.SoundInfo`（音量/音高 1.0）；同时覆写 Curios 放入槽位实际调用的 `onEquipFromUse`，播放 `getEquipSound` 返回的音效（Curios 的默认实现会绕过物品的 `getEquipSound`）；九顶皇冠及所有子类继承该实现；`validate_assets.py` 检查基类字节码包含两个方法、`SoundInfo` 与音效常量 |
| 属性 | 九顶共享 Curios `head` +150 最大法力值（`ADD_VALUE`）、+25% 法力值恢复（`ADD_MULTIPLIED_BASE`）；八顶学派皇冠另加 +10% 对应学派法术强度（`ADD_MULTIPLIED_BASE`）；神圣金冠再加 `irons_spells_addenda:villager_reputation` +75；没有攻击伤害惩罚 |
| 法术槽 | 九顶都用 `ISpellContainer.create(1, true, true)`；RCON 召唤得到的物品均带 `maxSpells: 1` 的 `spell_container` |
| Curios | `data/curios/tags/item/head.json` 包含九顶皇冠；客户端注册九套 `CrownCurioRenderer` 与 96×96 贴图 |
| 配方 | 1.1.0 时有八条 `minecraft:smithing_transform`：黯淡皇冠 → 闪耀金冠；闪耀金冠 → 余烬（炽焰符文 / 灰烬源质）、寒霜（冰霜符文 / 永冻碎片）、精灵花冠（自然符文 / 魔法花环）、苍雷（雷霆符文 / 充能核心）、神圣金冠（神圣符文 / 神圣金锭）、唤魔者之冠（唤魔符文 / 高位法印）、守望者之冠（末影符文 / 虚空回响）。堕天使之冠的配方已在 1.1.1 补齐（猩红符文 / 闪耀金冠 / 绯红金属锭） |
| 火焰 / 冰冻 / 中毒免疫 | 对齐铁魔法本体戒指：余烬之冠同焰护之戒，`CrownImmunityHandler` 在 `LivingIncomingDamageEvent` 中取消 `#minecraft:is_fire` 并灭火；寒霜之冠同冰护之戒，`curioTick` 每 tick 清零冻结值并允许细雪行走；精灵花冠同毒护之戒，`curioTick` 每 tick 移除中毒效果；仅 Curios `head` 槽位生效，不再使用自建 damage type 标签 |
| 苍雷之冠 | 1.1.0 时 `curioTick` 仅在 `head` 槽且 `level.isThundering()` 时添加 +10% 临时移动速度修饰符；`ThunderCrownHandler` 在 `LivingDamageEvent.Pre` 中把雷雨天该次最终伤害乘以 1.10。**1.1.1 时改为常态 +20%、雷雨天 +40%（移速与全部伤害均是）；1.1.1-hotfix 已改为移速与攻速 +10% / +20%，并移除全部伤害加成** |
| 神圣金冠 | `ModAttributes` 注册可同步玩家属性 `irons_spells_addenda:villager_reputation`；Curios `head` 槽以 `ADD_VALUE` 提供 +75；`VillagerReputationMixin` 在 `Villager#updateSpecialPrices` 中把属性值加入交易声望；`neoforge.mods.toml` 注册 `irons_spells_addenda.mixins.json` |
| 唤魔者之冠 | `EvokerCrownItem` 覆写 Curios 的 `getFortuneLevel` / `getLootingLevel`，`head` 槽各返回 1；Curios 的时运/抢夺 mixin 将两者计入对应附魔等级 |
| 守望者之冠 | `WatcherCrownItem.curioTick` 移除已生效的漂浮；`WatcherCrownHandler` 用 `PlayerTickEvent.Post` 记录最后安全地面、在低于 `minBuildHeight` 时传送并给皇冠加 60 秒冷却；`MobEffectEvent.Applicable` 拒绝新漂浮；创造/旁观模式不触发，救回带 `CHORUS_FRUIT_TELEPORT` 与 `REVERSE_PORTAL` 表现，救回消息有中英文翻译 |
| 堕天使之冠 | `FallenAngelCrownItem` 提供 +10% 猩红法术强度并持有 `LIFESTEAL_FRACTION = 0.15F`；`FallenAngelCrownHandler` 在 `LivingDamageEvent.Post` 中用最终实际伤害为来源佩戴者回复 15% 生命，跳过自伤、受最大生命值限制。`validate_assets.py` 检查注册、`BLOOD_SPELL_POWER`、`LivingDamageEvent$Post`、`getNewDamage` 与 `heal`，并确认**没有**配方文件 |
| 提示 / 语言 | 九顶皇冠均有中英文效果 tooltip；守望者之冠救回消息有中英文翻译；自定义属性 `attribute.name.irons_spells_addenda.villager_reputation` 有中英文名称；学派法术强度与声望由 Curios 属性表显示 |
| 材质/模型 | 九套 16×16 图标与九张 96×96 头饰贴图沿用黯淡皇冠头盔的 8 块 9×9 UV 布局；共用 `CrownHeadModel` 内外两层开口冠带。八顶学派皇冠按各自材质来源配色：余烬/寒霜/精灵/苍雷/唤魔者/守望者/堕天使不保留闪耀金冠的金色主体，神圣金冠使用神圣金锭自身的白金色阶；守望者之冠取末影符文与 E 版虚空回响的深靛紫、紫晶与薄荷青；堕天使之冠取猩红精华 `blood_vial` 的暗红色阶（`#321E21` / `#420000` / `#5B0716` / `#802D4E` / `#8C2538` / `#B74C60` + 派生高光 `#D494A0` / `#DFAEB7`）；静态校验会检查所有学派皇冠的图标/贴图不残留闪耀金冠的原版亮金主体色 |
| 生成器 | `tools/generate_gleaming_gold_crown_assets.py` 一次生成九顶皇冠的图标、头饰贴图、物品模型 JSON 与佩戴预览 |
| 静态校验 | `validate_assets.py --jar ...` 共 950 项检查：950 项全部通过；相较上次新增 4 项，JAR 270 个条目（72 个 class） |
| 开发服务端 | `runServer` 启动成功，`Loaded 1547 recipes`（1.0.0 的 1539 条 + 闪耀金冠 1 条 + 七条学派配方；堕天使之冠没有配方，故数量不变）；`tools/smoke_test_server.py` **86 项全部通过**，包含九顶皇冠显示名/法术槽/`#curios:head` 归属，以及紫水晶碎片落入虚空后转为虚空回响、保留数量、无重力并上升；召唤村民强制加载 `Villager` 类时 `VillagerReputationMixin` 无注入错误 |
| 渲染比例修复 | `CrownCurioRenderer` 在头部枢轴变换后显式按 `1/16` 缩放；`validate_assets.py` 检查 `MODEL_UNIT = 1.0F / 16.0F` 与 `poseStack.scale(...)` 存在 |

> 免疫对齐依据：最初对照 `libs/` 的 Iron's Spells 3.16.4 字节码与开发服务端 `run/mods/` 的
> 3.16.3：FirewardRing 由 `ServerPlayerEvents` 在 `LivingIncomingDamageEvent` 中检查
> `DamageTypeTags.IS_FIRE` 并 `clearFire`；FrostwardRing 在 `curioTick` 中
> `setTicksFrozen(0)` 并覆写 `canWalkOnPowderedSnow`；PoisonwardRing 在 `curioTick` 中
> `removeEffect(MobEffects.POISON)`。本模组的三顶免疫皇冠沿用这些钩子，并额外限定为 Curios `head` 槽位。

**未验证 / 待确认**

- 九顶皇冠的客户端佩戴观感仍未目视验收；修复前曾出现头饰放大 16 倍、悬在头顶上方的问题，
  修复后仍需进游戏确认佩戴高度、与其它头饰的穿插、光照与学派配色；
  离线预览见 [图标示例](preview/gleaming_gold_crown_icon.png)、
  [头饰贴图](preview/gleaming_gold_crown_head_texture.png)、
  [佩戴预览](preview/gleaming_gold_crown_worn.png)；
  其余皇冠对应 `ember_crown_*`、`frost_crown_*`、`sylvan_crown_*`、`thunder_crown_*`、
  `holy_gold_crown_*`、`evoker_crown_*`、`watcher_crown_*`、`fallen_angel_crown_*` 同名预览；
- 九顶皇冠的佩戴音效尚未在本次修正后做客户端听感实测；`onEquipFromUse` 已通过编译、
  字节码检查与服务端加载，需用最新 JAR 验证放入 Curios `head` 槽时的实际声音。
- 八条配方只做了数据包加载与静态字段校验，未在游戏内用真实玩家通过锻造台合成；
  `ItemStack.transmuteCopy` 只复制基底的组件补丁，护甲属性是黯淡皇冠的物品默认属性，
  因此不会复制到后续金冠；附魔、法术槽位与自定义名称的继承仍待合成验收；
- 余烬/寒霜/精灵的免疫、苍雷的移速与全部伤害加成（1.1.1 时常态 +20%、雷雨天 +40%；1.1.1-hotfix 已调整）、神圣金冠的村民声望 +75、
  唤魔者之冠的时运/抢夺钩子目前只通过编译、静态校验与开发服务端加载/无 mixin 注入错误验证，
  未在游戏内用真实玩家逐项测试；神圣金冠的 `VillagerReputationMixin` 实际交易折扣也待实机确认；
- 守望者之冠的虚空保护、最后安全地面/附近地表回退、60 秒冷却、漂浮免疫与救回消息只做了
  编译、静态校验和服务端加载，**尚未用真实玩家实际坠入虚空验证**；
- 堕天使之冠的 15% 吸血只通过编译、静态校验与服务端加载，尚未用真实玩家实际攻击验证；
  该物品按当前决定暂不加配方；九冠成就仍待后续；本次没有新增进度。

## 1.1.0：虚空回响（Void Echo，`void_echo`，1.1.0 发布时记录）

| 检查项 | 结果 |
| --- | --- |
| 物品 | `void_echo` / Void Echo / 虚空回响，`RARE`、堆叠 64、防火；`VoidEchoItem` 是普通 `Item` 子类，无 Curios / 护甲 / 法术槽、无合成配方；主创造页和 Iron's materials 页、中英文名与 tooltip 均通过静态校验 |
| 获取 | `VoidEchoConversionHandler` 注册到 `EntityTickEvent.Post`；仅在服务端检查 `ItemEntity` 中的 `minecraft:amethyst_shard`，条件为 `y < minBuildHeight && y - dy < minBuildHeight - 10`（对应 Create 6.0.10 暗影钢的物品检查），转成等量 `void_echo`，保留 `stack.getCount()` |
| 上浮 | 转化时设置 `NoGravity: 1b`、`deltaMovement = (0, (fallDistance + 3) / 50, 0)`、`setExtendedLifetime()`；`VoidEchoItem.onEntityItemUpdate` 在服务端持续保证无重力；相关方法、字段与常量均通过字节码校验 |
| 声画 | 转化时播放 `AMETHYST_BLOCK_RESONATE` 并生成 `END_ROD` / `REVERSE_PORTAL` 粒子；`VoidEchoItem` 在客户端按低概率生成向上漂的稀疏尾迹。仅通过源码/字节码与服务端运行检查，客户端听感与粒子观感未目测 |
| 图标 / 模型 | `textures/item/void_echo.png` 是候选 E 的 16×16 透明硬边图标，使用 10 种不透明色（深靛紫/紫晶/薰衣草高光 + 蓝灰、薄荷青/深青回声）；生成器重建结果与 [候选 E](art/void_echo_candidates/void_echo_e.png) 像素一致；`models/item/void_echo.json` 为 `minecraft:item/generated` 指向自身图标；预览为 `docs/preview/void_echo_icon.png` |
| 设计文档 | [void_echo.md](art_prompts/void_echo.md) 已更新为候选 E 的来源/视觉概念、10 色板、16×16 构图、中英文提示词、negative prompt 与落地流程 |
| JEI 信息页 | 可选 `AddendaJeiPlugin` 标注 `@JeiPlugin` 并实现 `IModPlugin`；`registerRecipes` 用 `IRecipeRegistration.addItemStackInfo` 给 `new ItemStack(ModItems.VOID_ECHO.get())` 注册 `item.irons_spells_addenda.void_echo.guide`，与 Iron's 原版龙鳞 / 灰烬源质的 JEI guide 同一做法。中英文 guide 已写明获取方式（紫水晶碎片越过世界底部继续下落约 10 格后转化、向上飘回）。`validate_assets.py` 检查类进入 JAR、插件字节码与两条 guide；未安装 JEI 时开发服务端正常启动；安装 JEI 19.25.1.328 后启动成功，冒烟测试 86 项全部通过。 |
| 静态校验 | 当前 `validate_assets.py` 的 950 项检查中，虚空回响图标/模型/调色板、注册与两个创造页入口、中英文名、tooltip、JEI guide、转换/尾迹字节码、类与资源入 JAR 检查均通过；总计见上方静态校验说明 |
| 开发服务端冒烟 | `tools/smoke_test_server.py` 86 项全部通过（其中守望者之冠、堕天使之冠各新增 4 项）；虚空回响 7 项仍通过：`void_echo` 显示名、`amethyst_shard` 在 y=-90 转化、数量 3 保留、`NoGravity: 1b`、向上 Motion。转换测试临时 `forceload add ~ ~` 并已清理 |
| 末地真实掉落 | 在 The End 强制加载 (1000, 1000) 并清空 y=0..200 的测试柱，在 y=200 生成 count=2 的紫水晶碎片：约 7.5s 时仍为 y≈-4.8 的碎片，约 8.5s 已转为 `void_echo`、y≈47.1、count=2，约 17.5s 时上浮回 y≈199.0；测试后已清理掉落物并取消 force load |
| 用例 / 配方状态 | 已作为守望者之冠的锻造添加材料（末影符文 / 闪耀金冠 / 虚空回响 → 守望者之冠）；本次未新增进度 |

**未验证 / 待确认**

- 虚空回响的客户端粒子、音效听感与真实玩家手动抛掷尚未验收；当前由 RCON 在强加载区块中
  生成并检查实体完成转换/上浮验证。
- 尚未在其它可接触虚空的维度逐一测试；转换阈值使用当前维度 `level.getMinBuildHeight()`，
  本次在末地与一个虚空内测试点验证。
- JEI「用途」信息页尚未在游戏客户端实际打开目视（换行/排版待确认）；已核对插件注解、
  注册方法、中英文 guide 文案与 JAR 打包；未安装 JEI 时确认开发服务端正常启动，
  安装 JEI 19.25.1.328 后完成启动与 86 项冒烟测试。

## 1.0.0 重命名与发布构建（历史）

| 项 | 内容 |
| --- | --- |
| 旧显示名 / ID | 铁魔法：补漏 / Iron's Spells: Patch；`irons_spells_patch` |
| 新显示名 / ID | **铁魔法：补遗 / Iron's Spells: Addenda**；**`irons_spells_addenda`** |
| 版本 | `1.0.0` |
| 1.0.0 发布包 | `build/libs/irons_spells_addenda-1.21.1-1.0.0.jar`（当时）；208,536 字节 / 212 条目 / SHA-256 `e7f65f10c93ae6e8d507f9112f09184c1279b0fc81175fbfb1829934d219c413` |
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
| 法术书判定 | 1 个 `inventory_changed` criterion `all_school_books`，`conditions.items` 同时列出 8 个 `school_books/*` 标签 predicate；无 Curios 装备判定 |
| 法杖判定 | 1 个 `inventory_changed` criterion `all_school_staves`，`conditions.items` 同时列出 8 个 `school_staves/*` 标签 predicate；自然法杖标签同时接受花环手杖/落樱手杖 |
| 标签 | `school_books/*` 与 `school_staves/*` 共 16 个，`replace:false` |
| 名称 | 「魔法图书馆 / Magic Library」「万法皆通 / Master of All Magic」；中英文齐全，描述注明物品栏内同时集齐 |
| 语义 | 八件对应物品必须**同时在玩家物品栏内**才满足；只带过几件、留在箱子或装备到 Curios 槽位都不计数；获得后永久保留 |
| 物品映射 | 已按任务书确认（神圣=村庄书、末影=龙皮、火焰=焰金、神圣法杖=神圣十字） |
| 静态校验 | `validate_assets.py` 的 0.4.2 专项 33 项检查全部通过（含无 `curios:equip_curio` 与单 criterion 结构） |
| 设计/验收 | [achievements/0.4.2_eight_school_collections.md](achievements/0.4.2_eight_school_collections.md) |

> 2026-12-18 修订：两条挑战由「曾经拥有 / 曾经装备」改为「物品栏内同时集齐」。
> 每条成就只保留一条含 8 个 predicate 的 `inventory_changed` criterion；依据原版
> `InventoryChangeTrigger.TriggerInstance#matches`，多 predicate 分支会扫描当前整个
> 玩家物品栏，全部匹配才完成。Curios 槽位不在该容器内。
> 同轮复验：开发服务端启动成功，`Loaded 1546 recipes`、`Loaded 1496 advancements`，
> 没有数据包解析错误；`tools/smoke_test_server.py` 71 项全部通过。真实玩家的
> 物品栏触发验收仍待发布前补做（本轮为原版触发器源码核对 + 静态/构建/服务端加载校验）。
>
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
- 完整报告、清理记录与证据见 [staff_acceptance/README.md](art/staff_acceptance/README.md)
  和 [staff_acceptance/evidence/](art/staff_acceptance/evidence/README.md)。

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

- **1.1.0 九顶皇冠未做游戏客户端目视验收**：只做了离线佩戴预览、静态校验和
  开发服务端 RCON 物品检查；放大/悬空修复后的实际佩戴高度与学派配色仍建议进客户端确认。
- **三顶学派皇冠的免疫效果未在游戏内实测**：`CrownImmunityHandler`、`SchoolCrownItem` 的
  `curioTick` / `canWalkOnPowderedSnow` 钩子只验证了编译、JAR 内容和服务端加载，
  仍建议用真实玩家测试火焰/冰冻/中毒来源。
- **苍雷/神圣/唤魔的新效果未在游戏内实测**：常态 / 雷雨天的移速与攻速（1.1.1-hotfix 数值）、`VillagerReputationMixin`
  的村民交易折扣、Curios 时运/抢夺钩子只验证了编译、静态校验、JAR 内容和服务端启动
  （mixin 无注入错误），仍建议用真实玩家验证。
- **守望者之冠的虚空保护未在游戏内实测**：安全点记录、附近地表回退、60 秒冷却、
  漂浮效果拒绝/移除与救回消息只验证了编译、静态校验、JAR 内容和服务端加载，
  仍需真实玩家佩戴后坠入虚空、施加漂浮效果并等待冷却结束验证。
- **堕天使之冠的吸血未在游戏内实测**：`LivingDamageEvent.Post` 的最终伤害读取、
  `FallenAngelCrownItem.LIFESTEAL_FRACTION`（0.15）和 `heal` 路径只验证了编译、
  静态校验、JAR 内容和服务端加载，仍需真实玩家分别用近战与法术伤害确认；配方已在 1.1.1 补齐。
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
$jar = 'build\libs\irons_spells_addenda-1.21.1-1.2.0-beta-2.jar'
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

# Iron's 4.0.1 + Skillcasting 兼容矩阵
.\gradlew.bat --offline --no-daemon --no-configuration-cache -I tools/validation/compat-matrix.init.gradle runServer

# 用本地旧版依赖复测 3.16.5（默认读取 .work/legacy/libs）
.\gradlew.bat --offline --no-daemon --no-configuration-cache -I tools/validation/compat-matrix.init.gradle --project-prop compatSet=legacy runServer
```

1.2.0 炼金锅专项测试使用独立目录 `.work/cauldron-test/`，无需 RCON，仅绑定本机，结束后自动停服。
运行前需已有 `run/eula.txt` 中的许可同意记录，`libs/` 中备齐本体 4.0.1、Skillcasting 和前置，并缓存好构建依赖。
此命令仅用于默认配置的测试世界，不要将正式存档放到该目录中。

```powershell
.\gradlew.bat --offline --no-daemon --no-configuration-cache -I tools/validation/cauldron.init.gradle -x downloadAssets runServer
```

原有物品冒烟测试需要单独的开发服务器和 RCON：把依赖 jar 复制到 `run/mods/`，在 `run/eula.txt` 写入
`eula=true`，在 `run/server.properties` 打开 RCON，然后：

```powershell
.\gradlew.bat runServer --offline
python tools\smoke_test_server.py
```

## 证据与相关文档

- 花环/落樱验收报告：[staff_acceptance/README.md](art/staff_acceptance/README.md)
- 验收证据与测量数据：[staff_acceptance/evidence/](art/staff_acceptance/evidence/README.md)
- Iron's 法杖参考模型：[irons_staff_models/README.md](irons_staff_models/README.md)
- 代码驱动法杖原理：[irons_staff_models/code_driven_staff_models.md](irons_staff_models/code_driven_staff_models.md)
- 美术 brief：[art_prompts 索引](art_prompts/README.md)
- 末影权杖配方/设计记录：[ender_scepter/ender_scepter_recipe_ideas.md](art/ender_scepter/ender_scepter_recipe_ideas.md)
- 唤魔学派配方方案集：[evocation_staff/evocation_staff_recipe_ideas.md](art/evocation_staff/evocation_staff_recipe_ideas.md)
- 无名魔典 / 魔典法杖设计与实现记录：[evocation_staff/grimoire_staff_design.md](art/evocation_staff/grimoire_staff_design.md)
- 0.4.3 AI 杖设计与模型提示词：
  [deepseek](art/ai_chan_staff/deepseek/deepseek_staff_design.md) ·
  [gpt](art/ai_chan_staff/gpt/gpt_staff_design.md) ·
  [gemini](art/ai_chan_staff/gemini/gemini_staff_design.md)
- 0.4.3 中间材料选型：[ai_staff_intermediate_ideas.md](art/ai_chan_staff/ai_staff_intermediate_ideas.md)
- 魔网杖胚美术 brief：[weave_staff_blank.md](art_prompts/weave_staff_blank.md)
