package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Draws the baked staff and adds the leaves, runes and chains in the same item coordinates. */
final class EvocationStaffRenderer extends BlockEntityWithoutLevelRenderer {
    static final ModelResourceLocation BODY_MODEL = ModelResourceLocation.standalone(
            IronsSpellsAddenda.id("item/evocation_staff_body"));
    // Each leaf supplies its own recto and verso. Cull the face pointing away from the viewer.
    private static final RenderType PAGES = RenderType.entityCutout(
            IronsSpellsAddenda.id("textures/item/evocation_staff_pages.png"));
    static final int FULL_BRIGHT = 0xF000F0;
    private static final float MODEL_UNIT = 1.0F / 16.0F;
    private final Minecraft minecraft;

    EvocationStaffRenderer(Minecraft minecraft) {
        super(minecraft.getBlockEntityRenderDispatcher(), minecraft.getEntityModels());
        this.minecraft = minecraft;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack pose,
                             MultiBufferSource buffers, int light, int overlay) {
        boolean gui = context == ItemDisplayContext.GUI;
        boolean leftHand = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
        if (gui) {
            Lighting.setupForEntityInInventory();
            light = FULL_BRIGHT;
            overlay = OverlayTexture.NO_OVERLAY;
        }
        try {
            // The shell already set up its display and applied the half-block offset. Only
            // undo that offset for the nested body render, which will apply its own offset.
            pose.pushPose();
            pose.translate(0.5F, 0.5F, 0.5F);
            BakedModel body = minecraft.getModelManager().getModel(BODY_MODEL);
            minecraft.getItemRenderer().render(stack, context, leftHand, pose, buffers, light, overlay, body);
            pose.popPose();

            double ticks = minecraft.level == null ? 0.0 : minecraft.level.getGameTime()
                    + (double) minecraft.getTimer().getGameTimeDeltaPartialTick(false);
            pose.pushPose();
            pose.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT);
            VertexConsumer ink = buffers.getBuffer(PAGES);
            EvocationStaffPageModel.render(pose.last(), ink, ticks, light, overlay);
            EvocationStaffOrnaments.render(pose, ink, ticks, light, overlay);
            pose.popPose();

            if (gui && buffers instanceof MultiBufferSource.BufferSource batched) {
                batched.endBatch();
            }
        } finally {
            if (gui) {
                Lighting.setupFor3DItems();
            }
        }
    }
}
