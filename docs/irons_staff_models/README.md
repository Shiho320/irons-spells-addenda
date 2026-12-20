# Iron's Spells 原版法杖模型参考

> 来源：**Iron's Spells 'n Spellbooks `1.21.1-3.16.3`** 的 `libs/` jar。
> 所有 `models/` 与 `textures/` 文件都是**原样提取**，没有修改 JSON、UV 或贴图。
> 这些素材版权归 Iron's Spells 作者所有，**仅作本附属的建模参考**，不要打包进本模组的发行 jar，
> 也不要作为自有素材再次分发。
>
> **仓库不含这些素材**：`models/`、`textures/`、`preview/` 已加入 `.gitignore`；克隆后运行
> `python tools/extract_irons_staff_models.py`，从 `libs/` 里的 Iron's jar 在本地生成。
>
> **3.16.5 取景变化**：本目录的参考模型仍是 3.16.3 快照；Iron's 3.16.5 把原版法杖的
> `display.ground` 改为绕 Z 轴 `-45°` 的斜放预设，并按模型微调 translation（`ice_staff`
> 为 `[1, 6.25, 0]`）。本模组的法杖已统一采用 `ice_staff` 的 3.16.5 ground 值，其它
> display 上下文仍与本目录快照一致。

这个目录用于后续给末影权杖换正式模型、调整比例/UV，或对照原版法杖的 `display` 取景。
`tools/extract_irons_staff_models.py` 可以从原 jar 重新生成整个目录与预览图。

## 文件结构

```
docs/irons_staff_models/
├── README.md                     # 本文件
├── code_driven_staff_models.md   # builtin/entity / BEWLR 代码驱动法杖原理
├── staff_models.json             # 机器可读的模型元数据（元素数 / 贴图 / bounds / display）
├── models/                       # 原版 item JSON 模型（本地生成，不入库）
├── textures/                     # 模型使用的 PNG 贴图（本地生成，不入库）
└── preview/                      # 软件渲染的参考预览（本地生成，不入库）
    ├── contact_sheet.png         # 七把可渲染法杖的总览
    ├── *_icon.png               # 物品栏 display.gui 取景
    ├── *_model.png              # 3/4 视角
    └── pyrium_staff_components.png
```

> 代码驱动法杖（`parent: "builtin/entity"`）的完整拆解、注册步骤和可复制骨架见
> [`code_driven_staff_models.md`](code_driven_staff_models.md)。末影权杖/花环手杖后续如果
> 想加发光、呼吸或状态动画，优先看这一篇；其中 **3.5 节**对比了 Hazennstuff 的
> 魔女之花法杖（`blossom_of_the_enchantress`，GeckoLib `GeoItem` 路线）与炽金魔杖的异同。

## 总览

> `pyrium_staff` 使用 custom renderer，没有普通 JSON 几何，因此没有放进这 7 把可渲染法杖的总览；
> 它的 haft 模型、head/orb 贴图见
> `preview/pyrium_staff_components.png` 与 Pyrium 小节。

`#irons_spellbooks:staff` 标签里共有 6 把法杖：
`graybeard_staff`、`artificer_cane`、`ice_staff`、`lightning_rod`、`blood_staff`、`pyrium_staff`。
另外收录了两把**不在该标签中**、但对建模有参考价值的特殊物品：
`staff_of_the_nines`（九神魔杖）与 `dev_staff`（测试魔杖，开发者物品）。

