package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.NeoForgeRenderTypes;

final class GeminiStaffRenderer extends BlockEntityWithoutLevelRenderer {
    static final ModelResourceLocation BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/gemini_staff_body"));
    private static final RenderType STAR = NeoForgeRenderTypes.getUnlitTranslucent(
            IronsSpellsAddenda.id("textures/item/gemini_staff_star.png"), false);
    private static final float MODEL_UNIT = 1.0F / 16.0F;
    private static final int PERIOD_TICKS = 72;
    private final Minecraft minecraft;
    private final BakedModel body;

    GeminiStaffRenderer(Minecraft minecraft) {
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
            // The outer shell has already applied its display transform. The nested body render
            // applies the half-block offset again and supplies the normal item foil pass.
            pose.translate(0.5F, 0.5F, 0.5F);
            minecraft.getItemRenderer().render(stack, context, leftHand, pose, buffers, light, overlay, body);
            pose.translate(-0.5F, -0.5F, -0.5F);

            double ticks = minecraft.level == null ? 0.0 : minecraft.level.getGameTime() % PERIOD_TICKS
                    + (double) minecraft.getTimer().getGameTimeDeltaPartialTick(false);
            float wave = (float) Math.sin(Math.TAU * ticks / PERIOD_TICKS);
            pose.translate(8.0F * MODEL_UNIT, (20.6F + 0.15F * wave) * MODEL_UNIT, 8.55F * MODEL_UNIT);
            float size = (1.0F + 0.03F * wave) * MODEL_UNIT;
            pose.scale(size, size, size);
            GeminiStaffStarModel.render(pose.last(), buffers.getBuffer(STAR), overlay);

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
