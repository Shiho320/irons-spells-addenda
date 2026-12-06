"""Offline views of the Whale-Tide Staff's baked body and full-bright sapphire."""

import math
from pathlib import Path

from PIL import Image

from evocation_staff_preview import first_person
from gui_slot_preview import render_slot
from holy_cross_render import render_model


GEM_CENTER = (8.0, 14.8, 8.55)
# Cross-section in X/Z, in DeepseekStaffGemModel's winding order.
GEM_SECTION = ((-1.45, 0), (-0.20, 0.425), (1.45, 0), (0.14, -0.425))


def composite_model(body, ticks=0.0):
    """Seat the twelve gem facets in the same fixed bezel at the requested game tick."""
    pulse = 1.0 + 0.04 * math.sin(math.tau * (ticks % 56.0) / 56.0)
    top, bottom = (0, 2, 0), (0, -2, 0)
    upper = [(x, 0.90, z) for x, z in GEM_SECTION]
    lower = [(x, -0.90, z) for x, z in GEM_SECTION]
    facets = []
    for side in range(4):
        following = (side + 1) % 4
        rings = (
            (top, upper[side], upper[following]),
            (lower[side], lower[following], upper[following], upper[side]),
            (bottom, lower[following], lower[side]),
        )
        for corners in rings:
            points, uvs = [], []
            for x, y, z in corners:
                points.append((GEM_CENTER[0] + x * pulse, GEM_CENTER[1] + y * pulse,
                               GEM_CENTER[2] + z * pulse))
                u = 7.0 + x * (6.5 / 1.45) if side < 2 else 14.5 + (side - 2)
                uvs.append((u, 8.0 - y * 3.75))
            facets.append({"points": points, "uv_px": uvs, "texture_size": 16, "texture": "#gem"})
    return {**body, "mesh_faces": facets}


def write_previews(body, shell, atlas, gem, preview_dir):
    directory = Path(preview_dir)
    directory.mkdir(parents=True, exist_ok=True)
    model = composite_model(body)
    textures = {"#0": atlas, "#gem": gem}
    display = shell["display"]

    render_model(model, textures, size=512, view=(0.34, 0.12, 1), up=(-0.56, 1, 0),
                 background=(173, 190, 195, 255), fit=0.91, shading=0.20,
                 cull=True, full_bright=("#gem",)).save(directory / "deepseek_staff_model.png")
    render_slot(model, textures, size=16, units_across=16, display=display["gui"],
                full_bright=("#gem",)).save(directory / "deepseek_staff_gui_slot.png")

    # The existing perspective hand renderer calls its full-bright texture slot "#runes".
    hand = {**model, "mesh_faces": [{**f, "texture": "#runes"} for f in model["mesh_faces"]]}
    first_person(hand, {"#0": atlas, "#runes": gem}, display["firstperson_righthand"]).save(
        directory / "deepseek_staff_firstperson.png")
    atlas.resize((512, 512), Image.Resampling.NEAREST).save(directory / "deepseek_staff_texture.png")
    gem.resize((256, 256), Image.Resampling.NEAREST).save(directory / "deepseek_staff_gem.png")
