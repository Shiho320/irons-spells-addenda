#!/usr/bin/env python3
"""Recreate the legacy Sakura Staff export for comparison.

Archived source: ``docs/art/sakura_staff/sakura_staff_java/sakura_wreath_staff_all_tender_twigs.bbmodel``
(Blockbench Java Block/Item project, 201 cuboids, two 128x128 embedded atlases).

The Sakura Staff is a skin of the Wreath Staff: identical geometry, identical
attributes, only the palettes change.  It therefore reuses the Wreath Staff's
hand/GUI display overrides so switching skins does not move the item.

The converted model and two textures are written under build/legacy_sakura/assets/.
The current staff uses the shared wreath geometry and generate_sakura_staff_assets.py.

Run:
    python tools/convert_sakura_staff_bbmodel.py
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BBMODEL = ROOT / "docs" / "art" / "sakura_staff" / "sakura_staff_java" / "sakura_wreath_staff_all_tender_twigs.bbmodel"
ASSETS = ROOT / "build" / "legacy_sakura" / "assets" / "irons_spells_addenda"
MODEL_PATH = ASSETS / "models" / "item" / "sakura_wreath_staff.json"
TEXTURE_DIR = ASSETS / "textures" / "item"

FACES = ("north", "south", "east", "west", "up", "down")
MIN_EXTENT, MAX_EXTENT = -16.0, 32.0

# Same framing as the Wreath Staff: the Sakura Staff is the same model with a
# different palette, so the inventory icon and the hand poses must not move.
DISPLAY_OVERRIDES = {
    "gui": {
        "rotation": [0.0, 0.0, -35.0],
        "translation": [-0.7123, 1.1881, 0.0],
        "scale": [0.58, 0.58, 0.58],
    },
    "thirdperson_righthand": {"translation": [0.0, 3.0, 1.25]},
    "thirdperson_lefthand": {"translation": [0.0, 3.0, 1.25]},
    "firstperson_righthand": {"translation": [1.5, 0.0, -2.75]},
    "firstperson_lefthand": {"translation": [1.5, 0.0, -2.75]},
}


def convert_element(element: dict, uv_scale: float, texture_ids: set[int]) -> dict:
    low = element["from"]
    high = element["to"]
    for value in (*low, *high):
        if not (MIN_EXTENT <= value <= MAX_EXTENT):
            raise ValueError(f"{element['name']}: coordinate {value} outside [{MIN_EXTENT}, {MAX_EXTENT}]")

    faces = {}
    for direction in FACES:
        face = element["faces"].get(direction)
        if not face:
            continue
        index = face.get("texture")
        index = 0 if index is None else int(index)
        if index not in texture_ids:
            raise ValueError(f"{element['name']}: face uses unknown texture index {index}")
        u1, v1, u2, v2 = face["uv"]
        faces[direction] = {
            "uv": [round(u1 * uv_scale, 4), round(v1 * uv_scale, 4),
                   round(u2 * uv_scale, 4), round(v2 * uv_scale, 4)],
            "texture": f"#{index}",
        }

    converted = {
        "name": element.get("name", ""),
        "from": [round(v, 4) for v in low],
        "to": [round(v, 4) for v in high],
        "faces": faces,
    }
    rotation = element.get("rotation") or [0, 0, 0]
    origin = element.get("origin") or [0, 0, 0]
    active = [(axis, angle) for axis, angle in zip("xyz", rotation) if abs(angle) > 1e-9]
    if active:
        if len(active) > 1:
            raise ValueError(f"{element['name']}: multi-axis rotation {rotation} is not a vanilla element rotation")
        axis, angle = active[0]
        converted["rotation"] = {
            "origin": [round(v, 4) for v in origin],
            "axis": axis,
            "angle": round(angle, 4),
            "rescale": bool(element.get("rescale", False)),
        }
    return converted


def texture_bytes(project: dict, index: int) -> bytes:
    source = project["textures"][index]["source"]
    if source.startswith("data:"):
        return base64.b64decode(source.split(",", 1)[1])
    return (BBMODEL.parent / "assets" / "irons_spells_patch" / "textures" / "item" / Path(source).name).read_bytes()


def main() -> None:
    project = json.loads(BBMODEL.read_text(encoding="utf-8"))
    resolution = project["resolution"]
    if resolution["width"] != resolution["height"]:
        raise ValueError(f"non-square texture {resolution['width']}x{resolution['height']} is not supported")
    width = resolution["width"]
    uv_scale = 16.0 / width

    # Texture variable names follow the authored project: 0 = base atlas,
    # 1 = tender twigs atlas.
    names = [Path(texture["name"]).stem for texture in project["textures"]]
    texture_ids = set(range(len(names)))
    textures = {str(index): f"irons_spells_addenda:item/{name}" for index, name in enumerate(names)}
    textures["particle"] = textures["0"]

    display = json.loads(json.dumps(project.get("display") or {}))
    for slot, override in DISPLAY_OVERRIDES.items():
        display[slot] = dict(override)
    display.setdefault("fixed", {"rotation": [0, -180, 0], "translation": [0, 1.75, -0.75],
                                 "scale": [0.5, 0.5, 0.5]})

    model = {
        "credit": "Made for Iron's Spells: Addenda (Blockbench project: docs/art/sakura_staff/sakura_staff_java)",
        "texture_size": [width, width],
        "gui_light": "front",
        "textures": textures,
        "elements": [convert_element(element, uv_scale, texture_ids)
                     for element in project["elements"]],
        "display": display,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_PATH.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    for index, name in enumerate(names):
        data = texture_bytes(project, index)
        path = TEXTURE_DIR / f"{name}.png"
        path.write_bytes(data)
        with Image.open(path) as image:
            size = image.size
        print(f"Generated {path.relative_to(ROOT)} ({size[0]}x{size[1]}, {len(data)} bytes)")

    low = [min(element["from"][i] for element in model["elements"]) for i in range(3)]
    high = [max(element["to"][i] for element in model["elements"]) for i in range(3)]
    print(f"Generated {MODEL_PATH.relative_to(ROOT)} "
          f"({len(model['elements'])} elements, {MODEL_PATH.stat().st_size} bytes)")
    print(f"Bounds from {[round(v, 3) for v in low]} to {[round(v, 3) for v in high]}")


if __name__ == "__main__":
    main()
