# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 与[语义化版本](https://semver.org/lang/zh-CN/)。
早期版本的日期没有记录，只保留版本号；构建数据来自当时的发布包。

## [Unreleased]

### Changed

- 仓库公开整理：新增 `LICENSE`（代码 MIT）与 `LICENSE-ASSETS`（美术 All Rights Reserved）。
- README 拆分：版本记录移入本文件，物品/配方明细移入 [docs/content.md](docs/content.md)，
  计划移入 [docs/roadmap.md](docs/roadmap.md)，设计取舍移入 [docs/design-notes.md](docs/design-notes.md)。
- 从 Iron's Spells 提取的模型/贴图、AI 娘设定图不再随仓库分发；文档中的相关链接已清理。
- 修复文档中的失效链接与本机绝对路径。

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
- 发布包 `irons_spells_addenda-1.21.1-1.0.0.jar`：208,520 字节 / 212 条目。
- SHA-256：`93f784205ce3b7a18abdb5c0662aaf784641f5cd46f844419ff72e922bb1d493`。
  该哈希对应公开发布的 1.0.0 构建；仓库后来补充了双许可证元数据（`neoforge.mods.toml`），
  从当前源码重建得到的 jar 哈希会不同。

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
