package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.registry.ModItems;
import com.ironpatch.ironsspells.registry.ModTriggers;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.damage.SpellDamageSource;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/**
 * Awards the two Holy Cross combat advancements:
 *
 * <ul>
 *   <li>{@code holy_cross_melee} — the player lands a melee hit while the Holy
 *       Cross is in the main hand. The target does not have to die.</li>
 *   <li>{@code divine_smite_80} — a Divine Smite cast while holding the Holy
 *       Cross deals at least 80 damage to a target in one hit.</li>
 * </ul>
 *
 * <p>The checks live here rather than in advancement predicates because the
 * vanilla triggers expose neither the held weapon nor the Iron's spell that
 * produced the damage. The JSON criteria simply point at the custom triggers in
 * {@link ModTriggers}.</p>
 */
public final class HolyCrossAdvancementHandler {
    /** Minimum single-hit Divine Smite damage for the hidden challenge. */
    public static final float DIVINE_SMITE_DAMAGE_THRESHOLD = 80.0F;

    private HolyCrossAdvancementHandler() {
    }

    public static void onLivingDamagePost(LivingDamageEvent.Post event) {
        LivingEntity target = event.getEntity();
        if (target.level().isClientSide()) {
            return;
        }
        DamageSource source = event.getSource();
        if (!(source.getEntity() instanceof ServerPlayer player)) {
            return;
        }
        boolean staffInMainHand = player.getMainHandItem().is(ModItems.HOLY_CROSS.get());

        // Melee hit with the Holy Cross: direct player damage, no projectiles,
        // explosions or spell damage, and at least some damage was delivered.
        if (staffInMainHand
                && source.getDirectEntity() == player
                && !(source instanceof SpellDamageSource)
                && !source.is(DamageTypeTags.IS_PROJECTILE)
                && !source.is(DamageTypeTags.IS_EXPLOSION)
                && event.getBlockedDamage() <= 0.0F
                && event.getOriginalDamage() > 0.0F) {
            ModTriggers.HOLY_CROSS_MELEE.get().trigger(player);
        }

        if (!(source instanceof SpellDamageSource spellSource)) {
            return;
        }
        if (!spellSource.spell().getSpellResource().equals(SpellRegistry.DIVINE_SMITE_SPELL.get().getSpellResource())) {
            return;
        }
        if (!staffInMainHand) {
            return;
        }
        // Use the hit's damage value (before armour/absorption), but ignore hits
        // that were fully stopped by a shield. Overkill damage still counts.
        if (event.getBlockedDamage() > 0.0F || event.getOriginalDamage() < DIVINE_SMITE_DAMAGE_THRESHOLD) {
            return;
        }
        ModTriggers.DIVINE_SMITE_80.get().trigger(player);
    }
}
