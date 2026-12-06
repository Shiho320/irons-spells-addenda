#!/usr/bin/env python3
"""Generate the 0.2.1 Holy Gold Ingot and Golden Cross item sprites.

The two items are 16x16 pixel-art crafting materials in Iron's Spells' icon
style: a pale holy-gold ingot stamped with a small cross, and a gilded Latin
cross with an emerald at its centre and a short amethyst grip.

Run:
    python tools/generate_material_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
TEXTURE_DIR = ASSETS / "textures" / "item"
DOCS = ROOT / "docs" / "preview"

GOLD_DEEP = (65, 37, 7, 255)
GOLD_DARK = (119, 73, 15, 255)
GOLD_SHADOW = (160, 102, 20, 255)
GOLD = (198, 143, 37, 255)
GOLD_MID = (222, 171, 57, 255)
GOLD_LIGHT = (238, 190, 83, 255)
GOLD_PALE = (255, 229, 148, 255)
IVORY = (255, 251, 236, 255)

EMERALD_DEEP = (5, 48, 25, 255)
EMERALD_DARK = (11, 96, 49, 255)
EMERALD = (28, 172, 91, 255)
EMERALD_LIGHT = (92, 235, 152, 255)
EMERALD_PALE = (204, 255, 228, 255)

AMETHYST_DEEP = (30, 18, 48, 255)
AMETHYST_DARK = (69, 39, 105, 255)
AMETHYST = (118, 75, 163, 255)
AMETHYST_LIGHT = (170, 122, 214, 255)
AMETHYST_PALE = (218, 191, 255, 255)


def _px(image: Image.Image, x: int, y: int, color) -> None:
    if 0 <= x < image.width and 0 <= y < image.height:
        image.putpixel((x, y), color)


def make_holy_gold_ingot() -> Image.Image:
    # Hand-authored ingot silhouette (16x16).  Each letter is a palette slot:
    # A outline, B shadow, C gold, D soft shadow, E light, F pale, G highlight,
    # H mid tone.
    rows = (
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
    palette = {
        "A": GOLD_DEEP,
        "B": GOLD_SHADOW,
        "C": GOLD,
        "D": GOLD_SHADOW,
        "E": GOLD_LIGHT,
        "F": GOLD_PALE,
        "G": IVORY,
        "H": GOLD_MID,
    }
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, symbol in enumerate(row):
            if symbol != ".":
                _px(image, x, y, palette[symbol])

    # A single pale glint suggests the holy treatment without turning the
    # ingot into a cross-shaped icon.
    _px(image, 6, 5, IVORY)
    _px(image, 7, 5, GOLD_PALE)
    _px(image, 5, 6, GOLD_LIGHT)
    return image


def make_golden_cross() -> Image.Image:
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # A large, left/right-symmetric Latin cross head: 4 px gold beams, 1 px
    # dark silhouette, emerald at the crossing and a very short amethyst grip.
    # Both the horizontal beam and the emerald are centred on x = 7.5, so the
    # silhouette no longer leans one pixel to the right.
    cross = set()
    for y in range(1, 13):
        for x in range(6, 10):
            cross.add((x, y))
    for y in range(4, 8):
        for x in range(1, 15):
            cross.add((x, y))

    outline = set()
    for x, y in cross:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (x + dx, y + dy)
            if neighbor not in cross:
                outline.add(neighbor)

    for x, y in outline:
        _px(image, x, y, GOLD_DEEP)
    for x, y in cross:
        _px(image, x, y, GOLD)

    # Bevel: light top/left, dark bottom/right.
    for x, y in cross:
        if y == 4 or x == 6:
            _px(image, x, y, GOLD_LIGHT)
        elif y == 7 or x == 9:
            _px(image, x, y, GOLD_DARK)
    for x, y in ((6, 1), (7, 1), (6, 2), (8, 2), (1, 4), (2, 4),
                 (1, 5), (14, 4), (13, 4), (14, 5), (7, 11), (8, 11)):
        _px(image, x, y, GOLD_PALE)

    # Emerald at the crossing, centred on the horizontal beam and the vertical
    # beam alike.
    for x, y in ((7, 5), (8, 5), (7, 6), (8, 6)):
        _px(image, x, y, EMERALD)
    _px(image, 7, 5, EMERALD_LIGHT)
    _px(image, 8, 5, EMERALD_PALE)
    _px(image, 8, 6, EMERALD_DARK)
    _px(image, 7, 6, EMERALD_DEEP)

    # Very short amethyst grip and gold collar, centred on x = 7.5.
    for x in (6, 7, 8, 9):
        _px(image, x, 12, GOLD_DARK)
    for y in range(13, 16):
        _px(image, 6, y, AMETHYST_DEEP)
        _px(image, 7, y, AMETHYST_LIGHT if y == 13 else AMETHYST)
        _px(image, 8, y, AMETHYST_DARK)
        _px(image, 9, y, AMETHYST_DEEP)
    _px(image, 7, 13, AMETHYST_PALE)
    _px(image, 8, 15, AMETHYST_PALE)
    return image


def main() -> None:
    TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    ingot = make_holy_gold_ingot()
    cross = make_golden_cross()
    ingot.save(TEXTURE_DIR / "holy_gold_ingot.png")
    cross.save(TEXTURE_DIR / "golden_cross.png")
    ingot.resize((256, 256), Image.Resampling.NEAREST).save(DOCS / "holy_gold_ingot_icon.png")
    cross.resize((256, 256), Image.Resampling.NEAREST).save(DOCS / "golden_cross_icon.png")
    print("Generated holy_gold_ingot.png and golden_cross.png plus previews.")


if __name__ == "__main__":
    main()
