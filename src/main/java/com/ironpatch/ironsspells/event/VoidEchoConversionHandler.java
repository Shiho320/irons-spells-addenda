package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.registry.ModItems;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.event.tick.EntityTickEvent;

/**
 * Converts amethyst shards that have fallen into the void into Void Echoes.
 *
 * <p>This follows Create's Chromatic Compound -> Shadow Steel recipe: the item
 * has to cross the bottom of the world and be deep enough into its fall.  The
 * stack count is preserved and the new item is launched upward using the same
 * {@code (fallDistance + 3) / 50} blocks-per-tick formula as Create's Shadow
 * Steel, after which {@link com.ironpatch.ironsspells.item.VoidEchoItem} keeps
 * it weightless.  The item's collision handling and drag make it drift back
 * toward the height it fell from instead of teleporting.</p>
 */
public final class VoidEchoConversionHandler {
    /** Mirrors Create's "10 blocks past the world bottom" conversion margin. */
    private static final double VOID_FALL_MARGIN = 10.0D;
    /** Added to the item's fall distance before dividing by RISE_DIVISOR. */
    private static final double RISE_OFFSET = 3.0D;
    /** Converts fall distance into the initial upward speed, like Shadow Steel. */
    private static final double RISE_DIVISOR = 50.0D;

    private VoidEchoConversionHandler() {
    }

    public static void onEntityTick(EntityTickEvent.Post event) {
        if (!(event.getEntity() instanceof ItemEntity itemEntity)) {
            return;
        }
        Level level = itemEntity.level();
        if (level.isClientSide() || itemEntity.isRemoved()) {
            return;
        }
        ItemStack stack = itemEntity.getItem();
        if (!stack.is(Items.AMETHYST_SHARD)) {
            return;
        }
        int minBuildHeight = level.getMinBuildHeight();
        double y = itemEntity.getY();
        double dy = itemEntity.getDeltaMovement().y;
        if (y >= minBuildHeight || y - dy >= minBuildHeight - VOID_FALL_MARGIN) {
            return;
        }

        int count = stack.getCount();
        double riseSpeed = (itemEntity.fallDistance + RISE_OFFSET) / RISE_DIVISOR;
        itemEntity.setItem(new ItemStack(ModItems.VOID_ECHO.get(), count));
        itemEntity.setNoGravity(true);
        itemEntity.setDeltaMovement(0.0D, riseSpeed, 0.0D);
        itemEntity.setExtendedLifetime();

        level.playSound(
                null,
                itemEntity.blockPosition(),
                SoundEvents.AMETHYST_BLOCK_RESONATE,
                SoundSource.AMBIENT,
                0.85F,
                1.2F);
        if (level instanceof ServerLevel serverLevel) {
            double px = itemEntity.getX();
            double py = itemEntity.getY();
            double pz = itemEntity.getZ();
            serverLevel.sendParticles(
                    ParticleTypes.END_ROD, px, py, pz, 16, 0.3D, 0.3D, 0.3D, 0.02D);
            serverLevel.sendParticles(
                    ParticleTypes.REVERSE_PORTAL, px, py, pz, 12, 0.25D, 0.25D, 0.25D, 0.02D);
        }
    }
}
