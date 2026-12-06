package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.item.HolyCrossStaff;
import com.ironpatch.ironsspells.registry.ModItems;
import io.redspace.ironsspellbooks.api.events.ModifySpellLevelEvent;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;

/**
 * Grants one extra level to Divine Smite (神圣打击) while the Holy Cross is held
 * in the caster's main hand.
 *
 * <p>Iron's Spells implements the Cursed Doll Spellbook's (噬血邪典) +1 spell
 * levels with {@link io.redspace.ironsspellbooks.api.item.curios.AffinityData}.
 * That path is only scanned from equipped Curios, so a main-hand staff cannot
 * use it directly. {@link ModifySpellLevelEvent} is Iron's public hook at the
 * exact same point in {@code AbstractSpell#getLevelFor}: it is posted after the
 * affinity bonuses are summed and before the final cast level is returned.</p>
 */
public final class HolyCrossLevelHandler {
    private HolyCrossLevelHandler() {
    }

    public static void onModifySpellLevel(ModifySpellLevelEvent event) {
        LivingEntity caster = event.getEntity();
        if (caster == null) {
            return;
        }
        if (!event.getSpell().getSpellResource().equals(SpellRegistry.DIVINE_SMITE_SPELL.get().getSpellResource())) {
            return;
        }
        ItemStack mainHand = caster.getMainHandItem();
        if (mainHand.is(ModItems.HOLY_CROSS.get())) {
            event.addLevels(HolyCrossStaff.DIVINE_SMITE_LEVEL_BONUS);
        }
    }
}
