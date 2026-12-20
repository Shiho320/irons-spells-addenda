package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.item.WatcherCrownItem;
import com.ironpatch.ironsspells.registry.ModItems;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.living.MobEffectEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Watcher Crown's void rescue and Levitation immunity.
 *
 * <p>The crown remembers the last block the wearer stood on while wearing it.
 * If the wearer falls below the current dimension's minimum build height, the
 * handler teleports them back there, clears fall distance, plays the chorus
 * teleport sound at both ends and starts the crown's 60-second item cooldown.
 * The crown is not consumed.  If no remembered spot exists (or it is no longer
 * usable), a nearby solid surface is searched for instead.</p>
 *
 * <p>New Levitation effects are denied through {@link MobEffectEvent.Applicable};
 * {@link WatcherCrownItem#curioTick} removes an already-active Levitation effect
 * after equipping.  The school attribute modifiers are supplied by Curios and
 * are independent of the rescue cooldown.</p>
 */
public final class WatcherCrownHandler {
    private static final String SAFE_X_TAG =
            "irons_spells_addenda.watcher_crown.safe_x";
    private static final String SAFE_Y_TAG =
            "irons_spells_addenda.watcher_crown.safe_y";
    private static final String SAFE_Z_TAG =
            "irons_spells_addenda.watcher_crown.safe_z";
    private static final String SAFE_DIMENSION_TAG =
            "irons_spells_addenda.watcher_crown.safe_dimension";
    /** Horizontal radius (in blocks) for the emergency ground search. */
    private static final int SEARCH_RADIUS = 32;

    private WatcherCrownHandler() {
    }

    public static void onPlayerTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        if (!ModItems.WATCHER_CROWN.get().isWornInHeadBy(player)) {
            return;
        }
        ServerLevel level = player.serverLevel();
        if (player.getY() >= level.getMinBuildHeight()
                && player.onGround()
                && !player.isSpectator()) {
            rememberSafeGround(player, level);
        }
        if (player.getY() >= level.getMinBuildHeight()
                || player.isCreative()
                || player.isSpectator()
                || player.isDeadOrDying()
                || player.getCooldowns().isOnCooldown(ModItems.WATCHER_CROWN.get())) {
            return;
        }
        findSafeDestination(player, level).ifPresent(destination ->
                rescue(player, level, destination));
    }

    public static void onMobEffectApplicable(MobEffectEvent.Applicable event) {
        MobEffectInstance instance = event.getEffectInstance();
        if (instance == null || !instance.getEffect().is(MobEffects.LEVITATION)) {
            return;
        }
        LivingEntity entity = event.getEntity();
        if (ModItems.WATCHER_CROWN.get().isWornInHeadBy(entity)) {
            event.setResult(MobEffectEvent.Applicable.Result.DO_NOT_APPLY);
        }
    }

    private static void rememberSafeGround(ServerPlayer player, ServerLevel level) {
        CompoundTag data = player.getPersistentData();
        data.putDouble(SAFE_X_TAG, player.getX());
        data.putDouble(SAFE_Y_TAG, player.getY());
        data.putDouble(SAFE_Z_TAG, player.getZ());
        data.putString(SAFE_DIMENSION_TAG, level.dimension().location().toString());
    }

    private static Optional<Vec3> findSafeDestination(
            ServerPlayer player, ServerLevel level) {
        CompoundTag data = player.getPersistentData();
        String dimension = level.dimension().location().toString();
        if (data.contains(SAFE_DIMENSION_TAG)
                && dimension.equals(data.getString(SAFE_DIMENSION_TAG))) {
            Vec3 remembered = new Vec3(
                    data.getDouble(SAFE_X_TAG),
                    data.getDouble(SAFE_Y_TAG),
                    data.getDouble(SAFE_Z_TAG));
            if (isSafeDestination(player, level, remembered)) {
                return Optional.of(remembered);
            }
        }
        return findNearbyGround(player, level);
    }

    private static boolean isSafeDestination(
            ServerPlayer player, ServerLevel level, Vec3 destination) {
        if (destination.y < level.getMinBuildHeight()
                || destination.y >= level.getMaxBuildHeight()) {
            return false;
        }
        BlockPos supportPos = BlockPos.containing(
                destination.x, destination.y - 0.1D, destination.z);
        BlockState support = level.getBlockState(supportPos);
        if (support.getCollisionShape(level, supportPos).isEmpty()) {
            return false;
        }
        return level.noCollision(
                player,
                player.getBoundingBox().move(
                        destination.x - player.getX(),
                        destination.y - player.getY(),
                        destination.z - player.getZ()));
    }

    private static Optional<Vec3> findNearbyGround(
            ServerPlayer player, ServerLevel level) {
        int originX = player.blockPosition().getX();
        int originZ = player.blockPosition().getZ();
        for (int radius = 0; radius <= SEARCH_RADIUS; radius++) {
            for (int dx = -radius; dx <= radius; dx++) {
                for (int dz = -radius; dz <= radius; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != radius) {
                        continue;
                    }
                    int x = originX + dx;
                    int z = originZ + dz;
                    int surfaceY = level.getHeight(
                            Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
                    if (surfaceY <= level.getMinBuildHeight()) {
                        continue;
                    }
                    Vec3 candidate = new Vec3(x + 0.5D, surfaceY, z + 0.5D);
                    if (isSafeDestination(player, level, candidate)) {
                        return Optional.of(candidate);
                    }
                }
            }
        }
        return Optional.empty();
    }

    private static void rescue(
            ServerPlayer player, ServerLevel level, Vec3 destination) {
        double oldX = player.getX();
        double oldY = player.getY();
        double oldZ = player.getZ();
        if (player.isPassenger()) {
            player.stopRiding();
        }
        player.teleportTo(
                level,
                destination.x,
                destination.y,
                destination.z,
                player.getYRot(),
                player.getXRot());
        player.setDeltaMovement(Vec3.ZERO);
        player.resetFallDistance();
        player.getCooldowns().addCooldown(
                ModItems.WATCHER_CROWN.get(), WatcherCrownItem.RESCUE_COOLDOWN_TICKS);

        level.playSound(
                null,
                oldX,
                oldY,
                oldZ,
                SoundEvents.CHORUS_FRUIT_TELEPORT,
                SoundSource.PLAYERS,
                1.0F,
                1.0F);
        level.playSound(
                null,
                destination.x,
                destination.y,
                destination.z,
                SoundEvents.CHORUS_FRUIT_TELEPORT,
                SoundSource.PLAYERS,
                1.0F,
                1.0F);
        level.sendParticles(
                ParticleTypes.REVERSE_PORTAL,
                oldX,
                oldY,
                oldZ,
                24,
                0.4D,
                0.4D,
                0.4D,
                0.05D);
        level.sendParticles(
                ParticleTypes.REVERSE_PORTAL,
                destination.x,
                destination.y + 0.5D,
                destination.z,
                30,
                0.5D,
                0.7D,
                0.5D,
                0.05D);
        player.displayClientMessage(
                Component.translatable(
                                "message.irons_spells_addenda.watcher_crown.saved")
                        .withStyle(ChatFormatting.AQUA),
                true);
    }
}
