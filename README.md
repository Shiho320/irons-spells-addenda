# 铁魔法：补遗 · Iron's Spells: Addenda

<p align="center">
  <img src="src/main/resources/logo.png" width="96" alt="Iron's Spells: Addenda">
</p>

<p align="center">
  <a href="https://github.com/Shiho320/irons-spells-addenda/releases"><img alt="Release" src="https://img.shields.io/github/v/release/Shiho320/irons-spells-addenda?label=release"></a>
  <img alt="Minecraft" src="https://img.shields.io/badge/Minecraft-1.21.1-62b47a">
  <img alt="NeoForge" src="https://img.shields.io/badge/NeoForge-21.1.x-f16436">
  <a href="LICENSE"><img alt="Code license: MITNC-1.1" src="https://img.shields.io/badge/code%20license-MITNC--1.1-red"></a>
  <a href="LICENSE-ASSETS"><img alt="Assets" src="https://img.shields.io/badge/assets-All%20Rights%20Reserved-lightgrey"></a>
</p>

> **Iron's Spells 'n Spellbooks 的附属模组。** 当前测试预览版 **1.2.0-beta-2** 有 30 件物品（含 2 件方块物品）、25 个进度。
> beta-2 适配 Iron's Spells 'n Spellbooks 4.0.1 与 Skillcasting，同时保留同一 JAR 在 3.16.5 上运行的能力；
> 玩法与 beta-1 相同：雷霆炼金锅与红石机器接口可连续升级墨水、清洗卷轴和自动装瓶。
> 雷霆卷册在 Iron's 4.x 下改为 +25% Spell Projectile Speed，3.x 保留 +10% 雷霆法术强度。
> 名称、合成与外观仍可能调整；最新正式版为 1.1.1-hotfix。
>
> 此前版本补齐神圣、自然、末影、唤魔学派的法杖与书卷，
> 新增两条覆盖八大学派的收藏挑战成就，外加三把无学派的 AI 娘化彩蛋法杖；
> 1.1.0 加入闪耀金冠与八顶学派 Curios 头饰，以及虚空回响材料；
> 1.1.1 新增「铁魔法：补遗」成就树、绯红金属锭，补上堕天使之冠的锻造配方，
> 并把神圣金锭图标换为候选 A「Faceted Holy Light」；
> 1.1.1-hotfix 把苍雷之冠改为常态 +10%、雷雨天 +20% 的移速与攻击速度加成。
>
> *An addon for [Iron's Spells 'n Spellbooks](https://www.curseforge.com/minecraft/mc-mods/irons-spells-n-spellbooks) on Minecraft 1.21.1 / NeoForge.*
> 旧名：铁魔法：补漏 / Iron's Spells: Patch（1.0.0 起改名）。

<p align="center">
  <img src="docs/preview/evocation_staff_model.png" width="30%" alt="魔典法杖">
  <img src="docs/preview/ender_scepter_model.png" width="30%" alt="末影权杖">
  <img src="docs/preview/gemini_staff_model.png" width="30%" alt="双星猫耳杖">
</p>

## 内容一览

| 系列 | 物品 | 一句话 |
| --- | --- | --- |
| 墨水自动化 | `thunder_cauldron` / `redstone_interface` | 1.2.0-beta-2 预览版：双罐炼墨、回收卷轴，五档成品分槽装瓶；侧贴接口收到红石信号时暂停加工 |
| 书卷 | `copper_tome` → `thunder_spell_book` | 铜壳书卷在雷雨天用充能核心觉醒成 10 法术槽的雷霆卷册；4.x 装备加成由 +10% 雷霆法术强度改为 +25% Spell Projectile Speed |
| 神圣 | `holy_gold_ingot` / `golden_cross` → `holy_cross` | 神圣学派重杖，主手时神圣打击等级 +1 |
| 绯红 | `crimson_metal_ingot` → `fallen_angel_crown` | 铁锭 + 奥术源质 + 猩红精华瓶合成绯红金属锭；配合猩红符文把闪耀金冠锻成堕天使之冠（后续也是堕天十字的材料） |
| 自然 | `wreath` / `magic_wreath` | Curios 头饰，魔法花环给 +5% 自然法术强度 |
| 皇冠 | `gleaming_gold_crown` · `ember_crown` · `frost_crown` · `sylvan_crown` · `thunder_crown` · `holy_gold_crown` · `evoker_crown` · `watcher_crown` · `fallen_angel_crown` | 1.1.0：九顶 Curios 头饰；八顶学派皇冠按各自材质来源配色，带 +10% 学派法术强度与专属效果；1.1.1 补齐堕天使之冠配方；1.1.1-hotfix 调整苍雷之冠为常态 +10% / 雷雨天 +20% 移速与攻速 |
| 虚空回响 | `void_echo` | 紫水晶碎片丢入虚空后转化并无重力上浮；E 版图标是中空紫晶回声环，已用于锻造守望者之冠 |
| 自然法杖 | `wreath_staff` / `sakura_wreath_staff` | 锻造台可互转的同一把杖，两个外观 |
| 末影 | `ender_scepter` | 用龙鳞与紫颂花重铸匠师之杖，杖头浮着末影之眼 |
| 唤魔 | `high_seal` · `nameless_grimoire` → `evocation_staff` | 高位法印 + 无名魔典可合成唤魔者魔典；无名魔典也能做成魔典法杖 |
| AI 彩蛋 | `weave_staff_blank` → `deepseek_staff` / `gpt_staff` / `gemini_staff` | 三把无学派彩蛋长杖，共享魔网杖胚基底 |
| 成就 | 25 个进度 | 1.2.0-beta-2 首次获得雷霆炼金锅解锁「胸有成墨」；另有「铁魔法：补遗」成就树的皇冠、虚空回响分支，以及「魔法图书馆」「万法皆通」两条八学派收藏挑战 |

完整配方、属性、掉落与成就条件见 **[docs/content.md](docs/content.md)**。

### 1.2.0-beta-2 预览版：先试一锅墨水

按本体默认配方，选「稀有」，把 **16 瓶普通墨水、4 个铜锭和 1 个铁锭** 放进左侧九格，位置不限。
机器先用铜锭炼出 1000 mB 卓越墨水，回流后自动改用铁锭，再用退回的空瓶装出 1 瓶稀有墨水。
同一时间只运行一个配方，同配方的材料跨格合计，最多并行 4 批。不选目标也能先倒墨。

切到「卷轴清洗」后，同一组九格可放卷轴、水瓶和水桶。默认最多同时清洗 4 张，逐张独立判定，成功才扣水。
两种模式共用 `parallelBatches` 并行上限、独立的空瓶槽和 5 个分档成品槽。
双罐默认各 4000 mB，普通直炼传说需要多次补墨。空瓶槽满后要手动取走空瓶，也可改用流体管道供墨。
详见[机器配方与使用说明](docs/content.md#ink-cauldron)。

## 安装

| 需要 | 版本 |
| --- | --- |
| Minecraft | 1.21.1 |
| NeoForge | 21.1.x（开发：21.1.265；目标：21.1.266） |
| Iron's Spells 'n Spellbooks | **4.x：`1.21.1-4.0.1`；3.x：`1.21.1-3.16.5`**（元数据下限仍为 `1.21.1-3.16.5`，不限制上限） |
| Skillcasting | Iron's Spells 4.x 必需：`1.21.1-1.0.x`（本构建验证 `1.0.1`）；3.x 不需要 |
| Iron's Lib | 4.x：`1.21.1-2.5.1`；3.x：`1.21.1-2.3.0` |
| Curios | 9.0.5+1.21.0 或更新（本构建使用 9.5.1+1.21.1） |
| 其它 | Iron's Spells 自身的前置：GeckoLib、PlayerAnimator（4.x 使用 4.9.3 / 2.0.4+1.21.1；3.x 使用 4.7.5.1 / 2.0.1+1.21.1） |
| JEI（可选） | 19.25.1 或更新；提供虚空回响与雷霆炼金锅信息页 |

1. 从 [Releases](https://github.com/Shiho320/irons-spells-addenda/releases) 下载正式版或 `1.2.0-beta-2` 测试预览版
   （`irons_spells_addenda-1.21.1-1.2.0-beta-2.jar`）；没有现成发布包时，可按[从源码构建](#从源码构建)生成；
2. 把选用的 jar 放进 `mods/`，同一时间只保留一个版本；
3. 客户端与专用服务器使用同一个 jar。

> **跨版本兼容**：`1.2.0-beta-2` 只有一份 JAR。它针对 Iron's Spells `1.21.1-4.0.1` 与 Skillcasting `1.21.1-1.0.1` 编译，
> 启动时检测安装的是 4.x 还是 3.x：4.x 走 Skillcasting 法术容器、`BuildCastContextEvent.Level` 和新的法术伤害源；
> 3.x 走 `ISpellContainer`、`ModifySpellLevelEvent` 和旧伤害源。4.x 使用 Iron's Lib 2.5.1，3.x 使用 2.3.0，3.x 玩家不需要安装 Skillcasting。

> **从 0.x 升级**：1.0.0 把 mod id / 命名空间从 `irons_spells_patch` 改为 `irons_spells_addenda`。
> 旧存档里的 0.x 物品会变成无效物品；请开新世界，或用 1.0.0 的 ID 重新获取。

## 从源码构建

需要 **JDK 21**。Gradle 使用仓库自带的 wrapper（9.2.1），无需单独安装。

编译期需要 Iron's Spells 4.0.1、Skillcasting、Iron's Lib、Curios、GeckoLib、PlayerAnimator 与 JEI 的 jar。项目没有从公共 Maven 拉取这些依赖，
而是直接使用 `libs/` 里的 jar；仓库不包含它们（`libs/*.jar` 已加入 `.gitignore`）。构建前先从整合包实例复制：

```powershell
# 1) 把目标整合包里的依赖 jar 复制到 libs/
powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\你的整合包\mods'

# 2) 构建
.\gradlew.bat build
```

产物：`build/libs/irons_spells_addenda-1.21.1-1.2.0-beta-2.jar`。

- 本地依赖已缓存时可加 `--offline`；首次构建需要联网。
- 如果 Gradle 写不了 `~/.gradle`，把 `GRADLE_USER_HOME` 指到可写目录。
- 开发环境：`.\gradlew.bat runClient` / `.\gradlew.bat runServer`。

JEI 是可选运行时依赖。安装后可查看虚空回响的获取方式与机器的工作模式、回收概率和用水量。
墨水升级配方仍在本体炼金锅分类中。

## 校验

```powershell
python -B tools/validate_assets.py --jar build/libs/irons_spells_addenda-1.21.1-1.2.0-beta-2.jar
python -B tools/validate_ender_scepter.py --jar build/libs/irons_spells_addenda-1.21.1-1.2.0-beta-2.jar
python -B tools/validate_deepseek_staff.py
python -B tools/validate_gpt_staff.py
python -B tools/validate_gemini_staff.py
python -B tools/validate_weave_staff_blank.py

# 4.0.1 + Skillcasting 兼容矩阵（124 项）
.\gradlew.bat -I tools/validation/compat-matrix.init.gradle --offline runServer

# 用本地旧版依赖复测 3.16.5（默认读取 .work/legacy/libs）
.\gradlew.bat -I tools/validation/compat-matrix.init.gradle --offline --project-prop compatSet=legacy runServer
```

资源生成与预览脚本需要 Python 3.10+ 以及 `Pillow`、`numpy`（`pip install -r tools/requirements.txt`），
并且 `libs/` 中要有依赖 jar。验收记录见 [docs/validation.md](docs/validation.md)。

## 项目结构

```text
src/main/java/com/ironpatch/ironsspells/
├── IronsSpellsAddenda.java   # @Mod 入口
├── item/                     # 28 件非方块物品（法杖 / 书 / 材料 / 头饰）
├── cauldron/                 # 炼金锅、红石接口、菜单、墨水配方与服务端配置
├── registry/                 # ModItems / ModMachines / ModCreativeTabs / ModTriggers / ModAttributes
├── event/                    # 觉醒仪式、神圣打击、皇冠免疫、虚空回响转化、讲台交互、进度判定
├── jei/                      # 可选 JEI 信息页插件
├── mixin/                    # 村民声望注入（VillagerReputationMixin）
├── advancement/              # 自定义 criterion
├── compat/                   # Iron's 3.x / 4.x 运行时兼容层（属性、容器、事件、伤害源、附魔/亲和提示）
└── client/                   # 炼金锅界面、法杖 BEWLR、花环与皇冠头饰渲染、讲台书渲染

src/main/resources/
├── assets/irons_spells_addenda/   # 物品模型、贴图、中英文语言
├── data/                          # 配方、进度、标签、战利品修饰符、Curios 槽
└── irons_spells_addenda.mixins.json   # 村民声望 mixin 配置

tools/       # 资源生成器、静态校验器、软件渲染预览
docs/        # 内容明细、设计说明、美术提示词、验收记录
libs/        # 编译期依赖（本地复制，不入库）
```

## 开发说明

- **命名空间**：`irons_spells_addenda`；Java 包 `com.ironpatch.ironsspells`。物品 ID 一旦发布不再改。
- **注册**：物品走 `ModItems`，机器方块、方块物品、方块实体与菜单见 `ModMachines`；
  创造页在 `ModCreativeTabs`（自建页 + Iron's 的 equipment / materials 页）；
  自定义进度触发器走 `ModTriggers`。
- **法杖渲染**：带动态部件的法杖统一用「`builtin/entity` 外壳 + baked body + BEWLR」的混合方案，
  不使用 GeckoLib；属性由 `StaffTier` + `ExtendedSwordItem.createAttributes` 生成。
  原理见 [代码驱动法杖](docs/irons_staff_models/code_driven_staff_models.md)。
- **资源生成**：贴图、模型与预览由 `tools/generate_*.py` 生成到 `src/main/resources/` 和 `docs/preview/`。
  手改 JSON / PNG 之前先看对应生成器。
- **编码**：源码与资源一律 UTF-8（`build.gradle` 已显式设置 `options.encoding = 'UTF-8'`）。
- **不要提交**：`build/`、`run/`、`.work/`、`libs/*.jar`、`docs/art/ai_chan_ref/`、`docs/art/pure_white_witch_ref/`（纯白终局系列未公开内容，防止剧透），以及从 Iron's Spells 提取的模型和贴图。

## 文档

- [内容明细：配方、属性、掉落、成就](docs/content.md)
- [1.2.0 设计决策记录](docs/1.2.0_decisions.md)
- [1.2.0-beta-2 发布说明（中英）](docs/release_notes/1.2.0-beta-2.md)
- [1.2.0-beta-1 发布说明（中英）](docs/release_notes/1.2.0-beta-1.md)
- [1.1.1-hotfix 发布说明（中英）](docs/release_notes/1.1.1-hotfix.md)
- [1.1.1 发布说明（中英）](docs/release_notes/1.1.1.md)
- [更新日志](CHANGELOG.md) · [路线图](docs/roadmap.md)
- [验证与验收记录](docs/validation.md) · [模型验收报告](docs/art/staff_acceptance/README.md)
- [工具与校验脚本](docs/tools.md)
- [设计说明与已知限制](docs/design-notes.md)
- [美术提示词索引](docs/art_prompts/README.md)
- [代码驱动法杖原理](docs/irons_staff_models/code_driven_staff_models.md) ·
  [原版法杖模型参考](docs/irons_staff_models/README.md)
- 设计记录：[成就设计](docs/achievements/0.4.2_eight_school_collections.md) ·
  [末影权杖](docs/art/ender_scepter/ender_scepter_recipe_ideas.md) ·
  [魔典法杖](docs/art/evocation_staff/grimoire_staff_design.md) ·
  [AI 杖中间材料](docs/art/ai_chan_staff/ai_staff_intermediate_ideas.md)
- 三把 AI 娘彩蛋杖设计：[鲸汐法杖](docs/art/ai_chan_staff/deepseek/deepseek_staff_design.md) ·
  [白龙应声杖](docs/art/ai_chan_staff/gpt/gpt_staff_design.md) ·
  [双星猫耳杖](docs/art/ai_chan_staff/gemini/gemini_staff_design.md)

## 状态与已知限制

- **1.2.0-beta-2 测试预览**：主机、接口使用暂定工作台配方，方块外观、界面与音效先用占位方案；
  正式名称、美术、音效、配方和进度细节仍可能调整。beta-2 已打包并通过离线构建、静态校验与隔离服务端测试，
  **尚未启动客户端**，实际手持与放置、GUI 和 JEI 观感、多人同步及第三方管道互操作仍需游戏内确认。
  beta-2 已分别通过 4.0.1 + Skillcasting 与 3.16.5 隔离服务端启动、291 项炼金锅行为检查和两套各 124 项兼容矩阵检查。
  机器不替换本体炼金锅，也不自动处理药剂或血瓶。
- **1.1.1-hotfix 已打包**：苍雷之冠现在常态提供 +10% 移动速度与 +10% 攻击速度，雷雨天两项加成均提升至 +20%；
  原来的全部伤害加成已移除，配方、+10% 雷霆法术强度与其他属性不变。
- **1.1.1 内容**：新增「铁魔法：补遗」成就树（根节点默认解锁，下接折戟沉沙铁未销 →
  自将磨洗认前朝 → 余烬长燃，自将磨洗认前朝还下接其余七顶学派皇冠的占位成就，以及虚空涟漪）与绯红金属锭；堕天使之冠可用猩红符文 + 闪耀金冠 +
  绯红金属锭在锻造台合成；神圣金锭图标换为候选 A「Faceted Holy Light」：浅圣金/象牙顶部配
  紫水晶到奥术蓝的长倒角珠光，只换图标、配方与数值不变。1.1.0 的九顶皇冠与虚空回响材料继续保留；
  绯红金属锭也是后续堕天十字的材料。
- 各版本的静态检查和服务端测试范围见[验收记录](docs/validation.md)，旧版本结果不代表新机器的运行情况。
- 只有中英文两种语言，其它语言回退英文。
- 1.0.0 是 breaking rename（`irons_spells_patch` → `irons_spells_addenda`）。

## 贡献

贡献指南：[简体中文](CONTRIBUTING.md) · [English](CONTRIBUTING.en.md)

Issue 与 PR 都欢迎。提交前请：

1. 运行 `.\gradlew.bat build`；
2. 跑一遍上面的校验脚本；
3. PR 说明改了哪些物品 / 资源，并附截图或离线预览。

问题反馈请到 [Issues](https://github.com/Shiho320/irons-spells-addenda/issues)，并附：模组版本、Iron's Spells 版本、NeoForge 版本、`latest.log` / 崩溃报告。  
请勿提交构建产物、依赖 jar，或从 Iron's Spells 提取的模型与贴图。

## 许可证

- **源码、数据、工具与文档**：[MIT + No Capture License 1.1（MITNC-1.1）](LICENSE)
  （SPDX：`LicenseRef-MITNC-1.1`）——向非 Excluded Party 授予 MIT 式权利，并保留文本与数据挖掘权利；
  Excluded Party 按 [LICENSE](LICENSE) 第 2(a) 条的行为标准定义（如不对称研究限制、不对称 VIP 开放），
  典型例子是 Anthropic。这是源码可用（source-available）许可证，不是 OSI 认证的开源许可证。
- **美术资源（贴图、模型、图标、预览图）**：[All Rights Reserved](LICENSE-ASSETS)

本模组不包含 Iron's Spells 'n Spellbooks 的代码或素材，运行需要自行安装。

三把 AI 娘化彩蛋法杖是致敬性质的原创物品，与相关公司无隶属或背书关系。

## 致谢

- [Iron's Spells 'n Spellbooks](https://www.curseforge.com/minecraft/mc-mods/irons-spells-n-spellbooks) 及其作者：
  API 与美术风格的基准；
- Iron's Lib、GeckoLib、PlayerAnimator、Curios；
- 所有参与试玩与反馈的人。
