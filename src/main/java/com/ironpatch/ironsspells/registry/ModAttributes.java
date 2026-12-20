package com.ironpatch.ironsspells.registry;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeModificationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Custom player attributes used by the addon.
 *
 * <p>{@link #VILLAGER_REPUTATION} mirrors the player attribute Artifacts adds
 * for its Villager Hat: the value is read by
 * {@code VillagerReputationMixin} when a villager updates its trade prices.
 * The attribute is registered onto players in
 * {@link #onEntityAttributeModification(EntityAttributeModificationEvent)}.</p>
 */
public final class ModAttributes {
    public static final DeferredRegister<Attribute> ATTRIBUTES =
            DeferredRegister.create(Registries.ATTRIBUTE, IronsSpellsAddenda.MOD_ID);

    public static final DeferredHolder<Attribute, Attribute> VILLAGER_REPUTATION =
            ATTRIBUTES.register(
                    "villager_reputation",
                    () -> new RangedAttribute(
                            "attribute.name." + IronsSpellsAddenda.MOD_ID + ".villager_reputation",
                            0.0D,
                            0.0D,
                            1024.0D).setSyncable(true));

    private ModAttributes() {
    }

    public static void register(IEventBus modEventBus) {
        ATTRIBUTES.register(modEventBus);
        modEventBus.addListener(ModAttributes::onEntityAttributeModification);
    }

    private static void onEntityAttributeModification(EntityAttributeModificationEvent event) {
        event.add(EntityType.PLAYER, VILLAGER_REPUTATION);
    }
}
