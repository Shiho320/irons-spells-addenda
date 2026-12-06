package com.ironpatch.ironsspells.item;

import com.google.common.collect.ImmutableMultimap;
import com.google.common.collect.Multimap;
import com.ironpatch.ironsspells.IronsSpellsAddenda;
import io.redspace.ironslib.registry.IronsLibRegistries;
import io.redspace.ironsspellbooks.api.registry.AttributeRegistry;
import java.util.UUID;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

/**
 * A wreath that can be worn only in Curios' head slot.
 *
 * <p>The plain wreath is purely cosmetic.  The magic wreath adds +5% nature
 * spell power and +5% healing received while in the head slot.  The wreath is
 * not an armor item and is deliberately not {@code Equipable}, so it does not
 * go into the helmet slot.</p>
 */
public class WreathItem extends Item implements ICurioItem {
    public static final double NATURE_SPELL_POWER_BONUS = 0.05D;
    public static final double HEALING_RECEIVED_BONUS = 0.05D;

    private final boolean magic;

    public WreathItem(boolean magic, Properties properties) {
        super(properties);
        this.magic = magic;
    }

    public boolean isMagic() {
        return this.magic;
    }

    @Override
    public Multimap<Holder<Attribute>, AttributeModifier> getAttributeModifiers(
            SlotContext slotContext, ResourceLocation id, ItemStack stack) {
        if (!this.magic || !"head".equals(slotContext.identifier())) {
            return ImmutableMultimap.of();
        }
        return ImmutableMultimap.<Holder<Attribute>, AttributeModifier>builder()
                .put(
                        AttributeRegistry.NATURE_SPELL_POWER,
                        new AttributeModifier(
                                IronsSpellsAddenda.id("magic_wreath_curio_nature"),
                                NATURE_SPELL_POWER_BONUS,
                                AttributeModifier.Operation.ADD_MULTIPLIED_BASE))
                .put(
                        IronsLibRegistries.AttributeRegistry.HEALING_RECEIVED,
                        new AttributeModifier(
                                IronsSpellsAddenda.id("magic_wreath_curio_healing"),
                                HEALING_RECEIVED_BONUS,
                                AttributeModifier.Operation.ADD_MULTIPLIED_BASE))
                .build();
    }

    @SuppressWarnings("removal")
    @Override
    public Multimap<Holder<Attribute>, AttributeModifier> getAttributeModifiers(
            SlotContext slotContext, UUID uuid, ItemStack stack) {
        return getAttributeModifiers(
                slotContext,
                IronsSpellsAddenda.id("magic_wreath_curio_" + uuid.toString().replace("-", "")),
                stack);
    }
}
