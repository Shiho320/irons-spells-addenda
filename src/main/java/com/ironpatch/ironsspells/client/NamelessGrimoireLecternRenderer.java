package com.ironpatch.ironsspells.client;

import com.ironpatch.ironsspells.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.LecternRenderer;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Lectern renderer that uses the Nameless Grimoire's open HEAD item model.
 *
 * <p>Every other lectern book is delegated to the normal {@link LecternRenderer},
 * including Iron's mixin.</p>
 */
public final class NamelessGrimoireLecternRenderer implements BlockEntityRenderer<LecternBlockEntity> {
    private final LecternRenderer vanilla;

    public NamelessGrimoireLecternRenderer(BlockEntityRendererProvider.Context context) {
        this.vanilla = new LecternRenderer(context);
    }

    @Override
    public void render(LecternBlockEntity lectern, float partialTick, PoseStack pose,
                       MultiBufferSource buffer, int light, int overlay) {
        ItemStack book = lectern.getBook();
        BlockState state = lectern.getBlockState();
        if (!book.is(ModItems.NAMELESS_GRIMOIRE.get())
                || !state.getValue(LecternBlock.HAS_BOOK)) {
            this.vanilla.render(lectern, partialTick, pose, buffer, light, overlay);
            return;
        }

        pose.pushPose();
        pose.translate(0.5F, 1.0625F, 0.5F);
        float yRot = state.getValue(LecternBlock.FACING).getClockWise().toYRot();
        pose.mulPose(Axis.YP.rotationDegrees(-yRot));
        pose.mulPose(Axis.ZP.rotationDegrees(67.5F));
        // The transform Iron's LecternRendererMixin uses for SpellBook items.
        pose.mulPose(Axis.XP.rotationDegrees(-90.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(90.0F));
        pose.mulPose(Axis.YP.rotationDegrees(180.0F));
        pose.translate(0.125F, -0.625F, 0.125F);
        Minecraft.getInstance().getItemRenderer().renderStatic(
                book,
                ItemDisplayContext.HEAD,
                light,
                overlay,
                pose,
                buffer,
                lectern.getLevel(),
                0);
        pose.popPose();
    }
}
