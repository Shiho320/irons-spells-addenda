#!/usr/bin/env python3
"""Validate the Weave Staff Blank: icon, model, recipe, registrations and text."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
RES = ROOT / "src/main/resources"
JAVA = ROOT / "src/main/java/com/ironpatch/ironsspells"
STAFF = "irons_spells_addenda:weave_staff_blank"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    icon = ASSETS / "textures/item/weave_staff_blank.png"
    require(icon.exists(), "Missing weave_staff_blank icon")
    with Image.open(icon) as image:
        require(image.size == (16, 16), f"Icon must be 16x16, got {image.size}")
        require(image.mode == "RGBA", "Icon must be RGBA")
        alpha = image.getchannel("A")
        require(set(alpha.getdata()) == {0, 255}, "Icon must be a hard cutout")
        require(alpha.getextrema()[1] == 255, "Icon is empty")

    model = load(ASSETS / "models/item/weave_staff_blank.json")
    require(model.get("parent") == "minecraft:item/generated", "Model must use item/generated")
    require(model.get("textures", {}).get("layer0") == "irons_spells_addenda:item/weave_staff_blank",
            "Model must use its own icon")

    recipe = load(RES / "data/irons_spells_addenda/recipe/weave_staff_blank.json")
    keys = {
        "A": "irons_spellbooks:arcane_essence",
        "S": "minecraft:string",
        "W": "minecraft:stick",
        "M": "minecraft:amethyst_shard",
    }
    require(recipe["type"] == "minecraft:crafting_shaped"
            and recipe["pattern"] == [" A ", "SWS", " M "]
            and recipe["key"] == {k: {"item": v} for k, v in keys.items()}
            and recipe["result"] == {"id": STAFF, "count": 1},
            "Invalid 3x3 weave_staff_blank recipe")

    for staff in ("deepseek_staff", "gpt_staff", "gemini_staff"):
        data = load(RES / f"data/irons_spells_addenda/recipe/{staff}.json")
        require(data["key"]["S"]["item"] == STAFF,
                f"{staff} must use {STAFF} as its base")

    tag = load(RES / "data/irons_spellbooks/tags/item/staff.json")
    require(STAFF not in tag["values"], "The blank is a material, not a casting staff")
    require(tag["values"].count(STAFF) == 0, "The blank must not be in Iron's staff tag")

    blank_java = (JAVA / "item/WeaveStaffBlankItem.java").read_text(encoding="utf-8")
    require("extends Item" in blank_java and "StaffItem" not in blank_java,
            "WeaveStaffBlankItem must be a plain Item, not a StaffItem")

    items = (JAVA / "registry/ModItems.java").read_text(encoding="utf-8")
    require(items.count('"weave_staff_blank"') == 1, "ModItems must register weave_staff_blank once")
    require("WEAVE_STAFF_BLANK" in items, "Missing WEAVE_STAFF_BLANK field")
    require("WeaveStaffBlankItem" in items, "Missing WeaveStaffBlankItem registration")

    tabs = (JAVA / "registry/ModCreativeTabs.java").read_text(encoding="utf-8")
    require(tabs.count("ModItems.WEAVE_STAFF_BLANK.get()") == 2,
            "The blank needs one main-tab and one materials-tab entry")
    equipment = tabs.split("IRONS_EQUIPMENT_TAB.equals(tab)", 1)[-1].split("IRONS_MATERIALS_TAB.equals(tab)", 1)[0]
    require("WEAVE_STAFF_BLANK" not in equipment, "The blank must not be in Iron's equipment list")

    for locale, (name, tooltip) in {
        "zh_cn": ("魔网杖胚", "一张还没织完的魔网，等着被三句不同的咒语点亮。它还不是法杖。"),
        "en_us": ("Weave Staff Blank",
                  "A half-woven weave, waiting for three different spells to name it. Not yet a staff."),
    }.items():
        lang = load(ASSETS / f"lang/{locale}.json")
        require(lang[f"item.irons_spells_addenda.weave_staff_blank"] == name,
                f"Missing or incorrect {locale} name")
        require(lang[f"tooltip.irons_spells_addenda.weave_staff_blank.desc"] == tooltip,
                f"Missing or incorrect {locale} tooltip")

    print("Weave Staff Blank: icon, model, recipe, base wiring, tag, tabs and text passed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Weave Staff Blank validation failed: {error}")
