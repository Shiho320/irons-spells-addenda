# 神圣十字（Holy Cross，物品 ID `holy_cross`）

> 返回 [美术提示词索引](README.md)

## 设计概念

一柄西式教堂十字架造型的金质法杖：深色胡桃木杆上装金箍与金色柄尾，杆顶接一具
**金色拉丁十字**（竖梁长、横梁短）；十字正反两面各嵌三块象牙珐琅片，
横梁两端与十字顶端各有一个 45° 旋转的菱形尖饰；十字交叉处由方形金框固定一枚**刻面绿宝石**。
整体要“华丽但仍是武器”，不要做成纯装饰的祭坛十字。

与合成配方的呼应：金锭 = 十字与金箍；奥术锭 = 紫蓝珐琅反光；绿宝石 = 中央宝石；
神圣珍珠 = 象牙/圣光质感。

## 调色板

| 用途 | 颜色 |
| --- | --- |
| 金深/描边 | `#412507` |
| 金暗 | `#77490f` |
| 金主色 | `#c68f25` |
| 金亮 | `#eebe53` |
| 金高光 | `#ffe594` |
| 象牙深/描边 | `#796443` |
| 象牙暗 | `#aa946c` |
| 象牙主色 | `#e0d1ae` |
| 象牙亮 | `#f7eed5` |
| 象牙高光 | `#fffbec` |
| 胡桃木深 | `#26170d` |
| 胡桃木主色 | `#5b3c24` |
| 胡桃木亮 | `#795331` |
| 绿宝石深 | `#053019` |
| 绿宝石主色 | `#1cac5b` |
| 绿宝石亮 | `#5ceb98` |
| 绿宝石高光 | `#ccffe4` |

## 32×32 贴图构图（给画师）

- 画布 32×32；未使用的右下角区域用深金色 `#412507` 填充，保证整张图不透明并避免 mipmap 边缘发黑；
  实际只使用左上/左下的 14×14 金色区、右上 14×14 象牙区、左下 14×14 木纹区，
  以及右侧 8×8 的金亮/金暗/绿宝石区；具体分区见 `tools/generate_holy_cross_assets.py` 的 `TILES`。
- 金色区：1px 深色描边 + 1px 高光/暗边，内部用斜向明暗与少量硬边亮点表现锻金；
- 象牙区：2px 金色边框 + 奶油色渐变（上亮下暗），少量 1px 高光；
- 木纹区：竖向深浅条纹 + 少量深色木节，1px 近黑描边；
- 绿宝石区：矩形刻面宝石，深绿描边、亮绿斜面、浅绿高光，不要平滑渐变。

**中文提示词（32×32 法杖贴图）：**

```
32x32 Minecraft 法杖物品贴图，深色胡桃木杆配金色包箍，金色拉丁十字与象牙珐琅嵌片，
十字交叉处一枚刻面绿宝石、顶端一枚菱形金饰，像素画硬边色块，金色用斜向明暗表现锻金质感，未使用区域填深金色，
整体不透明，无渐变无抗锯齿，单个法杖或可平铺的材质分区，Iron's Spellbooks 原版 32x32 法杖皮肤风格
```

**English prompt（32×32 staff texture）：**

```
32x32 pixel-art Minecraft staff texture, dark walnut haft with gold binding rings, a gilded
Latin cross with ivory enamel inlays, a faceted emerald at the crossing and a diamond finial
at the top, hard-edged flat pixel shading, diagonal gold highlights suggesting hammered metal,
unused areas filled with deep gold, fully opaque, no anti-aliasing or gradients, Iron's
Spellbooks 32x32 staff skin style, single staff or tileable material patches
```

## 3D 模型要求（Blockbench 重制时）

- 模型坐标：竖直沿 Y 轴，杆底约 `y=-15`，杆顶十字下缘 `y=12`，十字顶 `y=24`，
  顶端菱形饰顶约 `y=26`；宝石位于交叉处 `y≈17–19.5`；贴图尺寸 32×32。
- 竖梁宽 2.5、横梁高 2.5、横梁宽 9，正反两面象牙嵌片各 1.7 宽；
- 横梁两端与十字顶端各一个 45° 菱形尖饰；
- 绿宝石 2.6 宽 × 2.6 高，位于交叉处，正反两面由 3.2×3.2 的金框包围；
- 避免可见面共面重叠（z-fighting）；
- **物品栏渲染不要用平面图标**：导出时保留 `gui_light: "front"`，`display` 块直接复制本体
  `ice_staff.json` 的 `gui` / 第三人称 / 第一人称 / 地面 / 固定视角变换；
  这样物品栏里是与本体法杖一致的斜置 3D 法杖。
- 如果重制模型，保留 `assets/irons_spells_addenda/models/item/holy_cross.json` 的路径，
  并确认 `textures["0"]` 指向 `irons_spells_addenda:item/holy_cross`。
