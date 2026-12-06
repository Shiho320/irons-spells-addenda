#!/usr/bin/env python3
"""Generate the Holy Cross item texture, model and documentation previews.

The staff is an ornate Latin cross on a dark wooden haft: a gilded cross with
ivory inlays, flared diamond finials, a diamond finial at the top, and a single
emerald set into a square gold frame at the crossing.  The texture is a 32x32
pixel-art atlas in the same low-resolution style as Iron's Spells' own 32x32
staff skins.

The item model is a regular 3D JSON model (no custom renderer).  It uses
``gui_light: front`` and the same display transforms as Iron's staves, so the
inventory icon is the familiar tilted 3D staff rather than a flat sprite.

Run:
    python tools/generate_holy_cross_assets.py
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from holy_cross_render import render_model

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets" / "irons_spells_addenda"
MODEL_PATH = ASSETS / "models" / "item" / "holy_cross.json"
TEXTURE_PATH = ASSETS / "textures" / "item" / "holy_cross.png"
DOCS = ROOT / "docs" / "preview"

TEXTURE_SIZE = 32
UV_DIVISOR = 2  # 32 px texture -> Minecraft's 16-unit UV grid.

# ------------------------------------------------------------------ palette --
GOLD_DEEP = (65, 37, 7, 255)
GOLD_DARK = (119, 73, 15, 255)
GOLD = (198, 143, 37, 255)
GOLD_LIGHT = (238, 190, 83, 255)
GOLD_PALE = (255, 229, 148, 255)

IVORY_DEEP = (121, 100, 67, 255)
IVORY_DARK = (170, 148, 108, 255)
IVORY = (224, 209, 174, 255)
IVORY_LIGHT = (247, 238, 213, 255)
IVORY_PALE = (255, 251, 236, 255)

WOOD_DEEP = (38, 23, 13, 255)
WOOD_DARK = (61, 39, 23, 255)
WOOD = (91, 60, 36, 255)
WOOD_LIGHT = (121, 83, 49, 255)

EMERALD_DEEP = (5, 48, 25, 255)
EMERALD_DARK = (11, 96, 49, 255)
EMERALD = (28, 172, 91, 255)
EMERALD_LIGHT = (92, 235, 152, 255)
EMERALD_PALE = (204, 255, 228, 255)

# --------------------------------------------------------------- tile atlas --
# Each material owns a small patch of the 32x32 texture.  The patches are
# deliberately beveled at their edges: when a box face samples the full patch it
# reads as a beveled piece of metal/enamel, and when a thin side face uses a
# strip it reads as a shaded cut edge.
TILES = {
    "gold": (0, 0, 14, 14),
    "ivory": (16, 0, 14, 14),
    "wood": (0, 16, 14, 14),
    "emerald": (16, 16, 8, 8),
    "gold_light": (24, 16, 8, 8),
    "gold_dark": (16, 24, 8, 8),
}


def _px(image: Image.Image, x: int, y: int, color) -> None:
    image.putpixel((x, y), color)


def _rect(image: Image.Image, x: int, y: int, w: int, h: int, color) -> None:
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            image.putpixel((xx, yy), color)


def draw_gold_tile(image: Image.Image, x: int, y: int) -> None:
    size = 14
    # A diagonal light-to-dark field gives every gold face a metallic sheen
    # even when the texture is stretched over a long beam.
    for yy in range(size):
        for xx in range(size):
            diagonal = xx + yy
            if diagonal < 10:
                color = GOLD_LIGHT
            elif diagonal < 17:
                color = GOLD
            else:
                color = GOLD_DARK
            _px(image, x + xx, y + yy, color)
    for i in range(size):
        _px(image, x + i, y, GOLD_DEEP)
        _px(image, x + i, y + size - 1, GOLD_DEEP)
        _px(image, x, y + i, GOLD_DEEP)
        _px(image, x + size - 1, y + i, GOLD_DEEP)
        _px(image, x + i, y + 1, GOLD_PALE)
        _px(image, x + 1, y + i, GOLD_PALE)
        _px(image, x + i, y + size - 2, GOLD_DARK)
        _px(image, x + size - 2, y + i, GOLD_DARK)
    # A hard specular streak along the upper-left diagonal.
    for i in range(3, 8):
        _px(image, x + i, y + 9 - i, GOLD_PALE)
        _px(image, x + i + 1, y + 9 - i, GOLD_LIGHT)
    for dx, dy, color in (
        (3, 9, GOLD_DARK), (9, 3, GOLD_DARK), (6, 6, GOLD_PALE), (7, 7, GOLD_DARK),
    ):
        _px(image, x + dx, y + dy, color)


def draw_ivory_tile(image: Image.Image, x: int, y: int) -> None:
    size = 14
    for yy in range(size):
        color = IVORY_LIGHT if yy < 5 else IVORY if yy < 11 else IVORY_DARK
        for xx in range(size):
            _px(image, x + xx, y + yy, color)
    # A thin two-pixel gilded frame around the enamel field.
    for i in range(size):
        _px(image, x + i, y, GOLD_DARK)
        _px(image, x + i, y + size - 1, GOLD_DARK)
        _px(image, x, y + i, GOLD_DARK)
        _px(image, x + size - 1, y + i, GOLD_DARK)
        _px(image, x + i, y + 1, GOLD)
        _px(image, x + 1, y + i, GOLD)
        _px(image, x + i, y + size - 2, GOLD_DARK)
        _px(image, x + size - 2, y + i, GOLD_DARK)
    for i in range(3, 11):
        _px(image, x + i, y + 2, IVORY_PALE)
        _px(image, x + 2, y + i, IVORY_PALE)
        _px(image, x + i, y + 10, IVORY_DARK)
        _px(image, x + 10, y + i, IVORY_DARK)
    for dx, dy, color in (
        (4, 4, IVORY_PALE), (5, 4, IVORY_LIGHT), (4, 5, IVORY_LIGHT),
        (9, 8, IVORY_DARK), (8, 9, IVORY_DARK), (9, 9, IVORY_DEEP),
        (7, 6, IVORY_LIGHT), (6, 7, IVORY_DARK),
    ):
        _px(image, x + dx, y + dy, color)


def draw_wood_tile(image: Image.Image, x: int, y: int) -> None:
    size = 14
    _rect(image, x, y, size, size, WOOD)
    for i in range(size):
        _px(image, x + i, y, WOOD_DEEP)
        _px(image, x + i, y + size - 1, WOOD_DEEP)
        _px(image, x, y + i, WOOD_DEEP)
        _px(image, x + size - 1, y + i, WOOD_DEEP)
    # Vertical grain.  Thin faces sample a 3-pixel strip, so the lines stay
    # lengthwise on the haft.
    for gx, color in ((2, WOOD_DARK), (3, WOOD_LIGHT), (6, WOOD_DARK),
                      (7, WOOD_LIGHT), (10, WOOD_DARK), (11, WOOD_LIGHT)):
        for yy in range(y + 2, y + size - 2):
            if (yy + gx) % 5 != 0:
                _px(image, x + gx, yy, color)
    for dx, dy in ((4, 4), (5, 4), (8, 10), (9, 10), (4, 11), (9, 3)):
        _px(image, x + dx, y + dy, WOOD_DEEP)


def draw_emerald_tile(image: Image.Image, x: int, y: int) -> None:
    size = 8
    # A bright, beveled cut gem.  The center stays light so the emerald reads
    # as a green stone even when the frame covers its outer edge.
    _rect(image, x, y, size, size, EMERALD)
    for i in range(size):
        _px(image, x + i, y, EMERALD_DEEP)
        _px(image, x + i, y + size - 1, EMERALD_DEEP)
        _px(image, x, y + i, EMERALD_DEEP)
        _px(image, x + size - 1, y + i, EMERALD_DEEP)
        _px(image, x + i, y + 1, EMERALD_LIGHT)
        _px(image, x + 1, y + i, EMERALD_LIGHT)
        _px(image, x + i, y + size - 2, EMERALD_DARK)
        _px(image, x + size - 2, y + i, EMERALD_DARK)
    # A large central highlight with a dark facet below it.
    for yy in (3, 4):
        for xx in (3, 4):
            _px(image, x + xx, y + yy, EMERALD_LIGHT)
    _px(image, x + 3, y + 3, EMERALD_PALE)
    _px(image, x + 4, y + 3, EMERALD_PALE)
    _px(image, x + 2, y + 2, EMERALD_PALE)
    _px(image, x + 5, y + 5, EMERALD_DARK)
    _px(image, x + 4, y + 5, EMERALD_DARK)


def draw_beveled_tile(image: Image.Image, x: int, y: int, base, light, dark, deep) -> None:
    size = 8
    _rect(image, x, y, size, size, base)
    for i in range(size):
        _px(image, x + i, y, deep)
        _px(image, x + i, y + size - 1, deep)
        _px(image, x, y + i, deep)
        _px(image, x + size - 1, y + i, deep)
        _px(image, x + i, y + 1, light)
        _px(image, x + 1, y + i, light)
        _px(image, x + i, y + size - 2, dark)
        _px(image, x + size - 2, y + i, dark)
    _px(image, x + 2, y + 2, light)
    _px(image, x + 5, y + 5, dark)


def make_texture() -> Image.Image:
    image = Image.new("RGBA", (TEXTURE_SIZE, TEXTURE_SIZE), GOLD_DEEP)
    draw_gold_tile(image, *TILES["gold"][:2])
    draw_ivory_tile(image, *TILES["ivory"][:2])
    draw_wood_tile(image, *TILES["wood"][:2])
    draw_emerald_tile(image, *TILES["emerald"][:2])
    draw_beveled_tile(image, *TILES["gold_light"][:2], GOLD_LIGHT, GOLD_PALE, GOLD, GOLD_DARK)
    draw_beveled_tile(image, *TILES["gold_dark"][:2], GOLD_DARK, GOLD, GOLD_DEEP, GOLD_DEEP)
    return image


# --------------------------------------------------------------- UV mapping --
def _uv(region):
    x, y, w, h = region
    return [x / UV_DIVISOR, y / UV_DIVISOR, (x + w) / UV_DIVISOR, (y + h) / UV_DIVISOR]


def face_uv(material: str, direction: str, dx: float, dy: float, dz: float):
    tile = TILES[material]
    x, y, w, h = tile
    if direction in ("north", "south"):
        face_w, face_h = dx, dy
    elif direction in ("east", "west"):
        face_w, face_h = dz, dy
    else:
        face_w, face_h = dx, dz

    strip = 3 if w >= 10 else 2
    if min(face_w, face_h) < 0.55:
        region = (x + w // 2 - 1, y + h // 2 - 1, 2, 2)
    elif direction in ("north", "south"):
        if face_w < 1.1:
            region = (x + 1, y, strip, h)
        elif face_h < 1.1:
            region = (x, y + 1, w, strip)
        else:
            region = (x, y, w, h)
    elif direction in ("east", "west"):
        if face_w < 1.5:
            region = (x + 1, y, strip, h)
        elif face_h < 1.1:
            region = (x, y + 1, w, strip)
        else:
            region = (x, y, w, h)
    else:  # up / down
        if face_h < 1.5:
            region = (x, y + 1, w, strip)
        else:
            region = (x, y, w, h)
    return _uv(region)


FACES = ("north", "south", "east", "west", "up", "down")


def element(name, frm, to, material, rotation=None):
    dx = to[0] - frm[0]
    dy = to[1] - frm[1]
    dz = to[2] - frm[2]
    faces = {
        direction: {"uv": face_uv(material, direction, dx, dy, dz), "texture": "#0"}
        for direction in FACES
    }
    item = {"name": name, "from": frm, "to": to, "faces": faces}
    if rotation is not None:
        angle, axis, origin = rotation
        item["rotation"] = {"angle": angle, "axis": axis, "origin": origin}
    return item


# ------------------------------------------------------------------- model --
def make_model() -> dict:
    elements = []
    add = elements.append

    # Haft, pommel and gold binding rings.  The haft stops at y=12, where the
    # lower arm of the cross begins.
    add(element("shaft", [7.5, -13, 7.5], [8.5, 12, 8.5], "wood"))
    add(element("pommel", [6.9, -14, 6.9], [9.1, -12.4, 9.1], "gold_dark"))
    add(element("pommel_cap", [7.4, -15, 7.4], [8.6, -14, 8.6], "gold"))
    for name, y in (("band_low", -9), ("band_mid", -2), ("band_high", 5)):
        add(element(name, [7.3, y, 7.3], [8.7, y + 1, 8.7], "gold"))
    add(element("collar_low", [7.1, 9.5, 7.1], [8.9, 10.5, 8.9], "gold_dark"))
    add(element("collar_high", [7.2, 11, 7.2], [8.8, 12, 8.8], "gold"))

    # The Latin cross.  The horizontal arm fills the joint so the three boxes
    # never share a coplanar face (which would z-fight).
    add(element("cross_low", [6.75, 12, 7.5], [9.25, 17, 8.5], "gold"))
    add(element("cross_high", [6.75, 19.5, 7.5], [9.25, 24, 8.5], "gold"))
    add(element("cross_arm", [3.5, 17, 7.5], [12.5, 19.5, 8.5], "gold"))

    # Ivory enamel inlays on both faces.  They are inset from the gold by half
    # a unit, leaving a gilded frame around each panel.
    for side, z0, z1 in (("front", 8.5, 8.65), ("back", 7.35, 7.5)):
        add(element(f"inlay_low_{side}", [7.15, 12.5, z0], [8.85, 17, z1], "ivory"))
        add(element(f"inlay_high_{side}", [7.15, 19.5, z0], [8.85, 23.5, z1], "ivory"))
        add(element(f"inlay_arm_{side}", [4, 17.15, z0], [12, 19.35, z1], "ivory"))

    # The emerald now sits at the crossing itself, held by a square gold frame
    # on both faces.  The stone runs through the 1-pixel-thick cross and its
    # small table facets stand proud of the frame.
    for side, z0, z1 in (("front", 8.65, 8.85), ("back", 7.15, 7.35)):
        add(element(f"gem_frame_top_{side}", [6.4, 19.45, z0], [9.6, 19.85, z1], "gold_light"))
        add(element(f"gem_frame_bottom_{side}", [6.4, 16.65, z0], [9.6, 17.05, z1], "gold_light"))
        add(element(f"gem_frame_left_{side}", [6.4, 17.05, z0], [6.8, 19.45, z1], "gold_light"))
        add(element(f"gem_frame_right_{side}", [9.2, 17.05, z0], [9.6, 19.45, z1], "gold_light"))
    add(element("gem_body", [6.7, 16.95, 7.1], [9.3, 19.55, 8.9], "emerald"))

    # Diamond finials at the ends of the horizontal arm, plus a matching one
    # crowning the top of the cross.  They are deliberately chunky so the tips
    # read clearly at inventory-icon size.
    add(element("finial_left", [1.9, 17.15, 7.25], [4.1, 19.35, 8.75], "gold_light",
                (45, "z", [3.0, 18.25, 8.0])))
    add(element("finial_right", [11.9, 17.15, 7.25], [14.1, 19.35, 8.75], "gold_light",
                (45, "z", [13.0, 18.25, 8.0])))
    add(element("finial_top", [6.9, 23.7, 7.25], [9.1, 25.9, 8.75], "gold_light",
                (45, "z", [8.0, 24.8, 8.0])))

    # Small gold studs on the ivory inlays.
    for side, z0, z1 in (("front", 8.65, 8.8), ("back", 7.2, 7.35)):
        add(element(f"stud_low_{side}", [7.55, 13.8, z0], [8.45, 14.5, z1], "gold_light"))
        add(element(f"stud_high_{side}", [7.55, 20.7, z0], [8.45, 21.4, z1], "gold_light"))
        add(element(f"stud_left_{side}", [5.2, 17.65, z0], [5.9, 18.35, z1], "gold_light"))
        add(element(f"stud_right_{side}", [10.1, 17.65, z0], [10.8, 18.35, z1], "gold_light"))

    return {
        "credit": "Made for Iron's Spells: Addenda",
        "texture_size": [32, 32],
        "textures": {
            "0": "irons_spells_addenda:item/holy_cross",
            "particle": "irons_spells_addenda:item/holy_cross",
        },
        "elements": elements,
        "gui_light": "front",
        "display": {
            "thirdperson_righthand": {"translation": [0, 3, 1.25]},
            "thirdperson_lefthand": {"translation": [0, 3, 1.25]},
            "firstperson_righthand": {"translation": [1.5, 0, -2.75]},
            "firstperson_lefthand": {"translation": [1.5, 0, -2.75]},
            "ground": {"translation": [0, 9.5, 0], "scale": [0.5, 0.5, 0.5]},
            "gui": {
                "rotation": [-13, 128, 65],
                "translation": [0.75, 0.5, 0],
                "scale": [0.75, 0.75, 0.75],
            },
            "fixed": {"translation": [0, 1.75, -0.75], "scale": [0.55, 0.55, 0.55]},
        },
    }


def main() -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    texture = make_texture()
    model = make_model()
    texture.save(TEXTURE_PATH)
    MODEL_PATH.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")

    texture.resize((512, 512), Image.Resampling.NEAREST).save(DOCS / "holy_cross_texture.png")
    gui = model["display"]["gui"]
    # The inventory-view preview keeps a transparent background so it sits next
    # to the book icons in the README.
    render_model(
        model, texture, size=256, display=gui, background=(0, 0, 0, 0), fit=0.84, shading=0.18
    ).save(DOCS / "holy_cross_icon.png")
    render_model(
        model, texture, size=512, display=None, view=(-0.55, -0.42, -0.72),
        background=(47, 49, 57, 255), fit=0.84, shading=0.36
    ).save(DOCS / "holy_cross_model.png")

    print(f"Generated {TEXTURE_PATH.relative_to(ROOT)}")
    print(f"Generated {MODEL_PATH.relative_to(ROOT)} ({len(model['elements'])} elements)")
    print("Generated docs/preview/holy_cross_{texture,icon,model}.png")


if __name__ == "__main__":
    main()
