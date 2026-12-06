#!/usr/bin/env python3
"""Build the lectern book texture for the Nameless Grimoire.

The lectern uses a modified vanilla BookModel whose covers and page blocks are
1 model unit thick (see NamelessGrimoireLecternRenderer), so the UV net is the
thick-book layout rather than the thin vanilla 0.005 layout:

    covers: left (0,0)-(14,11), right (16,0)-(30,11), seam (32,0)-(38,11)
    pages:  left (0,12)-(12,21), right (16,12)-(28,21), flip (32,12)-(44,21)

The texture is a 64x32 book net: dark purple/gold covers, ivory pages with gold
glyphs, and a magenta bookmark.  The reading pages are also supplied by
NamelessGrimoire#getPages as unreadable illageralt text.

Run:
    python tools/generate_nameless_grimoire_lectern.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
OUT = ASSETS / "textures" / "entity" / "lectern" / "nameless_grimoire.png"
PREVIEW = ROOT / "docs" / "preview" / "nameless_grimoire_lectern.png"

COVER_DEEP = (30, 27, 36, 255)
COVER_DARK = (40, 27, 58, 255)
COVER = (58, 38, 82, 255)
COVER_LIGHT = (82, 52, 113, 255)
GOLD_DARK = (122, 78, 18, 255)
GOLD = (187, 130, 39, 255)
GOLD_LIGHT = (231, 181, 75, 255)
GOLD_PALE = (255, 226, 150, 255)
IVORY = (244, 237, 223, 255)
IVORY_SHADE = (224, 212, 190, 255)
PAGE_EDGE = (193, 180, 155, 255)
MAGENTA = (194, 24, 91, 255)
MAGENTA_LIGHT = (233, 30, 99, 255)
EMERALD = (31, 168, 94, 255)
EMERALD_LIGHT = (92, 235, 152, 255)


def _px(image: Image.Image, x: int, y: int, color) -> None:
    if 0 <= x < image.width and 0 <= y < image.height:
        image.putpixel((x, y), color)


def _fill(image: Image.Image, x0: int, y0: int, x1: int, y1: int, color) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            _px(image, x, y, color)


def _cover(image: Image.Image, x0: int, y0: int, x1: int, y1: int, emblem: bool) -> None:
    _fill(image, x0, y0, x1, y1, COVER_DARK)
    # Inner panel shade.
    _fill(image, x0 + 1, y0 + 1, x1 - 1, y1 - 1, COVER)
    # Antique gold rim.
    for x in range(x0, x1 + 1):
        _px(image, x, y0, GOLD)
        _px(image, x, y1, GOLD_DARK)
    for y in range(y0, y1 + 1):
        _px(image, x0, y, GOLD_DARK)
        _px(image, x1, y, GOLD)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        _px(image, x, y, GOLD_LIGHT)
    # Raised spine bands at the inner/lid edge.
    for y in range(y0 + 2, y1 - 1):
        _px(image, x0 + 2, y, COVER_LIGHT if y % 3 else COVER_DARK)
        _px(image, x1 - 2, y, COVER_LIGHT if y % 3 else COVER_DARK)
    if emblem:
        # A small emerald in a gold setting, plus a tiny gold rune.
        ex, ey = (x0 + x1) // 2 - 1, (y0 + y1) // 2 - 1
        for x, y in ((ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)):
            _px(image, x, y, GOLD_DARK)
        _px(image, ex, ey, EMERALD)
        _px(image, ex + 1, ey, EMERALD_LIGHT)
        _px(image, ex, ey + 1, EMERALD)
        _px(image, ex + 1, ey + 1, EMERALD)
        _px(image, x0 + 4, y0 + 3, GOLD_LIGHT)
        _px(image, x1 - 4, y1 - 3, GOLD)


def _pages(image: Image.Image, x0: int, y0: int, x1: int, y1: int,
           bookmark_x: int | None = None) -> None:
    _fill(image, x0, y0, x1, y1, IVORY)
    # Page-edge shading on the outer rim.
    for x in range(x0, x1 + 1):
        _px(image, x, y0, PAGE_EDGE)
        _px(image, x, y1, IVORY_SHADE)
    for y in range(y0, y1 + 1):
        _px(image, x0, y, IVORY_SHADE)
        _px(image, x1, y, PAGE_EDGE)
    # Sparse gold script.
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if (x * 3 + y * 5) % 13 == 0:
                _px(image, x, y, GOLD)
            elif (x * 7 + y * 2) % 19 == 0:
                _px(image, x, y, GOLD_LIGHT)
    if bookmark_x is not None:
        for y in range(y0 + 1, y1):
            _px(image, bookmark_x, y, MAGENTA)
        _px(image, bookmark_x, y0 + 1, MAGENTA_LIGHT)
        _px(image, bookmark_x, y1 - 1, GOLD)


def make_texture() -> Image.Image:
    image = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    _cover(image, 0, 0, 14, 11, emblem=True)
    _cover(image, 16, 0, 30, 11, emblem=False)
    _cover(image, 32, 0, 38, 11, emblem=False)
    _pages(image, 0, 12, 12, 21, bookmark_x=6)
    _pages(image, 16, 12, 28, 21)
    _pages(image, 32, 12, 44, 21)
    return image


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    texture = make_texture()
    texture.save(OUT)
    texture.resize((512, 256), Image.Resampling.NEAREST).save(PREVIEW)
    print(f"Nameless Grimoire lectern texture: {texture.width}x{texture.height} -> {OUT}")


if __name__ == "__main__":
    main()
