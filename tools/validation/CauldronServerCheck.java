package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.registry.ModMachines;
import io.redspace.ironsspellbooks.config.spell_config.SpellConfigManager;
import io.redspace.ironsspellbooks.item.spell_containers.ScrollContainer;
import io.redspace.ironsspellbooks.config.ServerConfigs;
import io.redspace.ironsspellbooks.recipe_types.alchemist_cauldron.BrewAlchemistCauldronRecipe;
import io.redspace.ironsspellbooks.registries.ItemRegistry;
import io.redspace.ironsspellbooks.registries.SpellRegistry;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.component.BlockItemStateProperties;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.OnDatapackSyncEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.fluids.FluidStack;

import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.FIRST_PRODUCT;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.GLASS;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.INPUT_SLOTS;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.MACHINE_SLOTS;
import static net.neoforged.neoforge.fluids.capability.IFluidHandler.FluidAction.EXECUTE;
import static net.neoforged.neoforge.fluids.capability.IFluidHandler.FluidAction.SIMULATE;

/** Only included in the separate, throwaway development server, never in the mod jar. */
@EventBusSubscriber(modid = IronsSpellsAddenda.MOD_ID)
public final class CauldronServerCheck {
    private static final BlockPos POS = new BlockPos(8, 128, 8);
    private final ServerLevel world;
    private final Player player;
    private InkCauldronBlockEntity machine;
    private InkCauldronMenu menu;
    private int checks;

    private CauldronServerCheck(ServerLevel world) {
        this.world = world;
        player = FakePlayerFactory.getMinecraft(world);
        player.setPos(POS.getCenter());
    }

    @SubscribeEvent
    public static void run(ServerStartedEvent event) {
        var server = event.getServer();
        if (!Boolean.getBoolean("irons_spells_addenda.cauldronCheck")
                || !server.getWorldData().getLevelName().equals("cauldron-check")) {
            return;
        }
        try {
            // Iron's loads spell levels and rarities on the first sync. No players join this server.
            SpellConfigManager.onDatapackSync(new OnDatapackSyncEvent(server.getPlayerList(), null));
            var test = new CauldronServerCheck(server.overworld());
            test.placement();
            test.automation();
            test.ninthInput();
            test.legacySlots();
            test.parallelAndRedstone();
            test.chain();
            test.preloadedChain();
            test.mixedInk();
            test.continuousFeed();
            test.combineIntermediate(false);
            test.combineIntermediate(true);
            test.partialLegendary(0, 64, 250);
            test.partialLegendary(1, 32, 500);
            test.reservedBottles();
            test.intermittentPipe();
            test.legendary();
            int lanes = CauldronConfig.PARALLEL_BATCHES.get();
            try {
                CauldronConfig.PARALLEL_BATCHES.set(1);
                test.partialLegendary(0, 64, 250);
                test.partialLegendary(1, 32, 500);
                test.legendary();
            } finally {
                CauldronConfig.PARALLEL_BATCHES.set(lanes);
            }
            test.washing();
            test.washingInputs();
            test.parallelWashing();
            test.clearAndBreak();
            test.reloadRecipes();
            IronsSpellsAddenda.LOGGER.info("CAULDRON PASS: {} checks", test.checks);
        } catch (Throwable error) {
            IronsSpellsAddenda.LOGGER.error("CAULDRON FAIL", error);
            throw new AssertionError("Cauldron verification failed", error);
        } finally {
            server.halt(false);
        }
    }

