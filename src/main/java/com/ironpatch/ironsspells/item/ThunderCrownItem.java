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
 * {@link SchoolCrownItem}, and whose weather effect is active only while the
 * world weather is thunder.
 *
 * <p>During thunderstorms the wearer gets +10% movement speed through a
 * transient Curios-tick attribute modifier. The separate +10% all-damage bonus
 * is applied to the wearer's outgoing damage by
 * {@code ThunderCrownHandler}. The speed modifier is removed as soon as the
 * weather changes or the crown leaves the head slot, and also on unequip.</p>
 */
public class ThunderCrownItem extends SchoolCrownItem {
    public static final double MOVEMENT_SPEED_BONUS = 0.10D;
    public static final double ALL_DAMAGE_BONUS = 0.10D;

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
        boolean active = HEAD_SLOT.equals(slotContext.identifier())
                && entity.level().isThundering();
        updateMovementSpeed(entity, active);
    }

    @Override
    public void onUnequip(SlotContext slotContext, ItemStack newStack, ItemStack oldStack) {
        updateMovementSpeed(slotContext.entity(), false);
    }

    private static void updateMovementSpeed(LivingEntity entity, boolean active) {
        AttributeInstance speed = entity.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) {
            return;
        }
        if (active) {
            if (speed.getModifier(MOVEMENT_SPEED_MODIFIER_ID) == null) {
                speed.addTransientModifier(
                        new AttributeModifier(
                                MOVEMENT_SPEED_MODIFIER_ID,
                                MOVEMENT_SPEED_BONUS,
                                AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            }
        } else if (speed.getModifier(MOVEMENT_SPEED_MODIFIER_ID) != null) {
            speed.removeModifier(MOVEMENT_SPEED_MODIFIER_ID);
        }
    }
}
