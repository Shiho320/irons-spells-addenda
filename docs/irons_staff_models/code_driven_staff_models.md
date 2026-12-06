# 代码驱动法杖：`builtin/entity` 模型原理

> 以 Iron's Spells `1.21.1-3.16.3` 的 **Pyrium Staff（炽金魔杖，`pyrium_staff`）** 为样本，
> 拆解 `parent: "builtin/entity"` 的法杖是怎样从 item JSON、客户端扩展、BEWLR、ModelPart
> 到最终渲染的。
>
> 目标读者：准备把**花环手杖**等普通 3D JSON 法杖切换成代码驱动模型的开发者；
> 文中以已经完成切换的**末影权杖**作为混合方案实例。
> 文中的 Java 代码是**可落地的骨架/伪代码**，包名、类名和物品 ID 按本附属的习惯替换即可。
>
> 文中提到的 `models/...`、`textures/...`、`preview/...` 是本地生成的 Iron's 参考素材
> （运行 `python tools/extract_irons_staff_models.py`），版权归 Iron's Spells 作者，不随仓库分发。

## 0. 一句话结论

`parent: "builtin/entity"` 的 item JSON **不包含任何普通模型几何**。原版 `ItemRenderer`
发现这个 baked model 的 `isCustomRenderer()` 为 `true` 后，不再画 JSON 的 quad，而是从
`IClientItemExtensions#getCustomRenderer()` 取出一个 `BlockEntityWithoutLevelRenderer`（BEWLR），
把 `ItemStack`、`ItemDisplayContext`、`PoseStack`、`MultiBufferSource`、光照和 overlay 交给它。
真正的几何、贴图、发光、动画和手持变换全部在 BEWLR + 动态部件（`ModelPart` 或自定义网格）里完成。

Iron's 的 Pyrium Staff 是**混合式**实现：

- **杖身**：单独的 `item/generated` 烘焙模型 `item/pyrium_staff_haft`，提供平铺的杖身贴图与
  一整套 `display` 变换；
- **杖头/法球**：`ModelPart` 代码模型，分别用 `entityCutout` 和自定义 energy-swirl render type；
- **渲染器**：把杖身、杖头、法球叠在一起，并给法球做呼吸动画和全亮发光。

这条路线适合“静态主体 + 动态/发光部件”，也是末影权杖和花环手杖最现实的升级方向。

另一条常见分支是 **GeckoLib 的 `GeoItem` + `GeoItemRenderer`**：几何和骨骼写在 `.geo.json`，
动画写在 `.animation.json`，Java 侧只提供一个几乎空的 renderer。Hazennstuff 的**魔女之花法杖**
（`blossom_of_the_enchantress`）就是这条路线，而且它看起来纯静态——原因和对比见本文 **3.5 节**。

---

## 1. `builtin/entity` 是什么

### 1.1 普通 3D JSON 与 `builtin/entity` 的区别

| 项目 | 普通 3D JSON（静态法杖） | `builtin/entity`（Pyrium 风格） |
| --- | --- | --- |
| item JSON 内容 | `elements` + `textures` + `display` | 通常只有 `parent: "builtin/entity"` + `display` |
| 几何来源 | 模型 JSON 的 cuboid | Java 代码 / `ModelPart` / 额外 baked model |
| 贴图来源 | item 模型贴图 | 自定义 `RenderType` 绑定的独立贴图 |
| 动画/发光 | 基本做不了（只能靠贴图/附魔光效） | 可以逐帧变换、脉冲、全亮、粒子、状态切换 |
| 烘焙模型 | 普通 baked quads | `BakedModel.isCustomRenderer() == true` 的标记模型 |
| 客户端代码 | 只需注册手臂姿态 | 还需要 BEWLR、模型层、render type、额外模型注册 |
| 服务端安全 | 天然安全 | 渲染类必须全部放在 `client` 包，物品类只保留布尔标记 |

### 1.2 原版调用链

以 1.21.1 的 `ItemRenderer` 为准，关键顺序是：

1. `ItemModelShaper` 取到 `pyrium_staff` 的 baked model；
2. `ItemRenderer` 应用这个 baked model 的 `display`（“外层 display”，来自 `pyrium_staff.json`）；
3. `PoseStack` 平移 `(-0.5, -0.5, -0.5)`；
4. 如果 `bakedModel.isCustomRenderer()`：
   - 调用 `IClientItemExtensions.of(stack).getCustomRenderer()`；
   - 调用 `BlockEntityWithoutLevelRenderer#renderByItem(stack, context, pose, buffer, light, overlay)`；
   - **不再执行普通 quad 渲染**；
5. 自定义渲染器自己决定怎么画；
6. 最后 `PoseStack` 弹栈。

`parent: "builtin/entity"` 会解析成 `ModelBakery.BLOCK_ENTITY_MARKER`，它对应的 baked model
把 `isCustomRenderer()` 设为 `true`。所以：

> **真正让原版走自定义渲染器的是 `builtin/entity` + 已注册的 `IClientItemExtensions`；
> `Item#hasCustomRendering()` 不是原版渲染开关。**

Iron's 的 `StaffItem#hasCustomRendering()` 只是它自己的约定，用来在 `ClientSetup` 里过滤
“普通法杖”和“代码驱动法杖”，决定给哪把法杖挂哪个 client extension：

```java
// Iron's ClientSetup 的简化逻辑
event.registerItem(new ClientStaffItemExtensions(),
        ItemRegistry.getIronsItems().stream()
                .filter(holder -> holder.get() instanceof StaffItem staff
                        && !staff.hasCustomRendering())
                .toArray(Item[]::new));

event.registerItem(new PyriumStaffClientExtensions(), ItemRegistry.PYRIUM_STAFF.get());
```

因此，本附属给代码驱动法杖保留这个约定；末影权杖已按此实现：

```java
public class EnderScepter extends StaffItem {
    @Override
    public boolean hasCustomRendering() {
        return true; // 告诉 Iron's 的通用注册逻辑：不要给它挂普通 ClientStaffItemExtensions
    }
}
```

