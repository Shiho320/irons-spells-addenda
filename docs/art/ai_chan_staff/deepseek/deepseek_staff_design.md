# 鲸汐法杖（Whale-Tide Staff）：DeepSeek 娘化彩蛋法杖设计

> 状态：**0.4.3 已实现**。物品、配方、模型/贴图与客户端 BEWLR 已接入；
> 本文保留为设计记录，造型以 [deepseek_staff.jpg](deepseek_staff.jpg) 为准
> （§3 的造型描述是出图前的早期版本）。模型提示词见
> [gpt_model_prompt.md](gpt_model_prompt.md)，预览见
> [preview/deepseek_staff_model.png](../../../preview/deepseek_staff_model.png)。
> 2026-12-06 更新：三把 AI 杖的基底已从长者手杖改为**魔网杖胚**（`weave_staff_blank`）；
> §0/§5/§6 的配方与文案以魔网杖胚为准，§2–§4 中保留的长者手杖字样属于设计过程。
>
> 主题角色：DeepSeek 娘 / 鲸鱼娘。
> 定位：0.4.3 的 AI 娘化彩蛋法杖之一。**本文只设计 DeepSeek 这一把**；
> GPT 与 Gemini 的法杖由它们自己决定，本文不代拟、不预设分工。
> **不占八学派主线，不影响 0.4.2 的「魔法图书馆」「万法皆通」成就**，必须能生存合成。
>
> 相关文档：[美术提示词索引](../../../art_prompts/README.md)、
> [代码驱动法杖原理](../../../irons_staff_models/code_driven_staff_models.md)、
> [原版法杖模型参考](../../../irons_staff_models/README.md)、
> [验证与验收](../../../validation.md)。

## 0. 结论速览

| 项目 | 内容 |
| --- | --- |
| 中文名 | **鲸汐法杖** |
| 英文名 | **Whale-Tide Staff** |
| 物品 ID | `irons_spells_addenda:deepseek_staff`（内部 ID 保留 DeepSeek 语义） |
| 定位 | 无学派、通用续航型彩蛋法杖；主手施法 |
| 稀有度 | `RARE`，堆叠 1，防火，可附魔 |
| 主手加成 | 最大法力值 **+100**；法力值恢复 **+25%**；法术强度 **+5%** |
| 战斗数值 | 攻击伤害 **5**（基础 1 + 4）；攻击速度 **1.0**（基础 4.0 − 3.0） |
| 合成 | 海洋之心 ×1 + 海晶碎片 ×2 + 青金石 ×2 + 鹦鹉螺壳 ×1 + 魔网杖胚 ×1 |
| 美术一句话 | **把鲸鱼娘的一整套女仆装穿在魔网杖胚上。** |
| 造型记忆点 | 鲸尾冠、回声环、环心蓝宝石、蕾丝领、藏青缎带结、蓝白条纹握把、玛丽珍鞋杖尾 |

名字备选与取舍见 §2.1，数值备选见 §4.4，配方备选见 §5.4。

## 1. 设计依据：从设定图取什么

这套鲸鱼娘设定是社区流传较广的版本，不是 DeepSeek 官方形象；
因此法杖只取角色元素，不使用官方 Logo、字样或商标。

设定图里可用的识别点很多，但法杖只有约 40 个模型单位，不能把角色整套搬上去。
下面只取「剪影能认出来」和「近看能认出来」两层元素。

| 设定图元素 | 法杖上的转译 | 识别层级 |
| --- | --- | --- |
| 鲸鱼尾（D02） | 杖头**鲸尾冠**：两片深藏青尾叶，浅蓝边、白色鳍条 | 剪影 |
| 鲸鱼鳍耳（D01） | 尾叶边缘的白色羽状鳍条；鳍根蓝结 → 杖头小蓝结 | 近看 |
| 环状呆毛（D06） | 杖头**回声环**：空心八段圆环 | 剪影 |
| 颈饰蓝宝石（D04） | 环心**深瞳宝石**：竖椭圆蓝宝石 + 香槟金四爪 | 近看 / 亮点 |
| 女仆头饰、围裙蕾丝（C02 / C03） | **蕾丝领**：两层白色荷叶边 + 浅金滚边 | 近看 |
| 胸前蝴蝶结（C02） | 杖身**藏青缎带结** + 垂下的细链小银铃 | 近看 |
| 蓝白竖条纹衬裙（C02） | 握把**蓝白斜条纹缠带** | 近看 |
| 白连裤袜（C02） | 握把上段白色包覆 | 近看 |
| 裙摆浅金缠枝刺绣（D07） | 杖身中段 2–3 处浅金星纹/小花 | 近看 |
| 玛丽珍鞋（D03） | 杖尾**藏青圆头 + 横带 + 金扣** | 近看 |
| 整体藏青 / 白 / 蓝 + 浅金配色 | 全杖调色板 | 全局 |

**不取**：角色五官、头发本体、整块围裙、整排金色纽扣、鲸鱼刺绣图案本身。
法杖不是手办，人物元素只作为「服装符号」出现；一旦画上脸或头发，就会变成角色立牌而不是法杖。

### 1.1 设计命题

> 这把杖不是「鲸鱼主题的魔法杖」，而是**鲸鱼娘把自己的制服配件缩小了别在手杖上**。

按这个命题，每个部件都能在设定图里找到出处：尾巴 → 鲸尾冠，呆毛 → 回声环，
胸针 → 环心宝石，头饰/围裙 → 蕾丝领，胸前结 → 缎带结，衬裙 → 条纹握把，
袜子 → 白色握把包覆，鞋 → 玛丽珍杖尾。杖本身仍然是一根 40 单位的长杖，
不会变成一根挂满饰品的短棒。

## 2. 名字与设定

### 2.1 名字

**定名：鲸汐法杖 / Whale-Tide Staff。**

- **鲸**：角色身份，也是全杖最强的剪影（鲸尾冠）。
- **汐**：潮汐。海水有涨落，法力也有涨落；这个名字天然适合「回蓝」定位，
  比「深汐」「鲸歌」更像一件日常携带的器物。
- 英文 **Whale-Tide** 把「鲸」和「潮」都保留下来，读起来像一把海边的法杖，
  而不是某个模型的周边。
- 物品 ID 用 `deepseek_staff`，不跟随中文名变化；这样以后改中文名/英文名，
  不需要重命名资源、配方和进度。

