#!/usr/bin/env python3
"""Static checks for the mod's resources and (optionally) the built jar.

Run:  python tools/validate_assets.py [--jar build/libs/xxx.jar]

Checks performed:
  * every JSON file parses
  * both tomes use Iron's closed/open spellbook templates with local textures
  * the Nameless Grimoire uses a closed template, a GUI icon and its own lectern model
  * the Grimoire Staff has a BEWLR shell, two open book boards and valid mesh atlases
  * the Holy Cross uses a 32x32 staff texture and Iron's staff display transforms
  * both wreath staff skins use the entity shell, baked body and crystal mesh
    with their own textures, and keep their recipes and staff attributes
  * the 0.2.1 Holy Gold Ingot (candidate A "Faceted Holy Light" since 1.1.1) /
    Golden Cross icons, models and recipes
  * the 0.2.2 Wreath / Magic Wreath icons, 32x32 head-model textures, recipes and Curios head slot
  * the 1.1.0 crown family: gleaming gold crown plus eight school crowns, material
    palettes, 96x96 Iron-layout head textures, all nine smithing recipes (the Fallen
    Angel Crown recipe was completed in 1.1.1), client renderers, ring-style ward
    hooks, the thunder/holy/evoker/watcher/lifesteal effects and the reputation mixin
  * the 1.1.0 Void Echo material: its candidate-E icon, registry wiring,
    amethyst-shard conversion below the void, weightless rise and echo trail
  * the 1.1.1 Crimson Metal Ingot: candidate B icon/model/pixel match, shaped recipe,
    registries, language names and its use as the Fallen Angel Crown's smithing addition
  * the 1.1.1 achievement tree: default-unlocked root, the Tarnished Crown -> Gleaming
    Gold Crown -> Ember Crown chain, seven placeholder school-crown nodes, the Void Echo
    branch, icons, frames, triggers and both languages
  * the 1.2.0 Thunder Cauldron and Redstone Interface: blockstates, models, recipes,
    drops, menu and JEI translations, advancement and packaged runtime classes
  * the original mod jar contains 64x64 templates with valid texture UVs
  * every template face is covered by opaque pixels in the local 64x64 atlases
  * texture PNG sizes match the original spellbook / staff format
  * en_us / zh_cn language keys line up and cover all items + creative tab
  * the curios:spellbook tag contains both tomes and not the staff
  * the Iron's staff tag contains the Holy Cross and the Wreath Staff
  * the three Holy Cross advancements use the right parents, frames and custom criteria
  * the 0.2.1 material / Holy Cross / Wreath Staff crafting recipes are well formed
  * the built jar has the expected layout and bundles no third-party jars
"""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets"
MOD_ID = "irons_spells_addenda"
BASE_TEMPLATE = "irons_spellbooks:item/template_spell_book_model"
OPEN_TEMPLATE = "irons_spellbooks:item/template_spell_book_model_open"

# item id -> (icon texture id, atlas texture id)
TOMES = {
    "copper_tome": (
        f"{MOD_ID}:item/copper_tome",
        f"{MOD_ID}:item/spell_book_models/copper_tome",
    ),
    "thunder_spell_book": (
        f"{MOD_ID}:item/thunder_spell_book",
        f"{MOD_ID}:item/spell_book_models/thunder_spell_book",
    ),
}
EXPECTED_SLOTS = {"copper_tome": 6, "thunder_spell_book": 10}
GRIMOIRE = "nameless_grimoire"
GRIMOIRE_OPEN = f"{GRIMOIRE}_open"
GRIMOIRE_OPEN_REF = f"{MOD_ID}:item/{GRIMOIRE_OPEN}"
BOOK_VISUALS = {
    **TOMES,
    GRIMOIRE: (f"{MOD_ID}:item/{GRIMOIRE}", f"{MOD_ID}:item/{GRIMOIRE}_model"),
}

HOLY_CROSS = "holy_cross"
HOLY_GOLD_INGOT = "holy_gold_ingot"
GOLDEN_CROSS = "golden_cross"
HIGH_SEAL = "high_seal"
VOID_ECHO = "void_echo"
CRIMSON_METAL_INGOT = "crimson_metal_ingot"
THUNDER_CAULDRON = "thunder_cauldron"
REDSTONE_INTERFACE = "redstone_interface"
MACHINE_BLOCKS = (THUNDER_CAULDRON, REDSTONE_INTERFACE)
WREATH = "wreath"
MAGIC_WREATH = "magic_wreath"
GLEAMING_GOLD_CROWN = "gleaming_gold_crown"
EMBER_CROWN = "ember_crown"
FROST_CROWN = "frost_crown"
SYLVAN_CROWN = "sylvan_crown"
THUNDER_CROWN = "thunder_crown"
HOLY_GOLD_CROWN = "holy_gold_crown"
EVOKER_CROWN = "evoker_crown"
WATCHER_CROWN = "watcher_crown"
FALLEN_ANGEL_CROWN = "fallen_angel_crown"
SCHOOL_CROWNS = {
    EMBER_CROWN: {
        "en": "Ember Crown",
        "zh": "余烬之冠",
        "rune": "irons_spellbooks:fire_rune",
        "material": "irons_spellbooks:cinder_essence",
        "accent": (255, 230, 160, 255),
    },
    FROST_CROWN: {
        "en": "Frost Crown",
        "zh": "寒霜之冠",
        "rune": "irons_spellbooks:ice_rune",
        "material": "irons_spellbooks:permafrost_shard",
        "accent": (241, 250, 255, 255),
    },
    SYLVAN_CROWN: {
        "en": "Sylvan Crown",
        "zh": "精灵花冠",
        "rune": "irons_spellbooks:nature_rune",
        "material": "irons_spells_addenda:magic_wreath",
        "accent": (183, 140, 255, 255),
    },
    THUNDER_CROWN: {
        "en": "Thunder Crown",
        "zh": "苍雷之冠",
        "rune": "irons_spellbooks:lightning_rune",
        "material": "irons_spellbooks:energized_core",
        "accent": (244, 243, 255, 255),
    },
    HOLY_GOLD_CROWN: {
        "en": "Holy Gold Crown",
        "zh": "神圣金冠",
        "rune": "irons_spellbooks:holy_rune",
        "material": "irons_spells_addenda:holy_gold_ingot",
        "accent": (255, 255, 255, 255),
    },
    EVOKER_CROWN: {
        "en": "Evoker Crown",
        "zh": "唤魔者之冠",
        "rune": "irons_spellbooks:evocation_rune",
        "material": "irons_spells_addenda:high_seal",
        "accent": (244, 240, 255, 255),
    },
    WATCHER_CROWN: {
        "en": "Watcher Crown",
        "zh": "守望者之冠",
        "rune": "irons_spellbooks:ender_rune",
        "material": "irons_spells_addenda:void_echo",
        "accent": (195, 255, 223, 255),
    },
    FALLEN_ANGEL_CROWN: {
        "en": "Fallen Angel Crown",
        "zh": "堕天使之冠",
        "rune": "irons_spellbooks:blood_rune",
        "material": "irons_spells_addenda:crimson_metal_ingot",
        "accent": (183, 76, 96, 255),
    },
}
# The bright inner ramp of the gleaming gold crown.  The school crowns keep the
# base silhouette and UV layout but must not keep these golden body colours.
GLEAMING_GOLD_BODY = {
    (204, 136, 36, 255),
    (236, 176, 54, 255),
    (255, 216, 108, 255),
}
WREATH_STAFF = "wreath_staff"
SAKURA_STAFF = "sakura_wreath_staff"
HOLY_CROSS_TEXTURE_REF = f"{MOD_ID}:item/holy_cross"
WREATH_STAFF_TEXTURE_REF = f"{MOD_ID}:item/{WREATH_STAFF}"
WREATH_BODY_TEXTURE_REF = f"{MOD_ID}:item/wreath_staff_body"
WREATH_CRYSTAL_TEXTURE_REF = f"{MOD_ID}:item/wreath_staff_crystal"
IRON_STAFF_MODEL = "assets/irons_spellbooks/models/item/ice_staff.json"
FACE_NAMES = {"north", "south", "east", "west", "up", "down"}
# Vanilla BlockElement.Deserializer rules: element boxes must stay inside
# [-16, 32] and an element rotation angle may only be one of these values.
# Violating either makes the whole model fail to load (the item then renders as
# the purple/black missing model in game).
MODEL_MIN_EXTENT, MODEL_MAX_EXTENT = -16.0, 32.0
MODEL_ALLOWED_ANGLES = {-45.0, -22.5, 0.0, 22.5, 45.0}

errors: list[str] = []
warnings: list[str] = []


def check(condition: bool, message: str) -> None:
    if condition:
        print(f"[ok]   {message}")
    else:
        print(f"[FAIL] {message}")
        errors.append(message)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - report and continue
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        print(f"[FAIL] invalid JSON {path.relative_to(ROOT)}: {exc}")
        return None


def texture_path(ref: str) -> Path:
    namespace, _, path = ref.partition(":")
    return ASSETS / namespace / "textures" / f"{path}.png"


def has_painted_shaft_moss(atlas: Image.Image) -> bool:
    """Moss can be painted directly into the continuous 16×128 bark strip."""
    moss_colors = {(100, 97, 62, 255), (128, 128, 80, 255), (154, 148, 96, 255)}
    strip = atlas.crop((0, 0, 16, 128)).convert("RGBA")
    pixels = {(x, y) for y in range(128) for x in range(16)
              if strip.getpixel((x, y)) in moss_colors}
    patches = 0
    while pixels:
        stack = [pixels.pop()]
        size = 0
        while stack:
            x, y = stack.pop()
            size += 1
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                if neighbor in pixels:
                    pixels.remove(neighbor)
                    stack.append(neighbor)
        if size >= 4:
            patches += 1
    return patches >= 2


def template_faces(original: zipfile.ZipFile, template_ref: str):
    _, _, model_path = template_ref.partition(":")
    entry = f"assets/irons_spellbooks/models/{model_path}.json"
    if entry not in original.namelist():
        return None, None
    template = json.loads(original.read(entry))
    elements = template.get("elements", [])
    faces = [face for element in elements for face in element.get("faces", {}).values()]
    return template, faces


def check_baked_geometry(name, elements):
    faces = [face for element in elements for face in element.get("faces", {}).values()]
    def vec3(values):
        return isinstance(values, list) and len(values) == 3 and all(isinstance(v, (float, int)) for v in values)
    def valid_box(element):
        low, high = element.get("from"), element.get("to")
        rotation = element.get("rotation")
        return (vec3(low) and vec3(high) and all(MODEL_MIN_EXTENT <= a < b <= MODEL_MAX_EXTENT
                for a, b in zip(low, high)) and (rotation is None or (vec3(rotation.get("origin"))
                and rotation.get("axis") in ("x", "y", "z") and rotation.get("angle") in MODEL_ALLOWED_ANGLES)))
    check(bool(elements) and all(valid_box(e) for e in elements),
          f"{name}: {len(elements)} solid elements, valid bounds, pivots and vanilla angles")
    check(bool(elements) and all(set(e.get("faces", {})) == FACE_NAMES for e in elements)
          and all(f.get("texture") == "#0" and isinstance(f.get("uv"), list) and len(f["uv"]) == 4
                  and all(isinstance(v, (int, float)) and 0 <= v <= 16 for v in f["uv"])
                  and f["uv"][0] != f["uv"][2] and f["uv"][1] != f["uv"][3] for f in faces),
          f"{name}: all {len(faces)} faces have nonempty UVs on the 16-unit grid")


def check_grimoire_open(template, faces):
    model = load_json(ASSETS / MOD_ID / "models/item" / f"{GRIMOIRE_OPEN}.json") or {}
    check(model.get("parent") == OPEN_TEMPLATE and not {"elements", "display", "loader"}.intersection(model),
          f"{GRIMOIRE_OPEN}: inherits the open template's geometry and transforms")
    textures = model.get("textures", {})
    check(textures.get("book") == GRIMOIRE_OPEN_REF and textures.get("particle") == "#book"
          and model.get("texture_size", template.get("texture_size")) == [64, 64],
          f"{GRIMOIRE_OPEN}: book and particle use the open-book atlas")
    check(template.get("display", {}).get("head") == {"rotation": [0, 0, -90], "translation": [4, 8.5, 0]},
          f"{GRIMOIRE_OPEN}: inherits the lectern HEAD transform")
    # The right and left leaves rise away from their shared hinge at y=2.
    turned_leaves = []
    for element in template.get("elements", []):
        rotation = element.get("rotation", {})
        if rotation.get("axis") == "z" and rotation.get("origin") == [8, 2, 8]:
            if element["from"][0] == element["to"][0] == 8:
                turned_leaves.append((element["from"][1], element["to"][1], rotation.get("angle")))
    check(sorted(turned_leaves) == [(-3, 2, 22.5), (2, 7, -22.5)],
          f"{GRIMOIRE_OPEN}: inherits two opposite raised leaves around the spine")
    path = texture_path(GRIMOIRE_OPEN_REF)
    check(path.is_file(), f"{GRIMOIRE_OPEN}: open-book atlas exists")
    if path.is_file():
        with Image.open(path) as image:
            alpha = image.convert("RGBA").getchannel("A")
            check(image.format == "PNG" and image.size == (64, 64)
                  and set(alpha.getdata()) == {0, 255},
                  f"{GRIMOIRE_OPEN}: 64x64 PNG has transparent and opaque pixels")
            regions = []
            for face in faces:
                uv = face.get("uv")
                if not (isinstance(uv, list) and len(uv) == 4
                        and all(isinstance(v, (int, float)) and 0 <= v <= 16 for v in uv)):
                    continue  # The shared template check reports malformed UVs.
                x0, x1 = sorted((round(4 * uv[0]), round(4 * uv[2])))
                y0, y1 = sorted((round(4 * uv[1]), round(4 * uv[3])))
                if x0 < x1 and y0 < y1:
                    regions.append((x0, y0, x1, y1))
            check(bool(regions) and all(alpha.crop(region).getextrema() == (255, 255) for region in regions),
                  f"{GRIMOIRE_OPEN}: all {len(regions)} nonempty inherited face UVs are opaque")


def check_evocation_staff(staff_display):
    name = "evocation_staff"
    model_dir = ASSETS / MOD_ID / "models/item"
    shell = load_json(model_dir / f"{name}.json") or {}
    body = load_json(model_dir / f"{name}_body.json") or {}
    display = shell.get("display", {})
    check(set(shell) == {"parent", "display"} and shell.get("parent") == "builtin/entity"
          and bool(display.get("gui")), f"{name}: only the entity shell sets the display")
    check(all(display.get(context) == transform for context, transform in staff_display.items()
              if context != "gui"), f"{name}: uses the staff's hand, ground and fixed transforms")
    texture_id = f"{MOD_ID}:item/{name}"
    check("parent" not in body and "display" not in body and body.get("gui_light") == "front"
          and body.get("texture_size") == [64, 64] and body.get("textures", {}).get("0") == texture_id,
          f"{name}: independent front-lit baked body uses its 64x64 atlas")
    elements = body.get("elements", [])
    check_baked_geometry(name, elements)
    boards = {e.get("name"): e.get("rotation", {}) for e in elements if e.get("name", "").endswith("cover_board")}
    left, right = boards.get("left_cover_board", {}), boards.get("right_cover_board", {})
    check(left.get("axis") == right.get("axis") == "y" and left.get("origin") == right.get("origin")
          and (left.get("angle"), right.get("angle")) == (22.5, -22.5),
          f"{name}: open boards fold toward the reader about the same spine")
    for suffix in ("", "_pages"):
        path = texture_path(texture_id + suffix)
        check(path.is_file(), f"{name}{suffix}: atlas exists")
        if not path.is_file():
            continue
        with Image.open(path) as image:
            alpha = image.convert("RGBA").getchannel("A")
            check(image.size == (64, 64), f"{name}{suffix}: atlas is 64x64")
        if not suffix:
            check(alpha.getextrema() == (255, 255), f"{name}: baked material tiles are opaque")
        else:
            cutouts = [(48+8*x, 8*y, 56+8*x, 8*y+8) for y in range(4) for x in range(2)]
            check(alpha.crop((0, 0, 48, 64)).getextrema() == (255, 255)
                  and all(alpha.crop(box).getextrema() == (0, 255) for box in cutouts + [(48, 32, 56, 44)]),
                  f"{name}: four painted page regions, eight rune cutouts and one chain link")


