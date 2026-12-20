package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

/**
 * The first-pass 3D crown worn at the humanoid head pivot.
 *
 * <p>The head cube spans {@code -4..4} on X/Z and {@code -8..0} on Y.  Like
 * Iron's Tarnished Crown, the crown is two nested bands: a taller inner crown
 * and a one-pixel-tall outer ring.  The 96x96 texture keeps Iron's atlas layout
 * so the 9x9 face tiles line up with the same silhouette:</p>
 *
 * <pre>
 * inner faces: north (9,6), east (0,6), south (27,6), west (18,6)
 * outer faces: north (45,6), east (36,6), south (63,6), west (54,6)
 * </pre>
 *
 * <p>Only the four side faces are drawn.  The top and bottom are open, which
 * keeps the crown a headwear band instead of an enclosed helmet.  Geometry uses
 * head-pixel units (1/16 block), exactly like a baked humanoid ModelPart; the
 * Curios renderer applies the matching 1/16 conversion.  The band starts just
 * above the head top and ends above the brow.</p>
 */
public final class CrownHeadModel {
    private static final int ATLAS_SIZE = 96;
    private static final int TILE_SIZE = 9;
    private static final float TILE_UV = 1.0F / ATLAS_SIZE;

    private static final float INNER_HALF = 4.55F;
    private static final float OUTER_HALF = 4.85F;
    private static final float CROWN_TOP = -9.24F;
    private static final float ROW_HEIGHT = 0.72F;
    private static final float CROWN_BOTTOM = CROWN_TOP + TILE_SIZE * ROW_HEIGHT;

    // Ordered north, east, south, west to match the methods below.
    private static final int[][] INNER_UV = {{9, 6}, {0, 6}, {27, 6}, {18, 6}};
    private static final int[][] OUTER_UV = {{45, 6}, {36, 6}, {63, 6}, {54, 6}};

    private CrownHeadModel() {
    }

    public static void render(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay) {
        renderBand(pose, consumer, light, overlay, INNER_HALF, INNER_UV);
        renderBand(pose, consumer, light, overlay, OUTER_HALF, OUTER_UV);
    }

    private static void renderBand(PoseStack.Pose pose, VertexConsumer consumer, int light,
                                   int overlay, float half, int[][] tiles) {
        float top = CROWN_TOP;
        float bottom = CROWN_BOTTOM;
        renderFace(pose, consumer, light, overlay,
                half, top, -half, -half, top, -half,
                -half, bottom, -half, half, bottom, -half,
                0.0F, 0.0F, -1.0F, tiles[0]);
        renderFace(pose, consumer, light, overlay,
                half, top, half, half, top, -half,
                half, bottom, -half, half, bottom, half,
                1.0F, 0.0F, 0.0F, tiles[1]);
        renderFace(pose, consumer, light, overlay,
                -half, top, half, half, top, half,
                half, bottom, half, -half, bottom, half,
                0.0F, 0.0F, 1.0F, tiles[2]);
        renderFace(pose, consumer, light, overlay,
                -half, top, -half, -half, top, half,
                -half, bottom, half, -half, bottom, -half,
                -1.0F, 0.0F, 0.0F, tiles[3]);
    }

    /**
     * Emits one outward-facing side quad.  The four vertices are given in
     * texture-reading order (top-left, top-right, bottom-right, bottom-left)
     * so the caller reads like the 9x9 tile it samples.
     */
    private static void renderFace(PoseStack.Pose pose, VertexConsumer consumer, int light,
                                   int overlay,
                                   float x0, float y0, float z0,
                                   float x1, float y1, float z1,
                                   float x2, float y2, float z2,
                                   float x3, float y3, float z3,
                                   float normalX, float normalY, float normalZ,
                                   int[] tile) {
        float u0 = tile[0] * TILE_UV;
        float v0 = tile[1] * TILE_UV;
        float u1 = (tile[0] + TILE_SIZE) * TILE_UV;
        float v1 = (tile[1] + TILE_SIZE) * TILE_UV;
        vertex(pose, consumer, light, overlay, x0, y0, z0, u0, v0,
                normalX, normalY, normalZ);
        vertex(pose, consumer, light, overlay, x1, y1, z1, u1, v0,
                normalX, normalY, normalZ);
        vertex(pose, consumer, light, overlay, x2, y2, z2, u1, v1,
                normalX, normalY, normalZ);
        vertex(pose, consumer, light, overlay, x3, y3, z3, u0, v1,
                normalX, normalY, normalZ);
    }

    private static void vertex(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay,
                               float x, float y, float z, float u, float v,
                               float normalX, float normalY, float normalZ) {
        consumer.addVertex(pose, x, y, z)
                .setColor(0xFFFFFFFF)
                .setUv(u, v)
                .setOverlay(overlay)
                .setLight(light)
                .setNormal(pose, normalX, normalY, normalZ);
    }
}