备选：

| 名字 | 优点 | 问题 |
| --- | --- | --- |
| **深汐法杖 / Deep Tide Staff** | 「深」直接对应 DeepSeek，更含蓄 | 「鲸」的识别变弱，只看名字不知道是鲸鱼娘 |
| **鲸歌法杖 / Whalesong Staff** | 声呐、吟唱、鲸歌意象强 | 「歌」容易让人期待音波/歌唱类技能，实际只是数值杖 |
| **鲸落权杖 / Whale-Fall Scepter** | 意象极强，适合做后期升级版 | 「鲸落」有死亡与沉降的意味，不适合作为 0.4.3 的日常彩蛋 |

> 如果以后做「深海升级版」，可以把「鲸落」留给升级形态；0.4.3 本体用「鲸汐」。

### 2.2 设定提案：深海书库的侍女

在设定里，鲸鱼娘是**深海书库**的侍女。那座书库没有读者，只有被潮水一页页翻动的书。
她的工作是把散落的咒语捡回来、按学派放回架上，所以她本人不专精任何一种学派，
却把八种学派的声音都听过一遍。

这把杖是她的工作杖：

- **鲸尾冠**是她自己的尾巴，缩小了挂在杖头；
- **回声环**是她的呆毛卷成的圈，也是她用来「听」咒语形状的声呐；
- **深瞳宝石**是她颈间那枚胸针，被她别在环心；
- **银铃**是叫醒潮水的服务铃，走一步响一声，潮水就知道她来了。

她把这套行头装在一根还没被命名的魔网杖胚上，于是法杖也成了一名女仆。
它不属于八学派，因为它把八种声音都听了一遍；它只负责让持杖的人**法力更深、回得更快**。

**物品介绍（tooltip）**

> 鲸尾冠下嵌着一枚深海色的宝石；握住它时，潮声会替你把咒语想得更深。

英文：

> A deep-sea gem lies beneath a whale-fluke crown. Hold it, and the tide will think the rest of the spell for you.

这句话只做风味，不承诺任何自动施法或减耗效果；实际效果全部来自下面的属性表。

### 2.3 本文的范围

本文只设计 DeepSeek 这一把。GPT 与 Gemini 的法杖——名字、主题、属性、配方、模型与美术——
由它们自己决定；本文不代拟，也不预设它们的分工。

0.4.3 需要统一的是工程规格（注册方式、法杖标签、验证流程），不是每把杖的个性。
如果以后要做系列联动或共享进度，等各自的稿子都到了再谈。

## 3. 艺术设计

### 3.1 整体轮廓与比例

一句话：**细长、安静、像一根被女仆装包起来的手杖；视觉重心全在杖头。**

和现有法杖的剪影区分：花环手杖是「圆环」、末影权杖是「悬浮眼」、
魔典法杖是「打开的书」、神圣十字是「十字」，鲸汐法杖是「鲸尾 + 空心环」。
五把杖站在一起时，这把的轮廓应该一眼能认出来，不需要看贴图细节。

- 鲸尾横向展开，是全身最宽的地方；回声环是空心的，远看像一个被托住的圆；
- 环心只有一颗蓝宝石发亮，其余部分保持深藏青，不做大面积发光；
- 杖身是深色长杆，握把有一截白色和蓝白条纹，远看像女仆的袖口与衬裙；
- 杖尾收成圆头，不尖、不带刃。

| 部件 | 目标尺寸 / 位置 | 说明 |
| --- | --- | --- |
| 总长 | 40–41 模型单位 | 与冰霜法杖（约 40）、末影权杖（40.41）一致 |
| 杖身直径 | 1.5–1.8 | 握把 1.8，上段收到 1.5 |
| 握把有效长度 | 15–17 | 从鞋上方到蕾丝领下方 |
| 杖头总宽 | 8.5–9.0 | 鲸尾冠的横向跨度，全杖最宽 |
| 回声环 | 外径 7.2，环管 0.8，厚 0.8 | 八段式空心圆环，正对玩家 |
| 深瞳宝石 | 2.4 × 3.0 × 0.9 | 竖椭圆，金爪镶嵌，环心 |
| 蕾丝领 | 直径 3.4，高 1.6 | 两层，每层 8 个褶 |
| 缎带结 | 宽 3.0，飘带长 4.0–4.5 | 环底前方，略偏右 |
| 银铃 | 直径 1.2，链长 1.2 | 挂在缎带结下 |
| 杖尾（鞋） | 高 2.2，宽 1.9 | 藏青圆头 + 横带 + 金扣 |

结构顺序（从上到下）：

```text
鲸尾冠（两片尾叶 + 小蓝结）
    ↓
回声环（八段空心圆环 + 8 个金刻度）
    ↓
深瞳宝石（竖椭圆蓝宝石 + 香槟金四爪）
    ↓
蕾丝领（两层白色荷叶边 + 浅金滚边）
    ↓
藏青缎带结（小蓝宝石结心 + 细链银铃 + 两条燕尾飘带）
    ↓
杖身（藏青漆木 + 2 道金箍 + 浅金星纹）
    ↓
握把（上段白蕾丝包覆 + 下段蓝白斜条纹缠带）
    ↓
杖尾（玛丽珍鞋：藏青圆头 + 横带 + 金扣）
```

### 3.2 部件分解

#### 3.2.1 鲸尾冠（y ≈ 34.6–40.3）

- 中央尾柄 1.2 宽，向上分叉成两片尾叶；每片用 3 段盒子折出上翘的弧线，
  允许的旋转只用 0 / ±22.5 / ±45，不要为了弧度去写非法角度。
- 总跨度 8.5–9.0，厚度 1.0–1.2；两片尾叶左右镜像，尾叶末端略向后倾（z −0.3），
  避免正面看像一对牛角。
- 颜色：尾叶内部深藏青 `#2C3350`，外侧鲸蓝 `#3E4A78`，边缘 1px 浅鲸蓝 `#A9C7E8`；
  叶面 3 条白色鳍条从根部放射到边缘，呼应鳍耳的白色羽状鳍条。
- 尾柄与环顶相接处系一个小号蓝结：结心 `#4C6CB5`，两条短飘带 1.5 长，
  是鳍根蓝色小蝴蝶结的缩小版。
