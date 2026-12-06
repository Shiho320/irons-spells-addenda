package com.ironpatch.ironsspells.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;

final class EvocationStaffOrnaments {
    private record Rune(float x, float y, float z, float size) {}

    /** Starting at the outer left margin, then following the crown to the outer right. */
    private static final Rune[] RUNES = {
            new Rune(2.95F, 17.65F, 9.25F, 0.65F), new Rune(3.05F, 20.45F, 9.90F, 0.93F),
            new Rune(3.60F, 23.57F, 9.35F, 0.69F), new Rune(6.15F, 24.12F, 8.95F, 0.68F),
            new Rune(9.22F, 24.55F, 8.85F, 0.86F), new Rune(12.52F, 23.75F, 9.50F, 0.64F),
            new Rune(13.05F, 21.50F, 9.75F, 0.91F), new Rune(13.02F, 18.65F, 9.35F, 0.75F)
    };

    private EvocationStaffOrnaments() {
    }

    static void render(PoseStack pose, VertexConsumer ink, double ticks, int light, int overlay) {
        for (int i = 0; i < RUNES.length; i++) {
            Rune rune = RUNES[i];
            double phase = ticks * 0.062 + i * 2.03;
            pose.pushPose();
            pose.translate(rune.x + 0.065 * Math.cos(phase), rune.y + 0.22 * Math.sin(phase), rune.z);
            pose.mulPose(Axis.ZP.rotationDegrees((float) (7.0 * Math.sin(phase + 0.7))));
            float half = rune.size * 0.5F;
            int u = 48 + (i % 2) * 8;
            int v = (i / 2) * 8;
            EvocationStaffPageModel.panel(pose.last(), ink, EvocationStaffRenderer.FULL_BRIGHT, overlay,
                    -half, 0, half, 0, -half, half, u, u + 8, v, v, 8);
            pose.popPose();
        }
        chain(pose, ink, light, overlay, -1, ticks * 0.075);
        chain(pose, ink, light, overlay, 1, ticks * 0.075 + 1.3);
    }

    private static void chain(PoseStack pose, VertexConsumer ink, int light, int overlay, int side, double phase) {
        pose.pushPose();
        pose.translate(8.0F + side * 3.95F, 12.95F, 8.50F);
        pose.mulPose(Axis.ZP.rotationDegrees((float) (side * 2.5 + 3.8 * Math.sin(phase))));
        for (int i = 0; i < 4; i++) {
            // Alternate the links in depth so the holes remain open from oblique views.
            pose.pushPose();
            pose.translate(0.0F, -0.32F - i * 0.62F, 0.0F);
            pose.mulPose(Axis.YP.rotationDegrees(side * (i % 2 == 0 ? 15.0F : 63.0F)));
            EvocationStaffPageModel.panel(pose.last(), ink, light, overlay,
                    -0.325F, 0, 0.325F, 0, -0.49F, 0.49F, 48, 56, 32, 32, 12);
            pose.popPose();
        }
        pose.popPose();
    }
}
