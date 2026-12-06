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
 * The Ender Scepter: the addon's ender-school staff (item id {@code ender_scepter}).
 *
 * <p>A reforged Artificer's Cane: dragonskin grips, a short ceremonial haft, an open
 * chorus-flower crown and an Eye of Ender at its heart.  Its main-hand bonuses follow the same attribute
 * layout Iron's Spells uses for its own staves: +15% Ender Spell Power, +5%
 * Spell Power, +10% Spell Resistance and +10% Cast Time Reduction.  The tier
 * values are modifiers on the player's base values, so the tooltip shows
 * 8 attack damage (1 base + 7) and 1.5 attack speed (4 base - 2.5).</p>
 */
public class EnderScepter extends StaffItem {
    public static final double ENDER_SPELL_POWER_BONUS = 0.15D;
    public static final double SPELL_POWER_BONUS = 0.05D;
    public static final double SPELL_RESIST_BONUS = 0.10D;
    public static final double CAST_TIME_REDUCTION_BONUS = 0.10D;

    /** The in-game tooltip adds the player's base 1.0 attack damage to this. */
    public static final float ATTACK_DAMAGE_BONUS = 7.0F;
    /** The in-game tooltip adds the player's base 4.0 attack speed to this. */
    public static final float ATTACK_SPEED_MODIFIER = -2.5F;

    /** Main-hand stats and the school bonuses shared with Iron's staff items. */
    public static final StaffTier TIER = new StaffTier(
            ATTACK_DAMAGE_BONUS,
            ATTACK_SPEED_MODIFIER,
            new AttributeContainer(
                    AttributeRegistry.ENDER_SPELL_POWER,
                    ENDER_SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_POWER,
                    SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_RESIST,
                    SPELL_RESIST_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.CAST_TIME_REDUCTION,
                    CAST_TIME_REDUCTION_BONUS,
                    Operation.ADD_MULTIPLIED_BASE));

    public EnderScepter(Item.Properties properties) {
        super(properties);
    }

    /**
     * The Ender Scepter is a hybrid code-driven model: {@code ender_scepter.json}
     * is a {@code builtin/entity} shell and {@code EnderScepterRenderer} draws the
     * baked body plus the floating Eye.
     */
    @Override
    public boolean hasCustomRendering() {
        return true;
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, TooltipContext context, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.ender_scepter.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
