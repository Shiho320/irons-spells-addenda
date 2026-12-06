package com.ironpatch.ironsspells.item;

import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import io.redspace.ironsspellbooks.item.weapons.AttributeContainer;
import io.redspace.ironsspellbooks.item.weapons.StaffItem;
import io.redspace.ironsspellbooks.item.weapons.StaffTier;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * The Grimoire Staff: the evocation-school staff built around the Nameless
 * Grimoire.
 *
 * <p>Its main-hand bonuses follow the same attribute layout Iron's Spells uses
 * for its own staves: +15% Evocation Spell Power, +5% Spell Power and +10%
 * Cooldown Reduction.  The tier values are modifiers on the player's base
 * values, so the tooltip shows 5 attack damage (1 base + 4) and 1.0 attack
 * speed (4 base - 3.0).</p>
 *
 * <p>The staff itself is the casting implement; the Nameless Grimoire is only
 * its crafting core and the source of the "unreadable script" flavour.  Unlike
 * Iron's spell books, the grimoire cannot store spells.</p>
 */
public class EvocationStaff extends StaffItem {
    public static final double EVOCATION_SPELL_POWER_BONUS = 0.15D;
    public static final double SPELL_POWER_BONUS = 0.05D;
    public static final double COOLDOWN_REDUCTION_BONUS = 0.10D;

    /** The in-game tooltip adds the player's base 1.0 attack damage to this. */
    public static final float ATTACK_DAMAGE_BONUS = 4.0F;
    /** The in-game tooltip adds the player's base 4.0 attack speed to this. */
    public static final float ATTACK_SPEED_MODIFIER = -3.0F;

    /** Main-hand stats and the school bonuses shared with Iron's staff items. */
    public static final StaffTier TIER = new StaffTier(
            ATTACK_DAMAGE_BONUS,
            ATTACK_SPEED_MODIFIER,
            new AttributeContainer(
                    AttributeRegistry.EVOCATION_SPELL_POWER,
                    EVOCATION_SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_POWER,
                    SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.COOLDOWN_REDUCTION,
                    COOLDOWN_REDUCTION_BONUS,
                    Operation.ADD_MULTIPLIED_BASE));

    public EvocationStaff(Item.Properties properties) {
        super(properties);
    }

    @Override
    public boolean hasCustomRendering() {
        return true;
    }

    @Override
    public void appendHoverText(
            @NotNull ItemStack stack,
            TooltipContext context,
            @NotNull List<Component> tooltip,
            @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.evocation_staff.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