同时必须**单独注册**自己的 client extension（见第 4.5 节）。

---

## 2. Pyrium Staff 的组成

### 2.1 文件与类对照

| 角色 | 文件 / 类 |
| --- | --- |
| 物品类 | `io.redspace.ironsspellbooks.item.weapons.pyrium_staff.PyriumStaffItem` |
| item JSON（外壳） | `models/pyrium_staff.json` |
| client extension | `PyriumStaffClientExtensions extends ClientStaffItemExtensions` |
| 自定义渲染器 | `PyriumStaffRenderer extends BlockEntityWithoutLevelRenderer` |
| 杖身 baked model | `models/pyrium_staff_haft.json` |
| 杖身贴图 | `textures/pyrium_staff_haft.png`（32×32） |
| 杖头 ModelPart | `PyriumStaffHeadModel extends Model` |
| 杖头贴图 | `textures/pyrium_staff_head.png`（32×32） |
| 法球 ModelPart | `PyriumStaffOrbModel extends Model` |
| 法球贴图 | `textures/pyrium_staff_orb.png`（16×16） |
| 模型层/扩展/额外模型注册 | `io.redspace.ironsspellbooks.setup.ClientSetup` |

这些文件的原始版本由 `python tools/extract_irons_staff_models.py` 从 Iron's jar 生成到本目录（不随仓库分发）；
`PyriumStaffItem`、`PyriumStaffRenderer` 等类可从 Iron's jar
用 `javap` 查看签名和字节码，本文只提炼原理。

### 2.2 item JSON：只负责“外壳”和 `display`

`models/pyrium_staff.json`：

```json
{
  "parent": "builtin/entity",
  "display": {
    "thirdperson_righthand": { "translation": [0, 0, -0.25] },
    "firstperson_righthand": {
      "translation": [1.5, 0, -4.75],
      "rotation": [-17.5, 0, 0]
    },
    "gui": {
      "rotation": [-25, -15, 0],
      "translation": [0.75, 0.5, 0],
      "scale": [0.6, 0.6, 0.6]
    }
  }
}
```

- 没有 `elements`；
- 没有自己的 `textures`；
- `display` 会由 `ItemRenderer` 应用在**整个物品**上；
- 它是“外层取景”，不负责具体几何。

### 2.3 杖身：一个单独的 `item/generated` 模型

`models/pyrium_staff_haft.json` 的 `parent` 是
`minecraft:item/generated`，贴图是 `textures/pyrium_staff_haft.png`。

它有自己的 `display`，例如：

```json
{
  "thirdperson_righthand": {
    "rotation": [0, -90, 45],
    "translation": [0, -1, 2],
    "scale": [1.7, 1.7, 0.85]
  },
  "firstperson_righthand": {
    "rotation": [0, -90, 25],
    "translation": [1.13, 0, 1.13],
    "scale": [1.7, 1.7, 0.85]
  },
  "gui": { "scale": [2, 2, 1] }
}
```

渲染器在画杖头/法球时会手动应用这一组变换，这样三部分能对齐。

> 这个 haft 模型不是普通物品的 item model，它是给 BEWLR 用的“子模型”。
> 因为它没有被任何 item JSON 引用，Iron's 在 `ModelEvent.RegisterAdditional` 里
> 显式注册 `item/pyrium_staff_haft`，否则 `ModelManager.getModel(...)` 会找不到它。

### 2.4 client extension：只多一个 `getCustomRenderer`

```java
public class PyriumStaffClientExtensions extends ClientStaffItemExtensions {
    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        return new PyriumStaffRenderer(
                Minecraft.getInstance().getItemRenderer(),
                Minecraft.getInstance().getEntityModels());
    }
}
```

- 继承 `ClientStaffItemExtensions`，自动获得 Iron's 的 `StaffArmPose.STAFF_ARM_POSE` 手臂姿态；
- 重写 `getCustomRenderer()`，返回自己的 BEWLR；
- Iron's 这里每次调用都 `new` 一个 renderer（实现简单但不省事）；我们自己的实现建议**懒加载并缓存**，
  避免每帧重新查模型/烘焙层：

```java
private BlockEntityWithoutLevelRenderer renderer;

@Override
public BlockEntityWithoutLevelRenderer getCustomRenderer() {
    if (renderer == null) {
        Minecraft mc = Minecraft.getInstance();
        renderer = new EnderScepterRenderer(mc.getItemRenderer(), mc.getEntityModels());
    }
    return renderer;
}
```

### 2.5 自定义渲染器

`PyriumStaffRenderer` 的构造器：

- 调用 `super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), modelSet)`；
- 用 `ModelManager.getModel(ModelResourceLocation.standalone(id("item/pyrium_staff_haft")))`
  取出杖身 baked model；
- 用 `modelSet.bakeLayer(PyriumStaffHeadModel.LAYER_LOCATION)` 烘焙杖头；
- 用 `modelSet.bakeLayer(PyriumStaffOrbModel.LAYER_LOCATION)` 烘焙法球。

`renderByItem` 的关键顺序（对照字节码）：

```java
@Override
public void renderByItem(ItemStack stack, ItemDisplayContext context,
                         PoseStack pose, MultiBufferSource buffer,
                         int light, int overlay) {
    pose.pushPose();
    pose.translate(0.5, 0.5, 0.5); // 抵消 ItemRenderer 的 -0.5

    if (context == ItemDisplayContext.GUI) {
        Lighting.setupForEntityInInventory();
        render(stack, context, pose, buffer, 15728880, OverlayTexture.NO_OVERLAY, false);
        Minecraft.getInstance().renderBuffers().bufferSource().endBatch();
        Lighting.setupFor3DItems();
    } else {
        boolean leftHand = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
        render(stack, context, pose, buffer, light, overlay, leftHand);
    }

    pose.popPose();
}
```

`render(...)` 里做了三件事：

1. **杖身**：
   `itemRenderer.render(stack, context, leftHand, pose, buffer, light, overlay, haftModel)`。