def check_high_seal():
    """0.4.1: item, 16x16 icon, creative tabs and the loot-table Archevoker drop."""
    model = load_json(ASSETS / MOD_ID / "models" / "item" / f"{HIGH_SEAL}.json") or {}
    check(model.get("parent") == "minecraft:item/generated"
          and model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/{HIGH_SEAL}",
          f"{HIGH_SEAL}: generated item model points at its own icon")
    texture_id = f"{MOD_ID}:item/{HIGH_SEAL}"
    path = texture_path(texture_id)
    check(path.is_file(), f"{HIGH_SEAL}: icon exists")
    if path.is_file():
        with Image.open(path) as image:
            check(image.size == (16, 16), f"{HIGH_SEAL}: icon is 16x16 (got {image.size})")
            alpha = image.convert("RGBA").getchannel("A")
            check(set(alpha.getdata()) == {0, 255},
                  f"{HIGH_SEAL}: icon has hard cutout edges")
            check(alpha.getbbox() is not None, f"{HIGH_SEAL}: icon is not empty")

    mod_items = (ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModItems.java").read_text(encoding="utf-8")
    creative_tabs = (ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModCreativeTabs.java").read_text(encoding="utf-8")
    item_class = (ROOT / "src/main/java/com/ironpatch/ironsspells/item/HighSealItem.java").read_text(encoding="utf-8")

    check(f'"{HIGH_SEAL}"' in mod_items and "HIGH_SEAL" in mod_items,
          f"{HIGH_SEAL}: item registry contains the id and deferred item")
    check(creative_tabs.count("HIGH_SEAL") >= 2,
          f"{HIGH_SEAL}: main tab and Iron's materials tab expose the item")
    check("tooltip.irons_spells_addenda.high_seal.desc" in item_class,
          f"{HIGH_SEAL}: item exposes the Calamity Chancellor tooltip")

    modifier_path = RES / "data" / MOD_ID / "loot_modifiers" / "high_seal_from_archevoker.json"
    global_path = RES / "data" / "neoforge" / "loot_modifiers" / "global_loot_modifiers.json"
    table_path = RES / "data" / MOD_ID / "loot_table" / "entities" / "high_seal_from_archevoker.json"
    modifier = load_json(modifier_path) or {}
    global_list = load_json(global_path) or {}
    table = load_json(table_path) or {}
    conditions = modifier.get("conditions", [])
    check(modifier.get("type") == "neoforge:add_table"
          and modifier.get("table") == f"{MOD_ID}:entities/high_seal_from_archevoker",
          f"{HIGH_SEAL}: global modifier appends the custom loot table")
    check(any(condition.get("condition") == "minecraft:entity_properties"
              and condition.get("entity") == "this"
              and condition.get("predicate", {}).get("type") == "irons_spellbooks:archevoker"
              for condition in conditions),
          f"{HIGH_SEAL}: loot modifier targets the Archevoker entity type")
    check(any(condition.get("condition") == "minecraft:killed_by_player"
              for condition in conditions),
          f"{HIGH_SEAL}: loot modifier only fires on player kills")
    check(global_list.get("replace") is False
          and f"{MOD_ID}:high_seal_from_archevoker" in global_list.get("entries", []),
          f"{HIGH_SEAL}: NeoForge global loot modifier list includes the entry")
    pools = table.get("pools", [])
    entries = pools[0].get("entries", []) if len(pools) == 1 else []
    check(table.get("type") == "minecraft:entity" and len(pools) == 1
          and pools[0].get("rolls") == 1 and pools[0].get("bonus_rolls") == 0,
          f"{HIGH_SEAL}: loot table is a single guaranteed entity roll")
    check(len(entries) == 1 and entries[0].get("type") == "minecraft:item"
          and entries[0].get("name") == f"{MOD_ID}:{HIGH_SEAL}"
          and "functions" not in entries[0],
          f"{HIGH_SEAL}: loot table drops exactly one seal with no Looting function")

    for lang_code, expected in (("zh_cn", "高位法印"), ("en_us", "High Seal")):
        lang = load_json(ASSETS / MOD_ID / "lang" / f"{lang_code}.json") or {}
        check(lang.get(f"item.{MOD_ID}.{HIGH_SEAL}") == expected,
              f"{HIGH_SEAL}: {lang_code} name is {expected}")
        check(f"tooltip.{MOD_ID}.{HIGH_SEAL}.desc" in lang,
              f"{HIGH_SEAL}: {lang_code} tooltip exists")


def check_void_echo():
    """1.1.0: the void-fallen amethyst material, its icon and its code wiring."""
    model = load_json(ASSETS / MOD_ID / "models" / "item" / f"{VOID_ECHO}.json") or {}
    check(model.get("parent") == "minecraft:item/generated"
          and model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/{VOID_ECHO}",
          f"{VOID_ECHO}: generated item model points at its own icon")
    path = texture_path(f"{MOD_ID}:item/{VOID_ECHO}")
    check(path.is_file(), f"{VOID_ECHO}: icon exists")
    if path.is_file():
        with Image.open(path) as image:
            check(image.size == (16, 16), f"{VOID_ECHO}: icon is 16x16 (got {image.size})")
            rgba = image.convert("RGBA")
            alpha = rgba.getchannel("A")
            check(set(alpha.getdata()) == {0, 255},
                  f"{VOID_ECHO}: icon has hard cutout edges")
            check(alpha.getbbox() is not None, f"{VOID_ECHO}: icon is not empty")
            colours = {colour for _, colour in rgba.getcolors(256)}
            opaque = {colour for colour in colours if colour[3] > 0}
            check((195, 255, 223, 255) in colours
                  and (116, 207, 186, 255) in colours,
                  f"{VOID_ECHO}: icon carries candidate E's pale-mint and teal echo accents")
            check((21, 12, 43, 255) in colours
                  and (146, 83, 199, 255) in colours
                  and len(opaque) == 10,
                  f"{VOID_ECHO}: icon uses candidate E's 10-colour hollow-ring palette")

    preview = ROOT / "docs" / "preview" / "void_echo_icon.png"
    check(preview.is_file(), "void_echo: preview icon exists")
    if preview.is_file():
        with Image.open(preview) as image:
            check(image.size == (256, 256), "void_echo: preview icon is a 16x upscale")

    mod_items = (ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModItems.java").read_text(encoding="utf-8")
    creative_tabs = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModCreativeTabs.java"
    ).read_text(encoding="utf-8")
    main_source = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/IronsSpellsAddenda.java"
    ).read_text(encoding="utf-8")
    item_source = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/item/VoidEchoItem.java"
    ).read_text(encoding="utf-8")
    handler_source = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/event/VoidEchoConversionHandler.java"
    ).read_text(encoding="utf-8")

    check(f'"{VOID_ECHO}"' in mod_items and "VOID_ECHO" in mod_items,
          f"{VOID_ECHO}: item registry contains the id and deferred item")
    check(creative_tabs.count("VOID_ECHO") >= 2,
          f"{VOID_ECHO}: main tab and Iron's materials tab expose the item")
    check("VoidEchoItem" in mod_items and "VoidEchoConversionHandler" in main_source
          and "VoidEchoConversionHandler::onEntityTick" in main_source,
          f"{VOID_ECHO}: item and conversion handler are wired into the mod")
    check("onEntityItemUpdate" in item_source and "setNoGravity" in item_source
          and "END_ROD" in item_source and "REVERSE_PORTAL" in item_source
          and "appendHoverText" in item_source,
          f"{VOID_ECHO}: item floats without gravity and emits the echo trail")
    check("AMETHYST_SHARD" in handler_source and "VOID_ECHO" in handler_source
          and "EntityTickEvent" in handler_source and "getMinBuildHeight" in handler_source
          and "fallDistance" in handler_source and "RISE_DIVISOR" in handler_source
          and "setDeltaMovement" in handler_source and "setNoGravity" in handler_source
          and "setExtendedLifetime" in handler_source
          and "AMETHYST_BLOCK_RESONATE" in handler_source
          and "END_ROD" in handler_source and "REVERSE_PORTAL" in handler_source,
          f"{VOID_ECHO}: amethyst shards convert below the world and rise using the Create-style formula")

    for lang_code, expected_name, expected_tooltip in (
            ("en_us", "Void Echo", "A weightless echo of an amethyst shard that fell into the void."),
            ("zh_cn", "虚空回响", "坠入虚空的紫水晶碎片，化作无重的回声自深处浮返。")):
        lang = load_json(ASSETS / MOD_ID / "lang" / f"{lang_code}.json") or {}
        check(lang.get(f"item.{MOD_ID}.{VOID_ECHO}") == expected_name,
              f"{VOID_ECHO}: {lang_code} name is {expected_name}")
        check(lang.get(f"tooltip.{MOD_ID}.{VOID_ECHO}.desc") == expected_tooltip,
              f"{VOID_ECHO}: {lang_code} tooltip exists")
        guide = lang.get(f"item.{MOD_ID}.{VOID_ECHO}.guide")
        expected_guide_terms = (
            "紫水晶碎片", "虚空"
        ) if lang_code == "zh_cn" else (
            "amethyst shard", "void"
        )
        check(
            isinstance(guide, str) and all(term in guide for term in expected_guide_terms),
            f"{VOID_ECHO}: {lang_code} JEI guide explains acquisition",
        )


def check_crimson_metal_ingot():
    """1.1.1: the Crimson Metal Ingot icon, item wiring and shaped recipe."""
    item_id = CRIMSON_METAL_INGOT
    model = load_json(ASSETS / MOD_ID / "models" / "item" / f"{item_id}.json") or {}
    check(model.get("parent") == "minecraft:item/generated"
          and model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/{item_id}",
          f"{item_id}: generated item model points at its own icon")
    path = texture_path(f"{MOD_ID}:item/{item_id}")
    check(path.is_file(), f"{item_id}: icon exists")
    if path.is_file():
        with Image.open(path) as image:
            check(image.size == (16, 16), f"{item_id}: icon is 16x16 (got {image.size})")
            rgba = image.convert("RGBA")
            alpha = rgba.getchannel("A")
            check(set(alpha.getdata()) == {0, 255},
                  f"{item_id}: icon has hard cutout edges")
            check(alpha.getbbox() is not None, f"{item_id}: icon is not empty")
            opaque = {colour for _, colour in rgba.getcolors(256) if colour[3] > 0}
            expected_palette = {
                (39, 18, 34, 255), (80, 18, 42, 255), (126, 31, 63, 255),
                (85, 20, 45, 255), (170, 56, 88, 255), (216, 134, 157, 255),
                (196, 79, 163, 255), (107, 58, 115, 255),
            }
            check(opaque == expected_palette,
                  f"{item_id}: icon uses candidate B's 8-colour crimson / arcane palette")
            candidate = (
                ROOT / "docs" / "art" / "crimson_metal_ingot_candidates"
                / "crimson_metal_ingot_candidate_b.png"
            )
            if candidate.is_file():
                with Image.open(candidate) as candidate_image:
                    check(rgba.tobytes() == candidate_image.convert("RGBA").tobytes(),
                          f"{item_id}: shipped icon matches candidate B pixel-for-pixel")

    preview = ROOT / "docs" / "preview" / f"{item_id}_icon.png"
    check(preview.is_file(), f"{item_id}: preview icon exists")
    if preview.is_file():
        with Image.open(preview) as image:
            check(image.size == (256, 256), f"{item_id}: preview icon is a 16x upscale")

    brief_path = ROOT / "docs" / "art_prompts" / f"{item_id}.md"
    brief = brief_path.read_text(encoding="utf-8") if brief_path.is_file() else ""
    check(brief_path.is_file() and "16×16" in brief and "negative prompt" in brief,
          f"{item_id}: art brief records the 16x16 prompts")

    mod_items = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModItems.java"
    ).read_text(encoding="utf-8")
    creative_tabs = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModCreativeTabs.java"
    ).read_text(encoding="utf-8")
    check(f'"{item_id}"' in mod_items and "CRIMSON_METAL_INGOT" in mod_items,
          f"{item_id}: item registry contains the id and deferred item")
    check(creative_tabs.count("CRIMSON_METAL_INGOT") >= 2,
          f"{item_id}: main tab and Iron's materials tab expose the item")

    recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{item_id}.json") or {}
    check(recipe.get("type") == "minecraft:crafting_shaped",
          f"{item_id}: recipe is a shaped crafting recipe")
    check(recipe.get("pattern") == ["AIA", "IBI", "AIA"],
          f"{item_id}: recipe keeps the Holy Gold Ingot layout with iron / blood vial swapped in")
    keys = recipe.get("key", {})
    check(keys.get("A", {}).get("item") == "irons_spellbooks:arcane_essence",
          f"{item_id}: recipe A = arcane essence")
    check(keys.get("I", {}).get("item") == "minecraft:iron_ingot",
          f"{item_id}: recipe I = iron ingot")
    check(keys.get("B", {}).get("item") == "irons_spellbooks:blood_vial",
          f"{item_id}: recipe B = Crimson Essence (blood vial)")
    check(recipe.get("result", {}).get("id") == f"{MOD_ID}:{item_id}"
          and recipe.get("result", {}).get("count") == 1,
          f"{item_id}: recipe produces one Crimson Metal Ingot")

    for lang_code, expected_name in (("en_us", "Crimson Metal Ingot"), ("zh_cn", "绯红金属锭")):
        lang = load_json(ASSETS / MOD_ID / "lang" / f"{lang_code}.json") or {}
        check(lang.get(f"item.{MOD_ID}.{item_id}") == expected_name,
              f"{item_id}: {lang_code} name is {expected_name}")


def check_cauldron_resources(en, zh):
    """1.2.0-beta-2: check the preview models and both crafting-table recipes."""
    # The vanilla textures come from Minecraft 1.21.1, not the addon jar.
    vanilla_textures = {
        "minecraft:block/weathered_copper_bulb_lit", "minecraft:block/copper_block",
        "minecraft:block/polished_blackstone", "minecraft:block/cauldron_side",
        "minecraft:block/crying_obsidian", "minecraft:block/chiseled_copper",
        "minecraft:block/redstone_block",
    }
    for block in MACHINE_BLOCKS:
        block_id = f"{MOD_ID}:{block}"
        model_id = f"{MOD_ID}:block/{block}"
        state = load_json(ASSETS / MOD_ID / "blockstates" / f"{block}.json") or {}
        variants = state.get("variants", {})
        rotations = {"": 0} if block == THUNDER_CAULDRON else {
            "facing=north": 0, "facing=east": 90, "facing=south": 180, "facing=west": 270,
        }
        check(variants.keys() == rotations.keys()
              and all(variants[key].get("model") == model_id and variants[key].get("y", 0) == angle
                      for key, angle in rotations.items()),
              f"{block}: blockstate variants and rotations match the placement directions")
        item = load_json(ASSETS / MOD_ID / "models/item" / f"{block}.json") or {}
        check(item.get("parent") == model_id, f"{block}: item inherits its block model")
        model = load_json(ASSETS / MOD_ID / "models/block" / f"{block}.json") or {}
        elements = model.get("elements", [])
        check(model.get("parent") == "minecraft:block/block" and bool(elements)
              and all(len(e.get("from", [])) == len(e.get("to", [])) == 3
                      and all(0 <= lo < hi <= 16 for lo, hi in zip(e["from"], e["to"]))
                      and bool(e.get("faces")) and set(e["faces"]) <= FACE_NAMES for e in elements),
              f"{block}: solid model elements fit a single block and use valid face names")
        textures = model.get("textures", {})
        refs = [textures.get("particle")] + [face.get("texture") for e in elements
                                             for face in e.get("faces", {}).values()]
        check(all(isinstance(ref, str) and ref.startswith("#") and textures.get(ref[1:]) in vanilla_textures
                  for ref in refs), f"{block}: particle and face texture aliases resolve to 1.21.1 sprites")

        recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{block}.json") or {}
        pattern, keys = recipe.get("pattern", []), recipe.get("key", {})
        symbols = "".join(pattern).replace(" ", "")
        check(recipe.get("type") == "minecraft:crafting_shaped" and 1 <= len(pattern) <= 3
              and 1 <= len(pattern[0]) <= 3 and all(len(row) == len(pattern[0]) for row in pattern)
              and bool(symbols) and set(symbols) == keys.keys()
              and all(ingredient.get("item") for ingredient in keys.values())
              and recipe.get("result") == {"id": block_id, "count": 1},
              f"{block}: valid shaped crafting grid yields one block")
        if block == THUNDER_CAULDRON:
            check(sum(keys.get(symbol, {}).get("item") == "irons_spellbooks:alchemist_cauldron"
                      for symbol in symbols) == 1,
                  f"{block}: crafting consumes exactly one Iron's Alchemist Cauldron")

        loot = load_json(RES / "data" / MOD_ID / "loot_table/blocks" / f"{block}.json") or {}
        pools = loot.get("pools", [])
        entries = pools[0].get("entries", []) if len(pools) == 1 else []
        check(loot.get("type") == "minecraft:block" and len(entries) == 1 and pools[0].get("rolls") == 1
              and entries[0].get("type") == "minecraft:item" and entries[0].get("name") == block_id,
              f"{block}: loot table drops its own block item")
        if block == THUNDER_CAULDRON:
            functions = entries[0].get("functions", []) if entries else []
            check(any(f.get("function") == "minecraft:copy_components" and f.get("source") == "block_entity"
                      and set(f.get("include", [])) == {"minecraft:block_entity_data", "minecraft:custom_name"}
                      for f in functions), f"{block}: loot copies fluid data and name, not inventory")

    menu = f"container.{MOD_ID}.{THUNDER_CAULDRON}."
    labels = ("upgrade wash target cancel ink scroll water water_hint wash_hint material bottles inputs tanks "
              "progress paused input output empty clear_input clear_output drain drain_hint products intermediate").split()
    parameters = {"set_target": 1, "invalid": 1, "washes": 1, "example": 4, "batch": 2,
                  "paused_batch": 2, "tank": 3, "clear_hint": 3, "blocked": 1}
    for code, lang, names, guide_words in (
            ("en_us", en, ("Thunder Cauldron", "Redstone Interface"),
             ("Ink", "Scrolls", "input slot", "bottle", "bucket")),
            ("zh_cn", zh, ("雷霆炼金锅", "红石机器接口"),
             ("墨水", "卷轴", "输入格", "空瓶", "水瓶"))):
        for block, name in zip(MACHINE_BLOCKS, names):
            check(lang.get(f"block.{MOD_ID}.{block}") == name, f"{block}: {code} block name is {name}")
        check(all(lang.get(menu + key) for key in labels)
              and all(lang.get(menu + key, "").count("%s") == n for key, n in parameters.items()),
              f"{code}: cauldron controls and tooltips are translated with the expected arguments")
        guide = lang.get(f"jei.{MOD_ID}.{THUNDER_CAULDRON}", "")
        check(guide.count("%s") == 1 and all(word in guide for word in (*guide_words, "1", "4")),
              f"{code}: cauldron JEI entry covers both modes, recycle chance and water amounts")

    menu_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/cauldron/InkCauldronMenu.java").read_text(
        encoding="utf-8")
    check("INPUT_SLOTS = 9" in menu_source and "GLASS = INPUT_SLOTS" in menu_source
          and "FIRST_PRODUCT = GLASS + 1" in menu_source and "MACHINE_SLOTS = FIRST_PRODUCT + 5" in menu_source
          and "insertedBy(machineSlot, inventory.player)" in menu_source,
          "cauldron menu exposes nine inputs, an independent bottle slot and five product slots")


def check_addenda_advancements():
    """The default-unlocked 铁魔法：补遗 tree, including the 1.2.0 cauldron branch."""
    advancement_dir = RES / "data" / MOD_ID / "advancement"
    advancement_files = sorted(path.stem for path in advancement_dir.glob("*.json"))
    check(len(advancement_files) == 25,
          f"advancements: the 24 previous files plus the cauldron task (got {len(advancement_files)})")

    root_id = "addenda_root"
    root = load_json(advancement_dir / f"{root_id}.json") or {}
    root_display = root.get("display", {})
    check("parent" not in root,
          f"{root_id}: root advancement has no parent and forms its own tab")
    check(root_display.get("icon", {}).get("id") == "minecraft:writable_book",
          f"{root_id}: root icon is the book and quill")
    check(root_display.get("background") == "minecraft:textures/block/bookshelf.png",
          f"{root_id}: root tab uses the bookshelf background")
    check(root_display.get("frame") == "task",
          f"{root_id}: root frame is task")
    root_criteria = root.get("criteria") or {}
    root_criterion = next(iter(root_criteria.values()), {})
    check(len(root_criteria) == 1 and root_criterion.get("trigger") == "minecraft:tick"
          and "conditions" not in root_criterion,
          f"{root_id}: root is unlocked by an unconditional minecraft:tick criterion")

    def item_predicate_items(advancement):
        criteria = advancement.get("criteria") or {}
        if len(criteria) != 1:
            return None
        criterion = next(iter(criteria.values()))
        if criterion.get("trigger") != "minecraft:inventory_changed":
            return None
        predicates = criterion.get("conditions", {}).get("items") or []
        if len(predicates) != 1:
            return None
        return predicates[0].get("items")

    expected_nodes = {
        THUNDER_CAULDRON: {
            "parent": f"{MOD_ID}:{root_id}",
            "icon": f"{MOD_ID}:{THUNDER_CAULDRON}",
            "item": f"{MOD_ID}:{THUNDER_CAULDRON}",
            "frame": "task",
        },
        "tarnished_crown": {
            "parent": f"{MOD_ID}:{root_id}",
            "icon": "irons_spellbooks:tarnished_helmet",
            "item": "irons_spellbooks:tarnished_helmet",
            "frame": "task",
        },
        "gleaming_gold_crown": {
            "parent": f"{MOD_ID}:tarnished_crown",
            "icon": f"{MOD_ID}:gleaming_gold_crown",
            "item": f"{MOD_ID}:gleaming_gold_crown",
            "frame": "goal",
        },
        "ember_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:ember_crown",
            "item": f"{MOD_ID}:ember_crown",
            "frame": "goal",
        },
        "frost_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:frost_crown",
            "item": f"{MOD_ID}:frost_crown",
            "frame": "goal",
        },
        "sylvan_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:sylvan_crown",
            "item": f"{MOD_ID}:sylvan_crown",
            "frame": "goal",
        },
        "thunder_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:thunder_crown",
            "item": f"{MOD_ID}:thunder_crown",
            "frame": "goal",
        },
        "holy_gold_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:holy_gold_crown",
            "item": f"{MOD_ID}:holy_gold_crown",
            "frame": "goal",
        },
        "evoker_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:evoker_crown",
            "item": f"{MOD_ID}:evoker_crown",
            "frame": "goal",
        },
        "watcher_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:watcher_crown",
            "item": f"{MOD_ID}:watcher_crown",
            "frame": "goal",
        },
        "fallen_angel_crown": {
            "parent": f"{MOD_ID}:gleaming_gold_crown",
            "icon": f"{MOD_ID}:fallen_angel_crown",
            "item": f"{MOD_ID}:fallen_angel_crown",
            "frame": "goal",
        },
        "void_echo": {
            "parent": f"{MOD_ID}:{root_id}",
            "icon": f"{MOD_ID}:{VOID_ECHO}",
            "item": f"{MOD_ID}:{VOID_ECHO}",
            "frame": "task",
        },
    }
    expected_text = {
        THUNDER_CAULDRON: {
            "en_title": "Think in Ink",
            "en_description": "Obtain a Thunder Cauldron.",
            "zh_title": "胸有成墨",
            "zh_description": "获得雷霆炼金锅。",
        },
        "addenda_root": {
            "en_title": "Iron's Spells: Addenda",
            "en_description": "Fill in the pages the spellbook left out.",
            "zh_title": "铁魔法：补遗",
            "zh_description": "把咒语书漏掉的页，补回去。",
        },
        "tarnished_crown": {
            "en_title": "Broken Halberd, Iron Unrusted",
            "en_description": "Obtain the Tarnished Crown.",
            "zh_title": "折戟沉沙铁未销",
            "zh_description": "获取黯淡皇冠。",
        },
        "gleaming_gold_crown": {
            "en_title": "Washed and Polished, a Relic of a Bygone Age",
            "en_description": "Use a gold ingot and arcane essence to make the tarnished crown gleam again.",
            "zh_title": "自将磨洗认前朝",
            "zh_description": "用金锭和奥术源质让褪色的皇冠重放光芒。",
        },
        "ember_crown": {
            "en_title": "Embers Ever Burning",
            "en_description": "Forge a Gleaming Gold Crown with Cinder Essence.",
            "zh_title": "余烬长燃",
            "zh_description": "用灰烬源质锻造闪耀金冠。",
        },
        "frost_crown": {
            "en_title": "Frost Crown",
            "en_description": "Coming soon...",
            "zh_title": "寒霜之冠",
            "zh_description": "（暂时还没有想好）",
        },
        "sylvan_crown": {
            "en_title": "Sylvan Crown",
            "en_description": "Coming soon...",
            "zh_title": "精灵花冠",
            "zh_description": "（暂时还没有想好）",
        },
        "thunder_crown": {
            "en_title": "Thunder Crown",
            "en_description": "Coming soon...",
            "zh_title": "苍雷之冠",
            "zh_description": "（暂时还没有想好）",
        },
        "holy_gold_crown": {
            "en_title": "Holy Gold Crown",
            "en_description": "Coming soon...",
            "zh_title": "神圣金冠",
            "zh_description": "（暂时还没有想好）",
        },
        "evoker_crown": {
            "en_title": "Evoker Crown",
            "en_description": "Coming soon...",
            "zh_title": "唤魔者之冠",
            "zh_description": "（暂时还没有想好）",
        },
        "watcher_crown": {
            "en_title": "Watcher Crown",
            "en_description": "Coming soon...",
            "zh_title": "守望者之冠",
            "zh_description": "（暂时还没有想好）",
        },
        "fallen_angel_crown": {
            "en_title": "Fallen Angel Crown",
            "en_description": "Coming soon...",
            "zh_title": "堕天使之冠",
            "zh_description": "（暂时还没有想好）",
        },
        "void_echo": {
            "en_title": "Ripple in the Void",
            "en_description": "Throw an amethyst shard into the void and collect the echo it sends back.",
            "zh_title": "虚空涟漪",
            "zh_description": "向虚空扔出一块紫水晶碎片，收集来自虚空的回响。",
        },
    }
    en = load_json(ASSETS / MOD_ID / "lang" / "en_us.json") or {}
    zh = load_json(ASSETS / MOD_ID / "lang" / "zh_cn.json") or {}
    for adv_id, expected in expected_nodes.items():
        advancement = load_json(advancement_dir / f"{adv_id}.json") or {}
        display = advancement.get("display", {})
        check(advancement.get("parent") == expected["parent"],
              f"{adv_id}: parent is {expected['parent']}")
        check(display.get("icon", {}).get("id") == expected["icon"],
              f"{adv_id}: icon is {expected['icon']}")
        check(display.get("frame") == expected["frame"],
              f"{adv_id}: frame is {expected['frame']}")
        check(item_predicate_items(advancement) == [expected["item"]],
              f"{adv_id}: inventory_changed unlocks on obtaining {expected['item']}")
    for adv_id, expected in expected_text.items():
        advancement = load_json(advancement_dir / f"{adv_id}.json") or {}
        display = advancement.get("display", {})
        check(display.get("title", {}).get("translate") == f"advancements.{MOD_ID}.{adv_id}.title"
              and display.get("description", {}).get("translate") == f"advancements.{MOD_ID}.{adv_id}.description",
              f"{adv_id}: display title and description use the expected translation keys")
        check(en.get(f"advancements.{MOD_ID}.{adv_id}.title") == expected["en_title"]
              and en.get(f"advancements.{MOD_ID}.{adv_id}.description") == expected["en_description"],
              f"{adv_id}: en_us title and description match the brief")
        check(zh.get(f"advancements.{MOD_ID}.{adv_id}.title") == expected["zh_title"]
              and zh.get(f"advancements.{MOD_ID}.{adv_id}.description") == expected["zh_description"],
              f"{adv_id}: zh_cn title and description match the brief")
        check(display.get("hidden") is False,
              f"{adv_id}: advancement is visible in the tree")
        check(display.get("show_toast") is True and display.get("announce_to_chat") is True,
              f"{adv_id}: advancement shows a toast and announces in chat")


