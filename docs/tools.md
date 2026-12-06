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
| `generate_material_assets.py` | 神圣金锭 / 黄金十字架图标 |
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

## 静态校验器

| 脚本 | 作用 |
| --- | --- |
| `validate_assets.py` | JSON、模型链、模板 UV、贴图尺寸、语言键、标签、配方、进度、Curios 数据、客户端注册、JAR 内容 |
| `validate_ender_scepter.py` | 末影权杖专项检查 |
| `validate_deepseek_staff.py` | 鲸汐法杖专项检查 |
| `validate_gpt_staff.py` | 白龙应声杖专项检查 |
| `validate_gemini_staff.py` | 双星猫耳杖专项检查 |
| `validate_weave_staff_blank.py` | 魔网杖胚专项检查 |

用法见 [validation.md](validation.md) 的「复现命令」。

## 软件渲染 / 预览

| 脚本 | 作用 |
| --- | --- |
| `holy_cross_render.py`、`gui_slot_preview.py`、`book_asset_common.py` | 各生成器共用的软件渲染与图集工具 |
| `preview_wreath_staff_crystal.py`、`preview_wreath_staff_code_model.py` | 花环 / 落樱手杖的离线预览 |
| `preview_staff_gui_slots.py`、`preview_staff_hand_slots.py` | 法杖 GUI / 手持槽位对照 |
| `extract_irons_staff_models.py` | 从 `libs/` 的 Iron's jar 提取原版法杖模型、贴图与参考预览（素材不入库） |

## 开发服务器冒烟测试

`smoke_test_server.py` 通过 RCON 检查物品注册、Curios 标签与显示名。需要先启动
`runServer`、在 `run/server.properties` 打开 RCON，然后：

```powershell
python tools/smoke_test_server.py --password <your-rcon-password>
```

也可以用环境变量 `RCON_PASSWORD` 提供密码。