2. **杖头**：
   - 取出 `haftModel.getTransforms().getTransform(context)`；
   - 用 `applyTransform(...)`（等价于 `ItemTransform.apply(leftHand, pose)`）应用杖身变换；
   - 再旋转 `Z 135°`、`Y -90°`、平移 `(0, -0.3984375, 0)`、缩放 `0.5`；
   - 用 `ItemRenderer.getFoilBufferDirect(buffer, headModel.renderType(), false, stack.hasFoil())`
     画杖头，保留附魔光效。
3. **法球**：
   - 继续平移 `(0, -0.296875, 0)`；
   - 根据玩家 `tickCount + partialTick` 做呼吸缩放（约 ±4%）和上下浮动；
   - 用 `buffer.getBuffer(orbModel.renderType())` 以全亮 `15728880` 画法球。

`applyTransform` 就是手动复制 `ItemTransform` 的“平移 → 旋转 → 缩放”，并处理左手镜像。
如果使用的是 1.21.1 的 `ItemTransform`，可以直接用 `transform.apply(leftHand, pose)`。

### 2.6 杖头/法球模型

| 项目 | 杖头 `PyriumStaffHeadModel` | 法球 `PyriumStaffOrbModel` |
| --- | --- | --- |
| 基类 | `net.minecraft.client.model.Model` | `Model` |
| `ModelLayerLocation` | `pyrium_staff_head#main` | `pyrium_staff_orb#main` |
| 贴图 | `textures/item/pyrium_staff_head.png` | `textures/item/pyrium_staff_orb.png` |
| `LayerDefinition` 尺寸 | 32×32 | 16×16 |
| 几何 | 根方块 + 3 根旋转的 fore-spike | 3 层嵌套立方体（约 3/2/1 大小） |
| `renderType()` | `RenderType.entityCutout(TEXTURE)` | `RenderHelper.CustomerRenderType.PYRIUM_STAFF_ORB` |
| 渲染特点 | 实体裁切，支持附魔光效 | 自定义 energy-swirl render type，全亮，呼吸动画 |

`ModelPart` 的 UV 是**像素坐标**，和 item JSON 的 0–16 UV grid 不是一套：

```java
CubeListBuilder.create()
        .texOffs(0, 0)
        .addBox(-1.0F, -1.0F, -1.5F, 2.0F, 1.0F, 3.0F, new CubeDeformation(0.0F));

LayerDefinition.create(mesh, 32, 32); // textureWidth, textureHeight
```

`ModelPart.render(pose, buffer, light, overlay, color)` 的 `color` 一般传 `-1`（ARGB 白）。

---

## 3. 为什么 Pyrium 要“杖身 + 杖头 + 法球”三件套

因为它同时要满足：

1. **杖身很长**，用一张 `item/generated` 平铺贴图就够了，没必要做厚几何；
2. **杖头是 3D 的**，用 `ModelPart` 方便调整方块和旋转；
3. **法球要发光/呼吸**，必须每帧改 PoseStack，普通 baked model 做不到；
4. **三部分要共用同一套手持取景**，所以杖头/法球手动套用杖身模型的 `ItemTransform`。

这也是最适合末影权杖/花环手杖的混合方案：

- 把静态的杖身、藤蔓、木纹保留为 baked JSON 子模型；
- 把需要动/发光的杖头晶体、末影之眼、花环中心做成 `ModelPart`；
- 用 BEWLR 把两者组合。

---

## 3.5 另一条路线：Hazennstuff 的魔女之花法杖（GeckoLib GeoItem）

> 样本：`hazennstuff:blossom_of_the_enchantress`
> （Blossom of the Enchantress / 魔女之花），来自 `hazennstuff-1.4.0.14.jar`。
> 它同样是 `parent: builtin/entity`、看起来纯静态，但**没有手写 BEWLR**，
> 而是走 GeckoLib 的 `GeoItem` + `GeoItemRenderer`。
> 以下结论来自 `libs/hazennstuff-1.4.0.14.jar` 的 class 字节码与 `geo/`、`models/`、贴图资源；
> Hazen 的素材没有复制进本目录，只引用路径。

### 3.5.1 代码与资源组成

| 角色 | 文件 / 类 |
| --- | --- |
| 物品类 | `net.hazen.hazennstuff.Item.Staves.Generic.BlossomOfTheEnchantress.BlossomOfTheEnchantress` |
| item JSON（外壳） | `assets/hazennstuff/models/item/blossom_of_the_enchantress.json` |
| GeckoLib 渲染器 | `BlossomOfTheEnchantressRenderer extends GeoItemRenderer<BlossomOfTheEnchantress>` |
| GeckoLib 模型 | `BlossomOfTheEnchantressModel extends DefaultedItemGeoModel<BlossomOfTheEnchantress>` |
| 几何 | `assets/hazennstuff/geo/item/staves/blossom_of_the_enchantress.geo.json` |
| 贴图 | `assets/hazennstuff/textures/item/staves/blossom_of_the_enchantress.png`（128×128） |
| 动画资源 | `irons_spellbooks:animations/wizard_armor_animation.json`（不是魔女之花自己的动画） |
| 动画控制器 | 构造器里创建，但 `registerControllers` 是空的 |

item JSON：

```json
{
  "parent": "builtin/entity",
  "texture_size": [128, 128],
  "display": {
    "gui": {
      "rotation": [90, -135, 90],
      "translation": [-1.5, -1, 0],
      "scale": [0.35, 0.35, 0.35]
    }
  }
}
```

Geo 模型是 128×128、**55 根骨骼**的花/叶/杖头层级（`handle`、`staffHead`、`flower`、
`petals*`、`leaves` 等），适合做细碎的花瓣摆动，但目前没有实际动画。

### 3.5.2 它怎么接到 `builtin/entity` 上

`BlossomOfTheEnchantress` 的继承关系是：

