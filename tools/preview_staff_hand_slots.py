"""Compare how staffs sit in the hand (third-person anchor, true scale).

All three are rendered with the same orthographic window (48 model units across)
around the item's hand anchor, so their relative size and where the handle
passes the hand can be compared directly.

Run:
    python tools/preview_staff_hand_slots.py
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
SIZE = 192
UPSCALE = 2
UNITS = 48.0


def iron(name: str):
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
        ("graybeard staff (Iron)", *iron("graybeard_staff")),
        ("holy cross", *local("holy_cross")),
        ("wreath staff", *local("wreath_staff")),
    ]
    gap, header = 14, 44
    width = len(rows) * SIZE * UPSCALE + gap * (len(rows) + 1)
    height = SIZE * UPSCALE + header + gap
    canvas = Image.new("RGBA", (width, height), (26, 27, 34, 255))
    draw = ImageDraw.Draw(canvas)
    for index, (label, model, texture) in enumerate(rows):
        display = model["display"]["thirdperson_righthand"]
        low, high = projected_bounds(model, display)
        size = [round(float(high[i] - low[i]), 2) for i in range(3)]
        image = render_slot(model, texture, size=SIZE, display=display,
                            background=(96, 96, 96, 255), shading=0.12,
                            units_across=UNITS)
        x = gap + index * (SIZE * UPSCALE + gap)
        canvas.alpha_composite(
            image.resize((SIZE * UPSCALE, SIZE * UPSCALE), Image.Resampling.NEAREST),
            (x, header))
        # hand anchor = the canvas centre
        cx, cy = x + SIZE * UPSCALE // 2, header + SIZE * UPSCALE // 2
        draw.line([(cx - 7, cy), (cx + 7, cy)], fill=(120, 200, 255, 170))
        draw.line([(cx, cy - 7), (cx, cy + 7)], fill=(120, 200, 255, 170))
        draw.text((x + 2, 5), label, fill=(232, 234, 244, 255))
        draw.text((x + 2, 17), f"model size {size[0]} x {size[1]} x {size[2]} units",
                  fill=(176, 180, 194, 255))
        draw.text((x + 2, 29), "hand anchor = +", fill=(140, 160, 190, 255))
        print(f"{label}: size {size}")
    DOCS.mkdir(parents=True, exist_ok=True)
    out = DOCS / "wreath_staff_hand_slots.png"
    canvas.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
