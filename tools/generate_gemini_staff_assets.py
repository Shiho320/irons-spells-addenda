#!/usr/bin/env python3
"""Rebuild the Twin-Star Neko Staff resources and its five offline previews."""

import json
from pathlib import Path

from PIL import Image

from evocation_staff_preview import first_person
from gemini_staff_crown import make_crown, paint_crown
from gemini_staff_haft import make_haft, paint_haft
from gemini_staff_prism import make_star_texture, star_faces
from generate_gpt_staff_assets import box, face
from gui_slot_preview import centered_translation, render_slot
from holy_cross_render import render_model


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
PREVIEWS = ROOT / "docs/preview"
STAFF = "gemini_staff"


def make_body():
    return {
        "texture_size": [64, 64],
        "gui_light": "front",
        "textures": {"0": f"irons_spells_addenda:item/{STAFF}", "particle": "#0"},
        "elements": make_haft(box, face) + make_crown(box, face),
    }


def make_atlas():
    atlas = Image.new("RGBA", (64, 64))
    paint_crown(atlas)
    paint_haft(atlas)
    return atlas


def composite_model(body, ticks=0.0):
    return {**body, "mesh_faces": star_faces(ticks)}


def make_shell(model):
    ice = ROOT / "docs/irons_staff_models/models/ice_staff.json"
    display = json.loads(ice.read_text(encoding="utf-8"))["display"]
    # Match the other staves' GUI framing: a 45-degree in-plane diagonal,
    # sized to the same footprint as the Wreath/Grimoire staves.
    gui = {"rotation": [0, 0, -45], "scale": [.56, .56, .56]}
    gui["translation"] = centered_translation(model, gui)
    display["gui"] = gui
    return {"parent": "builtin/entity", "display": display}


def write_previews(model, display, atlas, star):
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    materials = {"#0": atlas, "#star": star}
    light = {"cull": True, "full_bright": ("#star",)}
    render_model(model, materials, size=512, view=(.30, .12, 1), up=(-.34, 1, 0), fit=.92,
                 shading=.18, background=(107, 111, 130, 255), **light).save(PREVIEWS / f"{STAFF}_model.png")
    render_slot(model, materials, size=16, display=display["gui"], full_bright=("#star",)).save(
        PREVIEWS / f"{STAFF}_gui_slot.png")

    # The shared first-person preview names its unlit material "#runes".
    hand = {**model, "mesh_faces": [{**facet, "texture": "#runes"} for facet in model["mesh_faces"]]}
    first_person(hand, {"#0": atlas, "#runes": star}, display["firstperson_righthand"]).save(
        PREVIEWS / f"{STAFF}_firstperson.png")
    atlas.resize((512, 512), Image.Resampling.NEAREST).save(PREVIEWS / f"{STAFF}_texture.png")
    render_model({"mesh_faces": model["mesh_faces"]}, materials, size=256, view=(.26, .12, 1),
                 fit=.86, background=(54, 53, 73, 255), **light).save(PREVIEWS / f"{STAFF}_star.png")


def main():
    body = make_body()
    model = composite_model(body)
    shell = make_shell(model)
    atlas, star = make_atlas(), make_star_texture()
    for suffix, definition in (("", shell), ("_body", body)):
        target = ASSETS / "models/item" / f"{STAFF}{suffix}.json"
        target.write_text(json.dumps(definition, indent=2) + "\n", encoding="utf-8")
    atlas.save(ASSETS / f"textures/item/{STAFF}.png")
    star.save(ASSETS / f"textures/item/{STAFF}_star.png")
    write_previews(model, shell["display"], atlas, star)
    print(f"{STAFF}: {len(body['elements'])} static elements, "
          f"{len(model['mesh_faces'])} prism facets, two textures, five previews")


if __name__ == "__main__":
    main()
