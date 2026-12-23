# 花环法杖 · 旧版 Java 静态模型（0.3.0，已退役）

> **0.3.1 起运行时不再使用本目录的模型。** 花环手杖已切换为代码驱动渲染
> （`builtin/entity` + BEWLR，烘焙杖身 + 程序化晶体网格），0.3.2 为验收发布版；
> 验收与配色说明见 [`../staff_acceptance/README.md`](../../staff_acceptance/README.md)。
> 本目录作为 0.3.0 造型的存档保留，方便对照或在 Blockbench 里继续编辑。

Minecraft Java 1.21.1 的 Blockbench Java Block/Item 工程，含 201 个静态方块和一张 128×128 图集。

![七视图](preview.png)

- 可编辑工程：`wreath_staff.bbmodel`，含内嵌纹理。
- Java 导出：`assets/irons_spells_addenda/models/item/wreath_staff_botanical.json`。
- 贴图：`assets/irons_spells_addenda/textures/item/wreath_staff_botanical.png`。
- 最终预览：`preview.png`。

工程和 Java 导出各自保存当前的 Display 参数。后续编辑时以对应文件中的实际值为准。

## 与运行时的关系

- 旧 201 元素模型曾由 `tools/convert_wreath_staff_bbmodel.py` 打包成运行时模型；现在该脚本
  只写 `docs/art/wreath_staff/wreath_staff_java/legacy/`（存档副本），不会覆盖 `src/main/resources`。
- 运行时贴图 `textures/item/wreath_staff.png` 已随切换移除；同内容的存档图在这里的
  `assets/.../wreath_staff_botanical.png`。
- 原版落樱手杖与本目录的旧模型同几何，其樱色工程保存在 [sakura_staff_java](../../sakura_staff/sakura_staff_java/README.md)。现用落樱与花环手杖共用新版杖身和晶体几何。

重新生成存档副本 / 旧版预览（可选）：

```powershell
python tools\convert_wreath_staff_bbmodel.py
python tools\preview_wreath_staff_bbmodel.py
```

当前运行时的模型请用：

```powershell
python tools\generate_wreath_staff_gpt_model.py
python tools\generate_wreath_staff_crystal.py
python tools\preview_wreath_staff_code_model.py
```
