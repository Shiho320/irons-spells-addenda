package com.ironpatch.ironsspells.registry;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Creative tabs: a dedicated addon tab plus entries in Iron's equipment/material tabs. */
public final class ModCreativeTabs {
    private static final ResourceLocation IRONS_EQUIPMENT_TAB =
            ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "spellbook_equipment");
    private static final ResourceLocation IRONS_MATERIALS_TAB =
            ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "spellbook_materials");

    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, IronsSpellsAddenda.MOD_ID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> MAIN = TABS.register(
            "main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.irons_spells_addenda"))
                    .icon(() -> new ItemStack(ModItems.THUNDER_SPELL_BOOK.get()))
                    .displayItems((parameters, output) -> {
                        output.accept(ModItems.COPPER_TOME.get());
                        output.accept(ModItems.THUNDER_SPELL_BOOK.get());
                        output.accept(ModMachines.THUNDER_CAULDRON_ITEM.get());
                        output.accept(ModMachines.REDSTONE_INTERFACE_ITEM.get());
                        output.accept(ModItems.HOLY_CROSS.get());
                        output.accept(ModItems.WREATH_STAFF.get());
                        output.accept(ModItems.SAKURA_WREATH_STAFF.get());
                        output.accept(ModItems.ENDER_SCEPTER.get());
                        output.accept(ModItems.EVOCATION_STAFF.get());
                        output.accept(ModItems.HOLY_GOLD_INGOT.get());
                        output.accept(ModItems.CRIMSON_METAL_INGOT.get());
                        output.accept(ModItems.GOLDEN_CROSS.get());
                        output.accept(ModItems.HIGH_SEAL.get());
                        output.accept(ModItems.VOID_ECHO.get());
                        output.accept(ModItems.NAMELESS_GRIMOIRE.get());
                        output.accept(ModItems.WEAVE_STAFF_BLANK.get());
                        output.accept(ModItems.GLEAMING_GOLD_CROWN.get());
                        output.accept(ModItems.EMBER_CROWN.get());
                        output.accept(ModItems.FROST_CROWN.get());
                        output.accept(ModItems.SYLVAN_CROWN.get());
                        output.accept(ModItems.THUNDER_CROWN.get());
                        output.accept(ModItems.HOLY_GOLD_CROWN.get());
                        output.accept(ModItems.EVOKER_CROWN.get());
                        output.accept(ModItems.WATCHER_CROWN.get());
                        output.accept(ModItems.FALLEN_ANGEL_CROWN.get());
                        output.accept(ModItems.WREATH.get());
                        output.accept(ModItems.MAGIC_WREATH.get());
                        output.accept(ModItems.DEEPSEEK_STAFF.get());
                        output.accept(ModItems.GPT_STAFF.get());
                        output.accept(ModItems.GEMINI_STAFF.get());
                    })
                    .build());

    private ModCreativeTabs() {
    }

    public static void register(IEventBus modEventBus) {
        TABS.register(modEventBus);
    }

    /**
     * Adds our items to Iron's own tabs: staves and casting equipment to the
     * equipment tab, and the Nameless Grimoire / High Seal crafting materials to
     * the materials tab.
     */
    public static void addToIronsTabs(BuildCreativeModeTabContentsEvent event) {
        ResourceLocation tab = event.getTabKey().location();
        if (IRONS_EQUIPMENT_TAB.equals(tab)) {
            for (ItemStack stack : List.of(
                    new ItemStack(ModItems.COPPER_TOME.get()),
                    new ItemStack(ModItems.THUNDER_SPELL_BOOK.get()),
                    new ItemStack(ModItems.HOLY_CROSS.get()),
                    new ItemStack(ModItems.WREATH_STAFF.get()),
                    new ItemStack(ModItems.SAKURA_WREATH_STAFF.get()),
                    new ItemStack(ModItems.ENDER_SCEPTER.get()),
                    new ItemStack(ModItems.EVOCATION_STAFF.get()),
                    new ItemStack(ModItems.DEEPSEEK_STAFF.get()),
                    new ItemStack(ModItems.GPT_STAFF.get()),
                    new ItemStack(ModItems.GEMINI_STAFF.get()))) {
                event.accept(stack);
            }
        } else if (IRONS_MATERIALS_TAB.equals(tab)) {
            event.accept(new ItemStack(ModItems.HOLY_GOLD_INGOT.get()));
            event.accept(new ItemStack(ModItems.CRIMSON_METAL_INGOT.get()));
            event.accept(new ItemStack(ModItems.GOLDEN_CROSS.get()));
            event.accept(new ItemStack(ModItems.HIGH_SEAL.get()));
            event.accept(new ItemStack(ModItems.VOID_ECHO.get()));
            event.accept(new ItemStack(ModItems.NAMELESS_GRIMOIRE.get()));
            event.accept(new ItemStack(ModItems.WEAVE_STAFF_BLANK.get()));
        }
    }
}