def check_thunder_crown_tuning():
    """1.1.1-hotfix balance: Thunder Crown is +10% by default and +20% in thunderstorms."""
    item_source = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/item/ThunderCrownItem.java"
    ).read_text(encoding="utf-8")
    main_source = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/IronsSpellsAddenda.java"
    ).read_text(encoding="utf-8")
    removed_handler = (
        ROOT / "src/main/java/com/ironpatch/ironsspells/event/ThunderCrownHandler.java"
    )
    for constant_name, value in (
            ("MOVEMENT_SPEED_BONUS", "0.10"),
            ("THUNDER_MOVEMENT_SPEED_BONUS", "0.20"),
            ("ATTACK_SPEED_BONUS", "0.10"),
            ("THUNDER_ATTACK_SPEED_BONUS", "0.20")):
        check(
            re.search(rf"\b{constant_name}\s*=\s*{re.escape(value)}D\s*;", item_source) is not None,
            f"Thunder Crown: {constant_name} = {value}",
        )
    check(
        "entity.level().isThundering()" in item_source
        and "current.amount() != bonus" in item_source
        and "updateBonuses(slotContext.entity(), HEAD_SLOT.equals(slotContext.identifier()))" in item_source
        and "entity.getAttribute(attribute)" in item_source,
        "Thunder Crown: curioTick keeps +10% normally and switches both bonuses to +20% in thunderstorms",
    )
    check(
        "Attributes.MOVEMENT_SPEED" in item_source
        and "AttributeModifier.Operation.ADD_MULTIPLIED_BASE" in item_source
        and "Attributes.ATTACK_SPEED" in item_source
        and "AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL" in item_source
        and "thunder_crown_attack_speed" in item_source,
        "Thunder Crown: attack speed uses Haste's ATTACK_SPEED + ADD_MULTIPLIED_TOTAL, alongside movement speed",
    )
    check(
        "ALL_DAMAGE_BONUS" not in item_source
        and "ThunderCrownHandler" not in main_source
        and not removed_handler.exists(),
        "Thunder Crown: the former all-damage handler is removed",
    )
    for lang_code, expected in (
            ("zh_cn", "佩戴后，移动速度 +10%，攻击速度 +10%；雷雨天时这两项加成均提升至 +20%。"),
            ("en_us", "Grants +10% movement speed and +10% attack speed. During thunderstorms, both bonuses rise to +20%.")):
        lang = load_json(ASSETS / MOD_ID / "lang" / f"{lang_code}.json") or {}
        check(lang.get(f"tooltip.{MOD_ID}.thunder_crown.effect") == expected,
              f"Thunder Crown: {lang_code} tooltip states the +10% / +20% bonuses")


def check_evoker_spell_book_recipe():
    """0.4.1: the grimoire recipe, the top tag and the lectern integration."""
    recipe = load_json(RES / "data" / MOD_ID / "recipe" / "evoker_spell_book.json") or {}
    key = recipe.get("key", {})
    check(recipe.get("pattern") == ["RTR", "AGA", "RAR"],
          "evoker_spell_book: recipe uses the 3x3 rune/ingot/grimoire pattern")
    check(key.get("G", {}).get("item") == f"{MOD_ID}:{GRIMOIRE}"
          and key.get("R", {}).get("item") == "irons_spellbooks:evocation_rune"
          and key.get("A", {}).get("item") == "irons_spellbooks:arcane_ingot"
          and key.get("T", {}).get("tag") == f"{MOD_ID}:evoker_spell_book_top",
          "evoker_spell_book: grimoire, evocation runes, arcane ingots and the top tag are wired")
    check(recipe.get("result", {}).get("id") == "irons_spellbooks:evoker_spell_book"
          and recipe.get("result", {}).get("count") == 1,
          "evoker_spell_book: recipe outputs one Evoker Spell Book")

    top_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "evoker_spell_book_top.json") or {}
    check(top_tag.get("replace") is False
          and set(top_tag.get("values", [])) == {f"{MOD_ID}:{HIGH_SEAL}", "minecraft:totem_of_undying"},
          "evoker_spell_book: top tag accepts the High Seal or a Totem of Undying")

    lectern_tag = load_json(RES / "data" / "irons_spellbooks" / "tags" / "item"
                            / "add_to_lectern_and_bookshelf.json") or {}
    check(lectern_tag.get("replace") is False
          and f"{MOD_ID}:{GRIMOIRE}" in lectern_tag.get("values", []),
          "evoker_spell_book: grimoire extends Iron's lectern/bookshelf tag")

    creative_tabs = (ROOT / "src/main/java/com/ironpatch/ironsspells/registry/ModCreativeTabs.java").read_text(encoding="utf-8")
    equipment_branch = creative_tabs.split("IRONS_EQUIPMENT_TAB.equals(tab)")[1].split(
        "IRONS_MATERIALS_TAB.equals(tab)")[0]
    materials_branch = creative_tabs.split("IRONS_MATERIALS_TAB.equals(tab)")[1]
    check("NAMELESS_GRIMOIRE" not in equipment_branch
          and "NAMELESS_GRIMOIRE" in materials_branch,
          "evoker_spell_book: grimoire is a materials-tab item, not equipment")

    grimoire_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/item/NamelessGrimoire.java").read_text(encoding="utf-8")
    handler_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/event/NamelessGrimoireLecternHandler.java").read_text(encoding="utf-8")
    main_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/IronsSpellsAddenda.java").read_text(encoding="utf-8")
    renderer_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/client/NamelessGrimoireLecternRenderer.java").read_text(encoding="utf-8")
    client_setup_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/client/ClientSetup.java").read_text(encoding="utf-8")
    check("ItemDisplayContext.HEAD" in renderer_source
          and "renderStatic" in renderer_source
          and "vanilla.render" in renderer_source,
          "evoker_spell_book: lectern renders the HEAD open model and delegates other books")
    check("BlockEntityType.LECTERN" in client_setup_source
          and "NamelessGrimoireLecternRenderer" in client_setup_source,
          "evoker_spell_book: client registers the lectern renderer")
    check("implements ILecternPlaceable" in grimoire_source
          and "getPages" in grimoire_source
          and "illageralt" in grimoire_source,
          "evoker_spell_book: grimoire supplies the lectern's unreadable pages")
    check("setBook" in handler_source
          and "resetBookState" in handler_source
          and "placeItemBackInInventory" in handler_source
          and "isShiftKeyDown" in handler_source
          and "setCanceled" in handler_source
          and "NamelessGrimoireLecternHandler" in main_source,
          "evoker_spell_book: sneak-right-click takes the book without opening the UI")
    check("message.irons_spells_addenda.nameless_grimoire.retrieved" not in handler_source
          and "displayClientMessage" in handler_source,
          "evoker_spell_book: taking the book back has no action-bar message")
    check("LecternBlockEntity" in handler_source
          and "message.irons_spells_addenda.nameless_grimoire.unreadable" in handler_source,
          "evoker_spell_book: normal lectern right-click shows the unreadable message")
    prompt_doc = (
        ROOT / "docs" / "art" / "evocation_staff"
        / "gpt_nameless_grimoire_lectern_model_prompt.md"
    )
    check(prompt_doc.is_file(),
          "evoker_spell_book: GPT lectern model description exists")

    lectern_texture = ASSETS / MOD_ID / "textures" / "entity" / "lectern" / "nameless_grimoire.png"
    check(lectern_texture.is_file(), "evoker_spell_book: lectern book texture exists")
    if lectern_texture.is_file():
        with Image.open(lectern_texture) as image:
            check(image.size == (64, 32), f"evoker_spell_book: lectern texture is 64x32 (got {image.size})")
            alpha = image.convert("RGBA").getchannel("A")
            check(alpha.getbbox() is not None, "evoker_spell_book: lectern texture is not empty")


def check_eight_school_achievements():
    """0.4.2: the two challenge advancements and the sixteen school tags.

    Both collections require all eight matching items to be in the player's
    Inventory at the same time.  Each advancement therefore has ONE
    inventory_changed criterion listing all eight school tags.  Vanilla only
    scans the whole Inventory for a criterion with more than one item
    predicate; a single predicate just tests the changed stack.  Curios slots
    are not part of the player Inventory and must not be accepted here.
    """
    schools = ("fire", "ice", "lightning", "holy", "ender", "blood", "evocation", "nature")
    books = load_json(RES / "data" / MOD_ID / "advancement" / "eight_school_books.json") or {}
    staves = load_json(RES / "data" / MOD_ID / "advancement" / "eight_school_staves.json") or {}
    check(books.get("display", {}).get("frame") == "challenge",
          "0.4.2: eight_school_books is a challenge advancement")
    check(staves.get("display", {}).get("frame") == "challenge",
          "0.4.2: eight_school_staves is a challenge advancement")
    check(books.get("parent") == "irons_spellbooks:irons_spellbooks/spell_book_diamond",
          "0.4.2: book collection follows the Enchanted Spell Book advancement")
    check(staves.get("parent") == "irons_spellbooks:irons_spellbooks/staff_artificer",
          "0.4.2: staff collection follows the Artificer's Cane advancement")
    for label, advancement, criterion_id, tag_folder in (
        ("books", books, "all_school_books", "school_books"),
        ("staves", staves, "all_school_staves", "school_staves"),
    ):
        criteria = advancement.get("criteria") or {}
        criterion = criteria.get(criterion_id) if isinstance(criteria, dict) else None
        criterion = criterion if isinstance(criterion, dict) else {}
        conditions = criterion.get("conditions")
        condition_items = conditions.get("items") if isinstance(conditions, dict) else None
        expected_items = [
            {"tag": f"{MOD_ID}:{tag_folder}/{school}"} for school in schools
        ]
        check(isinstance(criteria, dict) and set(criteria) == {criterion_id}
              and criterion.get("trigger") == "minecraft:inventory_changed"
              and condition_items == expected_items,
              f"0.4.2: {label} use one inventory_changed criterion listing all eight {tag_folder} tags")
        check(advancement.get("requirements") == [[criterion_id]],
              f"0.4.2: {label} require the single all-schools inventory criterion")
        check("curios:equip_curio" not in json.dumps(advancement),
              f"0.4.2: {label} do not accept equipped Curios items")
    for school in schools:
        book_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "school_books" / f"{school}.json") or {}
        staff_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "school_staves" / f"{school}.json") or {}
        check(book_tag.get("replace") is False and bool(book_tag.get("values")),
              f"0.4.2: {school} book tag exists")
        check(staff_tag.get("replace") is False and bool(staff_tag.get("values")),
              f"0.4.2: {school} staff tag exists")
    expected_titles = {
        "zh_cn": ("魔法图书馆", "万法皆通"),
        "en_us": ("Magic Library", "Master of All Magic"),
    }
    expected_descriptions = {
        "zh_cn": (
            "在物品栏内同时集齐八种属性的法术书。",
            "在物品栏内同时集齐八种属性的法杖。",
        ),
        "en_us": (
            "Have one spell book from each of the eight schools in your inventory at the same time.",
            "Have one staff from each of the eight schools in your inventory at the same time.",
        ),
    }
    for lang_code in ("zh_cn", "en_us"):
        lang = load_json(ASSETS / MOD_ID / "lang" / f"{lang_code}.json") or {}
        check(f"advancements.{MOD_ID}.eight_school_books.title" in lang
              and f"advancements.{MOD_ID}.eight_school_books.description" in lang
              and f"advancements.{MOD_ID}.eight_school_staves.title" in lang
              and f"advancements.{MOD_ID}.eight_school_staves.description" in lang,
              f"0.4.2: {lang_code} has both challenge names/descriptions")
        check(lang.get(f"advancements.{MOD_ID}.eight_school_books.title") == expected_titles[lang_code][0]
              and lang.get(f"advancements.{MOD_ID}.eight_school_staves.title") == expected_titles[lang_code][1],
              f"0.4.2: {lang_code} uses the final challenge names")
        check(lang.get(f"advancements.{MOD_ID}.eight_school_books.description") == expected_descriptions[lang_code][0]
              and lang.get(f"advancements.{MOD_ID}.eight_school_staves.description") == expected_descriptions[lang_code][1],
              f"0.4.2: {lang_code} says all eight items must be in the inventory at once")
    promotion = ROOT / "docs" / "achievements" / "0.4.2_eight_school_collections.md"
    check(promotion.is_file(), "0.4.2: eight-school development plan exists")


