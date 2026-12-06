#!/usr/bin/env python3
"""Generate the 0.4.2 eight-school collection advancements and their tags.

Two challenge advancements:
  * eight_school_books  — 魔法图书馆 / Magic Library, after the Enchanted
    Spell Book advancement (spell_book_diamond);
  * eight_school_staves — 万法皆通 / Master of All Magic, after the
    Artificer's Cane advancement (staff_artificer).

Spell books can be equipped in Curios, so each school has two criteria:
inventory_changed OR curios:equip_curio.  The advancement requirements make the
two criteria for a school an OR group, and all eight schools an AND chain.

Names are deliberately placeholders (TBD) until the final achievement names are
chosen.  The proposed item/school map is documented in
docs/achievements/0.4.2_eight_school_collections.md.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "main" / "resources" / "data" / "irons_spells_addenda"
MOD_ID = "irons_spells_addenda"

SCHOOLS = {
    "fire": {
        "book": ["irons_spellbooks:blaze_spell_book"],
        "staff": ["irons_spellbooks:pyrium_staff"],
    },
    "ice": {
        "book": ["irons_spellbooks:ice_spell_book"],
        "staff": ["irons_spellbooks:ice_staff"],
    },
    "lightning": {
        "book": [f"{MOD_ID}:thunder_spell_book"],
        "staff": ["irons_spellbooks:lightning_rod"],
    },
    "holy": {
        "book": ["irons_spellbooks:villager_spell_book"],
        "staff": [f"{MOD_ID}:holy_cross"],
    },
    "ender": {
        "book": ["irons_spellbooks:dragonskin_spell_book"],
        "staff": [f"{MOD_ID}:ender_scepter"],
    },
    "blood": {
        "book": ["irons_spellbooks:cursed_doll_spell_book"],
        "staff": ["irons_spellbooks:blood_staff"],
    },
    "evocation": {
        "book": ["irons_spellbooks:evoker_spell_book"],
        "staff": [f"{MOD_ID}:evocation_staff"],
    },
    "nature": {
        "book": ["irons_spellbooks:druidic_spell_book"],
        "staff": [f"{MOD_ID}:wreath_staff", f"{MOD_ID}:sakura_wreath_staff"],
    },
}


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_tags() -> None:
    for school, entries in SCHOOLS.items():
        for kind, folder in (("book", "school_books"), ("staff", "school_staves")):
            write_json(
                DATA / "tags" / "item" / folder / f"{school}.json",
                {"replace": False, "values": entries[kind]},
            )


def books_advancement() -> dict:
    criteria = {}
    requirements = []
    for school, entries in SCHOOLS.items():
        inventory = f"{school}_inventory"
        equipped = f"{school}_equipped"
        criteria[inventory] = {
            "trigger": "minecraft:inventory_changed",
            "conditions": {
                "items": [{"tag": f"{MOD_ID}:school_books/{school}"}],
            },
        }
        criteria[equipped] = {
            "trigger": "curios:equip_curio",
            "conditions": {
                "item": {"items": entries["book"]},
                "curios:slot": {"slots": ["spellbook"]},
            },
        }
        requirements.append([inventory, equipped])
    return {
        "parent": "irons_spellbooks:irons_spellbooks/spell_book_diamond",
        "display": {
            "icon": {"id": "irons_spellbooks:evoker_spell_book"},
            "title": {"translate": f"advancements.{MOD_ID}.eight_school_books.title"},
            "description": {"translate": f"advancements.{MOD_ID}.eight_school_books.description"},
            "frame": "challenge",
            "show_toast": True,
            "announce_to_chat": True,
            "hidden": False,
        },
        "criteria": criteria,
        "requirements": requirements,
    }


def staves_advancement() -> dict:
    criteria = {}
    requirements = []
    for school in SCHOOLS:
        name = f"{school}_staff"
        criteria[name] = {
            "trigger": "minecraft:inventory_changed",
            "conditions": {
                "items": [{"tag": f"{MOD_ID}:school_staves/{school}"}],
            },
        }
        requirements.append([name])
    return {
        "parent": "irons_spellbooks:irons_spellbooks/staff_artificer",
        "display": {
            "icon": {"id": f"{MOD_ID}:evocation_staff"},
            "title": {"translate": f"advancements.{MOD_ID}.eight_school_staves.title"},
            "description": {"translate": f"advancements.{MOD_ID}.eight_school_staves.description"},
            "frame": "challenge",
            "show_toast": True,
            "announce_to_chat": True,
            "hidden": False,
        },
        "criteria": criteria,
        "requirements": requirements,
    }


def main() -> None:
    write_tags()
    write_json(DATA / "advancement" / "eight_school_books.json", books_advancement())
    write_json(DATA / "advancement" / "eight_school_staves.json", staves_advancement())
    print("0.4.2 eight-school advancements: 2 advancements, 16 school tags")


if __name__ == "__main__":
    main()