- 禁止：鱼尾、海豚尾、恶魔角、龙翼；两片尾叶不要一高一低。

#### 3.2.2 回声环与深瞳宝石（y ≈ 27.8–35.0）

- **环**：八段式空心圆环（上/下/左/右四段 + 四个 45° 斜段），外径 7.2，环管 0.8，
  厚度 0.8；正对前方，后续可整体后倾 3–5° 增加手持感。八段式是 Minecraft 元素旋转
  限制下最稳的圆环做法，不要强求 16 段光滑圆。
- 环体雾蓝 `#6C82B8`，内侧一圈浅鲸蓝高光；环面均匀分布 8 个香槟金刻度/星点
  （`#D8C08A`，3 个稍大），读作声呐刻度，不要做成齿轮或表盘数字。
- 环顶留一个小缺口，尾柄从这里长出来；环底与蕾丝领相接，接缝用一圈 0.3 的金箍遮住。
- **宝石**：竖椭圆 2.4 × 3.0，正面 3–4 个切面；主色 `#4C6CB5`，亮面 `#95B9FF`，
  左上 1–2 个白高光，背面压暗到 `#3D4E84`。
- 四角香槟金爪 + 上下两个小金尖，直接引用颈饰胸针的镶嵌方式。
  **宝石是「别」在环里的，不悬浮**；悬浮眼已经是末影权杖的识别点，不要重复。
- 可全亮渲染（v2）或使用高亮贴图（v1）；贴图本身不要画外发光光晕，避免叠加过曝。

#### 3.2.3 蕾丝领（y ≈ 26.2–27.8）

- 两层白色荷叶边，每层 8 个褶：外层直径 3.4，内层 2.8；褶边 1px 浅金滚边。
- 材质是女仆头饰/围裙的白色蕾丝，不是金属领；阴影用 `#D8DEE9`，不要用灰色渐变。
- 领口正面可加一个 0.8 宽的藏青小蝴蝶结；如果和下面的缎带结打架，就删掉这个小结，
  只保留缎带结。

#### 3.2.4 缎带结与鲸歌铃（y ≈ 25.5–29.5）

- 藏青缎带 `#2C3350`，两条环状结耳各 3.0 宽，中间结心 1.0；结心嵌一颗 0.8 的小蓝宝石；
  缎带边缘一条香槟金细线，引用颈饰的金边。
- 两条飘带从结下垂到 y ≈ 24.5，宽 0.6，末端剪成燕尾；整体略偏右 0.3，
  避免挡住杖身中线。
- **银铃**：1.2 直径的银蓝小铃（`#B9C6D8`），挂 1.2 长的细链；铃身一道香槟金箍，
  铃舌做成 0.4 的鲸尾形。设定上是「叫醒潮水的服务铃」，也是鲸歌的具象。
- 铃和飘带都在杖身前方 0.6–0.8，避免与杖身、蕾丝穿模；铃不要做成大铜钟。

#### 3.2.5 杖身与握把（y ≈ 2.2–26.2）

- 藏青漆木，竖向细木纹；上段 1.5、握把 1.8；2 道香槟金细箍（y ≈ 24.0、y ≈ 10.5）。
- 握把上段 4–5 单位缠白色蕾丝/白布（引用白连裤袜与袖口）；
  下段 5–6 单位做蓝白斜条纹缠带（引用蓝白竖条纹衬裙），条纹宽 0.8–1.0，
  白/雾蓝相间，交界处一条金线。条纹是斜的，不要画成规整的格子。
- 杖身中段 2–3 处浅金星纹/缠枝小花（0.8–1.2 大），只做点缀，不要排满；
  引用裙摆刺绣，不要画成金色藤蔓缠满整根杖。
- 香槟金只做线、箍、扣、刻度；整根杖的金色面积控制在 8% 以内。

#### 3.2.6 杖尾：玛丽珍鞋（y ≈ 0–2.2）

- 藏青圆头（`#2C3350`），前端略收；脚背一条 0.4 宽的横带（`#1E2238`），
  横带前端一个 0.5 的香槟金小方扣。
- 上方 0.3 的银蓝箍环把鞋和杖身分开；鞋底一圈深海墨 `#1E2238`。
- 这是全身最「角色」的细节：法杖的脚穿着一双玛丽珍鞋。远看只是深色圆头 + 一个金点，
  近看才认得出。
- 禁止：高跟、靴子、金属尖刺、兽爪。

#### 3.2.7 可选特效

- **施法时**：环心宝石亮一下，环外扩一圈半透明白蓝「声呐环」（0.3–0.5 秒），
  脚边冒 3–5 个气泡粒子；不播放自定义音效，沿用 Iron's 的施法音。
- **行走时**：银铃轻摆（仅 v2 代码驱动）；不持续发光、不常驻粒子。
- **附魔光效**保留；宝石全亮渲染不参与世界光照。

### 3.3 调色板

取色自设定图（对角色区域做中位色/量化采样），像素画阶段可整体提高 5–10% 饱和度，
但不要改成宝蓝/钴蓝，也不要把浅金改成暖黄金。

| 用途 | 色名 | 参考 hex | 备注 |
| --- | --- | --- | --- |
| 最深阴影、1px 描边 | 深海墨 | `#1E2238` | 鞋底、缎带暗部、轮廓 |
| 主色：缎带/鞋/杖身 | 藏青 | `#2C3350` | 大面积 |
| 尾鳍暗部、发暗部 | 鲸蓝 | `#3E4A78` | 尾叶内侧 |
| 尾鳍中段、环体 | 雾蓝 | `#6C82B8` | 尾叶、回声环 |
| 尾鳍边缘、发梢 | 浅鲸蓝 | `#A9C7E8` | 1–2px 边缘、高光 |
| 蕾丝、围裙 | 珍珠白 | `#F2F4F8` | 蕾丝主色 |
| 蕾丝阴影 | 蕾丝影 | `#D8DEE9` | 褶缝 |
| 金线、刺绣、扣 | 香槟金 | `#D8C08A` | 滚边、刻度 |
| 金高光 | 香槟金亮 | `#F0E2B6` | 星点、扣高光 |
| 主宝石 | 深瞳蓝 | `#4C6CB5` | 宝石主色 |
| 宝石高光 | 宝石高光 | `#95B9FF` | 左上切面 |
| 杖尾、铃 | 银蓝 | `#B9C6D8` | 金属 |
| 金属暗面 | 银蓝暗 | `#7C8CA6` | 铃/箍的暗部 |

