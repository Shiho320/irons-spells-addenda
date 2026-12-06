# 铁魔法：补遗 · Iron's Spells: Addenda

<p align="center">
  <img src="src/main/resources/logo.png" width="96" alt="Iron's Spells: Addenda">
</p>

<p align="center">
  <a href="https://github.com/Shiho320/irons-spells-addenda/releases"><img alt="Release" src="https://img.shields.io/github/v/release/<owner>/irons-spells-addenda?label=release"></a>
  <img alt="Minecraft" src="https://img.shields.io/badge/Minecraft-1.21.1-62b47a">
  <img alt="NeoForge" src="https://img.shields.io/badge/NeoForge-21.1.x-f16436">
  <a href="LICENSE"><img alt="Code license" src="https://img.shields.io/badge/code%20license-MIT-blue"></a>
  <a href="LICENSE-ASSETS"><img alt="Assets" src="https://img.shields.io/badge/assets-All%20Rights%20Reserved-lightgrey"></a>
</p>

> **Iron's Spells 'n Spellbooks 的附属模组。** 17 件物品、12 个进度：补齐神圣、自然、末影、唤魔学派的法杖与书卷，
> 新增两条覆盖八大学派的收藏挑战成就，外加三把无学派的 AI 娘化彩蛋法杖。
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
| 书卷 | `copper_tome` → `thunder_spell_book` | 铜壳书卷在雷雨天用充能核心觉醒成 10 法术槽的雷霆卷册 |
| 神圣 | `holy_gold_ingot` / `golden_cross` → `holy_cross` | 神圣学派重杖，主手时神圣打击等级 +1 |
| 自然 | `wreath` / `magic_wreath` | Curios 头饰，魔法花环给 +5% 自然法术强度 |
| 自然法杖 | `wreath_staff` / `sakura_wreath_staff` | 锻造台可互转的同一把杖，两个外观 |
| 末影 | `ender_scepter` | 用龙鳞与紫颂花重铸匠师之杖，杖头浮着末影之眼 |
| 唤魔 | `high_seal` · `nameless_grimoire` → `evocation_staff` | 高位法印 + 无名魔典可合成唤魔者魔典；无名魔典也能做成魔典法杖 |
| AI 彩蛋 | `weave_staff_blank` → `deepseek_staff` / `gpt_staff` / `gemini_staff` | 三把无学派彩蛋长杖，共享魔网杖胚基底 |
| 成就 | 12 个进度 | 含「魔法图书馆」「万法皆通」两条八学派收藏挑战 |

完整配方、属性、掉落与成就条件见 **[docs/content.md](docs/content.md)**。

## 安装

| 需要 | 版本 |
| --- | --- |
| Minecraft | 1.21.1 |
| NeoForge | 21.1.x（开发与测试：21.1.265 / 21.1.266） |
| Iron's Spells 'n Spellbooks | 1.21.1-3.16.3 或更新 |
| Curios | 9.0.5+1.21.0 或更新 |
| 其它 | Iron's Spells 自身的前置：Iron's Lib、GeckoLib、PlayerAnimator |