```java
public class BlossomOfTheEnchantress extends StaffItem implements GeoItem {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final AnimationController<BlossomOfTheEnchantress> animationController =
            new AnimationController<>(this, "controller", 0, this::predicate);

    @Override
    public void registerControllers(ControllerRegistrar registrar) {
        // 当前为空：controller 没有注册，所以不会播动画
    }

    @Override
    public void createGeoRenderer(Consumer<GeoRenderProvider> consumer) {
        consumer.accept(new GeoRenderProvider() {
            private BlossomOfTheEnchantressRenderer renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getGeoItemRenderer() {
                if (renderer == null) {
                    renderer = new BlossomOfTheEnchantressRenderer();
                }
                return renderer;
            }
        });
    }
}
```

调用链和 Pyrium 不同：

1. item JSON 的 `parent: builtin/entity` 仍让原版 `ItemRenderer` 走 `BEWLR` 路径；
2. 但物品**没有注册自己的 `IClientItemExtensions`**，所以 `getCustomRenderer()` 返回 NeoForge 的
   **默认 BEWLR**（`IClientItemExtensions.DEFAULT` → `ItemRenderer.getBlockEntityRenderer()`）；
3. GeckoLib 的 `BlockEntityWithoutLevelRendererMixin` 注入默认 BEWLR 的 `renderByItem`：
   - 读取 `GeoRenderProvider.of(stack)`；
   - 调用它的 `getGeoItemRenderer().renderByItem(...)`；
   - `CallbackInfo.cancel()` 掉默认实现；
4. `GeoRenderProvider` 来自 `GeoItem` 的 `createGeoRenderer`，最终返回
   `BlossomOfTheEnchantressRenderer`；
5. `GeoItemRenderer extends BlockEntityWithoutLevelRenderer`，由 GeckoLib 负责几何、GUI 光照、
   手持变换和（如果有 controller 的）动画。

所以它**不需要**：

- `RegisterClientExtensionsEvent` 手动注册 renderer；
- `EntityRenderersEvent.RegisterLayerDefinitions`；
- `ModelEvent.RegisterAdditional` 子模型；
- 手写 `Lighting.setupForEntityInInventory()` / `endBatch()` / `ItemTransform` 逻辑。

它仍然需要：

- `parent: builtin/entity`；
- 实现 `GeoItem` 并提供 `GeoRenderProvider`；
- `.geo.json`、贴图、`DefaultedItemGeoModel`；
- 如果要动画，还要注册 controller 和有效的 animation JSON。

另外，`BlossomOfTheEnchantress` **没有重写** `hasCustomRendering()`，所以 Iron's 的通用
`ClientStaffItemExtensions` 仍然会生效，手臂姿态不需要额外处理；这和 Pyrium（重写为 true、
单独注册 `PyriumStaffClientExtensions`）正好相反。

### 3.5.3 为什么它看起来是纯静态

这是这次对比里最重要的发现：

- `BlossomOfTheEnchantress` 构造器里创建了 `IDLE_ANIMATION = RawAnimation.begin().thenLoop("idle")`
  和 `animationController`，但 `registerControllers` **直接 `return`，没有把 controller 加进去**；
- 因此 `predicate(...)` 永远不会被调用，`idle` 动画不会播放；
- 资源里没有 `blossom_of_the_enchantress.animation.json`；
- `BlossomOfTheEnchantressModel.getAnimationResource(...)` 返回的是
  `irons_spellbooks:animations/wizard_armor_animation.json`，不是法杖自己的动画；
- 结果就是 `GeoItemRenderer` 用 `.geo.json` 的默认姿势渲染，看起来完全静态。

White Lily 的 `white_lily_staff` 也是同样的模式：12 根骨骼、128×128 贴图、`registerControllers`
为空、`getAnimationResource` 指向 Iron's 的 wizard armor 动画。可见这不是一次偶然：
**GeckoLib 可以只作为“复杂 JSON 模型的渲染器”使用，不注册 controller 就是静态模型。**

如果想让魔女之花真正动起来，需要：

1. 在 `registerControllers` 里 `registrar.addAnimationController(animationController);`；
2. 增加 `animations/item/staves/blossom_of_the_enchantress.animation.json`，里面至少有 `idle`；
3. 把 `getAnimationResource` 从 Iron's 的 wizard armor 动画改成自己的动画路径；
4. 确认 `IDLE_ANIMATION` 的名字和 animation JSON 里的动画名一致。

### 3.5.4 与 Pyrium Staff 的异同

| 维度 | Pyrium Staff | 魔女之花（Blossom of the Enchantress） |
| --- | --- | --- |
| item JSON | `builtin/entity` + display | `builtin/entity` + display + `texture_size` |
| 自定义渲染入口 | 显式 `PyriumStaffClientExtensions#getCustomRenderer()` | `GeoItem` + `GeoRenderProvider`，由 GeckoLib mixin 接管默认 BEWLR |
| 渲染器 | 手写 `PyriumStaffRenderer extends BEWLR` | `BlossomOfTheEnchantressRenderer extends GeoItemRenderer`（几乎空构造器） |
| 几何来源 | 手写 `ModelPart` 杖头/法球 + `item/generated` 杖身 | 128×128 `.geo.json`，55 根骨骼 |
| 动画 | 手写 orb 呼吸/上下浮动 | 目前没有：controller 未注册，也没有自己的 animation JSON |
| 贴图 | haft 32×32 + head 32×32 + orb 16×16 | 单张 128×128 贴图 |
| render type | head `entityCutout`，orb 自定义 energy-swirl | GeckoLib 默认 render type，无自定义发光层 |
| 变换 | 外层 display + haft display + 手写 `ItemTransform`/固定旋转 | GeckoLib `GeoItemRenderer` 处理模型变换，item JSON 只负责外层取景 |
| 注册 | client extension + layer definitions + additional haft model | 无显式注册；GeckoLib mixin + GeoItem 资源 |
| 与 Iron's 手臂姿态 | 重写 `hasCustomRendering`，单独注册扩展 | 未重写，走通用 `ClientStaffItemExtensions` |
| 依赖 | 原版/NeoForge BEWLR，无 GeckoLib | 需要 GeckoLib |
| 代码量 | 较多，完全可控 | 很少，渲染交给 GeckoLib |
| 适合 | 程序化发光/脉冲、简单几何、想减少依赖 | 复杂骨骼层级、Blockbench GeckoLib 工作流、可动画模型 |

