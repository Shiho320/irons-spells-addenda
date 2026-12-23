# 美术提示词索引（按物品拆分）

本目录是原 [docs/art-prompts.md](../art-prompts.md) 的按物品拆分版。每件物品（含成对的花环 / 魔法花环）
的提示词、配色、构图与落地说明分别放在一个文档中；旧文档现在只作为指向本目录的跳转入口。

> 用途：把这些物品的“初版贴图/模型”升级成正式版时，可以直接把对应文档里的提示词交给其它图像生成模型
> （Midjourney / DALL·E / 即梦 / Stable Diffusion 等），或交给画师作为 brief。
> 生成结果再按 [生成结果落地流程（通用）](workflow.md) 落回 `src/main/resources/assets/irons_spells_addenda/`。
>
> 前置风格基准：**Iron's Spells 'n Spellbooks 原版法术书物品图标**（16×16 像素画）、
> **原版 64×64 书本模型皮肤**、以及**原版 32×32 法杖皮肤 + `gui_light: front` 的 3D 物品栏模型**。

## 共用文档

- [两本书共用的硬性约束](books_shared.md) —— 原第 0 节；铜壳书卷与雷霆卷册共用。
- [生成结果落地流程（通用）](workflow.md) —— 原第 7 节。
- [唤魔学派共用设定：无名魔典 / 魔典法杖](evocation_shared.md) —— 原第 8.1–8.3、8.7、8.9 节；
  两件单品文档都从这里引用设定、比例、调色板、参考图与共同落地流程。
- [闪耀金冠与皇冠系列共用基底规范](gleaming_gold_crown.md) —— 原第 11.1–11.6 节；
  也是闪耀金冠自己的正式美术 brief。八顶学派皇冠的材质色板与提示词在各自文档中，均沿用该文档的剪影、UV 与模型规范。

## 物品文档

下表「原节」指拆分前 `docs/art-prompts.md` 的节号，便于对照旧链接。

| 原节 | 物品 | 物品 ID | 文档 |
| --- | --- | --- | --- |
| 1 | 铜壳书卷（Copper-Shell Tome） | `copper_tome` | [copper_shell_tome.md](copper_shell_tome.md) |
| 2 | 雷霆卷册（Thunder Tome） | `thunder_spell_book` | [thunder_tome.md](thunder_tome.md) |
| 3 | 神圣十字（Holy Cross） | `holy_cross` | [holy_cross.md](holy_cross.md) |
| 4.1 | 神圣金锭（Holy Gold Ingot） | `holy_gold_ingot` | [holy_gold_ingot.md](holy_gold_ingot.md) |
| 4.2 | 黄金十字架（Golden Cross） | `golden_cross` | [golden_cross.md](golden_cross.md) |
| 4.3 | 花环（Wreath） | `wreath` | [wreath.md](wreath.md) |
| 4.3 | 魔法花环（Magic Wreath） | `magic_wreath` | [magic_wreath.md](magic_wreath.md) |
| 5 | 花环手杖（Wreath Staff） | `wreath_staff` | [wreath_staff.md](wreath_staff.md) |
| 6 | 末影权杖（Ender Scepter） | `ender_scepter` | [ender_scepter.md](ender_scepter.md) |
| 8 | 无名魔典（Nameless Grimoire） | `nameless_grimoire` | [nameless_grimoire.md](nameless_grimoire.md) |
| 8 | 魔典法杖（Grimoire Staff） | `evocation_staff` | [grimoire_staff.md](grimoire_staff.md) |
| 9 | 高位法印（High Seal） | `high_seal` | [high_seal.md](high_seal.md) |
| 10 | 魔网杖胚（Weave Staff Blank） | `weave_staff_blank` | [weave_staff_blank.md](weave_staff_blank.md) |
| 11.1–11.6 | 闪耀金冠（Gleaming Gold Crown）+ 皇冠系列共用基底规范 | `gleaming_gold_crown` | [gleaming_gold_crown.md](gleaming_gold_crown.md) |
| 11.7 | 余烬之冠（Ember Crown） | `ember_crown` | [ember_crown.md](ember_crown.md) |
| 11.7 | 寒霜之冠（Frost Crown） | `frost_crown` | [frost_crown.md](frost_crown.md) |
| 11.7 | 精灵花冠（Sylvan Crown） | `sylvan_crown` | [sylvan_crown.md](sylvan_crown.md) |
| 11.7 | 苍雷之冠（Thunder Crown） | `thunder_crown` | [thunder_crown.md](thunder_crown.md) |
| 11.7 | 神圣金冠（Holy Gold Crown） | `holy_gold_crown` | [holy_gold_crown.md](holy_gold_crown.md) |
| 11.7 | 唤魔者之冠（Evoker Crown） | `evoker_crown` | [evoker_crown.md](evoker_crown.md) |
| 新增 | 守望者之冠（Watcher Crown） | `watcher_crown` | [watcher_crown.md](watcher_crown.md) |
| 新增 | 堕天使之冠（Fallen Angel Crown） | `fallen_angel_crown` | [fallen_angel_crown.md](fallen_angel_crown.md) |
| 12 | 虚空回响（Void Echo） | `void_echo` | [void_echo.md](void_echo.md) |
| 新增 | 绯红金属锭（Crimson Metal Ingot） | `crimson_metal_ingot` | [crimson_metal_ingot.md](crimson_metal_ingot.md) |

## 适用范围

- 拆分范围是原 `art-prompts.md` 内的提示词；它没有为落樱手杖或三把 AI 娘化彩蛋法杖单独写提示词，
  这些物品的设定与设计记录仍见 `docs/art/ai_chan_staff/`、`docs/art/wreath_staff/`、`docs/art/staff_acceptance/`
  等对应目录。
- `gleaming_gold_crown.md` 同时是八顶学派皇冠的结构底稿；各学派文件只列自己的材质色板、提示词和
  该变体的落地说明，避免在八处重复同一份 UV/模型规范。
- 旧文档中按节号互相引用的文字已改成对应文档链接；如遇到旧的外部链接仍指向
  `docs/art-prompts.md`，它会先跳转到本索引。
