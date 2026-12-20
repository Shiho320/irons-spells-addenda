package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.item.FallenAngelCrownItem;
import com.ironpatch.ironsspells.registry.ModItems;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/**
 * Applies the Fallen Angel Crown's 15% lifesteal on damage the wearer deals.
 *
 * <p>Uses {@link LivingDamageEvent.Post}, whose {@code getNewDamage()} is the
 * final damage applied after armour, potion and other reductions. Healing is
 * capped by {@link LivingEntity#heal(float)} (never above maximum health).
 * The source-entity check follows ThunderCrownHandler: it covers melee,
 * projectiles and spells whose damage source resolves back to the wearer.</p>
 */
public final class FallenAngelCrownHandler {
    private FallenAngelCrownHandler() {
    }

    public static void onLivingDamagePost(LivingDamageEvent.Post event) {
        if (event.getEntity().level().isClientSide()) {
            return;
        }
        Entity sourceEntity = event.getSource().getEntity();
        if (!(sourceEntity instanceof LivingEntity wearer)) {
            return;
        }
        if (event.getEntity() == wearer || !wearer.isAlive()) {
            return;
        }
        if (!ModItems.FALLEN_ANGEL_CROWN.get().isWornInHeadBy(wearer)) {
            return;
        }
        float damage = event.getNewDamage();
        if (damage <= 0.0F) {
            return;
        }
        wearer.heal(damage * FallenAngelCrownItem.LIFESTEAL_FRACTION);
    }
}
