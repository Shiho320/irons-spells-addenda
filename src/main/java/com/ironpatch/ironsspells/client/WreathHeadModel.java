package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.world.entity.LivingEntity;

/**
 * A small 3D flower wreath that sits around the upper half of the head.
 *
 * <p>Coordinates are in the player model's head space, relative to the head
 * pivot: the head cube spans {@code -4..4} on X/Z and {@code -8..0} on Y. The
 * leaf ring sits at {@code y=-6.2..-4.7} with a radius of about 5.2, so it circles
 * the crown instead of covering the head like a helmet.</p>
 */
public final class WreathHeadModel extends EntityModel<LivingEntity> {
    public static final ModelLayerLocation LAYER =
            new ModelLayerLocation(IronsSpellsAddenda.id("wreath_head"), "main");

    private final ModelPart root;

    public WreathHeadModel(ModelPart root) {
        this.root = root;
    }

    @Override
    public void setupAnim(LivingEntity entity, float limbSwing, float limbSwingAmount,
                          float ageInTicks, float netHeadYaw, float headPitch) {
        // The parent humanoid head transform is applied by WreathHeadRenderer.
    }

    @Override
    public void renderToBuffer(PoseStack poseStack, VertexConsumer consumer, int light,
                               int overlay, int color) {
        this.root.render(poseStack, consumer, light, overlay, color);
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();

        CubeListBuilder leaves = CubeListBuilder.create().texOffs(0, 0);
        int segments = 14;
        for (int i = 0; i < segments; i++) {
            double angle = i * Math.PI * 2.0 / segments;
            float x = (float) (Math.cos(angle) * 5.2);
            float z = (float) (Math.sin(angle) * 5.2);
            leaves.addBox(x - 1.3F, -6.2F, z - 1.3F, 2.6F, 1.5F, 2.6F);
        }
        root.addOrReplaceChild("leaves", leaves, PartPose.ZERO);

        CubeListBuilder lilies = CubeListBuilder.create().texOffs(16, 0);
        // Front and left lilies, protruding slightly from the leaf ring.
        lilies.addBox(-1.1F, -6.8F, -6.9F, 2.2F, 2.2F, 2.2F);
        lilies.addBox(-6.9F, -6.8F, -1.1F, 2.2F, 2.2F, 2.2F);
        root.addOrReplaceChild("lilies", lilies, PartPose.ZERO);

        CubeListBuilder cornflowers = CubeListBuilder.create().texOffs(0, 16);
        // Right and back cornflowers.
        cornflowers.addBox(4.7F, -6.8F, -1.1F, 2.2F, 2.2F, 2.2F);
        cornflowers.addBox(-1.1F, -6.8F, 4.7F, 2.2F, 2.2F, 2.2F);
        root.addOrReplaceChild("cornflowers", cornflowers, PartPose.ZERO);

        return LayerDefinition.create(mesh, 32, 32);
    }
}
