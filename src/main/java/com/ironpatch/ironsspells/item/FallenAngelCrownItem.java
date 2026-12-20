package com.ironpatch.ironsspells.item;

import net.minecraft.core.Holder;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.item.Item;

/**
 * The Fallen Angel Crown: the blood-school crown forged in the dark-red
 * palette of Crimson Essence. Its +10% blood spell power and the other base
 * headwear effects come from {@link SchoolCrownItem}; the 15% lifesteal on
 * outgoing damage is applied by {@code FallenAngelCrownHandler}.
 *
 * <p>The crown intentionally has no smithing recipe yet. It is available
 * through the creative tab / commands while its planned Blood Staff (Fallen
 * Cross) material line is still unfinished.</p>
 */
public class FallenAngelCrownItem extends SchoolCrownItem {
    /** Fraction of the damage actually applied that is returned as healing. */
    public static final float LIFESTEAL_FRACTION = 0.15F;

    public FallenAngelCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }
}
