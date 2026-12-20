# 雷霆卷册（Thunder Tome，物品 ID `thunder_spell_book`）

> 返回 [美术提示词索引](README.md) · 共用约束见 [books_shared.md](books_shared.md)

## 设计概念

铜壳书卷在**雷雨天**吸收充能核心后觉醒：铜壳变成**深蓝雷霆皮革**，青白色闪电贯穿封面，
包角变为黄铜色，布带可以保留（作为“由铜壳书卷转化而来”的视觉线索，推荐保留）。

## 调色板

| 用途 | 颜色 |
| --- | --- |
| 封面主色 | `#2d3f6f` |
| 封面高光 | `#3f5792` |
| 封面暗部 | `#1f2c4f` |
| 封面最深 | `#151e38` |
| 黄铜高光 | `#f7d779` |
| 黄铜本色 | `#cb9737` |
| 黄铜暗部 | `#69451d` |
| 闪电主色 | `#7bd3ff` |
| 闪电高光 | `#eefcff` |
| 页芯亮/主/暗 | `#eaefe5` / `#bcc4c9` / `#77808e` |
| 描边 | `#121425` |

## 构图 description

- 16×16：沿用原版法术书的斜视轮廓和德鲁伊书卷的书页厚度，用原版贴图的深蓝、黄铜、灰白调色板；保留黄铜包角和布带，
  右侧及下缘露出分层灰白书页。封面中央的原版青白锯齿闪电（8 个白色 + 8 个青色像素）整体下移 1 像素，
  并在封面平面内顺时针旋转 22°（由 `preview_thunder_bolt_angles.py` 预览选定）；保持硬边色块和透明背景，
  不添加新的图案。
- 64×64：沿用与原版铁箍书卷相同的模型几何与尺寸。深蓝封面配黄铜包角和书脊；
  页芯侧边用多道灰白/深灰像素强化纸页层次。展开页 `(12,16)–(31,20)` 保留纸色与页线，
  并加入少量浅蓝分叉电弧，像雷电瓶中的电流。

**中文提示词（16×16 图标）：**

```
16x16 像素画，Minecraft 物品图标，原版法术书斜视角的合拢魔法书，
使用原版贴图的深蓝色皮革与黄铜配色，青白色**锯齿闪电**徽记位于封面中央，
闪电保留原版的青白配色和锯齿形态，并在封面平面内顺时针旋转约 22°，保留黄铜包角和布带，
右侧与下缘露出与德鲁伊书卷相近厚度的分层灰白纸页，
深色 1px 描边，硬边像素色块，无渐变无发光，透明背景，
与 Minecraft 魔法模组法术书图标风格一致，单物体
```

**English prompt（16×16 icon）：**

```
16x16 pixel art, Minecraft inventory item icon, a closed spellbook at the original oblique angle
using the original icon's deep navy, brass, and grey-white palette,
a cyan-white jagged lightning bolt centered on the cover,
brass corner caps and cloth strap, layered grey-white pages along the right and lower edges
with thickness comparable to the Druidic Spell Book,
hard 1px dark outline,
flat hard-edged shading, no gradients, no glow,
transparent background, matching a Minecraft magic mod's spellbook icons, single object
```

**中文提示词（64×64 模型皮肤）：**

```
64x64 Minecraft 法术书 UV 皮肤，深蓝封面、黄铜包角与书脊、分层灰白页芯，展开内页上
有少量浅蓝色分叉电弧，保留可辨识的纸页线条，硬边像素色块，无渐变，透明背景
```

**English prompt（64×64 skin）：**

```
64x64 pixel-art texture atlas for a Minecraft spellbook item model, unfolded UV skin,
deep blue leather cover panels, a cyan-white lightning bolt across the main cover, brass
corner caps and spine bands, layered cream-grey page edges, a few pale-blue branching
electrical arcs on the open-page area while keeping paper lines visible, hard-edged flat
pixel shading, no gradients or glow, transparent background, single flat unwrapped texture sheet
```
