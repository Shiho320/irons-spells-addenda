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
 * The Wreath Staff: the nature-school staff of this addon.
 *
 * <p>A living wreath crowns a vine-wrapped wooden haft.  Its bonuses follow the
 * same main-hand attribute layout Iron's Spells uses for its own staves: +15%
 * Nature Spell Power, +5% Spell Power and +20% Mana Regeneration while held in
 * the main hand.  The tier values are the modifiers Iron's applies to the
 * player's base values, so the tooltip shows 5 attack damage (1 base + 4) and
 * 1.0 attack speed (4 base - 3.0) — the same combat profile as Iron's own
 * Graybeard Staff.  Mana Regeneration uses Iron's {@code MagicPercentAttribute},
 * which NeoForge always prints as a percentage, so the 0.2 bonus reads "+20%".</p>
 */
public class WreathStaff extends StaffItem {
    public static final double NATURE_SPELL_POWER_BONUS = 0.15D;
    public static final double SPELL_POWER_BONUS = 0.05D;
    public static final double MANA_REGEN_BONUS = 0.20D;

    /** The in-game tooltip adds the player's base 1.0 attack damage to this. */
    public static final float ATTACK_DAMAGE_BONUS = 4.0F;
    /** The in-game tooltip adds the player's base 4.0 attack speed to this. */
    public static final float ATTACK_SPEED_MODIFIER = -3.0F;

    /** Main-hand stats and the school bonuses shared with Iron's staff items. */
    public static final StaffTier TIER = new StaffTier(
            ATTACK_DAMAGE_BONUS,
            ATTACK_SPEED_MODIFIER,
            new AttributeContainer(
                    AttributeRegistry.NATURE_SPELL_POWER,
                    NATURE_SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_POWER,
                    SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.MANA_REGEN,
                    MANA_REGEN_BONUS,
                    Operation.ADD_MULTIPLIED_BASE));

    public WreathStaff(Item.Properties properties) {
        super(properties);
    }

    /**
     * The staff is code-driven since 0.3.1: {@code wreath_staff.json} is a
     * {@code builtin/entity} shell and {@code WreathStaffRenderer} draws the
     * baked body plus the crystal {@code ModelPart}.  This flag is Iron's own
     * registration convention (it keeps the generic client extension off the
     * item); this addon registers {@code WreathStaffClientExtensions} itself.
     */
    @Override
    public boolean hasCustomRendering() {
        return true;
    }

    /** Translation key of the flavour line shown under the staff's stats. */
    protected String tooltipKey() {
        return "tooltip.irons_spells_addenda.wreath_staff.desc";
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, TooltipContext context, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable(tooltipKey())
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
