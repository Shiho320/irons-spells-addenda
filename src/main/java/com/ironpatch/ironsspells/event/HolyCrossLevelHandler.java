package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.compat.IronCompat;
import net.neoforged.bus.api.IEventBus;

/**
 * Grants one extra level to Divine Smite (神圣打击) while the Holy Cross is held
 * in the caster's main hand.
 *
 * <p>Iron's affinities only scan equipped Curios, so a main-hand staff cannot use
 * them directly.  Instead the level is adjusted in Iron's public level hook:
 * {@code ModifySpellLevelEvent} on 3.x and
 * {@code BuildCastContextEvent.Level} on 4.x.  {@link IronCompat} registers the
 * listener for whichever version is installed.</p>
 */
public final class HolyCrossLevelHandler {
    private HolyCrossLevelHandler() {
    }

    public static void register(IEventBus bus) {
        IronCompat.registerLevelListener(bus);
    }
}
