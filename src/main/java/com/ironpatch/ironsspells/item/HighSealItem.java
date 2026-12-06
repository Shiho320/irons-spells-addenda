package com.ironpatch.ironsspells.item;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * The High Seal: the badge the Calamity Chancellor awards to the strongest
 * evokers.
 *
 * <p>It is a crafting material, not a wearable charm: the seal explains why
 * the archevokers are a cut above ordinary evokers, and it is the evocation
 * focus used by the planned Evoker Spell Book recipe and the future crown
 * line.  It deliberately has no player-facing attribute effect.</p>
 */
public class HighSealItem extends Item {
    public HighSealItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.high_seal.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