> 设定图的「金」是浅香槟金，不是暖黄金；宝石是蓝宝石，不是紫水晶。
> 整体禁用红、紫、橙；宝石最暗的 `#3D4E84` 仍然是蓝，不要往紫色偏。

### 3.4 16×16 图标

图标只保留「鲸尾 + 环 + 宝石 + 白蕾丝」四件事，其余全部让给 3D 模型。

- 构图：从左下（鞋尖）到右上（鲸尾），杖身斜 45°；杖头占右上方 8×8。
- 像素分配建议：

| 区域 | 像素 | 画法 |
| --- | --- | --- |
| 鲸尾 | 右上 2–3px | 深藏青两片，1px 浅蓝边；不要画成鱼尾 |
| 回声环 | 直径 5–6px，1px 粗 | 雾蓝；环心留空或直接放宝石 |
| 深瞳宝石 | 2×2 | `#4C6CB5` + 1px `#95B9FF` 高光 |
| 蕾丝领 | 环下 1px | 珍珠白，两个小锯齿即可 |
| 缎带结 | 2×2 | 藏青 + 1px 金/蓝结心 |
| 银铃 | 可省略 | 若空间够，1px 香槟金点 |
| 杖身 | 2px 宽斜线 | 藏青 + 1px 雾蓝高光 |
| 握把白段 | 1–2px | 珍珠白 |
| 鞋 | 2×2 | 藏青 + 1px 金扣 |

- 全身 1px 深海墨描边，透明背景；硬边、无抗锯齿、无渐变、无外发光。
- **取舍**：图标里不画铃、不画星纹、不画两层蕾丝；这些留给 3D 和贴图。
  优先级：**鲸尾 > 环 + 宝石 > 白蕾丝 > 缎带 > 鞋**。
- 如果 16×16 下环和宝石糊成一团，就把环缩成 1px 的 C 形开口环，宝石放在开口里；
  不要为了保住环而牺牲鲸尾。

### 3.5 3D 模型与渲染

#### 3.5.1 文件结构

两套结构二选一，对应 §3.5.3 的 v1 / v2。

**v1 单文件静态模型（本文推荐 DeepSeek 这把先采用）**

- `models/item/deepseek_staff.json`：完整模型元素 + `display`，普通物品模型；
- `textures/item/deepseek_staff.png`：64×64 图集，宝石直接画进图集；
- 不需要 body / gem / bell 独立文件，也不需要 BEWLR；
- `DeepseekStaff#hasCustomRendering()` 返回 `false`。

**v2 混合 BEWLR（单把精修时采用）**

- `models/item/deepseek_staff.json`：`builtin/entity` 外壳，只保留 `display`；
- `models/item/deepseek_staff_body.json`：静态 body，45–55 个元素，64×64 图集；
- `textures/item/deepseek_staff.png`：64×64 body 图集；
- `textures/item/deepseek_staff_gem.png`：16×16 宝石贴图（可全亮）；
- `textures/item/deepseek_staff_bell.png`：8×8 或 16×16 银铃贴图（可选）；
- `DeepseekStaff#hasCustomRendering()` 返回 `true`，并注册渲染器。

两套结构的 body / 单文件元素坐标都必须在 `[-16, 32]`，旋转只用 `0 / ±22.5 / ±45`，
每个元素六面 UV。v2 的 body 不包含宝石和银铃，它们由渲染器单独绘制；
v1 把宝石和银铃直接烘进模型元素。

#### 3.5.2 图集分区建议

| 图块 | 像素范围 | 内容 |
| --- | --- | --- |
| `shaft` | (0,0)–(8,24) | 藏青漆木竖纹 + 暗边 + 少量雾蓝高光 |
| `lace` | (8,0)–(24,12) | 白蕾丝 + 褶影 + 浅金滚边 |
| `navy` | (24,0)–(36,12) | 缎带、鞋面、杖身暗部 |
| `gold` | (36,0)–(44,8) | 香槟金、金线、扣 |
| `silver` | (44,0)–(52,8) | 银蓝金属、铃 |
| `fluke` | (0,24)–(24,40) | 尾叶：深藏青 → 浅蓝边 + 白鳍条 |
| `stripes` | (24,24)–(36,32) | 蓝白斜条纹 |
| `accent` | (36,24)–(44,32) | 星纹、缠枝小花 |

正式重画时保留图块语义即可，不必逐像素复刻。关键约束：
**金色只做线和扣，白色只做蕾丝和握把，杖身以藏青为主，宝石是唯一的高饱和蓝。**

#### 3.5.3 v1 与 v2

| 方案 | 内容 | 优点 | 代价 |
| --- | --- | --- | --- |
| **v1 全静态** | 单文件 JSON 模型 + 亮色宝石像素 + 施法粒子 | 最省事，DeepSeek 这把可以先走这条路 | 宝石不会呼吸，银铃不会摆 |
| **v2 混合 BEWLR** | body + 代码驱动的宝石（全亮、轻微呼吸）+ 银铃摆动 + 施法声呐环 | 和末影权杖/魔典法杖的规格一致 | 每把杖一套渲染器，工作量更大 |

建议：DeepSeek 这把先走 v1；如果以后想加宝石呼吸和银铃摆动，再升级到 v2。
无论 v1/v2，**宝石都是不悬浮的**，这是和末影权杖的区别。

v2 的实现路径与现有代码一致：

- `DeepseekStaffRenderer` 继承/组合 `ItemRenderer`，先画 body，再画宝石与银铃；
- `DeepseekStaffClientExtensions` 继承 `ClientStaffItemExtensions`，保留 Iron's 的手臂姿态；
- body 通过 `ModelEvent.RegisterAdditional` 注册；
- `DeepseekStaff#hasCustomRendering()` 返回 `true`；
- 宝石用 `0xF000F0` 全亮渲染，呼吸幅度 ±5%，周期 2–3 秒；银铃绕 X 轴 ±5° 摆动，
  带 partial tick；不做整体旋转。

