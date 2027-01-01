package com.ironpatch.ironsspells.item;

import com.ironpatch.ironsspells.compat.CompatAttributes;
import com.ironpatch.ironsspells.compat.IronCompat;
import io.redspace.ironsspellbooks.item.SpellBook;
import io.redspace.ironsspellbooks.item.weapons.AttributeContainer;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.NotNull;

/**
 * A lightning-school spellbook.
 *
 * <p>While equipped in the Curios {@code spellbook} slot it always grants
 * +200 Max Mana.  The second bonus depends on Iron's Spells:
 * on 3.x it grants +10% Lightning Spell Power; on 4.0 or newer that bonus is
 * replaced by +25% Spell Projectile Speed.  The item only reuses the public
 * Iron's Spells API ({@link SpellBook} + {@link AttributeContainer}); the spell
 * container, casting, lectern support and equip sound are inherited from the
 * base spellbook implementation.</p>
 *
 * <p>Curios renders the "When equipped as Spell Book:" attribute block itself
 * from the containers registered in the constructor, so the tooltip only adds
 * the flavour line here.</p>
 */
public class ThunderSpellBook extends SpellBook {
    /** Number of spell slots, matching the power level of the school spellbooks. */
    public static final int SPELL_SLOTS = 10;
    public static final double LIGHTNING_SPELL_POWER_BONUS = 0.10D;
    public static final double SPELL_PROJECTILE_SPEED_BONUS = 0.25D;
    public static final double MAX_MANA_BONUS = 200.0D;

    public ThunderSpellBook(Item.Properties properties) {
        super(SPELL_SLOTS, properties);
        if (IronCompat.isVersion4OrNewer()) {
            withSpellbookAttributes(
                    new AttributeContainer(
                            CompatAttributes.spellProjectileSpeed(),
                            SPELL_PROJECTILE_SPEED_BONUS,
                            AttributeModifier.Operation.ADD_MULTIPLIED_BASE),
                    new AttributeContainer(
                            CompatAttributes.MAX_MANA,
                            MAX_MANA_BONUS,
                            AttributeModifier.Operation.ADD_VALUE));
        } else {
            withSpellbookAttributes(
                    new AttributeContainer(
                            CompatAttributes.LIGHTNING_SPELL_POWER,
                            LIGHTNING_SPELL_POWER_BONUS,
                            AttributeModifier.Operation.ADD_MULTIPLIED_BASE),
                    new AttributeContainer(
                            CompatAttributes.MAX_MANA,
                            MAX_MANA_BONUS,
                            AttributeModifier.Operation.ADD_VALUE));
        }
    }

    @Override
    public void appendHoverText(@NotNull ItemStack stack, TooltipContext context, @NotNull List<Component> tooltip, @NotNull TooltipFlag flag) {
        super.appendHoverText(stack, context, tooltip, flag);

        // Only the flavour line: the "When equipped as Spell Book:" block with the
        // two attribute lines is appended automatically by Curios afterwards.
        tooltip.add(Component.translatable("tooltip.irons_spells_addenda.thunder_spell_book.desc")
                .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
