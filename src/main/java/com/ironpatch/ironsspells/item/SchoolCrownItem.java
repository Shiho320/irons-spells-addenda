package com.ironpatch.ironsspells.item;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotContext;

/**
 * A school crown: the Gleaming Gold Crown's base headwear effects plus +10% of
 * one school's spell power and that school's ward.
 *
 * <p>The base {@link GleamingGoldCrownItem} already supplies +150 maximum mana,
 * +25% mana regeneration, the single spell slot and the head-slot-only Curios
 * restriction.  This subclass adds the school modifier in the same Curios
 * attribute map, so it only applies while the crown is in the head slot.</p>
 *
 * <p>The wards mirror Iron's own jewellery.  FIRE cancels
 * {@code DamageTypeTags.IS_FIRE} and clears fire in {@code CrownImmunityHandler},
 * like Fireward Ring.  FROST resets freezing ticks in {@code curioTick} and
 * permits walking on powder snow through NeoForge's item hook, like Frostward
 * Ring.  POISON removes the poison effect in {@code curioTick}, like Poisonward
 * Ring.</p>
 */
public class SchoolCrownItem extends GleamingGoldCrownItem {
    public static final double SCHOOL_SPELL_POWER_BONUS = 0.10D;

    public enum Ward {
        FIRE,
        FROST,
        POISON,
        /** For school crowns whose effect is implemented by a subclass. */
        NONE
    }

    private final Holder<Attribute> schoolSpellPower;
    private final Ward ward;
    private final String effectTooltipKey;

    public SchoolCrownItem(
            Holder<Attribute> schoolSpellPower,
            Ward ward,
            String effectTooltipKey,
            Item.Properties properties) {
        super(properties);
        this.schoolSpellPower = schoolSpellPower;
        this.ward = ward;
        this.effectTooltipKey = effectTooltipKey;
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
                this.schoolSpellPower,
                new AttributeModifier(
                        id.withSuffix("_school_spell_power"),
                        SCHOOL_SPELL_POWER_BONUS,
                        AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        return modifiers.build();
    }

    public Ward ward() {
        return this.ward;
    }

    /**
     * Mirrors Iron's {@code CurioBaseItem#isEquippedBy}, but restricts the crown
     * to Curios' head slot.
     */
    public boolean isWornInHeadBy(LivingEntity entity) {
        return CuriosApi.getCuriosInventory(entity)
                .map(inventory -> inventory.findCurios(stack -> stack.getItem() == this).stream()
                        .anyMatch(result -> HEAD_SLOT.equals(result.slotContext().identifier())))
                .orElse(false);
    }

    @Override
    public void curioTick(SlotContext slotContext, ItemStack stack) {
        if (!HEAD_SLOT.equals(slotContext.identifier())) {
            return;
        }
        if (this.ward == Ward.FROST) {
            slotContext.entity().setTicksFrozen(0);
        } else if (this.ward == Ward.POISON) {
            slotContext.entity().removeEffect(MobEffects.POISON);
        }
    }

    @Override
    public boolean canWalkOnPowderedSnow(ItemStack stack, LivingEntity wearer) {
        return this.ward == Ward.FROST;
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable(this.effectTooltipKey).withStyle(ChatFormatting.GRAY));
    }
}
