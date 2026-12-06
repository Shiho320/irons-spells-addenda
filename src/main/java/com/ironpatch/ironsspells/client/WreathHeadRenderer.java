package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** Renders the 3D wreath at the humanoid head pivot. */
public final class WreathHeadRenderer {
    private WreathHeadRenderer() {
    }

    public static void render(PoseStack poseStack, MultiBufferSource buffer, int light,
                              HumanoidModel<?> humanoid, WreathHeadModel model,
                              ResourceLocation texture) {
        poseStack.pushPose();
        humanoid.head.translateAndRotate(poseStack);
        // One pixel up while worn, so the leaf ring sits on the crown instead of
        // clipping the brow. Model space has +Y downward (the head cube spans
        // y 0..8), hence the negative offset.
        poseStack.translate(0.0D, -1.0D / 16.0D, 0.0D);
        model.renderToBuffer(
                poseStack,
                buffer.getBuffer(RenderType.entityCutoutNoCull(texture)),
                light,
                OverlayTexture.NO_OVERLAY,
                0xFFFFFFFF);
        poseStack.popPose();
    }
}
