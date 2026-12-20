# 铜壳书卷（Copper-Shell Tome，物品 ID `copper_tome`）

> 返回 [美术提示词索引](README.md) · 共用约束见 [books_shared.md](books_shared.md)

## 设计概念

以 Iron's Spellbooks 原版铁箍书卷的 16×16 图标轮廓与 64×64 UV 皮肤为基础，保持相同的
整体大小和书本结构。将封面与书脊的深色皮革/铁色区域改为**有光泽的铜**，用硬边色阶表现
铜面反光；保留原版灰白页芯、近黑描边与少量铁灰结构细节，不额外添加布带或闪电图案。
当前成品使用 `--copper-brightness 0.35`，整体呈偏暗的深棕铜色（下表的色值即该亮度下的实际生成色值）。

与合成配方的呼应：6 铜锭 = 铜色封面与书脊；1 铁箍书卷 = 原版书本轮廓、页芯和模型基础。

## 调色板（可直接给模型/画师）

| 用途 | 颜色 |
| --- | --- |
| 铜壳主色 | `#502516` |
| 铜壳高光 | `#854732` |
| 铜壳亮边 | `#ac6858` |
| 局部镜面亮点 | `#ca9488` |
| 铜壳暗部 | `#2b130b` |
| 铜壳最深 | `#100705` |
| 页芯亮 | `#eaefe5` |
| 页芯主色 | `#bcc4c9` |
| 页芯暗/页线 | `#77808e` |
| 描边 | `#121425` |

## 16×16 图标构图 description（给画师）

- 直接沿用原版铁箍书卷的**合拢书本轮廓与像素占位**，不放大或改形。
- 将封面和书脊换成铜色硬边色块：暗铜阴影、铜色本体、少量浅铜色反光；保留原版近黑描边与铁灰结构像素。
- 左下保留原版灰白页芯层次与深灰页线；不添加蓝布带、闪电或额外符文。

**中文提示词：**

```
16x16 像素画，沿用 Iron's Spellbooks 原版铁箍书卷的合拢书本轮廓和大小，
将封面与书脊换成有光泽的铜色硬边色块，少量浅铜色像素表现反光，保留灰白页芯、
铁灰细节和深色描边，不加布带或闪电，无渐变无抗锯齿，透明背景，单个物品
```

**English prompt：**

```
16x16 pixel art using the exact low, wide silhouette and footprint of Iron's Spellbooks'
iron spellbook icon, with the cover and spine recolored as polished copper using crisp
hard-edged copper highlights and shadows, retain the grey-white page block and dark outline,
no strap or lightning, no gradients or anti-aliasing, transparent background, single item
```

## 64×64 模型皮肤 description（给画师）

本体模板的关键 UV 区域（64×64 画布，坐标单位=像素）：

| 区域 | 范围 | 画什么 |
| --- | --- | --- |
| 封面板 A（可视主封面） | `(0,9)–(10,15)` | 沿用原版皮肤分区，铜色本体与硬边高光 |
| 封面板 B（背封面） | `(11,9)–(20,15)` | 同色铜面，略压暗 |
| 书脊 | `(10,21)–(11,31)` | 铜色横向明暗层次，表现抛光金属反光 |
| 页芯带 | `(12,16)–(31,20)` | 沿用原版灰白纸层与深灰页线 |
| 封面边缘/书口 | 其余小块 | 保持原版 UV 结构，用暗铜和铁灰像素描边 |
| 内侧不可见面 | — | 任意纯色（不透明即可） |

注意：沿用原版铁箍书卷的 64×64 皮肤和模板 UV，主封面板在渲染时会翻转；
以原版皮肤的分区和轮廓为准，不改 UV 或几何尺寸。

**中文提示词：**

```
64x64 Minecraft 法术书 UV 皮肤，以 Iron's Spellbooks 原版铁箍书卷为底，保持原有分区、
几何与尺寸；将封面和书脊绘为有光泽的铜色硬边色阶，保留灰白页芯与铁灰细节，
无布带、无闪电、无渐变，透明背景
```

**English prompt：**

```
64x64 pixel-art UV skin based on the original Iron's Spellbooks iron spellbook atlas,
keep its exact layout and proportions, recolor cover panels and spine as polished copper
with crisp hard-edged highlights and shadows, retain grey-white pages and small iron-grey
details, no strap or lightning, no gradients, transparent background
```
