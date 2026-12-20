package com.ironpatch.ironsspells.item;

import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;

/**
 * The Watcher Crown: the ender-school crown, forged from the void echo and an
 * ender rune.  Its school modifier and base headwear effects come from
 * {@link SchoolCrownItem}; {@code WatcherCrownHandler} handles the void rescue
 * and the immunity to new Levitation effects.  This class also clears an
 * already-active Levitation effect while the crown stays in the head slot.
 */
public class WatcherCrownItem extends SchoolCrownItem {
    /** A rescued wearer cannot be rescued again until this many ticks pass. */
    public static final int RESCUE_COOLDOWN_TICKS = 20 * 60;

    public WatcherCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }

    @Override
    public void curioTick(SlotContext slotContext, ItemStack stack) {
        super.curioTick(slotContext, stack);
        if (HEAD_SLOT.equals(slotContext.identifier())) {
            slotContext.entity().removeEffect(MobEffects.LEVITATION);
        }
    }
}
