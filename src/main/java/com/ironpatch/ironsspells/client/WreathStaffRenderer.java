package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.registry.ModItems;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * BEWLR for the code-driven Wreath Staff (0.3.1 model experiment).
 *
 * <p>{@code wreath_staff.json} is a {@code builtin/entity} shell with only the
 * {@code display} block, so vanilla hands rendering to this class.  It draws two
 * pieces:</p>
 * <ol>
 *   <li>the static body ({@code item/wreath_staff_body}) through
 *       {@link ItemRenderer#render}, which applies that model's own transforms
 *       (identity here) and keeps the enchantment glint;</li>
 *   <li>the ring crystal ({@link WreathStaffCrystalModel}) as a full-bright
 *       faceted mesh in the same model space.</li>
 * </ol>
 *
 * <p>All of it is static for now: no partial-tick animation.  The renderer is
 * the hook where a pulse or spin can be added later without touching the baked
 * body geometry.</p>
 */
public final class WreathStaffRenderer extends BlockEntityWithoutLevelRenderer {
    static final ModelResourceLocation BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/wreath_staff_body"));
    static final ModelResourceLocation SAKURA_BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/sakura_wreath_staff_body"));

    /** Full-bright lightmap value: the crystal line does not follow the world light. */
    private static final int FULL_BRIGHT = 0xF000F0;

    /** Final model-space placement of the crystal, tuned against the ring. */
    private static final float CRYSTAL_X = 11.0F;
    private static final float CRYSTAL_Y = 19.6F;
    private static final float CRYSTAL_Z = 8.05F;
    /** Both the placement and the local mesh vertices use item-model units. */
    private static final float MODEL_UNIT = 1.0F / 16.0F;

    private final ItemRenderer itemRenderer;
    public WreathStaffRenderer(ItemRenderer itemRenderer) {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        this.itemRenderer = itemRenderer;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                             MultiBufferSource buffer, int light, int overlay) {
        pose.pushPose();
        // ItemRenderer has already applied the shell display and translated by
        // (-0.5, -0.5, -0.5); undo that so the body renders in item space.
        pose.translate(0.5F, 0.5F, 0.5F);

        if (context == ItemDisplayContext.GUI) {
            Lighting.setupForEntityInInventory();
            render(stack, context, pose, buffer, FULL_BRIGHT, OverlayTexture.NO_OVERLAY, false);
            Minecraft.getInstance().renderBuffers().bufferSource().endBatch();
            Lighting.setupFor3DItems();
        } else {
            boolean leftHand = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                    || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
            render(stack, context, pose, buffer, light, overlay, leftHand);
        }

        pose.popPose();
    }

    private void render(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                        MultiBufferSource buffer, int light, int overlay, boolean leftHand) {
        // 1) Static body: the baked sub-model owns its own display transforms.
        boolean sakura = stack.is(ModItems.SAKURA_WREATH_STAFF.get());
        BakedModel body = Minecraft.getInstance().getModelManager().getModel(sakura ? SAKURA_BODY_MODEL : BODY_MODEL);
        this.itemRenderer.render(stack, context, leftHand, pose, buffer, light, overlay, body);

        // The mesh is authored upright, with the midpoint between its tips at the origin.
        pose.pushPose();
        pose.translate(-0.5F, -0.5F, -0.5F);
        pose.translate(CRYSTAL_X * MODEL_UNIT, CRYSTAL_Y * MODEL_UNIT, CRYSTAL_Z * MODEL_UNIT);
        pose.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT);
        WreathStaffCrystalModel.render(pose.last(),
                ItemRenderer.getFoilBufferDirect(buffer,
                        sakura ? WreathStaffCrystalModel.SAKURA_MATERIAL : WreathStaffCrystalModel.MATERIAL,
                        false, stack.hasFoil()),
                FULL_BRIGHT, overlay);
        pose.popPose();
    }
}
