package com.ironpatch.ironsspells.jei;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.registry.ModItems;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.registration.IRecipeRegistration;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/**
 * Optional JEI integration. JEI discovers this class through {@link JeiPlugin}
 * when JEI is installed; without JEI the class is never loaded.
 *
 * <p>Registers one item information page for Void Echo, in the same way Iron's
 * own JEI plugin adds the guide entries for Crimson Essence and Dragonskin.
 * The page is shown on the item's "Uses" tab and explains how to obtain it.</p>
 */
@JeiPlugin
public final class AddendaJeiPlugin implements IModPlugin {
    private static final ResourceLocation UID =
            IronsSpellsAddenda.id("jei_plugin");

    @Override
    public ResourceLocation getPluginUid() {
        return UID;
    }

    @Override
    public void registerRecipes(IRecipeRegistration registration) {
        registration.addItemStackInfo(
                new ItemStack(ModItems.VOID_ECHO.get()),
                Component.translatable(
                        "item.irons_spells_addenda.void_echo.guide"));
    }
}