**共同点：**

- 都用 `builtin/entity` 让原版进入自定义渲染路径；
- item JSON 都不含实际几何，只有 `display`（魔女之花多一个 `texture_size` 提示）；
- 物品逻辑仍然是 Iron's `StaffItem`，属性/施法不受影响；
- 渲染类/资源都在客户端，专用服务器不加载；
- 都通过“代码/资源驱动的模型”避开普通 JSON 的静态限制。

**关键差异：**

- Pyrium 是**自己实现 BEWLR**；魔女之花是**GeckoLib 实现 BEWLR，自己只提供 GeoItem 和资源**。
- Pyrium 的几何是 Java `ModelPart` + baked haft；魔女之花的几何是 `.geo.json` 骨骼模型。
- Pyrium 的动态来自手写代码；魔女之花的“动态能力”来自 GeckoLib，但当前没有注册 controller，
  所以实际上是静态的。
- Pyrium 需要显式注册三件事；魔女之花几乎零注册，代价是依赖 GeckoLib 和 Geo 资源格式。

### 3.5.5 对末影权杖/花环手杖的启示

1. **如果只是静态模型**：普通 3D JSON 仍然最省事；如果模型骨骼层级很复杂（比如花环的 201 个元素），
   GeckoLib 的 `.geo.json` 反而比手写 `ModelPart` 更适合组织层级，但转换工作量要单独评估。
2. **如果要动画**：GeckoLib 路线更合适——几何/骨骼/动画都能在 Blockbench 的 GeckoLib 插件里完成，
   Java 侧只需要 `GeoItem` + `GeoItemRenderer` + `getAnimationResource`，不用手写动画数学。
3. **如果只是末影之眼的呼吸发光/法球脉冲**：Pyrium 式 BEWLR 更直接，不需要引入 Geo 模型和动画资源，
   也不需要依赖 GeckoLib 的渲染管线。
4. **不要误以为“用了 GeoItem 就会动”**：魔女之花和 White Lily 都是反例；`registerControllers` 为空
   就是静态。想动画必须注册 controller、提供有效 animation JSON，并让 `getAnimationResource` 指向它。
5. **如果走 GeckoLib 路线**：
   - item class 同时 `extends StaffItem implements GeoItem`；
   - 实现 `createGeoRenderer` 并在内部缓存 `GeoRenderProvider`；
   - 写一个几乎空的 `GeoItemRenderer` 子类 + `DefaultedItemGeoModel` 子类；
   - 准备 `.geo.json`、128×128 或 64×64 贴图、`display` 写在 `builtin/entity` item JSON 里；
   - 不需要 `hasCustomRendering()`（除非你要像 Pyrium 一样排除 Iron's 通用扩展）；
   - 如果要动画，注册 controller 并提供自己的 animation JSON；
   - 静态模型不要注册 controller。
6. **如果走 Pyrium 式 BEWLR 路线**：
   - 需要显式 client extension、layer definitions、additional model；
   - 自己处理 GUI 光照、左右手、附魔光效、发光 render type；
   - 适合简单几何和程序化效果。

> 一句话总结：Pyrium 是“自己写 BEWLR”，魔女之花是“让 GeckoLib 写 BEWLR”；
> 两者都靠 `builtin/entity` 进入自定义渲染。魔女之花看起来静态，不是 GeckoLib 不工作，
> 而是 `registerControllers` 为空、没有自己的 animation JSON，controller 根本没有注册。

---

## 4. 在 addon 里落地的文件结构

> 下面是通用骨架（用 `ModelPart` 演示层注册）；本附属实际的末影权杖使用 **baked body +
> 自定义 Eye 网格**，没有注册模型层，具体实现见 5.2 节。花环手杖则仍使用 baked body + 晶体网格。

以末影权杖为例，建议新增：

```
src/main/java/com/ironpatch/ironsspells/
├── item/
│   └── EnderScepter.java                         # StaffItem，hasCustomRendering() = true
└── client/
    ├── EnderScepterClientExtensions.java         # extends ClientStaffItemExtensions
    ├── EnderScepterRenderer.java                 # extends BlockEntityWithoutLevelRenderer
    └── model/
        ├── EnderScepterHeadModel.java            # ModelPart
        └── EnderScepterOrbModel.java             # ModelPart（可选）

src/main/resources/assets/irons_spells_addenda/
├── models/item/
│   ├── ender_scepter.json                        # parent: builtin/entity + display
│   └── ender_scepter_haft.json                   # 可选：静态杖身 baked model
└── textures/item/
    ├── ender_scepter_head.png                    # 32×32
    ├── ender_scepter_orb.png                     # 16×16
    └── ender_scepter_haft.png                    # 杖身贴图
```

### 4.1 物品类

```java
public class EnderScepter extends StaffItem {
    public EnderScepter(Properties properties) {
        super(properties);
    }

    @Override
    public boolean hasCustomRendering() {
        return true;
    }
}
```

> 如果继承的不是 Iron's `StaffItem`，就不需要 `hasCustomRendering()`；
> 原版真正依赖的是 `builtin/entity` 模型和 `IClientItemExtensions`。

### 4.2 client extension

```java
public class EnderScepterClientExtensions extends ClientStaffItemExtensions {
    private BlockEntityWithoutLevelRenderer renderer;

    @Override
    public BlockEntityWithoutLevelRenderer getCustomRenderer() {
        if (renderer == null) {
            Minecraft mc = Minecraft.getInstance();
            renderer = new EnderScepterRenderer(mc.getItemRenderer(), mc.getEntityModels());
        }
        return renderer;
    }
}
```

### 4.3 渲染器骨架

