package com.ironpatch.ironsspells.cauldron;

import net.neoforged.neoforge.common.ModConfigSpec;

public final class CauldronConfig {
    public static final int MAX_PARALLEL_BATCHES = 4;
    public static final ModConfigSpec SPEC;
    static final ModConfigSpec.IntValue TANK_CAPACITY;
    static final ModConfigSpec.IntValue WATER_CAPACITY;
    static final ModConfigSpec.IntValue PARALLEL_BATCHES;

    static {
        var builder = new ModConfigSpec.Builder();
        builder.push("thunderCauldron");
        // A manual clear must fit into a single stack of glass bottles.
        TANK_CAPACITY = builder.comment("Capacity of each ink tank (mB), up to 64 bottles.")
                .defineInRange("tankCapacity", 4000, 250, 64 * CauldronFluids.BOTTLE);
        WATER_CAPACITY = builder.comment("Internal water reserve (mB).")
                .defineInRange("waterCapacity", 4000, 250, 32000);
        PARALLEL_BATCHES = builder.comment("Maximum concurrent ink upgrades or scroll washes.")
                .defineInRange("parallelBatches", MAX_PARALLEL_BATCHES, 1, MAX_PARALLEL_BATCHES);
        builder.pop();
        SPEC = builder.build();
    }

    private CauldronConfig() {
    }
}
