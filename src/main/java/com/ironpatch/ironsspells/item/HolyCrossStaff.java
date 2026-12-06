package com.ironpatch.ironsspells.item;

import io.redspace.ironsspellbooks.api.item.curios.AffinityData;
import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import io.redspace.ironsspellbooks.api.registry.SpellRegistry;
import io.redspace.ironsspellbooks.item.weapons.AttributeContainer;
import io.redspace.ironsspellbooks.item.weapons.StaffItem;
import io.redspace.ironsspellbooks.item.weapons.StaffTier;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * The Holy Cross: a holy-school staff shaped like an ornate church cross.
 *
 * <p>Its three bonuses follow the same main-hand attribute layout Iron's Spells
 * uses for its own staves: +15% Holy Spell Power, +5% Spell Power and +10% Cast
 * Time Reduction while held in the main hand. The tier values are the modifiers
 * Iron's applies to the player's base values, so the tooltip shows 12 attack
 * damage (1 base + 11) and 0.8 attack speed (4 base - 3.2).</p>
 *
 * <p>While held in the main hand it also grants one extra level to Divine Smite.
 * The level itself is applied by {@code HolyCrossLevelHandler} through Iron's
 * {@code ModifySpellLevelEvent}; the tooltip reuses Iron's affinity line so the
 * presentation matches the Cursed Doll Spellbook.</p>
 */
public class HolyCrossStaff extends StaffItem {
    public static final double HOLY_SPELL_POWER_BONUS = 0.15D;
    public static final double SPELL_POWER_BONUS = 0.05D;
    public static final double CAST_TIME_REDUCTION_BONUS = 0.10D;

    /** The in-game tooltip adds the player's base 1.0 attack damage to this. */
    public static final float ATTACK_DAMAGE_BONUS = 11.0F;
    /** The in-game tooltip adds the player's base 4.0 attack speed to this. */
    public static final float ATTACK_SPEED_MODIFIER = -3.2F;

    /** Divine Smite spell levels granted while the staff is held in the main hand. */
    public static final int DIVINE_SMITE_LEVEL_BONUS = 1;

    /** Main-hand stats and the school bonuses shared with Iron's staff items. */
    public static final StaffTier TIER = new StaffTier(
            ATTACK_DAMAGE_BONUS,
            ATTACK_SPEED_MODIFIER,
            new AttributeContainer(
                    AttributeRegistry.HOLY_SPELL_POWER,
                    HOLY_SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.SPELL_POWER,
                    SPELL_POWER_BONUS,
                    Operation.ADD_MULTIPLIED_BASE),
            new AttributeContainer(
                    AttributeRegistry.CAST_TIME_REDUCTION,
                    CAST_TIME_REDUCTION_BONUS,
                    Operation.ADD_MULTIPLIED_BASE));

    public HolyCrossStaff(Item.Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, TooltipContext context, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.holy_cross.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
        // Reuse Iron's own affinity description: a yellow "[spell] level +1"
        // line, exactly like the Cursed Doll Spellbook's spell-level display.
        // It is the last flavour line before the vanilla main-hand attribute block.
        tooltip.addAll(new AffinityData(Map.of(
                SpellRegistry.DIVINE_SMITE_SPELL.get().getSpellResource(),
                DIVINE_SMITE_LEVEL_BONUS)).getDescriptionComponent());
    }
}
