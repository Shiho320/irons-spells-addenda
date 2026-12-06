package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.neoforged.neoforge.client.NeoForgeRenderTypes;
import org.joml.Vector3f;

final class DeepseekStaffGemModel {
    static final RenderType MATERIAL = NeoForgeRenderTypes.getUnlitTranslucent(
            IronsSpellsAddenda.id("textures/item/deepseek_staff_gem.png"), false);

    // Two diamond cross-sections form a waist between the upper and lower tips.
    private static final Vector3f[] POINTS = {
            new Vector3f(0, 2, 0),
            new Vector3f(-1.45F, 0.90F, 0), new Vector3f(-0.20F, 0.90F, 0.425F),
            new Vector3f(1.45F, 0.90F, 0), new Vector3f(0.14F, 0.90F, -0.425F),
            new Vector3f(-1.45F, -0.90F, 0), new Vector3f(-0.20F, -0.90F, 0.425F),
            new Vector3f(1.45F, -0.90F, 0), new Vector3f(0.14F, -0.90F, -0.425F),
            new Vector3f(0, -2, 0)
    };
    // Each side has a crown, waist and pavilion. Repeating the final vertex encodes a triangle.
    private static final int[][] FACES = {
            {0, 1, 2, 2}, {5, 6, 2, 1}, {9, 6, 5, 5},
            {0, 2, 3, 3}, {6, 7, 3, 2}, {9, 7, 6, 6},
            {0, 3, 4, 4}, {7, 8, 4, 3}, {9, 8, 7, 7},
            {0, 4, 1, 1}, {8, 5, 1, 4}, {9, 5, 8, 8}
    };
    private static final Vector3f[] NORMALS = faceNormals();

    private DeepseekStaffGemModel() {}

    private static Vector3f[] faceNormals() {
        Vector3f[] normals = new Vector3f[FACES.length];
        for (int i = 0; i < FACES.length; i++) {
            int[] face = FACES[i];
            Vector3f a = POINTS[face[0]];
            Vector3f ab = new Vector3f(POINTS[face[1]]).sub(a);
            Vector3f ac = new Vector3f(POINTS[face[2]]).sub(a);
            normals[i] = ab.cross(ac).normalize();
        }
        return normals;
    }

    static void render(PoseStack.Pose pose, VertexConsumer consumer, int overlay) {
        for (int i = 0; i < FACES.length; i++) {
            Vector3f normal = NORMALS[i];
            int side = i / 3;
            for (int corner : FACES[i]) {
                Vector3f point = POINTS[corner];
                // Front facets share a continuous painting. Each back half has its own dark strip.
                float u = side < 2 ? 7.0F + point.x * (6.5F / 1.45F) : 14.5F + (side - 2);
                float v = 8.0F - point.y * 3.75F;
                consumer.addVertex(pose, point.x, point.y, point.z).setColor(-1)
                        .setUv(u / 16.0F, v / 16.0F).setOverlay(overlay).setLight(LightTexture.FULL_BRIGHT)
                        .setNormal(pose, normal.x, normal.y, normal.z);
            }
        }
    }
}
