package com.ironpatch.ironsspells.item;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;

/**
 * The Thunder Crown: a school crown whose +10% lightning spell power comes from
 * {@link SchoolCrownItem}, and whose signature effect scales with the weather.
 *
 * <p>While worn, the crown grants +10% movement speed and +10% attack speed;
 * during thunderstorms both bonuses rise to +20%. Movement speed uses
 * {@link Attributes#MOVEMENT_SPEED} with {@code ADD_MULTIPLIED_BASE}; attack
 * speed uses {@link Attributes#ATTACK_SPEED} with {@code ADD_MULTIPLIED_TOTAL},
 * the same attribute and operation as Haste. Both are transient Curios-tick
 * attribute modifiers that are refreshed when the weather changes and removed
 * when the crown leaves the head slot or is unequipped.</p>
 */
public class ThunderCrownItem extends SchoolCrownItem {
    public static final double MOVEMENT_SPEED_BONUS = 0.10D;
    public static final double THUNDER_MOVEMENT_SPEED_BONUS = 0.20D;
    public static final double ATTACK_SPEED_BONUS = 0.10D;
    public static final double THUNDER_ATTACK_SPEED_BONUS = 0.20D;

    private static final ResourceLocation MOVEMENT_SPEED_MODIFIER_ID =
            IronsSpellsAddenda.id("thunder_crown_movement_speed");
    private static final ResourceLocation ATTACK_SPEED_MODIFIER_ID =
            IronsSpellsAddenda.id("thunder_crown_attack_speed");

    public ThunderCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }

    @Override
    public void curioTick(SlotContext slotContext, ItemStack stack) {
        super.curioTick(slotContext, stack);
        updateBonuses(slotContext.entity(), HEAD_SLOT.equals(slotContext.identifier()));
    }

    @Override
    public void onUnequip(SlotContext slotContext, ItemStack newStack, ItemStack oldStack) {
        updateBonuses(slotContext.entity(), false);
    }

    private static void updateBonuses(LivingEntity entity, boolean worn) {
        boolean thundering = entity.level().isThundering();
        updateModifier(entity, Attributes.MOVEMENT_SPEED, MOVEMENT_SPEED_MODIFIER_ID,
                thundering ? THUNDER_MOVEMENT_SPEED_BONUS : MOVEMENT_SPEED_BONUS,
                AttributeModifier.Operation.ADD_MULTIPLIED_BASE, worn);
        updateModifier(entity, Attributes.ATTACK_SPEED, ATTACK_SPEED_MODIFIER_ID,
                thundering ? THUNDER_ATTACK_SPEED_BONUS : ATTACK_SPEED_BONUS,
                AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL, worn);
    }

    private static void updateModifier(
            LivingEntity entity,
            Holder<Attribute> attribute,
            ResourceLocation modifierId,
            double bonus,
            AttributeModifier.Operation operation,
            boolean worn) {
        AttributeInstance instance = entity.getAttribute(attribute);
        if (instance == null) {
            return;
        }
        AttributeModifier current = instance.getModifier(modifierId);
        if (!worn) {
            if (current != null) {
                instance.removeModifier(modifierId);
            }
            return;
        }
        if (current == null || current.amount() != bonus) {
            if (current != null) {
                instance.removeModifier(modifierId);
            }
            instance.addTransientModifier(
                    new AttributeModifier(modifierId, bonus, operation));
        }
    }
}
