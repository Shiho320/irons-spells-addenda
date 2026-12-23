#!/usr/bin/env python3
"""LEGACY: generate the old 15-element "card" Wreath Staff (superseded twice).

The runtime Wreath Staff is code-driven since 0.3.1 (see
``docs/irons_staff_models/code_driven_staff_models.md``).  Running *this* script only writes an
archived copy under ``docs/art/wreath_staff/wreath_staff_java/legacy15/`` so the retired card
build stays reproducible; it never touches the shipped resources.

Generate the Wreath Staff model in the style of Hazen's "Blossom of the Enchantress".

That staff (``ref/hazennstuff-1.4.0.14.jar``) is a 1-wide haft plus *flat alpha
cards*: one big silhouette card, petal cards fanning around a gem, a star plane
behind the gem, bandage rings on the grip and a finial at the pommel.  This
generator rebuilds the Wreath Staff with the same vocabulary while following
``docs/art/wreath_staff/reference_wreath_staff_concept.jpg``: thin haft, open vine loop with
petals, floating crystal with a star halo, lavender blossoms.

Output: a 21-element vanilla JSON model + a 64x64 cut-out skin.

Run:
    python tools/generate_wreath_staff_assets.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

from holy_cross_render import render_model

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets" / "irons_spells_addenda"
LEGACY = ROOT / "docs" / "art" / "wreath_staff" / "wreath_staff_java" / "legacy15"
MODEL_PATH = LEGACY / "wreath_staff.json"
TEXTURE_PATH = LEGACY / "wreath_staff.png"
TEXTURE_REF = "irons_spells_addenda:item/wreath_staff"
DOCS = LEGACY / "preview"

SIZE = 64
UV = 16.0

# ------------------------------------------------------------------ palette --
WOOD_DEEP = (46, 32, 20, 255)
WOOD_DARK = (74, 52, 32, 255)
WOOD = (104, 76, 46, 255)
WOOD_LIGHT = (136, 104, 64, 255)
WOOD_PALE = (170, 136, 88, 255)
MOSS = (96, 128, 64, 255)

VINE_DEEP = (28, 62, 48, 255)
VINE = (48, 106, 82, 255)
VINE_LIGHT = (92, 158, 120, 255)
VINE_PALE = (152, 202, 162, 255)

LEAF = (74, 136, 84, 255)
LEAF_LIGHT = (124, 186, 118, 255)
LEAF_PALE = (188, 228, 170, 255)

PETAL_DEEP = (108, 70, 164, 255)
PETAL = (180, 140, 228, 255)
PETAL_LIGHT = (226, 200, 248, 255)
PETAL_PALE = (248, 236, 254, 255)

CYAN = (94, 212, 204, 255)
CYAN_LIGHT = (188, 246, 240, 255)
CYAN_PALE = (242, 255, 252, 255)

CRYSTAL_DEEP = (122, 98, 170, 255)
CRYSTAL_DARK = (164, 138, 204, 255)
CRYSTAL = (212, 194, 236, 255)
CRYSTAL_LIGHT = (240, 232, 250, 255)
CRYSTAL_PALE = (255, 253, 255, 255)

CLEAR = (0, 0, 0, 0)

MIN_EXTENT, MAX_EXTENT = -16.0, 32.0
ALLOWED_ANGLES = {-45.0, -22.5, 0.0, 22.5, 45.0}


def _px(image, x, y, color):
    if 0 <= x < SIZE and 0 <= y < SIZE:
        image.putpixel((x, y), color)


def _disc(image, cx, cy, radius, color, corners=False):
    for y in range(SIZE):
        for x in range(SIZE):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            inside = dx * dx + dy * dy <= radius * radius
            if not corners and abs(dx) + abs(dy) > radius + 0.6:
                inside = False
            if inside:
                _px(image, x, y, color)


# ------------------------------------------------------------------ texture --
def draw_handle(image):
    """Four 2 px columns = the four faces of the 1x1 haft."""
    for column in range(4):
        for offset in range(2):
            x = column * 2 + offset
            for y in range(SIZE):
                grain = (y + column * 7) % 9
                if grain == 0:
                    color = WOOD_DARK
                elif grain in (3, 6):
                    color = WOOD_LIGHT
                elif grain == 8:
                    color = WOOD_PALE
                else:
                    color = WOOD
                _px(image, x, y, color)
            # vine bands, staggered per face
            for start, length in (((column * 17 + 4) % 60, 8), ((column * 17 + 34) % 60, 6)):
                for step in range(length):
                    y = (start + step) % SIZE
                    _px(image, x, y, VINE_LIGHT if step == 0 else VINE)
            _px(image, x, 0, WOOD_DEEP)
            _px(image, x, SIZE - 1, WOOD_DEEP)
        _px(image, column * 2, 21 + column, MOSS)
        if column in (1, 3):
            _px(image, column * 2 + 1, 44, PETAL)


def draw_ring(image):
    """32x32: the open vine loop that becomes the wreath."""
    ox, oy, cell = 8, 0, 32
    cx = cy = 16.0
    radius = 14.0
    half = 2.4
    for y in range(cell):
        for x in range(cell):
            px, py = x + 0.5, y + 0.5
            dist = math.hypot(px - cx, py - cy)
            angle = math.degrees(math.atan2(py - cy, px - cx)) % 360.0
            if 200.0 < angle < 252.0:
                continue
            if not (radius - half <= dist <= radius + half):
                continue
            if dist < radius - half + 0.9 or dist > radius + half - 0.9:
                color = VINE_DEEP
            elif dist < radius - 0.4:
                color = VINE_LIGHT
            elif (x + y) % 6 == 0:
                color = VINE_PALE
            else:
                color = VINE
            _px(image, ox + x, oy + y, color)
    # leaf clusters hugging the band
    for angle in (18, 72, 126, 288, 336):
        radians = math.radians(angle)
        lx = cx + math.cos(radians) * (radius + half + 0.8)
        ly = cy + math.sin(radians) * (radius + half + 0.8)
        _disc(image, ox + lx, oy + ly, 1.7, LEAF)
        _px(image, ox + int(lx), oy + int(ly), LEAF_LIGHT)
        _px(image, ox + int(lx) + 1, oy + int(ly), LEAF_PALE)
    # blossoms on the band
    for angle in (90, 26, 158, 300):
        radians = math.radians(angle)
        fx = cx + math.cos(radians) * radius
        fy = cy + math.sin(radians) * radius
        _disc(image, ox + fx, oy + fy, 3.4, PETAL_DEEP)
        _disc(image, ox + fx, oy + fy, 2.5, PETAL)
        _disc(image, ox + fx, oy + fy, 1.2, PETAL_PALE)
        _px(image, ox + int(fx), oy + int(fy), CYAN)
    # buds and curls at the open ends
    for angle in (132, 344):
        radians = math.radians(angle)
        bx = cx + math.cos(radians) * (radius + 0.8)
        by = cy + math.sin(radians) * (radius + 0.8)
        _px(image, ox + int(bx), oy + int(by), CYAN_LIGHT)
        _px(image, ox + int(bx), oy + int(by) - 1, CYAN_PALE)

def draw_petal_cell(image, ox, oy, direction):
    """8x16 leaf-petal pointing in one of four directions."""
    for step in range(16):
        t = step / 15.0
        width = 1.5 + 3.2 * math.sin(math.pi * t) ** 0.8
        if direction == "n":
            y = 15 - step
        else:
            y = step
        for w in range(-int(width), int(width) + 1):
            x = 4 + w
            if abs(w) > width - 1:
                color = LEAF_PALE if t > 0.45 else LEAF_LIGHT
            elif abs(w) < 1:
                color = LEAF_LIGHT
            else:
                color = LEAF
            _px(image, ox + x, oy + y, color)
    tip_y = oy if direction == "n" else oy + 15
    _px(image, ox + 4, tip_y, PETAL_LIGHT)
    _px(image, ox + 4, tip_y + (1 if direction == "n" else -1), PETAL)


def draw_petal_horizontal(image, ox, oy, direction):
    """16x8 leaf-petal pointing left or right."""
    for step in range(16):
        t = step / 15.0
        width = 1.5 + 1.6 * math.sin(math.pi * t) ** 0.8
        x = step if direction == "e" else 15 - step
        for w in range(-int(width), int(width) + 1):
            y = 4 + w
            if abs(w) > width - 1:
                color = LEAF_PALE if t > 0.45 else LEAF_LIGHT
            elif abs(w) < 1:
                color = LEAF_LIGHT
            else:
                color = LEAF
            _px(image, ox + x, oy + y, color)
    tip_x = ox + 15 if direction == "e" else ox
    _px(image, tip_x, oy + 4, PETAL_LIGHT)
    _px(image, tip_x - 1 if direction == "e" else tip_x + 1, oy + 4, PETAL)


def draw_blossom(image, ox, oy):
    """12x12 five-petal blossom with a cyan heart."""
    for angle in range(0, 360, 72):
        radians = math.radians(angle)
        px = ox + 6 + math.cos(radians) * 3.0
        py = oy + 6 + math.sin(radians) * 3.0
        _disc(image, px, py, 2.4, PETAL_DEEP)
        _disc(image, px, py, 1.7, PETAL)
        _px(image, int(px), int(py), PETAL_LIGHT)
    _disc(image, ox + 6, oy + 6, 1.6, CYAN_LIGHT)
    _px(image, ox + 6, oy + 6, CYAN_PALE)


def draw_crystal(image, ox, oy):
    """12x16 faceted diamond."""
    widths = (2, 3, 5, 6, 7, 8, 9, 9, 8, 7, 6, 4, 3, 2)
    for row, width in enumerate(widths):
        left = (12 - width) // 2
        for x in range(left, left + width):
            edge = x == left or x == left + width - 1 or row in (0, len(widths) - 1)
            if edge:
                color = CRYSTAL_DEEP
            elif row <= 2:
                color = CRYSTAL_PALE
            elif row <= 5:
                color = CRYSTAL_LIGHT if x < 6 else CRYSTAL
            elif row <= 9:
                color = CRYSTAL if x < 6 else CRYSTAL_LIGHT
            elif row <= 11:
                color = CRYSTAL_DARK
            else:
                color = CYAN
            _px(image, ox + x, oy + row, color)
    for px, py in ((5, 4), (6, 5), (5, 8), (7, 7)):
        _px(image, ox + px, oy + py, CRYSTAL_PALE)
    _px(image, ox + 6, oy + 12, CYAN_PALE)


def draw_star(image, ox, oy):
    """12x12 four-point halo star."""
    cx = cy = 5.5
    for y in range(12):
        for x in range(12):
            dx, dy = abs(x - cx), abs(y - cy)
            if dx + dy <= 1.6:
                color = CRYSTAL_PALE
            elif dx * 1.4 + dy * 0.5 <= 2.4 or dy * 1.4 + dx * 0.5 <= 2.4:
                color = CYAN_LIGHT
            elif dx * 1.2 + dy * 0.4 <= 3.6 or dy * 1.2 + dx * 0.4 <= 3.6:
                color = CYAN
            else:
                continue
            _px(image, ox + x, oy + y, color)


def draw_tendril(image, ox, oy):
    """12x12 loose curl with two small leaves."""
    x, y, heading = 2.5, 9.5, math.radians(-80)
    for step in range(11):
        heading += math.radians(-27)
        x += math.cos(heading) * 0.85
        y += math.sin(heading) * 0.85
        _px(image, ox + int(round(x)), oy + int(round(y)),
            VINE_LIGHT if step < 8 else VINE)
    _px(image, ox + 3, oy + 3, LEAF)
    _px(image, ox + 4, oy + 2, LEAF_LIGHT)
    _px(image, ox + 7, oy + 6, LEAF_LIGHT)


def draw_wrap(image, ox, oy):
    """4x16 braided vine strip for the grip wraps."""
    for y in range(16):
        for x in range(4):
            diagonal = x * 2 - y
            if diagonal % 5 == 0:
                color = VINE_DEEP
            elif x < 2:
                color = VINE_LIGHT
            else:
                color = VINE
            _px(image, ox + x, oy + y, color)


def draw_end_grain(image, ox, oy):
    for y in range(2):
        for x in range(2):
            _px(image, ox + x, oy + y, WOOD_LIGHT if (x + y) % 2 else WOOD_PALE)


def make_texture() -> Image.Image:
    image = Image.new("RGBA", (SIZE, SIZE), CLEAR)
    draw_handle(image)
    draw_ring(image)
    draw_petal_cell(image, 8, 32, "n")
    draw_petal_cell(image, 16, 32, "s")
    draw_petal_horizontal(image, 24, 32, "e")
    draw_petal_horizontal(image, 40, 32, "w")
    draw_blossom(image, 40, 0)
    draw_crystal(image, 52, 0)
    draw_star(image, 40, 12)
    draw_tendril(image, 52, 16)
    draw_wrap(image, 56, 32)
    draw_end_grain(image, 60, 60)
    return image


# ------------------------------------------------------------------- model --
def region(x0: float, y0: float, x1: float, y1: float):
    scale = UV / SIZE
    return [round(x0 * scale, 4), round(y0 * scale, 4),
            round(x1 * scale, 4), round(y1 * scale, 4)]


HANDLE_NORTH = region(2, 0, 4, 64)
HANDLE_EAST = region(0, 0, 2, 64)
HANDLE_SOUTH = region(6, 0, 8, 64)
HANDLE_WEST = region(4, 0, 6, 64)
END_GRAIN = region(60, 60, 62, 62)
WRAP_UV = region(56, 32, 60, 48)
RING_UV = region(8, 0, 40, 32)
PETAL_N_UV = region(8, 32, 16, 48)
PETAL_S_UV = region(16, 32, 24, 48)
PETAL_E_UV = region(24, 40, 56, 48)
PETAL_W_UV = region(40, 32, 56, 40)
BLOSSOM_UV = region(40, 0, 52, 12)
CRYSTAL_UV = region(52, 0, 64, 16)
STAR_UV = region(40, 12, 52, 24)
TENDRIL_UV = region(52, 16, 64, 28)

DIR_ALL = ("north", "south", "east", "west", "up", "down")


def _faces(uv, directions, mirrored=True):
    out = {}
    for direction in directions:
        face_uv = list(uv)
        if mirrored and direction in ("south", "west", "down"):
            face_uv = [uv[2], uv[1], uv[0], uv[3]]
        out[direction] = {"uv": face_uv, "texture": "#0"}
    return out


def _check(name, low, high, rotation):
    for value in (*low, *high):
        if not (MIN_EXTENT <= value <= MAX_EXTENT):
            raise ValueError(f"{name}: coordinate {value} outside [{MIN_EXTENT}, {MAX_EXTENT}]")
    if rotation is not None and rotation not in ALLOWED_ANGLES:
        raise ValueError(f"{name}: illegal rotation {rotation}")


def solid(name, low, high, faces, rotation=None, origin=None):
    _check(name, low, high, rotation)
    element = {"name": name, "from": [round(v, 4) for v in low],
               "to": [round(v, 4) for v in high], "faces": faces}
    if rotation:
        element["rotation"] = {"origin": [round(v, 4) for v in origin],
                               "axis": "y", "angle": rotation, "rescale": False}
    return element


def card(name, low, high, uv, plane="z", rotation=None, origin=None, axis="y"):
    """Flat alpha card; exactly one zero-thickness axis."""
    directions = {"z": ("north", "south"), "x": ("east", "west"), "y": ("up", "down")}[plane]
    _check(name, low, high, rotation)
    element = {"name": name, "from": [round(v, 4) for v in low],
               "to": [round(v, 4) for v in high], "faces": _faces(uv, directions)}
    if rotation:
        element["rotation"] = {"origin": [round(v, 4) for v in origin],
                               "axis": axis, "angle": rotation, "rescale": False}
    return element


def make_model() -> dict:
    centre = (8.0, 19.2)
    elements = [
        # thin 1x1 haft (same proportions as Iron's own staves)
        solid("helve", (7.5, -14.6, 7.5), (8.5, 17.0, 8.5), {
            "north": {"uv": HANDLE_NORTH, "texture": "#0"},
            "east": {"uv": HANDLE_EAST, "texture": "#0"},
            "south": {"uv": HANDLE_SOUTH, "texture": "#0"},
            "west": {"uv": HANDLE_WEST, "texture": "#0"},
            "up": {"uv": END_GRAIN, "texture": "#0"},
            "down": {"uv": END_GRAIN, "texture": "#0"},
        }),
        # grip wraps and pommel, like the bandage rings on the reference staff
        solid("wrap_low", (7.3, -11.6, 7.3), (8.7, -10.8, 8.7),
              _faces(WRAP_UV, DIR_ALL)),
        solid("wrap_mid", (7.3, -3.4, 7.3), (8.7, -2.6, 8.7),
              _faces(WRAP_UV, DIR_ALL)),
        solid("wrap_high", (7.3, 5.4, 7.3), (8.7, 6.2, 8.7),
              _faces(WRAP_UV, DIR_ALL)),
        solid("pommel", (6.9, -15.6, 6.9), (9.1, -14.6, 9.1),
              _faces(END_GRAIN, DIR_ALL)),
        card("finial_leaf", (7.0, -15.8, 8.0), (9.0, -13.6, 8.0), PETAL_S_UV, "z",
             rotation=22.5, origin=(8.0, -14.7, 8.0), axis="x"),
    ]

    # wreath: one clean ring with two tilted companions, so it reads from any angle
    for index, (plane, angle, size) in enumerate((
            ("z", 0.0, 4.9), ("z", 22.5, 4.9), ("x", -45.0, 4.7))):
        if plane == "z":
            low = (centre[0] - size, centre[1] - size, 8.0)
            high = (centre[0] + size, centre[1] + size, 8.0)
        else:
            low = (8.0, centre[1] - size, 8.0 - size)
            high = (8.0, centre[1] + size, 8.0 + size)
        elements.append(card(
            f"wreath_{'abc'[index]}", low, high, RING_UV, plane,
            rotation=angle if angle else None,
            origin=(8.0, centre[1], 8.0) if angle else None))

    # floating crystal: a full front card plus a diagonal companion
    elements.append(card("crystal_a", (6.4, 16.9, 8.06), (9.6, 21.5, 8.06),
                         CRYSTAL_UV, "z"))
    elements.append(card("crystal_b", (8.06, 16.9, 6.4), (8.06, 21.5, 9.6),
                         CRYSTAL_UV, "x", rotation=45.0,
                         origin=(8.06, 19.2, 8.0)))

    # blossoms and the tendril curling out of the open loop
    elements.append(card("blossom_a", (4.8, 22.3, 8.94), (6.8, 24.3, 8.94), BLOSSOM_UV, "z"))
    elements.append(card("blossom_b", (11.3, 19.9, 8.94), (13.3, 21.9, 8.94), BLOSSOM_UV, "z"))
    elements.append(card("blossom_c", (8.9, 10.0, 8.78), (10.7, 11.8, 8.78), BLOSSOM_UV, "z"))
    elements.append(card("tendril", (1.4, 14.6, 8.6), (3.6, 16.8, 8.6), TENDRIL_UV, "z"))

    return {
        "credit": "Made for Iron's Spells: Addenda",
        "texture_size": [SIZE, SIZE],
        "gui_light": "front",
        "textures": {"0": TEXTURE_REF, "particle": TEXTURE_REF},
        "elements": elements,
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

    texture.resize((512, 512), Image.Resampling.NEAREST).save(
        DOCS / "wreath_staff_texture.png")
    render_model(
        model, texture, size=256, display=model["display"]["gui"],
        background=(0, 0, 0, 0), fit=0.84, shading=0.18,
    ).save(DOCS / "wreath_staff_icon.png")
    render_model(
        model, texture, size=512, display=None, view=(-0.55, -0.42, -0.72),
        background=(47, 49, 57, 255), fit=0.84, shading=0.36,
    ).save(DOCS / "wreath_staff_model.png")

    print(f"Generated {TEXTURE_PATH.relative_to(ROOT)} ({TEXTURE_PATH.stat().st_size} bytes)")
    print(f"Generated {MODEL_PATH.relative_to(ROOT)} "
          f"({len(model['elements'])} elements, {MODEL_PATH.stat().st_size} bytes)")
    print("Generated docs/art/wreath_staff/wreath_staff_java/legacy15/preview/*.png")


if __name__ == "__main__":
    main()
