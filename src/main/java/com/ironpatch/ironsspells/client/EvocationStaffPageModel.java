package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

/** Two curved leaves per side of the binding. Model units and pixel UVs match the asset generator. */
final class EvocationStaffPageModel {
    private static final int STRIPS = 4;
    private static final float INNER_RADIUS = 0.27F;

    private EvocationStaffPageModel() {
    }

    static void render(PoseStack.Pose pose, VertexConsumer ink, double ticks, int light, int overlay) {
        for (int side = -1; side <= 1; side += 2) {
            double phase = ticks * 0.055 + (side < 0 ? 0.0 : 1.3);
            leaf(pose, ink, light, overlay, side, 25.0 + 1.15 * Math.sin(phase),
                    3.83F, 0.11F, 0.08F, 16.05F, 22.70F, 32);
            leaf(pose, ink, light, overlay, side, 29.8 + 2.4 * Math.sin(phase + 0.65),
                    4.22F, 0.21F, 0.14F, 16.20F, 22.57F, 0);
        }
    }

    private static void leaf(PoseStack.Pose pose, VertexConsumer ink, int light, int overlay,
                             int side, double angle, float width, float lift, float curl,
                             float bottom, float top, int frontV) {
        double radians = Math.toRadians(angle);
        float cos = (float) Math.cos(radians);
        float sin = (float) Math.sin(radians);
        float x = 8.0F + side * INNER_RADIUS * cos;
        float z = 8.25F + lift + INNER_RADIUS * sin;
        float u = 24.0F; // The inner margin of each page meets the spine.
        for (int i = 1; i <= STRIPS; i++) {
            float f = (float) i / STRIPS;
            float radius = INNER_RADIUS + (width - INNER_RADIUS) * f;
            float nextX = 8.0F + side * radius * cos;
            float nextZ = 8.25F + lift + radius * sin + 4.0F * curl * f * (1.0F - f);
            float nextU = 24.0F + side * 24.0F * f;
            if (side < 0) {
                panel(pose, ink, light, overlay, nextX, nextZ, x, z, bottom, top,
                        nextU, u, frontV, 32, 32);
            } else {
                panel(pose, ink, light, overlay, x, z, nextX, nextZ, bottom, top,
                        u, nextU, frontV, 32, 32);
            }
            x = nextX;
            z = nextZ;
            u = nextU;
        }
    }

    /** An upright two-sided panel. Increasing X on the front produces a normal toward +Z. */
    static void panel(PoseStack.Pose pose, VertexConsumer ink, int light, int overlay,
                      float x0, float z0, float x1, float z1, float bottom, float top,
                      float u0, float u1, int frontV, int backV, int uvHeight) {
        float dx = x1 - x0;
        float dz = z1 - z0;
        float invLength = (float) (1.0 / Math.sqrt(dx * dx + dz * dz));
        float nx = -dz * invLength;
        float nz = dx * invLength;
        vertex(pose, ink, light, overlay, x0, bottom, z0, u0, frontV + uvHeight, nx, nz);
        vertex(pose, ink, light, overlay, x1, bottom, z1, u1, frontV + uvHeight, nx, nz);
        vertex(pose, ink, light, overlay, x1, top, z1, u1, frontV, nx, nz);
        vertex(pose, ink, light, overlay, x0, top, z0, u0, frontV, nx, nz);
        vertex(pose, ink, light, overlay, x1, bottom, z1, u1, backV + uvHeight, -nx, -nz);
        vertex(pose, ink, light, overlay, x0, bottom, z0, u0, backV + uvHeight, -nx, -nz);
        vertex(pose, ink, light, overlay, x0, top, z0, u0, backV, -nx, -nz);
        vertex(pose, ink, light, overlay, x1, top, z1, u1, backV, -nx, -nz);
    }

    private static void vertex(PoseStack.Pose pose, VertexConsumer ink, int light, int overlay,
                               float x, float y, float z, float u, float v, float nx, float nz) {
        ink.addVertex(pose, x, y, z).setColor(-1).setUv(u / 64.0F, v / 64.0F)
                .setOverlay(overlay).setLight(light).setNormal(pose, nx, 0, nz);
    }
}
