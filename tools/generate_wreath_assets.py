#!/usr/bin/env python3
"""Generate the 0.2.2 Wreath / Magic Wreath item icons and head-model textures.

The wearable wreath is a small 3D model rendered around the humanoid head (in
the spirit of Create's engineer goggles), not an armor layer.  The model uses a
32x32 texture with three 16x16 tiles: leaves, lilies and cornflowers.

Run:
    python tools/generate_wreath_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
ITEM_DIR = ASSETS / "textures" / "item"
MODEL_DIR = ASSETS / "textures" / "models"
DOCS = ROOT / "docs" / "preview"


PLAIN = {
    "outline": (23, 49, 20, 255),
    "leaf_dark": (34, 74, 30, 255),
    "leaf": (58, 118, 43, 255),
    "leaf_light": (92, 160, 62, 255),
    "leaf_pale": (139, 201, 94, 255),
    "flower_dark": (32, 53, 133, 255),
    "flower": (61, 96, 204, 255),
    "flower_light": (111, 148, 255, 255),
    "flower_pale": (204, 220, 255, 255),
    "lily": (245, 244, 227, 255),
    "lily_shade": (207, 207, 180, 255),
    "lily_center": (255, 255, 245, 255),
    "spark": (255, 255, 225, 255),
}

MAGIC = {
    "outline": (15, 40, 33, 255),
    "leaf_dark": (24, 64, 54, 255),
    "leaf": (44, 108, 86, 255),
    "leaf_light": (76, 156, 126, 255),
    "leaf_pale": (126, 204, 170, 255),
    "flower_dark": (70, 38, 130, 255),
    "flower": (123, 79, 209, 255),
    "flower_light": (183, 140, 255, 255),
    "flower_pale": (230, 210, 255, 255),
    "lily": (228, 220, 255, 255),
    "lily_shade": (180, 160, 220, 255),
    "lily_center": (255, 250, 255, 255),
    "spark": (127, 231, 255, 255),
}


def _px(image: Image.Image, x: int, y: int, color) -> None:
    if 0 <= x < image.width and 0 <= y < image.height:
        image.putpixel((x, y), color)


def _leaf_ring(image: Image.Image, magic: bool) -> None:
    palette = MAGIC if magic else PLAIN
    for y in range(16):
        for x in range(16):
            dx = x - 7.5
            dy = y - 7.5
            distance = (dx * dx + dy * dy) ** 0.5
            if 4.6 <= distance <= 6.8:
                if distance > 6.4 or distance < 5.0:
                    color = palette["leaf_dark"]
                elif (x + y) % 3 == 0:
                    color = palette["leaf_light"]
                else:
                    color = palette["leaf"]
                _px(image, x, y, color)

    for x, y, color in (
        (7, 0, "leaf_light"), (8, 0, "leaf"), (5, 2, "leaf_pale"),
        (2, 5, "leaf_light"), (1, 8, "leaf"), (2, 11, "leaf_light"),
        (5, 14, "leaf"), (8, 15, "leaf_light"), (11, 14, "leaf"),
        (14, 11, "leaf_light"), (15, 8, "leaf"), (14, 5, "leaf_pale"),
        (11, 2, "leaf_light"), (10, 1, "leaf"),
    ):
        _px(image, x, y, palette[color])

    for x, y in ((7, 1), (8, 1), (4, 3), (3, 4), (1, 6), (1, 9),
                 (3, 12), (4, 13), (7, 14), (8, 14), (11, 13),
                 (13, 12), (14, 9), (14, 6), (13, 4), (11, 3)):
        _px(image, x, y, palette["outline"])

    if magic:
        for x, y in ((4, 2), (12, 3), (3, 10), (10, 12), (12, 9)):
            _px(image, x, y, palette["spark"])


def _cornflower(image: Image.Image, x: int, y: int, magic: bool) -> None:
    palette = MAGIC if magic else PLAIN
    _px(image, x + 1, y, palette["flower_dark"])
    _px(image, x, y + 1, palette["flower"])
    _px(image, x + 1, y + 1, palette["flower_pale"])
    _px(image, x + 2, y + 1, palette["flower"])
    _px(image, x + 1, y + 2, palette["flower_light"])
    _px(image, x, y + 2, palette["flower_dark"])
    _px(image, x + 2, y + 2, palette["flower_dark"])
    if magic:
        _px(image, x + 1, y + 1, palette["spark"])


def _lily(image: Image.Image, x: int, y: int, magic: bool) -> None:
    palette = MAGIC if magic else PLAIN
    _px(image, x + 1, y, palette["lily"])
    _px(image, x, y + 1, palette["lily"])
    _px(image, x + 1, y + 1, palette["lily_center"])
    _px(image, x + 2, y + 1, palette["lily"])
    _px(image, x + 1, y + 2, palette["lily_shade"])
    _px(image, x + 1, y + 3, palette["leaf_dark"])
    if magic:
        _px(image, x + 1, y + 1, palette["spark"])


def make_icon(magic: bool) -> Image.Image:
    image = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    _leaf_ring(image, magic)
    _cornflower(image, 6, 0, magic)
    _lily(image, 0, 4, magic)
    _lily(image, 13, 4, magic)
    _cornflower(image, 6, 13, magic)
    palette = MAGIC if magic else PLAIN
    _px(image, 7, 12, palette["flower_dark"])
    _px(image, 8, 12, palette["flower"])
    _px(image, 7, 13, palette["flower_light"])
    return image


def _leaf_tile(image: Image.Image, ox: int, oy: int, magic: bool) -> None:
    palette = MAGIC if magic else PLAIN
    for y in range(16):
        for x in range(16):
            _px(image, ox + x, oy + y, palette["leaf_dark"])
    for x in range(1, 15):
        for y in range(1, 15):
            _px(image, ox + x, oy + y, palette["leaf"])
    # Woven leaf bunches: alternating light/dark ovals with a central vein.
    for cx, cy, size in ((4, 5, 3), (11, 4, 3), (7, 11, 4), (13, 12, 2), (2, 12, 2)):
        for dy in range(-size, size + 1):
            for dx in range(-size, size + 1):
                if abs(dx) + abs(dy) <= size:
                    _px(image, ox + cx + dx, oy + cy + dy,
                        palette["leaf_light"] if (dx + dy) % 2 else palette["leaf_pale"])
        _px(image, ox + cx, oy + cy, palette["leaf_dark"])
        _px(image, ox + cx, oy + cy + size - 1, palette["leaf_dark"])
    for x, y in ((1, 2), (14, 3), (3, 14), (12, 1), (8, 8)):
        _px(image, ox + x, oy + y, palette["leaf_light"])


def _flower_sprite(image: Image.Image, cx: int, cy: int, magic: bool, lily: bool) -> None:
    palette = MAGIC if magic else PLAIN
    petal = palette["lily"] if lily else palette["flower"]
    pale = palette["lily_center"] if lily else palette["flower_pale"]
    light = palette["lily_shade"] if lily else palette["flower_light"]
    # 5x5 five-petal flower with a pale center.
    for dx, dy in ((0, -2), (-2, -1), (2, -1), (-1, 1), (1, 1), (0, 2)):
        _px(image, cx + dx, cy + dy, petal)
    _px(image, cx, cy, pale)
    _px(image, cx - 1, cy, light)
    _px(image, cx, cy - 1, light)
    if magic:
        _px(image, cx, cy, palette["spark"])


def _flower_tile(image: Image.Image, ox: int, oy: int, magic: bool, lily: bool) -> None:
    palette = MAGIC if magic else PLAIN
    # Transparent tile with one large flower and two smaller buds/leaves.
    _flower_sprite(image, ox + 8, oy + 8, magic, lily)
    _flower_sprite(image, ox + 3, oy + 3, magic, lily)
    _flower_sprite(image, ox + 13, oy + 12, magic, lily)
    for x, y in ((1, 8), (14, 7), (8, 1), (7, 14)):
        _px(image, ox + x, oy + y, palette["leaf_dark"])
        _px(image, ox + x + 1, oy + y, palette["leaf"])


def make_head_texture(magic: bool) -> Image.Image:
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _leaf_tile(image, 0, 0, magic)
    _flower_tile(image, 16, 0, magic, True)
    _flower_tile(image, 0, 16, magic, False)
    return image


def main() -> None:
    ITEM_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    for item_id, magic in (("wreath", False), ("magic_wreath", True)):
        icon = make_icon(magic)
        head = make_head_texture(magic)
        icon.save(ITEM_DIR / f"{item_id}.png")
        head.save(MODEL_DIR / f"{item_id}_head.png")
        icon.resize((256, 256), Image.Resampling.NEAREST).save(DOCS / f"{item_id}_icon.png")
        head.resize((512, 512), Image.Resampling.NEAREST).save(DOCS / f"{item_id}_head_texture.png")

    print("Generated wreath / magic_wreath icons, head-model textures and previews.")


if __name__ == "__main__":
    main()