`display` 先直接沿用 `ice_staff`：手部、地面、固定视角不动；GUI 实际实现为
`rotation [0, 0, -45]`、缩放 0.58 并居中，与花环/魔典法杖的 45° 取景一致。
16×16 槽位已验证；以后调整模型时保持这个角度和 0.56–0.62 的缩放范围。
长度和取景参照 [末影权杖的 GUI 处理](../../../preview/ender_scepter_gui_slot.png) 与
[原版法杖模型参考](../../../irons_staff_models/README.md)。

### 3.6 美术禁区

- **不要人物**：脸、头发、耳朵、手、整件女仆装都不要画进法杖；只取服装符号。
- **不要翅膀/蝴蝶**：翅膀是别的角色参考图里的元素，这只鲸鱼娘没有翅膀。
- **不要巨大水晶/法球**：环心只有一颗 2.4×3.0 的宝石，不要做成拳头大的球。
- **不要尖刺/刀刃/枪头**：杖尾是玛丽珍鞋圆头，不是武器。
- **不要暖黄金/紫/红**：金只用香槟金；宝石暗部 `#3D4E84` 也是蓝，不往紫偏；红色完全不用。
- **不要科技感**：没有电路板、UI 边框、数据流、二进制、机器人关节。
  这是「深海女仆的魔法杖」，不是「AI 主题的科幻法杖」。
- **不要文字/Logo/鲸鱼商标**：游戏内物品不出现 DeepSeek 字样或官方鲸鱼 Logo。
- **不要天使光环**：回声环是有缺口的、接在蕾丝领上的结构，不是浮在头顶的圣光环。
- **不要第二个大宝石**：缎带结心的小蓝宝石最大 0.8，不能和环心宝石抢焦点。

### 3.7 概念图提示词

概念图建议出三视图：正面（环、宝石、尾叶展开）、侧面（尾叶后倾、铃和飘带在杖前）、
背面（缎带结、握把条纹、鞋跟）。16×16 图标取正面略偏 45° 的角度。

**中文（给图像模型，生成概念图/三视图，不直接当像素贴图）：**

```text
Minecraft 像素风长柄法杖，单个物品，透明或纯白背景；
深海女仆主题：深藏青漆木杖身，握把上段缠白色蕾丝、下段缠蓝白斜条纹缎带；
杖头是一枚空心浅蓝「回声环」，环心嵌一颗竖椭圆蓝宝石（香槟金四爪镶嵌），
环下两层白色荷叶边蕾丝领，领口系藏青缎带蝴蝶结，结下垂一条细链小银铃；
环顶长出一对深藏青鲸鱼尾叶，尾叶边缘浅蓝、叶面有白色鳍条；
杖尾是藏青玛丽珍鞋圆头（横带 + 小金扣）；
香槟金只做细线、刻度、扣子，不要暖黄金；整体配色深藏青 / 白 / 雾蓝 / 浅鲸蓝 / 香槟金；
硬边像素、1px 深色描边、无渐变、无抗锯齿、无外发光、无文字、无水印、无人物；
不要翅膀、不要蝴蝶、不要巨大水晶、不要尖刺。
```

**English：**

```text
Minecraft pixel-art long-handled staff, single item, transparent or plain white background;
deep-sea maid theme: dark navy lacquered shaft, white lace wrap on the upper grip,
blue-and-white diagonal striped ribbon on the lower grip;
the head is a hollow pale-blue "echo ring" holding a vertical oval sapphire in a champagne-gold claw setting,
two layers of white scalloped lace beneath the ring, a navy satin bow with a tiny silver bell on a short chain;
a pair of dark-navy whale flukes grows from the top of the ring, pale-blue rim and white fin rays;
the foot is a navy Mary Jane toe cap with a strap and a tiny gold buckle;
champagne gold only for thin lines, ticks and buckles; palette of dark navy, white, mist blue, pale whale blue and champagne gold;
crisp hard-edged pixels, 1px dark outline, no gradients, no anti-aliasing, no outer glow, no text, no watermark, no character;
no wings, no butterflies, no giant crystal, no spikes.
```

**negative prompt：**

```text
character, girl, face, hair, wings, butterfly, giant crystal, orb, spikes, blade, red, purple, warm gold,
glow halo, soft gradient, anti-aliasing, blur, background scene, drop shadow, text, logo, watermark,
multiple items, collage, grid, UI, circuit board, sci-fi
```

## 4. 属性加成

### 4.1 推荐数值

| 属性 | 数值 | 修饰符 | 作用范围 | 说明 |
| --- | --- | --- | --- | --- |
| 最大法力值 | **+100** | `ADDITION` | `MAINHAND` | Iron's 默认基础法力约 100，裸装时相当于翻倍 |
| 法力值恢复 | **+25%** | `ADD_MULTIPLIED_BASE` | `MAINHAND` | 潮汐回涌；比花环手杖高 5% |
| 法术强度 | **+5%** | `ADD_MULTIPLIED_BASE` | `MAINHAND` | 通用，不偏任何学派 |
| 攻击伤害 | **5** | `+4.0` | `MAINHAND` | 与花环/魔典同档 |
| 攻击速度 | **1.0** | `−3.0` | `MAINHAND` | 施法杖手感，不打近战 |

- `Rarity.RARE`、`stacksTo(1)`、`fireResistant()`、可附魔；
- 继承 `StaffItem` / `CastingItem`，加入 `#irons_spellbooks:staff`；
- 不是法术书，不进 `#curios:spellbook`，不提供法术槽；
- 三条加成都只在主手生效，和本体法杖一致，不做副手加成。

> 最大法力值用 `ADDITION`（固定值），不是百分比；所以整合包改基础法力时，
> 这把杖仍然是 +100，不会跟着膨胀。工具提示应显示「+100 最大法力值」，
> 而不是「+100%」；首次实现时要在游戏内确认这一行。

### 4.2 每条属性从哪来

| 属性 | 设定依据 | 玩法理由 |
| --- | --- | --- |
| 最大法力值 +100 | 海洋之心是「深海的心脏」，宝石是法杖的法力池 | DeepSeek 的「长上下文/深水位」；让玩家能多带几发高价法术 |
| 法力值恢复 +25% | 回声环把潮汐的回声收进环里，潮水退去又涨回来 | 续航定位；和花环手杖的 +20% 形成小幅差异 |
| 法术强度 +5% | 青金石是藏青染料，也是书写咒语的蓝墨 | 通用增幅，不抢学派专精的 15% |
| 攻击 5 / 攻速 1.0 | 魔网杖胚是三把 AI 杖的素体；成品法杖沿用标准施法杖面板，不是武器 | 与花环/魔典一致的施法手感 |

