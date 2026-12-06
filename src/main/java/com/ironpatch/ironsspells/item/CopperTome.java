package com.ironpatch.ironsspells.item;

import io.redspace.ironsspellbooks.item.SpellBook;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * The unpowered copper-shelled tome.
 *
 * <p>Stat-wise it is identical to Iron's Spells' "Ironbound Tome" (iron_spell_book):
 * six spell slots, uncommon rarity, fire resistant, no attribute bonuses. It is the
 * crafting base that can be awakened into the Thunder Tome by lightning.</p>
 */
public class CopperTome extends SpellBook {
    /** Same number of spell slots as the iron-bound tome it is crafted from. */
    public static final int SPELL_SLOTS = 6;

    public CopperTome(Item.Properties properties) {
        super(SPELL_SLOTS, properties);
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, TooltipContext context, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.copper_tome.hint")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