| 模型 | 中文 / English | staff 标签 | 元素 | 贴图 | GUI display |
| --- | --- | --- | --- | --- | --- |
| `graybeard_staff` | 长者手杖 / Graybeard Staff | 是 | 7 | 32×32 | `rotation [-13,128,65]`，`scale 0.75` |
| `artificer_cane` | 匠师之杖 / Artificer's Cane | 是 | 6 | 32×32 | 同上 |
| `ice_staff` | 冰霜魔杖 / Ice Staff | 是 | 7 | 32×32 | 同上 |
| `lightning_rod` | 雷霆之杖 / Rod o' Lightning | 是 | 3 | 32×32 | 同上，但 `translation [2.75,2.75,0]` |
| `blood_staff` | 猩红神杖 / The Blood Staff | 是 | 10 | 32×32（未声明 `texture_size`） | 标准 `[-13,128,65]` / 0.75 |
| `pyrium_staff` | 炽金魔杖 / Pyrium Staff | 是 | —（custom renderer） | haft 32×32 + head 32×32 + orb 16×16 | `rotation [-25,-15,0]`，`scale 0.6` |
| `staff_of_the_nines` | 九神魔杖 / Staff of the Nines | 否 | 13 | 2×16×16 | `rotation [0,57,19]`，`translation [0,2.75,0]` |
| `dev_staff` | 测试魔杖 / Staff of Testing | 否 | 11 | 32×32 | 同九神魔杖 |

> 更精确的数值（`from`/`to` 包围盒、完整的 `display`、贴图实际尺寸）见
> [`staff_models.json`](staff_models.json)。

## 逐把说明

### 长者手杖（Graybeard Staff，`graybeard_staff`）

- 模型：`models/graybeard_staff.json`
- 贴图：`textures/graybeard_staff.png`（32×32）
- 7 个元素，包围盒约 `x 5..11 / y -15..25 / z 3..11`；
- 最基础的 1px 杖身 + 顶端晶体，适合作为比例基准；
- 手部/地面/固定视角是 Iron's 所有常规法杖共用的那组 `display`。

### 匠师之杖（Artificer's Cane，`artificer_cane`）

- 模型：`models/artificer_cane.json`
- 贴图：`textures/artificer_cane.png`（32×32）
- 6 个元素，细紫红杖身 + 金色杖头/柄尾；
- 本附属的末影权杖就是用它的 `display` 与整体比例作为起点。

### 冰霜魔杖（Ice Staff，`ice_staff`）

- 模型：`models/ice_staff.json`
- 贴图：`textures/ice_staff.png`（32×32）
- 7 个元素，冰晶杖头 + 交叉护手；
- 0.3.0 花环手杖的**手部 `display` 直接沿用了这把法杖**，末影权杖也沿用了同一组手部变换。

### 雷霆之杖（Rod o' Lightning，`lightning_rod`）

- 模型：`models/lightning_rod.json`
- 贴图：`textures/lightning_rod.png`（32×32）
- 只有 3 个元素，是原版最简的“避雷针法杖”；
- GUI 的 `translation` 与其它法杖不同（`[2.75,2.75,0]`），是因为模型本身很短。

### 猩红神杖（The Blood Staff，`blood_staff`）

- 模型：`models/blood_staff.json`
- 贴图：`textures/blood_staff.png`（32×32）
- 10 个元素，**大量零厚度平面**：杖头、护手都是平板拼出来的；
- 模型**没有声明 `texture_size`**，UV 0–16 按整张 32×32 贴图使用；
- 预览时对零厚度元素只保留朝向正确的面，避免把边缘面画成碎片；
  在 Blockbench 里导入原 JSON 即可看到作者原本的平面结构。

### 炽金魔杖（Pyrium Staff，`pyrium_staff`）

- Item JSON：`models/pyrium_staff.json`
- 杖身组件：`models/pyrium_staff_haft.json`、
  `textures/pyrium_staff_haft.png`（32×32）
- 头部/法球贴图：`textures/pyrium_staff_head.png`（32×32）、
  `textures/pyrium_staff_orb.png`（16×16）
- `parent` 是 `builtin/entity`，使用 `PyriumStaffItem` 的 **custom renderer**，没有普通 JSON 几何；
  普通模型管线无法直接渲染，所以参考预览里没有它的 3/4 视角，只保留 item JSON、杖身模型和
  head/orb 贴图；
