package com.ironpatch.ironsspells.compat;

import com.ironpatch.ironsspells.item.HolyCrossStaff;
import com.ironpatch.ironsspells.registry.ModItems;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import java.util.function.Supplier;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import org.jetbrains.annotations.Nullable;

/**
 * Runtime compatibility between Iron's Spells 'n Spellbooks 3.16.x and 4.x.
 *
 * <p>The addon is compiled against Iron's 4.0.1 (and Skillcasting 1.0.x).  Most
 * of the 4.0 API only changed packages, so the handful of calls that differ are
 * kept here.  4.x calls live in {@link ModernBridge}; 3.x calls are resolved
 * reflectively by the nested holders below.  Keeping 3.x types out of our
 * constant pool is what lets one JAR load on both versions.</p>
 *
 * <p>What is shared: item IDs/tags/recipes, spell IDs, {@code StaffItem} /
 * {@code StaffTier} / {@code AttributeContainer}, {@code SpellBook},
 * {@code InkItem.fluid()}, the cauldron recipe API, the server config fields and
 * all Curios/JEI/vanilla code.  What differs: attribute registry locations,
 * spell container classes, the spell-level event, spell damage source and
 * affinity tooltip construction.</p>
 */
public final class IronCompat {
    /** Spell id of Divine Smite in both Iron's 3.16.5 and 4.0.1. */
    public static final ResourceLocation DIVINE_SMITE_ID =
            ResourceLocation.fromNamespaceAndPath("irons_spellbooks", "divine_smite");

    private static final String MODERN_MARKER =
            "io.redspace.ironsspellbooks.item.spell_containers.SpellbookContainer";
    private static final String SKILLCASTING_MARKER =
            "io.redspace.skillcasting.skill.SkillData";
    private static final String MODERN_ATTRIBUTES =
            "io.redspace.ironsspellbooks.registries.AttributeRegistry";
    private static final String LEGACY_ATTRIBUTES =
            "io.redspace.ironsspellbooks.api.registry.AttributeRegistry";
    private static final String SKILLCASTING_ATTRIBUTES =
            "io.redspace.skillcasting.registry.SkillcastingAttributes";

    private static final boolean MODERN =
            classExists(MODERN_MARKER) && classExists(SKILLCASTING_MARKER);
    private static final Map<String, Holder<Attribute>> ATTRIBUTE_CACHE = new HashMap<>();
    private static Method staffAttributeMethod;

    private IronCompat() {
    }

    public static boolean isModern() {
        return MODERN;
    }

    /**
     * True when the installed Iron's Spells is 4.0 or newer.  4.0 is the first
     * release with the Skillcasting container package and the moved
     * {@code registries} package, which are also the runtime API markers used
     * by {@link #isModern()}.
     */
    public static boolean isVersion4OrNewer() {
        return MODERN;
    }

    /** Human-readable label used in startup logs and validation output. */
    public static String versionLabel() {
        return MODERN ? "4.x (Skillcasting containers)" : "3.x (legacy spell containers)";
    }