    private void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
        checks++;
    }

    private void reset() {
        for (BlockPos p : BlockPos.betweenClosed(POS.offset(-2, -1, -2), POS.offset(2, 2, 2))) {
            world.setBlockAndUpdate(p, Blocks.AIR.defaultBlockState());
        }
        world.setBlockAndUpdate(POS, ModMachines.THUNDER_CAULDRON.get().defaultBlockState());
        machine = (InkCauldronBlockEntity) world.getBlockEntity(POS);
        menu = new InkCauldronMenu(1, player.getInventory(), machine);
    }

    private void ticks(int count) {
        for (int i = 0; i < count; i++) {
            machine.tick(world, RedstoneInterfaceBlock.isPaused(world, POS));
        }
    }

    private void placement() {
        reset();
        var item = ModMachines.REDSTONE_INTERFACE_ITEM.get();
        var north = new BlockHitResult(POS.getCenter(), Direction.NORTH, POS, false);
        var conflicting = new ItemStack(item);
        conflicting.set(DataComponents.BLOCK_STATE,
                BlockItemStateProperties.EMPTY.with(RedstoneInterfaceBlock.FACING, Direction.EAST));
        check(!item.place(new BlockPlaceContext(player, InteractionHand.MAIN_HAND, conflicting, north)).consumesAction()
                && world.isEmptyBlock(POS.north()), "A stack component must not redirect the interface");
        for (Direction side : Direction.values()) {
            var stack = new ItemStack(item);
            var hit = north.withDirection(side);
            var result = item.place(new BlockPlaceContext(player, InteractionHand.MAIN_HAND, stack, hit));
            var pos = POS.relative(side);
            var state = world.getBlockState(pos);
            if (side.getAxis().isHorizontal()) {
                check(result.consumesAction() && state.is(ModMachines.REDSTONE_INTERFACE.get())
                        && state.getValue(RedstoneInterfaceBlock.FACING) == side.getOpposite(), "Attach on " + side);
                check(world.getCapability(Capabilities.ItemHandler.BLOCK, pos, side) == null
                        && world.getCapability(Capabilities.FluidHandler.BLOCK, pos, side) == null,
                        "Redstone-only interface on " + side);
            } else {
                check(!result.consumesAction() && state.isAir() && !stack.isEmpty(), "Reject " + side);
            }
        }
    }

    private void automation() {
        reset();
        check(menu.target() == -1 && !menu.washing(), "Default mode and target");
        for (Direction side : Direction.values()) {
            var items = world.getCapability(Capabilities.ItemHandler.BLOCK, POS, side);
            var fluids = world.getCapability(Capabilities.FluidHandler.BLOCK, POS, side);
            check(items != null && fluids != null, "Missing port on " + side);
            check(items.getSlots() == MACHINE_SLOTS
                    && items.insertItem(FIRST_PRODUCT, new ItemStack(InkRecipes.bottle(0)), true).getCount() == 1,
                    "Output slot accepted an item");
            check(fluids.fill(new FluidStack(InkRecipes.fluid(0), 5000), SIMULATE) == 4000
                    && fluids.getFluidInTank(0).isEmpty(), "Simulated fill mutated a tank");
        }
        world.setBlockAndUpdate(POS.above(), Blocks.HOPPER.defaultBlockState());
        world.setBlockAndUpdate(POS.below(), Blocks.HOPPER.defaultBlockState());
        var top = (HopperBlockEntity) world.getBlockEntity(POS.above());
        var bottom = (HopperBlockEntity) world.getBlockEntity(POS.below());
        top.setItem(0, new ItemStack(InkRecipes.bottle(0), 4));
        top.setItem(1, new ItemStack(Items.COPPER_INGOT));
        top.setItem(2, new ItemStack(Items.GLASS_BOTTLE));
        for (int i = 0; i < 60; i++) {
            HopperBlockEntity.pushItemsTick(world, POS.above(), top.getBlockState(), top);
        }
        check(top.isEmpty() && machine.getItem(0).getCount() == 4 && machine.getItem(1).is(Items.COPPER_INGOT)
                && machine.getItem(GLASS).is(Items.GLASS_BOTTLE), "Hopper input failed");
        check(!HopperBlockEntity.suckInItems(world, bottom) && bottom.isEmpty(), "Hopper extracted raw inputs");
        for (int slot = 0; slot <= GLASS; slot++) {
            check(machine.itemHandler().extractItem(slot, 1, false).isEmpty(), "Pipe extracted input " + slot);
        }
        check(menu.clickMenuButton(player, 2), "Select uncommon");
        ticks(100);
        check(machine.getItem(FIRST_PRODUCT + 1).is(InkRecipes.bottle(1)), "Brew and bottle uncommon");
        check(HopperBlockEntity.suckInItems(world, bottom) && bottom.getItem(0).is(InkRecipes.bottle(1))
                && machine.getItem(GLASS).getCount() == 4, "Hopper product extraction");
        check(!HopperBlockEntity.suckInItems(world, bottom), "Hopper extracted leftover glass");
    }

    private void shiftIn(ItemStack stack) {
        var source = menu.getSlot(MACHINE_SLOTS);
        source.set(stack);
        check(!menu.quickMoveStack(player, MACHINE_SLOTS).isEmpty() && !source.hasItem(),
                "Shift-click from player inventory");
    }

    private void ninthInput() {
        reset();
        check(INPUT_SLOTS == 9 && GLASS == 9 && FIRST_PRODUCT == 10 && MACHINE_SLOTS == 15
                && machine.getContainerSize() == MACHINE_SLOTS && menu.slots.size() == MACHINE_SLOTS + 36,
                "Nine inputs, glass and five products before the player inventory");
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            check(machine.canPlaceItem(slot, new ItemStack(InkRecipes.bottle(0)))
                    && machine.canPlaceItem(slot, new ItemStack(Items.COPPER_INGOT))
                    && !machine.canPlaceItem(slot, new ItemStack(Items.GLASS_BOTTLE))
                    && !machine.canPlaceItem(slot, new ItemStack(Items.WATER_BUCKET)), "Ink mode input " + slot);
            if (slot < INPUT_SLOTS - 1) {
                machine.setItem(slot, new ItemStack(Items.COPPER_INGOT, 64));
            }
        }
        world.setBlockAndUpdate(POS.above(), Blocks.HOPPER.defaultBlockState());
        var top = (HopperBlockEntity) world.getBlockEntity(POS.above());
        top.setItem(0, new ItemStack(Items.IRON_INGOT));
        HopperBlockEntity.pushItemsTick(world, POS.above(), top.getBlockState(), top);
        check(top.isEmpty() && machine.getItem(INPUT_SLOTS - 1).is(Items.IRON_INGOT),
                "Hopper reaches the ninth input");
        check(!menu.quickMoveStack(player, INPUT_SLOTS - 1).isEmpty() && machine.getItem(INPUT_SLOTS - 1).isEmpty(),
                "Shift-click out of the ninth input");
        shiftIn(new ItemStack(InkRecipes.bottle(0), 3));
        check(machine.getItem(INPUT_SLOTS - 1).getCount() == 3, "Shift-click into the ninth input");
        machine.setItem(0, ItemStack.EMPTY);
        shiftIn(new ItemStack(InkRecipes.bottle(0)));
        check(machine.getItem(0).isEmpty() && machine.getItem(INPUT_SLOTS - 1).getCount() == 4,
                "Shift-click merges into a later stack before taking an empty slot");
        shiftIn(new ItemStack(Items.GLASS_BOTTLE));
        check(machine.getItem(GLASS).is(Items.GLASS_BOTTLE) && machine.getItem(0).isEmpty(),
                "Glass bypasses empty input slots");
    }

    private void legacySlots() {
        reset();
        var registries = world.registryAccess();
        var old = machine.saveWithFullMetadata(registries);
        old.remove("InputSlotCount");
        old.putBoolean("Washing", true);
        var oldOwner = new UUID(1L, 2L);
        old.putUUID("BucketOwner", oldOwner);
        // The legacy format has two inputs, glass at 2 and five products at 3..7.
        var inventory = NonNullList.withSize(8, ItemStack.EMPTY);
        inventory.set(0, new ItemStack(InkRecipes.bottle(0), 2));
        inventory.set(1, new ItemStack(Items.WATER_BUCKET));
        inventory.set(2, new ItemStack(Items.GLASS_BOTTLE, 11));
        for (int grade = 0; grade < 5; grade++) {
            inventory.set(3 + grade, new ItemStack(InkRecipes.bottle(grade), grade + 1));
        }
        ContainerHelper.saveAllItems(old, inventory, registries);
        machine.loadWithComponents(old, registries);
        check(menu.washing() && machine.getItem(0).is(InkRecipes.bottle(0)) && machine.getItem(0).getCount() == 2
                && machine.getItem(1).is(Items.WATER_BUCKET) && machine.getItem(GLASS).is(Items.GLASS_BOTTLE)
                && machine.getItem(GLASS).getCount() == 11, "Migrate legacy inputs and glass");
        for (int grade = 0; grade < 5; grade++) {
            var product = machine.getItem(FIRST_PRODUCT + grade);
            check(product.is(InkRecipes.bottle(grade)) && product.getCount() == grade + 1,
                    "Migrate product grade " + grade);
        }
        for (int slot = 2; slot < INPUT_SLOTS; slot++) {
            check(machine.getItem(slot).isEmpty(), "Legacy product duplicated into input " + slot);
            if (slot < INPUT_SLOTS - 1) {
                machine.setItem(slot, PotionContents.createItemStack(Items.POTION, Potions.WATER));
            }
        }
        shiftIn(new ItemStack(Items.WATER_BUCKET));
        var saved = machine.saveWithFullMetadata(registries);
        check(saved.getInt("InputSlotCount") == INPUT_SLOTS && !saved.contains("BucketOwner"),
                "Write the new inventory layout");
        machine.loadWithComponents(saved, registries);
        var owners = machine.saveWithFullMetadata(registries).getCompound("BucketOwners");
        check(owners.hasUUID("1") && owners.getUUID("1").equals(oldOwner)
                && owners.hasUUID("8") && owners.getUUID("8").equals(player.getUUID())
                && machine.getItem(INPUT_SLOTS - 1).is(Items.WATER_BUCKET)
                && machine.getItem(GLASS).getCount() == 11 && machine.getItem(FIRST_PRODUCT + 4).getCount() == 5,
                "Reload migrated and newly inserted buckets with independent owners");
        machine.setItem(1, ItemStack.EMPTY);
        owners = machine.saveWithFullMetadata(registries).getCompound("BucketOwners");
        check(!owners.contains("1") && owners.hasUUID("8") && owners.getUUID("8").equals(player.getUUID()),
                "Removing one bucket must not forget another owner");
    }

    private void parallelAndRedstone() {
        reset();
        var port = machine.fluidHandler();
        check(port.fill(new FluidStack(InkRecipes.fluid(0), 4000), EXECUTE) == 4000, "Fill 4000 mB");
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
        menu.clickMenuButton(player, 2);
        ticks(20);
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 4));
        ticks(30);
        check(menu.progress(0) == 50 && menu.progress(1) == 30 && menu.progress(3) == 30, "Independent clocks");
        var saved = machine.saveWithFullMetadata(world.registryAccess());
        machine.loadWithComponents(saved, world.registryAccess());
        check(menu.target() == 1 && menu.progress(3) == 30 && menu.inkAmount(0) == 4000,
                "Save/reload: " + saved + " -> " + machine.saveWithFullMetadata(world.registryAccess()));
        world.setBlockAndUpdate(POS.east(2), ModMachines.THUNDER_CAULDRON.get().defaultBlockState());
        world.setBlockAndUpdate(POS.east(), ModMachines.REDSTONE_INTERFACE.get().defaultBlockState()
                .setValue(RedstoneInterfaceBlock.FACING, Direction.WEST));
        world.setBlockAndUpdate(POS.west(), ModMachines.REDSTONE_INTERFACE.get().defaultBlockState()
                .setValue(RedstoneInterfaceBlock.FACING, Direction.EAST));
        world.setBlockAndUpdate(POS.east().above(), Blocks.REDSTONE_BLOCK.defaultBlockState());
        ticks(50);
        check(menu.paused() && menu.progress(0) == 50 && !RedstoneInterfaceBlock.isPaused(world, POS.east(2)),
                "A powered interface must only pause its own host");
        world.setBlockAndUpdate(POS.east().above(), Blocks.AIR.defaultBlockState());
        ticks(50);
        check(menu.inkAmount(1) == 250 && menu.progress(0) == 80, "Resume first batch");
        ticks(20);
        check(menu.inkAmount(0) == 0 && menu.inkAmount(1) == 1000 && machine.getItem(1).isEmpty(),
                "Four complete batches without bottles");
        check(port.drain(1000, EXECUTE).isEmpty() && port.drain(new FluidStack(InkRecipes.fluid(1), 250),
                EXECUTE).isEmpty(), "Output tank drained");
        world.setBlockAndUpdate(POS.west().above(), Blocks.REDSTONE_BLOCK.defaultBlockState());
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 4));
        ticks(1);
        check(menu.paused() && machine.getItem(FIRST_PRODUCT + 1).getCount() == 4, "Bottling while paused");
        world.setBlockAndUpdate(POS, Blocks.AIR.defaultBlockState());
        check(world.isEmptyBlock(POS.east()) && world.isEmptyBlock(POS.west()), "Interface detachment");
    }

    private void chain() {
        reset();
        menu.clickMenuButton(player, 3);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 16));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
        ticks(100);
        check(menu.intermediate() && menu.inkAmount(1) == 250 && machine.getItem(FIRST_PRODUCT + 1).isEmpty(),
                "Hold intermediate");
        check(menu.inkAmount(0) == 0 && machine.getItem(0).getCount() == 12,
                "One reagent only pours enough bottles for one batch");
        menu.clickMenuButton(player, 6);
        ticks(2);
        check(menu.target() == -1 && menu.inkAmount(1) == 250, "Cancel must not bottle intermediate");
        menu.clickMenuButton(player, 3);
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 3));
        ticks(100);
        check(menu.inkTier(0) == 1 && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 0, "Recirculation");
        machine.setItem(1, new ItemStack(Items.IRON_INGOT));
        ticks(100);
        check(machine.getItem(FIRST_PRODUCT + 2).getCount() == 1 && machine.getItem(FIRST_PRODUCT + 1).isEmpty()
                && menu.target() == 2,
                "Bottle only the requested grade");
        machine.setItem(0, new ItemStack(InkRecipes.bottle(1), 4));
        machine.setItem(1, new ItemStack(Items.IRON_INGOT));
        ticks(100);
        check(machine.getItem(FIRST_PRODUCT + 2).getCount() == 2, "Repeat without reselecting");
    }

    private void preloadedChain() {
        reset();
        menu.clickMenuButton(player, 3);
        machine.setItem(0, new ItemStack(Items.IRON_INGOT, 2));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
        machine.setItem(3, new ItemStack(InkRecipes.bottle(0), 6));
        machine.setItem(6, new ItemStack(Items.COPPER_INGOT, 3));
        machine.setItem(INPUT_SLOTS - 1, new ItemStack(InkRecipes.bottle(0), 10));
        ticks(99);
        check(menu.progress(3) == 99 && machine.getItem(1).getCount() == 1 && machine.getItem(6).getCount() == 3,
                "Four parallel batches reserve split stacks until completion");
        ticks(1);
        check(machine.getItem(1).isEmpty() && machine.getItem(6).isEmpty() && machine.getItem(0).getCount() == 2
                && menu.inkTier(0) == 1 && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 0,
                "Combine copper across inputs without spending next-stage iron");
        ticks(100);
        check(machine.getItem(0).getCount() == 1 && machine.getItem(FIRST_PRODUCT + 2).is(InkRecipes.bottle(2))
                && machine.getItem(FIRST_PRODUCT + 1).isEmpty() && machine.getItem(GLASS).getCount() == 15,
                "Continue to rare without swapping reagents");
    }

    private void mixedInk() {
        reset();
        menu.clickMenuButton(player, 3);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 4));
        machine.setItem(1, new ItemStack(InkRecipes.bottle(1), 3));
        machine.setItem(2, new ItemStack(Items.IRON_INGOT));
        ticks(100);
        check(menu.inkAmount(0) == 0 && menu.inkAmount(1) == 0 && menu.progress(0) == 0
                && machine.getItem(0).getCount() == 4 && machine.getItem(1).getCount() == 3
                && machine.getItem(2).getCount() == 1 && machine.getItem(GLASS).isEmpty(),
                "Neither missing reagent nor insufficient ink should commit an empty tank");
        machine.setItem(INPUT_SLOTS - 1, new ItemStack(InkRecipes.bottle(1)));
        ticks(100);
        check(machine.getItem(0).getCount() == 4 && machine.getItem(1).isEmpty() && machine.getItem(2).isEmpty()
                && machine.getItem(INPUT_SLOTS - 1).isEmpty() && machine.getItem(FIRST_PRODUCT + 2).getCount() == 1
                && machine.getItem(GLASS).getCount() == 3 && menu.inkAmount(0) == 0,
                "Skip unmatched common and combine two stacks of uncommon ink");
        menu.clickMenuButton(player, 6);
        ticks(1);
        check(menu.inkAmount(0) == 1000 && menu.inkTier(0) == 0 && machine.getItem(0).isEmpty(),
                "With no target, ink can be poured without ingredients");

        reset();
        menu.clickMenuButton(player, 3);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 3));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
        machine.setItem(2, new ItemStack(Items.IRON_INGOT));
        machine.setItem(3, new ItemStack(InkRecipes.bottle(1), 4));
        ticks(100);
        check(machine.getItem(0).getCount() == 3 && machine.getItem(1).getCount() == 1
                && machine.getItem(2).isEmpty() && machine.getItem(FIRST_PRODUCT + 2).getCount() == 1,
                "Skip a short first grade even when its ingredient is present");
    }

    private static ItemStack scroll(int level) {
        var stack = new ItemStack(ItemRegistry.SCROLL.get());
        ScrollContainer.set(stack, SpellRegistry.FIREBOLT_SPELL.get(), level);
        return stack;
    }

    private void startWashing(int water, int scrolls) {
        reset();
        menu.clickMenuButton(player, 0);
        machine.fluidHandler().fill(new FluidStack(Fluids.WATER, water), EXECUTE);
        for (int slot = 0; slot < scrolls; slot++) {
            machine.setItem(slot, scroll(1));
        }
    }

    private void washing() {
        reset();
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0)));
        menu.clickMenuButton(player, 0);
        machine.setItem(1, PotionContents.createItemStack(Items.POTION, Potions.WATER));
        ticks(1);
        check(menu.water() == 250 && machine.getItem(GLASS).is(Items.GLASS_BOTTLE)
                && machine.getItem(0).is(InkRecipes.bottle(0)), "Mode switch and water bottle");
        machine.setItem(1, new ItemStack(Items.WATER_BUCKET));
        ticks(1);
        check(menu.water() == 1250 && machine.getItem(1).isEmpty(), "Water bucket");
        var scroll = scroll(1);
        int grade = SpellRegistry.FIREBOLT_SPELL.get().getRarity(1).ordinal();
        check(InkRecipes.scrollTier(scroll) == grade && machine.canPlaceItem(0, scroll), "First spell rarity");
        var chance = ServerConfigs.SCROLL_RECYCLE_CHANCE;
        double previous = chance.get();
        try {
            chance.set(0D);
            machine.setItem(0, scroll.copy());
            ticks(100);
            check(menu.water() == 1250 && machine.getItem(0).isEmpty() && menu.inkAmount(1) == 0,
                    "Failed wash consumes the scroll only");
            chance.set(1D);
            machine.setItem(0, scroll.copy());
            ticks(100);
            check(menu.water() == 1000 && machine.getItem(FIRST_PRODUCT + grade).is(InkRecipes.bottle(grade)),
                    "Successful wash consumes 250 mB and bottles the correct ink");
        } finally {
            chance.set(previous);
        }
        menu.clickMenuButton(player, 0);
        check(!menu.washing() && menu.water() == 1000, "Persist water between modes");
        menu.clickMenuButton(player, 0);
        check(menu.clickMenuButton(player, 9) && menu.water() == 0, "Drain water");
    }

    private void washingInputs() {
        reset();
        machine.setItem(0, new ItemStack(Items.COPPER_INGOT));
        menu.clickMenuButton(player, 0);
        shiftIn(new ItemStack(Items.COPPER_INGOT));
        check(machine.getItem(0).getCount() == 1, "Shift-click must not merge into inactive mode inputs");
        machine.fluidHandler().fill(new FluidStack(Fluids.WATER, 3750), EXECUTE);
        shiftIn(new ItemStack(Items.WATER_BUCKET));
        shiftIn(PotionContents.createItemStack(Items.POTION, Potions.WATER));
        for (int slot = 3; slot < INPUT_SLOTS - 1; slot++) {
            machine.setItem(slot, new ItemStack(ItemRegistry.SCROLL.get()));
        }
        var scroll = scroll(1);
        check(machine.canPlaceItem(INPUT_SLOTS - 1, scroll) && !machine.canPlaceItem(INPUT_SLOTS - 1,
                new ItemStack(Items.COPPER_INGOT)), "Wash mode applies to the ninth input");
        shiftIn(scroll);
        check(InkRecipes.scrollTier(machine.getItem(INPUT_SLOTS - 1)) >= 0, "Shift-click a scroll into input nine");
        ticks(1);
        check(menu.water() == 4000 && machine.getItem(1).is(Items.WATER_BUCKET) && machine.getItem(2).isEmpty()
                && machine.getItem(GLASS).getCount() == 1 && menu.progress(0) == 1,
                "Skip oversized water bucket, use later bottle and start a later valid scroll");
        ticks(99);
        check(machine.getItem(0).is(Items.COPPER_INGOT) && machine.getItem(1).is(Items.WATER_BUCKET)
                && machine.getItem(3).is(ItemRegistry.SCROLL.get()) && machine.getItem(INPUT_SLOTS - 1).isEmpty(),
                "Only a usable scroll is consumed, even with retained ink-mode inputs");
    }

    private void parallelWashing() {
        var chance = ServerConfigs.SCROLL_RECYCLE_CHANCE;
        double previous = chance.get();
        int lanes = CauldronConfig.PARALLEL_BATCHES.get();
        int capacity = CauldronConfig.TANK_CAPACITY.get();
        try {
            chance.set(1D);
            for (int limit = 1; limit <= 4; limit++) {
                CauldronConfig.PARALLEL_BATCHES.set(limit);
                startWashing(1250, 5);
                ticks(99);
                check(menu.parallelism() == limit && menu.progress(limit - 1) == 99
                        && (limit == 4 || menu.progress(limit) == 0) && menu.water() == 1250,
                        "Wash lanes respect the configured limit " + limit);
                ticks(1);
                check(menu.water() == 1250 - 250 * limit && menu.inkAmount(1) == 250 * limit
                        && machine.getItem(limit - 1).isEmpty() && !machine.getItem(limit).isEmpty(),
                        "Only completed wash lanes spend scrolls and water: " + limit);
            }
            ticks(99);
            check(menu.progress(0) == 99 && !machine.getItem(4).isEmpty(), "The fifth scroll waits its turn");
            ticks(1);
            check(machine.isEmpty() && menu.water() == 0 && menu.inkAmount(1) == 1250, "Finish the queued scroll");

            chance.set(0D);
            startWashing(1000, 4);
            ticks(100);
            check(machine.isEmpty() && menu.water() == 1000 && menu.inkAmount(1) == 0,
                    "Four failed washes consume only the four scrolls");
            chance.set(0.5D);
            startWashing(1000, 4);
            ticks(99);
            var rolls = RandomSource.create(0L);
            var reference = RandomSource.create(0L);
            int successes = 0;
            for (int i = 0; i < 4; i++) {
                if (reference.nextFloat() < 0.5D) {
                    successes++;
                }
            }
            machine.wash(world, rolls);
            check(successes > 0 && successes < 4 && rolls.nextLong() == reference.nextLong()
                    && machine.isEmpty() && menu.water() == 1000 - successes * 250
                    && menu.inkAmount(1) == successes * 250, "Roll exactly once per scroll, not once per group");

            chance.set(1D);
            if (scroll(1).getMaxStackSize() >= 4) {
                startWashing(1000, 0);
                machine.setItem(0, scroll(1).copyWithCount(4));
                ticks(100);
                check(machine.isEmpty() && menu.water() == 0 && menu.inkAmount(1) == 1000,
                        "Four scrolls from one stack can finish in parallel");
            }
            mixedWashing();

            startWashing(250, 0);
            machine.setItem(INPUT_SLOTS - 1, scroll(1));
            ticks(50);
            var legacy = machine.saveWithFullMetadata(world.registryAccess());
            legacy.remove("WashSlots");
            machine.loadWithComponents(legacy, world.registryAccess());
            ticks(50);
            check(machine.isEmpty() && menu.water() == 0 && menu.inkAmount(1) == 250,
                    "Keep the single wash timer from saves without lane assignments");

            startWashing(500, 4);
            ticks(100);
            check(menu.water() == 0 && menu.inkAmount(1) == 500 && !machine.getItem(2).isEmpty()
                    && !machine.getItem(3).isEmpty(), "Reserve 250 mB of water per active wash");
            CauldronConfig.TANK_CAPACITY.set(500);
            startWashing(1000, 4);
            ticks(200);
            check(menu.water() == 500 && menu.inkAmount(1) == 500 && !machine.getItem(2).isEmpty()
                    && !machine.getItem(3).isEmpty(), "A full tank never costs extra scrolls or water");
        } finally {
            chance.set(previous);
            CauldronConfig.PARALLEL_BATCHES.set(lanes);
            CauldronConfig.TANK_CAPACITY.set(capacity);
        }
    }

    private void mixedWashing() {
        var high = scroll(SpellRegistry.FIREBOLT_SPELL.get().getMaxLevel());
        int lowGrade = InkRecipes.scrollTier(scroll(1));
        int highGrade = InkRecipes.scrollTier(high);
        check(lowGrade >= 0 && highGrade > lowGrade, "Mixed scroll grades: " + lowGrade + ", " + highGrade);
        startWashing(1000, 4);
        machine.setItem(1, high.copy());
        machine.setItem(3, high.copy());
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 4));
        ticks(99);
        check(menu.progress(3) == 99, "Start all four mixed-grade washes: " + machine.getItems());
        ticks(1);
        check(menu.water() == 0 && menu.inkAmount(1) == 0 && machine.getItem(GLASS).isEmpty(),
                "Bottle four mixed-grade washes: water=" + menu.water() + ", ink=" + menu.inkAmount(1)
                        + ", items=" + machine.getItems());
        check(machine.getItem(FIRST_PRODUCT + lowGrade).getCount() == 2
                && machine.getItem(FIRST_PRODUCT + highGrade).getCount() == 2,
                "Sort both grades into their product slots: " + machine.getItems());

        startWashing(500, 1);
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 2));
        ticks(20);
        machine.setItem(1, scroll(1));
        ticks(30);
        var saved = machine.saveWithFullMetadata(world.registryAccess());
        machine.loadWithComponents(saved, world.registryAccess());
        machine.tick(world, true);
        check(menu.paused() && menu.progress(0) == 50 && menu.progress(1) == 30,
                "Save and pause staggered wash timers independently");
        machine.setItem(0, high.copy());
        ticks(70);
        check(machine.getItem(1).isEmpty() && !machine.getItem(0).isEmpty() && menu.water() == 250
                && machine.getItem(FIRST_PRODUCT + lowGrade).getCount() == 1 && menu.progress(0) == 70,
                "Replacing a scroll restarts only its own timer");
        ticks(30);
        check(menu.water() == 0 && machine.getItem(FIRST_PRODUCT + highGrade).getCount() == 1,
                "Replacement scroll needs its own complete wash");

        startWashing(1000, 4);
        machine.setItem(1, high.copy());
        machine.setItem(3, high.copy());
        ticks(100);
        check(menu.water() == 500 && menu.inkTier(1) == lowGrade && menu.inkAmount(1) == 500
                && machine.getItem(0).isEmpty() && machine.getItem(2).isEmpty()
                && !machine.getItem(1).isEmpty() && !machine.getItem(3).isEmpty(),
                "Without bottles only one grade fits; do not spend the others");
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 2));
        ticks(101);
        check(menu.water() == 0 && menu.inkTier(1) == highGrade && menu.inkAmount(1) == 500
                && machine.getItem(FIRST_PRODUCT + lowGrade).getCount() == 2,
                "Waiting scrolls start as soon as bottling frees the tank");

        startWashing(1000, 4);
        machine.setItem(1, high.copy());
        machine.setItem(3, high.copy());
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 4));
        machine.setItem(FIRST_PRODUCT + lowGrade, new ItemStack(InkRecipes.bottle(lowGrade), 63));
        machine.setItem(FIRST_PRODUCT + highGrade, new ItemStack(InkRecipes.bottle(highGrade), 63));
        ticks(99);
        check(menu.progress(2) == 99 && menu.progress(3) == 0,
                "Do not reserve the last free product slot twice");
        machine.removeItem(GLASS, 4);
        ticks(1);
        check(menu.water() == 500 && menu.inkTier(1) == lowGrade && menu.inkAmount(1) == 500
                && machine.getItem(FIRST_PRODUCT + lowGrade).getCount() == 63
                && machine.getItem(FIRST_PRODUCT + highGrade).getCount() == 63
                && !machine.getItem(1).isEmpty() && !machine.getItem(3).isEmpty(),
                "Removing bottles on the last tick leaves incompatible scrolls and their water untouched");
    }

    private void continuousFeed() {
        reset();
        menu.clickMenuButton(player, 3);
        var pipe = machine.fluidHandler();
        var ink = new FluidStack(InkRecipes.fluid(0), 4000);
        for (int batch = 0; batch < 4; batch++) {
            machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
            for (int i = 0; i < 100; i++) {
                pipe.fill(ink, EXECUTE);
                ticks(1);
            }
        }
        check(menu.inkTier(0) == 1 && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 0,
                "A continuous feed must not starve recirculation");

        reset();
        menu.clickMenuButton(player, 3);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 12));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 3));
        ticks(100);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 8));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 2));
        ticks(100);
        check(menu.inkTier(0) == 1 && menu.inkAmount(0) == 1000 && machine.getItem(0).getCount() == 4
                && machine.getItem(1).getCount() == 1,
                "Stop at the grade boundary even with extra bottles");

        reset();
        menu.clickMenuButton(player, 2);
        machine.fluidHandler().fill(ink, EXECUTE);
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 3));
        ticks(100);
        menu.clickMenuButton(player, 3);
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT));
        ticks(100);
        check(!menu.intermediate() && menu.inkAmount(1) == 750 && menu.inkAmount(0) == 1000,
                "Changing target must not consume earlier finished products");
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 3));
        ticks(1);
        check(machine.getItem(FIRST_PRODUCT + 1).getCount() == 3, "Earlier finished products still bottle");
    }

    private void combineIntermediate(boolean bottled) {
        reset();
        menu.clickMenuButton(player, 3);
        machine.fluidHandler().fill(new FluidStack(InkRecipes.fluid(0), 3000), EXECUTE);
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 3));
        machine.setItem(INPUT_SLOTS - 1, new ItemStack(Items.IRON_INGOT));
        ticks(100);
        check(menu.intermediate() && menu.inkAmount(0) == 0 && menu.inkAmount(1) == 750,
                "Hold three intermediate batches");
        if (bottled) {
            machine.setItem(5, new ItemStack(InkRecipes.bottle(1)));
        } else {
            check(machine.fluidHandler().fill(new FluidStack(InkRecipes.fluid(1), 250), EXECUTE) == 250,
                    "Supply the missing quarter of the next batch by pipe");
        }
        ticks(1);
        check(!menu.intermediate() && menu.inkTier(0) == 1 && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 0
                && menu.progress(0) == 1, "Start with 750 mB in output plus 250 mB from " + (bottled ? "bottle" : "pipe"));
        ticks(99);
        check(menu.inkAmount(0) == 0 && machine.getItem(INPUT_SLOTS - 1).isEmpty()
                && (bottled ? machine.getItem(FIRST_PRODUCT + 2).getCount() == 1 && menu.inkAmount(1) == 0
                : menu.inkTier(1) == 2 && menu.inkAmount(1) == 250), "Combined ink reaches the requested grade");
    }

    private void partialLegendary(int grade, int bottles, int epicPerLoad) {
        reset();
        menu.clickMenuButton(player, 5);
        if (grade == 0) {
            machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 64));
        }
        machine.setItem(2, new ItemStack(Items.IRON_INGOT, 16));
        machine.setItem(3, new ItemStack(Items.GOLD_INGOT, 4));
        machine.setItem(4, new ItemStack(Items.AMETHYST_SHARD));
        int loads = 1000 / epicPerLoad;
        int lanes = menu.parallelism();
        int copperBatches = grade == 0 ? 16 : 0;
        int ironBatches = 16 / loads;
        int goldBatches = 4 / loads;
        for (int load = 1; load <= loads; load++) {
            if (machine.getItem(GLASS).getCount() == 64) {
                machine.removeItem(GLASS, 64);
            }
            machine.setItem(0, new ItemStack(InkRecipes.bottle(grade), bottles));
            if (load == 1) {
                ticks(100 * (Math.ceilDiv(copperBatches, lanes) + Math.ceilDiv(ironBatches, lanes)));
                check(machine.getItem(0).isEmpty() && menu.inkTier(1) == 2 && menu.inkAmount(1) == 4 * epicPerLoad,
                        "Accumulate rare from " + bottles + " bottles");
                var saved = machine.saveWithFullMetadata(world.registryAccess());
                machine.loadWithComponents(saved, world.registryAccess());
                ticks(100 * Math.ceilDiv(goldBatches, lanes));
            } else {
                // With epic already in the output, each tank of uncommon goes through rare separately.
                ticks(100 * (Math.ceilDiv(copperBatches, lanes) + Math.ceilDiv(ironBatches, lanes) + goldBatches));
            }
            check(machine.getItem(3).getCount() == 4 - load * goldBatches
                    && menu.target() == 4 && machine.getItem(0).isEmpty()
                    && machine.getItem(FIRST_PRODUCT + 3).isEmpty(),
                    "Brew epic before a full legendary batch from " + bottles + " bottles, load " + load);
            if (load < loads) {
                ticks(100);
                check(menu.intermediate() && menu.inkAmount(0) == 0 && menu.inkTier(1) == 3
                        && menu.inkAmount(1) == load * epicPerLoad && machine.getItem(GLASS).getCount() == bottles
                        && machine.getItem(4).getCount() == 1,
                        "Hold partial epic without bottling it or consuming amethyst");
            }
        }
        ticks(100);
        check(machine.getItem(FIRST_PRODUCT + 4).getCount() == 1 && machine.getItem(GLASS).getCount() == 63
                && menu.inkAmount(0) == 0 && menu.inkAmount(1) == 0
                && machine.getItem(1).isEmpty() && machine.getItem(2).isEmpty()
                && machine.getItem(3).isEmpty() && machine.getItem(4).isEmpty(),
                "Finish legendary by resupplying the original grade " + grade);
    }

    private void reservedBottles() {
        reset();
        menu.clickMenuButton(player, 5);
        machine.setItem(0, new ItemStack(InkRecipes.bottle(2), 4));
        machine.setItem(1, new ItemStack(Items.GOLD_INGOT));
        ticks(100);
        machine.removeItem(GLASS, 4);
        var ink = new FluidStack(InkRecipes.fluid(0), 4000);
        check(machine.fluidHandler().fill(ink, SIMULATE) == 0 && machine.fluidHandler().fill(ink, EXECUTE) == 0
                && menu.inkAmount(0) == 0, "Do not trap piped common ink behind a partial tank of epic");

        machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 64));
        machine.setItem(1, new ItemStack(Items.COPPER_INGOT, 16));
        ticks(150);
        check(menu.inkAmount(0) == 4000 && menu.inkTier(0) == 0 && machine.getItem(0).getCount() == 48
                && machine.getItem(GLASS).getCount() == 16 && machine.getItem(1).getCount() == 16,
                "Excess ink stays in unopened bottles until the entire group is ready");
        var removed = machine.removeItem(0, 1);
        ticks(400);
        check(menu.progress(0) == 0 && menu.inkAmount(0) == 4000 && menu.inkAmount(1) == 250
                && machine.getItem(0).getCount() == 47 && machine.getItem(1).getCount() == 16,
                "Removing a reserved bottle stops the group without spending ink or copper");
        machine.setItem(2, removed);
        ticks(150);
        var saved = machine.saveWithFullMetadata(world.registryAccess());
        machine.loadWithComponents(saved, world.registryAccess());
        ticks(249);
        check(menu.progress(0) == 99 && machine.getItem(0).getCount() == 47 && machine.getItem(2).getCount() == 1,
                "Reload the group with its progress and split stacks intact");
        ticks(1);
        check(menu.inkTier(0) == 1 && menu.inkAmount(0) == 4000 && menu.inkTier(1) == 3 && menu.inkAmount(1) == 250
                && machine.getItem(GLASS).getCount() == 64 && machine.getItem(0).isEmpty()
                && machine.getItem(1).isEmpty() && machine.getItem(2).isEmpty(),
                "Commit exactly the reserved ink, bottles and copper once");
    }

    private void intermittentPipe() {
        reset();
        menu.clickMenuButton(player, 5);
        machine.setItem(0, new ItemStack(Items.COPPER_INGOT, 64));
        machine.setItem(1, new ItemStack(Items.IRON_INGOT, 16));
        machine.setItem(2, new ItemStack(Items.GOLD_INGOT, 4));
        machine.setItem(3, new ItemStack(Items.AMETHYST_SHARD));
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE));
        var pipe = machine.fluidHandler();
        var ink = new FluidStack(InkRecipes.fluid(0), 4000);
        for (int i = 0; i < 16; i++) {
            check(pipe.fill(ink, EXECUTE) == 4000, "Accept intermittent common delivery " + i);
            ticks(200);
            if (i == 3) {
                var saved = machine.saveWithFullMetadata(world.registryAccess());
                machine.loadWithComponents(saved, world.registryAccess());
                pipe.fill(new FluidStack(InkRecipes.fluid(2), 1000), SIMULATE);
                pipe.fill(new FluidStack(Fluids.WATER, 250), EXECUTE);
            }
            ticks(300);
        }
        check(machine.getItem(FIRST_PRODUCT + 4).getCount() == 1 && menu.inkAmount(0) == 0 && menu.inkAmount(1) == 0,
                "Pauses between deliveries must not strand a common-only pipe behind epic ink");
    }

    private void legendary() {
        reset();
        menu.clickMenuButton(player, 5);
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE));
        int[] consumed = new int[4];
        for (int step = 0; step < 40 && machine.getItem(FIRST_PRODUCT + 4).isEmpty(); step++) {
            if (menu.inkAmount(0) == 0) {
                machine.fluidHandler().fill(new FluidStack(InkRecipes.fluid(0), 4000), EXECUTE);
            }
            int tier = menu.inkTier(0);
            var recipe = InkRecipes.upgrades(world, tier).getFirst();
            int batches = menu.inkAmount(0) / recipe.inputAmount();
            machine.setItem(1, recipe.ingredient().getItems()[0].copyWithCount(batches));
            int cycles = Math.ceilDiv(batches, menu.parallelism());
            ticks(100);
            if (cycles > 1) {
                var save = machine.saveWithFullMetadata(world.registryAccess());
                machine.loadWithComponents(save, world.registryAccess());
                ticks(100 * (cycles - 1));
            }
            check(machine.getItem(1).isEmpty(), "Long chain stalled at step " + step + " tier " + tier);
            consumed[tier] += batches;
        }
        check(machine.getItem(FIRST_PRODUCT + 4).getCount() == 1 && menu.inkAmount(0) == 0 && menu.inkAmount(1) == 0
                && java.util.Arrays.equals(consumed, new int[]{64, 16, 4, 1}), "Common to legendary, two 4000 mB tanks");
    }

    private void clearAndBreak() {
        reset();
        var port = machine.fluidHandler();
        port.fill(new FluidStack(InkRecipes.fluid(3), 630), EXECUTE);
        check(port.fill(new FluidStack(InkRecipes.fluid(1), 20), EXECUTE) == 0, "Reject mixing");
        check(port.fill(new FluidStack(Fluids.WATER, 5000), EXECUTE) == 4000
                && port.drain(500, EXECUTE).isEmpty(), "Water port limit and no extraction");
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE));
        check(!menu.clickMenuButton(player, 7) && menu.inkAmount(0) == 630, "Clear short of glass");
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 2));
        machine.setItem(FIRST_PRODUCT + 3, new ItemStack(InkRecipes.bottle(3), 63));
        check(!menu.clickMenuButton(player, 7) && menu.inkAmount(0) == 630, "Clear short of product space");
        ItemStack drop = Block.getDrops(machine.getBlockState(), world, POS, machine).getFirst();
        check(drop.has(DataComponents.BLOCK_ENTITY_DATA), "Dropped tank data");
        reset();
        check(BlockItem.updateCustomBlockEntityTag(world, player, POS, drop), "Place dropped cauldron");
        check(menu.inkAmount(0) == 630 && menu.water() == 4000 && machine.isEmpty(), "No duplicated inventory");
        machine.setItem(GLASS, new ItemStack(Items.GLASS_BOTTLE, 2));
        check(menu.clickMenuButton(player, 7) && menu.inkAmount(0) == 0
                && machine.getItem(FIRST_PRODUCT + 3).getCount() == 2,
                "Clear returns all whole bottles and discards 130 mB");
    }

    private void reloadRecipes() {
        reset();
        var manager = world.getRecipeManager();
        var original = List.copyOf(manager.getRecipes());
        var input = new FluidStack(InkRecipes.fluid(0), 750);
        var output = new FluidStack(InkRecipes.fluid(2), 325);
        var valid = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.EMERALD),
                List.of(output), Optional.empty());
        var alternate = new BrewAlchemistCauldronRecipe(new FluidStack(InkRecipes.fluid(0), 1000),
                Ingredient.of(Items.REDSTONE), List.of(new FluidStack(InkRecipes.fluid(2), 250)), Optional.empty());
        var deadEnd = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.LAPIS_LAZULI),
                List.of(new FluidStack(InkRecipes.fluid(1), 250)), Optional.empty());
        var fullTank = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.QUARTZ),
                List.of(new FluidStack(InkRecipes.fluid(2), 4000)), Optional.empty());
        var multi = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.DIAMOND),
                List.of(output, output), Optional.empty());
        var extra = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.COAL),
                List.of(output), Optional.of(new ItemStack(Items.BUCKET)));
        var special = new BrewAlchemistCauldronRecipe(input, Ingredient.of(Items.WATER_BUCKET),
                List.of(output), Optional.empty());
        try {
            manager.replaceRecipes(List.of(
                    new RecipeHolder<>(IronsSpellsAddenda.id("a_dead_end"), deadEnd),
                    new RecipeHolder<>(IronsSpellsAddenda.id("a_full_tank"), fullTank),
                    new RecipeHolder<>(IronsSpellsAddenda.id("alternate"), alternate),
                    new RecipeHolder<>(IronsSpellsAddenda.id("valid"), valid),
                    new RecipeHolder<>(IronsSpellsAddenda.id("multi"), multi),
                    new RecipeHolder<>(IronsSpellsAddenda.id("extra"), extra),
                    new RecipeHolder<>(IronsSpellsAddenda.id("special"), special)));
            check(machine.canPlaceItem(1, new ItemStack(Items.EMERALD))
                    && !machine.canPlaceItem(1, new ItemStack(Items.COPPER_INGOT)), "Material reload");
            check(!machine.canPlaceItem(1, new ItemStack(Items.DIAMOND))
                    && !machine.canPlaceItem(1, new ItemStack(Items.COAL))
                    && !machine.canPlaceItem(1, new ItemStack(Items.WATER_BUCKET)), "Reject complex recipes");
            menu.clickMenuButton(player, 3);
            machine.setItem(0, new ItemStack(InkRecipes.bottle(0), 3));
            machine.setItem(1, new ItemStack(Items.REDSTONE));
            machine.setItem(2, new ItemStack(Items.LAPIS_LAZULI));
            machine.setItem(INPUT_SLOTS - 1, new ItemStack(Items.EMERALD));
            ticks(100);
            check(machine.getItem(2).getCount() == 1, "Skip an intermediate with no recipe to reach the target");
            check(menu.inkAmount(0) == 0 && menu.inkAmount(1) == 75 && menu.inkTier(1) == 2
                    && machine.getItem(1).getCount() == 1 && machine.getItem(INPUT_SLOTS - 1).isEmpty()
                    && machine.getItem(FIRST_PRODUCT + 2).getCount() == 1,
                    "Skip the unaffordable first recipe and use the 750 to 325 mB grade jump");
            check(menu.clickMenuButton(player, 8) && menu.inkAmount(1) == 0, "Clear sub-bottle remainder");

            reset();
            menu.clickMenuButton(player, 3);
            machine.fluidHandler().fill(new FluidStack(InkRecipes.fluid(0), 1750), EXECUTE);
            machine.setItem(INPUT_SLOTS - 1, new ItemStack(Items.EMERALD));
            ticks(20);
            machine.setItem(0, new ItemStack(Items.REDSTONE));
            ticks(79);
            check(menu.progress(0) == 99 && menu.progress(1) == 0, "Do not mix recipes or restart active work");
            ticks(1);
            check(machine.getItem(0).getCount() == 1 && machine.getItem(INPUT_SLOTS - 1).isEmpty()
                    && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 325,
                    "A new higher-priority ingredient must wait for the active recipe");
            machine.setItem(2, new ItemStack(Items.QUARTZ));
            ticks(100);
            check(machine.getItem(0).isEmpty() && machine.getItem(2).getCount() == 1
                    && menu.inkAmount(0) == 0 && menu.inkAmount(1) == 575,
                    "Switch recipes and skip one whose result does not fit");

            reset();
            menu.clickMenuButton(player, 3);
            machine.fluidHandler().fill(new FluidStack(InkRecipes.fluid(0), 1750), EXECUTE);
            machine.setItem(0, new ItemStack(Items.REDSTONE));
            machine.setItem(8, new ItemStack(Items.EMERALD));
            ticks(60);
            check(menu.progress(0) == 60 && menu.progress(1) == 0, "Only one of two ready recipes runs");
            machine.removeItem(0, 1);
            ticks(40);
            check(menu.progress(0) == 40 && menu.inkAmount(0) == 1750 && menu.inkAmount(1) == 0,
                    "A replacement recipe cannot inherit the interrupted recipe's progress");
            ticks(60);
            check(machine.getItem(8).isEmpty() && menu.inkAmount(0) == 1000 && menu.inkAmount(1) == 325,
                    "A replacement recipe spends just its own inputs after a complete cycle");
        } finally {
            manager.replaceRecipes(original);
        }
        check(machine.canPlaceItem(1, new ItemStack(Items.COPPER_INGOT)), "Restore original recipes");
    }
}
