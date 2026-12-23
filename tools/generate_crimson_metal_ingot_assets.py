#!/usr/bin/env python3
"""Generate the Crimson Metal Ingot's 16x16 item sprite and preview.

The shipped 1.1.1 icon is candidate B from
``docs/art/crimson_metal_ingot_candidates/crimson_metal_ingot_candidate_b.png``:
the usual diagonal 3/4 ingot silhouette, repainted as dark crimson metal with
an arcane magenta / purple reaction band through the centre.  Candidate B is
a palette change over the original silhouette, so the rows below stay the same
and only the eight opaque palette entries differ.

Run:
    python tools/generate_crimson_metal_ingot_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
PREVIEWS = ROOT / "docs" / "preview"

# One character is one inventory pixel.  The silhouette deliberately follows
# the Holy Gold Ingot (a diagonal 3/4 ingot); each shade is a crimson-metal
# ramp instead of the gold ramp.
ROWS = (
    "................",
    "................",
    "..........AA....",
    ".......AAABBA...",
    "....AAACCCCCCA..",
    ".AAABCCCCCCCCBD.",
    "AECCCCCCCCCCEECD",
    "ABECCCCCCEEECFBD",
    "ABCECCEEECGFFFBD",
    "ABCBHECGFFFFGBBD",
    "AGCBCGFFFFGBBDD.",
    ".AGBCGFFGGDDD...",
    "..AGBGGDDD......",
    "...AADD.........",
    "................",
    "................",
)

PALETTE = {
    ".": "#00000000",
    "A": "#271222",  # deepest black-plum outline
    "B": "#50122A",  # deep blood-shadow plum
    "C": "#7E1F3F",  # muted crimson metal body
    "D": "#55142D",  # wine shadow
    "E": "#AA3858",  # rose-crimson highlight
    "F": "#D8869D",  # pale dusty-rose light
    "G": "#C44FA3",  # arcane magenta reaction band
    "H": "#6B3A73",  # arcane purple reaction core
}


def make_icon() -> Image.Image:
    if len(ROWS) != 16 or any(len(row) != 16 for row in ROWS):
        raise ValueError("The Crimson Metal Ingot sprite must be 16x16")
    pigments = {key: ImageColor.getcolor(color, "RGBA") for key, color in PALETTE.items()}
    image = Image.new("RGBA", (16, 16))
    image.putdata([pigments[pixel] for row in ROWS for pixel in row])
    return image


def make_model() -> str:
    return """{
  "parent": "minecraft:item/generated",
  "textures": {
    "layer0": "irons_spells_addenda:item/crimson_metal_ingot"
  }
}
"""


def main() -> None:
    (ASSETS / "textures/item").mkdir(parents=True, exist_ok=True)
    (ASSETS / "models/item").mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)

    icon = make_icon()
    icon.save(ASSETS / "textures/item/crimson_metal_ingot.png")
    icon.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEWS / "crimson_metal_ingot_icon.png")
    (ASSETS / "models/item/crimson_metal_ingot.json").write_text(make_model(), encoding="utf-8")
    print("Crimson Metal Ingot: 16x16 icon, item/generated model, preview in docs/preview")


if __name__ == "__main__":
    main()
