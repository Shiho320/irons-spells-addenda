package com.ironpatch.ironsspells.compat;

import net.minecraft.core.Holder;
import net.minecraft.world.entity.ai.attributes.Attribute;

/**
 * Attribute holders shared by the addon's items.
 *
 * <p>Iron's Spells 4.0 moved the implementation registries from
 * {@code io.redspace.ironsspellbooks.api.registry} to
 * {@code io.redspace.ironsspellbooks.registries} and moved four casting
 * attributes to Skillcasting.  The names did not change, so the holders are
 * resolved once by {@link IronCompat}; item code never imports either version's
 * registry class and the same JAR can load on both 3.x and 4.x.</p>
 */
public final class CompatAttributes {
    public static final Holder<Attribute> MAX_MANA = IronCompat.attribute("MAX_MANA");
    public static final Holder<Attribute> MANA_REGEN = IronCompat.attribute("MANA_REGEN");
    public static final Holder<Attribute> SPELL_POWER = IronCompat.attribute("SPELL_POWER");
    public static final Holder<Attribute> SPELL_RESIST = IronCompat.attribute("SPELL_RESIST");
    public static final Holder<Attribute> CAST_TIME_REDUCTION = IronCompat.attribute("CAST_TIME_REDUCTION");
    public static final Holder<Attribute> COOLDOWN_REDUCTION = IronCompat.attribute("COOLDOWN_REDUCTION");
    public static final Holder<Attribute> FIRE_SPELL_POWER = IronCompat.attribute("FIRE_SPELL_POWER");
    public static final Holder<Attribute> ICE_SPELL_POWER = IronCompat.attribute("ICE_SPELL_POWER");
    public static final Holder<Attribute> NATURE_SPELL_POWER = IronCompat.attribute("NATURE_SPELL_POWER");
    public static final Holder<Attribute> LIGHTNING_SPELL_POWER = IronCompat.attribute("LIGHTNING_SPELL_POWER");
    public static final Holder<Attribute> HOLY_SPELL_POWER = IronCompat.attribute("HOLY_SPELL_POWER");
    public static final Holder<Attribute> EVOCATION_SPELL_POWER = IronCompat.attribute("EVOCATION_SPELL_POWER");
    public static final Holder<Attribute> ENDER_SPELL_POWER = IronCompat.attribute("ENDER_SPELL_POWER");
    public static final Holder<Attribute> BLOOD_SPELL_POWER = IronCompat.attribute("BLOOD_SPELL_POWER");

    private CompatAttributes() {
    }

    /**
     * Spell Projectile Speed was added to Iron's Spells in 4.0; the 3.x runtime
     * has no such attribute and must never resolve this holder.  Call it only
     * inside the {@link IronCompat#isVersion4OrNewer()} branch.
     */
    public static Holder<Attribute> spellProjectileSpeed() {
        return IronCompat.attribute("SPELL_PROJECTILE_SPEED");
    }
}
