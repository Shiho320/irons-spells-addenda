package com.ironpatch.ironsspells.cauldron;

import java.util.function.IntUnaryOperator;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.material.Fluids;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;

/** The pipe sees two fill ports: input ink and the water counter. No drain ports. */
final class CauldronFluids implements IFluidHandler {
    static final int BOTTLE = 250;
    final FluidTank input = new FluidTank(0, CauldronFluids::ink);
    final FluidTank output = new FluidTank(0, CauldronFluids::ink);
    int pipeTier = -1;
    int water;
    boolean intermediate;
    private final Runnable changed;
    private final IntUnaryOperator intake;

    CauldronFluids(Runnable changed, IntUnaryOperator intake) {
        this.changed = changed;
        this.intake = intake;
    }

    void updateCapacity() {
        // Lowering a config limit must not truncate fluid already in the world.
        int capacity = CauldronConfig.TANK_CAPACITY.get();
        input.setCapacity(capacity);
        output.setCapacity(capacity);
    }

    private static boolean ink(FluidStack stack) {
        return !stack.isEmpty() && stack.isComponentsPatchEmpty() && InkRecipes.tier(stack.getFluid()) >= 0;
    }

    static int tier(FluidTank tank) {
        return tank.isEmpty() ? -1 : InkRecipes.tier(tank.getFluid().getFluid());
    }

    static int room(FluidTank tank, int tier) {
        return tank.isEmpty() || tier(tank) == tier ? tank.getSpace() : 0;
    }

    int waterSpace() {
        return Math.max(0, CauldronConfig.WATER_CAPACITY.get() - water);
    }

    @Override
    public int getTanks() {
        return 2;
    }

    @Override
    public FluidStack getFluidInTank(int tank) {
        return switch (tank) {
            case 0 -> input.getFluid().copy();
            case 1 -> water > 0 ? new FluidStack(Fluids.WATER, water) : FluidStack.EMPTY;
            default -> FluidStack.EMPTY;
        };
    }

    @Override
    public int getTankCapacity(int tank) {
        return switch (tank) {
            case 0 -> CauldronConfig.TANK_CAPACITY.get();
            case 1 -> CauldronConfig.WATER_CAPACITY.get();
            default -> 0;
        };
    }

    @Override
    public boolean isFluidValid(int tank, FluidStack stack) {
        return switch (tank) {
            case 0 -> ink(stack);
            case 1 -> !stack.isEmpty() && stack.getFluid() == Fluids.WATER && stack.isComponentsPatchEmpty();
            default -> false;
        };
    }

    @Override
    public int fill(FluidStack resource, FluidAction action) {
        int accepted;
        if (isFluidValid(1, resource)) {
            accepted = Math.min(waterSpace(), resource.getAmount());
            if (action.execute()) {
                water += accepted;
            }
        } else if (ink(resource)) {
            updateCapacity();
            int tier = InkRecipes.tier(resource.getFluid());
            int limit = intake.applyAsInt(tier);
            accepted = limit <= 0 ? 0 : input.fill(resource.copyWithAmount(Math.min(limit, resource.getAmount())), action);
            if (action.execute() && accepted > 0) {
                pipeTier = tier;
            }
        } else {
            return 0;
        }
        if (action.execute() && accepted > 0) {
            changed.run();
        }
        return accepted;
    }

    @Override
    public FluidStack drain(FluidStack resource, FluidAction action) {
        return FluidStack.EMPTY;
    }

    @Override
    public FluidStack drain(int maxDrain, FluidAction action) {
        return FluidStack.EMPTY;
    }

    boolean isEmpty() {
        return input.isEmpty() && output.isEmpty() && water == 0;
    }

    void save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.put("Input", input.writeToNBT(registries, new CompoundTag()));
        tag.put("Output", output.writeToNBT(registries, new CompoundTag()));
        if (pipeTier >= 0 && (!input.isEmpty() || !output.isEmpty())) {
            tag.putInt("PipeTier", pipeTier);
        }
        tag.putInt("Water", water);
        tag.putBoolean("Intermediate", intermediate);
    }

    void load(CompoundTag tag, HolderLookup.Provider registries) {
        readTank(input, tag.getCompound("Input"), registries);
        readTank(output, tag.getCompound("Output"), registries);
        pipeTier = tag.contains("PipeTier") ? tag.getInt("PipeTier") : -1;
        water = Math.max(0, tag.getInt("Water"));
        intermediate = !output.isEmpty() && tag.getBoolean("Intermediate");
    }

    private static void readTank(FluidTank tank, CompoundTag tag, HolderLookup.Provider registries) {
        tank.readFromNBT(registries, tag);
        if (!tank.isEmpty() && !ink(tank.getFluid())) {
            tank.setFluid(FluidStack.EMPTY);
        }
    }
}
