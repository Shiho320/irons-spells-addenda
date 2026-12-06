package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

final class DeepseekStaffRenderer extends BlockEntityWithoutLevelRenderer {
    static final ModelResourceLocation BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/deepseek_staff_body"));
    private static final float MODEL_UNIT = 1.0F / 16.0F;
    private static final int BREATH_TICKS = 56;
    private final Minecraft minecraft;
    private final BakedModel body;

    DeepseekStaffRenderer(Minecraft minecraft) {
        super(minecraft.getBlockEntityRenderDispatcher(), minecraft.getEntityModels());
        this.minecraft = minecraft;
        this.body = minecraft.getModelManager().getModel(BODY_MODEL);
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                             MultiBufferSource buffers, int light, int overlay) {
        boolean gui = context == ItemDisplayContext.GUI;
        boolean leftHand = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
        if (gui) {
            Lighting.setupForEntityInInventory();
            light = LightTexture.FULL_BRIGHT;
            overlay = OverlayTexture.NO_OVERLAY;
        }
        pose.pushPose();
        try {
            // The nested item renderer applies its own half-block offset and draws the stack's foil.
            pose.translate(0.5F, 0.5F, 0.5F);
            minecraft.getItemRenderer().render(stack, context, leftHand, pose, buffers, light, overlay, body);
            pose.translate(-0.5F, -0.5F, -0.5F);

            pose.translate(8.0F * MODEL_UNIT, 14.8F * MODEL_UNIT, 8.55F * MODEL_UNIT);
            float ticks = minecraft.level == null ? 0.0F : minecraft.level.getGameTime() % BREATH_TICKS
                    + minecraft.getTimer().getGameTimeDeltaPartialTick(false);
            float scale = MODEL_UNIT * (1.0F + 0.04F * Mth.sin(ticks * Mth.TWO_PI / BREATH_TICKS));
            pose.scale(scale, scale, scale);
            DeepseekStaffGemModel.render(pose.last(), buffers.getBuffer(DeepseekStaffGemModel.MATERIAL), overlay);

            if (gui) {
                MultiBufferSource.BufferSource batch = buffers instanceof MultiBufferSource.BufferSource supplied
                        ? supplied : minecraft.renderBuffers().bufferSource();
                batch.endBatch();
            }
        } finally {
            pose.popPose();
            if (gui) {
                Lighting.setupFor3DItems();
            }
        }
    }
}
