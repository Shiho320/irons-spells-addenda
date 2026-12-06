package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.RenderType;

/** A closed, double-terminated gem. Geometry and per-facet UVs are shared by all stacks. */
public final class WreathStaffCrystalModel {
    static final RenderType MATERIAL = RenderType.entitySolid(
            IronsSpellsAddenda.id("textures/item/wreath_staff_crystal.png"));
    static final RenderType SAKURA_MATERIAL = RenderType.entitySolid(
            IronsSpellsAddenda.id("textures/item/sakura_wreath_staff_crystal.png"));

    private WreathStaffCrystalModel() {}

    static void render(PoseStack.Pose pose, VertexConsumer consumer, int light, int overlay) {
        for (int f = 0; f < WreathStaffCrystalMesh.FACES.length; f++) {
            int[] face = WreathStaffCrystalMesh.FACES[f];
            float[] normal = WreathStaffCrystalMesh.NORMALS[f];
            float[] uv = WreathStaffCrystalMesh.UV[f];
            // Entity render types use QUADS. Repeating C emits ABC and a zero-area ACC.
            for (int corner = 0; corner < 4; corner++) {
                int k = Math.min(corner, 2);
                float[] p = WreathStaffCrystalMesh.POINTS[face[k]];
                consumer.addVertex(pose, p[0], p[1], p[2])
                        .setColor(-1).setUv(uv[k * 2], uv[k * 2 + 1])
                        .setOverlay(overlay).setLight(light)
                        .setNormal(pose, normal[0], normal[1], normal[2]);
            }
        }
    }
}
