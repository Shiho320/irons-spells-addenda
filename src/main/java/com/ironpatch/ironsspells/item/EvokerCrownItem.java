package com.ironpatch.ironsspells.item;

import net.minecraft.core.Holder;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import top.theillusivec4.curios.api.SlotContext;

/**
 * The Evoker Crown: a school crown that also grants +1 Fortune and +1 Looting
 * while worn.
 *
 * <p>Curios already provides the loot hooks needed here: its Fortune and
 * Looting mixins add the values returned by
 * {@link #getFortuneLevel(SlotContext, LootContext, ItemStack)} and
 * {@link #getLootingLevel(SlotContext, LootContext, ItemStack)} to the loot
 * calculations. This mirrors the effect of Artifacts' Superstitious Hat (and
 * Lucky Scarf for Fortune) without needing their custom enchantment component
 * or mixins.</p>
 */
public class EvokerCrownItem extends SchoolCrownItem {
    public static final int FORTUNE_LEVEL_BONUS = 1;
    public static final int LOOTING_LEVEL_BONUS = 1;

    public EvokerCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }

    @Override
    public int getFortuneLevel(SlotContext slotContext, LootContext lootContext, ItemStack stack) {
        return HEAD_SLOT.equals(slotContext.identifier()) ? FORTUNE_LEVEL_BONUS : 0;
    }

    @Override
    public int getLootingLevel(SlotContext slotContext, LootContext lootContext, ItemStack stack) {
        return HEAD_SLOT.equals(slotContext.identifier()) ? LOOTING_LEVEL_BONUS : 0;
    }
}
