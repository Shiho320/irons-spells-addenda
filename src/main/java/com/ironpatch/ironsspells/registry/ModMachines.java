package com.ironpatch.ironsspells.registry;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.cauldron.InkCauldronBlockEntity;
import com.ironpatch.ironsspells.cauldron.InkCauldronMenu;
import com.ironpatch.ironsspells.cauldron.RedstoneInterfaceBlock;
import com.ironpatch.ironsspells.cauldron.ThunderCauldronBlock;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModMachines {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(IronsSpellsAddenda.MOD_ID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(BuiltInRegistries.BLOCK_ENTITY_TYPE, IronsSpellsAddenda.MOD_ID);
    private static final DeferredRegister<MenuType<?>> MENUS =
            DeferredRegister.create(BuiltInRegistries.MENU, IronsSpellsAddenda.MOD_ID);

    public static final DeferredBlock<ThunderCauldronBlock> THUNDER_CAULDRON = BLOCKS.registerBlock(
            "thunder_cauldron", ThunderCauldronBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(2.0F).noOcclusion().sound(SoundType.METAL));
    public static final DeferredBlock<RedstoneInterfaceBlock> REDSTONE_INTERFACE = BLOCKS.registerBlock(
            "redstone_interface", RedstoneInterfaceBlock::new,
            BlockBehaviour.Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL)
                    .strength(0.5F).noOcclusion().pushReaction(PushReaction.DESTROY));

    public static final DeferredItem<BlockItem> THUNDER_CAULDRON_ITEM =
            ModItems.ITEMS.registerSimpleBlockItem(THUNDER_CAULDRON);
    public static final DeferredItem<BlockItem> REDSTONE_INTERFACE_ITEM =
            ModItems.ITEMS.registerSimpleBlockItem(REDSTONE_INTERFACE);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<InkCauldronBlockEntity>> CAULDRON_ENTITY =
            BLOCK_ENTITIES.register("thunder_cauldron",
                    () -> BlockEntityType.Builder.of(InkCauldronBlockEntity::new, THUNDER_CAULDRON.get()).build(null));
    public static final DeferredHolder<MenuType<?>, MenuType<InkCauldronMenu>> MENU = MENUS.register(
            "thunder_cauldron", () -> new MenuType<>(InkCauldronMenu::new, FeatureFlags.DEFAULT_FLAGS));

    private ModMachines() {
    }

    public static void register(IEventBus bus) {
        BLOCKS.register(bus);
        BLOCK_ENTITIES.register(bus);
        MENUS.register(bus);
        bus.addListener(ModMachines::registerCapabilities);
    }

    private static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, CAULDRON_ENTITY.get(),
                (machine, side) -> machine.itemHandler());
        event.registerBlockEntity(Capabilities.FluidHandler.BLOCK, CAULDRON_ENTITY.get(),
                (machine, side) -> machine.fluidHandler());
    }
}
