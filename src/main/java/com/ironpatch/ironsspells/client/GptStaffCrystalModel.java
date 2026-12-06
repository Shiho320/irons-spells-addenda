package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.LightTexture;
import org.joml.Vector3f;

/** The amethyst, ferrule and two pierced links share the horn clasp's local origin. */
final class GptStaffCrystalModel {
    private static final float WIDTH = 1.50F, HEIGHT = 2.80F, DEPTH = 0.80F;
    private static final float CENTER_Y = -1.85F;
    private static final float[][] LINK_OUTLINE = {
            {0, 1}, {-1, 0.5F}, {-1, -0.5F}, {0, -1}, {1, -0.5F}, {1, 0.5F}
    };
    private static final int[] LINK_SILVER = {0, 1, 2, 3, 2, 1};
    private static final int[] CAP_SILVER = {0, 1, 3, 2};
    private static final Face[] MESH = makeMesh();

    private GptStaffCrystalModel() {}

    private record Face(Vector3f[] points, float[] uv, Vector3f normal) {
        Face(Vector3f[] points, float[] uv) {
            this(points, uv, new Vector3f(points[1]).sub(points[0])
                    .cross(new Vector3f(points[2]).sub(points[0])).normalize());
        }
    }

    private static Face[] makeMesh() {
        List<Face> faces = new ArrayList<>();
        Vector3f top = new Vector3f(0, CENTER_Y + HEIGHT / 2, 0);
        Vector3f bottom = new Vector3f(0, CENTER_Y - HEIGHT / 2, 0);
        Vector3f[] waist = {
                new Vector3f(-WIDTH / 2, CENTER_Y, 0), new Vector3f(-0.08F, CENTER_Y, DEPTH / 2),
                new Vector3f(WIDTH / 2, CENTER_Y, 0), new Vector3f(0.08F, CENTER_Y, -DEPTH / 2)
        };
        for (int side = 0; side < waist.length; side++) {
            Vector3f a = waist[side];
            Vector3f b = waist[(side + 1) % waist.length];
            faces.add(crystalFace(side, top, a, b));
            faces.add(crystalFace(side, bottom, b, a));
        }
        addLink(faces, -0.085F, 65);
        addLink(faces, -0.310F, -25);
        addCap(faces);
        return faces.toArray(Face[]::new);
    }

    private static Face crystalFace(int side, Vector3f... points) {
        float[] uv = new float[2 * points.length];
        for (int i = 0; i < points.length; i++) {
            Vector3f p = points[i];
            uv[i * 2] = (side < 2 ? 6 + p.x * 11 / WIDTH : 12.5F + side - 2) / 16;
            uv[i * 2 + 1] = (8 - (p.y - CENTER_Y) * 15 / HEIGHT) / 16;
        }
        return new Face(points, uv);
    }

    private static Face silverFace(int band, Vector3f... points) {
        float[] uv = new float[2 * points.length];
        for (int i = 0; i < points.length; i++) {
            uv[i * 2] = 15.0F / 16;
            uv[i * 2 + 1] = (2.0F + 4 * band) / 16;
        }
        return new Face(points, uv);
    }

    private static Vector3f[] contour(float rx, float ry, float centerY,
                                      float depth, float cosY, float sinY) {
        Vector3f[] points = new Vector3f[LINK_OUTLINE.length];
        for (int i = 0; i < points.length; i++) {
            float x = LINK_OUTLINE[i][0] * rx;
            points[i] = new Vector3f(x * cosY + depth * sinY, centerY + LINK_OUTLINE[i][1] * ry,
                    -x * sinY + depth * cosY);
        }
        return points;
    }

    private static void addLink(List<Face> faces, float centerY, float yaw) {
        float cosY = (float) Math.cos(Math.toRadians(yaw));
        float sinY = (float) Math.sin(Math.toRadians(yaw));
        Vector3f[] front = contour(0.15F, 0.18F, centerY, 0.031F, cosY, sinY);
        Vector3f[] back = contour(0.15F, 0.18F, centerY, -0.031F, cosY, sinY);
        Vector3f[] opening = contour(0.105F, 0.140F, centerY, 0.031F, cosY, sinY);
        Vector3f[] openingBack = contour(0.105F, 0.140F, centerY, -0.031F, cosY, sinY);
        for (int i = 0; i < front.length; i++) {
            int j = (i + 1) % front.length;
            faces.add(silverFace(LINK_SILVER[i], front[i], front[j], opening[j], opening[i]));
            faces.add(silverFace(2, back[i], openingBack[i], openingBack[j], back[j]));
            faces.add(silverFace(LINK_SILVER[i], front[i], back[i], back[j], front[j]));
            faces.add(silverFace(3, opening[i], opening[j], openingBack[j], openingBack[i]));
        }
    }

    private static Vector3f[] rim(float y, float rx, float rz) {
        return new Vector3f[]{new Vector3f(-rx, y, 0), new Vector3f(0, y, rz),
                new Vector3f(rx, y, 0), new Vector3f(0, y, -rz)};
    }

    private static void addCap(List<Face> faces) {
        Vector3f[] top = rim(-0.415F, 0.068F, 0.050F);
        Vector3f[] base = rim(-0.665F, 0.156F, 0.094F);
        faces.add(silverFace(0, top));
        faces.add(silverFace(3, base[3], base[2], base[1], base[0]));
        for (int i = 0; i < top.length; i++) {
            int j = (i + 1) % top.length;
            faces.add(silverFace(CAP_SILVER[i], top[i], base[i], base[j], top[j]));
        }
    }

    static void render(PoseStack.Pose pose, VertexConsumer consumer, int overlay) {
        for (Face face : MESH) {
            for (int i = 0; i < 4; i++) {
                // The material uses quads. Repeating a triangle's last vertex preserves its winding.
                int corner = Math.min(i, face.points.length - 1);
                Vector3f p = face.points[corner];
                consumer.addVertex(pose, p.x, p.y, p.z).setColor(-1)
                        .setUv(face.uv[2 * corner], face.uv[2 * corner + 1])
                        .setOverlay(overlay).setLight(LightTexture.FULL_BRIGHT)
                        .setNormal(pose, face.normal.x, face.normal.y, face.normal.z);
            }
        }
    }
}
