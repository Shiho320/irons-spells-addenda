package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.client.ICurioRenderer;

/** Renders a 3D crown around the humanoid head while it is in Curios' head slot. */
public final class CrownCurioRenderer implements ICurioRenderer {
    /** ModelPart cube vertices are divided by 16 before submission; match that here. */
    private static final float MODEL_UNIT = 1.0F / 16.0F;

    private final ResourceLocation texture;

    public CrownCurioRenderer(ResourceLocation texture) {
        this.texture = texture;
    }

    @Override
    public <T extends LivingEntity, M extends EntityModel<T>> void render(
            ItemStack stack,
            SlotContext slotContext,
            PoseStack poseStack,
            RenderLayerParent<T, M> renderLayerParent,
            MultiBufferSource buffer,
            int light,
            float limbSwing,
            float limbSwingAmount,
            float partialTicks,
            float ageInTicks,
            float netHeadYaw,
            float headPitch) {
        if (!(renderLayerParent.getModel() instanceof HumanoidModel<?> humanoid)) {
            return;
        }
        poseStack.pushPose();
        humanoid.head.translateAndRotate(poseStack);
        // CrownHeadModel uses the same head-pixel units as ModelPart/PlayerModel.
        // Direct VertexConsumer quads bypass ModelPart's internal /16 conversion.
        poseStack.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT);
        CrownHeadModel.render(
                poseStack.last(),
                buffer.getBuffer(RenderType.entityCutoutNoCull(this.texture)),
                light,
                OverlayTexture.NO_OVERLAY);
        poseStack.popPose();
    }
}
