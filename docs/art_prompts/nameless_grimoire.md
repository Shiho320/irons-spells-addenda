# 无名魔典（Nameless Grimoire，物品 ID `nameless_grimoire`）

> 返回 [美术提示词索引](README.md) · 与魔典法杖共用的设定、比例、调色板与参考图见 [evocation_shared.md](evocation_shared.md)

## 无名魔典 16×16 图标

- 构图：深紫黑皮书占满 2–13 格；金书角在四角；封面中央一条品红书签从上到下，
  尾端伸出书外；书页在底部露出 2–3 层米白；封面左右各一颗 2×2 绿宝石；
  封面有 3–5 个墨色小字符（读不懂的字迹）。
- 描边：1px 深色描边；透明背景；不要画翅膀/蝴蝶/法杖。
- 识别点：品红书签 + 两颗绿宝石 + 金书角；在 16×16 和物品栏里都要能读出来。
- 参考文件：`textures/item/nameless_grimoire.png`；
  预览 `docs/preview/nameless_grimoire_icon.png`。

## 无名魔典图标提示词（图像生成）

> 下面是无名魔典 16×16 图标的图像生成提示词，用来出图标贴图；
> 当前图标已由生成器产出，此提示词保留给出图参考。
> 正式的 3D 书本模型 JSON 见本文「无名魔典：GPT 模型 JSON 提示词」，魔典法杖的打开书/混合 BEWLR 见 [grimoire_staff.md](grimoire_staff.md)。
> 魔典法杖的旧图像提示词已移除，避免和「杖头是打开的书」冲突。

**中文：**

```text
Minecraft 16x16 像素画物品图标，一本深紫黑色皮革魔典，封面四角有金色书角，
封面中央一条品红色书签从顶部垂到书外，底部露出 2–3 层米白书页，
封面左右各嵌一颗 2x2 绿宝石，封面有几个墨色/金色的小字符；
硬边像素、1px 深色描边、透明背景、无渐变、无抗锯齿、无翅膀、无法杖、无成句文字、无水印
```

**English：**

```text
Minecraft 16x16 pixel-art item icon, a dark purple-black leather grimoire,
gold corner fittings, a magenta bookmark running from the top down past the book's bottom edge,
2-3 layers of ivory page edges at the bottom, one 2x2 emerald stud on each side of the cover,
a few dark-ink or gold glyphs on the cover; crisp hard-edged pixels, 1px dark outline,
transparent background, no gradients, no anti-aliasing, no wings, no staff, no readable text, no watermark
```

**negative prompt：**

```text
wings, feathers, fangs, fang clasp, butterflies in the model, soft gradient, glow halo, blur,
anti-aliasing, 3D render, photorealistic, readable text, watermark, logo, background
```

## 0.4.1 后续（仅记录，未实现）

- **无名魔典 → 唤魔者魔典**：0.4.1 可能加入「无名魔典 + 某物 → `evoker_spell_book`」的配方；
  这会改变无名魔典的定位，需要重新评估它是否仍是「不能当法术书」的设定。
- **雕纹书架 / 讲台**：0.4.1 可能让无名魔典能放进雕纹书架和讲台；
  需要把它加入对应的物品标签（如 `#minecraft:bookshelf_books` / `#minecraft:lectern_books`），
  并确认讲台/书架上的平铺图标方向。
- 美术上如果要在书架上显示「书脊」，可以再做一个 `item/generated` 的书脊图标变体，
  或保持现在的 16×16 封面图标。

## 无名魔典：GPT 模型 JSON 提示词

> 完整提示词：[gpt_nameless_grimoire_model_prompt.md](../art/evocation_staff/gpt_nameless_grimoire_model_prompt.md)。
> 交付物是 `.json` 模型 + 16×16 图标 + 64×64 皮肤 + 生成器，不是图片。
> 关键：合上的书；`neoforge:separate_transforms`（`base` 用 Iron's
> `template_spell_book_model`，`perspectives.gui` 用 16×16 图标）；
> 不改物品 ID/配方/进度/属性/右键行为。

## 无名魔典讲台模型（交给 GPT）

> 讲台的 HEAD 视角继承 Iron's 的展开模型，书页和封皮共用原版几何，紫金封皮与象牙色书页使用专用贴图。
> 成品见[讲台对照预览](../preview/nameless_grimoire_open_model.png)。早期独立模型的设计稿见
> [gpt_nameless_grimoire_lectern_model_prompt.md](../art/evocation_staff/gpt_nameless_grimoire_lectern_model_prompt.md)。
>
> 旧的 64×32 讲台纹理和加厚 BookModel 方案保留作历史参考。
