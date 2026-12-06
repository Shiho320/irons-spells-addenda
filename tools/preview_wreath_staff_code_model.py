#!/usr/bin/env python3
"""Render documentation previews for the code-driven Wreath Staff model.

The runtime draws the baked body sub-model and a closed faceted crystal. This
preview samples both real textures and the generator's mesh in one depth buffer.

Run:
    python tools/preview_wreath_staff_code_model.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gui_slot_preview import render_slot
from holy_cross_render import render_model
import wreath_staff_composite

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "preview"


def main() -> None:
    composite, textures = wreath_staff_composite.load()
    display = composite["display"]

    DOCS.mkdir(parents=True, exist_ok=True)
    render_slot(composite, textures, size=256, display=display["gui"],
                background=(0, 0, 0, 0), shading=0.12).save(DOCS / "wreath_staff_icon.png")
    # The software renderer's `view` points from the model towards the camera,
    # so a positive Z component looks at the front (flower) side.
    render_model(composite, textures, size=512, display=None,
                 view=(0.34, -0.24, 0.91), background=(47, 49, 57, 255),
                 fit=0.84, shading=0.26, cull=True).save(DOCS / "wreath_staff_model.png")
    for slot in ("thirdperson_righthand", "firstperson_righthand"):
        render_slot(composite, textures, size=384, display=display[slot],
                    background=(47, 49, 57, 255), shading=0.3,
                    units_across=48.0).save(DOCS / f"wreath_staff_{slot}.png")

    # Close-up of the wreath crown (ring branches, flowers and crystal).
    crown = {
        "textures": composite["textures"],
        "elements": [element for element in composite["elements"]
                     if element["from"][1] > 12.0],
        "mesh_faces": composite["mesh_faces"],
    }
    render_model(crown, textures, size=512, display=None,
                 view=(0.28, -0.2, 0.94), background=(47, 49, 57, 255),
                 fit=0.9, shading=0.24, cull=True).save(DOCS / "wreath_staff_ring_detail.png")

    body_texture = textures["#0"]
    crystal_texture = textures["#1"]
    body_texture.resize((512, 512), Image.Resampling.NEAREST).save(
        DOCS / "wreath_staff_body_texture.png")
    crystal_texture.resize((256, 256), Image.Resampling.NEAREST).save(
        DOCS / "wreath_staff_crystal_texture.png")

    # Component sheet: body atlas, crystal atlas and a crystal close-up.
    crystal_only = {"mesh_faces": composite["mesh_faces"]}
    crystal_render = render_model(crystal_only, textures, size=320, display=None,
                                  view=(0.2, -0.15, 0.97),
                                  background=(47, 49, 57, 255), fit=0.62, shading=0.2,
                                  cull=True)
    sheet = Image.new("RGBA", (1152, 384), (47, 49, 57, 255))
    sheet.alpha_composite(body_texture.resize((384, 384), Image.Resampling.NEAREST), (0, 0))
    sheet.alpha_composite(crystal_texture.resize((192, 192), Image.Resampling.NEAREST), (400, 24))
    sheet.alpha_composite(crystal_render, (608, 0))
    sheet.save(DOCS / "wreath_staff_components.png")

    print("rendered wreath staff previews")


if __name__ == "__main__":
    main()
