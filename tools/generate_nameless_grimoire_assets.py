"""Regenerate the Nameless Grimoire resources and its offline previews."""

import json
from pathlib import Path

from PIL import Image, ImageDraw

from nameless_grimoire_icon import make_icon
from nameless_grimoire_preview import render_model_preview
from nameless_grimoire_skin import make_skin


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
TEXTURES = ASSETS / "textures/item"
MODELS = ASSETS / "models/item"
PREVIEW = ROOT / "docs/preview"
ITEM = "nameless_grimoire"
ICON_REF = f"irons_spells_addenda:item/{ITEM}"
SKIN_REF = f"{ICON_REF}_model"


def make_model() -> dict:
    return {
        "parent": "minecraft:item/handheld",
        "loader": "neoforge:separate_transforms",
        "base": {
            "parent": "irons_spellbooks:item/template_spell_book_model",
            "textures": {"book": SKIN_REF, "particle": SKIN_REF},
            # The template omits fixed. Its Z axis runs along the spine, so
            # rotate and center the cover over the frame's recessed panel.
            "display": {
                "fixed": {
                    "rotation": [-55, 0, -90],
                    "translation": [7.2, 0, -6.5],
                    "scale": [1.6, 1.6, 1.6],
                },
            },
        },
        "perspectives": {
            "gui": {
                "parent": "minecraft:item/generated",
                "textures": {"layer0": ICON_REF},
            },
            "head": {"parent": f"{ICON_REF}_open"},
        },
    }


def slot_preview(icon: Image.Image) -> Image.Image:
    # The middle 16x16 pixels are the actual inventory sprite at native size.
    slot = Image.new("RGB", (18, 18), "#8b8b8b")
    draw = ImageDraw.Draw(slot)
    draw.line([(0, 17), (0, 0), (17, 0)], fill="#373737")
    draw.line([(1, 17), (17, 17), (17, 1)], fill="#ffffff")
    slot.paste(icon, (1, 1), icon)
    return slot.resize((180, 180), Image.Resampling.NEAREST)


def main() -> None:
    icon = make_icon()
    skin = make_skin()
    preview_images = {
        "icon": icon.resize((256, 256), Image.Resampling.NEAREST),
        "texture": skin.resize((512, 512), Image.Resampling.NEAREST),
        "model": render_model_preview(skin),
        "gui_slot": slot_preview(icon),
    }
    for directory in (MODELS, TEXTURES, PREVIEW):
        directory.mkdir(parents=True, exist_ok=True)
    model_file = MODELS / f"{ITEM}.json"
    model_file.write_text(json.dumps(make_model(), indent=2) + "\n", encoding="utf-8")
    print(model_file.relative_to(ROOT))
    images = {TEXTURES / f"{ITEM}.png": icon, TEXTURES / f"{ITEM}_model.png": skin}
    images.update({PREVIEW / f"{ITEM}_{name}.png": img for name, img in preview_images.items()})
    for path, image in images.items():
        image.save(path)
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
