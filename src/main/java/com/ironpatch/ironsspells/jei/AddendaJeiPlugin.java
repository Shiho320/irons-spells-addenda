package com.ironpatch.ironsspells.jei;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.cauldron.InkRecipes;
import com.ironpatch.ironsspells.registry.ModItems;
import com.ironpatch.ironsspells.registry.ModMachines;
import java.math.BigDecimal;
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
 * <p>The cauldron shares Iron's recipe display. Only its operating notes
 * and the acquisition guide for Void Echo are added here.</p>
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
        String chance = BigDecimal.valueOf(InkRecipes.recycleChance())
                .movePointRight(2).stripTrailingZeros().toPlainString() + "%";
        registration.addItemStackInfo(
                new ItemStack(ModMachines.THUNDER_CAULDRON_ITEM.get()),
                Component.translatable("jei.irons_spells_addenda.thunder_cauldron", chance));
    }
}