```java
public class EnderScepterRenderer extends BlockEntityWithoutLevelRenderer {
    private final ItemRenderer itemRenderer;
    private final BakedModel haftModel;
    private final EnderScepterHeadModel headModel;
    private final EnderScepterOrbModel orbModel;

    public EnderScepterRenderer(ItemRenderer itemRenderer, EntityModelSet modelSet) {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), modelSet);
        this.itemRenderer = itemRenderer;
        this.haftModel = Minecraft.getInstance().getModelManager().getModel(
                ModelResourceLocation.standalone(IronsSpellsAddenda.id("item/ender_scepter_haft")));
        this.headModel = new EnderScepterHeadModel(
                modelSet.bakeLayer(EnderScepterHeadModel.LAYER_LOCATION));
        this.orbModel = new EnderScepterOrbModel(
                modelSet.bakeLayer(EnderScepterOrbModel.LAYER_LOCATION));
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context,
                             PoseStack pose, MultiBufferSource buffer,
                             int light, int overlay) {
        pose.pushPose();
        pose.translate(0.5, 0.5, 0.5);

        if (context == ItemDisplayContext.GUI) {
            Lighting.setupForEntityInInventory();
            render(stack, context, pose, buffer, 15728880, OverlayTexture.NO_OVERLAY, false);
            Minecraft.getInstance().renderBuffers().bufferSource().endBatch();
            Lighting.setupFor3DItems();
        } else {
            boolean leftHand = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                    || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
            render(stack, context, pose, buffer, light, overlay, leftHand);
        }

        pose.popPose();
    }

    private void render(ItemStack stack, ItemDisplayContext context,
                        PoseStack pose, MultiBufferSource buffer,
                        int light, int overlay, boolean leftHand) {
        // 1) 静态杖身
        itemRenderer.render(stack, context, leftHand, pose, buffer, light, overlay, haftModel);

        // 2) 杖头 + 法球共用同一组内部变换
        pose.pushPose();
        ItemTransform transform = haftModel.getTransforms().getTransform(context);
        if (transform != ItemTransform.NO_TRANSFORM) {
            transform.apply(leftHand, pose);
        }
        pose.mulPose(Axis.ZP.rotationDegrees(135.0F));
        pose.mulPose(Axis.YP.rotationDegrees(-90.0F));
        pose.translate(0.0F, -0.3984375F, 0.0F);
        pose.scale(0.5F, 0.5F, 0.5F);

        headModel.renderToBuffer(
                pose,
                ItemRenderer.getFoilBufferDirect(buffer, headModel.renderType(), false, stack.hasFoil()),
                light, overlay, -1);

        // 3) 发光法球：在杖头同一坐标系里继续下移、呼吸缩放
        pose.translate(0.0F, -0.296875F, 0.0F);

        float ticks = (Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true)
                + (Minecraft.getInstance().player == null ? 0 : Minecraft.getInstance().player.tickCount))
                * 0.75F;
        float pulse = 1.0F + 0.04F * (Mth.sin(ticks * 0.5F) + Mth.sin(ticks * 3.0F)) * 0.5F;
        pose.translate(0.0F, Mth.sin(ticks * 0.3F) / 32.0F, 0.0F);
        pose.scale(pulse, pulse, pulse);

        orbModel.renderToBuffer(
                pose,
                buffer.getBuffer(orbModel.renderType()),
                15728880, overlay, -1);
        pose.popPose();
    }
}
```

> 上面的 `135° / -90° / -0.3984375 / -0.296875` 是从 Pyrium 的字节码里读出来的；
> 换成末影权杖时不要照抄，按你自己的部件坐标重新确定。

### 4.4 `ModelPart` 模型骨架

```java
public class EnderScepterHeadModel extends Model {
    public static final ResourceLocation TEXTURE =
            ResourceLocation.fromNamespaceAndPath(IronsSpellsAddenda.MOD_ID, "textures/item/ender_scepter_head.png");
    public static final ModelLayerLocation LAYER_LOCATION =
            new ModelLayerLocation(IronsSpellsAddenda.id("ender_scepter_head"), "main");

    private final ModelPart root;

    public EnderScepterHeadModel(ModelPart root) {
        super(RenderType::entityCutout);
        this.root = root;
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("base",
                CubeListBuilder.create()
                        .texOffs(0, 0)
                        .addBox(-2.0F, 0.0F, -2.0F, 4.0F, 4.0F, 4.0F, new CubeDeformation(0.0F)),
                PartPose.offset(0.0F, 0.0F, 0.0F));
        return LayerDefinition.create(mesh, 32, 32);
    }

    @Override
    public RenderType renderType() {
        return RenderType.entityCutout(TEXTURE);
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer,
                               int light, int overlay, int color) {
        root.render(pose, buffer, light, overlay, color);
    }
}
```

法球模型同理，只是 `LayerDefinition.create(mesh, 16, 16)`、贴图换成 16×16，并换一个发光
`RenderType`。如果不想自己写 render type，先用 `RenderType.entityTranslucent(TEXTURE)` +
全亮光照也能得到“半透明发光”的近似效果；要真正像 Pyrium 那样有能量旋涡，就需要自定义
`RenderType`（参照 Iron's 的 `RenderHelper.CustomerRenderType.PYRIUM_STAFF_ORB`）。

### 4.5 注册三件事

```java
@EventBusSubscriber(modid = IronsSpellsAddenda.MOD_ID,
        bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class EnderScepterClientSetup {
    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(EnderScepterHeadModel.LAYER_LOCATION,
                EnderScepterHeadModel::createBodyLayer);
        event.registerLayerDefinition(EnderScepterOrbModel.LAYER_LOCATION,
                EnderScepterOrbModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void specialModels(ModelEvent.RegisterAdditional event) {
        // 杖身模型没有被任何 item JSON 引用，必须显式注册，否则 getModel() 找不到
        event.register(ModelResourceLocation.standalone(
                IronsSpellsAddenda.id("item/ender_scepter_haft")));
    }

    @SubscribeEvent
    public static void clientExtensions(RegisterClientExtensionsEvent event) {
        event.registerItem(new EnderScepterClientExtensions(), ModItems.ENDER_SCEPTER.get());
    }
}
```

