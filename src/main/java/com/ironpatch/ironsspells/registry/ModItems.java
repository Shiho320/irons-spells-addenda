package com.ironpatch.ironsspells.registry;

import com.ironpatch.ironsspells.IronsSpellsAddenda;
import com.ironpatch.ironsspells.item.CopperTome;
import com.ironpatch.ironsspells.item.DeepseekStaff;
import com.ironpatch.ironsspells.item.EnderScepter;
import com.ironpatch.ironsspells.item.EvokerCrownItem;
import com.ironpatch.ironsspells.item.EvocationStaff;
import com.ironpatch.ironsspells.item.FallenAngelCrownItem;
import com.ironpatch.ironsspells.item.GeminiStaff;
import com.ironpatch.ironsspells.item.GleamingGoldCrownItem;
import com.ironpatch.ironsspells.item.GptStaff;
import com.ironpatch.ironsspells.item.HolyCrossStaff;
import com.ironpatch.ironsspells.item.HighSealItem;
import com.ironpatch.ironsspells.item.HolyGoldCrownItem;
import com.ironpatch.ironsspells.item.NamelessGrimoire;
import com.ironpatch.ironsspells.item.SakuraWreathStaff;
import com.ironpatch.ironsspells.item.SchoolCrownItem;
import com.ironpatch.ironsspells.item.ThunderCrownItem;
import com.ironpatch.ironsspells.item.ThunderSpellBook;
import com.ironpatch.ironsspells.item.VoidEchoItem;
import com.ironpatch.ironsspells.item.WatcherCrownItem;
import com.ironpatch.ironsspells.item.WeaveStaffBlankItem;
import com.ironpatch.ironsspells.item.WreathItem;
import com.ironpatch.ironsspells.item.WreathStaff;
import com.ironpatch.ironsspells.compat.CompatAttributes;
import com.ironpatch.ironsspells.compat.IronCompat;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Item registry for Iron's Spells: Addenda. */
public final class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(IronsSpellsAddenda.MOD_ID);

    /** The unpowered tome crafted from copper, arcane cloth and an ironbound tome. */
    public static final DeferredItem<Item> COPPER_TOME = ITEMS.registerItem(
            "copper_tome",
            CopperTome::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.UNCOMMON)
                    .fireResistant());

    /** The awakened lightning tome (formerly called "Thunder Spellbook"). */
    public static final DeferredItem<Item> THUNDER_SPELL_BOOK = ITEMS.registerItem(
            "thunder_spell_book",
            ThunderSpellBook::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.UNCOMMON)
                    .fireResistant());

    /**
     * The Holy Cross staff. Its main-hand attributes are generated from
     * {@link HolyCrossStaff#TIER} exactly the way Iron's Spells builds its own
     * staves, so the school bonuses and the 12 / 0.8 combat stats all live in
     * the item's attribute-modifier component.
     */
    public static final DeferredItem<Item> HOLY_CROSS = ITEMS.registerItem(
            "holy_cross",
            HolyCrossStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(HolyCrossStaff.TIER)));

    /**
     * The Wreath Staff: the nature-school staff.  Its main-hand attributes are
     * generated from {@link WreathStaff#TIER} exactly the way Iron's Spells
     * builds its own staves, so +15% nature spell power, +5% spell power,
     * +20% mana regeneration and the 5 / 1.0 combat stats all live in the
     * item's attribute-modifier component.
     */
    public static final DeferredItem<Item> WREATH_STAFF = ITEMS.registerItem(
            "wreath_staff",
            WreathStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(WreathStaff.TIER)));

    /**
     * The Sakura Staff: a cosmetic skin of the Wreath Staff.  It reuses
     * {@link WreathStaff#TIER}, so the main-hand bonuses are identical and only
     * the model/textures differ; a smithing table converts the two staves.
     */
    public static final DeferredItem<Item> SAKURA_WREATH_STAFF = ITEMS.registerItem(
            "sakura_wreath_staff",
            SakuraWreathStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(WreathStaff.TIER)));

    /**
     * The Ender Scepter: the ender-school staff.  Its main-hand attributes are
     * generated from {@link EnderScepter#TIER} exactly the way Iron's Spells
     * builds its own staves, so +15% ender spell power, +5% spell power,
     * +10% spell resistance, +10% cast time reduction and the 8 / 1.5 combat
     * stats all live in the item's attribute-modifier component.
     */
    public static final DeferredItem<Item> ENDER_SCEPTER = ITEMS.registerItem(
            "ender_scepter",
            EnderScepter::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.EPIC)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(EnderScepter.TIER)));

    /**
     * The Nameless Grimoire: a material book written in a script the player
     * cannot read.  It is deliberately not a spell book, not equipment and does
     * not use a spell container; right-clicking it only shows the "unreadable"
     * message.  It is the crafting core of the Evoker Spell Book and the
     * Grimoire Staff, and a placeable lectern/bookshelf book.
     */
    public static final DeferredItem<Item> NAMELESS_GRIMOIRE = ITEMS.registerItem(
            "nameless_grimoire",
            NamelessGrimoire::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.UNCOMMON));

    /**
     * The Grimoire Staff: the evocation-school staff built around the Nameless
     * Grimoire.  Its main-hand attributes are generated from
     * {@link EvocationStaff#TIER}: +15% evocation spell power, +5% spell power,
     * +10% cooldown reduction and the 5 / 1.0 combat stats.
     */
    public static final DeferredItem<Item> EVOCATION_STAFF = ITEMS.registerItem(
            "evocation_staff",
            EvocationStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(EvocationStaff.TIER)));

    /** Crafting material: gold infused with arcane essence and a divine pearl. */
    public static final DeferredItem<Item> HOLY_GOLD_INGOT = ITEMS.registerItem(
            "holy_gold_ingot",
            Item::new,
            new Item.Properties()
                    .stacksTo(64)
                    .rarity(Rarity.UNCOMMON));

    /**
     * Crafting material: an iron ingot tempered with arcane essence and Crimson
     * Essence.  Used to forge the Fallen Angel Crown, and planned for the Fallen
     * Angel Cross as well.
     */
    public static final DeferredItem<Item> CRIMSON_METAL_INGOT = ITEMS.registerItem(
            "crimson_metal_ingot",
            Item::new,
            new Item.Properties()
                    .stacksTo(64)
                    .rarity(Rarity.UNCOMMON));

    /** Crafting material: the golden cross head that crowns the Holy Cross. */
    public static final DeferredItem<Item> GOLDEN_CROSS = ITEMS.registerItem(
            "golden_cross",
            Item::new,
            new Item.Properties()
                    .stacksTo(64)
                    .rarity(Rarity.UNCOMMON));

    /**
     * The High Seal: the Calamity Chancellor's medal for the strongest evokers.
     * It is a 100% player-kill drop from the Archevoker and a material for the
     * planned Evoker Spell Book recipe and the future crown line.
     */
    public static final DeferredItem<Item> HIGH_SEAL = ITEMS.registerItem(
            "high_seal",
            HighSealItem::new,
            new Item.Properties()
                    .stacksTo(64)
                    .rarity(Rarity.RARE)
                    .fireResistant());

    /**
     * Void Echo: an amethyst shard that fell into the void and floated back as
     * a weightless echo.  A future Watcher Crown material; not equipment.
     */
    public static final DeferredItem<Item> VOID_ECHO = ITEMS.registerItem(
            "void_echo",
            VoidEchoItem::new,
            new Item.Properties()
                    .stacksTo(64)
                    .rarity(Rarity.RARE)
                    .fireResistant());

    /**
     * The Gleaming Gold Crown: the Tarnished Crown with its negative effect
     * removed, worn as a Curios head item with one spell slot.  It is the
     * planned base for the eight school crowns.
     */
    public static final DeferredItem<GleamingGoldCrownItem> GLEAMING_GOLD_CROWN =
            ITEMS.register(
                    "gleaming_gold_crown",
                    () -> new GleamingGoldCrownItem(crownProperties()));

    /** Ember Crown: +10% fire spell power and immunity to fire damage. */
    public static final DeferredItem<SchoolCrownItem> EMBER_CROWN = ITEMS.register(
            "ember_crown",
            () -> new SchoolCrownItem(
                    CompatAttributes.FIRE_SPELL_POWER,
                    SchoolCrownItem.Ward.FIRE,
                    "tooltip.irons_spells_addenda.ember_crown.effect",
                    crownProperties()));

    /** Frost Crown: +10% ice spell power and immunity to freezing damage. */
    public static final DeferredItem<SchoolCrownItem> FROST_CROWN = ITEMS.register(
            "frost_crown",
            () -> new SchoolCrownItem(
                    CompatAttributes.ICE_SPELL_POWER,
                    SchoolCrownItem.Ward.FROST,
                    "tooltip.irons_spells_addenda.frost_crown.effect",
                    crownProperties()));

    /** Sylvan Crown: +10% nature spell power and immunity to poison damage. */
    public static final DeferredItem<SchoolCrownItem> SYLVAN_CROWN = ITEMS.register(
            "sylvan_crown",
            () -> new SchoolCrownItem(
                    CompatAttributes.NATURE_SPELL_POWER,
                    SchoolCrownItem.Ward.POISON,
                    "tooltip.irons_spells_addenda.sylvan_crown.effect",
                    crownProperties()));

    /** Thunder Crown: +10% lightning spell power and movement/attack speed bonuses that rise in thunderstorms. */
    public static final DeferredItem<ThunderCrownItem> THUNDER_CROWN = ITEMS.register(
            "thunder_crown",
            () -> new ThunderCrownItem(
                    CompatAttributes.LIGHTNING_SPELL_POWER,
                    "tooltip.irons_spells_addenda.thunder_crown.effect",
                    crownProperties()));

    /** Holy Gold Crown: +10% holy spell power and villager reputation while worn. */
    public static final DeferredItem<HolyGoldCrownItem> HOLY_GOLD_CROWN = ITEMS.register(
            "holy_gold_crown",
            () -> new HolyGoldCrownItem(
                    CompatAttributes.HOLY_SPELL_POWER,
                    "tooltip.irons_spells_addenda.holy_gold_crown.effect",
                    crownProperties()));

    /** Evoker Crown: +10% evocation spell power and +1 Fortune / Looting while worn. */
    public static final DeferredItem<EvokerCrownItem> EVOKER_CROWN = ITEMS.register(
            "evoker_crown",
            () -> new EvokerCrownItem(
                    CompatAttributes.EVOCATION_SPELL_POWER,
                    "tooltip.irons_spells_addenda.evoker_crown.effect",
                    crownProperties()));

    /** Watcher Crown: +10% ender spell power; rescues the wearer from the void and denies Levitation. */
    public static final DeferredItem<WatcherCrownItem> WATCHER_CROWN = ITEMS.register(
            "watcher_crown",
            () -> new WatcherCrownItem(
                    CompatAttributes.ENDER_SPELL_POWER,
                    "tooltip.irons_spells_addenda.watcher_crown.effect",
                    crownProperties()));

    /** Fallen Angel Crown: +10% blood spell power and 15% lifesteal. */
    public static final DeferredItem<FallenAngelCrownItem> FALLEN_ANGEL_CROWN = ITEMS.register(
            "fallen_angel_crown",
            () -> new FallenAngelCrownItem(
                    CompatAttributes.BLOOD_SPELL_POWER,
                    "tooltip.irons_spells_addenda.fallen_angel_crown.effect",
                    crownProperties()));

    /** Cosmetic wreath: wearable in the helmet slot or Curios' head slot. */
    public static final DeferredItem<WreathItem> WREATH = ITEMS.registerItem(
            "wreath",
            properties -> new WreathItem(false, properties),
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.UNCOMMON));

    /** Magic wreath: +5% nature spell power and +5% healing received. */
    public static final DeferredItem<WreathItem> MAGIC_WREATH = ITEMS.registerItem(
            "magic_wreath",
            properties -> new WreathItem(true, properties),
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE));

    public static final DeferredItem<Item> WEAVE_STAFF_BLANK = ITEMS.registerItem(
            "weave_staff_blank",
            WeaveStaffBlankItem::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.UNCOMMON));

    public static final DeferredItem<Item> DEEPSEEK_STAFF = ITEMS.registerItem(
            "deepseek_staff",
            DeepseekStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(DeepseekStaff.TIER)));

    public static final DeferredItem<Item> GPT_STAFF = ITEMS.registerItem(
            "gpt_staff",
            GptStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(GptStaff.TIER)));

    public static final DeferredItem<Item> GEMINI_STAFF = ITEMS.registerItem(
            "gemini_staff",
            GeminiStaff::new,
            new Item.Properties()
                    .stacksTo(1)
                    .rarity(Rarity.RARE)
                    .fireResistant()
                    .attributes(IronCompat.staffAttributes(GeminiStaff.TIER)));

    private ModItems() {
    }

    /**
     * All nine crowns share the Tarnished Crown's single spell slot.
     * Both Iron's 4.x's imbued component and 3.x's legacy spell-container
     * component are installed on the item prototype here.
     */
    private static Item.Properties crownProperties() {
        return IronCompat.withImbuedSpellContainer(
                new Item.Properties().stacksTo(1).rarity(Rarity.RARE),
                GleamingGoldCrownItem.SPELL_SLOTS);
    }

    public static void register(IEventBus modEventBus) {
        ITEMS.register(modEventBus);
    }
}
