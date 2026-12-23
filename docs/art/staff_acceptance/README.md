# 花环手杖与落樱手杖模型验收报告（0.3.2 发布包）

2026 年 11 月 29 日，两把手杖通过 Minecraft Java 1.21.1 的模型解析、离线视觉检查和最终 JAR 资源校验。游戏客户端中的持杖、光影与附魔效果尚未实测。

0.3.2 与验收时的 0.3.1 包内容一致，只提升版本号并重新打包；模型、贴图、配方、语言键均未改动。模型与资源的验收在 0.3.1 包上完成，0.3.2 包复跑了静态检查、JAR 完整性和构建输出比对。

| 交付项 | 验收结果 |
| --- | --- |
| 发布包 | `irons_spells_addenda-1.21.1-0.3.2.jar`（构建产物，不随仓库分发），96,459 字节，含两把手杖 |
| SHA-256 | `03905b1cee0f7bea9ac0d9fe5a5f7468bc48cf78403e957f15d789881c3cbfcd` |
| 验收基线 | 0.3.1 包，96,459 字节，SHA-256 `9523a38d836c87bde1154d537bebac9d38c7fed3e7e5c521f868a9ef221685fd`；模型解析与视觉验收用的就是它 |
| 构建环境 | JDK 21、Gradle 9.2.1、NeoForge 21.1.265。整合包目标为 NeoForge 21.1.266 |
| 安装包完整性 | 81 个文件通过 CRC 检查。包中的 24 个 Java 类和 56 个资源与构建输出逐字节一致，另 1 个文件是 JAR 清单。与 0.3.1 包相比只有 `META-INF/neoforge.mods.toml` 的版本号和 `MANIFEST.MF` 不同 |

## 外观验收

| 对象 | 验收结果 | 对照资料 |
| --- | --- | --- |
| 花环手杖 | 杖身为带苔斑的暖灰棕木纹，藤蔓为暗青绿。粉紫和蓝紫五瓣花配浅青花心。正面、握柄近景和整杖的轮廓与调色前一致。 | [概念参考图](../wreath_staff/reference_wreath_staff_concept.jpg) · [调色前后](../../preview/wreath_staff_palette_comparison.png) |
| 落樱手杖 | 深樱木杖身上缠着灰黄绿嫩枝。粉色花瓣、乳黄花心与玫瑰色晶体沿用旧作配色。整杖和两个局部按相同角度、倍率与旧版对照。 | [原模型](../sakura_staff/sakura_staff_java/README.md) · [重制前后](../../preview/sakura_wreath_staff_remodel.png) |
| 环心晶体 | 两杖共用直立的八棱晶体，保留此前放大 15% 的尺寸。右手静止离线透视中，最宽可见切面的上下底边夹角从 **10.88° 降至 0.00°**。两侧斜面的投影仍有正常的透视收敛。 | [第一人称切边对照](../../preview/wreath_staff_crystal_parallel.png) · [当前配色与四向切面](../../preview/wreath_staff_crystal_3d.png) |

## 模型与资源

- 两杖共用 159 个杖身元素、842 个声明面，包括 28 段木质构件、103 个藤蔓与枝梗构件、16 片叶、9 朵花和 3 个花苞。Minecraft 1.21.1 的模型解析器从成品 JAR 读出同一套几何，落樱的杖身与粒子材质均解析到落樱贴图。[原版解析检查源码](../../../tools/validation/SakuraModelCheck.java)
- 两种皮肤各有独立的 128×128 杖身图集和 64×64 不透明晶体图集。两套杖身的透明掩膜逐像素一致。落樱直接继承花环的物品栏和手持变换。
- 晶体有 18 个顶点、32 个三角面和 48 条共享边。离线检查覆盖 22 个观察方向，轮廓均连续、无孔洞。在每模型单位 49 像素的投影中，正面宽 109 像素，侧面宽 82 像素。
- 标准 Gradle 离线构建成功。0.3.2 包（当时）的主资源校验通过 433 项，末影权杖回归校验通过 64 项。两条锻造台互转配方随包通过资源检查。[最终资源校验记录](evidence/sakura_release_validation.log)

## 清理与留档

清理了两杖开发目录中的分阶段构建副本、试色图、局部放大截图、旧导出和 Python 缓存，共移除 284 个工作文件，其中 53 张为 `build/` 根目录里的调试图。独有的旧版本安装包已归入 `build/history_version/`。标准安装包和上一轮交付的 `_sakura_remodel.jar` 内容完全相同。

两把杖的旧模型、内嵌贴图和对照基线已归档。报告所用图像可以直接从正式源文件和归档数据复核。[花环原工程](../wreath_staff/wreath_staff_java/README.md) · [落樱历史工程](../sakura_staff/sakura_staff_java/history/README.md) · [花环对照基线与测量说明](evidence/README.md)

## 复核命令

在项目根目录运行以下 PowerShell 命令。构建使用 JDK 21 和本地 Gradle 依赖，离线渲染使用 Pillow 和 NumPy。

```powershell
.\gradlew.bat --offline build
$jar = 'build/libs/irons_spells_addenda-1.21.1-0.3.2.jar'
Get-FileHash -Algorithm SHA256 -LiteralPath $jar
python -B tools/validate_assets.py --jar $jar
python -B tools/validate_ender_scepter.py --jar $jar
python -B tools/generate_wreath_staff_crystal.py --check
python -B tools/generate_sakura_staff_assets.py --check
python -B tools/preview_wreath_staff_acceptance.py
```

需要重新出图时，`python -B tools/preview_wreath_staff_crystal.py --verify` 会检查晶体轮廓并刷新多视图，`python -B tools/preview_sakura_staff.py` 会从旧工程和现用资源重绘落樱对照图。

> 晶体图集的 `--check` 对 Pillow 版本带来的光栅化差异保留了 24 像素容差：报告验收环境是 Pillow 10.4.0 / NumPy 1.25.1，逐字节一致；本机 Pillow 12.3 重绘时只有 10 个像素不同，运行时会打印提示而不再判失败。
