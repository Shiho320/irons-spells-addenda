#!/usr/bin/env python3
"""Generate the mod's spellbook textures and documentation previews.

The icons and model skins use the original Iron's Spells assets in ``libs/``
and the Thunder Tome reference sprite in the workspace:

* Thunder Tome - oblique inventory icon based on
  ``thunder_spell_book_original.png``; its 64x64 skin follows the UV layout
  of Iron's closed/open book templates.
* Copper-Shell Tome - the Ironbound Tome recoloured in copper; the copper
  brightness can be tuned from ``0`` to ``1.5`` (current build: ``0.35``).

Run:
    python tools/generate_assets.py
    python tools/generate_assets.py --copper-brightness 0.85 --copper-output-dir build/copper-085
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

from book_asset_common import ROOT, read_iron_texture, remap_colors, render_model

RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets" / "irons_spells_addenda"
DOCS = ROOT / "docs" / "preview"
GUI_PATH = ASSETS / "textures" / "item" / "thunder_spell_book.png"
ATLAS_PATH = ASSETS / "textures" / "item" / "spell_book_models" / "thunder_spell_book.png"

OUTLINE = (18, 20, 37, 255)
COVER_DEEP = (21, 30, 56, 255)
COVER_DARK = (31, 44, 79, 255)
COVER = (45, 63, 111, 255)
COVER_LIGHT = (63, 87, 146, 255)
GOLD_DARK = (105, 69, 29, 255)
GOLD = (203, 151, 55, 255)
GOLD_LIGHT = (247, 215, 121, 255)
PAGE_DARK = (119, 128, 142, 255)
PAGE = (188, 196, 201, 255)
PAGE_LIGHT = (234, 239, 229, 255)
BOLT = (
    "...##",
    "..##.",
    ".##..",
    "####.",
    "..##.",
    ".##..",
    "##...",
)
CYAN = (123, 211, 255, 255)
WHITE = (238, 252, 255, 255)
ARC_BLUE = (158, 222, 255, 255)
CLOTH_DARK = (52, 67, 116, 255)
CLOTH = (86, 110, 172, 255)
CLOTH_PALE = (176, 202, 247, 255)

# Thunder Tome inventory-icon bolt. The sprite starts from the original
# `thunder_spell_book_original.png`, whose two-tone lightning is moved down one
# pixel and then rotated in the cover plane; 0 keeps the moved-down glyph, 22 is
# the current baked-in look. These constants mirror
# tools/preview_thunder_bolt_angles.py so previews stay in sync with the icon.
ICON_BOLT_ANGLE = 22.0
BOLT_COVER_UP = (1.0, -0.5)
BOLT_COVER_DOWN = (1.0, 0.5)
BOLT_COVER_COLORS = frozenset((
    COVER_DEEP, COVER_DARK, COVER, COVER_LIGHT, CLOTH_DARK, CLOTH, CLOTH_PALE,
))

# ---------------------------------------------------------- copper tome ----
COPPER_GUI_PATH = ASSETS / "textures" / "item" / "copper_tome.png"
COPPER_ATLAS_PATH = ASSETS / "textures" / "item" / "spell_book_models" / "copper_tome.png"
DEFAULT_COPPER_BRIGHTNESS = 0.35

BASE_COPPER = {
    "deep": (96, 45, 29, 255),
    "dark": (137, 61, 36, 255),
    "base": (170, 79, 47, 255),
    "light": (203, 109, 76, 255),
    "pale": (222, 134, 114, 255),
    "gleam": (235, 172, 158, 255),
}

def copper_palette(brightness: float) -> dict[str, tuple[int, int, int, int]]:
    """Scale the base copper colours to a brightness in ``(0, 1.5]``."""
    if not math.isfinite(brightness) or not 0 < brightness <= 1.5:
        raise ValueError("copper brightness must be greater than 0 and at most 1.5")

    palette = {}
    for name, color in BASE_COPPER.items():
        if brightness == 1.0:
            palette[name] = color
            continue
        # Scale the colour value while keeping hue and highlight ordering.
        value = max(color[:3]) / 255
        scale = value ** (1 / brightness) / value
        palette[name] = tuple(round(channel * scale) for channel in color[:3]) + (255,)

    levels = [max(color[:3]) for color in palette.values()]
    if any(low >= high for low, high in zip(levels, levels[1:])):
        raise ValueError("brightness collapses the copper highlight levels")
    return palette


def _lerp_color(a, b, t: float):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def copper_spine_rows(copper: dict[str, tuple[int, int, int, int]]):
    """Soft rounded-spine shading for the spine UV cell.

    The spine cell is 10 texels across the spine's width but only 2 texels along
    its length, so a row-by-row pattern always shows up as lengthwise stripes.
    A smooth 10-step cross-section (darker edges, lighter ridge) reads as a
    rounded binding instead: visible soft bands, no hard steps.
    """
    light, pale, dark = copper["light"], copper["pale"], copper["dark"]
    edge = _lerp_color(light, dark, 0.20)
    ridge = _lerp_color(light, pale, 0.90)
    return tuple(
        _lerp_color(edge, ridge, math.sin(math.pi * i / 9))
        for i in range(10)
    )


def make_copper_gui_texture(brightness: float = DEFAULT_COPPER_BRIGHTNESS) -> Image.Image:
    copper = copper_palette(brightness)
    icon = remap_colors(
        read_iron_texture("textures/item/iron_spell_book.png"),
        {
            (27, 15, 12, 255): copper["deep"],
            (44, 31, 28, 255): copper["dark"],
            (54, 42, 39, 255): copper["base"],
            (68, 56, 50, 255): copper["light"],
            (84, 69, 63, 255): copper["pale"],
        },
    )
    ImageDraw.Draw(icon).point([(7, 3), (5, 4), (6, 4)], fill=copper["gleam"])
    return icon


def make_copper_model_texture(brightness: float = DEFAULT_COPPER_BRIGHTNESS) -> Image.Image:
    copper = copper_palette(brightness)
    atlas = remap_colors(
        read_iron_texture("textures/item/spell_book_models/iron_spell_book.png"),
        {
            (54, 42, 39, 255): copper["base"],
            (68, 56, 50, 255): copper["light"],
            (84, 69, 63, 255): copper["pale"],
        },
    )
    draw = ImageDraw.Draw(atlas)
    draw.point((20, 8), fill=PAGE_DARK)
    draw.point((21, 8), fill=PAGE)
    draw.point((5, 10), fill=copper["gleam"])
    # The visible top edge is made of very thin UV cells: the two cover tops share
    # one 1x10 cell and the spine uses a 2x10 cell. The cover tops stay flat; the
    # spine gets a smooth rounded cross-section so its bands read as a natural
    # binding instead of hard stripes.
    for y in range(16, 26):
        draw.point((0, y), fill=copper["light"])
    for offset, color in enumerate(copper_spine_rows(copper)):
        draw.point((10, 21 + offset), fill=color)
        draw.point((11, 21 + offset), fill=color)
    return atlas


# ------------------------------------------------------------ Thunder Tome --
def lightning(image: Image.Image, x0: int, y0: int, rotate: bool = False) -> None:
    for y, row in enumerate(BOLT):
        for x, cell in enumerate(row):
            if cell != "#":
                continue
            px, py = (x0 + y, y0 + 4 - x) if rotate else (x0 + x, y0 + y)
            if px < image.width and py < image.height and image.getpixel((px, py))[3]:
                image.putpixel((px, py), WHITE if (x + y) % 3 == 0 else CYAN)


def add_inner_page_arcs(atlas: Image.Image) -> None:
    draw = ImageDraw.Draw(atlas)
    arcs = (
        ((13, 19), (14, 18), (15, 18), (16, 17), (17, 17), (18, 16), (19, 16)),
        ((14, 16), (15, 17), (16, 17), (17, 18), (18, 18), (19, 19)),
        ((24, 16), (25, 17), (26, 17), (27, 18), (28, 18), (29, 19), (30, 19)),
        ((24, 19), (25, 18), (26, 18), (27, 17), (28, 17), (29, 16), (30, 16)),
    )
    for arc in arcs:
        for point in arc:
            draw.point(point, fill=ARC_BLUE)
    for point in ((15, 18), (17, 17), (18, 16), (16, 17),
                  (25, 17), (27, 18), (29, 19), (28, 17)):
        draw.point(point, fill=WHITE)


def rotate_icon_bolt(
    clean: Image.Image,
    bolt_pixels: list[tuple[int, int, tuple[int, int, int, int]]],
    angle: float,
) -> list[tuple[int, int, tuple[int, int, int, int]]]:
    """Rotate the icon bolt clockwise inside the cover plane.

    ``clean`` is the icon without lightning, so its cover colours define where
    the rotated glyph may paint. The sampling maths intentionally match
    ``tools/preview_thunder_bolt_angles.py`` (inverse rotation around the bolt
    centroid with the cover's two projected axes).
    """
    if angle == 0:
        return [(x, y, color) for x, y, color in bolt_pixels]

    source = {(x, y): color for x, y, color in bolt_pixels}
    center_x = sum(x for x, _, _ in bolt_pixels) / len(bolt_pixels)
    center_y = sum(y for _, y, _ in bolt_pixels) / len(bolt_pixels)
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)
    ux, uy = BOLT_COVER_UP
    vx, vy = BOLT_COVER_DOWN
    determinant = ux * vy - vx * uy

    rotated = []
    for y in range(clean.height):
        for x in range(clean.width):
            if clean.getpixel((x, y)) not in BOLT_COVER_COLORS:
                continue
            dx, dy = x - center_x, y - center_y
            cover_u = (vy * dx - vx * dy) / determinant
            cover_v = (-uy * dx + ux * dy) / determinant
            sample_u = cosine * cover_u + sine * cover_v
            sample_v = -sine * cover_u + cosine * cover_v
            sample_x = center_x + ux * sample_u + vx * sample_v
            sample_y = center_y + uy * sample_u + vy * sample_v
            sx = math.floor(sample_x + 0.5)
            sy = math.floor(sample_y + 0.5)
            color = source.get((sx, sy))
            if color is not None:
                rotated.append((x, y, color))
    return rotated


def make_gui_texture(*, with_lightning: bool = True) -> Image.Image:
    # The original sprite already shares the Druidic Spellbook's oblique outline
    # and page thickness. Move its crisp, two-tone lightning down one pixel, then
    # rotate it clockwise in the cover plane by ICON_BOLT_ANGLE degrees.
    icon = Image.open(ROOT / "thunder_spell_book_original.png").convert("RGBA")
    bolt_pixels = [(x, y, icon.getpixel((x, y)))
                   for y in range(icon.height) for x in range(icon.width)
                   if icon.getpixel((x, y)) in (WHITE, CYAN)]
    cover_under_bolt = {
        (8, 2): COVER_DARK, (9, 2): COVER_DARK,
        (7, 3): COVER_DARK, (8, 3): COVER_DARK,
        (6, 4): CLOTH_DARK, (7, 4): COVER_LIGHT,
        (5, 5): CLOTH_DARK, (6, 5): CLOTH_DARK,
        (7, 5): COVER, (8, 5): COVER_LIGHT,
        (7, 6): COVER, (8, 6): COVER_DARK,
        (6, 7): COVER, (7, 7): CLOTH_DARK,
        (5, 8): COVER_LIGHT, (6, 8): CLOTH_DARK,
    }
    for x, y, _ in bolt_pixels:
        icon.putpixel((x, y), cover_under_bolt[(x, y)])
    if with_lightning:
        moved_bolt = [(x, y + 1, color) for x, y, color in bolt_pixels]
        for x, y, color in rotate_icon_bolt(icon, moved_bolt, ICON_BOLT_ANGLE):
            icon.putpixel((x, y), color)
    return icon


def make_model_texture(*, with_lightning: bool = True) -> Image.Image:
    atlas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(atlas)

    # Both original templates share these UV cells, including the open pages.
    draw.rectangle((0, 16, 11, 31), fill=COVER_DARK)
    draw.rectangle((20, 8, 23, 15), fill=PAGE)
    draw.line((20, 8, 20, 15), fill=PAGE_DARK)
    draw.line((21, 8, 21, 15), fill=PAGE)
    draw.line((22, 8, 22, 15), fill=PAGE_LIGHT)
    draw.line((23, 8, 23, 15), fill=PAGE_DARK)
    draw.rectangle((12, 16, 31, 20), fill=PAGE_LIGHT)
    for x, start, end in ((12, 16, 20), (14, 17, 19), (16, 16, 18),
                          (18, 17, 19), (20, 16, 20), (23, 17, 19),
                          (25, 16, 18), (27, 17, 19), (30, 16, 20)):
        draw.line((x, start, x, end), fill=PAGE_DARK)
    add_inner_page_arcs(atlas)
    draw.line((22, 9, 22, 15), fill=PAGE_LIGHT)
    draw.line((23, 9, 23, 15), fill=PAGE_DARK)

    for left, right in ((0, 9), (11, 20)):
        draw.rectangle((left, 9, right, 15),
                       fill=COVER if left == 0 else COVER_DARK)
        draw.line((left, 9, right, 9), fill=COVER_LIGHT)
        draw.line((left, 15, right, 15), fill=COVER_DEEP)
        draw.line((left, 10, left, 14), fill=COVER_DEEP)
        draw.line((right, 10, right, 14), fill=COVER_DARK)
        for x in (left, right - 1):
            for y in (9, 14):
                draw.rectangle((x, y, x + 1, y + 1), fill=GOLD_DARK)
                draw.point((x, y), fill=GOLD_LIGHT)
                draw.point((x + 1, y), fill=GOLD)
        # Atlas X becomes the vertical direction on the visible model face.
        strap_x = left + 4
        draw.rectangle((strap_x, 9, strap_x + 1, 15), fill=CLOTH)
        draw.line((strap_x, 10, strap_x, 14), fill=CLOTH_PALE)
        draw.line((strap_x + 1, 10, strap_x + 1, 14), fill=CLOTH_DARK)

    draw.line((10, 9, 10, 15), fill=COVER_DARK)
    draw.rectangle((0, 16, 1, 25), fill=COVER_DEEP)
    draw.line((1, 17, 1, 24), fill=COVER_LIGHT)
    draw.rectangle((10, 21, 11, 31), fill=COVER_DARK)
    draw.rectangle((12, 21, 13, 30), fill=COVER_DEEP)
    draw.line((12, 31, 23, 31), fill=COVER_DEEP)
    draw.line((10, 23, 11, 23), fill=GOLD_LIGHT)
    draw.line((10, 27, 11, 27), fill=GOLD)

    if with_lightning:
        lightning(atlas, 2, 10, rotate=True)
    # Atlas V runs across the visible cover, so this mirrors it in the 3D view.
    cover = (0, 9, 10, 16)
    atlas.paste(atlas.crop(cover).transpose(Image.Transpose.FLIP_TOP_BOTTOM), cover)
    return atlas


def make_logo(icon: Image.Image) -> Image.Image:
    logo = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    draw = ImageDraw.Draw(logo)
    draw.rounded_rectangle((2, 2, 125, 125), radius=18, fill=(20, 23, 38, 255))
    draw.rounded_rectangle((2, 2, 125, 125), radius=18, outline=(91, 111, 157, 255), width=2)
    logo.alpha_composite(icon.resize((96, 96), Image.Resampling.NEAREST), (16, 16))
    return logo


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the mod's spellbook textures and previews")
    parser.add_argument("--copper-brightness", type=float, default=DEFAULT_COPPER_BRIGHTNESS,
                        help="copper tome brightness, greater than 0 and at most 1.5 (default: 0.35)")
    parser.add_argument("--copper-output-dir", type=Path,
                        help="write a copper tome candidate set here instead of replacing mod resources")
    args = parser.parse_args()
    try:
        copper_palette(args.copper_brightness)
    except ValueError as exc:
        parser.error(str(exc))

    for path in (GUI_PATH, ATLAS_PATH, COPPER_GUI_PATH, COPPER_ATLAS_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    icon = make_gui_texture()
    atlas = make_model_texture()
    icon.save(GUI_PATH)
    atlas.save(ATLAS_PATH)
    make_logo(icon).save(RES / "logo.png")

    icon.resize((256, 256), Image.Resampling.NEAREST).save(DOCS / "thunder_spell_book_icon.png")
    atlas.resize((512, 512), Image.Resampling.NEAREST).save(DOCS / "thunder_spell_book_skin.png")
    render_model(atlas, "template_spell_book_model", 31).save(DOCS / "thunder_spell_book_model.png")
    render_model(atlas, "template_spell_book_model_open", 27).save(DOCS / "thunder_spell_book_head.png")

    copper_icon = make_copper_gui_texture(args.copper_brightness)
    copper_atlas = make_copper_model_texture(args.copper_brightness)
    if args.copper_output_dir is None:
        copper_icon_path, copper_atlas_path, copper_preview_dir = COPPER_GUI_PATH, COPPER_ATLAS_PATH, DOCS
    else:
        copper_icon_path = args.copper_output_dir / "copper_tome.png"
        copper_atlas_path = args.copper_output_dir / "spell_book_models" / "copper_tome.png"
        copper_preview_dir = args.copper_output_dir / "preview"
    for directory in (copper_icon_path.parent, copper_atlas_path.parent, copper_preview_dir):
        directory.mkdir(parents=True, exist_ok=True)
    copper_icon.save(copper_icon_path)
    copper_atlas.save(copper_atlas_path)
    copper_icon.resize((256, 256), Image.Resampling.NEAREST).save(copper_preview_dir / "copper_tome_icon.png")
    copper_atlas.resize((512, 512), Image.Resampling.NEAREST).save(copper_preview_dir / "copper_tome_skin.png")
    render_model(copper_atlas, "template_spell_book_model", 31).save(copper_preview_dir / "copper_tome_model.png")
    render_model(copper_atlas, "template_spell_book_model_open", 27).save(copper_preview_dir / "copper_tome_head.png")

    print(f"Generated Thunder Tome and Copper-Shell Tome (copper brightness {args.copper_brightness:g}), logo, and previews.")
    if args.copper_output_dir is not None:
        print(f"Copper tome candidate written to {args.copper_output_dir}")


if __name__ == "__main__":
    main()
