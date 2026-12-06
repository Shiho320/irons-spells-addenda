#!/usr/bin/env python3
"""Regenerate the Staff of the Answering Wyrm's models, textures and item views."""

import json
from pathlib import Path

from PIL import Image

from evocation_staff_preview import first_person
from gui_slot_preview import centered_translation, render_slot
from holy_cross_render import render_model


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
PREVIEWS = ROOT / "docs/preview"
SIDES = ("north", "south", "east", "west", "up", "down")


def face(atlas_rect, window=(0, 0, 1, 1), turn=0):
    x, y, right, bottom = atlas_rect
    u0, v0, u1, v1 = window
    pixels = (x + (right - x) * u0, y + (bottom - y) * v0,
              x + (right - x) * u1, y + (bottom - y) * v1)
    result = {"texture": "#0", "uv": [round(value / 4, 6) for value in pixels]}
    if turn:
        result["rotation"] = turn
    return result


def box(name, center, size, atlas_rect, angle=0, axis="z", **overrides):
    element = {
        "name": name,
        "from": [round(c - w / 2, 5) for c, w in zip(center, size)],
        "to": [round(c + w / 2, 5) for c, w in zip(center, size)],
        "faces": {side: overrides[side] if side in overrides else face(atlas_rect) for side in SIDES},
    }
    if angle:
        element["rotation"] = {"origin": [round(v, 5) for v in center],
                               "axis": axis, "angle": angle}
    return element


def make_body_model():
    from gpt_staff_crown import make_crown
    from gpt_staff_haft import make_haft
    from gpt_staff_wings import make_wings

    return {"texture_size": [64, 64], "gui_light": "front",
            "textures": {"0": "irons_spells_addenda:item/gpt_staff", "particle": "#0"},
            "elements": make_haft(box, face) + make_wings(box, face) + make_crown(box, face)}


def make_atlas():
    from gpt_staff_crown import paint_crown
    from gpt_staff_haft import paint_haft
    from gpt_staff_wings import paint_wings

    atlas = Image.new("RGBA", (64, 64))
    paint_crown(atlas)
    paint_wings(atlas)
    paint_haft(atlas)
    return atlas


def composite_model(body, ticks=0.0):
    from gpt_staff_pendant import pendant_faces

    return {**body, "mesh_faces": pendant_faces(ticks)}


def make_shell(model):
    ice = ROOT / "docs/irons_staff_models/models/ice_staff.json"
    display = json.loads(ice.read_text(encoding="utf-8"))["display"]
    # Match the other staves' GUI framing: a 45-degree in-plane diagonal,
    # sized to the same footprint as the Wreath/Grimoire staves.
    gui = {"rotation": [0, 0, -45], "scale": [.62, .62, .62]}
    gui["translation"] = centered_translation(model, gui)
    display["gui"] = gui
    return {"parent": "builtin/entity", "display": display}


def write_previews(model, display, atlas, crystal):
    materials = {"#0": atlas, "#crystal": crystal}
    render_model(model, materials, size=512, view=(.31, .12, 1), up=(-.47, 1, 0),
                 fit=.92, shading=.18, background=(112, 120, 135, 255),
                 cull=True, full_bright=("#crystal",)).save(PREVIEWS / "gpt_staff_model.png")
    render_slot(model, materials, size=16, display=display["gui"], full_bright=("#crystal",)).save(
        PREVIEWS / "gpt_staff_gui_slot.png")
    # The shared perspective renderer names its full-bright material "#runes".
    hand_model = {**model, "mesh_faces": [{**f, "texture": "#runes"} for f in model["mesh_faces"]]}
    first_person(hand_model, {"#0": atlas, "#runes": crystal}, display["firstperson_righthand"]).save(
        PREVIEWS / "gpt_staff_firstperson.png")
    atlas.resize((512, 512), Image.Resampling.NEAREST).save(PREVIEWS / "gpt_staff_texture.png")
    crystal.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEWS / "gpt_staff_crystal.png")


def main():
    from gpt_staff_pendant import make_crystal_texture

    body = make_body_model()
    model = composite_model(body)
    shell = make_shell(model)
    atlas, crystal = make_atlas(), make_crystal_texture()
    for suffix, definition in (("", shell), ("_body", body)):
        path = ASSETS / "models/item" / f"gpt_staff{suffix}.json"
        path.write_text(json.dumps(definition, indent=2) + "\n", encoding="utf-8")
    atlas.save(ASSETS / "textures/item/gpt_staff.png")
    crystal.save(ASSETS / "textures/item/gpt_staff_crystal.png")
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    write_previews(model, shell["display"], atlas, crystal)
    print(f"gpt_staff: generated shell, {len(body['elements'])} body elements, two textures and five previews")


if __name__ == "__main__":
    main()
