package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.compat.IronCompat;
import com.ironpatch.ironsspells.item.ThunderSpellBook;
import com.ironpatch.ironsspells.registry.ModItems;
import io.redspace.ironsspellbooks.registries.ItemRegistry;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;
import net.minecraft.core.Holder;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.Event;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayerFactory;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import top.theillusivec4.curios.api.SlotContext;

/**
 * Cross-version behavioural checks for Iron's Spells 3.16.5 and 4.0.1.
 *
 * <p>This class is compiled only into the throwaway dev-server check source set.
 * It deliberately does not import any version-specific Iron's class: the few
 * version-specific calls it needs are made reflectively, so the same file can
 * run against both installed versions.</p>
 */
@EventBusSubscriber(modid = IronsSpellsAddenda.MOD_ID)
public final class CompatMatrixCheck {
    private static final boolean MODERN = IronCompat.isModern();
    private static final Class<?> ABSTRACT_SPELL = load(MODERN
            ? "io.redspace.ironsspellbooks.spells.AbstractSpell"
            : "io.redspace.ironsspellbooks.api.spells.AbstractSpell");
    private static final Class<?> SPELL_REGISTRY = load(MODERN
            ? "io.redspace.ironsspellbooks.registries.SpellRegistry"
            : "io.redspace.ironsspellbooks.api.registry.SpellRegistry");

    private final ServerLevel world;
    private final Player player;
    private int checks;

    private CompatMatrixCheck(ServerLevel world) {
        this.world = world;
        this.player = FakePlayerFactory.getMinecraft(world);
    }

    @SubscribeEvent
    public static void run(ServerStartedEvent event) {
        MinecraftServer server = event.getServer();
        if (!Boolean.getBoolean("irons_spells_addenda.compatCheck")) {
            return;
        }
        try {
            String expected = System.getProperty(
                    "irons_spells_addenda.compatExpected", MODERN ? "modern" : "legacy");
            if (!expected.equals(MODERN ? "modern" : "legacy")) {
                throw new AssertionError("Expected " + expected + " but detected " + IronCompat.versionLabel());
            }
            CompatMatrixCheck test = new CompatMatrixCheck(server.overworld());
            test.crownContainers();
            test.staffAttributes();
            test.thunderTomeAttributes();
            test.inkTiers();
            test.scrollTier();
            test.spellbookCarryOver();
            test.affinityTooltip();
            test.spellDamage();
            test.spellLevelEvent();
            IronsSpellsAddenda.LOGGER.info(
                    "COMPAT PASS: {} checks ({})", test.checks, IronCompat.versionLabel());
        } catch (Throwable error) {
            IronsSpellsAddenda.LOGGER.error("COMPAT FAIL", error);
            throw new AssertionError("Iron's compatibility matrix failed", error);
        } finally {
            server.halt(false);
        }
    }

