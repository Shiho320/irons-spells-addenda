#!/usr/bin/env python3
"""Preview lightning rotations on the Thunder Tome's oblique cover.

The current inventory icon defines 0 degrees. Positive angles rotate
clockwise in the cover's plane. This script writes previews only; it does not
replace the in-game texture.

Run:
    python tools/preview_thunder_bolt_angles.py
    python tools/preview_thunder_bolt_angles.py --angles -60 -30 0 30 60
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from book_asset_common import ROOT
from generate_assets import (
    CLOTH,
    CLOTH_DARK,
    CLOTH_PALE,
    COVER,
    COVER_DARK,
    COVER_DEEP,
    COVER_LIGHT,
    CYAN,
    GUI_PATH,
    WHITE,
    make_gui_texture,
)

DEFAULT_ANGLES = (-45, -30, -15, 0, 15, 30, 45)
DEFAULT_OUTPUT_DIR = ROOT / "build" / "thunder_bolt_angles"
COVER_COLORS = {
    COVER_DEEP, COVER_DARK, COVER, COVER_LIGHT,
    CLOTH_DARK, CLOTH, CLOTH_PALE,
}
BOLT_COLORS = {CYAN, WHITE}

# The cover's two projected directions slope up-right and down-right.
# Their columns form the map from cover coordinates to image coordinates.
COVER_AXIS_UP = (1.0, -0.5)
COVER_AXIS_DOWN = (1.0, 0.5)


def bolt_center(icon: Image.Image) -> tuple[float, float]:
    pixels = [(x, y) for y in range(icon.height) for x in range(icon.width)
              if icon.getpixel((x, y)) in BOLT_COLORS]
    if not pixels:
        raise ValueError("The current Thunder Tome icon has no lightning pixels")
    return (sum(x for x, _ in pixels) / len(pixels),
            sum(y for _, y in pixels) / len(pixels))


def rotate_on_cover(
    angle: float,
    base: Image.Image,
    current: Image.Image,
    center: tuple[float, float],
) -> Image.Image:
    """Inverse-sample the bolt through a cover-plane affine rotation."""
    if angle == 0:
        return current.copy()

    result = base.copy()
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)
    ux, uy = COVER_AXIS_UP
    vx, vy = COVER_AXIS_DOWN
    determinant = ux * vy - vx * uy
    cx, cy = center

    for y in range(result.height):
        for x in range(result.width):
            if base.getpixel((x, y)) not in COVER_COLORS:
                continue

            dx, dy = x - cx, y - cy
            cover_u = (vy * dx - vx * dy) / determinant
            cover_v = (-uy * dx + ux * dy) / determinant
            source_u = cosine * cover_u + sine * cover_v
            source_v = -sine * cover_u + cosine * cover_v
            source_x = cx + ux * source_u + vx * source_v
            source_y = cy + uy * source_u + vy * source_v
            sx, sy = math.floor(source_x + 0.5), math.floor(source_y + 0.5)
            if 0 <= sx < current.width and 0 <= sy < current.height:
                color = current.getpixel((sx, sy))
                if color in BOLT_COLORS:
                    result.putpixel((x, y), color)
    return result


def angle_name(angle: float) -> str:
    number = f"{abs(angle):g}".replace(".", "p")
    return f"{'m' if angle < 0 else 'p'}{number}"


def make_comparison(items: list[tuple[float, Image.Image]], scale: int = 16) -> Image.Image:
    columns = min(4, len(items))
    rows = math.ceil(len(items) / columns)
    margin = 16
    label_height = 32
    icon_size = 16 * scale
    tile_width = icon_size + margin * 2
    tile_height = icon_size + label_height + margin * 2
    sheet = Image.new("RGB", (columns * tile_width, rows * tile_height), (28, 31, 39))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        font = ImageFont.load_default()

    for index, (angle, icon) in enumerate(items):
        left = (index % columns) * tile_width + margin
        top = (index // columns) * tile_height + margin
        label = f"{angle:g} deg" + ("  (current)" if angle == 0 else "")
        draw.text((left, top), label, fill=(238, 241, 247), font=font)
        background = Image.new("RGBA", (icon_size, icon_size), (0, 0, 0, 255))
        bg_draw = ImageDraw.Draw(background)
        for y in range(16):
            for x in range(16):
                color = (63, 66, 75, 255) if (x + y) % 2 else (55, 58, 67, 255)
                bg_draw.rectangle((x * scale, y * scale,
                                   (x + 1) * scale - 1, (y + 1) * scale - 1), fill=color)
        background.alpha_composite(icon.resize((icon_size, icon_size), Image.Resampling.NEAREST))
        sheet.paste(background.convert("RGB"), (left, top + label_height))
    return sheet


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--angles", type=float, nargs="+", default=DEFAULT_ANGLES,
                        help="angles in degrees; positive is clockwise on the cover")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR,
                        help="directory for 16x16 variants and comparison.png")
    args = parser.parse_args()
    if any(not math.isfinite(angle) for angle in args.angles):
        parser.error("angles must be finite numbers")
    if len({angle_name(angle) for angle in args.angles}) != len(args.angles):
        parser.error("angles must have distinct output names")

    with Image.open(GUI_PATH) as image:
        current = image.convert("RGBA")
    clean_cover = make_gui_texture(with_lightning=False)
    if current.size != clean_cover.size:
        parser.error("the current Thunder Tome icon must be 16x16")
    base = current.copy()
    for y in range(current.height):
        for x in range(current.width):
            if current.getpixel((x, y)) in BOLT_COLORS:
                base.putpixel((x, y), clean_cover.getpixel((x, y)))
    center = bolt_center(current)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    previews = []
    for angle in args.angles:
        icon = rotate_on_cover(angle, base, current, center)
        icon.save(args.output_dir / f"bolt_{angle_name(angle)}.png")
        previews.append((angle, icon))
    make_comparison(previews).save(args.output_dir / "comparison.png")
    print(f"Wrote {len(previews)} sprites and comparison.png to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