注册顺序上注意：

1. `RegisterLayerDefinitions` 必须在渲染器构造之前完成；
2. `ModelEvent.RegisterAdditional` 必须在 `ModelManager.getModel(...)` 之前完成；
3. `getCustomRenderer()` 是懒加载的，真正调用发生在第一次渲染时，所以构造器里做
   `bakeLayer` / `getModel` 是安全的；
4. 不要把 `EnderScepterClientExtensions`、`EnderScepterRenderer`、`ModelPart` 类放在 common 包，
   否则专用服务器可能尝试加载客户端类。

> 本附属当前的 `ClientSetup` 是**手动**注册 client extension 的（不像 Iron's 那样按
> `hasCustomRendering()` 自动过滤）。神圣十字和普通法杖共用 `ClientStaffItemExtensions`，
> 花环手杖/落樱手杖用 `WreathStaffClientExtensions`，末影权杖用 `EnderScepterClientExtensions`。
> 切换某把法杖时，记得把它从通用 `event.registerItem(staffPose, ...)` 列表里移除，再单独注册
> 它自己的 `ClientStaffItemExtensions` 子类；否则两套扩展可能同时挂上，手臂姿态/渲染器行为会不确定。

### 4.6 item JSON 与子模型 JSON

`ender_scepter.json`：

```json
{
  "parent": "builtin/entity",
  "display": {
    "gui": {
      "rotation": [-13, 128, 65],
      "translation": [0.75, 0.5, 0],
      "scale": [0.75, 0.75, 0.75]
    },
    "thirdperson_righthand": { "translation": [0, 3, 1.25] },
    "firstperson_righthand": { "translation": [1.5, 0, -2.75] },
    "ground": { "translation": [0, 9.5, 0], "scale": [0.5, 0.5, 0.5] },
    "fixed": { "translation": [0, 1.75, -0.75], "scale": [0.55, 0.55, 0.55] }
  }
}
```

静态杖身 `ender_scepter_haft.json`：

```json
{
  "parent": "minecraft:item/generated",
  "textures": { "layer0": "irons_spells_addenda:item/ender_scepter_haft" },
  "display": {
    "thirdperson_righthand": {
      "rotation": [0, -90, 45],
      "translation": [0, -1, 2],
      "scale": [1.7, 1.7, 0.85]
    }
  }
}
```

> `ender_scepter.json` 的 `display` 管“整个物品”的取景；`ender_scepter_haft.json` 的 `display`
> 管“杖身/杖头/法球内部”的取景。两者会叠加，必须一起调，不能只改一个。

---

## 5. 混合方案实例与花环手杖迁移

### 5.1 先判断是否真的需要

| 需求 | 建议 |
| --- | --- |
| 只是静态造型，没有动画/发光 | **继续用普通 3D JSON**；代码驱动只会增加复杂度和风险 |
| 末影之眼要呼吸发光、法球要旋转 | 用 Pyrium 式 BEWLR + 动态部件；末影权杖已按此实现 |
| 花环中心晶体要脉冲/变色，藤蔓要静态 | 混合：藤蔓/木杖保留 baked JSON，晶体/花心用动态部件 |
| 要做状态切换（充能/激活/皮肤） | BEWLR 更合适；可以按 `ItemStack` 组件切换模型/贴图 |

### 5.2 末影权杖：已完成的混合切换

0.4.0 的末影权杖已经按本节的混合方案落地，可以作为后续法杖的模板：

| 层 | 实现 |
| --- | --- |
| 外壳 | `assets/.../models/item/ender_scepter.json`：`parent: "builtin/entity"`，只有 `display` |
| 静态主体 | `ender_scepter_body.json`：44 个长方体元素，32×32 贴图，总长约 **40.41** 模型单位、握把约 1.52；没有 `display` |
| BEWLR | `EnderScepterRenderer`：`ItemRenderer.render(..., bodyModel)` 画主体，再画代码驱动的浮动 Eye |
| 动态眼睛 | `EnderScepterEyeModel`：自定义 3×3×3 网格 + 16×16 `ender_scepter_eye.png`，partial tick 只驱动 Y 轴上下浮动（±0.4 单位），全亮 `0xF000F0` |
| 客户端入口 | `EnderScepterClientExtensions extends ClientStaffItemExtensions`，缓存 BEWLR；`EnderScepter#hasCustomRendering()` 返回 `true` |
| 注册 | `ModelEvent.RegisterAdditional` 注册 body；`RegisterClientExtensionsEvent` 注册自定义扩展；不需要模型层（Eye 是自定义网格） |
| 取景 | 外壳 `display` 沿用 `ice_staff` 的手部/地面/固定视角，GUI 缩放 `0.72` 并居中，图标长度接近其他法杖 |

实现时最容易踩的三个点：

1. **body 不要再带 `display`**：外层 shell 已经应用了 `display`，body 如果重复带取景会二次变换；
2. **nested `ItemRenderer.render` 的 -0.5**：BEWLR 先 `translate(0.5, 0.5, 0.5)` 抵消原版平移，
   body 由 `ItemRenderer.render` 再抵消一次；画 Eye 前再 `translate(-0.5, -0.5, -0.5)`，
   让 Eye 和 body 回到同一套 item-model 坐标；
3. **Eye 的位置按模型单位走**：Eye 中心 `(8, 22.3, 8)`，托座口沿在 `y=20.0`，所以眼睛底部
   离托座约 0.8 单位；渲染时除以 16 转成 block 单位，`PoseStack.scale(1/16)` 后再画 ±1.5 的立方体。

末影权杖最终没有把 body 也拆成 `ModelPart`：44 个元素用 baked JSON 更省事，只有眼睛需要逐帧
变换和全亮，正好落在混合方案的分界线上。花环手杖如果以后要做晶体脉冲，可以沿用同样的
“body baked + 动态部件代码绘制”结构。