def main() -> int:
    # ---------------------------------------------------------- JSON files --
    json_files = sorted(RES.rglob("*.json"))
    for path in json_files:
        if load_json(path) is None:
            continue
    print(f"[ok]   {len(json_files)} JSON files parse")

    # ------------------------------------------------------------ metadata --
    pack = load_json(RES / "pack.mcmeta") or {}
    check(pack.get("pack", {}).get("pack_format") == 34, "pack.mcmeta uses pack_format 34 (MC 1.21.1)")

    toml = (RES / "META-INF" / "neoforge.mods.toml").read_text(encoding="utf-8")
    for required in ('modId = "${mod_id}"', '${mod_version}', 'irons_spellbooks', 'curios'):
        check(required in toml, f"neoforge.mods.toml contains {required!r}")
    check("mod_version=1.2.0-beta-2" in (ROOT / "gradle.properties").read_text(encoding="utf-8").splitlines(),
          "gradle.properties sets the preview version to 1.2.0-beta-2")
    check('versionRange = "[1.21.1-3.16.5,)"' in toml,
          "neoforge.mods.toml requires Iron's Spells 1.21.1-3.16.5 or later")

    original_jars = sorted((ROOT / "libs").glob("*irons_spellbooks*.jar"))
    check(bool(original_jars), "original Iron's Spells jar is available in libs/")
    check(len(original_jars) == 1,
          "libs/ contains exactly one Iron's Spells jar (no mixed 3.x/4.x compile classpath)")
    skill_jars = sorted((ROOT / "libs").glob("skillcasting-*.jar"))
    check(any(j.name.startswith("skillcasting-1.21.1-1.") for j in skill_jars),
          "Skillcasting 1.0.x jar is available for the 4.x compile classpath")
    original = zipfile.ZipFile(original_jars[0]) if original_jars else None

    # ----------------------------------------------------------- item models --
    gui_textures: dict[str, Path] = {}
    atlas_textures: dict[str, Path] = {}
    for item_id, (gui_ref, atlas_ref) in BOOK_VISUALS.items():
        item_model_path = ASSETS / MOD_ID / "models" / "item" / f"{item_id}.json"
        item_model = load_json(item_model_path) or {}
        check(item_model.get("loader") == "neoforge:separate_transforms",
              f"{item_id}: uses neoforge:separate_transforms")
        check(item_model.get("parent") == "minecraft:item/handheld",
              f"{item_id}: has the original handheld parent")
        perspectives = item_model.get("perspectives", {})
        gui = perspectives.get("gui", {})
        check(gui.get("parent") in ("item/generated", "minecraft:item/generated"),
              f"{item_id}: GUI perspective is a flat generated model")
        check(gui.get("textures", {}).get("layer0") == gui_ref, f"{item_id}: GUI uses its own icon")
        gui_tex = texture_path(gui.get("textures", {}).get("layer0", ""))
        check(gui_tex.is_file(), f"{item_id}: GUI texture exists ({gui_tex.relative_to(RES)})")
        gui_textures[item_id] = gui_tex

        base = item_model.get("base", {})
        views = [("base", base, BASE_TEMPLATE)]
        if item_id in TOMES:
            views.append(("head", perspectives.get("head", {}), OPEN_TEMPLATE))
        elif item_id == GRIMOIRE:
            check(set(perspectives) == {"gui", "head"}
                  and perspectives.get("head") == {"parent": GRIMOIRE_OPEN_REF},
                  f"{item_id}: HEAD uses its independent lectern model")
        else:
            check(set(perspectives) == {"gui"}, f"{item_id}: every non-GUI view uses the closed book")
        for label, model, parent in views:
            check(model.get("parent") == parent, f"{item_id}: {label} uses Iron's {parent.split('/')[-1]}")
            textures = model.get("textures", {})
            check(textures.get("book") == atlas_ref and textures.get("particle") == atlas_ref,
                  f"{item_id}: {label} book and particle use its own atlas")
        atlas_tex = texture_path(atlas_ref)
        check(atlas_tex.is_file(), f"{item_id}: model atlas texture exists ({atlas_tex.relative_to(RES)})")
        atlas_textures[item_id] = atlas_tex

    # ------------------------------------------------------- 3D model checks --
    for item_id, atlas_tex in atlas_textures.items():
        if atlas_tex.is_file():
            with Image.open(atlas_tex) as img:
                atlas_size = img.size
            check(atlas_size == (64, 64), f"{item_id}: model atlas is 64x64 (got {atlas_size})")

    if original is not None:
        with original:
            check(b"Implementation-Version: 1.21.1-4.0.1" in original.read("META-INF/MANIFEST.MF").splitlines(),
                  "local Iron's Spells jar matches the 1.21.1-4.0.1 compile target")
            for template_ref, element_count in ((BASE_TEMPLATE, 4), (OPEN_TEMPLATE, 6)):
                template, faces = template_faces(original, template_ref)
                model_path = template_ref.split(":")[1]
                check(template is not None, f"original jar contains {model_path}.json")
                if template is None:
                    continue
                if template_ref == OPEN_TEMPLATE:
                    check_grimoire_open(template, faces)
                check(template.get("texture_size") == [64, 64], f"{model_path} uses 64x64 UVs")
                check(len(template.get("elements", [])) == element_count,
                      f"{model_path} has {element_count} book elements")
                check(bool(faces) and all(face.get("texture") == "#book" for face in faces),
                      f"{model_path} faces use the book texture")
                check(bool(faces) and all(
                    isinstance(face.get("uv"), list) and len(face["uv"]) == 4
                    and all(isinstance(value, (int, float)) and 0 <= value <= 16 for value in face["uv"])
                    for face in faces
                ), f"{model_path} UVs fit the texture atlas")
                # Check only the templates used by each item.
                for item_id, atlas_tex in atlas_textures.items():
                    if template_ref == OPEN_TEMPLATE and item_id not in TOMES:
                        continue
                    if not atlas_tex.is_file():
                        continue
                    with Image.open(atlas_tex) as atlas:
                        alpha = atlas.convert("RGBA").getchannel("A")
                    uncovered = 0
                    for face in faces:
                        uv = face.get("uv")
                        if not (isinstance(uv, list) and len(uv) == 4):
                            continue
                        x1, x2 = sorted((round(uv[0] * 4), round(uv[2] * 4)))
                        y1, y2 = sorted((round(uv[1] * 4), round(uv[3] * 4)))
                        if x1 < x2 and y1 < y2 and alpha.crop((x1, y1, x2, y2)).getextrema()[0] < 255:
                            uncovered += 1
                    check(uncovered == 0, f"{item_id}: covers all {model_path} faces ({uncovered} uncovered)")

    # --------------------------------------------------------- Holy Cross ----
    holy_model_path = ASSETS / MOD_ID / "models" / "item" / f"{HOLY_CROSS}.json"
    holy_model = load_json(holy_model_path) or {}
    check_evocation_staff(holy_model.get("display", {}))
    check_high_seal()
    check_void_echo()
    check_crimson_metal_ingot()
    check_evoker_spell_book_recipe()
    check_eight_school_achievements()
    check_addenda_advancements()
    check_thunder_crown_tuning()
    check(holy_model.get("texture_size") == [32, 32], "holy_cross: model declares a 32x32 texture")
    check(holy_model.get("gui_light") == "front", "holy_cross: GUI light is front (Iron's staff style)")
    check(holy_model.get("textures", {}).get("0") == HOLY_CROSS_TEXTURE_REF,
          "holy_cross: model uses its own texture")
    check(holy_model.get("textures", {}).get("particle") == HOLY_CROSS_TEXTURE_REF,
          "holy_cross: particle texture is its own texture")
    elements = holy_model.get("elements", [])
    check(len(elements) >= 30, f"holy_cross: model has a full ornamental build ({len(elements)} elements)")
    geometry_ok = True
    uv_ok = True
    faces_ok = True
    expected_faces = {"north", "south", "east", "west", "up", "down"}
    for element in elements:
        low, high = element.get("from"), element.get("to")
        if not (isinstance(low, list) and isinstance(high, list) and all(a < b for a, b in zip(low, high))):
            geometry_ok = False
        faces = element.get("faces", {})
        if set(faces) != expected_faces:
            faces_ok = False
        for face in faces.values():
            uv = face.get("uv")
            if not (isinstance(uv, list) and len(uv) == 4 and all(0 <= value <= 16 for value in uv)):
                uv_ok = False
            if face.get("texture") != "#0":
                faces_ok = False
    check(geometry_ok, "holy_cross: every element has a positive-size box")
    check(faces_ok, "holy_cross: every element has all six faces on texture #0")
    check(uv_ok, "holy_cross: all UVs fit the 16-unit texture grid")
    check(
        all(
            isinstance(element.get("from"), list)
            and all(MODEL_MIN_EXTENT <= value <= MODEL_MAX_EXTENT
                    for value in element["from"] + element["to"])
            for element in elements
        ),
        "holy_cross: all element boxes stay inside vanilla's [-16, 32] limits",
    )
    check(
        all(
            element.get("rotation") is None
            or element["rotation"].get("angle") in MODEL_ALLOWED_ANGLES
            for element in elements
        ),
        "holy_cross: every element rotation is one of -45/-22.5/0/22.5/45 (vanilla model rule)",
    )
    check(any(element.get("name") == "gem_body" for element in elements),
          "holy_cross: model has the emerald gem")
    gem = next((element for element in elements if element.get("name") == "gem_body"), None)
    check(
        gem is not None
        and gem["from"][0] < 8 < gem["to"][0]
        and gem["from"][1] < 18.25 < gem["to"][1]
        and gem["from"][2] < 7.5 and gem["to"][2] > 8.5,
        "holy_cross: emerald is set through the crossing of the cross",
    )
    check(any(element.get("name") == "finial_top" for element in elements),
          "holy_cross: model has the top diamond finial")
    check(any(element.get("name") == "cross_arm" for element in elements)
          and any(element.get("name") == "cross_high" for element in elements),
          "holy_cross: model has the Latin cross beams")
    check(any(element.get("name", "").startswith("finial_") for element in elements),
          "holy_cross: model has the arm finials")

    holy_tex = texture_path(HOLY_CROSS_TEXTURE_REF)
    check(holy_tex.is_file(), f"holy_cross: item texture exists ({holy_tex.relative_to(RES)})")
    if holy_tex.is_file():
        with Image.open(holy_tex) as img:
            check(img.size == (32, 32), f"holy_cross: item texture is 32x32 (got {img.size})")
            check(img.convert("RGBA").getchannel("A").getextrema() == (255, 255),
                  "holy_cross: item texture is fully opaque")

    # ------------------------------------------------------ 0.2.1 materials --
    for material in (HOLY_GOLD_INGOT, GOLDEN_CROSS):
        material_model_path = ASSETS / MOD_ID / "models" / "item" / f"{material}.json"
        material_model = load_json(material_model_path) or {}
        check(material_model.get("parent") == "minecraft:item/generated",
              f"{material}: model uses item/generated")
        check(material_model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/{material}",
              f"{material}: model uses its own layer0 texture")
        material_tex_path = texture_path(f"{MOD_ID}:item/{material}")
        check(material_tex_path.is_file(), f"{material}: icon texture exists")
        if material_tex_path.is_file():
            with Image.open(material_tex_path) as img:
                check(img.size == (16, 16), f"{material}: icon is 16x16 (got {img.size})")
                check(img.convert("RGBA").getchannel("A").getextrema()[0] == 0,
                      f"{material}: icon has a transparent background")
                if material == GOLDEN_CROSS:
                    bbox = img.convert("RGBA").getbbox()
                    check(
                        bbox is not None
                        and bbox[2] - bbox[0] >= 12
                        and bbox[3] - bbox[1] >= 14,
                        "golden_cross: icon shows a large cross head (opaque bbox >= 12x14)",
                    )
                    alpha = img.convert("RGBA").getchannel("A")
                    symmetric = all(
                        alpha.getpixel((x, y)) == alpha.getpixel((15 - x, y))
                        for x in range(8)
                        for y in range(16)
                    )
                    check(symmetric, "golden_cross: silhouette is left/right symmetric")

    candidate_a = (
        ROOT / "docs" / "art" / "holy_gold_ingot_candidates"
        / "holy_gold_ingot_candidate_a.png"
    )
    candidate_a_preview = (
        ROOT / "docs" / "art" / "holy_gold_ingot_candidates"
        / "holy_gold_ingot_candidate_a_preview.png"
    )
    holy_gold_tex = texture_path(f"{MOD_ID}:item/{HOLY_GOLD_INGOT}")
    holy_gold_preview = ROOT / "docs" / "preview" / f"{HOLY_GOLD_INGOT}_icon.png"
    if candidate_a.is_file() and holy_gold_tex.is_file():
        with Image.open(candidate_a) as expected, Image.open(holy_gold_tex) as shipped:
            check(
                expected.size == shipped.size == (16, 16)
                and expected.convert("RGBA").tobytes() == shipped.convert("RGBA").tobytes(),
                "holy_gold_ingot: shipped icon matches candidate A (Faceted Holy Light) pixel-for-pixel",
            )
            colours = {colour for _, colour in shipped.convert("RGBA").getcolors(256)}
            opaque_colours = {colour for colour in colours if colour[3] > 0}
            check(
                len(opaque_colours) == 96
                and (255, 229, 148, 255) in colours
                and (255, 251, 236, 255) in colours
                and (238, 190, 83, 255) in colours
                and (87, 155, 226, 255) in colours
                and (212, 159, 234, 255) in colours
                and (167, 178, 243, 255) in colours,
                "holy_gold_ingot: candidate A has 96 opaque colours with the gold-to-amethyst-to-arcane-blue sheen",
            )
    if candidate_a_preview.is_file() and holy_gold_preview.is_file():
        with Image.open(candidate_a_preview) as expected, Image.open(holy_gold_preview) as shipped:
            check(
                expected.size == shipped.size == (256, 256)
                and expected.convert("RGBA").tobytes() == shipped.convert("RGBA").tobytes(),
                "holy_gold_ingot: preview matches candidate A preview pixel-for-pixel",
            )

    # -------------------------------------------------------- 0.2.2 wreaths --
    for wreath in (WREATH, MAGIC_WREATH):
        model_path = ASSETS / MOD_ID / "models" / "item" / f"{wreath}.json"
        model = load_json(model_path) or {}
        check(model.get("parent") == "minecraft:item/generated",
              f"{wreath}: model uses item/generated")
        check(model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/{wreath}",
              f"{wreath}: model uses its own layer0 texture")
        icon_path = texture_path(f"{MOD_ID}:item/{wreath}")
        check(icon_path.is_file(), f"{wreath}: icon texture exists")
        if icon_path.is_file():
            with Image.open(icon_path) as img:
                check(img.size == (16, 16), f"{wreath}: icon is 16x16 (got {img.size})")
                check(img.convert("RGBA").getchannel("A").getextrema()[0] == 0,
                      f"{wreath}: icon has a transparent background")

        head_path = ASSETS / MOD_ID / "textures" / "models" / f"{wreath}_head.png"
        check(head_path.is_file(), f"{wreath}: 32x32 head-model texture exists")
        if head_path.is_file():
            with Image.open(head_path) as img:
                check(img.size == (32, 32), f"{wreath}: head-model texture is 32x32 (got {img.size})")
                rgba = img.convert("RGBA")
                alpha = rgba.getchannel("A")
                check(alpha.getextrema()[0] == 0, f"{wreath}: head-model texture has transparent regions")
                check(alpha.crop((0, 0, 16, 16)).getbbox() is not None,
                      f"{wreath}: leaf tile is painted")
                check(alpha.crop((16, 0, 32, 16)).getbbox() is not None,
                      f"{wreath}: lily tile is painted")
                check(alpha.crop((0, 16, 16, 32)).getbbox() is not None,
                      f"{wreath}: cornflower tile is painted")

    # ------------------------------------------------- gleaming gold crown --
    # Initial 1.1.0 headwear pass: Curios-only, no armor, with an icon and a
    # 96x96 head texture that keeps Iron's Tarnished Crown atlas layout.
    crown_model = load_json(
        ASSETS / MOD_ID / "models" / "item" / f"{GLEAMING_GOLD_CROWN}.json") or {}
    check(crown_model.get("parent") == "minecraft:item/generated",
          "gleaming_gold_crown: model uses item/generated")
    check(crown_model.get("textures", {}).get("layer0")
          == f"{MOD_ID}:item/{GLEAMING_GOLD_CROWN}",
          "gleaming_gold_crown: model uses its own layer0 texture")

    crown_icon_path = texture_path(f"{MOD_ID}:item/{GLEAMING_GOLD_CROWN}")
    check(crown_icon_path.is_file(), "gleaming_gold_crown: icon texture exists")
    if crown_icon_path.is_file():
        with Image.open(crown_icon_path) as img:
            check(img.size == (16, 16),
                  f"gleaming_gold_crown: icon is 16x16 (got {img.size})")
            rgba = img.convert("RGBA")
            check(rgba.getchannel("A").getextrema()[0] == 0,
                  "gleaming_gold_crown: icon has a transparent background")
            colors = {color for color in rgba.getdata() if color[3] > 0}
            check(len(colors) >= 7,
                  "gleaming_gold_crown: icon uses a layered gold palette")
            check(any(r >= 240 and g >= 160 and b <= 120 for r, g, b, _ in colors),
                  "gleaming_gold_crown: icon includes bright gold")

    crown_head_path = ASSETS / MOD_ID / "textures" / "models" / f"{GLEAMING_GOLD_CROWN}.png"
    check(crown_head_path.is_file(),
          "gleaming_gold_crown: 96x96 head texture exists")
    if crown_head_path.is_file():
        with Image.open(crown_head_path) as img:
            check(img.size == (96, 96),
                  f"gleaming_gold_crown: head texture is 96x96 (got {img.size})")
            alpha = img.convert("RGBA").getchannel("A")
            check(alpha.getextrema()[0] == 0,
                  "gleaming_gold_crown: head texture has transparent regions")
            for face, origin in (
                    ("inner north", (9, 6)), ("inner east", (0, 6)),
                    ("inner south", (27, 6)), ("inner west", (18, 6)),
                    ("outer north", (45, 6)), ("outer east", (36, 6)),
                    ("outer south", (63, 6)), ("outer west", (54, 6))):
                left, top = origin
                tile = alpha.crop((left, top, left + 9, top + 9))
                check(tile.getbbox() is not None,
                      f"gleaming_gold_crown: {face} tile is painted")

    crown_recipe = load_json(
        RES / "data" / MOD_ID / "recipe" / f"{GLEAMING_GOLD_CROWN}.json") or {}
    check(crown_recipe.get("type") == "minecraft:smithing_transform",
          "gleaming_gold_crown: recipe is a smithing transform")
    check(crown_recipe.get("template", {}).get("item")
          == "irons_spellbooks:arcane_essence",
          "gleaming_gold_crown: template is arcane essence")
    check(crown_recipe.get("base", {}).get("item")
          == "irons_spellbooks:tarnished_helmet",
          "gleaming_gold_crown: base is the Tarnished Crown item id")
    check(crown_recipe.get("addition", {}).get("item") == "minecraft:gold_ingot",
          "gleaming_gold_crown: addition is a gold ingot")
    check(crown_recipe.get("result", {}).get("id")
          == f"{MOD_ID}:{GLEAMING_GOLD_CROWN}",
          "gleaming_gold_crown: result is the addon crown")

    # ------------------------------------- 1.1.0 school crowns (first three) --
    for crown_id, info in SCHOOL_CROWNS.items():
        school_model = load_json(
            ASSETS / MOD_ID / "models" / "item" / f"{crown_id}.json") or {}
        check(school_model.get("parent") == "minecraft:item/generated",
              f"{crown_id}: model uses item/generated")
        check(school_model.get("textures", {}).get("layer0")
              == f"{MOD_ID}:item/{crown_id}",
              f"{crown_id}: model uses its own layer0 texture")

        school_icon_path = texture_path(f"{MOD_ID}:item/{crown_id}")
        check(school_icon_path.is_file(), f"{crown_id}: icon texture exists")
        if school_icon_path.is_file():
            with Image.open(school_icon_path) as img:
                check(img.size == (16, 16),
                      f"{crown_id}: icon is 16x16 (got {img.size})")
                rgba = img.convert("RGBA")
                check(rgba.getchannel("A").getextrema()[0] == 0,
                      f"{crown_id}: icon has a transparent background")
                colors = {color for color in rgba.getdata() if color[3] > 0}
                check(len(colors) >= 7,
                      f"{crown_id}: icon uses the layered crown palette")
                check(info["accent"] in colors,
                      f"{crown_id}: icon carries its material highlight colour")
                check(not (GLEAMING_GOLD_BODY & colors),
                      f"{crown_id}: icon drops the gleaming gold body colours")

        school_head_path = (
            ASSETS / MOD_ID / "textures" / "models" / f"{crown_id}.png")
        check(school_head_path.is_file(),
              f"{crown_id}: 96x96 head texture exists")
        if school_head_path.is_file():
            with Image.open(school_head_path) as img:
                check(img.size == (96, 96),
                      f"{crown_id}: head texture is 96x96 (got {img.size})")
                rgba = img.convert("RGBA")
                alpha = rgba.getchannel("A")
                check(alpha.getextrema()[0] == 0,
                      f"{crown_id}: head texture has transparent regions")
                colors = {color for color in rgba.getdata() if color[3] > 0}
                check(info["accent"] in colors,
                      f"{crown_id}: head texture carries its material highlight colour")
                check(not (GLEAMING_GOLD_BODY & colors),
                      f"{crown_id}: head texture drops the gleaming gold body colours")
                for face, origin in (
                        ("inner north", (9, 6)), ("inner east", (0, 6)),
                        ("inner south", (27, 6)), ("inner west", (18, 6)),
                        ("outer north", (45, 6)), ("outer east", (36, 6)),
                        ("outer south", (63, 6)), ("outer west", (54, 6))):
                    left, top = origin
                    tile = alpha.crop((left, top, left + 9, top + 9))
                    check(tile.getbbox() is not None,
                          f"{crown_id}: {face} tile is painted")

        school_recipe = load_json(
            RES / "data" / MOD_ID / "recipe" / f"{crown_id}.json") or {}
        check(school_recipe.get("type") == "minecraft:smithing_transform",
              f"{crown_id}: recipe is a smithing transform")
        check(school_recipe.get("template", {}).get("item") == info["rune"],
              f"{crown_id}: template is the school rune")
        check(school_recipe.get("base", {}).get("item")
              == f"{MOD_ID}:{GLEAMING_GOLD_CROWN}",
              f"{crown_id}: base is the gleaming gold crown")
        check(school_recipe.get("addition", {}).get("item") == info["material"],
              f"{crown_id}: addition is the school material")
        check(school_recipe.get("result", {}).get("id")
              == f"{MOD_ID}:{crown_id}",
              f"{crown_id}: result is the school crown")

    # ----------------------------------------- 1.1.0 holy crown reputation mixin --
    mixin_config = load_json(RES / "irons_spells_addenda.mixins.json") or {}
    check(mixin_config.get("required") is True,
          "mixin config is required")
    check(mixin_config.get("package") == "com.ironpatch.ironsspells.mixin",
          "mixin config uses the addon mixin package")
    check("VillagerReputationMixin" in mixin_config.get("mixins", []),
          "mixin config registers VillagerReputationMixin")
    check(mixin_config.get("compatibilityLevel") == "JAVA_21",
          "mixin config targets Java 21")

    # ------------------------------------------ 0.3.1 code-driven Wreath Staff --
    # Since 0.3.1 the staff is code-driven: the item JSON is a builtin/entity
    # shell, the static body is a baked sub-model registered in ClientSetup, and
    # the ring crystal is a ModelPart layer drawn full-bright by the BEWLR.
    staff_model_path = ASSETS / MOD_ID / "models" / "item" / f"{WREATH_STAFF}.json"
    staff_model = load_json(staff_model_path) or {}
    check(staff_model.get("parent") == "builtin/entity",
          "wreath_staff: item shell uses parent builtin/entity")
    check("elements" not in staff_model and "textures" not in staff_model,
          "wreath_staff: item shell carries no geometry or texture of its own")
    staff_display = staff_model.get("display", {})
    iron_hand = {
        "thirdperson_righthand": {"translation": [0, 3, 1.25]},
        "thirdperson_lefthand": {"translation": [0, 3, 1.25]},
        "firstperson_righthand": {"translation": [1.5, 0, -2.75]},
        "firstperson_lefthand": {"translation": [1.5, 0, -2.75]},
    }
    check(all(staff_display.get(slot) == value for slot, value in iron_hand.items()),
          "wreath_staff: hand poses reuse Iron's own staff transforms")
    gui = staff_display.get("gui", {})
    check(gui.get("scale") == [0.58, 0.58, 0.58],
          "wreath_staff: GUI scale matches Iron's staves / Holy Cross framing")
    check(gui.get("rotation") == [0.0, 0.0, -35.0],
          "wreath_staff: GUI keeps the authored in-plane tilt")
    check(
        staff_display.get("ground")
        == {
            "rotation": [0, 0, -45],
            "translation": [1, 6.25, 0],
            "scale": [0.5, 0.5, 0.5],
        },
        "wreath_staff: ground pose uses the 3.16.5 diagonal staff preset",
    )

    body_model_path = ASSETS / MOD_ID / "models" / "item" / "wreath_staff_body.json"
    body_model = load_json(body_model_path) or {}
    check(body_model.get("texture_size") == [128, 128],
          "wreath_staff: body declares the generated 128x128 atlas")
    check(body_model.get("gui_light") == "front",
          "wreath_staff: body GUI light is front (Iron's staff style)")
    check(body_model.get("textures", {}).get("0") == WREATH_BODY_TEXTURE_REF,
          "wreath_staff: body uses its own atlas")
    body_elements = body_model.get("elements", [])
    check(len(body_elements) >= 100,
          f"wreath_staff: generated body geometry is present ({len(body_elements)} elements)")
    check(len(body_elements) <= 220,
          f"wreath_staff: body element budget kept ({len(body_elements)} elements)")
    body_geometry_ok = body_faces_ok = body_uv_ok = body_bounds_ok = body_rotation_ok = True
    box_count = plane_count = 0
    for element in body_elements:
        low, high = element.get("from"), element.get("to")
        if not (isinstance(low, list) and isinstance(high, list)
                and all(a <= b for a, b in zip(low, high))
                and any(a < b for a, b in zip(low, high))):
            body_geometry_ok = False
        if not (isinstance(low, list) and isinstance(high, list)
                and all(MODEL_MIN_EXTENT <= value <= MODEL_MAX_EXTENT for value in low + high)):
            body_bounds_ok = False
        rotation = element.get("rotation")
        if rotation is not None and rotation.get("angle") not in MODEL_ALLOWED_ANGLES:
            body_rotation_ok = False
        faces = element.get("faces", {})
        if not faces or not set(faces).issubset(FACE_NAMES):
            body_faces_ok = False
        for face in faces.values():
            uv = face.get("uv")
            if not (isinstance(uv, list) and len(uv) == 4 and all(0 <= value <= 16 for value in uv)):
                body_uv_ok = False
            if face.get("texture") != "#0":
                body_faces_ok = False
            if face.get("rotation", 0) not in (0, 90, 180, 270):
                body_faces_ok = False
        if set(faces) == FACE_NAMES:
            box_count += 1
        elif set(faces) == {"north", "south"}:
            plane_count += 1
    check(body_geometry_ok, "wreath_staff: every body element is a non-degenerate box or plane")
    check(body_bounds_ok,
          "wreath_staff: body boxes stay inside vanilla's [-16, 32] limits")
    check(body_rotation_ok,
          "wreath_staff: body rotations are -45/-22.5/0/22.5/45 only")
    check(body_faces_ok, "wreath_staff: body faces use texture #0 and known directions")
    check(body_uv_ok, "wreath_staff: body UVs fit the 16-unit texture grid")
    check(box_count >= 60, f"wreath_staff: box geometry present ({box_count} boxes)")
    check(plane_count >= 20, f"wreath_staff: sprite planes present ({plane_count} planes)")

    body_names = [element.get("name", "") for element in body_elements]
    for prefix, minimum in (("wood_", 20), ("vine_", 40), ("flower_", 8),
                            ("leaf_", 12)):
        check(sum(1 for name in body_names if name.startswith(prefix)) >= minimum,
              f"wreath_staff: generated '{prefix}' parts are present")

    moss_present = sum(name.startswith("moss_") for name in body_names) >= 2
    body_tex = texture_path(WREATH_BODY_TEXTURE_REF)
    check(body_tex.is_file(), f"wreath_staff: body atlas exists ({body_tex.relative_to(RES)})")
    if body_tex.is_file():
        with Image.open(body_tex) as img:
            check(img.size == (128, 128), f"wreath_staff: body atlas is 128x128 (got {img.size})")
            alpha = img.convert("RGBA").getchannel("A")
            check(alpha.getextrema()[0] == 0,
                  "wreath_staff: body atlas keeps transparent sprite areas")
            check(alpha.getextrema()[1] == 255,
                  "wreath_staff: body atlas has opaque material tiles")
            moss_present = moss_present or has_painted_shaft_moss(img)
    check(moss_present, "wreath_staff: at least two moss tufts or two painted bark patches")

    crystal_tex = texture_path(WREATH_CRYSTAL_TEXTURE_REF)
    check(crystal_tex.is_file(),
          f"wreath_staff: crystal atlas exists ({crystal_tex.relative_to(RES)})")
    if crystal_tex.is_file():
        with Image.open(crystal_tex) as img:
            check(img.size == (64, 64),
                  f"wreath_staff: faceted crystal atlas is 64x64 (got {img.size})")
            alpha = img.convert("RGBA").getchannel("A")
            check(alpha.getextrema() == (255, 255),
                  "wreath_staff: crystal facets are opaque through the full UV range")

    client_dir = ROOT / "src/main/java/com/ironpatch/ironsspells"
    for relative in (
        "client/WreathStaffRenderer.java",
        "client/WreathStaffCrystalModel.java",
        "client/WreathStaffCrystalMesh.java",
        "client/WreathStaffClientExtensions.java",
    ):
        check((client_dir / relative).is_file(), f"wreath_staff: {relative} exists")
    renderer_source = (client_dir / "client/WreathStaffRenderer.java").read_text(encoding="utf-8")
    check("wreath_staff_body" in renderer_source and "WreathStaffCrystalModel" in renderer_source,
          "wreath_staff: renderer combines the baked body and the crystal layer")
    check("pose.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT)" in renderer_source,
          "wreath_staff: renderer converts local mesh vertices to blocks")
    check("MODEL_UNIT = 1.0F / 16.0F" in renderer_source
          and "CRYSTAL_X * MODEL_UNIT" in renderer_source,
          "wreath_staff: crystal placement converts model units to block units")

    # -------------------------------------------------- 0.3.1 Sakura Staff --
    model_dir = ASSETS / MOD_ID / "models" / "item"
    sakura_shell = load_json(model_dir / f"{SAKURA_STAFF}.json") or {}
    check(sakura_shell == {"parent": f"{MOD_ID}:item/{WREATH_STAFF}"},
          "sakura_staff: inherits the Wreath Staff entity shell and all display transforms")
    sakura_body = load_json(model_dir / f"{SAKURA_STAFF}_body.json") or {}
    sakura_body_ref = f"{MOD_ID}:item/{SAKURA_STAFF}_body"
    check(sakura_body == {"parent": f"{MOD_ID}:item/{WREATH_STAFF}_body",
                          "textures": {"0": sakura_body_ref, "particle": "#0"}},
          "sakura_staff: inherits the complete baked body and overrides its material")
    for suffix, original, expected_size in (("body", body_tex, (128, 128)),
                                            ("crystal", crystal_tex, (64, 64))):
        sakura_tex = texture_path(f"{MOD_ID}:item/{SAKURA_STAFF}_{suffix}")
        check(sakura_tex.is_file(), f"sakura_staff: {suffix} texture exists")
        if sakura_tex.is_file() and original.is_file():
            with Image.open(sakura_tex) as skin_image, Image.open(original) as source_image:
                skin = skin_image.convert("RGBA")
                source = source_image.convert("RGBA")
                check(skin.size == expected_size == source.size,
                      f"sakura_staff: {suffix} uses the shared UV layout at {expected_size}")
                check(skin.getchannel("A").tobytes() == source.getchannel("A").tobytes(),
                      f"sakura_staff: {suffix} preserves the source silhouette and cutouts")
                check(skin.convert("RGB").tobytes() != source.convert("RGB").tobytes(),
                      f"sakura_staff: {suffix} has its own palette")

    if original_jars:
        with zipfile.ZipFile(original_jars[0]) as iron_jar:
            if IRON_STAFF_MODEL in iron_jar.namelist():
                iron_staff = json.loads(iron_jar.read(IRON_STAFF_MODEL))
                for perspective in (
                    "thirdperson_righthand", "thirdperson_lefthand",
                    "firstperson_righthand", "firstperson_lefthand",
                    "ground", "gui", "fixed",
                ):
                    check(
                        holy_model.get("display", {}).get(perspective)
                        == iron_staff.get("display", {}).get(perspective),
                        f"holy_cross: {perspective} transform matches Iron's ice_staff",
                    )
            else:
                check(False, f"original jar contains {IRON_STAFF_MODEL}")
            for lang_code in ("en_us", "zh_cn"):
                iron_lang = json.loads(iron_jar.read(f"assets/irons_spellbooks/lang/{lang_code}.json"))
                check("tooltip.irons_spellbooks.enhance_spell_level" in iron_lang,
                      f"original jar {lang_code} has Iron's affinity level tooltip key")
                check("item.irons_spellbooks.graybeard_staff" in iron_lang,
                      f"original jar {lang_code} has the Graybeard Staff used by the recipe")

    # ------------------------------------------------------------- textures --
    for item_id, gui_tex in gui_textures.items():
        if gui_tex.is_file():
            with Image.open(gui_tex) as img:
                check(img.size == (16, 16), f"{item_id}: icon is 16x16 (got {img.size})")
                if item_id == GRIMOIRE:
                    alpha = img.convert("RGBA").getchannel("A")
                    check(set(alpha.getdata()) == {0, 255}, f"{item_id}: icon has hard cutout edges")
    logo = RES / "logo.png"
    if logo.is_file():
        with Image.open(logo) as img:
            check(img.size == (128, 128), f"logo is 128x128 (got {img.size})")

    # ---------------------------------------------------------------- lang ---
    en = load_json(ASSETS / MOD_ID / "lang" / "en_us.json") or {}
    zh = load_json(ASSETS / MOD_ID / "lang" / "zh_cn.json") or {}
    check_cauldron_resources(en, zh)
    for item_id in TOMES:
        check(en.get(f"item.{MOD_ID}.{item_id}"), f"en_us has a name for {item_id}")
        check(zh.get(f"item.{MOD_ID}.{item_id}"), f"zh_cn has a name for {item_id}")
    check(zh.get(f"item.{MOD_ID}.copper_tome") == "铜壳书卷", "zh_cn copper tome name is 铜壳书卷")
    check(zh.get(f"item.{MOD_ID}.thunder_spell_book") == "雷霆卷册", "zh_cn thunder tome name is 雷霆卷册")
    check(en.get(f"item.{MOD_ID}.{HOLY_CROSS}") == "Holy Cross", "en_us holy cross name is Holy Cross")
    check(zh.get(f"item.{MOD_ID}.{HOLY_CROSS}") == "神圣十字", "zh_cn holy cross name is 神圣十字")
    check(en.get(f"item.{MOD_ID}.{HOLY_GOLD_INGOT}") == "Holy Gold Ingot",
          "en_us holy gold ingot name is Holy Gold Ingot")
    check(zh.get(f"item.{MOD_ID}.{HOLY_GOLD_INGOT}") == "神圣金锭",
          "zh_cn holy gold ingot name is 神圣金锭")
    check(en.get(f"item.{MOD_ID}.{GOLDEN_CROSS}") == "Golden Cross",
          "en_us golden cross name is Golden Cross")
    check(zh.get(f"item.{MOD_ID}.{GOLDEN_CROSS}") == "黄金十字架",
          "zh_cn golden cross name is 黄金十字架")
    check(en.get(f"item.{MOD_ID}.{GLEAMING_GOLD_CROWN}") == "Gleaming Gold Crown",
          "en_us gleaming gold crown name is Gleaming Gold Crown")
    check(zh.get(f"item.{MOD_ID}.{GLEAMING_GOLD_CROWN}") == "闪耀金冠",
          "zh_cn gleaming gold crown name is 闪耀金冠")
    for crown_id, info in SCHOOL_CROWNS.items():
        check(en.get(f"item.{MOD_ID}.{crown_id}") == info["en"],
              f"en_us {crown_id} name is {info['en']}")
        check(zh.get(f"item.{MOD_ID}.{crown_id}") == info["zh"],
              f"zh_cn {crown_id} name is {info['zh']}")
        check(en.get(f"tooltip.{MOD_ID}.{crown_id}.effect")
              and zh.get(f"tooltip.{MOD_ID}.{crown_id}.effect"),
              f"{crown_id}: effect tooltip is translated")
    check(en.get(f"attribute.name.{MOD_ID}.villager_reputation") == "Villager Reputation"
          and zh.get(f"attribute.name.{MOD_ID}.villager_reputation") == "村民声望",
          "villager reputation attribute is translated")
    check(f"message.{MOD_ID}.watcher_crown.saved" in en
          and f"message.{MOD_ID}.watcher_crown.saved" in zh,
          "watcher crown rescue message is translated")
    check(en.get(f"item.{MOD_ID}.{WREATH}") == "Wreath", "en_us wreath name is Wreath")
    check(zh.get(f"item.{MOD_ID}.{WREATH}") == "花环", "zh_cn wreath name is 花环")
    check(en.get(f"item.{MOD_ID}.{MAGIC_WREATH}") == "Magic Wreath",
          "en_us magic wreath name is Magic Wreath")
    check(zh.get(f"item.{MOD_ID}.{MAGIC_WREATH}") == "魔法花环",
          "zh_cn magic wreath name is 魔法花环")
    check(en.get(f"item.{MOD_ID}.{WREATH_STAFF}") == "Wreath Staff",
          "en_us wreath staff name is Wreath Staff")
    check(zh.get(f"item.{MOD_ID}.{WREATH_STAFF}") == "花环手杖",
          "zh_cn wreath staff name is 花环手杖")
    check(en.get(f"tooltip.{MOD_ID}.{HOLY_CROSS}.desc") and zh.get(f"tooltip.{MOD_ID}.{HOLY_CROSS}.desc"),
          "holy cross tooltip is translated")
    check(en.get(f"tooltip.{MOD_ID}.{WREATH_STAFF}.desc")
          and zh.get(f"tooltip.{MOD_ID}.{WREATH_STAFF}.desc"),
          "wreath staff tooltip is translated")
    check(en.get(f"item.{MOD_ID}.{SAKURA_STAFF}") == "Falling Cherry Blossom Staff",
          "en_us sakura staff name is Falling Cherry Blossom Staff")
    check(zh.get(f"item.{MOD_ID}.{SAKURA_STAFF}") == "落樱手杖",
          "zh_cn sakura staff name is 落樱手杖")
    check(en.get(f"tooltip.{MOD_ID}.{SAKURA_STAFF}.desc")
          and zh.get(f"tooltip.{MOD_ID}.{SAKURA_STAFF}.desc"),
          "sakura staff tooltip is translated")
    check(en.get(f"tooltip.{MOD_ID}.copper_tome.hint") and zh.get(f"tooltip.{MOD_ID}.copper_tome.hint"),
          "copper tome hint is translated")
    check(en.get(f"itemGroup.{MOD_ID}") and zh.get(f"itemGroup.{MOD_ID}"), "creative tab title is translated")
    missing_in_zh = set(en) - set(zh)
    missing_in_en = set(zh) - set(en)
    check(not missing_in_zh and not missing_in_en,
          "en_us / zh_cn have identical key sets"
          + (f" (missing zh: {sorted(missing_in_zh)}, missing en: {sorted(missing_in_en)})"
             if missing_in_zh or missing_in_en else ""))

    # -------------------------------------------------------- advancements --
    advancement_dir = RES / "data" / MOD_ID / "advancement"
    advancements = {
        "copper_tome": load_json(advancement_dir / "copper_tome.json") or {},
        "thunder_tome": load_json(advancement_dir / "thunder_tome.json") or {},
        "holy_cross": load_json(advancement_dir / "holy_cross.json") or {},
        "holy_cross_melee": load_json(advancement_dir / "holy_cross_melee.json") or {},
        "holy_cross_divine_smite": load_json(advancement_dir / "holy_cross_divine_smite.json") or {},
        "wreath_staff": load_json(advancement_dir / "wreath_staff.json") or {},
        "sakura_wreath_staff": load_json(advancement_dir / "sakura_wreath_staff.json") or {},
    }
    check(advancements["copper_tome"].get("parent") == "irons_spellbooks:irons_spellbooks/spell_book_iron",
          "copper tome advancement follows Iron's 知识解放 (spell_book_iron)")
    check(advancements["thunder_tome"].get("parent") == f"{MOD_ID}:copper_tome",
          "thunder tome advancement follows the copper tome advancement")
    check(advancements["holy_cross"].get("parent") == "irons_spellbooks:irons_spellbooks/staff_root",
          "holy cross advancement follows Iron's 无魔杖，不巫师 (staff_root)")
    check(advancements["holy_cross_melee"].get("parent") == f"{MOD_ID}:holy_cross",
          "holy cross melee advancement follows 天赐圣瑞")
    check(advancements["holy_cross_divine_smite"].get("parent") == f"{MOD_ID}:holy_cross_melee",
          "Divine Smite challenge follows 近战法师")
    check(advancements["sakura_wreath_staff"].get("parent") == f"{MOD_ID}:{WREATH_STAFF}",
          "sakura staff advancement follows the wreath staff advancement")
    check(advancements["wreath_staff"].get("parent") == "irons_spellbooks:irons_spellbooks/staff_root",
          "wreath staff advancement follows Iron's 无魔杖，不巫师 (staff_root)")
    advancement_icons = {
        "copper_tome": f"{MOD_ID}:copper_tome",
        "thunder_tome": f"{MOD_ID}:thunder_spell_book",
        "holy_cross": f"{MOD_ID}:holy_cross",
        "holy_cross_melee": "minecraft:iron_sword",
        "holy_cross_divine_smite": "irons_spellbooks:holy_rune",
        "wreath_staff": f"{MOD_ID}:wreath_staff",
        "sakura_wreath_staff": f"{MOD_ID}:{SAKURA_STAFF}",
    }
    advancement_frames = {
        "copper_tome": "task",
        "thunder_tome": "goal",
        "holy_cross": "task",
        "holy_cross_melee": "task",
        "holy_cross_divine_smite": "challenge",
        "wreath_staff": "task",
        "sakura_wreath_staff": "task",
    }
    advancement_hidden = {
        "copper_tome": False,
        "thunder_tome": False,
        "holy_cross": False,
        "holy_cross_melee": True,
        "holy_cross_divine_smite": True,
        "wreath_staff": False,
        "sakura_wreath_staff": False,
    }
    for adv_id, adv in advancements.items():
        display = adv.get("display", {})
        icon = display.get("icon", {}).get("id")
        title = display.get("title", {}).get("translate")
        description = display.get("description", {}).get("translate")
        check(icon == advancement_icons[adv_id],
              f"{adv_id} advancement uses the expected icon")
        check(display.get("frame") == advancement_frames[adv_id],
              f"{adv_id} advancement uses the {advancement_frames[adv_id]} frame")
        check(display.get("hidden") == advancement_hidden[adv_id],
              f"{adv_id} advancement hidden flag is {advancement_hidden[adv_id]}")
        check(bool(title) and title in en and title in zh,
              f"{adv_id} advancement title is translated")
        check(bool(description) and description in en and description in zh,
              f"{adv_id} advancement description is translated")
    check(zh.get("advancements.irons_spells_addenda.holy_cross.title") == "天赐圣瑞",
          "zh_cn holy cross advancement title is 天赐圣瑞")
    check(zh.get("advancements.irons_spells_addenda.holy_cross.description") == "用黄金锻造一把沉重的神圣十字架。",
          "zh_cn holy cross advancement description matches the brief")
    check(zh.get("advancements.irons_spells_addenda.holy_cross_melee.title") == "近战法师",
          "zh_cn holy cross melee advancement title is 近战法师")
    check(zh.get("advancements.irons_spells_addenda.holy_cross_melee.description") == "手持神圣十字造成一次近战伤害",
          "zh_cn holy cross melee advancement description matches the brief")
    check(zh.get("advancements.irons_spells_addenda.holy_cross_divine_smite.title") == "物理超度",
          "zh_cn Divine Smite challenge title is 物理超度")
    check(zh.get("advancements.irons_spells_addenda.holy_cross_divine_smite.description") == "使用神圣十字释放神圣打击造成至少80点伤害",
          "zh_cn Divine Smite challenge description matches the brief")
    copper_criteria = advancements["copper_tome"].get("criteria", {}).get("copper_tome", {})
    check(copper_criteria.get("trigger") == "minecraft:inventory_changed",
          "copper tome advancement triggers on obtaining the tome")
    thunder_criteria = advancements["thunder_tome"].get("criteria", {}).get("awakened", {})
    check(thunder_criteria.get("trigger") == "curios:equip_curio",
          "thunder tome advancement triggers when the tome is equipped in a curio slot")
    thunder_conditions = thunder_criteria.get("conditions", {})
    check(thunder_conditions.get("curios:slot", {}).get("slots") == ["spellbook"],
          "thunder tome advancement checks the spellbook curio slot")
    check(thunder_conditions.get("item", {}).get("items") == [f"{MOD_ID}:thunder_spell_book"],
          "thunder tome advancement checks for the Thunder Tome item")
    holy_obtain_criteria = advancements["holy_cross"].get("criteria", {}).get("obtained", {})
    check(holy_obtain_criteria.get("trigger") == "minecraft:inventory_changed",
          "holy cross advancement triggers on obtaining the staff")
    check(
        any(f"{MOD_ID}:holy_cross" in item.get("items", [])
            for item in holy_obtain_criteria.get("conditions", {}).get("items", [])),
        "holy cross advancement checks for the Holy Cross item",
    )
    melee_criteria = advancements["holy_cross_melee"].get("criteria", {}).get("melee", {})
    check(melee_criteria.get("trigger") == f"{MOD_ID}:holy_cross_melee",
          "holy cross melee advancement uses the custom melee criterion")
    smite_criteria = advancements["holy_cross_divine_smite"].get("criteria", {}).get("smite", {})
    check(smite_criteria.get("trigger") == f"{MOD_ID}:divine_smite_80",
          "Divine Smite challenge uses the custom 80-damage criterion")
    wreath_criteria = advancements["wreath_staff"].get("criteria", {}).get("crafted", {})
    check(wreath_criteria.get("trigger") == "minecraft:inventory_changed",
          "wreath staff advancement triggers on obtaining the staff")
    check(
        any(f"{MOD_ID}:{WREATH_STAFF}" in entry.get("items", [])
            for entry in wreath_criteria.get("conditions", {}).get("items", [])),
        "wreath staff advancement checks for the Wreath Staff item",
    )
    check(zh.get("advancements.irons_spells_addenda.wreath_staff.title") == "变出花田的魔法",
          "zh_cn wreath staff advancement title is 变出花田的魔法")
    check(zh.get("advancements.irons_spells_addenda.wreath_staff.description") == "制作一把花环手杖。",
          "zh_cn wreath staff advancement description matches the brief")
    check(en.get("advancements.irons_spells_addenda.wreath_staff.title") == "Magic to Conjure a Flower Field",
          "en_us wreath staff advancement title is translated")
    check(en.get("advancements.irons_spells_addenda.wreath_staff.description") == "Craft a Wreath Staff.",
          "en_us wreath staff advancement description is translated")
    sakura_criteria = advancements["sakura_wreath_staff"].get("criteria", {}).get("crafted", {})
    check(sakura_criteria.get("trigger") == "minecraft:inventory_changed",
          "sakura staff advancement triggers on obtaining the staff")
    check(
        any(f"{MOD_ID}:{SAKURA_STAFF}" in entry.get("items", [])
            for entry in sakura_criteria.get("conditions", {}).get("items", [])),
        "sakura staff advancement checks for the Sakura Staff item",
    )
    check(zh.get("advancements.irons_spells_addenda.sakura_wreath_staff.title") == "秒速五厘米",
          "zh_cn sakura staff advancement title is 秒速五厘米")
    check(zh.get("advancements.irons_spells_addenda.sakura_wreath_staff.description") == "用魔法让花环手杖染上樱花的颜色。",
          "zh_cn sakura staff advancement description matches the brief")
    check(en.get("advancements.irons_spells_addenda.sakura_wreath_staff.title") == "5 Centimeters per Second",
          "en_us sakura staff advancement title is translated")
    check(en.get("advancements.irons_spells_addenda.sakura_wreath_staff.description")
          == "Use magic to dye the Wreath Staff the color of cherry blossoms.",
          "en_us sakura staff advancement description is translated")

    # ---------------------------------------------------------------- tags ---
    tag = load_json(RES / "data" / "curios" / "tags" / "item" / "spellbook.json") or {}
    for item_id in TOMES:
        check(f"{MOD_ID}:{item_id}" in tag.get("values", []), f"curios:spellbook tag contains {item_id}")
    check(tag.get("replace") is False, "curios:spellbook tag merges instead of replacing")
    check(f"{MOD_ID}:{HOLY_CROSS}" not in tag.get("values", []),
          "holy cross is not part of the curios:spellbook tag")

    staff_tag_path = RES / "data" / "irons_spellbooks" / "tags" / "item" / "staff.json"
    staff_tag = load_json(staff_tag_path) or {}
    check(staff_tag.get("replace") is False, "Iron's staff tag merges instead of replacing")
    check(f"{MOD_ID}:{HOLY_CROSS}" in staff_tag.get("values", []),
          "Iron's staff tag contains the Holy Cross")
    check(f"{MOD_ID}:{WREATH_STAFF}" in staff_tag.get("values", []),
          "Iron's staff tag contains the Wreath Staff")
    check(f"{MOD_ID}:{SAKURA_STAFF}" in staff_tag.get("values", []),
          "Iron's staff tag contains the Sakura Staff")

    flower_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "wreath_flowers.json") or {}
    check(flower_tag.get("replace") is False, "wreath_flowers tag merges instead of replacing")
    check(set(flower_tag.get("values", [])) == {"minecraft:cornflower", "minecraft:lily_of_the_valley"},
          "wreath_flowers tag holds the cornflower and the lily of the valley")

    # -------------------------------------------------------------- recipe ---
    recipe = load_json(RES / "data" / MOD_ID / "recipe" / "copper_tome.json") or {}
    check(recipe.get("type") == "minecraft:crafting_shaped", "copper tome recipe is a shaped crafting recipe")
    check(recipe.get("pattern") == ["CCC", "MIM", "CCC"], "copper tome recipe uses the 6-copper / 2-cloth / 1-tome pattern")
    keys = recipe.get("key", {})
    check(keys.get("C", {}).get("item") == "minecraft:copper_ingot", "recipe C = copper ingot")
    check(keys.get("M", {}).get("item") == "irons_spellbooks:magic_cloth", "recipe M = arcane cloth")
    check(keys.get("I", {}).get("item") == "irons_spellbooks:iron_spell_book", "recipe I = Ironbound Tome")
    check(recipe.get("result", {}).get("id") == f"{MOD_ID}:copper_tome", "recipe result is the copper tome")
    check(recipe.get("result", {}).get("count") == 1, "recipe produces one copper tome")

    holy_gold_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{HOLY_GOLD_INGOT}.json") or {}
    check(holy_gold_recipe.get("type") == "minecraft:crafting_shaped",
          "holy gold ingot recipe is a shaped crafting recipe")
    check(holy_gold_recipe.get("pattern") == ["AGA", "GPG", "AGA"],
          "holy gold ingot recipe uses 4 arcane essence / 4 gold / 1 divine pearl")
    holy_gold_keys = holy_gold_recipe.get("key", {})
    check(holy_gold_keys.get("A", {}).get("item") == "irons_spellbooks:arcane_essence",
          "holy gold ingot recipe A = arcane essence")
    check(holy_gold_keys.get("G", {}).get("item") == "minecraft:gold_ingot",
          "holy gold ingot recipe G = gold ingot")
    check(holy_gold_keys.get("P", {}).get("item") == "irons_spellbooks:divine_pearl",
          "holy gold ingot recipe P = divine pearl")
    check(holy_gold_recipe.get("result", {}).get("id") == f"{MOD_ID}:{HOLY_GOLD_INGOT}",
          "holy gold ingot recipe result is the Holy Gold Ingot")
    check(holy_gold_recipe.get("result", {}).get("count") == 1,
          "holy gold ingot recipe produces one ingot")

    golden_cross_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{GOLDEN_CROSS}.json") or {}
    check(golden_cross_recipe.get("type") == "minecraft:crafting_shaped",
          "golden cross recipe is a shaped crafting recipe")
    check(golden_cross_recipe.get("pattern") == [" H ", "HEH", " H "],
          "golden cross recipe uses 4 holy gold ingots around an emerald")
    golden_cross_keys = golden_cross_recipe.get("key", {})
    check(golden_cross_keys.get("H", {}).get("item") == f"{MOD_ID}:{HOLY_GOLD_INGOT}",
          "golden cross recipe H = holy gold ingot")
    check(golden_cross_keys.get("E", {}).get("item") == "minecraft:emerald",
          "golden cross recipe E = emerald")
    check(golden_cross_recipe.get("result", {}).get("id") == f"{MOD_ID}:{GOLDEN_CROSS}",
          "golden cross recipe result is the Golden Cross")
    check(golden_cross_recipe.get("result", {}).get("count") == 1,
          "golden cross recipe produces one cross")

    holy_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{HOLY_CROSS}.json") or {}
    check(holy_recipe.get("type") == "minecraft:crafting_shaped", "holy cross recipe is a shaped crafting recipe")
    check(holy_recipe.get("pattern") == [" HC", " LH", "L  "],
          "holy cross recipe uses the golden cross / two holy ingots / two logs pattern")
    holy_keys = holy_recipe.get("key", {})
    check(holy_keys.get("H", {}).get("item") == f"{MOD_ID}:{HOLY_GOLD_INGOT}",
          "holy cross recipe H = holy gold ingot")
    check(holy_keys.get("C", {}).get("item") == f"{MOD_ID}:{GOLDEN_CROSS}",
          "holy cross recipe C = golden cross")
    check(holy_keys.get("L", {}).get("tag") == "minecraft:logs_that_burn",
          "holy cross recipe L = any Overworld log (no Nether stems)")
    check(holy_recipe.get("result", {}).get("id") == f"{MOD_ID}:{HOLY_CROSS}",
          "holy cross recipe result is the Holy Cross")
    check(holy_recipe.get("result", {}).get("count") == 1, "holy cross recipe produces one staff")

    wreath_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{WREATH}.json") or {}
    check(wreath_recipe.get("type") == "minecraft:crafting_shaped",
          "wreath recipe is a shaped crafting recipe")
    check(wreath_recipe.get("pattern") == ["LCL", "C C", "LCL"],
          "wreath recipe uses 4 lilies of the valley in the corners and 4 cornflowers on the edges")
    wreath_keys = wreath_recipe.get("key", {})
    check(wreath_keys.get("L", {}).get("item") == "minecraft:lily_of_the_valley",
          "wreath recipe L = lily of the valley")
    check(wreath_keys.get("C", {}).get("item") == "minecraft:cornflower",
          "wreath recipe C = cornflower")
    check(wreath_recipe.get("result", {}).get("id") == f"{MOD_ID}:{WREATH}",
          "wreath recipe result is the Wreath")
    check(wreath_recipe.get("result", {}).get("count") == 1, "wreath recipe produces one wreath")

    magic_wreath_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{MAGIC_WREATH}.json") or {}
    check(magic_wreath_recipe.get("type") == "minecraft:crafting_shaped",
          "magic wreath recipe is a shaped crafting recipe")
    check(magic_wreath_recipe.get("pattern") == ["AAA", "AWA", "AAA"],
          "magic wreath recipe uses 8 arcane essence around a wreath")
    magic_wreath_keys = magic_wreath_recipe.get("key", {})
    check(magic_wreath_keys.get("A", {}).get("item") == "irons_spellbooks:arcane_essence",
          "magic wreath recipe A = arcane essence")
    check(magic_wreath_keys.get("W", {}).get("item") == f"{MOD_ID}:{WREATH}",
          "magic wreath recipe W = wreath")
    check(magic_wreath_recipe.get("result", {}).get("id") == f"{MOD_ID}:{MAGIC_WREATH}",
          "magic wreath recipe result is the Magic Wreath")
    check(magic_wreath_recipe.get("result", {}).get("count") == 1,
          "magic wreath recipe produces one magic wreath")

    staff_recipe = load_json(RES / "data" / MOD_ID / "recipe" / f"{WREATH_STAFF}.json") or {}
    check(staff_recipe.get("type") == "minecraft:crafting_shaped",
          "wreath staff recipe is a shaped crafting recipe")
    check(staff_recipe.get("pattern") == [" AW", " S ", "LC "],
          "wreath staff recipe follows the reference grid "
          "(amethyst/wreath, staff, log/cornflower)")
    staff_keys = staff_recipe.get("key", {})
    check(staff_keys.get("A", {}).get("item") == "minecraft:amethyst_cluster",
          "wreath staff recipe A = amethyst cluster")
    check(staff_keys.get("W", {}).get("item") == f"{MOD_ID}:{MAGIC_WREATH}",
          "wreath staff recipe W = magic wreath")
    check(staff_keys.get("S", {}).get("item") == "irons_spellbooks:graybeard_staff",
          "wreath staff recipe S = Iron's Graybeard Staff (长者手杖)")
    check(staff_keys.get("L", {}).get("tag") == "minecraft:logs_that_burn",
          "wreath staff recipe L = any Overworld log")
    check(staff_keys.get("C", {}).get("item") == "minecraft:cornflower",
          "wreath staff recipe C = cornflower")
    check("G" not in staff_keys and "F" not in staff_keys,
          "wreath staff recipe no longer uses glow berries or tall flowers")
    check(staff_recipe.get("result", {}).get("id") == f"{MOD_ID}:{WREATH_STAFF}",
          "wreath staff recipe result is the Wreath Staff")
    check(staff_recipe.get("result", {}).get("count") == 1,
          "wreath staff recipe produces one staff")

    # 0.3.1: the two staves swap through a smithing table.
    to_sakura = load_json(RES / "data" / MOD_ID / "recipe" / "sakura_wreath_staff.json") or {}
    check(to_sakura.get("type") == "minecraft:smithing_transform",
          "sakura staff conversion is a smithing transform")
    check(to_sakura.get("template", {}).get("item") == "irons_spellbooks:arcane_essence",
          "sakura staff conversion uses arcane essence in the template slot")
    check(to_sakura.get("base", {}).get("item") == f"{MOD_ID}:{WREATH_STAFF}",
          "sakura staff conversion takes the Wreath Staff as its base")
    check(to_sakura.get("addition", {}).get("item") == "minecraft:cherry_sapling",
          "sakura staff conversion adds a cherry sapling")
    check(to_sakura.get("result", {}).get("id") == f"{MOD_ID}:{SAKURA_STAFF}",
          "sakura staff conversion results in the Sakura Staff")
    to_wreath = load_json(RES / "data" / MOD_ID / "recipe" / "wreath_staff_from_sakura.json") or {}
    check(to_wreath.get("type") == "minecraft:smithing_transform",
          "wreath staff conversion is a smithing transform")
    check(to_wreath.get("template", {}).get("item") == "irons_spellbooks:arcane_essence",
          "wreath staff conversion uses arcane essence in the template slot")
    check(to_wreath.get("base", {}).get("item") == f"{MOD_ID}:{SAKURA_STAFF}",
          "wreath staff conversion takes the Sakura Staff as its base")
    check(to_wreath.get("addition", {}).get("tag") == f"{MOD_ID}:wreath_flowers",
          "wreath staff conversion adds the wreath_flowers tag (cornflower / lily)")
    check(to_wreath.get("result", {}).get("id") == f"{MOD_ID}:{WREATH_STAFF}",
          "wreath staff conversion results in the Wreath Staff")

    head_tag = load_json(RES / "data" / "curios" / "tags" / "item" / "head.json") or {}
    check(head_tag.get("replace") is False, "curios:head tag merges instead of replacing")
    check(f"{MOD_ID}:{GLEAMING_GOLD_CROWN}" in head_tag.get("values", []),
          "curios:head tag contains the gleaming gold crown")
    for crown_id in SCHOOL_CROWNS:
        check(f"{MOD_ID}:{crown_id}" in head_tag.get("values", []),
              f"curios:head tag contains {crown_id}")
    check(f"{MOD_ID}:{WREATH}" in head_tag.get("values", []),
          "curios:head tag contains the wreath")
    check(f"{MOD_ID}:{MAGIC_WREATH}" in head_tag.get("values", []),
          "curios:head tag contains the magic wreath")

    head_entities = load_json(
        RES / "data" / MOD_ID / "curios" / "entities" / "player_head.json") or {}
    check(head_entities.get("entities") == ["player"],
          "Curios player slot data targets the player entity")
    check(head_entities.get("slots") == ["head"],
          "Curios player slot data opens the head slot")

    # -------------------------------------------------- bundled jar check ----
    if "--jar" in sys.argv:
        jar_path = ROOT / sys.argv[sys.argv.index("--jar") + 1]
        with zipfile.ZipFile(jar_path) as jar:
            names = jar.namelist()
            machine_entries = [
                f"{prefix}/{block}.json"
                for block in MACHINE_BLOCKS
                for prefix in (f"assets/{MOD_ID}/blockstates", f"assets/{MOD_ID}/models/block",
                               f"assets/{MOD_ID}/models/item", f"data/{MOD_ID}/recipe",
                               f"data/{MOD_ID}/loot_table/blocks")
            ]
            for entry in (f"assets/{MOD_ID}/models/item/{GRIMOIRE}.json",
                          f"assets/{MOD_ID}/models/item/{GRIMOIRE_OPEN}.json",
                          f"assets/{MOD_ID}/textures/item/{GRIMOIRE_OPEN}.png",
                          f"assets/{MOD_ID}/lang/en_us.json", f"assets/{MOD_ID}/lang/zh_cn.json",
                          f"data/{MOD_ID}/advancement/{THUNDER_CAULDRON}.json", *machine_entries):
                source = RES / entry
                check(entry in names and source.is_file() and jar.read(entry) == source.read_bytes(),
                      f"jar matches source: {entry}")
            mods_toml = jar.read("META-INF/neoforge.mods.toml").decode("utf-8")
            client_setup = jar.read("com/ironpatch/ironsspells/client/ClientSetup.class")
            holy_staff = jar.read("com/ironpatch/ironsspells/item/HolyCrossStaff.class")
            holy_level = jar.read("com/ironpatch/ironsspells/event/HolyCrossLevelHandler.class")
            holy_adv = jar.read("com/ironpatch/ironsspells/event/HolyCrossAdvancementHandler.class")
            mod_triggers = jar.read("com/ironpatch/ironsspells/registry/ModTriggers.class")
            main_class = jar.read("com/ironpatch/ironsspells/IronsSpellsAddenda.class")
            mod_items = jar.read("com/ironpatch/ironsspells/registry/ModItems.class")
            addenda_jei_plugin = jar.read(
                "com/ironpatch/ironsspells/jei/AddendaJeiPlugin.class")
            creative_tabs = jar.read("com/ironpatch/ironsspells/registry/ModCreativeTabs.class")
            wreath_item = jar.read("com/ironpatch/ironsspells/item/WreathItem.class")
            wreath_model = jar.read("com/ironpatch/ironsspells/client/WreathHeadModel.class")
            crown_item = jar.read(
                "com/ironpatch/ironsspells/item/GleamingGoldCrownItem.class")
            thunder_spell_book = jar.read(
                "com/ironpatch/ironsspells/item/ThunderSpellBook.class")
            iron_compat = jar.read("com/ironpatch/ironsspells/compat/IronCompat.class")
            modern_bridge = jar.read(
                "com/ironpatch/ironsspells/compat/ModernBridge.class")
            compat_attributes = jar.read(
                "com/ironpatch/ironsspells/compat/CompatAttributes.class")
            legacy_containers = jar.read(
                "com/ironpatch/ironsspells/compat/IronCompat$LegacyContainers.class")
            legacy_damage = jar.read(
                "com/ironpatch/ironsspells/compat/IronCompat$LegacyDamage.class")
            legacy_affinity = jar.read(
                "com/ironpatch/ironsspells/compat/IronCompat$LegacyAffinity.class")
            legacy_level = jar.read(
                "com/ironpatch/ironsspells/compat/IronCompat$LegacyLevel.class")
            school_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/SchoolCrownItem.class")
            thunder_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/ThunderCrownItem.class")
            holy_gold_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/HolyGoldCrownItem.class")
            evoker_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/EvokerCrownItem.class")
            watcher_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/WatcherCrownItem.class")
            watcher_crown_handler = jar.read(
                "com/ironpatch/ironsspells/event/WatcherCrownHandler.class")
            fallen_angel_crown_item = jar.read(
                "com/ironpatch/ironsspells/item/FallenAngelCrownItem.class")
            fallen_angel_crown_handler = jar.read(
                "com/ironpatch/ironsspells/event/FallenAngelCrownHandler.class")
            crown_immunity = jar.read(
                "com/ironpatch/ironsspells/event/CrownImmunityHandler.class")
            mod_attributes = jar.read(
                "com/ironpatch/ironsspells/registry/ModAttributes.class")
            villager_mixin = jar.read(
                "com/ironpatch/ironsspells/mixin/VillagerReputationMixin.class")
            void_echo_item = jar.read(
                "com/ironpatch/ironsspells/item/VoidEchoItem.class")
            void_echo_conversion_handler = jar.read(
                "com/ironpatch/ironsspells/event/VoidEchoConversionHandler.class")
            crown_model_class = jar.read(
                "com/ironpatch/ironsspells/client/CrownHeadModel.class")
            crown_renderer = jar.read(
                "com/ironpatch/ironsspells/client/CrownCurioRenderer.class")
            wreath_staff = jar.read("com/ironpatch/ironsspells/item/WreathStaff.class")
            sakura_staff = jar.read("com/ironpatch/ironsspells/item/SakuraWreathStaff.class")
            staff_renderer = jar.read("com/ironpatch/ironsspells/client/WreathStaffRenderer.class")
            staff_crystal = jar.read("com/ironpatch/ironsspells/client/WreathStaffCrystalModel.class")
            staff_extensions = jar.read("com/ironpatch/ironsspells/client/WreathStaffClientExtensions.class")
            head_renderer_src = (ROOT / "src/main/java/com/ironpatch/ironsspells/client/WreathHeadRenderer.java").read_bytes()
            crown_renderer_src = (
                ROOT / "src/main/java/com/ironpatch/ironsspells/client/CrownCurioRenderer.java"
            ).read_bytes()
            jar_license = jar.read("LICENSE") if "LICENSE" in names else b""
            jar_license_assets = (
                jar.read("LICENSE-ASSETS") if "LICENSE-ASSETS" in names else b""
            )
        required = [
            "META-INF/neoforge.mods.toml",
            "pack.mcmeta",
            "irons_spells_addenda.mixins.json",
            "com/ironpatch/ironsspells/registry/ModMachines.class",
            "com/ironpatch/ironsspells/cauldron/ThunderCauldronBlock.class",
            "com/ironpatch/ironsspells/cauldron/RedstoneInterfaceBlock.class",
            "com/ironpatch/ironsspells/cauldron/InkCauldronBlockEntity.class",
            "com/ironpatch/ironsspells/cauldron/InkCauldronMenu.class",
            "com/ironpatch/ironsspells/cauldron/CauldronConfig.class",
            "com/ironpatch/ironsspells/cauldron/CauldronFluids.class",
            "com/ironpatch/ironsspells/cauldron/InkBatches.class",
            "com/ironpatch/ironsspells/cauldron/InkRecipes.class",
            "com/ironpatch/ironsspells/cauldron/InkRecipes$Upgrade.class",
            "com/ironpatch/ironsspells/client/InkCauldronScreen.class",
            f"data/curios/tags/item/spellbook.json",
            f"data/curios/tags/item/head.json",
            f"data/irons_spellbooks/tags/item/staff.json",
            f"data/{MOD_ID}/curios/entities/player_head.json",
            f"data/{MOD_ID}/recipe/copper_tome.json",
            f"data/{MOD_ID}/recipe/holy_cross.json",
            f"data/{MOD_ID}/recipe/holy_gold_ingot.json",
            f"data/{MOD_ID}/recipe/{CRIMSON_METAL_INGOT}.json",
            f"data/{MOD_ID}/recipe/golden_cross.json",
            f"data/{MOD_ID}/recipe/wreath.json",
            f"data/{MOD_ID}/recipe/magic_wreath.json",
            f"data/{MOD_ID}/recipe/wreath_staff.json",
            f"data/{MOD_ID}/recipe/{GLEAMING_GOLD_CROWN}.json",
            f"data/{MOD_ID}/advancement/copper_tome.json",
            f"data/{MOD_ID}/advancement/thunder_tome.json",
            f"data/{MOD_ID}/advancement/holy_cross.json",
            f"data/{MOD_ID}/advancement/holy_cross_melee.json",
            f"data/{MOD_ID}/advancement/holy_cross_divine_smite.json",
            f"data/{MOD_ID}/advancement/wreath_staff.json",
            f"data/{MOD_ID}/advancement/sakura_wreath_staff.json",
            f"data/{MOD_ID}/advancement/eight_school_books.json",
            f"data/{MOD_ID}/advancement/eight_school_staves.json",
            f"data/{MOD_ID}/advancement/addenda_root.json",
            f"data/{MOD_ID}/advancement/tarnished_crown.json",
            f"data/{MOD_ID}/advancement/gleaming_gold_crown.json",
            f"data/{MOD_ID}/advancement/ember_crown.json",
            f"data/{MOD_ID}/advancement/frost_crown.json",
            f"data/{MOD_ID}/advancement/sylvan_crown.json",
            f"data/{MOD_ID}/advancement/thunder_crown.json",
            f"data/{MOD_ID}/advancement/holy_gold_crown.json",
            f"data/{MOD_ID}/advancement/evoker_crown.json",
            f"data/{MOD_ID}/advancement/watcher_crown.json",
            f"data/{MOD_ID}/advancement/fallen_angel_crown.json",
            f"data/{MOD_ID}/advancement/void_echo.json",
            f"data/{MOD_ID}/recipe/sakura_wreath_staff.json",
            f"data/{MOD_ID}/recipe/wreath_staff_from_sakura.json",
            f"data/{MOD_ID}/tags/item/wreath_flowers.json",
            "com/ironpatch/ironsspells/IronsSpellsAddenda.class",
            "com/ironpatch/ironsspells/item/ThunderSpellBook.class",
            "com/ironpatch/ironsspells/item/CopperTome.class",
            "com/ironpatch/ironsspells/item/HolyCrossStaff.class",
            "com/ironpatch/ironsspells/event/TomeAwakeningHandler.class",
            "com/ironpatch/ironsspells/event/HolyCrossLevelHandler.class",
            "com/ironpatch/ironsspells/event/HolyCrossAdvancementHandler.class",
            "com/ironpatch/ironsspells/compat/IronCompat.class",
            "com/ironpatch/ironsspells/compat/IronCompat$LegacyContainers.class",
            "com/ironpatch/ironsspells/compat/IronCompat$LegacyDamage.class",
            "com/ironpatch/ironsspells/compat/IronCompat$LegacyAffinity.class",
            "com/ironpatch/ironsspells/compat/IronCompat$LegacyLevel.class",
            "com/ironpatch/ironsspells/compat/ModernBridge.class",
            "com/ironpatch/ironsspells/compat/CompatAttributes.class",
            "com/ironpatch/ironsspells/advancement/HolyCrossTrigger.class",
            "com/ironpatch/ironsspells/registry/ModTriggers.class",
            "com/ironpatch/ironsspells/jei/AddendaJeiPlugin.class",
            "com/ironpatch/ironsspells/item/HighSealItem.class",
            "com/ironpatch/ironsspells/item/VoidEchoItem.class",
            "com/ironpatch/ironsspells/event/VoidEchoConversionHandler.class",
            "com/ironpatch/ironsspells/item/NamelessGrimoire.class",
            "com/ironpatch/ironsspells/event/NamelessGrimoireLecternHandler.class",
            "com/ironpatch/ironsspells/client/NamelessGrimoireLecternRenderer.class",
            "com/ironpatch/ironsspells/item/WreathItem.class",
            "com/ironpatch/ironsspells/item/GleamingGoldCrownItem.class",
            "com/ironpatch/ironsspells/item/SchoolCrownItem.class",
            "com/ironpatch/ironsspells/event/CrownImmunityHandler.class",
            "com/ironpatch/ironsspells/item/ThunderCrownItem.class",
            "com/ironpatch/ironsspells/item/HolyGoldCrownItem.class",
            "com/ironpatch/ironsspells/item/EvokerCrownItem.class",
            "com/ironpatch/ironsspells/item/WatcherCrownItem.class",
            "com/ironpatch/ironsspells/event/WatcherCrownHandler.class",
            "com/ironpatch/ironsspells/item/FallenAngelCrownItem.class",
            "com/ironpatch/ironsspells/event/FallenAngelCrownHandler.class",
            "com/ironpatch/ironsspells/registry/ModAttributes.class",
            "com/ironpatch/ironsspells/mixin/VillagerReputationMixin.class",
            "com/ironpatch/ironsspells/item/WreathStaff.class",
            "com/ironpatch/ironsspells/item/SakuraWreathStaff.class",
            "com/ironpatch/ironsspells/client/WreathHeadModel.class",
            "com/ironpatch/ironsspells/client/WreathHeadRenderer.class",
            "com/ironpatch/ironsspells/client/WreathCurioRenderer.class",
            "com/ironpatch/ironsspells/client/CrownHeadModel.class",
            "com/ironpatch/ironsspells/client/CrownCurioRenderer.class",
            "com/ironpatch/ironsspells/client/WreathStaffRenderer.class",
            "com/ironpatch/ironsspells/client/WreathStaffCrystalModel.class",
            "com/ironpatch/ironsspells/client/WreathStaffCrystalMesh.class",
            "com/ironpatch/ironsspells/client/WreathStaffClientExtensions.class",
            "com/ironpatch/ironsspells/client/ClientSetup.class",
        ]
        for school in ("fire", "ice", "lightning", "holy", "ender", "blood", "evocation", "nature"):
            required.append(f"data/{MOD_ID}/tags/item/school_books/{school}.json")
            required.append(f"data/{MOD_ID}/tags/item/school_staves/{school}.json")
        for item_id, (icon_ref, skin_ref) in BOOK_VISUALS.items():
            required.append(f"assets/{MOD_ID}/models/item/{item_id}.json")
            for ref in (icon_ref, skin_ref):
                required.append(texture_path(ref).relative_to(RES).as_posix())
        required.append(f"assets/{MOD_ID}/models/item/{HOLY_CROSS}.json")
        required.append(f"assets/{MOD_ID}/textures/item/{HOLY_CROSS}.png")
        for stem in ("evocation_staff", "evocation_staff_body"):
            required.append(f"assets/{MOD_ID}/models/item/{stem}.json")
        for stem in ("evocation_staff", "evocation_staff_pages"):
            required.append(f"assets/{MOD_ID}/textures/item/{stem}.png")
        required.append(f"assets/{MOD_ID}/models/item/{WREATH_STAFF}.json")
        required.append(f"assets/{MOD_ID}/models/item/wreath_staff_body.json")
        required.append(f"assets/{MOD_ID}/textures/item/wreath_staff_body.png")
        required.append(f"assets/{MOD_ID}/textures/item/wreath_staff_crystal.png")
        required.append(f"assets/{MOD_ID}/models/item/{SAKURA_STAFF}.json")
        required.append(f"assets/{MOD_ID}/models/item/{SAKURA_STAFF}_body.json")
        required.append(f"assets/{MOD_ID}/textures/item/{SAKURA_STAFF}_body.png")
        required.append(f"assets/{MOD_ID}/textures/item/{SAKURA_STAFF}_crystal.png")
        for wreath in (WREATH, MAGIC_WREATH):
            required.append(f"assets/{MOD_ID}/models/item/{wreath}.json")
            required.append(f"assets/{MOD_ID}/textures/item/{wreath}.png")
            required.append(f"assets/{MOD_ID}/textures/models/{wreath}_head.png")
        required.append(f"assets/{MOD_ID}/models/item/{GLEAMING_GOLD_CROWN}.json")
        required.append(f"assets/{MOD_ID}/textures/item/{GLEAMING_GOLD_CROWN}.png")
        required.append(f"assets/{MOD_ID}/textures/models/{GLEAMING_GOLD_CROWN}.png")
        for crown_id, info in SCHOOL_CROWNS.items():
            if info.get("recipe", True):
                required.append(f"data/{MOD_ID}/recipe/{crown_id}.json")
            required.append(f"assets/{MOD_ID}/models/item/{crown_id}.json")
            required.append(f"assets/{MOD_ID}/textures/item/{crown_id}.png")
            required.append(f"assets/{MOD_ID}/textures/models/{crown_id}.png")
        for material in (HOLY_GOLD_INGOT, CRIMSON_METAL_INGOT, GOLDEN_CROSS, HIGH_SEAL, VOID_ECHO):
            required.append(f"assets/{MOD_ID}/models/item/{material}.json")
            required.append(f"assets/{MOD_ID}/textures/item/{material}.png")
        required.append(f"data/{MOD_ID}/loot_modifiers/high_seal_from_archevoker.json")
        required.append(f"data/{MOD_ID}/loot_table/entities/high_seal_from_archevoker.json")
        required.append("data/neoforge/loot_modifiers/global_loot_modifiers.json")
        required.append(f"data/{MOD_ID}/recipe/evoker_spell_book.json")
        required.append(f"data/{MOD_ID}/tags/item/evoker_spell_book_top.json")
        required.append("data/irons_spellbooks/tags/item/add_to_lectern_and_bookshelf.json")
        required.append(f"assets/{MOD_ID}/textures/entity/lectern/nameless_grimoire.png")
        for entry in required:
            check(entry in names, f"jar contains {entry}")
        bundled = [n for n in names if n.endswith(".jar")]
        check(not bundled, f"jar bundles no third-party jars ({bundled})")
        check(not any((n.startswith("com/ironpatch/ironsspells/cauldron/CauldronServerCheck")
                       or n.startswith("com/ironpatch/ironsspells/cauldron/CompatMatrixCheck"))
                      and n.endswith(".class") for n in names),
              "jar excludes the cauldron and compatibility server test harnesses")
        check(b"ModMachines" in main_class and b"CauldronConfig" in main_class
              and b"THUNDER_CAULDRON_ITEM" in creative_tabs and b"REDSTONE_INTERFACE_ITEM" in creative_tabs
              and b"InkCauldronScreen" in client_setup,
              "cauldron registry, server config, creative items and client screen are wired")
        check(b"THUNDER_CAULDRON_ITEM" in addenda_jei_plugin
              and f"jei.{MOD_ID}.{THUNDER_CAULDRON}".encode() in addenda_jei_plugin
              and b"recycleChance" in addenda_jei_plugin,
              "cauldron JEI information uses the configured scroll recycle chance")
        retired_damage_tags = [
            n for n in names if n.startswith(f"data/{MOD_ID}/tags/damage_type/")
        ]
        check(
            "com/ironpatch/ironsspells/registry/ModDamageTypeTags.class" not in names
            and not retired_damage_tags,
            "retired crown damage-type tags and helper class are gone",
        )
        check(f"assets/{MOD_ID}/models/item/thunder_spell_book_model.json" not in names,
              "jar does not contain the retired custom book model")
        check("${" not in mods_toml, "mods.toml placeholders were expanded")
        check("铁魔法：补遗" in mods_toml, "mods.toml keeps the Chinese display name")
        check(b"SpellBookCurioRenderer" in client_setup and b"CuriosRendererRegistry" in client_setup,
              "client setup registers Iron's SpellBookCurioRenderer for the tomes")
        check(b"ClientStaffItemExtensions" in client_setup,
              "client setup registers Iron's staff arm pose for the Holy Cross")
        check(b"WreathStaffClientExtensions" in client_setup
              and b"WreathStaffRenderer" in client_setup,
              "client setup registers the code-driven wreath staff extension and body")
        check(b"wreath_staff_body" in staff_renderer and b"WreathStaffCrystalModel" in staff_renderer,
              "the wreath staff renderer draws the baked body and the crystal layer")
        check(b"wreath_staff_crystal" in staff_crystal and b"entitySolid" in staff_crystal
              and b"WreathStaffCrystalMesh" in staff_crystal,
              "the crystal renderer draws the indexed solid gem with its own texture")
        check(b"SAKURA_BODY_MODEL" in client_setup and b"SAKURA_BODY_MODEL" in staff_renderer
              and b"SAKURA_WREATH_STAFF" in staff_renderer and b"item/sakura_wreath_staff_body" in staff_renderer,
              "sakura_staff: client registers the baked Sakura body and selects it for this item")
        check(b"SAKURA_MATERIAL" in staff_renderer and b"textures/item/sakura_wreath_staff_crystal.png" in staff_crystal,
              "sakura_staff: shared crystal mesh uses the Sakura material")
        check(b"com/ironpatch/ironsspells/item/WreathStaff" in sakura_staff
              and b"hasCustomRendering" not in sakura_staff and b"hasCustomRendering" in wreath_staff
              and b"tooltip.irons_spells_addenda.sakura_wreath_staff.desc" in sakura_staff,
              "sakura_staff: inherits the Wreath Staff tier and custom rendering flag with its own tooltip")
        check(b"ClientStaffItemExtensions" in staff_extensions,
              "the wreath staff extension keeps Iron's staff arm pose")
        check(f"assets/{MOD_ID}/textures/item/{WREATH_STAFF}.png" not in names,
              "jar no longer ships the retired wreath staff atlas")
        check(b"holy_cross" in mod_items, "item registry contains the holy_cross id")
        check(
            b"holy_gold_ingot" in mod_items and b"golden_cross" in mod_items,
            "item registry contains the two 0.2.1 material ids",
        )
        check(
            b"crimson_metal_ingot" in mod_items
            and b"CRIMSON_METAL_INGOT" in mod_items
            and b"CRIMSON_METAL_INGOT" in creative_tabs,
            "item registry and creative tab expose the Crimson Metal Ingot",
        )
        check(
            b"spellbook_materials" in creative_tabs
            and b"HOLY_GOLD_INGOT" in creative_tabs
            and b"GOLDEN_CROSS" in creative_tabs,
            "creative-tab hook adds the materials to Iron's materials tab",
        )
        check(
            b"HOLY_SPELL_POWER" in holy_staff
            and b"SPELL_POWER" in holy_staff
            and b"CAST_TIME_REDUCTION" in holy_staff,
            "HolyCrossStaff applies the three school attributes",
        )
        check(
            b"IronCompat" in holy_staff
            and b"affinityTooltip" in holy_staff
            and b"DIVINE_SMITE" in holy_staff,
            "HolyCrossStaff reuses Iron's affinity tooltip for Divine Smite through the compat layer",
        )
        check(
            b"IronCompat" in holy_level
            and b"registerLevelListener" in holy_level
            and b"ModifySpellLevelEvent" in legacy_level
            and b"BuildCastContextEvent" in modern_bridge,
            "HolyCrossLevelHandler registers the 3.x ModifySpellLevelEvent and 4.x BuildCastContextEvent hooks",
        )
        check(b"HolyCrossLevelHandler" in main_class,
              "mod registers the Holy Cross spell-level handler")
        check(
            b"holy_cross_melee" in mod_triggers and b"divine_smite_80" in mod_triggers,
            "custom advancement triggers are registered under both ids",
        )
        check(
            b"LivingDamageEvent" in holy_adv
            and b"IronCompat" in holy_adv
            and b"spellDamageSpellId" in holy_adv
            and b"SpellDamageSource" in legacy_damage
            and b"SpellDamageSource" in modern_bridge,
            "HolyCrossAdvancementHandler checks melee hits and Divine Smite damage in both damage-source packages",
        )
        check(
            b"LivingDeathEvent" not in holy_adv and b"Enemy" not in holy_adv,
            "HolyCrossAdvancementHandler no longer requires a kill or a hostile target",
        )
        check(b"HolyCrossAdvancementHandler" in main_class and b"ModTriggers" in main_class,
              "mod registers the Holy Cross advancement handlers and triggers")
        check(
            b"wreath" in mod_items and b"magic_wreath" in mod_items,
            "item registry contains the two 0.2.2 wreath ids",
        )
        check(
            b"NATURE_SPELL_POWER" in wreath_item
            and b"HEALING_RECEIVED" in wreath_item
            and b"ADD_MULTIPLIED_BASE" in wreath_item
            and b"ICurioItem" in wreath_item
            and b"Equipable" not in wreath_item,
            "WreathItem is a Curios-only head item with the nature/healing modifiers",
        )
        check(
            b"WreathCurioRenderer" in client_setup
            and b"wreath_head" in client_setup
            and b"magic_wreath_head" in client_setup,
            "client setup registers the Curios wreath renderers and textures",
        )
        check(
            b"WreathHeadModel" in wreath_model and b"wreath_head" in wreath_model,
            "WreathHeadModel registers the custom 3D head layer",
        )
        check(
            b"GLEAMING_GOLD_CROWN" in mod_items
            and b"GLEAMING_GOLD_CROWN" in creative_tabs
            and b"GLEAMING_GOLD_CROWN" in client_setup
            and b"CrownCurioRenderer" in client_setup
            and b"CrownCurioRenderer" in crown_renderer
            and b"entityCutoutNoCull" in crown_renderer
            and b"CrownHeadModel" in crown_renderer,
            "gleaming gold crown is registered and has a Curios head renderer",
        )
        check(
            b"ICurioItem" in crown_item
            and b"MAX_MANA" in crown_item
            and b"MANA_REGEN" in crown_item
            and b"ADD_VALUE" in crown_item
            and b"ADD_MULTIPLIED_BASE" in crown_item
            and b"Equipable" not in crown_item
            and b"ArmorItem" not in crown_item,
            "GleamingGoldCrownItem is a Curios-only head item with the Tarnished Crown positives",
        )
        check(
            b"ensureImbuedSpellContainer" in crown_item
            and b"inventoryTick" in crown_item
            and b"IMBUED_SPELL_CONTAINER" in modern_bridge
            and b"ImbuedContainer" in modern_bridge
            and b"ISpellContainer" in legacy_containers,
            "GleamingGoldCrownItem gets the 4.x imbued container and installs the 3.x single-spell fallback lazily",
        )
        check(
            b"crownProperties" in mod_items
            and b"withImbuedSpellContainer" in mod_items
            and b"staffAttributes" in mod_items
            and b"CompatAttributes" in mod_items,
            "ModItems uses the compat attribute holders, staff attribute factory and crown container helper",
        )
        check(
            b"ScrollContainer" in modern_bridge
            and b"SpellbookContainer" in modern_bridge
            and b"AffinityData" in modern_bridge
            and b"BuildCastContextEvent" in modern_bridge
            and b"SpellContainer" in legacy_containers
            and b"AffinityData" in legacy_affinity
            and b"SpellDamageSource" in legacy_damage
            and b"ModifySpellLevelEvent" in legacy_level
            and b"isModern" in iron_compat
            and b"isVersion4OrNewer" in iron_compat
            and b"spellProjectileSpeed" in compat_attributes,
            "compat layer contains the 3.x reflective paths and the 4.x direct Skillcasting paths",
        )
        check(
            b"LIGHTNING_SPELL_POWER_BONUS" in thunder_spell_book
            and b"SPELL_PROJECTILE_SPEED_BONUS" in thunder_spell_book
            and b"MAX_MANA_BONUS" in thunder_spell_book
            and b"isVersion4OrNewer" in thunder_spell_book
            and b"spellProjectileSpeed" in thunder_spell_book
            and b"ADD_MULTIPLIED_BASE" in thunder_spell_book
            and b"withSpellbookAttributes" in thunder_spell_book,
            "Thunder Tome keeps +10% Lightning Spell Power on 3.x and switches to +25% Spell Projectile Speed on 4.0+",
        )
        check(
            b"GleamingGoldCrownItem" in mod_items and b"GleamingGoldCrownItem" in crown_item,
            "the item registry references the gleaming gold crown item class",
        )
        check(
            crown_model_class.startswith(b"\xca\xfe\xba\xbe")
            and b"CrownHeadModel" in crown_model_class,
            "CrownHeadModel is compiled into the client package",
        )
        check(
            b"translate(0.0D, -1.0D / 16.0D, 0.0D)" in head_renderer_src,
            "WreathHeadRenderer nudges the worn wreath up by one pixel",
        )
        check(
            b"MODEL_UNIT = 1.0F / 16.0F" in crown_renderer_src
            and b"poseStack.scale(MODEL_UNIT, MODEL_UNIT, MODEL_UNIT)" in crown_renderer_src,
            "CrownCurioRenderer converts head-pixel geometry to block units before drawing",
        )
        for crown_id, constant in (
                (EMBER_CROWN, "EMBER_CROWN"),
                (FROST_CROWN, "FROST_CROWN"),
                (SYLVAN_CROWN, "SYLVAN_CROWN"),
                (THUNDER_CROWN, "THUNDER_CROWN"),
                (HOLY_GOLD_CROWN, "HOLY_GOLD_CROWN"),
                (EVOKER_CROWN, "EVOKER_CROWN"),
                (WATCHER_CROWN, "WATCHER_CROWN"),
                (FALLEN_ANGEL_CROWN, "FALLEN_ANGEL_CROWN")):
            check(
                crown_id.encode() in mod_items
                and constant.encode() in creative_tabs
                and constant.encode() in client_setup
                and (constant + "_TEXTURE").encode() in client_setup,
                f"{crown_id}: registered, in the creative tab and has a Curios renderer",
            )
        check(
            b"SchoolCrownItem" in mod_items
            and b"SchoolCrownItem" in school_crown_item
            and b"SCHOOL_SPELL_POWER_BONUS" in school_crown_item
            and b"ADD_MULTIPLIED_BASE" in school_crown_item
            and b"curioTick" in school_crown_item
            and b"setTicksFrozen" in school_crown_item
            and b"MobEffects" in school_crown_item
            and b"removeEffect" in school_crown_item
            and b"canWalkOnPowderedSnow" in school_crown_item
            and b"isWornInHeadBy" in school_crown_item
            and b"appendHoverText" in school_crown_item
            and b"Equipable" not in school_crown_item
            and b"ArmorItem" not in school_crown_item,
            "SchoolCrownItem mirrors the rings: fire hook, curioTick freeze/poison hooks and the shared Curios base",
        )
        check(
            b"getEquipSound" in crown_item
            and b"SoundInfo" in crown_item
            and b"ARMOR_EQUIP_DIAMOND" in crown_item
            and b"onEquipFromUse" in crown_item
            and b"playSound" in crown_item,
            "GleamingGoldCrownItem exposes and plays the diamond-armor equip sound on equip",
        )
        check(
            b"FIRE_SPELL_POWER" in mod_items
            and b"ICE_SPELL_POWER" in mod_items
            and b"NATURE_SPELL_POWER" in mod_items
            and b"LIGHTNING_SPELL_POWER" in mod_items
            and b"HOLY_SPELL_POWER" in mod_items
            and b"EVOCATION_SPELL_POWER" in mod_items
            and b"ENDER_SPELL_POWER" in mod_items
            and b"BLOOD_SPELL_POWER" in mod_items
            and b"Ward" in mod_items,
            "item registry wires the eight school attributes and ward kinds",
        )
        check(
            b"ThunderCrownItem" in mod_items
            and b"ThunderCrownItem" in thunder_crown_item
            and b"SchoolCrownItem" in thunder_crown_item
            and b"MOVEMENT_SPEED_BONUS" in thunder_crown_item
            and b"THUNDER_MOVEMENT_SPEED_BONUS" in thunder_crown_item
            and b"ATTACK_SPEED_BONUS" in thunder_crown_item
            and b"THUNDER_ATTACK_SPEED_BONUS" in thunder_crown_item
            and b"ALL_DAMAGE_BONUS" not in thunder_crown_item
            and b"MOVEMENT_SPEED" in thunder_crown_item
            and b"ATTACK_SPEED" in thunder_crown_item
            and b"ADD_MULTIPLIED_TOTAL" in thunder_crown_item
            and b"thunder_crown_attack_speed" in thunder_crown_item
            and b"addTransientModifier" in thunder_crown_item
            and b"isThundering" in thunder_crown_item
            and b"onUnequip" in thunder_crown_item
            and b"Equipable" not in thunder_crown_item,
            "ThunderCrownItem keeps the +10% / +20% movement and attack speed bonuses, weather refresh and unequip cleanup",
        )
        check(
            b"ThunderCrownHandler" not in main_class
            and "com/ironpatch/ironsspells/event/ThunderCrownHandler.class" not in names,
            "the former all-damage ThunderCrownHandler is no longer registered or packaged",
        )
        check(
            b"HolyGoldCrownItem" in mod_items
            and b"HolyGoldCrownItem" in holy_gold_crown_item
            and b"SchoolCrownItem" in holy_gold_crown_item
            and b"VILLAGER_REPUTATION_BONUS" in holy_gold_crown_item
            and b"ModAttributes" in holy_gold_crown_item
            and b"getAttributeModifiers" in holy_gold_crown_item
            and b"ADD_VALUE" in holy_gold_crown_item
            and b"Equipable" not in holy_gold_crown_item,
            "HolyGoldCrownItem adds the villager reputation attribute while worn",
        )
        check(
            b"ModAttributes" in main_class
            and b"VILLAGER_REPUTATION" in mod_attributes
            and b"villager_reputation" in mod_attributes
            and b"RangedAttribute" in mod_attributes
            and b"setSyncable" in mod_attributes
            and b"EntityAttributeModificationEvent" in mod_attributes
            and b"EntityType" in mod_attributes,
            "ModAttributes registers the syncable villager reputation player attribute",
        )
        check(
            b"ModifyExpressionValue" in villager_mixin
            and b"getPlayerReputation" in villager_mixin
            and b"updateSpecialPrices" in villager_mixin
            and b"ModAttributes" in villager_mixin,
            "VillagerReputationMixin adds the crown attribute to villager special prices",
        )
        check(
            b"EvokerCrownItem" in mod_items
            and b"EvokerCrownItem" in evoker_crown_item
            and b"SchoolCrownItem" in evoker_crown_item
            and b"FORTUNE_LEVEL_BONUS" in evoker_crown_item
            and b"LOOTING_LEVEL_BONUS" in evoker_crown_item
            and b"getFortuneLevel" in evoker_crown_item
            and b"getLootingLevel" in evoker_crown_item
            and b"LootContext" in evoker_crown_item
            and b"Equipable" not in evoker_crown_item,
            "EvokerCrownItem exposes the Curios fortune and looting hooks while worn",
        )
        check(
            b"WatcherCrownItem" in mod_items
            and b"WatcherCrownItem" in watcher_crown_item
            and b"SchoolCrownItem" in watcher_crown_item
            and b"RESCUE_COOLDOWN_TICKS" in watcher_crown_item
            and b"curioTick" in watcher_crown_item
            and b"LEVITATION" in watcher_crown_item
            and b"removeEffect" in watcher_crown_item,
            "WatcherCrownItem exposes the rescue cooldown and clears active Levitation",
        )
        check(
            b"WatcherCrownHandler" in main_class
            and b"WatcherCrownHandler" in watcher_crown_handler
            and b"onPlayerTick" in watcher_crown_handler
            and b"onMobEffectApplicable" in watcher_crown_handler
            and b"PlayerTickEvent" in watcher_crown_handler
            and b"MobEffectEvent" in watcher_crown_handler
            and b"DO_NOT_APPLY" in watcher_crown_handler
            and b"LEVITATION" in watcher_crown_handler
            and b"getPersistentData" in watcher_crown_handler
            and b"watcher_crown.safe_x" in watcher_crown_handler
            and b"getMinBuildHeight" in watcher_crown_handler
            and b"teleportTo" in watcher_crown_handler
            and b"isWornInHeadBy" in watcher_crown_handler
            and b"getCooldowns" in watcher_crown_handler
            and b"addCooldown" in watcher_crown_handler
            and b"CHORUS_FRUIT_TELEPORT" in watcher_crown_handler
            and b"resetFallDistance" in watcher_crown_handler
            and b"stopRiding" in watcher_crown_handler
            and b"watcher_crown.saved" in watcher_crown_handler,
            "WatcherCrownHandler teleports wearers out of the void, starts the cooldown and denies Levitation",
        )
        check(
            b"FallenAngelCrownItem" in mod_items
            and b"FALLEN_ANGEL_CROWN" in mod_items
            and b"fallen_angel_crown" in mod_items
            and b"FallenAngelCrownItem" in fallen_angel_crown_item
            and b"SchoolCrownItem" in fallen_angel_crown_item
            and b"LIFESTEAL_FRACTION" in fallen_angel_crown_item
            and b"Equipable" not in fallen_angel_crown_item,
            "FallenAngelCrownItem is registered as a blood-school Curios crown and owns the lifesteal fraction",
        )
        check(
            b"FallenAngelCrownHandler" in main_class
            and b"FallenAngelCrownHandler" in fallen_angel_crown_handler
            and b"onLivingDamagePost" in fallen_angel_crown_handler
            and b"LivingDamageEvent$Post" in fallen_angel_crown_handler
            and b"getNewDamage" in fallen_angel_crown_handler
            and b"isWornInHeadBy" in fallen_angel_crown_handler
            and b"heal" in fallen_angel_crown_handler,
            "FallenAngelCrownHandler heals the wearer for 15% of final damage dealt",
        )
        check(
            b"VoidEchoItem" in mod_items
            and b"VOID_ECHO" in mod_items
            and b"void_echo" in mod_items
            and b"VoidEchoItem" in void_echo_item
            and b"onEntityItemUpdate" in void_echo_item
            and b"appendHoverText" in void_echo_item
            and b"setNoGravity" in void_echo_item
            and b"END_ROD" in void_echo_item
            and b"REVERSE_PORTAL" in void_echo_item,
            "VoidEchoItem is registered, weightless and emits the echo trail",
        )
        check(
            b"VoidEchoConversionHandler" in main_class
            and b"VoidEchoConversionHandler" in void_echo_conversion_handler
            and b"EntityTickEvent" in void_echo_conversion_handler
            and b"ItemEntity" in void_echo_conversion_handler
            and b"AMETHYST_SHARD" in void_echo_conversion_handler
            and b"VOID_ECHO" in void_echo_conversion_handler
            and b"getMinBuildHeight" in void_echo_conversion_handler
            and b"fallDistance" in void_echo_conversion_handler
            and b"setDeltaMovement" in void_echo_conversion_handler
            and b"setNoGravity" in void_echo_conversion_handler
            and b"setExtendedLifetime" in void_echo_conversion_handler
            and b"AMETHYST_BLOCK_RESONATE" in void_echo_conversion_handler
            and b"END_ROD" in void_echo_conversion_handler
            and b"REVERSE_PORTAL" in void_echo_conversion_handler,
            "VoidEchoConversionHandler converts falling amethyst shards below the void and launches them upward",
        )
        check(
            b"mezz/jei/api/JeiPlugin" in addenda_jei_plugin
            and b"mezz/jei/api/IModPlugin" in addenda_jei_plugin
            and b"addItemStackInfo" in addenda_jei_plugin
            and b"getPluginUid" in addenda_jei_plugin
            and b"VOID_ECHO" in addenda_jei_plugin
            and b"item.irons_spells_addenda.void_echo.guide" in addenda_jei_plugin,
            "AddendaJeiPlugin registers the Void Echo JEI item information page",
        )
        check(
            b"CrownImmunityHandler" in main_class
            and b"LivingIncomingDamageEvent" in crown_immunity
            and b"DamageTypeTags" in crown_immunity
            and b"IS_FIRE" in crown_immunity
            and b"setCanceled" in crown_immunity
            and b"clearFire" in crown_immunity,
            "CrownImmunityHandler mirrors Fireward Ring: cancels IS_FIRE and clears fire for the Ember Crown",
        )
        check(
            'version = "1.2.0-beta-2"' in mods_toml
            and 'versionRange = "[1.21.1-3.16.5,)"' in mods_toml
            and 'modId = "skillcasting"' in mods_toml
            and 'type = "optional"' in mods_toml
            and "Thunder Cauldron" in mods_toml
            and "Redstone Interface" in mods_toml
            and "Ember Crown" in mods_toml
            and "Frost Crown" in mods_toml
            and "Sylvan Crown" in mods_toml
            and "Thunder Crown" in mods_toml
            and "Holy Gold Crown" in mods_toml
            and "Evoker Crown" in mods_toml
            and "Watcher Crown" in mods_toml
            and "Void Echo" in mods_toml
            and "Crimson Metal Ingot" in mods_toml
            and "advancement tree" in mods_toml
            and "irons_spells_addenda.mixins.json" in mods_toml,
            "mods.toml reports 1.2.0-beta-2, both machines, Iron's minimum version, optional Skillcasting, crowns, ingot and advancement tree",
        )
        check(
            jar_license == (ROOT / "LICENSE").read_bytes()
            and jar_license_assets == (ROOT / "LICENSE-ASSETS").read_bytes()
            and "LicenseRef-MITNC-1.1" in mods_toml,
            "jar bundles LICENSE and LICENSE-ASSETS and reports LicenseRef-MITNC-1.1 in mods.toml",
        )
        check(
            b"WREATH" in creative_tabs and b"MAGIC_WREATH" in creative_tabs,
            "creative tab exposes the two wreaths",
        )
        check(
            b"WREATH TEST" not in wreath_item
            and b"WREATH TEST" not in main_class,
            "no temporary wreath debug code remains",
        )
        check(b"wreath_staff" in mod_items, "item registry contains the wreath_staff id")
        check(b"sakura_wreath_staff" in mod_items,
              "item registry contains the sakura_wreath_staff id")
        check(b"SAKURA_WREATH_STAFF" in client_setup and b"SAKURA_WREATH_STAFF" in creative_tabs,
              "client setup and creative tabs include the Sakura Staff")
        check(
            b"NATURE_SPELL_POWER" in wreath_staff
            and b"SPELL_POWER" in wreath_staff
            and b"MANA_REGEN" in wreath_staff
            and b"ADD_MULTIPLIED_BASE" in wreath_staff,
            "WreathStaff applies the nature / spell power / mana regen attributes",
        )
        check(
            b"StaffTier" in wreath_staff and b"StaffItem" in wreath_staff,
            "WreathStaff is an Iron's StaffItem with a StaffTier",
        )
        check(
            b"WREATH_STAFF" in client_setup
            and b"ClientStaffItemExtensions" in client_setup,
            "client setup registers Iron's staff arm pose for the Wreath Staff",
        )
        check(
            b"WREATH_STAFF" in creative_tabs,
            "creative tab exposes the Wreath Staff",
        )
        print(f"[ok]   checked jar {jar_path.relative_to(ROOT)} ({len(names)} entries)")

    print()
    if warnings:
        print(f"{len(warnings)} warning(s)")
    if errors:
        print(f"{len(errors)} error(s):")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("All asset checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
