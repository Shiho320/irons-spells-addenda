"""Preview the packaged Blockbench model with the shared software renderer."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gui_slot_preview import render_slot
from holy_cross_render import render_model

ROOT = Path(__file__).resolve().parents[1]
# The 0.3.0 Blockbench model is retired from the runtime; preview the archived
# Java export instead.  The shipped item is previewed by
# tools/preview_wreath_staff_code_model.py.
MODEL = ROOT / "docs/art/wreath_staff/wreath_staff_java/assets/irons_spells_patch/models/item/wreath_staff_botanical.json"
TEXTURE = ROOT / "docs/art/wreath_staff/wreath_staff_java/assets/irons_spells_patch/textures/item/wreath_staff_botanical.png"
DOCS = ROOT / "docs/art/wreath_staff/wreath_staff_java/legacy"


def main() -> None:
    model = json.loads(MODEL.read_text(encoding="utf-8"))
    texture = Image.open(TEXTURE).convert("RGBA")

    # Inventory icon: true GUI framing (16 model units == 16 slot pixels).
    render_slot(model, texture, size=256, display=model["display"]["gui"],
                background=(0, 0, 0, 0), shading=0.12).save(
        DOCS / "wreath_staff_legacy_icon.png")
    texture.resize((512, 512), Image.Resampling.NEAREST).save(
        DOCS / "wreath_staff_texture.png")
    # Free 3/4 view keeps the auto-fit renderer; hand poses use the true-scale
    # hand-anchored view (48 units across) so their size is comparable.
    render_model(model, texture, size=512, display=None, view=(-0.55, -0.42, -0.72),
                 background=(47, 49, 57, 255), fit=0.84, shading=0.36).save(
        DOCS / "wreath_staff_legacy_model.png")
    for slot in ("thirdperson_righthand", "firstperson_righthand"):
        render_slot(model, texture, size=384, display=model["display"][slot],
                    background=(47, 49, 57, 255), shading=0.3,
                    units_across=48.0).save(DOCS / f"wreath_staff_legacy_{slot}.png")
    print("rendered previews")


if __name__ == "__main__":
    main()
