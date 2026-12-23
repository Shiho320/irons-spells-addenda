package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.item.ThunderCrownItem;
import com.ironpatch.ironsspells.registry.ModItems;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;

/**
 * Applies the Thunder Crown's all-damage bonus: +20% normally, rising to +40%
 * during thunderstorms.
 *
 * <p>Uses {@link LivingDamageEvent.Pre} so the bonus applies to the final
 * outgoing damage of every damage type (melee, spells, projectiles, etc.),
 * rather than only changing the attack-damage attribute. The movement-speed
 * half of the effect lives in {@link ThunderCrownItem#curioTick}.</p>
 */
public final class ThunderCrownHandler {
    private ThunderCrownHandler() {
    }

    public static void onLivingDamagePre(LivingDamageEvent.Pre event) {
        if (event.getEntity().level().isClientSide()) {
            return;
        }
        Entity sourceEntity = event.getSource().getEntity();
        if (!(sourceEntity instanceof LivingEntity wearer)) {
            return;
        }
        if (!ModItems.THUNDER_CROWN.get().isWornInHeadBy(wearer)) {
            return;
        }
        float bonus = (float) (wearer.level().isThundering()
                ? ThunderCrownItem.THUNDER_ALL_DAMAGE_BONUS
                : ThunderCrownItem.ALL_DAMAGE_BONUS);
        event.setNewDamage(event.getNewDamage() * (1.0F + bonus));
    }
}
