"""Compose the baked staff and the closed crystal mesh used by the BEWLR."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

from generate_wreath_staff_crystal import PLACEMENT, SIZE, TEXTURE as CRYSTAL_TEXTURE, TILT, build_mesh

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
SHELL_MODEL = ASSETS / "models" / "item" / "wreath_staff.json"
BODY_MODEL = ASSETS / "models" / "item" / "wreath_staff_body.json"
BODY_TEXTURE = ASSETS / "textures" / "item" / "wreath_staff_body.png"


def load_crystal_preview() -> dict:
    """Transform the generator's actual mesh from crystal to staff model units."""
    vertices, faces = build_mesh()
    angle = math.radians(TILT)
    c, s = math.cos(angle), math.sin(angle)
    dx, dy, dz = PLACEMENT
    points = [(dx + c*x - s*y, dy + s*x + c*y, dz + z) for x, y, z in vertices]
    return {
        "textures": {"1": "irons_spells_addenda:item/wreath_staff_crystal"},
        # This is a preview-only field, never a Java item-model resource.
        "mesh_faces": [{"points": [points[i] for i in indices], "uv_px": uv, "texture_size": SIZE,
                        "texture": "#1"} for indices, uv in faces],
    }


def load() -> tuple[dict, dict[str, Image.Image]]:
    shell = json.loads(SHELL_MODEL.read_text(encoding="utf-8"))
    body = json.loads(BODY_MODEL.read_text(encoding="utf-8"))
    crystal = load_crystal_preview()
    model = {
        "display": shell.get("display", {}),
        "textures": {**body["textures"], **crystal["textures"]},
        "elements": body["elements"],
        "mesh_faces": crystal["mesh_faces"],
    }
    with Image.open(BODY_TEXTURE) as bark, Image.open(CRYSTAL_TEXTURE) as gem:
        return model, {"#0": bark.convert("RGBA"), "#1": gem.convert("RGBA")}
