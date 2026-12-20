#!/usr/bin/env python3
"""Generate the gold crown family's first-pass icons, head textures and previews.

The head texture keeps Iron's 96x96 atlas layout for the Tarnished Crown helmet
so the addon crown can reuse the same two-band silhouette (a taller inner crown
and a thin outer ring).  The pixels themselves are original palettes: the
reference art is only used to line up the 9x9 tiles.  The gleaming crown uses
the gold ramp; the eight school crowns keep the silhouette and UVs but replace
the whole ramp with their forged materials: cinder essence + fire rune,
permafrost shard + ice rune, magic wreath + nature rune, lightning rune +
energized core, holy rune + holy gold ingot, evocation rune + high seal, and
ender rune + void echo, plus Crimson Essence's dark-red palette for the crown
without a recipe yet.  The worn preview is an offline software render of the
same bands on a simple mannequin head.

Run:
    python tools/generate_gleaming_gold_crown_assets.py
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from holy_cross_render import render_model

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
ITEM_DIR = ASSETS / "textures" / "item"
MODEL_DIR = ASSETS / "models" / "item"
HEAD_DIR = ASSETS / "textures" / "models"
DOCS = ROOT / "docs" / "preview"

# Deep outline -> bright gold -> warm white glint.  The same gold ramp is
# used by the item icon and the head atlas.
PALETTE = {
    ".": (0, 0, 0, 0),
    "K": (79, 37, 10, 255),
    "D": (122, 66, 17, 255),
    "S": (163, 96, 25, 255),
    "M": (204, 136, 36, 255),
    "B": (236, 176, 54, 255),
    "H": (255, 216, 108, 255),
    "W": (255, 246, 205, 255),
    "X": (255, 253, 234, 255),
}

# School variants do not keep the gleaming gold body.  Their ramps come from the
# materials used to forge them: cinder essence + fire rune (ember), permafrost
# shard + ice rune (frost), magic wreath + nature rune (sylvan).  These values
# are also documented in docs/content.md; changing them changes the crown sets.
EMBER_PALETTE = {
    **PALETTE,
    "K": (10, 7, 7, 255),
    "D": (30, 18, 18, 255),
    "S": (74, 51, 51, 255),
    "M": (86, 42, 0, 255),
    "B": (153, 53, 0, 255),
    "H": (193, 109, 11, 255),
    "W": (255, 230, 160, 255),
    "X": (255, 242, 169, 255),
}
FROST_PALETTE = {
    **PALETTE,
    "K": (11, 27, 46, 255),
    "D": (15, 44, 74, 255),
    "S": (26, 94, 150, 255),
    "M": (66, 184, 244, 255),
    "B": (19, 156, 255, 255),
    "H": (135, 205, 241, 255),
    "W": (241, 250, 255, 255),
    "X": (255, 255, 255, 255),
}
SYLVAN_PALETTE = {
    **PALETTE,
    "K": (15, 40, 33, 255),
    "D": (24, 64, 54, 255),
    "S": (44, 108, 86, 255),
    "M": (76, 156, 126, 255),
    "B": (76, 156, 126, 255),
    "H": (126, 204, 170, 255),
    "W": (183, 140, 255, 255),
    "X": (127, 231, 255, 255),
}
THUNDER_PALETTE = {
    **PALETTE,
    "K": (15, 16, 32, 255),
    "D": (30, 35, 66, 255),
    "S": (58, 63, 120, 255),
    "M": (92, 90, 165, 255),
    "B": (111, 108, 194, 255),
    "H": (194, 192, 255, 255),
    "W": (244, 243, 255, 255),
    "X": (127, 231, 255, 255),
}
HOLY_GOLD_PALETTE = {
    **PALETTE,
    "K": (42, 28, 12, 255),
    "D": (90, 58, 14, 255),
    "S": (128, 96, 26, 255),
    "M": (198, 143, 37, 255),
    "B": (238, 190, 83, 255),
    "H": (255, 251, 236, 255),
    "W": (255, 255, 255, 255),
    "X": (255, 253, 225, 255),
}
EVOKER_PALETTE = {
    **PALETTE,
    "K": (18, 15, 24, 255),
    "D": (28, 58, 44, 255),
    "S": (46, 106, 74, 255),
    "M": (127, 90, 184, 255),
    "B": (127, 90, 184, 255),
    "H": (221, 177, 74, 255),
    "W": (244, 240, 255, 255),
    "X": (255, 229, 148, 255),
}
WATCHER_PALETTE = {
    **PALETTE,
    "K": (21, 12, 43, 255),
    "D": (51, 32, 84, 255),
    "S": (89, 52, 133, 255),
    "M": (116, 70, 166, 255),
    "B": (146, 83, 199, 255),
    "H": (211, 145, 246, 255),
    "W": (195, 255, 223, 255),
    "X": (116, 207, 186, 255),
}
# The opaque red ramp is sampled from Iron's blood_vial.png (Crimson Essence,
# displayed as 猩红精华瓶): #321E21 / #420000 / #5B0716 / #802D4E / #8C2538 /
# #B74C60.  W and X are pale rose highlights derived from #B74C60 by mixing
# with white so the crown's existing central gem / sparkle inks stay visible.
FALLEN_ANGEL_PALETTE = {
    **PALETTE,
    "K": (50, 30, 33, 255),
    "D": (66, 0, 0, 255),
    "S": (91, 7, 22, 255),
    "M": (128, 45, 78, 255),
    "B": (140, 37, 56, 255),
    "H": (183, 76, 96, 255),
    "W": (212, 148, 160, 255),
    "X": (223, 174, 183, 255),
}

CROWN_PALETTES = (
    ("gleaming_gold_crown", PALETTE),
    ("ember_crown", EMBER_PALETTE),
    ("frost_crown", FROST_PALETTE),
    ("sylvan_crown", SYLVAN_PALETTE),
    ("thunder_crown", THUNDER_PALETTE),
    ("holy_gold_crown", HOLY_GOLD_PALETTE),
    ("evoker_crown", EVOKER_PALETTE),
    ("watcher_crown", WATCHER_PALETTE),
    ("fallen_angel_crown", FALLEN_ANGEL_PALETTE),
)

# The first pass keeps the Tarnished Crown icon's 13x8-like silhouette so it
# reads as the "cleaned and gilded" counterpart.  Boundary pixels get a dark
# outline like the reference icon, the interior gets the brighter gold ramp,
# and three off-silhouette glints make the item read as "gleaming".
ICON_MASK = {
    (7, 4),
    (4, 5), (6, 5), (7, 5), (8, 5), (10, 5),
    *((x, 6) for x in range(2, 13)),
    *((x, 7) for x in range(1, 14)),
    *((x, 8) for x in range(2, 13)),
    (4, 9), (6, 9), (7, 9), (8, 9), (10, 9),
    (6, 10), (7, 10), (8, 10),
    (7, 11),
}
ICON_SPARKLES = ((3, 2), (12, 3), (14, 9))

# Iron's Tarnished Crown helmet texture is a 96x96 atlas with two 9x9 tiles per
# cardinal face: a taller inner crown and a one-pixel-tall outer ring.  Keeping
# the tile coordinates lets the addon model mirror the wearer's silhouette
# without shipping or copying Iron's texture.
ATLAS_SIZE = 96
TILE = 9
INNER_TILES = {
    "north": (9, 6),
    "east": (0, 6),
    "south": (27, 6),
    "west": (18, 6),
}
OUTER_TILES = {
    "north": (45, 6),
    "east": (36, 6),
    "south": (63, 6),
    "west": (54, 6),
}

INNER_FACES = {
    "north": (
        "....W....",
        ".B..H..B.",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "DSBBWBBSD",
        ".S..D..S.",
        ".........",
        ".........",
        ".........",
    ),
    "east": (
        "....W....",
        "....H....",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "....D....",
        ".........",
        ".........",
        ".........",
    ),
    "south": (
        ".........",
        "..B...B..",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "..S...S..",
        ".........",
        ".........",
        ".........",
    ),
    "west": (
        "....W....",
        "....H....",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "DSBBWBBSD",
        "....D....",
        ".........",
        ".........",
        ".........",
    ),
}

OUTER_FACES = {
    face: (
        ".........",
        ".........",
        ".........",
        "BHBWBHBHB",
        ".........",
        ".........",
        ".........",
        ".........",
        ".........",
    )
    for face in INNER_TILES
}

# Shared with CrownHeadModel.java.  Values use the player head's local space:
# the head cube spans y -8..0, so the crown top sits -9.24 (above the head).
INNER_HALF = 4.55
OUTER_HALF = 4.85
CROWN_TOP = -9.24
ROW_HEIGHT = 0.72
CROWN_BOTTOM = CROWN_TOP + TILE * ROW_HEIGHT


def paint(image: Image.Image, origin_x: int, origin_y: int, rows, *,
          title: str, palette: dict) -> None:
    assert len(rows) == 9, f"{title}: expected 9 rows"
    for row_index, row in enumerate(rows):
        assert len(row) == 9, f"{title}[{row_index}]: expected 9 columns"
        for col_index, ink in enumerate(row):
            image.putpixel(
                (origin_x + col_index, origin_y + row_index),
                palette[ink],
            )


def make_icon(palette: dict) -> Image.Image:
    image = Image.new("RGBA", (16, 16), palette["."])

    def boundary(x: int, y: int) -> bool:
        return any(
            (x + dx, y + dy) not in ICON_MASK
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                           (1, 1), (-1, -1), (1, -1), (-1, 1))
        )

    for x, y in ICON_MASK:
        if (x, y) in ((7, 5), (7, 7)):
            ink = "X" if (x, y) == (7, 7) else "W"
        elif boundary(x, y) and (y >= 9 or x >= 11):
            ink = "K"
        elif boundary(x, y) and (x >= 10 or y >= 8):
            ink = "D"
        elif boundary(x, y):
            ink = "S"
        elif y <= 7:
            ink = "H" if x <= 9 else "B"
        elif y == 8:
            ink = "B" if x <= 8 else "M"
        elif y == 9:
            ink = "M" if x <= 7 else "S"
        else:
            ink = "S" if x <= 7 else "D"
        image.putpixel((x, y), palette[ink])
    for x, y in ICON_SPARKLES:
        image.putpixel((x, y), palette["X"])
    return image


def make_head_texture(palette: dict) -> Image.Image:
    image = Image.new("RGBA", (ATLAS_SIZE, ATLAS_SIZE), palette["."])
    for face, origin in INNER_TILES.items():
        paint(image, *origin, INNER_FACES[face], title=f"inner {face}", palette=palette)
    for face, origin in OUTER_TILES.items():
        paint(image, *origin, OUTER_FACES[face], title=f"outer {face}", palette=palette)
    return image


def checker(size: tuple[int, int], cell: int = 16) -> Image.Image:
    image = Image.new("RGBA", size, (102, 106, 118, 255))
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2 == 0:
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill=(126, 130, 142, 255))
    return image


def _uv(origin: tuple[int, int]) -> list[float]:
    """Atlas pixel rectangle -> the 0..16 UV space used by JSON previews."""
    u, v = origin
    scale = 16.0 / ATLAS_SIZE
    return [u * scale, v * scale, (u + TILE) * scale, (v + TILE) * scale]


def make_preview_head_skin() -> Image.Image:
    """A flat, original 64x32 mannequin skin used only by the offline preview."""
    image = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    hair = (61, 42, 31, 255)
    hair_light = (83, 57, 42, 255)
    skin = (211, 168, 126, 255)
    skin_light = (224, 184, 145, 255)
    white = (244, 240, 232, 255)
    iris = (54, 89, 82, 255)
    mouth = (125, 71, 58, 255)

    def fill_tile(x: int, y: int, rows) -> None:
        for row_index, row in enumerate(rows):
            for col_index, ink in enumerate(row):
                image.putpixel((x + col_index, y + row_index), {
                    "h": hair, "H": hair_light, "s": skin,
                    "L": skin_light,
                    "w": white, "i": iris, "m": mouth,
                }[ink])

    side = (
        "hhhhhhhh",
        "hhHhhHhh",
        "hssssssh",
        "ssssssss",
        "sLssssss",
        "ssssssss",
        "ssssssss",
        "ssssssss",
    )
    front = (
        "hhhhhhhh",
        "hHhhhHhh",
        "hssssssh",
        "ssssssss",
        "swiswiws",
        "ssssssss",
        "sssmmsss",
        "ssssssss",
    )
    back = (
        "hhhhhhhh",
        "hhhhhhhh",
        "hhHhhHhh",
        "hhhhhhhh",
        "hhhhhhhh",
        "hssssssh",
        "ssssssss",
        "ssssssss",
    )
    top = (
        "hHhhHhhh",
        "hhhHhhhh",
        "HhhhhHhh",
        "hhHhhhhh",
        "hhhhhHhh",
        "hhHhhhhh",
        "hhhhHhhh",
        "HhhhhHhh",
    )
    fill_tile(0, 0, top)
    fill_tile(8, 8, front)
    fill_tile(0, 8, side)
    fill_tile(16, 8, side)
    fill_tile(24, 8, back)
    return image


def make_preview_model(palette: dict) -> tuple[dict, dict[str, Image.Image]]:
    """Build an item-JSON-like scene for holy_cross_render.render_model."""
    head = {
        "name": "preview_head",
        "from": [-4.0, 0.0, -4.0],
        "to": [4.0, 8.0, 4.0],
        "faces": {
            "north": {"texture": "#head", "uv": [2, 4, 4, 8]},
            "south": {"texture": "#head", "uv": [6, 4, 8, 8]},
            "east": {"texture": "#head", "uv": [0, 4, 2, 8]},
            "west": {"texture": "#head", "uv": [4, 4, 6, 8]},
            "up": {"texture": "#head", "uv": [0, 0, 2, 4]},
            "down": {"texture": "#head", "uv": [4, 0, 6, 4]},
        },
    }

    def band(name: str, half: float, tiles: dict[str, tuple[int, int]]) -> dict:
        return {
            "name": name,
            # Preview space is y-up; Java's player-head space is y-down.
            "from": [-half, -CROWN_BOTTOM, -half],
            "to": [half, -CROWN_TOP, half],
            "faces": {
                face: {"texture": "#0", "uv": _uv(tiles[face])}
                for face in ("north", "south", "east", "west")
            },
        }

    model = {
        "elements": [
            head,
            band("inner_crown", INNER_HALF, INNER_TILES),
            band("outer_ring", OUTER_HALF, OUTER_TILES),
        ],
    }
    textures = {"#0": make_head_texture(palette), "#head": make_preview_head_skin()}
    return model, textures


def make_worn_preview(palette: dict) -> Image.Image:
    model, textures = make_preview_model(palette)
    background = (27, 32, 40, 255)
    views = (
        (0.55, 0.24, -1.0),   # three-quarter front
        (-0.55, 0.20, 1.0),   # three-quarter back
    )
    panels = [
        render_model(
            model,
            textures,
            size=512,
            view=view,
            background=background,
            fit=0.78,
            shading=0.30,
        )
        for view in views
    ]
    sheet = Image.new("RGBA", (1024, 512), background)
    for index, panel in enumerate(panels):
        sheet.alpha_composite(panel, (index * 512, 0))
    return sheet


def main() -> None:
    ITEM_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    HEAD_DIR.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    for item_id, palette in CROWN_PALETTES:
        icon = make_icon(palette)
        head = make_head_texture(palette)
        icon.save(ITEM_DIR / f"{item_id}.png")
        head.save(HEAD_DIR / f"{item_id}.png")
        (MODEL_DIR / f"{item_id}.json").write_text(
            json.dumps({
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"irons_spells_addenda:item/{item_id}"},
            }, indent=2) + "\n",
            encoding="utf-8",
        )

        icon_preview = checker((256, 256), 16)
        icon_preview.alpha_composite(icon.resize((256, 256), Image.Resampling.NEAREST))
        icon_preview.save(DOCS / f"{item_id}_icon.png")

        head_preview = checker((768, 768), 24)
        head_preview.alpha_composite(head.resize((768, 768), Image.Resampling.NEAREST))
        head_preview.save(DOCS / f"{item_id}_head_texture.png")

        make_worn_preview(palette).save(DOCS / f"{item_id}_worn.png")
        print(f"Generated {item_id} icon, head texture, item model and previews.")


if __name__ == "__main__":
    main()