    private static boolean classExists(String name) {
        try {
            Class.forName(name, false, IronCompat.class.getClassLoader());
            return true;
        } catch (ClassNotFoundException | LinkageError ignored) {
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    private static Holder<Attribute> loadAttribute(String name) {
        if (MODERN) {
            Object moved = staticField(SKILLCASTING_ATTRIBUTES, name);
            if (moved != null) {
                return (Holder<Attribute>) moved;
            }
        }
        Object holder = staticField(MODERN ? MODERN_ATTRIBUTES : LEGACY_ATTRIBUTES, name);
        if (holder == null && MODERN) {
            holder = staticField(SKILLCASTING_ATTRIBUTES, name);
        }
        if (!(holder instanceof Holder<?>)) {
            throw new IllegalStateException("Iron's Spells attribute '" + name
                    + "' is missing in the installed Iron's Spells version ("
                    + (MODERN ? "4.x" : "3.x") + ").");
        }
        return (Holder<Attribute>) holder;
    }

    @Nullable
    private static Object staticField(String className, String fieldName) {
        try {
            Field field = Class.forName(className).getField(fieldName);
            return field.get(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            return null;
        }
    }

    /** Resolved once; the returned holder is the same DeferredHolder both APIs use. */
    public static Holder<Attribute> attribute(String name) {
        synchronized (ATTRIBUTE_CACHE) {
            return ATTRIBUTE_CACHE.computeIfAbsent(name, IronCompat::loadAttribute);
        }
    }

    /**
     * {@code ExtendedSwordItem.createAttributes(StaffTier)}.  The class moved
     * from {@code api.item.weapons} to {@code item} in 4.0 but the static method
     * and its {@code IronsWeaponTier} parameter are unchanged.
     */
    public static ItemAttributeModifiers staffAttributes(
            io.redspace.ironsspellbooks.item.weapons.StaffTier tier) {
        try {
            if (staffAttributeMethod == null) {
                String className = MODERN
                        ? "io.redspace.ironsspellbooks.item.ExtendedSwordItem"
                        : "io.redspace.ironsspellbooks.api.item.weapons.ExtendedSwordItem";
                Class<?> type = Class.forName(className);
                for (Method method : type.getMethods()) {
                    if (method.getName().equals("createAttributes")
                            && method.getParameterCount() == 1) {
                        staffAttributeMethod = method;
                        break;
                    }
                }
                if (staffAttributeMethod == null) {
                    throw new IllegalStateException("No createAttributes method on " + className);
                }
            }
            return (ItemAttributeModifiers) staffAttributeMethod.invoke(null, tier);
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot build Iron's staff attributes", e);
        }
    }

    /**
     * Puts the item's preset spell container into its Item.Properties on both
     * versions: 4.x uses the {@code IMBUED_SPELL_CONTAINER} component and 3.x
     * uses the legacy {@code SPELL_CONTAINER} component.  Installing it on the
     * prototype (rather than only on the first tick) means a crown has its spell
     * slot as soon as the stack exists, so Iron's spell-wheel selection cache
     * sees it on the first equip.
     */
    public static Item.Properties withImbuedSpellContainer(Item.Properties properties, int slots) {
        if (MODERN) {
            return ModernBridge.withImbuedSpellContainer(properties, slots);
        }
        try {
            Object holder = Class.forName(
                            "io.redspace.ironsspellbooks.registries.ComponentRegistry")
                    .getField("SPELL_CONTAINER")
                    .get(null);
            Object componentType = ((Supplier<?>) holder).get();
            Object container = LegacyContainers.CREATE.invoke(null, slots, true, true);
            Item.Properties.class
                    .getMethod("component", DataComponentType.class, Object.class)
                    .invoke(properties, componentType, container);
            return properties;
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException(
                    "Cannot install the 3.x spell container on the item prototype", e);
        }
    }

    /**
     * Safety net for 3.x stacks that do not have the prototype component (for
     * example a stack produced before this version was installed).  The item
     * prototype normally supplies the container already; 4.x is a no-op here.
     */
    public static void ensureImbuedSpellContainer(ItemStack stack, int slots) {
        if (MODERN) {
            return;
        }
        try {
            if (!(Boolean) LegacyContainers.IS_CONTAINER.invoke(null, stack)) {
                Object container = LegacyContainers.CREATE.invoke(null, slots, true, true);
                LegacyContainers.SET.invoke(null, stack, container);
            }
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot initialize the 3.x crown spell container", e);
        }
    }

    /** Rarity ordinal of the scroll's first spell, or -1. */
    public static int scrollTier(ItemStack stack) {
        if (MODERN) {
            return ModernBridge.scrollTier(stack);
        }
        try {
            Object container = LegacyContainers.GET.invoke(null, stack);
            if (container == null) {
                return -1;
            }
            Object first = LegacyContainers.GET_SPELL_AT.invoke(container, 0);
            if (first == null) {
                return -1;
            }
            int level = (Integer) LegacyContainers.SPELL_DATA_GET_LEVEL.invoke(first);
            if (level <= 0) {
                return -1;
            }
            Object spell = LegacyContainers.SPELL_DATA_GET_SPELL.invoke(first);
            Object none = LegacyContainers.REGISTRY_NONE.invoke(null);
            if (spell == none) {
                return -1;
            }
            Object rarity = LegacyContainers.SPELL_DATA_GET_RARITY.invoke(first);
            return ((Enum<?>) rarity).ordinal();
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot read a 3.x scroll's spell container", e);
        }
    }

    /**
     * Spell id of a spell damage source, or null for any other damage.
     * 3.x: damage.SpellDamageSource; 4.x: spells.SpellDamageSource.
     */
    @Nullable
    public static ResourceLocation spellDamageSpellId(DamageSource source) {
        if (MODERN) {
            return ModernBridge.spellDamageSpellId(source);
        }
        try {
            if (!LegacyDamage.SOURCE.isInstance(source)) {
                return null;
            }
            Object spell = LegacyDamage.SPELL_METHOD.invoke(source);
            return spell == null
                    ? null
                    : (ResourceLocation) LegacyDamage.SPELL_RESOURCE.invoke(spell);
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot inspect a 3.x spell damage source", e);
        }
    }

    /** Moves every inscribed spell from a spellbook into a newly created one. */
    public static void carryOverSpells(ItemStack source, ItemStack target, int slots) {
        if (MODERN) {
            ModernBridge.carryOverSpells(source, target, slots);
            return;
        }
        try {
            if (!(Boolean) LegacyContainers.IS_CONTAINER.invoke(null, source)) {
                return;
            }
            Object sourceContainer = LegacyContainers.GET.invoke(null, source);
            if (sourceContainer == null) {
                return;
            }
            List<?> active =
                    (List<?>) LegacyContainers.GET_ACTIVE_SPELLS.invoke(sourceContainer);
            if (active.isEmpty()) {
                return;
            }
            Object created = LegacyContainers.CREATE.invoke(null, slots, true, true);
            Object mutable = LegacyContainers.MUTABLE_COPY.invoke(created);
            for (Object slot : active) {
                Object spell = LegacyContainers.SLOT_GET_SPELL.invoke(slot);
                int level = (Integer) LegacyContainers.SLOT_GET_LEVEL.invoke(slot);
                if (spell != null) {
                    LegacyContainers.MUTABLE_ADD_SPELL.invoke(mutable, spell, level, true);
                }
            }
            Object immutable = LegacyContainers.TO_IMMUTABLE.invoke(mutable);
            LegacyContainers.SET.invoke(null, target, immutable);
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot copy spells from a 3.x spellbook", e);
        }
    }

    /** Iron's own "+1 level to [spell]" tooltip line for the affinity HUD. */
    public static List<Component> affinityTooltip(ResourceLocation spellId, int bonus) {
        if (MODERN) {
            return ModernBridge.affinityTooltip(spellId, bonus);
        }
        try {
            Object spell = LegacyAffinity.GET_SPELL.invoke(null, spellId);
            if (spell == null) {
                return List.of();
            }
            Object data = LegacyAffinity.CREATE.newInstance(Map.of(spellId, bonus));
            List<?> lines = (List<?>) LegacyAffinity.DESCRIPTION.invoke(data);
            return lines.stream().map(Component.class::cast).toList();
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot build a 3.x affinity tooltip", e);
        }
    }

    /**
     * Registers the spell-level hook for the installed Iron's version:
     * {@code ModifySpellLevelEvent} on 3.x, {@code BuildCastContextEvent.Level}
     * on 4.x.  The 3.x listener is registered with an explicit event class and a
     * reflective consumer, so no 3.x event type enters our constant pool.
     */
    public static void registerLevelListener(IEventBus bus) {
        if (MODERN) {
            ModernBridge.registerLevelListener(bus);
            return;
        }
        registerLegacyListener(bus, LegacyLevel.EVENT, IronCompat::onLegacyModifySpellLevel);
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static void registerLegacyListener(
            IEventBus bus, Class<?> eventClass, Consumer<Object> consumer) {
        bus.addListener(EventPriority.NORMAL, false, (Class) eventClass, (Consumer) consumer);
    }

    private static void onLegacyModifySpellLevel(Object event) {
        try {
            Object casterValue = LegacyLevel.GET_ENTITY.invoke(event);
            if (!(casterValue instanceof LivingEntity caster)) {
                return;
            }
            Object spell = LegacyLevel.GET_SPELL.invoke(event);
            ResourceLocation spellId =
                    (ResourceLocation) LegacyLevel.SPELL_RESOURCE.invoke(spell);
            if (!DIVINE_SMITE_ID.equals(spellId)) {
                return;
            }
            if (!caster.getMainHandItem().is(ModItems.HOLY_CROSS.get())) {
                return;
            }
            LegacyLevel.ADD_LEVELS.invoke(
                    event, HolyCrossStaff.DIVINE_SMITE_LEVEL_BONUS);
        } catch (ReflectiveOperationException | LinkageError e) {
            throw new IllegalStateException("Cannot modify a 3.x spell level", e);
        }
    }

    /** 3.x-only spell container classes, resolved on first legacy call. */
    private static final class LegacyContainers {
        private static final String SPELLS = "io.redspace.ironsspellbooks.api.spells.";
        static final Class<?> CONTAINER = load(SPELLS + "ISpellContainer");
        static final Class<?> MUTABLE = load(SPELLS + "ISpellContainerMutable");
        static final Class<?> SPELL_DATA = load(SPELLS + "SpellData");
        static final Class<?> SPELL = load(SPELLS + "AbstractSpell");
        static final Class<?> SLOT = load(SPELLS + "SpellSlot");
        static final Method IS_CONTAINER =
                method(CONTAINER, "isSpellContainer", ItemStack.class);
        static final Method GET = method(CONTAINER, "get", ItemStack.class);
        static final Method CREATE = method(
                CONTAINER, "create", int.class, boolean.class, boolean.class);
        static final Method SET = method(CONTAINER, "set", ItemStack.class, CONTAINER);
        static final Method MUTABLE_COPY = method(CONTAINER, "mutableCopy");
        static final Method GET_ACTIVE_SPELLS = method(CONTAINER, "getActiveSpells");
        static final Method GET_SPELL_AT = method(CONTAINER, "getSpellAtIndex", int.class);
        static final Method SPELL_DATA_GET_LEVEL = method(SPELL_DATA, "getLevel");
        static final Method SPELL_DATA_GET_RARITY = method(SPELL_DATA, "getRarity");
        static final Method SPELL_DATA_GET_SPELL = method(SPELL_DATA, "getSpell");
        static final Method MUTABLE_ADD_SPELL =
                method(MUTABLE, "addSpell", SPELL, int.class, boolean.class);
        static final Method TO_IMMUTABLE = method(MUTABLE, "toImmutable");
        static final Method SLOT_GET_SPELL = method(SLOT, "getSpell");
        static final Method SLOT_GET_LEVEL = method(SLOT, "getLevel");
        static final Method REGISTRY_NONE = method(
                load("io.redspace.ironsspellbooks.api.registry.SpellRegistry"), "none");
    }

    /** 3.x-only damage source classes. */
    private static final class LegacyDamage {
        static final Class<?> SOURCE =
                load("io.redspace.ironsspellbooks.damage.SpellDamageSource");
        static final Class<?> SPELL =
                load("io.redspace.ironsspellbooks.api.spells.AbstractSpell");
        static final Method SPELL_METHOD = method(SOURCE, "spell");
        // Kept separately named to make the two reflective steps obvious.
        static final Method SPELL_RESOURCE = method(SPELL, "getSpellResource");
    }

    /** 3.x-only affinity tooltip classes. */
    private static final class LegacyAffinity {
        static final Class<?> REGISTRY =
                load("io.redspace.ironsspellbooks.api.registry.SpellRegistry");
        static final Method GET_SPELL = method(REGISTRY, "getSpell", ResourceLocation.class);
        static final Class<?> DATA =
                load("io.redspace.ironsspellbooks.api.item.curios.AffinityData");
        static final Constructor<?> CREATE = constructor(DATA, Map.class);
        static final Method DESCRIPTION = method(DATA, "getDescriptionComponent");
    }

    /** 3.x-only ModifySpellLevelEvent accessors. */
    private static final class LegacyLevel {
        static final Class<?> EVENT = load(
                "io.redspace.ironsspellbooks.api.events.ModifySpellLevelEvent");
        static final Class<?> SPELL =
                load("io.redspace.ironsspellbooks.api.spells.AbstractSpell");
        static final Method GET_ENTITY = method(EVENT, "getEntity");
        static final Method GET_SPELL = method(EVENT, "getSpell");
        static final Method SPELL_RESOURCE = method(SPELL, "getSpellResource");
        static final Method ADD_LEVELS = method(EVENT, "addLevels", int.class);
    }

    private static Class<?> load(String name) {
        try {
            return Class.forName(name);
        } catch (ClassNotFoundException | LinkageError e) {
            throw new IllegalStateException("Iron's Spells 3.x class not found: " + name, e);
        }
    }

    private static Method method(Class<?> owner, String name, Class<?>... parameters) {
        try {
            return owner.getMethod(name, parameters);
        } catch (NoSuchMethodException e) {
            throw new IllegalStateException(
                    "Iron's Spells 3.x method not found: " + owner.getName() + "#" + name, e);
        }
    }

    private static Constructor<?> constructor(Class<?> owner, Class<?>... parameters) {
        try {
            return owner.getConstructor(parameters);
        } catch (NoSuchMethodException e) {
            throw new IllegalStateException(
                    "Iron's Spells 3.x constructor not found: " + owner.getName(), e);
        }
    }
}
