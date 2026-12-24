# 生成结果落地流程（通用）

> 返回 [美术提示词索引](README.md)

1. 生成 512×512 或更大的“pixel art item sprite / texture atlas”候选图。
2. 用**最近邻**缩放到目标尺寸：书本图标 16×16、书本模型皮肤 64×64、
   神圣十字与花环手杖贴图均为 32×32（花环手杖保留透明裁切区域）。
3. 对照 [两本书共用的硬性约束](books_shared.md) 手动修描：补 1px 描边、统一色阶、清理页芯、确认没有半透明羽化。
4. 覆盖以下文件（文件名必须一致）：
   - 铜壳书卷：`textures/item/copper_tome.png`、`textures/item/spell_book_models/copper_tome.png`
   - 雷霆卷册：`textures/item/thunder_spell_book.png`、`textures/item/spell_book_models/thunder_spell_book.png`
   - 神圣十字：`textures/item/holy_cross.png`、`models/item/holy_cross.json`
   - 花环手杖：`textures/item/wreath_staff.png`、`models/item/wreath_staff.json`
   - 末影权杖：`textures/item/ender_scepter.png`、`textures/item/ender_scepter_eye.png`、
     `models/item/ender_scepter_body.json`、`models/item/ender_scepter.json`（外壳）
5. `tools/generate_assets.py` 一次生成两本书的贴图与预览：铜壳书卷基于原版铁箍书卷贴图重新着色，
   雷霆卷册的物品栏图标沿用原版法术书的斜视轮廓与书页厚度，模型皮肤沿用原有 UV 分区。
   `--copper-brightness` 可在 `0`–`1.5`（实际建议 `0.1`–`1.5`）间调节铜色亮度，默认 `0.35`（当前成品）；
   只改变铜色，不会改变页芯与铁灰细节。书脊 UV 很窄（10 像素横跨书脊宽度、2 像素沿长度），建议用 10 级平滑的圆脊明暗（暗边→浅脊）表现自然的装订起伏，封面顶边保持统一铜色平涂。
   `--copper-output-dir build/copper-preview` 可将铜壳候选贴图和预览写入独立目录，不覆盖正式资源。
   神圣十字由 `tools/generate_holy_cross_assets.py` 生成贴图、模型和预览；0.2.1 的两件材料
   由 `tools/generate_material_assets.py` 生成 16×16 图标和放大预览；0.2.2 的花环
   由 `tools/generate_wreath_assets.py` 生成图标、32×32 头部模型贴图和放大预览；0.3.0 的花环手杖
   由 `tools/generate_wreath_staff_assets.py` 生成 32×32 贴图、模型和物品栏/3/4 视角预览。
   若手工替换正式贴图/模型，需同步修改对应脚本以免之后重新生成时覆盖。
6. 跑一遍静态检查与构建：

   ```powershell
   .\gradlew.bat build --offline
   python tools\validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-1.1.1-hotfix.jar
   ```

7. 进游戏验收：
   - 创造模式/物品栏里 16×16 图标是否清晰、与本体法术书并排是否协调；
   - 手持/掉落时的合拢模型、头部视角的展开模型 UV 是否错位；
   - 两本书在 Curios 法术书槽中的装备外观是否区分明显（铜色 vs 深蓝）；
   - 神圣十字 / 花环手杖在物品栏中是否呈现与本体法杖一致的 3D 斜置视角，
     十字/花环与宝石/浆果是否可辨识，主手时是否显示本体法杖的手臂姿态。

### 自定义模型（可选）

如果想脱离本体的模板自己建模：保留物品 JSON 里的 `neoforge:separate_transforms` 结构，
把 `base.parent` / `perspectives.head.parent` 换成本模组自己的 model JSON，并继续用
`64×64`（或任意）皮肤。GUI 视角保持 `item/generated` 平面图标即可。建模软件推荐
Blockbench，导出时勾选 “Pixel Art UV”、贴图尺寸 64×64。
