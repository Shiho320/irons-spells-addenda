package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;

/**
 * Code-driven floating Eye of Ender for the Ender Scepter BEWLR.
 *
 * <p>The front and back share the iris. The other faces sample its jade rim,
 * so only one pupil is visible in a three-quarter view.</p>
 */
final class EnderScepterEyeModel {
    static final ResourceLocation TEXTURE =
            IronsSpellsAddenda.id("textures/item/ender_scepter_eye.png");
    static final RenderType MATERIAL = RenderType.entityCutoutNoCull(TEXTURE);

    /** Half-size in item-model units: the cube is 3x3x3, like Pyrium's orb. */
    private static final float HALF = 1.5F;

    private EnderScepterEyeModel() {
    }

    static void render(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay) {
        // Vertices run from lower left around the outward-facing quad.
        quad(pose, consumer, light, overlay,
                HALF, -HALF, -HALF, -HALF, -HALF, -HALF,
                -HALF, HALF, -HALF, HALF, HALF, -HALF,
                0, 0, -1, 0, 0, 16, 16);
        quad(pose, consumer, light, overlay,
                -HALF, -HALF, HALF, HALF, -HALF, HALF,
                HALF, HALF, HALF, -HALF, HALF, HALF,
                0, 0, 1, 0, 0, 16, 16);
        quad(pose, consumer, light, overlay,
                HALF, -HALF, HALF, HALF, -HALF, -HALF,
                HALF, HALF, -HALF, HALF, HALF, HALF,
                1, 0, 0, 13, 3, 16, 13);
        quad(pose, consumer, light, overlay,
                -HALF, -HALF, -HALF, -HALF, -HALF, HALF,
                -HALF, HALF, HALF, -HALF, HALF, -HALF,
                -1, 0, 0, 13, 3, 16, 13);
        quad(pose, consumer, light, overlay,
                -HALF, HALF, HALF, HALF, HALF, HALF,
                HALF, HALF, -HALF, -HALF, HALF, -HALF,
                0, 1, 0, 3, 0, 13, 2);
        quad(pose, consumer, light, overlay,
                -HALF, -HALF, -HALF, HALF, -HALF, -HALF,
                HALF, -HALF, HALF, -HALF, -HALF, HALF,
                0, -1, 0, 3, 0, 13, 2);
    }

    private static void quad(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay,
                             float x0, float y0, float z0, float x1, float y1, float z1,
                             float x2, float y2, float z2, float x3, float y3, float z3,
                             float nx, float ny, float nz, int u0, int v0, int u1, int v1) {
        vertex(pose, consumer, light, overlay, x0, y0, z0, u0, v1, nx, ny, nz);
        vertex(pose, consumer, light, overlay, x1, y1, z1, u1, v1, nx, ny, nz);
        vertex(pose, consumer, light, overlay, x2, y2, z2, u1, v0, nx, ny, nz);
        vertex(pose, consumer, light, overlay, x3, y3, z3, u0, v0, nx, ny, nz);
    }

    private static void vertex(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay,
                               float x, float y, float z, float u, float v,
                               float nx, float ny, float nz) {
        consumer.addVertex(pose, x, y, z)
                .setColor(-1)
                .setUv(u / 16.0F, v / 16.0F)
                .setOverlay(overlay)
                .setLight(light)
                .setNormal(pose, nx, ny, nz);
    }
}
