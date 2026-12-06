package com.ironpatch.ironsspells.item;

import io.redspace.ironsspellbooks.item.ILecternPlaceable;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.NotNull;

/**
 * The Nameless Grimoire: a material book covered in writing the player cannot read.
 *
 * <p>Unlike Iron's Spells' spell books, this item has no spell container and is
 * not registered as a Curios spell book or as equipment.  Right-clicking it only
 * proves that the script is unreadable; it is a crafting material for the Evoker
 * Spell Book and the Grimoire Staff, and can be placed on a lectern or chiseled
 * bookshelf.  The finished staffs are the actual casting implements.</p>
 */
public class NamelessGrimoire extends Item implements ILecternPlaceable {
    public NamelessGrimoire(Item.Properties properties) {
        super(properties);
    }

    /**
     * The lectern is allowed to open the grimoire, but the text stays in the
     * illagers' script: the pages use the vanilla {@code illageralt} font, so
     * the player still cannot read them.
     */
    @Override
    public List<Component> getPages(ItemStack stack) {
        return List.of(
                unreadablePage("THE WORDS WRITHE AND REFUSE TO BE READ"),
                unreadablePage("YOU TURN THE PAGE. THE SCRIPT TURNS WITH IT."));
    }

    private static Component unreadablePage(String text) {
        return Component.literal(text)
                .withStyle(Style.EMPTY.withFont(ResourceLocation.withDefaultNamespace("illageralt")));
    }

    /**
     * Shows the "cannot read it" feedback on the action bar.  The method runs on
     * both sides, but the message is only sent from the server so it is not
     * duplicated; the returned result still swings the arm on both sides.
     */
    @Override
    public @NotNull InteractionResultHolder<ItemStack> use(
            @NotNull Level level, @NotNull Player player, @NotNull InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide) {
            player.displayClientMessage(
                    Component.translatable("message.irons_spells_addenda.nameless_grimoire.unreadable")
                            .withStyle(ChatFormatting.GRAY),
                    true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.nameless_grimoire.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
