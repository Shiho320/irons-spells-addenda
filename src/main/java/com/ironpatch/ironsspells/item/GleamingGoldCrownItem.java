package com.ironpatch.ironsspells.item;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import com.ironpatch.ironsspells.IronsSpellsAddenda;
import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import io.redspace.ironsspellbooks.api.spells.IPresetSpellContainer;
import io.redspace.ironsspellbooks.api.spells.ISpellContainer;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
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
 * it never takes the helmet slot.  The spell slot is the same preset container
 * Iron's Spells uses for its own Tarnished Crown.</p>
 */
public class GleamingGoldCrownItem extends Item implements ICurioItem, IPresetSpellContainer {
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
                        AttributeRegistry.MAX_MANA,
                        new AttributeModifier(
                                id.withSuffix("_max_mana"),
                                MAX_MANA_BONUS,
                                AttributeModifier.Operation.ADD_VALUE))
                .put(
                        AttributeRegistry.MANA_REGEN,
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

    @Override
    public void initializeSpellContainer(ItemStack stack) {
        if (stack == null) {
            return;
        }
        if (!ISpellContainer.isSpellContainer(stack)) {
            ISpellContainer.set(stack, ISpellContainer.create(SPELL_SLOTS, true, true));
        }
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
