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
  * the 0.2.1 Holy Gold Ingot / Golden Cross icons, models and recipes
  * the 0.2.2 Wreath / Magic Wreath icons, 32x32 head-model textures, recipes and Curios head slot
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
WREATH = "wreath"
MAGIC_WREATH = "magic_wreath"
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
    prompt_doc = ROOT / "docs" / "evocation_staff" / "gpt_nameless_grimoire_lectern_model_prompt.md"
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
    """0.4.2: the two challenge advancements and the sixteen school tags."""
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
    check(len(books.get("criteria", {})) == 16 and len(books.get("requirements", [])) == 8
          and all(len(group) == 2 for group in books.get("requirements", [])),
          "0.4.2: eight books use 8 OR groups of inventory + Curios criteria")
    check(len(staves.get("criteria", {})) == 8 and len(staves.get("requirements", [])) == 8,
          "0.4.2: eight staves use 8 criteria/requirements")
    for school in schools:
        book_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "school_books" / f"{school}.json") or {}
        staff_tag = load_json(RES / "data" / MOD_ID / "tags" / "item" / "school_staves" / f"{school}.json") or {}
        check(book_tag.get("replace") is False and bool(book_tag.get("values")),
              f"0.4.2: {school} book tag exists")
        check(staff_tag.get("replace") is False and bool(staff_tag.get("values")),
              f"0.4.2: {school} staff tag exists")
        check(f"{school}_inventory" in books.get("criteria", {})
              and f"{school}_equipped" in books.get("criteria", {})
              and f"{school}_staff" in staves.get("criteria", {}),
              f"0.4.2: {school} has book inventory/equip and staff criteria")
    expected_titles = {
        "zh_cn": ("魔法图书馆", "万法皆通"),
        "en_us": ("Magic Library", "Master of All Magic"),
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

    original_jars = sorted((ROOT / "libs").glob("*irons_spellbooks*.jar"))
    check(bool(original_jars), "original Iron's Spells jar is available in libs/")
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
    check_evoker_spell_book_recipe()
    check_eight_school_achievements()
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
    check(staff_display.get("ground", {}).get("scale") == [0.5, 0.5, 0.5],
          "wreath_staff: ground pose keeps the authored half scale")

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
            for entry in (f"assets/{MOD_ID}/models/item/{GRIMOIRE}.json",
                          f"assets/{MOD_ID}/models/item/{GRIMOIRE_OPEN}.json",
                          f"assets/{MOD_ID}/textures/item/{GRIMOIRE_OPEN}.png"):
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
            creative_tabs = jar.read("com/ironpatch/ironsspells/registry/ModCreativeTabs.class")
            wreath_item = jar.read("com/ironpatch/ironsspells/item/WreathItem.class")
            wreath_model = jar.read("com/ironpatch/ironsspells/client/WreathHeadModel.class")
            wreath_staff = jar.read("com/ironpatch/ironsspells/item/WreathStaff.class")
            sakura_staff = jar.read("com/ironpatch/ironsspells/item/SakuraWreathStaff.class")
            staff_renderer = jar.read("com/ironpatch/ironsspells/client/WreathStaffRenderer.class")
            staff_crystal = jar.read("com/ironpatch/ironsspells/client/WreathStaffCrystalModel.class")
            staff_extensions = jar.read("com/ironpatch/ironsspells/client/WreathStaffClientExtensions.class")
            head_renderer_src = (ROOT / "src/main/java/com/ironpatch/ironsspells/client/WreathHeadRenderer.java").read_bytes()
        required = [
            "META-INF/neoforge.mods.toml",
            "pack.mcmeta",
            f"data/curios/tags/item/spellbook.json",
            f"data/curios/tags/item/head.json",
            f"data/irons_spellbooks/tags/item/staff.json",
            f"data/{MOD_ID}/curios/entities/player_head.json",
            f"data/{MOD_ID}/recipe/copper_tome.json",
            f"data/{MOD_ID}/recipe/holy_cross.json",
            f"data/{MOD_ID}/recipe/holy_gold_ingot.json",
            f"data/{MOD_ID}/recipe/golden_cross.json",
            f"data/{MOD_ID}/recipe/wreath.json",
            f"data/{MOD_ID}/recipe/magic_wreath.json",
            f"data/{MOD_ID}/recipe/wreath_staff.json",
            f"data/{MOD_ID}/advancement/copper_tome.json",
            f"data/{MOD_ID}/advancement/thunder_tome.json",
            f"data/{MOD_ID}/advancement/holy_cross.json",
            f"data/{MOD_ID}/advancement/holy_cross_melee.json",
            f"data/{MOD_ID}/advancement/holy_cross_divine_smite.json",
            f"data/{MOD_ID}/advancement/wreath_staff.json",
            f"data/{MOD_ID}/advancement/sakura_wreath_staff.json",
            f"data/{MOD_ID}/advancement/eight_school_books.json",
            f"data/{MOD_ID}/advancement/eight_school_staves.json",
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
            "com/ironpatch/ironsspells/advancement/HolyCrossTrigger.class",
            "com/ironpatch/ironsspells/registry/ModTriggers.class",
            "com/ironpatch/ironsspells/item/HighSealItem.class",
            "com/ironpatch/ironsspells/item/NamelessGrimoire.class",
            "com/ironpatch/ironsspells/event/NamelessGrimoireLecternHandler.class",
            "com/ironpatch/ironsspells/client/NamelessGrimoireLecternRenderer.class",
            "com/ironpatch/ironsspells/item/WreathItem.class",
            "com/ironpatch/ironsspells/item/WreathStaff.class",
            "com/ironpatch/ironsspells/item/SakuraWreathStaff.class",
            "com/ironpatch/ironsspells/client/WreathHeadModel.class",
            "com/ironpatch/ironsspells/client/WreathHeadRenderer.class",
            "com/ironpatch/ironsspells/client/WreathCurioRenderer.class",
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
        for material in (HOLY_GOLD_INGOT, GOLDEN_CROSS, HIGH_SEAL):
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
            b"AffinityData" in holy_staff and b"DIVINE_SMITE" in holy_staff,
            "HolyCrossStaff reuses Iron's affinity tooltip for Divine Smite",
        )
        check(
            b"DIVINE_SMITE" in holy_level and b"ModifySpellLevelEvent" in holy_level,
            "HolyCrossLevelHandler watches Divine Smite through ModifySpellLevelEvent",
        )
        check(b"HolyCrossLevelHandler" in main_class,
              "mod registers the Holy Cross spell-level handler")
        check(
            b"holy_cross_melee" in mod_triggers and b"divine_smite_80" in mod_triggers,
            "custom advancement triggers are registered under both ids",
        )
        check(
            b"LivingDamageEvent" in holy_adv
            and b"SpellDamageSource" in holy_adv,
            "HolyCrossAdvancementHandler checks melee hits and Divine Smite damage",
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
            b"translate(0.0D, -1.0D / 16.0D, 0.0D)" in head_renderer_src,
            "WreathHeadRenderer nudges the worn wreath up by one pixel",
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
