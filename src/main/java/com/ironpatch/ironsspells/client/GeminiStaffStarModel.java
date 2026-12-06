package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.LightTexture;
import org.joml.Vector3f;

final class GeminiStaffStarModel {
    private static final float RADIUS = 2.1F, NOTCH = 0.60F, HALF_DEPTH = 0.45F;
    private static final float SEAT_DEPTH = 0.20F;
    private static final float UV_SCALE = 15.0F / RADIUS;
    private static final Vector3f[] OUTLINE = {
            new Vector3f(0, RADIUS, 0), new Vector3f(-NOTCH, NOTCH, 0),
            new Vector3f(-RADIUS, 0, 0), new Vector3f(-NOTCH, -NOTCH, 0),
            new Vector3f(0, -RADIUS, 0), new Vector3f(NOTCH, -NOTCH, 0),
            new Vector3f(RADIUS, 0, 0), new Vector3f(NOTCH, NOTCH, 0)
    };
    private static final Facet[] FACETS = makeFacets();

    private GeminiStaffStarModel() {}

    private record Corner(Vector3f point, float u, float v) {}
    private record Facet(Corner[] corners, Vector3f normal) {}

    private static Facet[] makeFacets() {
        List<Facet> facets = new ArrayList<>(24);
        for (int side : new int[]{1, -1}) {
            Vector3f[] inner = new Vector3f[OUTLINE.length];
            for (int i = 0; i < inner.length; i++) {
                float fraction = i % 2 == 0 ? 0.8F : 0.7F;
                inner[i] = new Vector3f(OUTLINE[i].x * fraction, OUTLINE[i].y * fraction, side * SEAT_DEPTH);
            }
            for (int i = 0; i < OUTLINE.length; i++) {
                int j = (i + 1) % OUTLINE.length;
                Vector3f middle = new Vector3f(OUTLINE[i]).add(OUTLINE[j]).mul(0.5F);
                facets.add(facet(side, corner(OUTLINE[i], middle, 0.99F, side),
                        corner(OUTLINE[j], middle, 0.99F, side), corner(inner[j], middle, 0.79F, side),
                        corner(inner[i], middle, 0.79F, side)));
            }
            // Fold each glass kite along its tip-to-apex diagonal. Both sides use the same fold.
            Vector3f apex = new Vector3f(0, 0, side * HALF_DEPTH);
            Corner apexCorner = new Corner(apex, 0.5F, 0.5F);
            for (int tip = 0; tip < OUTLINE.length; tip += 2) {
                int next = (tip + 1) % OUTLINE.length;
                int prev = (tip + OUTLINE.length - 1) % OUTLINE.length;
                facets.add(facet(side, corner(inner[tip], OUTLINE[tip], 0.52F, side),
                        corner(inner[next], OUTLINE[next], 0.52F, side), apexCorner,
                        corner(inner[prev], OUTLINE[prev], 0.52F, side)));
            }
        }
        return facets.toArray(Facet[]::new);
    }

    private static Corner corner(Vector3f point, Vector3f texel, float fraction, int side) {
        return new Corner(point, (16.0F + side * texel.x * fraction * UV_SCALE) / 32.0F,
                (16.0F - texel.y * fraction * UV_SCALE) / 32.0F);
    }

    private static Facet facet(int side, Corner a, Corner b, Corner c, Corner d) {
        Vector3f normal = new Vector3f(c.point).sub(a.point).cross(new Vector3f(d.point).sub(b.point))
                .normalize().mul(side);
        return new Facet(side == 1 ? new Corner[]{a, b, c, d} : new Corner[]{a, d, c, b}, normal);
    }

    static void render(PoseStack.Pose pose, VertexConsumer consumer, int overlay) {
        for (Facet facet : FACETS) {
            for (Corner corner : facet.corners) {
                Vector3f p = corner.point;
                consumer.addVertex(pose, p.x, p.y, p.z).setColor(-1).setUv(corner.u, corner.v)
                        .setOverlay(overlay).setLight(LightTexture.FULL_BRIGHT)
                        .setNormal(pose, facet.normal.x, facet.normal.y, facet.normal.z);
            }
        }
    }
}
