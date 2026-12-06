"""Compare how staffs fill the 16 px inventory slot (true in-game framing).

Renders the given staff item models side by side at 16 model units == 16 slot
pixels, with a red border marking the slot.  Useful when a model's `display.gui`
needs to line up with Iron's own staffs.

Run:
    python tools/preview_staff_gui_slots.py
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gui_slot_preview import projected_bounds, render_slot
import wreath_staff_composite

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
DOCS = ROOT / "docs/preview"
SLOT = 64
UPSCALE = 4


def iron_staff(name: str):
    jar_path = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))
    with zipfile.ZipFile(jar_path) as jar:
        model = json.loads(jar.read(f"assets/irons_spellbooks/models/item/{name}.json"))
        texture = Image.open(io.BytesIO(jar.read(
            f"assets/irons_spellbooks/textures/item/{name}.png"))).convert("RGBA")
    return model, texture


def local(name: str):
    if name == "wreath_staff":
        # Code-driven since 0.3.1: baked body + crystal ModelPart composite.
        return wreath_staff_composite.load()
    model = json.loads((ASSETS / "models/item" / f"{name}.json").read_text(encoding="utf-8"))
    texture = Image.open(ASSETS / "textures/item" / f"{name}.png").convert("RGBA")
    return model, texture


def main() -> None:
    rows = [
        ("ice staff (Iron)", *iron_staff("ice_staff")),
        ("holy cross", *local("holy_cross")),
        ("wreath staff", *local("wreath_staff")),
    ]
    gap, header = 14, 26
    width = len(rows) * SLOT * UPSCALE + gap * (len(rows) + 1)
    height = SLOT * UPSCALE + header + gap
    canvas = Image.new("RGBA", (width, height), (26, 27, 34, 255))
    draw = ImageDraw.Draw(canvas)
    for index, (label, model, texture) in enumerate(rows):
        display = model["display"]["gui"]
        low, high = projected_bounds(model, display)
        size = [round(float(high[i] - low[i]), 2) for i in range(3)]
        image = render_slot(model, texture, size=SLOT, display=display,
                            background=(96, 96, 96, 255), shading=0.12)
        x = gap + index * (SLOT * UPSCALE + gap)
        canvas.alpha_composite(
            image.resize((SLOT * UPSCALE, SLOT * UPSCALE), Image.Resampling.NEAREST),
            (x, header))
        draw.rectangle([x, header, x + SLOT * UPSCALE - 1, header + SLOT * UPSCALE - 1],
                       outline=(220, 80, 80, 180))
        draw.text((x + 2, 6), label, fill=(232, 234, 244, 255))
        draw.text((x + 2, 17), f"proj {size[0]}x{size[1]}", fill=(176, 180, 194, 255))
        print(f"{label}: projected {size[0]} x {size[1]} units in a 16 unit slot")
    DOCS.mkdir(parents=True, exist_ok=True)
    out = DOCS / "wreath_staff_gui_slots.png"
    canvas.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