- 完整原理、渲染器代码骨架和注册流程见
  [`code_driven_staff_models.md`](code_driven_staff_models.md)。

### 九神魔杖（Staff of the Nines，`staff_of_the_nines`）

- 模型：`models/staff_of_the_nines.json`
- 贴图：`textures/staff_of_the_nines_stick.png`（16×16）、
  `textures/staff_of_the_nines_orb.png`（16×16）
- 13 个元素，两张 `#1` / `#3` 贴图，属于特殊 wand（不是 `StaffItem`，也不在 staff 标签中）；
- GUI 取景使用 `rotation [0,57,19]`、`translation [0,2.75,0]`，与常规法杖差别很大。

### 测试魔杖（Staff of Testing，`dev_staff`）

- 模型：`models/dev_staff.json`
- 贴图：`textures/dev_staff.png`（32×32）
- 11 个元素，开发者测试物品，不在 staff 标签中；
- 几何上有三叉杖头，适合参考“多叉法杖”的建模方式；不建议作为正式内容参考。

## 建模时要注意的规律

1. **坐标系**：原版模型元素坐标都在 `[-16, 32]` 内，元素旋转只允许
   `-45 / -22.5 / 0 / 22.5 / 45`；超出会让客户端把整把法杖画成紫黑缺失模型。
2. **比例**：常规法杖总高约 34–41 个模型单位，杖身多为 1px 宽；物品栏里是 3D 模型斜置，
   不是 16×16 平面图标。
3. **`gui_light`**：这些模型全部使用 `"gui_light": "front"`；本附属的末影权杖也保持这个设置。
4. **`display`**：手部/第一人称/地面/固定视角基本共用一组 `ice_staff` 风格变换；
   `lightning_rod`、`staff_of_the_nines`、`dev_staff` 的 GUI 取景有单独调整。
5. **零厚度平面**：`blood_staff` 用零厚度元素做杖头/护手，这是作者的原设计；
   不要为了“实体化”擅自把它们改成厚块，否则会改变轮廓和 UV。
6. **贴图尺寸**：模型声明的 `texture_size` 与 PNG 实际尺寸不一定相同；`blood_staff` 是
   32×32 PNG 但没有声明 `texture_size`，`staff_of_the_nines` 用两张 16×16 贴图。
   导入 Blockbench 时以原 JSON 的 UV 为准，必要时手工指定纹理尺寸。

## Blockbench 导入方法

1. 打开 Blockbench，选择 **Java Block/Item Model**（或 `File → Import → Java Block/Item Model`）。
2. 选择 `models/<id>.json`；在纹理面板中导入 `textures/<id>.png`。
3. 如果模型有多张贴图（`staff_of_the_nines` 的 `#1`/`#3`），分别指定到对应纹理槽。
4. `display` 不一定被 Blockbench 正确读取；需要取景时对照 [`staff_models.json`](staff_models.json)
   里的 `display.gui` / `thirdperson_righthand` / `firstperson_righthand` 数值手动设置。
5. 想对照本附属的末影权杖，可同时打开
   [`assets/irons_spells_addenda/models/item/ender_scepter.json`](../../src/main/resources/assets/irons_spells_addenda/models/item/ender_scepter.json)
   与 [`ender_scepter.png`](../../src/main/resources/assets/irons_spells_addenda/textures/item/ender_scepter.png)。

## 未收录的物品

- `cinderous_soulcaller`：`item/generated` 平面图标，不是 3D 法杖模型；
- `blood_staff_gui.png`：16×16 的 GUI 图标，不是模型贴图。

`pyrium_staff_haft` 已经作为炽金魔杖的杖身组件收录在
`models/pyrium_staff_haft.json` 与
`textures/pyrium_staff_haft.png`，因为它正是 custom renderer
实际绘制的一部分，不属于“排除项”。如果还需要其它平面物品图标，可以另外提取，但不属于
“法杖 3D 模型”的范围。