### 5.3 花环手杖迁移建议

花环手杖是 201 元素、128×128 图集的 Blockbench 模型。把它全部拆成 `ModelPart` 很费劲，
更现实的是：

- **藤蔓、木杖、花环主体**：保持现有的 baked JSON（作为 `wreath_staff_body.json` / haft 子模型）；
- **环心晶体、发光花苞**：拆成 1–2 个 `ModelPart`，做脉冲/旋转/发光；
- 用 BEWLR 把 body 和动态部件组合，保留原来的 `display` 和手部姿态。

如果花环手杖没有动态需求，**不要迁移**：201 元素的普通 JSON 已经能正常渲染，改代码驱动
只会引入模型层注册、额外模型、GUI 光照等一堆新问题。

### 5.4 迁移检查清单

- [ ] item class 的 `hasCustomRendering()` 返回 `true`（如果继承 Iron's `StaffItem`）
- [ ] item JSON 的 `parent` 改成 `builtin/entity`，且保留 `display`
- [ ] 自定义 client extension 继承 `ClientStaffItemExtensions`（保留手臂姿态）
- [ ] `getCustomRenderer()` 懒加载并缓存 renderer
- [ ] 若动态部件用 `ModelPart`，层都在 `RegisterLayerDefinitions` 注册；自定义网格则不需要
- [ ] 所有不被 item JSON 引用的子模型都在 `ModelEvent.RegisterAdditional` 注册
- [ ] `renderByItem` 处理 GUI 光照、`endBatch()`、`setupFor3DItems()`
- [ ] 左手 `ItemDisplayContext` 传对 `leftHand`
- [ ] 杖头/法球正确套用 body/haft 的 `ItemTransform`
- [ ] 附魔光效使用 `getFoilBufferDirect`
- [ ] 发光部件使用全亮光照（`0xF000F0` / `15728880`）
- [ ] 动画使用 partial tick，不依赖固定帧率
- [ ] 渲染类只在 `client` 包，专用服务器不加载
- [ ] 缓存 renderer/model，避免每帧 `new` 或 `bakeLayer`

---

## 6. 常见坑

1. **只改 `parent: builtin/entity`，不注册 `getCustomRenderer`**：
   原版找不到渲染器，物品通常直接不显示或报错。
2. **注册了 `getCustomRenderer`，但没有 `builtin/entity`**：
   `BakedModel.isCustomRenderer()` 为 false，原版继续画普通几何；你自定义的 renderer 根本不会被调用。
3. **`hasCustomRendering()` 和 client extension 混淆**：
   前者只是 Iron's 的注册过滤约定；后者才是原版实际使用的入口。
4. **GUI 发黑/发灰**：
   没做 `Lighting.setupForEntityInInventory()` + 全亮，或者没有 `endBatch()`。
5. **GUI 渲染污染后续物品**：
   自定义 render type 的 batch 没有 flush，或者光照状态没恢复 `setupFor3DItems()`。
6. **左手方向反了**：
   `FIRST_PERSON_LEFT_HAND` / `THIRD_PERSON_LEFT_HAND` 要传 `leftHand=true` 给
   `ItemRenderer.render` 和 `ItemTransform.apply`。
7. **杖头和杖身错位**：
   只应用了外层 `display`，没有应用 haft/body 子模型的 `ItemTransform`；或者反过来重复应用。
8. **模型层未注册**：
   `bakeLayer` 抛 “No model for layer …”，或渲染器构造时崩溃。
9. **额外模型未注册**：
   `ModelManager.getModel(...)` 返回 missing model，杖身变成紫黑方块/不显示。
10. **`ModelPart` 的 UV 当成 item JSON 的 0–16 用**：
    `ModelPart` 的 `texOffs`/`addBox` 是像素坐标；`LayerDefinition` 的宽高要和贴图一致。
11. **每个物品都 new 一个 renderer**：
    Iron's 的 Pyrium 实现每次 `getCustomRenderer` 都 new；我们应缓存，避免反复烘焙层/查模型。
12. **把渲染类放进 common**：
    专用服务器加载时可能触发客户端类，导致崩溃。
13. **动画用 `System.currentTimeMillis()`**：
    应该用 `tickCount + partialTick`，否则暂停/低帧率会跳变。
14. **发光部件没有全亮光照**：
    在世界里会跟随环境光变暗；要用 `15728880`，并确保 render type 不写死光照。

---

## 7. 与普通 JSON 的取舍

- **普通 JSON**：简单、稳定、Blockbench 直接迭代、自动处理 GUI/手持；
  适合 90% 的静态法杖。
- **`builtin/entity` + BEWLR**：适合动态部件、发光、状态变化、粒子；
  但需要额外的客户端类、模型层、render type、注册和调试。
- **混合（推荐）**：静态主体继续 baked JSON，动态部件用 `ModelPart`；
  Pyrium 就是这种模式，迁移成本比全代码化低，效果比纯 JSON 好。

对末影权杖：已用混合版实现（44 元素 baked body + 代码驱动浮空眼），不需要把 body 也代码化。
对花环手杖：201 元素主体保留 baked JSON，只把环心晶体/发光花苞拆出来即可。

---

## 8. 参考文件

- 本地生成的 Pyrium 原始文件（不随仓库分发）：
  `models/pyrium_staff.json`、
  `models/pyrium_staff_haft.json`、
  `textures/pyrium_staff_head.png`、
  `textures/pyrium_staff_orb.png`、
  `textures/pyrium_staff_haft.png`
- 组件贴图预览：`preview/pyrium_staff_components.png`
- 机器可读元数据：[staff_models.json](staff_models.json)（含 Pyrium 的 `display` 与 `pyrium_components`）
- Iron's 中对应的类：
  `PyriumStaffItem`、`PyriumStaffClientExtensions`、`PyriumStaffRenderer`、
  `PyriumStaffHeadModel`、`PyriumStaffOrbModel`、`ClientStaffItemExtensions`、`ClientSetup`。
