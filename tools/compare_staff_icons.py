"""Compose an inventory-render comparison: Wreath Staff vs Iron's own Ice Staff.

Both halves are rendered through the same software renderer with the same
``display.gui`` transform Iron's Spells uses, so the image documents that the
addon staff shares the original mod's 3D inventory presentation.

Run:
    python tools/compare_staff_icons.py
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from holy_cross_render import render_model
import wreath_staff_composite

ROOT = Path(__file__).resolve().parent.parent
IRONS_JAR = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))
OUT = ROOT / "docs" / "preview" / "wreath_staff_vs_iron_staff.png"
BLOCK = 24  # checkerboard cell size


def load_from_jar(zip_path: Path, member: str):
    import zipfile

    with zipfile.ZipFile(zip_path) as jar:
        return jar.read(member)


def checkerboard(size: int, color=(58, 60, 68, 255), alt=(52, 54, 62, 255)) -> Image.Image:
    image = Image.new("RGBA", (size, size), color)
    for y in range(0, size, BLOCK):
        for x in range(0, size, BLOCK):
            if (x // BLOCK + y // BLOCK) % 2:
                image.paste(alt, (x, y, min(x + BLOCK, size), min(y + BLOCK, size)))
    return image


def render_scepter(model: dict, texture: Image.Image, size: int) -> Image.Image:
    return render_model(
        model, texture, size=size, display=model["display"]["gui"],
        background=(0, 0, 0, 0), fit=0.9, shading=0.18,
    )


def main() -> None:
    import io

    staff_model, staff_texture = wreath_staff_composite.load()

    iron_model = json.loads(load_from_jar(IRONS_JAR, "assets/irons_spellbooks/models/item/ice_staff.json"))
    iron_texture = Image.open(io.BytesIO(load_from_jar(IRONS_JAR, "assets/irons_spellbooks/textures/item/ice_staff.png")))

    size = 256
    left = render_scepter(staff_model, staff_texture, size)
    right = render_scepter(iron_model, iron_texture, size)
    canvas = checkerboard(size * 2 + 12)
    canvas.alpha_composite(left, (0, 0))
    canvas.alpha_composite(right, (size + 12, 0))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT)
    print(f"Generated {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
