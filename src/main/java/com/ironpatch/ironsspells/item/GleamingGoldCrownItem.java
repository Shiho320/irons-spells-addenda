package com.ironpatch.ironsspells.item;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.compat.CompatAttributes;
import com.ironpatch.ironsspells.compat.IronCompat;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurio;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

/**
 * The gleaming gold crown: the cleansed Tarnished Crown, worn only in Curios'
 * head slot.
 *
 * <p>It keeps the Tarnished Crown's positive effects (+150 maximum mana, +25%
 * mana regeneration and one spell slot) and drops its -15% attack damage
 * penalty.  It is deliberately not {@code Equipable} and has no armor value, so
 * it never takes the helmet slot.  The single spell slot matches Iron's Spells'
 * own Tarnished Crown: on 4.x it is a default {@code IMBUED_SPELL_CONTAINER}
 * component and on 3.x the equivalent legacy {@code SPELL_CONTAINER}
 * component, both installed on the item prototype at registration.  A server
 * tick fallback repairs any stack that predates the prototype component.</p>
 */
public class GleamingGoldCrownItem extends Item implements ICurioItem {
    public static final String HEAD_SLOT = "head";
    public static final double MAX_MANA_BONUS = 150.0D;
    public static final double MANA_REGEN_BONUS = 0.25D;
    public static final int SPELL_SLOTS = 1;

    public GleamingGoldCrownItem(Properties properties) {
        super(properties);
    }

    @Override
    public Multimap<Holder<Attribute>, AttributeModifier> getAttributeModifiers(
            SlotContext slotContext, ResourceLocation id, ItemStack stack) {
        if (!HEAD_SLOT.equals(slotContext.identifier())) {
            return ImmutableMultimap.of();
        }
        return ImmutableMultimap.<Holder<Attribute>, AttributeModifier>builder()
                .put(
                        CompatAttributes.MAX_MANA,
                        new AttributeModifier(
                                id.withSuffix("_max_mana"),
                                MAX_MANA_BONUS,
                                AttributeModifier.Operation.ADD_VALUE))
                .put(
                        CompatAttributes.MANA_REGEN,
                        new AttributeModifier(
                                id.withSuffix("_mana_regen"),
                                MANA_REGEN_BONUS,
                                AttributeModifier.Operation.ADD_MULTIPLIED_BASE))
                .build();
    }

    @SuppressWarnings("removal")
    @Override
    public Multimap<Holder<Attribute>, AttributeModifier> getAttributeModifiers(
            SlotContext slotContext, UUID uuid, ItemStack stack) {
        return getAttributeModifiers(
                slotContext,
                IronsSpellsAddenda.id(
                        "gleaming_gold_crown_curio_" + uuid.toString().replace("-", "")),
                stack);
    }

    /**
     * Safety net for legacy stacks without the prototype container.  4.x is a
     * no-op here because the item prototype already carries the component.
     */
    @Override
    public void inventoryTick(
            ItemStack stack, Level level, Entity entity, int slotId, boolean isSelected) {
        if (!level.isClientSide) {
            IronCompat.ensureImbuedSpellContainer(stack, SPELL_SLOTS);
        }
        super.inventoryTick(stack, level, entity, slotId, isSelected);
    }

    /**
     * All crowns inherit the diamond-armor equip sound, including the school
     * crown subclasses.
     */
    @Override
    public ICurio.SoundInfo getEquipSound(SlotContext slotContext, ItemStack stack) {
        return new ICurio.SoundInfo(SoundEvents.ARMOR_EQUIP_DIAMOND.value(), 1.0F, 1.0F);
    }

    /**
     * Curios 9.5.1's default {@code onEquipFromUse} plays the generic sound from
     * its empty default ICurio, bypassing an item's {@link #getEquipSound}.
     * Play the sound we report explicitly so putting a crown into the head slot
     * uses the diamond-armor equip sound.
     */
    @Override
    public void onEquipFromUse(SlotContext slotContext, ItemStack stack) {
        ICurio.SoundInfo sound = getEquipSound(slotContext, stack);
        LivingEntity wearer = slotContext.entity();
        wearer.level().playSound(
                null,
                wearer.blockPosition(),
                sound.soundEvent(),
                wearer.getSoundSource(),
                sound.volume(),
                sound.pitch());
    }
}
