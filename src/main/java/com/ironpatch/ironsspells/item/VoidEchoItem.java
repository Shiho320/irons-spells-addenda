package com.ironpatch.ironsspells.item;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.NotNull;

/**
 * Void Echo: the weightless crystal left behind when an amethyst shard falls
 * into the void.  Its conversion and upward launch live in
 * {@code VoidEchoConversionHandler.onEntityTick}; this item keeps the entity
 * weightless and adds a faint drifting echo trail on the client.
 */
public class VoidEchoItem extends Item {
    public VoidEchoItem(Properties properties) {
        super(properties);
    }

    @Override
    public boolean onEntityItemUpdate(ItemStack stack, ItemEntity itemEntity) {
        Level level = itemEntity.level();
        if (level.isClientSide()) {
            // A sparse, upward-drifting echo trail.  The conversion itself also
            // emits a small burst and the amethyst resonance sound on the server.
            if (level.getRandom().nextFloat() < 0.12F) {
                double x = itemEntity.getX()
                        + (level.getRandom().nextDouble() - 0.5D) * 0.4D;
                double y = itemEntity.getY() + level.getRandom().nextDouble() * 0.4D;
                double z = itemEntity.getZ()
                        + (level.getRandom().nextDouble() - 0.5D) * 0.4D;
                level.addParticle(ParticleTypes.END_ROD, x, y, z, 0.0D, 0.02D, 0.0D);
                if (level.getRandom().nextFloat() < 0.35F) {
                    level.addParticle(ParticleTypes.REVERSE_PORTAL, x, y, z, 0.0D, 0.01D, 0.0D);
                }
            }
        } else {
            // Keep the echo weightless even if it was obtained outside the void
            // conversion (creative tab, command, another mod, etc.).
            itemEntity.setNoGravity(true);
        }
        return false;
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.void_echo.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
