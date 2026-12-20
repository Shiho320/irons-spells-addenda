package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.registry.ModItems;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * Applies the Ember Crown's fire immunity the same way Iron's Fireward Ring
 * does: cancel {@code DamageTypeTags.IS_FIRE} incoming damage and clear fire.
 *
 * <p>The Frost Crown and Sylvan Crown use the same per-tick hooks as Iron's
 * Frostward Ring and Poisonward Ring; see {@code SchoolCrownItem#curioTick} and
 * {@code SchoolCrownItem#canWalkOnPowderedSnow}.  The fire ward is event-based
 * because that is how Fireward Ring does it.</p>
 */
public final class CrownImmunityHandler {
    private CrownImmunityHandler() {
    }

    public static void onLivingIncomingDamage(LivingIncomingDamageEvent event) {
        LivingEntity entity = event.getEntity();
        if (entity.level().isClientSide()) {
            return;
        }
        if (!event.getSource().is(DamageTypeTags.IS_FIRE)) {
            return;
        }
        if (ModItems.EMBER_CROWN.get().isWornInHeadBy(entity)) {
            entity.clearFire();
            event.setCanceled(true);
        }
    }
}
