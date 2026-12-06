"""True-to-game GUI slot preview: 16 model units across the canvas, no auto-fit.

Minecraft renders an item into a 16x16 GUI pixel slot: the model is centered on
(8, 8, 8), the `display` transform is applied, and 16 model units equal 16 GUI
pixels (i.e. one block).  `holy_cross_render.render_model` auto-fits the model
instead, which hides size differences - this module replicates the real framing.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

from holy_cross_render import _display_matrix, _rasterize, _unit, model_faces

CENTER = np.array([8.0, 8.0, 8.0])


def project_quad(corners, rotation, scale, translation):
    return ((corners - CENTER) * scale) @ rotation.T + translation


def projected_bounds(model: dict, display: dict):
    rotation, translation, scale = _display_matrix(display)
    points = np.concatenate([project_quad(corners, rotation, scale, translation)
                             for corners, _, _ in model_faces(model)])
    low = points.min(axis=0)
    high = points.max(axis=0)
    return low, high


def centered_translation(model: dict, display: dict) -> list[float]:
    """Extra translation (model units) that centres the projected silhouette."""
    rotation, translation, scale = _display_matrix(display)
    without = dict(display)
    without["translation"] = [0.0, 0.0, 0.0]
    low, high = projected_bounds(model, without)
    centre = (low + high) / 2
    return [round(-float(centre[0]), 4), round(-float(centre[1]), 4), 0.0]


def render_slot(model: dict, texture: Image.Image, size: int = 256,
                display: dict | None = None, background=(0, 0, 0, 0),
                shading: float = 0.18, cutout: bool = True,
                units_across: float = 16.0, *, full_bright=()) -> Image.Image:
    """Orthographic preview where `units_across` model units fill `size` pixels.

    16 units is one GUI slot; pass a larger value (for example 48) to frame a
    whole staff around the hand anchor.
    """
    rotation, translation, scale = _display_matrix(display)
    faces = [(project_quad(points, rotation, scale, translation), uv, key)
             for points, uv, key in model_faces(model)]
    light = _unit((0.3, 0.7, 0.65))
    def project(points):
        return points[:, :2] * (size / units_across) * (1, -1) + size / 2
    return _rasterize(faces, texture, size, project, np.array([0., 0., 1.]), background,
                      lambda n: (0.55 + 0.45 * max(float(n @ light), 0)) * (1 + shading),
                      cull=True, cutout=cutout, full_bright=full_bright)


def load(path: Path):
    import json

    return json.loads(path.read_text(encoding="utf-8"))
