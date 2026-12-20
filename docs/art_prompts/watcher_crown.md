# 守望者之冠（Watcher Crown，`watcher_crown`）

> 返回 [美术提示词索引](README.md) · 皇冠共用基底、UV 布局与落地流程见 [gleaming_gold_crown.md](gleaming_gold_crown.md)

本文件是八顶学派皇冠中的 **末影学派** 材质变体（1.1.0 实装时新增，原汇总未包含）。
必须沿用闪耀金冠的黯淡皇冠系剪影、16×16 图标占位、96×96 八图块 UV 和两层冠带模型，
只把整套色阶改为自己的锻造材料色：
**末影符文 + 虚空回响（`irons_spells_addenda:void_echo`，E 版中空紫晶回声环）**。
本皇冠不再保留闪耀金冠的金色主体。

| 色阶含义 | 守望者之冠 |
| --- | --- |
| K 最深描边 | `#150C2B` |
| D 暗部 | `#332054` |
| S 阴影 / 过渡 | `#593485` |
| M 暗过渡 | `#7446A6` |
| B 主体 | `#9253C7` |
| H 高光 | `#D391F6` |
| W 中心宝石 | `#C3FFDF` |
| X 闪光 | `#74CFBA` |

色板取自末影符文的深靛紫、虚空回响 E 版的紫晶与薄荷青回声；`W` / `X` 的青绿色是这顶皇冠
与另外七顶学派皇冠最明显的区别，`M` 是 `S` 与 `B` 之间的过渡色。

**中文提示词：学派皇冠材质配色（以闪耀金冠为结构底稿）**

```text
以已经完成的闪耀金冠 16x16 图标和 96x96 头饰贴图为结构底稿，严格保持黯淡皇冠系剪影、
像素占位、UV 图块位置和两层冠带不变；把整套色阶改成上表的守望者之冠材质配色。
守望者之冠要读作末影符文的深靛紫与虚空回响的紫晶、薄荷青回声：主体用紫晶色，
中心宝石与向上冠带上的点状亮部用薄荷青，外轮廓用最深虚空靛。本皇冠不再保留闪耀金冠的金色主体。
保留 1px 深色描边、透明背景和硬边像素；不要渐变、不要抗锯齿、不要外发光、不要文字、
不要背景，不要改变皇冠形状或增加新的宝石。
```

**English prompt: school crown material palette (using the Gleaming Gold Crown as structure)**

```text
Use the finished Gleaming Gold Crown 16x16 icon and 96x96 headwear texture as a
structural base; keep the Tarnished Crown silhouette family, pixel footprint, UV
tile positions and the two crown bands unchanged. Replace the whole ramp with the
Watcher Crown material palette from the table above.
Watcher Crown should read as ender-rune deep indigo-violet with the amethyst and
mint-teal echo of the Void Echo E icon: amethyst body, mint-teal centre jewel and
tip highlights, deepest void-indigo outline. Do not keep the Gleaming Gold Crown's
gold body. Keep the 1px dark outline, transparent background and hard-edged pixels.
No gradients, anti-aliasing, glow, text, background, changed crown shape, or extra gems.
```

**negative prompt**

```text
full helmet, face mask, face, head, hair, ears, neck guard, top cap, bottom cap,
round royal crown, generic crown, changed silhouette, oversized crown, floating crown,
above the head, soft gradient, glow halo, bloom, blur, anti-aliasing, background scene,
text, letters, watermark, logo, multiple items, collage, grid, filled UV canvas,
extra gems, gold body, warm gold, bright silver
```

初版预览：[图标](../preview/watcher_crown_icon.png)、[头饰贴图](../preview/watcher_crown_head_texture.png)、[佩戴预览](../preview/watcher_crown_worn.png)。
