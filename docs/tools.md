# 工具与校验脚本

> `tools/` 下的脚本分为三类：资源生成器、静态校验器、软件渲染预览。
> 运行生成器/校验器需要 Python 3.10+、`Pillow`、`numpy`（`pip install -r tools/requirements.txt`），
> 并且 `libs/` 里要有 Iron's Spells 等依赖 jar；构建/运行游戏本体需要 JDK 21。
> 返回 [README](../README.md)。

## 资源生成器

| 脚本 | 作用 |
| --- | --- |
| `generate_assets.py` | 铜壳书卷 / 雷霆卷册的图标、书本皮肤与预览 |
| `generate_holy_cross_assets.py` | 神圣十字贴图、3D 模型与预览 |
| `generate_material_assets.py` | 神圣金锭（候选 A）/ 黄金十字架图标与预览 |
| `generate_holy_gold_ingot_candidates.py` | 神圣金锭候选 A / B 的 16×16 像素图与 256×256 预览（候选 A 已实装） |
| `generate_crimson_metal_ingot_assets.py` | 绯红金属锭 16×16 图标、`item/generated` 模型与预览 |
| `generate_high_seal_assets.py` | 高位法印 16×16 图标与预览 |
| `generate_wreath_assets.py` | 花环 / 魔法花环图标与头部贴图 |
| `generate_wreath_staff_gpt_model.py` | 花环手杖烘焙杖身 |
| `generate_wreath_staff_crystal.py` | 花环手杖环心晶体网格 |
| `generate_sakura_staff_assets.py` | 落樱手杖杖身与晶体图集 |
| `generate_ender_scepter_assets.py` | 末影权杖外壳、44 元素 body、眼睛贴图与预览 |
| `generate_evocation_staff_assets.py` | 魔典法杖外壳、53 元素 body、body/page 图集与预览 |
| `generate_nameless_grimoire_assets.py` | 无名魔典图标、64×64 皮肤、模型与预览 |
| `generate_nameless_grimoire_lectern.py` | 旧 64×32 讲台纹理参考 |
| `generate_deepseek_staff_assets.py` | 鲸汐法杖外壳、body、图集与预览 |
| `generate_gpt_staff_assets.py` | 白龙应声杖外壳、body、图集与预览 |
| `generate_gemini_staff_assets.py` | 双星猫耳杖外壳、body、图集与预览 |
| `generate_weave_staff_blank_assets.py` | 魔网杖胚 16×16 图标与预览 |
| `generate_gleaming_gold_crown_assets.py` | 闪耀金冠 + 余烬/寒霜/精灵/苍雷/神圣金/唤魔者/守望者/堕天使八顶学派皇冠的 16×16 图标、96×96 头饰贴图、物品模型与佩戴预览 |
| `generate_void_echo_assets.py` | 虚空回响 16×16 图标、`item/generated` 模型与预览 |

## 静态校验器

| 脚本 | 作用 |
| --- | --- |
| `validate_assets.py` | JSON、模型链、模板 UV、贴图尺寸、语言键、标签、配方、进度（含 1.1.1 成就树）、Curios 数据、学派皇冠效果/属性/mixin、虚空回响转换、绯红金属锭与堕天使之冠配方、JEI 信息页插件与 guide 文案、客户端注册、JAR 内容 |
| `validate_ender_scepter.py` | 末影权杖专项检查 |
| `validate_deepseek_staff.py` | 鲸汐法杖专项检查 |
| `validate_gpt_staff.py` | 白龙应声杖专项检查 |
| `validate_gemini_staff.py` | 双星猫耳杖专项检查 |
| `validate_weave_staff_blank.py` | 魔网杖胚专项检查 |

用法见 [validation.md](validation.md) 的「复现命令」。

## 跨版本兼容矩阵

`tools/validation/CompatMatrixCheck.java` 与 `compat-matrix.init.gradle` 用同一份测试代码分别验证
Iron's Spells 3.16.5 和 4.0.1：皇冠法术容器、法杖属性（含 4.x 移到 `skillcasting:*` 的施法时间与冷却缩减）、
雷霆卷册按版本切换的装备属性、五档墨水和卷轴品质、法术书觉醒继承、神圣打击等级事件、法术伤害源与亲和提示。默认测试 `libs/` 的 4.0.1，
加 `--project-prop compatSet=legacy` 测试 `--project-prop legacyLibsDir=<目录>` 指定的旧版 jar 组合。
详细命令和当前结果见 [validation.md](validation.md)。炼金锅专项的 `cauldron.init.gradle` 与
`CauldronServerCheck.java` 则默认测试 4.0.1 + Skillcasting。

## 软件渲染 / 预览

| 脚本 | 作用 |
| --- | --- |
| `holy_cross_render.py`、`gui_slot_preview.py`、`book_asset_common.py` | 各生成器共用的软件渲染与图集工具 |
| `preview_wreath_staff_crystal.py`、`preview_wreath_staff_code_model.py` | 花环 / 落樱手杖的离线预览 |
| `preview_staff_gui_slots.py`、`preview_staff_hand_slots.py` | 法杖 GUI / 手持槽位对照 |
| `extract_irons_staff_models.py` | 从 `libs/` 的 Iron's jar 提取原版法杖模型、贴图与参考预览（素材不入库） |

九顶 1.1.0 皇冠的佩戴预览由 `generate_gleaming_gold_crown_assets.py` 直接生成：
它把同一套 9×9 贴图块套在简单的方块头上，用 `holy_cross_render.render_model`
输出正反两个三分之四视角，便于不启动客户端时检查冠带高度与尖角对齐。
八顶学派皇冠复用同样的图块形状，但整套配色改为各自的材质色：余烬/寒霜/精灵/
苍雷/唤魔者/守望者/堕天使不保留闪耀金冠的金色主体；神圣金冠的白金色来自神圣金锭材料。
守望者之冠取末影符文与虚空回响 E 版的深靛紫、紫晶与薄荷青。
堕天使之冠取 `irons_spellbooks:blood_vial`（猩红精华瓶）的暗红色阶；
1.1.1 起用绯红金属锭在锻造台合成。

绯红金属锭的 16×16 图标沿用神圣金锭的锭形，采用候选 B 的暗绯红金属加奥术洋红反应带配色，由
`generate_crimson_metal_ingot_assets.py` 生成；设计 brief 与提示词见
`docs/art_prompts/crimson_metal_ingot.md`。

虚空回响的 16×16 图标也已采用候选 E（中空紫晶回声环）并由专用生成器绘制；目前是平面 `item/generated` 图标，
设计想法与正式美术 brief 见 `docs/art_prompts/void_echo.md`。

## 开发服务器冒烟测试

`smoke_test_server.py` 通过 RCON 检查物品注册、Curios 标签与显示名（包括九顶 1.1.0 皇冠与 1.1.1 绯红金属锭），
并在强制加载的区块里让紫水晶碎片落入虚空，检查其转化为虚空回响的数量、无重力与上升。需要先启动
`runServer`、在 `run/server.properties` 打开 RCON，然后：

```powershell
python tools/smoke_test_server.py --password <your-rcon-password>
```

也可以用环境变量 `RCON_PASSWORD` 提供密码。