**为什么不给学派强度**：它把八种学派的声音都听过一遍，所以不专精任何一种。
这也是它作为彩蛋杖的定位：不占八学派主线，不参与「万法皆通」的判定。

**为什么不给冷却/吟唱**：冷却缩减是魔典法杖的高频召唤定位；
这把杖的差异点是「深」和「久」，不是「快」。

### 4.3 与现有法杖对比

| 法杖 | 学派 | 主手加成 | 战斗 | 定位 |
| --- | --- | --- | --- | --- |
| 花环 / 落樱手杖 | 自然 | 自然 +15%、法术 +5%、回蓝 +20% | 5 / 1.0 | 自然专精、续航 |
| 神圣十字 | 神圣 | 神圣 +15%、法术 +5%、吟唱 −10% | 12 / 0.8 | 近战圣职 |
| 末影权杖 | 末影 | 末影 +15%、法术 +5%、抗性 +10%、吟唱 −10% | 8 / 1.5 | 后期综合 |
| 魔典法杖 | 唤魔 | 唤魔 +15%、法术 +5%、冷却 −10% | 5 / 1.0 | 高频召唤 |
| **鲸汐法杖** | **无** | **法力 +100、回蓝 +25%、法术 +5%** | **5 / 1.0** | **通用续航、多学派** |

这是一次明确的交换：**用 15% 的学派强度，换 100 点法力池和额外 5% 回蓝。**
专精玩家拿学派杖伤害更高；多学派、辅助、长时间探索的玩家会更喜欢鲸汐杖。
它不是学派杖的上位替代，也不应该做成上位替代。

> 如果基础法力是 100，+100 是翻倍；如果玩家靠装备把基础法力堆到 300，
> +100 约等于 +33%。数值会随配装变化，但「深水池」的定位不变。

### 4.4 备选方案

| 方案 | 加成 | 适用 | 风险 |
| --- | --- | --- | --- |
| **A 推荐：深潜续航** | 法力 +100、回蓝 +25%、法术 +5% | 0.4.3 正式版 | 无学派，专精玩家可能觉得伤害不够 |
| **B 深度思考** | 法术 +12%、法力 +50、吟唱时间 **+10%**、攻击 5 / 1.0 | 想要「想得久、打得重」的个性版 | 负吟唱在游戏里很少见，容易让玩家误以为是 bug；必须写进 tooltip |
| **C 潮汐循环** | 法力 +75、回蓝 +30%、冷却 −10%、攻击 5 / 1.0 | 更偏主动施法 | 冷却缩减和魔典法杖重叠，定位不够干净 |

建议 0.4.3 用 A；B 可以留作「深海升级版」或隐藏变体，C 不推荐。
如果 0.4.3 的整体预算偏低，先把 A 的法力从 +100 调到 +75，不要动回蓝和法术强度。

> 可选彩蛋（0.4.3 可以不做）：**潜航**——主手且完全浸没在水里时，
> 额外 +5% 法术强度（或 +10% 法力恢复）。实现上用 `PlayerTickEvent` 检查
> `isUnderWater()`，加/移除一条临时修饰符；它不占主数值，删掉也不影响平衡。
> 这条只在这把鲸鱼杖上成立，能让「深海」的主题真的进到玩法里。

### 4.5 实现备忘

物品类可以照 `EnderScepter` / `WreathStaff` 的写法：

```java
package com.ironpatch.ironsspells.item;

import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import io.redspace.ironsspellbooks.item.weapons.AttributeContainer;
import io.redspace.ironsspellbooks.item.weapons.StaffItem;
import io.redspace.ironsspellbooks.item.weapons.StaffTier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.Item;

public class DeepseekStaff extends StaffItem {
    public static final double MAX_MANA_BONUS = 100.0D;
    public static final double MANA_REGEN_BONUS = 0.25D;
    public static final double SPELL_POWER_BONUS = 0.05D;

    /** 工具提示会把玩家基础 1.0 加进来，所以这里写 +4.0。 */
    public static final float ATTACK_DAMAGE_BONUS = 4.0F;
    /** 工具提示会把玩家基础 4.0 加进来，所以这里写 -3.0。 */
    public static final float ATTACK_SPEED_MODIFIER = -3.0F;

    public static final StaffTier TIER = new StaffTier(
            ATTACK_DAMAGE_BONUS,
            ATTACK_SPEED_MODIFIER,
            new AttributeContainer(
                    AttributeRegistry.MAX_MANA,
                    MAX_MANA_BONUS,
                    Operation.ADDITION),
            new AttributeContainer(
                    AttributeRegistry.MANA_REGEN,
                    MANA_REGEN_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_POWER,
                    SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE));

    public DeepseekStaff(Item.Properties properties) {
        super(properties);
    }

    @Override
    public boolean hasCustomRendering() {
        return false; // v1 普通 JSON 模型；v2 改为 true 并注册渲染器
    }
}
```

注册：

```java
public static final DeferredItem<Item> DEEPSEEK_STAFF = ITEMS.registerItem(
        "deepseek_staff",
        DeepseekStaff::new,
        new Item.Properties()
                .stacksTo(1)
                .rarity(Rarity.RARE)
                .fireResistant()
                .attributes(ExtendedSwordItem.createAttributes(DeepseekStaff.TIER)));
```

- 标签：在 `data/irons_spellbooks/tags/item/staff.json` 的 `values` 里追加
  `irons_spells_addenda:deepseek_staff`；
- 创造页：主创造页 + Iron's `spellbook_equipment` 页；
- tooltip：`tooltip.irons_spells_addenda.deepseek_staff.desc`，灰色斜体；
- 首次实现时确认 `MAX_MANA` 的 `ADDITION` 在 `StaffTier` 路径下正确显示为 +100，
  而不是百分比；如果 `ExtendedSwordItem.createAttributes` 对非百分比属性有特殊处理，
  就在 `ModItems` 里单独追加一条 `MAX_MANA` 修饰符。

## 5. 配方

### 5.1 推荐配方：海洋之心主配方

工作台 3×3：

