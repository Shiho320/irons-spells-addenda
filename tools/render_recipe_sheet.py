"""Render a 3x3 crafting-diagram image for the Wreath Staff recipe.

The diagram uses the real item art: vanilla block textures for the amethyst
cluster, cornflower and oak log, the addon's Magic Wreath icon, Iron's own
Graybeard Staff model rendered through the shared software renderer, and the
Wreath Staff's GUI render as the result.

Run:
    python tools/render_recipe_sheet.py
"""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

from holy_cross_render import render_model
import wreath_staff_composite

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
DOCS = ROOT / "docs"
VANILLA = ROOT / "build" / "moddev" / "artifacts" / "neoforge-21.1.265-client-extra-aka-minecraft-resources.jar"
IRONS = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))

CELL = 64
GAP = 10
MARGIN = 14
BACKGROUND = (52, 54, 62, 255)
SLOT = (72, 74, 84, 255)
SLOT_EDGE = (96, 99, 110, 255)


def vanilla_texture(member: str) -> Image.Image:
    with zipfile.ZipFile(VANILLA) as jar:
        data = jar.read(member)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def irons_graybeard_icon(size: int = CELL) -> Image.Image:
    with zipfile.ZipFile(IRONS) as jar:
        model = json.loads(jar.read("assets/irons_spellbooks/models/item/graybeard_staff.json"))
        texture = Image.open(io.BytesIO(
            jar.read("assets/irons_spellbooks/textures/item/graybeard_staff.png"))).convert("RGBA")
    return render_model(
        model, texture, size=size, display=model["display"]["gui"],
        background=(0, 0, 0, 0), fit=0.9, shading=0.18,
    )


def wreath_staff_icon(size: int = CELL) -> Image.Image:
    model, texture = wreath_staff_composite.load()
    return render_model(
        model, texture, size=size, display=model["display"]["gui"],
        background=(0, 0, 0, 0), fit=0.9, shading=0.18,
    )


def scale_icon(image: Image.Image, size: int = CELL) -> Image.Image:
    return image.resize((size, size), Image.Resampling.NEAREST)


def main() -> None:
    icons = {
        "amethyst": scale_icon(vanilla_texture("assets/minecraft/textures/block/amethyst_cluster.png")),
        "cornflower": scale_icon(vanilla_texture("assets/minecraft/textures/block/cornflower.png")),
        "log": scale_icon(vanilla_texture("assets/minecraft/textures/block/oak_log_top.png")),
        "magic_wreath": scale_icon(Image.open(ASSETS / "textures/item/magic_wreath.png").convert("RGBA")),
        "graybeard": irons_graybeard_icon(),
        "result": wreath_staff_icon(),
    }
    # Row-major 3x3 grid; None marks an empty slot.
    grid = [
        None, icons["amethyst"], icons["magic_wreath"],
        None, icons["graybeard"], None,
        icons["log"], icons["cornflower"], None,
    ]

    grid_w = CELL * 3 + GAP * 2
    width = MARGIN * 2 + grid_w + 46 + CELL
    height = MARGIN * 2 + CELL * 3 + GAP * 2
    canvas = Image.new("RGBA", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)

    for index, icon in enumerate(grid):
        row, col = divmod(index, 3)
        x = MARGIN + col * (CELL + GAP)
        y = MARGIN + row * (CELL + GAP)
        draw.rectangle([x - 2, y - 2, x + CELL + 1, y + CELL + 1], fill=SLOT, outline=SLOT_EDGE)
        if icon is not None:
            canvas.alpha_composite(icon, (x, y))

    # arrow + result
    arrow_x = MARGIN + grid_w + 14
    arrow_y = MARGIN + CELL + CELL // 2
    draw.line([arrow_x, arrow_y, arrow_x + 18, arrow_y], fill=(210, 214, 226, 255), width=3)
    draw.polygon([
        (arrow_x + 18, arrow_y - 5), (arrow_x + 26, arrow_y), (arrow_x + 18, arrow_y + 5),
    ], fill=(210, 214, 226, 255))
    result_x = arrow_x + 32
    result_y = MARGIN + CELL
    draw.rectangle(
        [result_x - 2, result_y - 2, result_x + CELL + 1, result_y + CELL + 1],
        fill=SLOT, outline=SLOT_EDGE)
    canvas.alpha_composite(icons["result"], (result_x, result_y))

    DOCS.mkdir(parents=True, exist_ok=True)
    out = DOCS / "reference_wreath_staff_recipe.png"
    canvas.save(out)
    print(f"Generated {out.relative_to(ROOT)} ({width}x{height})")


if __name__ == "__main__":
    main()
