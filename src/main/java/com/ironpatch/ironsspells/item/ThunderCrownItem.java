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
 * <p>While worn, the crown grants +20% movement speed and +20% all damage;
 * during thunderstorms both bonuses rise to +40%. The movement-speed half uses
 * a transient Curios-tick attribute modifier that is refreshed when the weather
 * changes and removed when the crown leaves the head slot or is unequipped.
 * The all-damage half is applied to the wearer's outgoing damage by
 * {@code ThunderCrownHandler}.</p>
 */
public class ThunderCrownItem extends SchoolCrownItem {
    public static final double MOVEMENT_SPEED_BONUS = 0.20D;
    public static final double THUNDER_MOVEMENT_SPEED_BONUS = 0.40D;
    public static final double ALL_DAMAGE_BONUS = 0.20D;
    public static final double THUNDER_ALL_DAMAGE_BONUS = 0.40D;

    private static final ResourceLocation MOVEMENT_SPEED_MODIFIER_ID =
            IronsSpellsAddenda.id("thunder_crown_movement_speed");

    public ThunderCrownItem(
            Holder<Attribute> schoolSpellPower,
            String effectTooltipKey,
            Item.Properties properties) {
        super(schoolSpellPower, Ward.NONE, effectTooltipKey, properties);
    }

    @Override
    public void curioTick(SlotContext slotContext, ItemStack stack) {
        super.curioTick(slotContext, stack);
        LivingEntity entity = slotContext.entity();
        updateMovementSpeed(entity, HEAD_SLOT.equals(slotContext.identifier()));
    }

    @Override
    public void onUnequip(SlotContext slotContext, ItemStack newStack, ItemStack oldStack) {
        updateMovementSpeed(slotContext.entity(), false);
    }

    private static void updateMovementSpeed(LivingEntity entity, boolean worn) {
        AttributeInstance speed = entity.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        AttributeModifier current = speed.getModifier(MOVEMENT_SPEED_MODIFIER_ID);
        if (!worn) {
            if (current != null) {
                speed.removeModifier(MOVEMENT_SPEED_MODIFIER_ID);
            }
            return;
        }
        double bonus = entity.level().isThundering()
                ? THUNDER_MOVEMENT_SPEED_BONUS
                : MOVEMENT_SPEED_BONUS;
        if (current == null || current.amount() != bonus) {
            if (current != null) {
                speed.removeModifier(MOVEMENT_SPEED_MODIFIER_ID);
            }
            speed.addTransientModifier(
                    new AttributeModifier(
                            MOVEMENT_SPEED_MODIFIER_ID,
                            bonus,
                            AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }
}