    private void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
        checks++;
    }

    private void crownContainers() throws ReflectiveOperationException {
        List<Item> crowns = List.of(
                ModItems.GLEAMING_GOLD_CROWN.get(),
                ModItems.EMBER_CROWN.get(),
                ModItems.FROST_CROWN.get(),
                ModItems.SYLVAN_CROWN.get(),
                ModItems.THUNDER_CROWN.get(),
                ModItems.HOLY_GOLD_CROWN.get(),
                ModItems.EVOKER_CROWN.get(),
                ModItems.WATCHER_CROWN.get(),
                ModItems.FALLEN_ANGEL_CROWN.get());
        for (Item item : crowns) {
            ItemStack stack = new ItemStack(item);
            String name = BuiltInRegistries.ITEM.getKey(item).toString();
            boolean before = hasCrownContainer(stack);
            check(before, name + ": container is present on the item prototype");
            // Exercise the same hook a server inventory/Curios tick uses.
            item.inventoryTick(stack, world, null, 0, false);
            check(hasCrownContainer(stack), name + ": one-slot spell container after tick");
            Object container = crownContainer(stack);
            check(container != null, name + ": container readable");
            check(intCall(container, MODERN ? "getMaxSkillCount" : "getMaxSpellCount") == 1,
                    name + ": exactly one spell slot");
            check(booleanCall(container, "mustEquip"), name + ": container is equip-gated");
            check(booleanCall(container, MODERN ? "isSkillWheel" : "isSpellWheel"),
                    name + ": container is on the spell wheel");
        }
    }

    private static boolean hasCrownContainer(ItemStack stack) throws ReflectiveOperationException {
        if (MODERN) {
            Class<?> type = load("io.redspace.ironsspellbooks.item.spell_containers.ImbuedContainer");
            return (Boolean) type.getMethod("has", ItemStack.class).invoke(null, stack);
        }
        Class<?> type = load("io.redspace.ironsspellbooks.api.spells.ISpellContainer");
        return (Boolean) type.getMethod("isSpellContainer", ItemStack.class).invoke(null, stack);
    }

    private static Object crownContainer(ItemStack stack) throws ReflectiveOperationException {
        if (MODERN) {
            Class<?> type = load("io.redspace.ironsspellbooks.item.spell_containers.ImbuedContainer");
            return type.getMethod("get", ItemStack.class).invoke(null, stack);
        }
        Class<?> type = load("io.redspace.ironsspellbooks.api.spells.ISpellContainer");
        return type.getMethod("get", ItemStack.class).invoke(null, stack);
    }

    private static int intCall(Object target, String method) throws ReflectiveOperationException {
        return (Integer) target.getClass().getMethod(method).invoke(target);
    }

    private static boolean booleanCall(Object target, String method) throws ReflectiveOperationException {
        return (Boolean) target.getClass().getMethod(method).invoke(target);
    }

    private void staffAttributes() {
        checkStaff(ModItems.HOLY_CROSS.get(), Map.of(
                attrId("holy_spell_power"), 0.15D,
                attrId("spell_power"), 0.05D,
                attrId("cast_time_reduction"), 0.10D));
        checkStaff(ModItems.WREATH_STAFF.get(), Map.of(
                attrId("nature_spell_power"), 0.15D,
                attrId("spell_power"), 0.05D,
                attrId("mana_regen"), 0.20D));
        checkStaff(ModItems.SAKURA_WREATH_STAFF.get(), Map.of(
                attrId("nature_spell_power"), 0.15D,
                attrId("spell_power"), 0.05D,
                attrId("mana_regen"), 0.20D));
        checkStaff(ModItems.ENDER_SCEPTER.get(), Map.of(
                attrId("ender_spell_power"), 0.15D,
                attrId("spell_power"), 0.05D,
                attrId("spell_resist"), 0.10D,
                attrId("cast_time_reduction"), 0.10D));
        checkStaff(ModItems.EVOCATION_STAFF.get(), Map.of(
                attrId("evocation_spell_power"), 0.15D,
                attrId("spell_power"), 0.05D,
                attrId("cooldown_reduction"), 0.10D));
        checkStaff(ModItems.DEEPSEEK_STAFF.get(), Map.of(
                attrId("max_mana"), 100.0D,
                attrId("mana_regen"), 0.25D,
                attrId("spell_power"), 0.05D));
        checkStaff(ModItems.GPT_STAFF.get(), Map.of(
                attrId("cast_time_reduction"), 0.15D,
                attrId("cooldown_reduction"), 0.05D));
        checkStaff(ModItems.GEMINI_STAFF.get(), Map.of(
                attrId("spell_power"), 0.10D,
                attrId("spell_resist"), 0.10D,
                "minecraft:generic.movement_speed", 0.10D));
    }

    private void checkStaff(Item item, Map<String, Double> expected) {
        String name = BuiltInRegistries.ITEM.getKey(item).toString();
        ItemAttributeModifiers component =
                new ItemStack(item).get(DataComponents.ATTRIBUTE_MODIFIERS);
        check(component != null, name + ": attribute modifiers component");
        Map<String, Double> actual = new HashMap<>();
        for (ItemAttributeModifiers.Entry entry : component.modifiers()) {
            ResourceLocation id =
                    BuiltInRegistries.ATTRIBUTE.getKey(entry.attribute().value());
            if (id != null) {
                actual.put(id.toString(), entry.modifier().amount());
            }
        }
        check(actual.containsKey("minecraft:generic.attack_damage")
                        && actual.containsKey("minecraft:generic.attack_speed"),
                name + ": sword base attributes, actual=" + actual.keySet());
        for (Map.Entry<String, Double> entry : expected.entrySet()) {
            Double value = actual.get(entry.getKey());
            check(value != null && Math.abs(value - entry.getValue()) < 1.0E-6D,
                    name + ": " + entry.getKey() + " = " + entry.getValue() + " (got " + value + ")");
        }
    }

    private static String attrId(String name) {
        boolean moved = name.equals("cast_time_reduction") || name.equals("cooldown_reduction");
        return (MODERN && moved ? "skillcasting:" : "irons_spellbooks:") + name;
    }

    private void thunderTomeAttributes() {
        ItemStack stack = new ItemStack(ModItems.THUNDER_SPELL_BOOK.get());
        SlotContext slot = new SlotContext("spellbook", player, 0, false, true);
        var modifiers = ((ThunderSpellBook) stack.getItem()).getAttributeModifiers(
                slot, IronsSpellsAddenda.id("compat_check_thunder_tome"), stack);
        Map<String, AttributeModifier> actual = new HashMap<>();
        for (var entry : modifiers.entries()) {
            ResourceLocation id =
                    BuiltInRegistries.ATTRIBUTE.getKey(entry.getKey().value());
            if (id != null) {
                actual.put(id.toString(), entry.getValue());
            }
        }
        check(actual.size() == 2,
                "Thunder Tome has exactly two spellbook attributes, actual=" + actual.keySet());
        AttributeModifier mana = actual.get("irons_spellbooks:max_mana");
        check(mana != null && Math.abs(mana.amount() - 200.0D) < 1.0E-6D
                        && mana.operation() == AttributeModifier.Operation.ADD_VALUE,
                "Thunder Tome keeps +200 Max Mana");
        if (MODERN) {
            AttributeModifier speed = actual.get("irons_spellbooks:spell_projectile_speed");
            check(speed != null && Math.abs(speed.amount() - 0.25D) < 1.0E-6D
                            && speed.operation() == AttributeModifier.Operation.ADD_MULTIPLIED_BASE,
                    "4.x Thunder Tome grants +25% Spell Projectile Speed");
            check(!actual.containsKey("irons_spellbooks:lightning_spell_power"),
                    "4.x Thunder Tome removes the Lightning Spell Power bonus");
        } else {
            AttributeModifier power = actual.get("irons_spellbooks:lightning_spell_power");
            check(power != null && Math.abs(power.amount() - 0.10D) < 1.0E-6D
                            && power.operation() == AttributeModifier.Operation.ADD_MULTIPLIED_BASE,
                    "3.x Thunder Tome keeps +10% Lightning Spell Power");
            check(!actual.containsKey("irons_spellbooks:spell_projectile_speed"),
                    "3.x Thunder Tome has no Spell Projectile Speed bonus");
        }
    }

    private void inkTiers() {
        Set<Item> bottles = new HashSet<>();
        Set<Fluid> fluids = new HashSet<>();
        for (int tier = 0; tier < 5; tier++) {
            Item bottle = com.ironpatch.ironsspells.cauldron.InkRecipes.bottle(tier);
            Fluid fluid = com.ironpatch.ironsspells.cauldron.InkRecipes.fluid(tier);
            check(bottle != null && fluid != null, "ink tier " + tier + " bottle and fluid");
            check(bottles.add(bottle) && fluids.add(fluid),
                    "ink tier " + tier + " is distinct");
            check(com.ironpatch.ironsspells.cauldron.InkRecipes.tier(new ItemStack(bottle)) == tier,
                    "ink tier " + tier + " recognised from its bottle");
        }
        double chance = com.ironpatch.ironsspells.cauldron.InkRecipes.recycleChance();
        check(chance >= 0.0D && chance <= 1.0D,
                "scroll recycle chance comes from Iron's server config");
    }

    private static Object fireboltHolder() throws ReflectiveOperationException {
        Field field = SPELL_REGISTRY.getField("FIREBOLT_SPELL");
        return field.get(null);
    }

    private static Object divineSmiteHolder() throws ReflectiveOperationException {
        Field field = SPELL_REGISTRY.getField("DIVINE_SMITE_SPELL");
        return field.get(null);
    }

    private static Object firebolt() throws ReflectiveOperationException {
        return ((Supplier<?>) fireboltHolder()).get();
    }

    private static ResourceLocation spellId(Object spell) throws ReflectiveOperationException {
        return (ResourceLocation) ABSTRACT_SPELL
                .getMethod(MODERN ? "getSkillId" : "getSpellResource")
                .invoke(spell);
    }

    private void scrollTier() throws ReflectiveOperationException {
        Object firebolt = firebolt();
        ItemStack scroll = new ItemStack(ItemRegistry.SCROLL.get());
        if (MODERN) {
            Class<?> type = load("io.redspace.ironsspellbooks.item.spell_containers.ScrollContainer");
            type.getMethod("set", ItemStack.class, ABSTRACT_SPELL, int.class)
                    .invoke(null, scroll, firebolt, 1);
        } else {
            Class<?> type = load("io.redspace.ironsspellbooks.api.spells.ISpellContainer");
            type.getMethod("createScrollContainer", ABSTRACT_SPELL, int.class, ItemStack.class)
                    .invoke(null, firebolt, 1, scroll);
        }
        int expected = ((Enum<?>) ABSTRACT_SPELL.getMethod("getRarity", int.class)
                .invoke(firebolt, 1)).ordinal();
        check(IronCompat.scrollTier(scroll) == expected,
                "scroll tier through IronCompat: " + expected);
        check(com.ironpatch.ironsspells.cauldron.InkRecipes.scrollTier(scroll) == expected,
                "scroll tier through InkRecipes: " + expected);
    }

    private void spellbookCarryOver() throws ReflectiveOperationException {
        Object firebolt = firebolt();
        ItemStack source = new ItemStack(ModItems.COPPER_TOME.get());
        ItemStack target = new ItemStack(ModItems.THUNDER_SPELL_BOOK.get());
        if (MODERN) {
            Class<?> containerType =
                    load("io.redspace.ironsspellbooks.item.spell_containers.SpellbookContainer");
            Object sourceContainer =
                    containerType.getMethod("get", ItemStack.class).invoke(null, source);
            Object mutable = sourceContainer.getClass().getMethod("mutableCopy").invoke(sourceContainer);
            Class<?> skillData = load("io.redspace.skillcasting.skill.SkillData");
            Class<?> abstractSkill = load("io.redspace.skillcasting.skill.AbstractSkill");
            Object data = skillData.getConstructor(abstractSkill, int.class, boolean.class)
                    .newInstance(firebolt, 3, false);
            Class<?> mutableType = load("io.redspace.skillcasting.container.ISkillContainerMutable");
            mutableType.getMethod("addSkill", skillData).invoke(mutable, data);
            Object immutable = mutableType.getMethod("toImmutable").invoke(mutable);
            Class<?> spellbookType = load(
                    "io.redspace.ironsspellbooks.item.spell_containers.SpellbookSkillContainer");
            containerType.getMethod("set", ItemStack.class, spellbookType)
                    .invoke(null, source, immutable);
        } else {
            Class<?> containerType =
                    load("io.redspace.ironsspellbooks.api.spells.ISpellContainer");
            Object sourceContainer =
                    containerType.getMethod("get", ItemStack.class).invoke(null, source);
            Object mutable = containerType.getMethod("mutableCopy").invoke(sourceContainer);
            Class<?> mutableType =
                    load("io.redspace.ironsspellbooks.api.spells.ISpellContainerMutable");
            mutableType.getMethod("addSpell", ABSTRACT_SPELL, int.class, boolean.class)
                    .invoke(mutable, firebolt, 3, false);
            Object immutable = mutableType.getMethod("toImmutable").invoke(mutable);
            containerType.getMethod("set", ItemStack.class, containerType)
                    .invoke(null, source, immutable);
        }

        IronCompat.carryOverSpells(source, target, 10);
        Object targetContainer;
        List<?> active;
        if (MODERN) {
            Class<?> containerType =
                    load("io.redspace.ironsspellbooks.item.spell_containers.SpellbookContainer");
            targetContainer =
                    containerType.getMethod("get", ItemStack.class).invoke(null, target);
            active = (List<?>) targetContainer.getClass().getMethod("getActiveSkills")
                    .invoke(targetContainer);
        } else {
            Class<?> containerType =
                    load("io.redspace.ironsspellbooks.api.spells.ISpellContainer");
            targetContainer =
                    containerType.getMethod("get", ItemStack.class).invoke(null, target);
            active = (List<?>) targetContainer.getClass().getMethod("getActiveSpells")
                    .invoke(targetContainer);
        }
        check(active.size() == 1, "spellbook carry-over keeps exactly one spell");
        Object slot = active.get(0);
        Object skill = slot.getClass()
                .getMethod(MODERN ? "getSkill" : "getSpell")
                .invoke(slot);
        check(skill == firebolt, "spellbook carry-over keeps the spell");
        check((Integer) slot.getClass().getMethod("getLevel").invoke(slot) == 3,
                "spellbook carry-over keeps the level");
        check((Boolean) slot.getClass().getMethod("isLocked").invoke(slot),
                "spellbook carry-over locks the copied spell as 3.x did");
    }

    private void affinityTooltip() {
        check(!IronCompat.affinityTooltip(IronCompat.DIVINE_SMITE_ID, 1).isEmpty(),
                "Divine Smite affinity tooltip");
    }

    private void spellDamage() throws ReflectiveOperationException {
        Object firebolt = firebolt();
        ResourceLocation expected = spellId(firebolt);
        Object source;
        if (MODERN) {
            Class<?> type = load("io.redspace.ironsspellbooks.spells.SpellDamageSource");
            source = type.getMethod(
                            "source", ABSTRACT_SPELL, Level.class, Entity.class, Entity.class, Vec3.class)
                    .invoke(null, firebolt, world, player, player, player.position());
        } else {
            Class<?> type = load("io.redspace.ironsspellbooks.damage.SpellDamageSource");
            source = type.getMethod("source", Entity.class, ABSTRACT_SPELL)
                    .invoke(null, player, firebolt);
        }
        check(expected.equals(IronCompat.spellDamageSpellId((DamageSource) source)),
                "spell id read from SpellDamageSource");
        check(IronCompat.spellDamageSpellId(player.damageSources().generic()) == null,
                "non-spell damage is not treated as spell damage");
    }

    private void spellLevelEvent() throws ReflectiveOperationException {
        Object divineSmite = ((Supplier<?>) divineSmiteHolder()).get();
        player.setItemInHand(
                InteractionHand.MAIN_HAND, new ItemStack(ModItems.HOLY_CROSS.get()));
        try {
            int modified;
            if (MODERN) {
                Class<?> casterRef = load("io.redspace.skillcasting.cast.CasterRef");
                Object ref = casterRef.getMethod("entity", Entity.class).invoke(null, player);
                Class<?> contextType = load("io.redspace.skillcasting.cast.CastContext");
                Object context = contextType
                        .getConstructor(Holder.class, casterRef, Level.class)
                        .newInstance(divineSmiteHolder(), ref, world);
                Class<?> eventType = load(
                        "io.redspace.skillcasting.event.BuildCastContextEvent$Level");
                Object event = eventType
                        .getConstructor(contextType, int.class)
                        .newInstance(context, 3);
                NeoForge.EVENT_BUS.post((Event) event);
                modified = (Integer) eventType.getMethod("getLevel").invoke(event);
            } else {
                Class<?> eventType = load(
                        "io.redspace.ironsspellbooks.api.events.ModifySpellLevelEvent");
                Constructor<?> constructor = eventType.getConstructor(
                        ABSTRACT_SPELL, LivingEntity.class, int.class, int.class);
                Object event = constructor.newInstance(divineSmite, player, 3, 3);
                NeoForge.EVENT_BUS.post((Event) event);
                modified = (Integer) eventType.getMethod("getLevel").invoke(event);
            }
            check(modified == 4, "Holy Cross adds one Divine Smite level");
        } finally {
            player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        }
    }

    private static Class<?> load(String name) {
        try {
            return Class.forName(name);
        } catch (ClassNotFoundException e) {
            throw new IllegalStateException("Missing Iron's Spells class: " + name, e);
        }
    }
}
