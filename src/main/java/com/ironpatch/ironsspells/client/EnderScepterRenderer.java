package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * Hybrid BEWLR for the Ender Scepter.
 *
 * <p>{@code ender_scepter.json} is a {@code builtin/entity} shell with only the
 * outer {@code display} block.  This renderer draws two pieces:</p>
 * <ol>
 *   <li>the static, full-length body ({@code item/ender_scepter_body}) through
 *       {@link ItemRenderer#render}, which keeps the staff length/display in
 *       line with Iron's own staves and preserves the enchantment glint;</li>
 *   <li>a full-bright 3x3x3 Eye of Ender bobbing above the cradle.</li>
 * </ol>
 */
public final class EnderScepterRenderer extends BlockEntityWithoutLevelRenderer {
    static final ModelResourceLocation BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/ender_scepter_body"));

    /** Full-bright lightmap value: the Eye does not follow the world light. */
    private static final int FULL_BRIGHT = 0xF000F0;
    private static final float MODEL_UNIT = 1.0F / 16.0F;

    /** Resting center in model units, in the opening between the petals above the socket. */
    private static final float EYE_X = 8.0F;
    private static final float EYE_Y = 22.3F;
    private static final float EYE_Z = 8.0F;
    private static final float BOB_AMPLITUDE = 0.4F;

    private final ItemRenderer itemRenderer;

    public EnderScepterRenderer(ItemRenderer itemRenderer) {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
        this.itemRenderer = itemRenderer;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                             MultiBufferSource buffer, int light, int overlay) {
        pose.pushPose();
        // ItemRenderer already applied the shell display and translated by
        // (-0.5, -0.5, -0.5); cancel that so the body renders in item space.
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
        BakedModel body = Minecraft.getInstance().getModelManager().getModel(BODY_MODEL);
        this.itemRenderer.render(stack, context, leftHand, pose, buffer, light, overlay, body);

        pose.pushPose();
        // The nested itemRenderer.render popped its pose. Apply the same
        // half-block origin shift to the Eye as it applied to the baked body.
        pose.translate(-0.5F, -0.5F, -0.5F);

        float ticks = Minecraft.getInstance().getTimer().getGameTimeDeltaPartialTick(true);
        if (Minecraft.getInstance().player != null) {
            ticks += Minecraft.getInstance().player.tickCount;
        }
        float bob = Mth.sin(ticks * 0.16F) * BOB_AMPLITUDE;

        pose.translate(EYE_X * MODEL_UNIT, (EYE_Y + bob) * MODEL_UNIT, EYE_Z * MODEL_UNIT);
        pose.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT);
        EnderScepterEyeModel.render(pose.last(), buffer.getBuffer(EnderScepterEyeModel.MATERIAL),
                FULL_BRIGHT, overlay);
        pose.popPose();
    }
}
