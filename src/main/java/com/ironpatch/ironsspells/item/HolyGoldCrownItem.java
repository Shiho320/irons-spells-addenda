package com.ironpatch.ironsspells.item;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import com.ironpatch.ironsspells.registry.ModAttributes;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;

/**
 * The Holy Gold Crown: a school crown that also grants villager reputation
 * while worn.
 *
 * <p>The reputation value is modeled as a player attribute and added to
 * villagers' trade-price reputation by {@code VillagerReputationMixin}. This is
 * the same approach Artifacts uses for its Villager Hat, but with this addon's
 * own attribute so no Artifacts runtime dependency is needed. The value here is
 * 75, matching the Villager Hat default.</p>
 */
public class HolyGoldCrownItem extends SchoolCrownItem {
    public static final double VILLAGER_REPUTATION_BONUS = 75.0D;

    public HolyGoldCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }

    @Override
    public Multimap<Holder<Attribute>, AttributeModifier> getAttributeModifiers(
            SlotContext slotContext, ResourceLocation id, ItemStack stack) {
        if (!HEAD_SLOT.equals(slotContext.identifier())) {
            return ImmutableMultimap.of();
        }
        ImmutableMultimap.Builder<Holder<Attribute>, AttributeModifier> modifiers =
                ImmutableMultimap.builder();
        modifiers.putAll(super.getAttributeModifiers(slotContext, id, stack));
        modifiers.put(
                ModAttributes.VILLAGER_REPUTATION,
                new AttributeModifier(
                        id.withSuffix("_villager_reputation"),
                        VILLAGER_REPUTATION_BONUS,
                        AttributeModifier.Operation.ADD_VALUE));
        return modifiers.build();
    }
}
