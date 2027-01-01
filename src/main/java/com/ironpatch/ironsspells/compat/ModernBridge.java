package com.ironpatch.ironsspells.compat;

import com.ironpatch.ironsspells.item.HolyCrossStaff;
import com.ironpatch.ironsspells.registry.ModItems;
import io.redspace.ironsspellbooks.data.AffinityData;
import io.redspace.ironsspellbooks.item.spell_containers.ImbuedContainer;
import io.redspace.ironsspellbooks.item.spell_containers.ScrollContainer;
import io.redspace.ironsspellbooks.item.spell_containers.SpellbookContainer;
import io.redspace.ironsspellbooks.item.spell_containers.SpellbookSkillContainer;
import io.redspace.ironsspellbooks.registries.ComponentRegistry;
import io.redspace.ironsspellbooks.registries.SpellRegistry;
import io.redspace.ironsspellbooks.spells.AbstractSpell;
import io.redspace.ironsspellbooks.spells.SpellDamageSource;
import io.redspace.skillcasting.container.SkillSlot;
import io.redspace.skillcasting.event.BuildCastContextEvent;
import io.redspace.skillcasting.skill.AbstractSkill;
import io.redspace.skillcasting.skill.SkillData;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;

/**
 * Direct Iron's Spells 4.x / Skillcasting calls.
 *
 * <p>This class must only be loaded when {@link IronCompat#isModern()} is true:
 * every type it mentions is absent from the 3.x runtime.  {@link IronCompat}
 * keeps it behind a version check so the JVM never resolves it on 3.x.</p>
 */
final class ModernBridge {
    private ModernBridge() {
    }

    /**
     * Gives a worn item the same one-slot, equip-gated, wheel-visible spell
     * container that 3.x's {@code ISpellContainer.create(1, true, true)} made.
     * The component is registered as a default so old 3.x stacks, which have no
     * patch entry for it, pick it up from the item prototype as well.
     */
    static Item.Properties withImbuedSpellContainer(Item.Properties properties, int slots) {
        return properties.component(
                ComponentRegistry.IMBUED_SPELL_CONTAINER,
                ImbuedContainer.create(true, slots));
    }

    static void registerLevelListener(IEventBus bus) {
        bus.addListener(ModernBridge::onBuildCastContextLevel);
    }

    private static void onBuildCastContextLevel(BuildCastContextEvent.Level event) {
        if (!(event.context().entityOwner() instanceof LivingEntity caster)) {
            return;
        }
        AbstractSkill skill = event.context().skill().value();
        if (!IronCompat.DIVINE_SMITE_ID.equals(skill.getSkillId())) {
            return;
        }
        if (!caster.getMainHandItem().is(ModItems.HOLY_CROSS.get())) {
            return;
        }
        event.setLevel(event.getLevel() + HolyCrossStaff.DIVINE_SMITE_LEVEL_BONUS);
    }

    static int scrollTier(ItemStack stack) {
        SkillData first = ScrollContainer.getScrollData(stack);
        if (first == null || first.getLevel() <= 0) {
            return -1;
        }
        if (!(first.getSkill() instanceof AbstractSpell spell)) {
            return -1;
        }
        return spell.getRarity(first.getLevel()).ordinal();
    }

    static ResourceLocation spellDamageSpellId(DamageSource source) {
        if (source instanceof SpellDamageSource spellSource) {
            AbstractSpell spell = spellSource.spell();
            return spell == null ? null : spell.getSkillId();
        }
        return null;
    }

    static void carryOverSpells(ItemStack source, ItemStack target, int slots) {
        if (!SpellbookContainer.has(source)) {
            return;
        }
        SpellbookSkillContainer sourceContainer = SpellbookContainer.get(source);
        if (sourceContainer == null || sourceContainer.getActiveSkillCount() <= 0) {
            return;
        }
        SpellbookSkillContainer base = SpellbookContainer.get(target);
        if (base == null) {
            base = SpellbookSkillContainer.create(slots);
        }
        var mutable = base.mutableCopy();
        for (SkillSlot slot : sourceContainer.getActiveSkills()) {
            AbstractSkill skill = slot.getSkill();
            if (skill != null) {
                // The 3.x ritual copied every spell as locked; keep that behaviour.
                mutable.addSkill(new SkillData(slot.skillData().getHolder(), slot.getLevel(), true));
            }
        }
        SpellbookContainer.set(target, mutable.toImmutable());
    }

    static List<Component> affinityTooltip(ResourceLocation spellId, int bonus) {
        AbstractSpell spell = SpellRegistry.getSpell(spellId);
        if (spell == null) {
            return List.of();
        }
        return List.copyOf(new AffinityData(spell, bonus).getDescriptionComponent());
    }
}
