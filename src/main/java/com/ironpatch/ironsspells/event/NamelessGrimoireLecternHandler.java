package com.ironpatch.ironsspells.event;

import com.ironpatch.ironsspells.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.entity.LecternBlockEntity;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * A lectern holding the Nameless Grimoire does not open a readable book.
 *
 * <p>Normal right-click shows the same action-bar message as using the item in
 * hand.  Sneak-right-click takes the book back directly, without opening the
 * lectern UI; the lectern has to be broken for other books as usual.</p>
 */
public final class NamelessGrimoireLecternHandler {
    private NamelessGrimoireLecternHandler() {
    }

    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        Player player = event.getEntity();
        if (!(event.getLevel().getBlockEntity(event.getPos()) instanceof LecternBlockEntity lectern)) {
            return;
        }
        if (!lectern.getBook().is(ModItems.NAMELESS_GRIMOIRE.get())) {
            return;
        }

        if (player.isShiftKeyDown()) {
            if (!event.getLevel().isClientSide()) {
                ItemStack book = lectern.getBook().copy();
                lectern.setBook(ItemStack.EMPTY);
                LecternBlock.resetBookState(
                        player, event.getLevel(), event.getPos(), lectern.getBlockState(), false);
                player.getInventory().placeItemBackInInventory(book);
            }
            event.setCanceled(true);
            event.setCancellationResult(InteractionResult.SUCCESS);
            return;
        }

        if (!event.getLevel().isClientSide()) {
            player.displayClientMessage(
                    Component.translatable("message.irons_spells_addenda.nameless_grimoire.unreadable")
                            .withStyle(ChatFormatting.GRAY),
                    true);
        }
        event.setCanceled(true);
        event.setCancellationResult(InteractionResult.SUCCESS);
    }
}