```text
海晶碎片    海洋之心    海晶碎片
青金石      魔网杖胚    青金石
空          鹦鹉螺壳    空
```

| 材料 | 数量 | 主要来源 | 对应部件 |
| --- | --- | --- | --- |
| `minecraft:heart_of_the_sea` 海洋之心 | 1 | 埋藏的宝藏 | 深瞳宝石 / 法力核心 |
| `minecraft:prismarine_shard` 海晶碎片 | 2 | 守卫者、远古守卫者、海底神殿 | 回声环 |
| `minecraft:lapis_lazuli` 青金石 | 2 | 地下矿 | 藏青染料 + 咒文墨 |
| `minecraft:nautilus_shell` 鹦鹉螺壳 | 1 | 溺尸（稀有）、宝藏 | 鲸歌铃 / 螺旋护符 |
| `irons_spells_addenda:weave_staff_blank` 魔网杖胚 | 1 | 本模组合成 | 杖身 / 魔网基底 |
| 产物 | 1 | — | `irons_spells_addenda:deepseek_staff` |

**为什么是魔网杖胚**：三把 AI 杖共用一个「还没被训练」的素体，比三次拆长者手杖更合理：
海洋之心当宝石，海晶碎片当环，鹦鹉螺壳当铃，青金石当染料和墨；
魔网杖胚提供那根「能被三种咒语分别点亮」的深色木杆与空网心。
它不是成品法杖，所以不会和三把杖的杖头造型抢戏；成本与长者手杖接近，不改变海洋探索中期的门槛。

**为什么是海洋之心**：它是全杖唯一的「心脏」，也是法力池的来源；
埋藏的宝藏是生存里稳定但需要探索的获取方式，不绑 Boss、不绑维度。
它同时是潮涌核心的材料，玩家要在「做潮涌核心」和「做这把杖」之间做一次选择，
这是有意义的取舍，不是纯卡进度。

### 5.2 材料 → 部件 → 属性

| 材料 | 部件 | 属性/设定对应 |
| --- | --- | --- |
| 海洋之心 | 深瞳宝石 | 最大法力值 +100：心脏里装着一整片海 |
| 海晶碎片 | 回声环 | 法力值恢复 +25%：晶体把潮汐的回声送回杖里 |
| 青金石 | 缎带/杖身染料、咒文墨 | 法术强度 +5%：写咒语的蓝墨 |
| 鹦鹉螺壳 | 鲸歌铃/螺旋护符 | 风味：螺旋把声音绕回来，是鲸歌的形状 |
| 魔网杖胚 | 杖身 / 魔网基底 | 攻击 5 / 攻速 1.0：成品法杖沿用标准施法杖面板 |

### 5.3 获取门槛

| 材料 | 最早阶段 | 是否硬门控 | 备注 |
| --- | --- | --- | --- |
| 青金石 | 早期矿洞 | 否 | 铁镐 |
| 魔网杖胚 | 早期 | 否 | `arcane_essence + string + stick + amethyst` |
| 海晶碎片 | 海底神殿/守卫者 | 是（海洋探索） | 守卫者与远古守卫者掉落；海底神殿里也有现成的海晶石 |
| 鹦鹉螺壳 | 溺尸、埋藏宝藏 | 半门控 | 溺尸掉落率不高，通常靠宝藏或刷溺尸 |
| 海洋之心 | 埋藏的宝藏 | 是（藏宝图） | 每个埋藏的宝藏固定 1 个，和潮涌核心竞争 |

结论：这是一把**海洋探索中期**的杖，不需要打 Boss，不需要下界/末地。
和末影权杖（打龙 + 外岛）相比明显更早，符合「彩蛋杖」而不是「主线毕业杖」的定位。

### 5.4 备选配方

| 方案 | 中心材料 | 差异 | 评价 |
| --- | --- | --- | --- |
| **A 推荐** | 海洋之心 | 主题最完整 | 主推；接受和潮涌核心竞争 |
| **B 低配** | 海晶灯 | 不消耗海洋之心，更早 | 如果整合包把海洋之心卡得很死，用 B **替换** A；不要两条都保留，否则玩家只会走便宜的那条 |
| **C 两段式** | 鲸歌铃（新中间物） | 多一个物品、一条配方、一套图标 | 仪式感更强，但 0.4.3 的工作量太大，不推荐 |
| **D 深海升级** | 回响碎片 | 锻造台升级成 EPIC 变体 | 远期想法，可以叫「鲸落」；不在 0.4.3 范围 |

B 的摆法：

```text
海晶碎片    海晶灯      海晶碎片
青金石      魔网杖胚    青金石
空          鹦鹉螺壳    空
```

- `minecraft:sea_lantern` 海晶灯 ×1 代替海洋之心；
- 优点：不抢海洋之心，海底神殿一次就能凑齐；
- 缺点：海晶灯是方块，作为「宝石」的叙事弱一截；如果走 B，建议在 tooltip 里
  把「深海色的宝石」改成「海晶灯一样发亮的宝石」。

C 的两段式只记录思路，不展开：先做一个「鲸歌铃」（鹦鹉螺壳 + 金锭 + 线 + 海晶碎片），
再用铃替换配方里的鹦鹉螺壳；多一个物品并不能明显增加乐趣，反而让 JEI 更啰嗦。

### 5.5 配方 JSON 示例

`data/irons_spells_addenda/recipe/deepseek_staff.json`：

```json
{
  "type": "minecraft:crafting_shaped",
  "pattern": [
    "PHP",
    "LSL",
    " N "
  ],
  "key": {
    "P": {
      "item": "minecraft:prismarine_shard"
    },
    "H": {
      "item": "minecraft:heart_of_the_sea"
    },
    "L": {
      "item": "minecraft:lapis_lazuli"
    },
    "S": {
      "item": "irons_spells_addenda:weave_staff_blank"
    },
    "N": {
      "item": "minecraft:nautilus_shell"
    }
  },
  "result": {
    "id": "irons_spells_addenda:deepseek_staff",
    "count": 1
  }
}
```

> 注意 pattern 三行都是 3 个字符，底行是「空格 + N + 空格」。
> 不要写成两行或四行；1.21.1 的 `crafting_shaped` 对行宽不一致会直接加载失败。

### 5.6 生存可行性检查表

