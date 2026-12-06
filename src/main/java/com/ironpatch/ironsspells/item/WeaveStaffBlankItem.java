package com.ironpatch.ironsspells.item;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * The Weave Staff Blank: the shared, unfinished base of the 0.4.3 AI staves.
 *
 * <p>It is a crafting material, not a casting staff.  The silver-blue weave is
 * deliberately empty at the heart: the three AI staves are three different
 * "fine-tunes" of this same blank, and the blank itself has no school, no
 * attributes and no spell container.</p>
 */
public class WeaveStaffBlankItem extends Item {
    public WeaveStaffBlankItem(Item.Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.weave_staff_blank.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
