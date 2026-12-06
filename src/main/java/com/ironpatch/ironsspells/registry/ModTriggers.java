package com.ironpatch.ironsspells.registry;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.advancement.HolyCrossTrigger;
import net.minecraft.advancements.CriterionTrigger;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Custom advancement criteria for the Holy Cross combat advancements. */
public final class ModTriggers {
    public static final DeferredRegister<CriterionTrigger<?>> TRIGGERS =
            DeferredRegister.create(BuiltInRegistries.TRIGGER_TYPES, IronsSpellsAddenda.MOD_ID);

    public static final DeferredHolder<CriterionTrigger<?>, HolyCrossTrigger> HOLY_CROSS_MELEE =
            TRIGGERS.register("holy_cross_melee", HolyCrossTrigger::new);

    public static final DeferredHolder<CriterionTrigger<?>, HolyCrossTrigger> DIVINE_SMITE_80 =
            TRIGGERS.register("divine_smite_80", HolyCrossTrigger::new);

    private ModTriggers() {
    }

    public static void register(IEventBus modEventBus) {
        TRIGGERS.register(modEventBus);
    }
}
