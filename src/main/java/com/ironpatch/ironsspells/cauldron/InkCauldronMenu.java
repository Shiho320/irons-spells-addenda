package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.registry.ModMachines;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

public final class InkCauldronMenu extends AbstractContainerMenu {
    public static final int INPUT_SLOTS = 9;
    public static final int GLASS = INPUT_SLOTS;
    public static final int FIRST_PRODUCT = GLASS + 1;
    public static final int MACHINE_SLOTS = FIRST_PRODUCT + 5;
    private static final int HOTBAR = MACHINE_SLOTS + 27;
    private static final int DATA_COUNT = 18;

    private final Container machine;
    private final ContainerData data;

    public InkCauldronMenu(int id, Inventory inventory) {
        this(id, inventory, new SimpleContainer(MACHINE_SLOTS), new SimpleContainerData(DATA_COUNT));
    }

    public InkCauldronMenu(int id, Inventory inventory, InkCauldronBlockEntity machine) {
        this(id, inventory, machine, machine.data());
    }

    private InkCauldronMenu(int id, Inventory inventory, Container machine, ContainerData data) {
        super(ModMachines.MENU.get(), id);
        checkContainerSize(machine, MACHINE_SLOTS);
        checkContainerDataCount(data, DATA_COUNT);
        this.machine = machine;
        this.data = data;
        addDataSlots(data);

        for (int i = 0; i < MACHINE_SLOTS; i++) {
            int x;
            int y;
            if (i < INPUT_SLOTS) {
                x = 17 + i % 3 * 18;
                y = 64 + i / 3 * 18;
            } else if (i == GLASS) {
                x = 80;
                y = 108;
            } else {
                x = 115 + (i - FIRST_PRODUCT) * 18;
                y = 108;
            }
            addSlot(new Slot(machine, i, x, y) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    int machineSlot = getContainerSlot();
                    if (machineSlot >= FIRST_PRODUCT) {
                        return false;
                    }
                    return container instanceof InkCauldronBlockEntity
                            ? container.canPlaceItem(machineSlot, stack)
                            : InkCauldronBlockEntity.accepts(inventory.player.level(), washing(), machineSlot, stack);
                }

                @Override
                public void set(ItemStack stack) {
                    super.set(stack);
                    int machineSlot = getContainerSlot();
                    if (machineSlot < INPUT_SLOTS && stack.is(Items.WATER_BUCKET)
                            && container instanceof InkCauldronBlockEntity cauldron) {
                        cauldron.insertedBy(machineSlot, inventory.player);
                    }
                }
            });
        }
        for (int i = 0; i < 27; i++) {
            addSlot(new Slot(inventory, i + 9, 27 + i % 9 * 18, 145 + i / 9 * 18));
        }
        for (int i = 0; i < 9; i++) {
            addSlot(new Slot(inventory, i, 27 + i * 18, 203));
        }
    }

    @Override
    public boolean stillValid(Player player) {
        return machine.stillValid(player);
    }

    @Override
    public boolean clickMenuButton(Player player, int button) {
        return machine instanceof InkCauldronBlockEntity cauldron && stillValid(player)
                && cauldron.press(button, player);
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot source = slots.get(index);
        if (!source.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack stack = source.getItem();
        ItemStack before = stack.copy();
        boolean moved;
        if (index < MACHINE_SLOTS) {
            moved = moveItemStackTo(stack, MACHINE_SLOTS, slots.size(), true);
        } else if (slots.get(GLASS).mayPlace(stack)) {
            moved = moveItemStackTo(stack, GLASS, FIRST_PRODUCT, false);
        } else if (slots.get(0).mayPlace(stack)) {
            // All nine inputs have the same filter. Check it before vanilla's
            // merge pass, which otherwise also fills stacks left by the other mode.
            moved = moveItemStackTo(stack, 0, INPUT_SLOTS, false);
        } else {
            moved = index < HOTBAR ? moveItemStackTo(stack, HOTBAR, slots.size(), false)
                    : moveItemStackTo(stack, MACHINE_SLOTS, HOTBAR, false);
        }
        if (!moved) {
            return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) {
            source.setByPlayer(ItemStack.EMPTY);
        } else {
            source.setChanged();
        }
        source.onTake(player, stack);
        return before;
    }

    public boolean washing() {
        return data.get(0) != 0;
    }

    public int target() {
        return data.get(1);
    }

    public int inkTier(int tank) {
        return data.get(2 + tank * 2);
    }

    public int inkAmount(int tank) {
        return data.get(3 + tank * 2);
    }

    public int water() {
        return data.get(6);
    }

    public int inkCapacity() {
        return data.get(7);
    }

    public int waterCapacity() {
        return data.get(8);
    }

    public boolean paused() {
        return data.get(9) != 0;
    }

    public int parallelism() {
        return data.get(10);
    }

    public int progress(int lane) {
        return data.get(11 + lane);
    }

    public boolean canClear(int tank) {
        return data.get(15 + tank) != 0;
    }

    public boolean intermediate() {
        return data.get(17) != 0;
    }
}
