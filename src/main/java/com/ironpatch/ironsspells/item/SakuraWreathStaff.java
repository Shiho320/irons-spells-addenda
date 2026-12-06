package com.ironpatch.ironsspells.item;

import net.minecraft.world.item.Item;

/**
 * The Sakura Staff: a cosmetic skin of the {@link WreathStaff}.
 *
 * <p>It shares the Wreath Staff's tier, so the main-hand bonuses are identical
 * (+15% Nature Spell Power, +5% Spell Power, +20% Mana Regeneration and the
 * 5 / 1.0 combat profile).  The two skins also share their renderer and geometry.</p>
 *
 * <p>The two staves are converted into each other with a smithing table
 * (see {@code recipe/sakura_wreath_staff.json} and
 * {@code recipe/wreath_staff_from_sakura.json}).</p>
 */
public class SakuraWreathStaff extends WreathStaff {
    public SakuraWreathStaff(Item.Properties properties) {
        super(properties);
    }

    @Override
    protected String tooltipKey() {
        return "tooltip.irons_spells_addenda.sakura_wreath_staff.desc";
    }
}