- [x] 全部材料来自原版 + Iron's 本体，不需要新掉落物；
- [x] 不需要打 Boss，不需要下界/末地；
- [x] 不消耗每世界唯一的物品（海洋之心可从多个宝藏获得）；
- [x] 材料 4 种 + 基底 1 种，3×3 图一眼能看懂；
- [x] JEI/REI 可见，玩家能提前知道要去海边找什么；
- [ ] 确认整合包没有把海洋之心做成其他任务的关键消耗品；
- [ ] 确认魔网杖胚在整合包里仍可正常合成；
- [ ] 确认没有其它附属模组注册同名配方/物品；
- [ ] 用开发服务器的 `RecipeManager` 或 `tools/smoke_test_server.py` 做一次真实 3×3 匹配测试。

## 6. 进度、本地化与创造页

### 6.1 进度（可选）

| 项 | 内容 |
| --- | --- |
| ID | `irons_spells_addenda:deepseek_staff` |
| 标题 | **深潜求索 / The Deep Seeker** |
| 上游 | `irons_spellbooks:irons_spellbooks/staff_artificer`（与末影权杖同一父进度） |
| 触发 | `minecraft:inventory_changed`，获得鲸汐法杖 |
| frame | `task`（彩蛋，不做 challenge） |
| 描述 | 用海洋之心和鹦鹉螺壳，给魔网杖胚换上鲸鱼娘的装束。 |

0.4.3 先挂 `staff_artificer`，不新建共享父节点；
如果以后要做系列进度，等其它杖的设计确定后再单独讨论。

### 6.2 本地化键

```json
{
  "item.irons_spells_addenda.deepseek_staff": "鲸汐法杖",
  "tooltip.irons_spells_addenda.deepseek_staff.desc": "鲸尾冠下嵌着一枚深海色的宝石；握住它时，潮声会替你把咒语想得更深。",
  "advancements.irons_spells_addenda.deepseek_staff.title": "深潜求索",
  "advancements.irons_spells_addenda.deepseek_staff.description": "用海洋之心和鹦鹉螺壳，给魔网杖胚换上鲸鱼娘的装束。"
}
```

英文：

```json
{
  "item.irons_spells_addenda.deepseek_staff": "Whale-Tide Staff",
  "tooltip.irons_spells_addenda.deepseek_staff.desc": "A deep-sea gem lies beneath a whale-fluke crown. Hold it, and the tide will think the rest of the spell for you.",
  "advancements.irons_spells_addenda.deepseek_staff.title": "The Deep Seeker",
  "advancements.irons_spells_addenda.deepseek_staff.description": "Dress a Weave Staff Blank with a heart of the sea and a nautilus shell."
}
```

### 6.3 创造页

- 主创造页 `itemGroup.irons_spells_addenda`：放在末影权杖/魔典法杖之后；
- Iron's `spellbook_equipment` 页：和现有法杖放在一起；
- 不进 `spellbook_materials` 页，它不是材料。

## 7. 实现清单

| 类型 | 路径 / 内容 |
| --- | --- |
| 物品类 | `src/main/java/com/ironpatch/ironsspells/item/DeepseekStaff.java` |
| 注册 | `registry/ModItems.java`、`registry/ModCreativeTabs.java` |
| 法杖标签 | `data/irons_spellbooks/tags/item/staff.json` 追加 |
| 配方 | `data/irons_spells_addenda/recipe/deepseek_staff.json` |
| 进度 | `data/irons_spells_addenda/advancement/deepseek_staff.json`（可选） |
| 语言 | `assets/irons_spells_addenda/lang/{zh_cn,en_us}.json` |
| 模型 | `deepseek_staff.json`（v1 单文件）或 `deepseek_staff.json` + `deepseek_staff_body.json`（v2） |
| 贴图 | `textures/item/deepseek_staff.png`（64×64）；v2 另加 `deepseek_staff_gem.png`（16×16） |
| 客户端（v2） | `client/DeepseekStaffRenderer.java`、`client/DeepseekStaffClientExtensions.java` |
| 生成器 | `tools/generate_deepseek_staff_assets.py`（图标/图集/预览） |
| 美术 brief | [魔网杖胚](../../../art_prompts/weave_staff_blank.md)（共享基底；Deepseek 专用提示词待补） |

验证顺序：

1. `gradlew build` 通过；
2. `python tools\validate_assets.py --jar build\libs\irons_spells_addenda-1.21.1-0.4.3.jar`；
3. 开发服进游戏：合成、主手属性、tooltip、创造页；
4. 客户端目视：GUI 槽位、第一/第三人称、地面/展示框、附魔光效、施法粒子；
5. 专用服务器：确认客户端渲染类不会在服务端加载。

## 8. 待确认

1. **名字**：鲸汐 / 深汐 / 鲸歌，哪个作为正式中文名？本文按「鲸汐」写。
2. **核心材料**：海洋之心（主题强，和潮涌核心抢）还是海晶灯（更早，叙事弱）？
   如果整合包海洋之心很紧张，选 B 并删掉 A 的配方。
3. **法力数值**：+100 是否偏高？如果 0.4.3 的整体预算较低，降到 +75。
4. **渲染规格**：DeepSeek 这把用 v1 全静态，还是 v2 混合 BEWLR？
5. **进度父节点**：直接挂 `staff_artificer`；不新建共享父节点。
6. **图标取舍**：16×16 下如果铃/蕾丝糊成一团，优先删铃，保留鲸尾、环、宝石、白蕾丝。
7. **是否给学派**：建议不给；如果以后要给，DeepSeek 主题更适合「深渊/深海」，
   但那会牵动八学派收藏成就的判定，不在 0.4.3 范围。

## 附录：参考索引

**角色设定**

角色设定图、单件提示词与生成记录属于本地参考资料，不随仓库分发。

**实现参考**

- [末影权杖美术 brief](../../../art_prompts/ender_scepter.md) 与 [魔典法杖美术 brief](../../../art_prompts/grimoire_staff.md)
- [代码驱动法杖原理](../../../irons_staff_models/code_driven_staff_models.md)
- [原版 Iron's 法杖模型参考](../../../irons_staff_models/README.md)
- [末影权杖配方/设计记录](../../ender_scepter/ender_scepter_recipe_ideas.md)
- [魔典法杖设计记录](../../evocation_staff/grimoire_staff_design.md)
- [验证与验收](../../../validation.md)
