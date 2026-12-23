# 樱花法杖 · 花环与手柄统一嫩枝

花环及周围细枝沿用手柄现有的灰绿、浅黄绿嫩枝材质，保留细纵纹和少量枝节。上一版保留在 `docs/sakura_wreath_staff_tender_twigs_java`。

![前后对比](preview.png)

- `sakura_wreath_staff_all_tender_twigs.bbmodel`：可编辑工程，内嵌全部贴图。
- `assets/irons_spells_addenda/models/item/sakura_wreath_staff_all_tender_twigs.json`：原生 Java 模型导出。
- `assets/irons_spells_addenda/textures/item/`：工程对应的两张 PNG。
- `validation/`：结构、依赖、成本和严格改动范围检查记录。

仅将 50 个花环枝条组件的 285 个有效面切换到已有嫩枝材质。15 个目标禁用面保留；其余 151 个组件以及全部几何、UV 数值、分组、Display、两张贴图像素与元数据完全不变。花朵、花苞、晶体、樱木主体保持上一版外观。

编辑工程与 Java 导出均为 201 个方块，导出 1186 个有效面；复用两张 128×128、单帧、不透明纹理，共 32768 纹理像素，无新增材质、几何、描边壳或动画依赖。七个固定视角的 alpha 轮廓与上一版逐像素一致，结构、依赖与预算检查通过。

继承的 Java 1.21.1 结构用 java-legacy 执行有限的旋转与资源预检，不代表完整版本认证。游戏端视觉、绘制批次和 FPS 未实测。

## 与运行时模型的关系

本目录保存原版落樱手杖的可编辑工程、导出模型与贴图。运行 `python tools/convert_sakura_staff_bbmodel.py` 可在 `build/legacy_sakura/` 复现当时的游戏资源。

现用落樱手杖沿用新版花环手杖的开口枝环、缠藤和立体晶体，从这份旧工程取深樱木、嫩枝和樱花的配色。两张运行贴图由 `tools/generate_sakura_staff_assets.py` 生成。[查看新旧模型对照](../../../preview/sakura_wreath_staff_remodel.png)