1. 从 [Releases](https://github.com/<owner>/irons-spells-addenda/releases) 下载 `irons_spells_addenda-1.21.1-1.0.0.jar`；
2. 放进 `mods/`；
3. 客户端与专用服务器使用同一个 jar。

> **从 0.x 升级**：1.0.0 把 mod id / 命名空间从 `irons_spells_patch` 改为 `irons_spells_addenda`。
> 旧存档里的 0.x 物品会变成无效物品；请开新世界，或用 1.0.0 的 ID 重新获取。

## 从源码构建

需要 **JDK 21**。Gradle 使用仓库自带的 wrapper（9.2.1），无需单独安装。

编译期需要 Iron's Spells、Iron's Lib、Curios、GeckoLib、PlayerAnimator 的 jar。项目没有从公共 Maven 拉取这些依赖，
而是直接使用 `libs/` 里的 jar；仓库不包含它们（`libs/*.jar` 已加入 `.gitignore`）。构建前先从整合包实例复制：

```powershell
# 1) 把目标整合包里的依赖 jar 复制到 libs/
powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\你的整合包\mods'

# 2) 构建
.\gradlew.bat build
```

产物：`build/libs/irons_spells_addenda-1.21.1-1.0.0.jar`。

- 本地依赖已缓存时可加 `--offline`；首次构建需要联网。
- 如果 Gradle 写不了 `~/.gradle`，把 `GRADLE_USER_HOME` 指到可写目录。
- 开发环境：`.\gradlew.bat runClient` / `.\gradlew.bat runServer`。

## 校验

```powershell
python -B tools/validate_assets.py --jar build/libs/irons_spells_addenda-1.21.1-1.0.0.jar
python -B tools/validate_ender_scepter.py --jar build/libs/irons_spells_addenda-1.21.1-1.0.0.jar
python -B tools/validate_deepseek_staff.py
python -B tools/validate_gpt_staff.py
python -B tools/validate_gemini_staff.py
python -B tools/validate_weave_staff_blank.py
```

资源生成与预览脚本需要 Python 3.10+ 以及 `Pillow`、`numpy`（`pip install -r tools/requirements.txt`），
并且 `libs/` 中要有依赖 jar。验收记录见 [docs/validation.md](docs/validation.md)。

## 项目结构

```text
src/main/java/com/ironpatch/ironsspells/
├── IronsSpellsAddenda.java   # @Mod 入口
├── item/                     # 14 个物品类，注册 17 件物品（法杖 / 书 / 材料 / 头饰）
├── registry/                 # ModItems / ModCreativeTabs / ModTriggers
├── event/                    # 觉醒仪式、神圣打击、讲台交互、进度判定
├── advancement/              # 自定义 criterion
└── client/                   # 法杖 BEWLR、花环头饰、讲台书渲染

src/main/resources/
├── assets/irons_spells_addenda/   # 物品模型、贴图、中英文语言
└── data/                          # 配方、进度、标签、战利品修饰符、Curios 槽

tools/       # 资源生成器、静态校验器、软件渲染预览
docs/        # 内容明细、设计说明、美术提示词、验收记录
libs/        # 编译期依赖（本地复制，不入库）
```

## 开发说明

- **命名空间**：`irons_spells_addenda`；Java 包 `com.ironpatch.ironsspells`。物品 ID 一旦发布不再改。
- **注册**：物品走 `ModItems`；创造页在 `ModCreativeTabs`（自建页 + Iron's 的 equipment / materials 页）；
  自定义进度触发器走 `ModTriggers`。
- **法杖渲染**：带动态部件的法杖统一用「`builtin/entity` 外壳 + baked body + BEWLR」的混合方案，
  不使用 GeckoLib；属性由 `StaffTier` + `ExtendedSwordItem.createAttributes` 生成。
  原理见 [代码驱动法杖](docs/irons_staff_models/code_driven_staff_models.md)。
- **资源生成**：贴图、模型与预览由 `tools/generate_*.py` 生成到 `src/main/resources/` 和 `docs/preview/`。
  手改 JSON / PNG 之前先看对应生成器。
- **编码**：源码与资源一律 UTF-8（`build.gradle` 已显式设置 `options.encoding = 'UTF-8'`）。
- **不要提交**：`build/`、`run/`、`.work/`、`libs/*.jar`、`docs/ai_chan_ref/`，以及从 Iron's Spells 提取的模型和贴图。

## 文档

- [内容明细：配方、属性、掉落、成就](docs/content.md)
- [更新日志](CHANGELOG.md) · [路线图](docs/roadmap.md)
- [验证与验收记录](docs/validation.md) · [模型验收报告](docs/staff_acceptance/README.md)
- [工具与校验脚本](docs/tools.md)
- [设计说明与已知限制](docs/design-notes.md)
- [美术提示词](docs/art-prompts.md)
- [代码驱动法杖原理](docs/irons_staff_models/code_driven_staff_models.md) ·
  [原版法杖模型参考](docs/irons_staff_models/README.md)
- 设计记录：[成就设计](docs/achievements/0.4.2_eight_school_collections.md) ·
  [末影权杖](docs/ender_scepter/ender_scepter_recipe_ideas.md) ·
  [魔典法杖](docs/evocation_staff/grimoire_staff_design.md) ·
  [AI 杖中间材料](docs/ai_chan_staff/ai_staff_intermediate_ideas.md)
- 三把 AI 娘彩蛋杖设计：[鲸汐法杖](docs/ai_chan_staff/deepseek/deepseek_staff_design.md) ·
  [白龙应声杖](docs/ai_chan_staff/gpt/gpt_staff_design.md) ·
  [双星猫耳杖](docs/ai_chan_staff/gemini/gemini_staff_design.md)

## 状态与已知限制

- 当前版本 `1.0.0`；物品、配方、进度、标签已通过静态校验与开发服务器 RCON 冒烟测试。
- 混合 BEWLR 法杖（花环 / 落樱、末影权杖、魔典法杖、三把 AI 杖）尚未做游戏内目视验收，
  GUI / 手持光照与附魔光效以游戏内表现为准。
- 只有中英文两种语言，其它语言回退英文。
- 1.0.0 是 breaking rename（`irons_spells_patch` → `irons_spells_addenda`）。

## 贡献

Issue 与 PR 都欢迎。提交前请：

1. 运行 `.\gradlew.bat build`；
2. 跑一遍上面的校验脚本；
3. PR 说明改了哪些物品 / 资源，并附截图或离线预览。

问题反馈请到 [Issues](https://github.com/Shiho320/irons-spells-addenda/issues)，并附：模组版本、Iron's Spells 版本、NeoForge 版本、`latest.log` / 崩溃报告。  
请勿提交构建产物、依赖 jar，或从 Iron's Spells 提取的模型与贴图。

## 许可证

- **代码、数据包 JSON 与语言文件**：[MIT](LICENSE)
- **美术资源（贴图、模型、图标、预览图）**：[All Rights Reserved](LICENSE-ASSETS)

本模组不包含 Iron's Spells 'n Spellbooks 的代码或素材，运行需要自行安装。

三把 AI 娘化彩蛋法杖是致敬性质的原创物品，与相关公司无隶属或背书关系。

## 致谢

- [Iron's Spells 'n Spellbooks](https://www.curseforge.com/minecraft/mc-mods/irons-spells-n-spellbooks) 及其作者：
  API 与美术风格的基准；
- Iron's Lib、GeckoLib、PlayerAnimator、Curios；
- 所有参与试玩与反馈的人。
