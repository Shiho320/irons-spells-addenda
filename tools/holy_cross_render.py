"""Software renderer used to preview the Holy Cross item model.

This is a documentation helper: it draws an orthographic, z-buffered view of a
Minecraft item-model JSON from the mod resources.  It is intentionally small and
dependency-free beyond Pillow and numpy.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

FACE_CORNERS = {
    # Corners run clockwise as seen from the side the face points at:
    # top-left, top-right, bottom-right, bottom-left.
    "north": lambda a, b: [
        (b[0], b[1], a[2]),
        (a[0], b[1], a[2]),
        (a[0], a[1], a[2]),
        (b[0], a[1], a[2]),
    ],
    "south": lambda a, b: [
        (a[0], b[1], b[2]),
        (b[0], b[1], b[2]),
        (b[0], a[1], b[2]),
        (a[0], a[1], b[2]),
    ],
    "east": lambda a, b: [
        (b[0], b[1], b[2]),
        (b[0], b[1], a[2]),
        (b[0], a[1], a[2]),
        (b[0], a[1], b[2]),
    ],
    "west": lambda a, b: [
        (a[0], b[1], a[2]),
        (a[0], b[1], b[2]),
        (a[0], a[1], b[2]),
        (a[0], a[1], a[2]),
    ],
    "up": lambda a, b: [
        (a[0], b[1], a[2]),
        (b[0], b[1], a[2]),
        (b[0], b[1], b[2]),
        (a[0], b[1], b[2]),
    ],
    "down": lambda a, b: [
        (a[0], a[1], b[2]),
        (b[0], a[1], b[2]),
        (b[0], a[1], a[2]),
        (a[0], a[1], a[2]),
    ],
}

FACE_NORMALS = {
    "north": (0.0, 0.0, -1.0),
    "south": (0.0, 0.0, 1.0),
    "east": (1.0, 0.0, 0.0),
    "west": (-1.0, 0.0, 0.0),
    "up": (0.0, 1.0, 0.0),
    "down": (0.0, -1.0, 0.0),
}


def _unit(vector):
    vector = np.asarray(vector, dtype=float)
    return vector / np.linalg.norm(vector)


def _rot_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=float)


def _rot_y(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=float)


def _rot_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)


def _display_matrix(display: dict | None):
    """Replicate Minecraft's ItemTransform rotation order (Z, then Y, then X)."""
    if not display:
        return np.eye(3), np.zeros(3), np.ones(3)
    rotation = display.get("rotation", [0.0, 0.0, 0.0])
    translation = np.array(display.get("translation", [0.0, 0.0, 0.0]), dtype=float)
    scale = np.array(display.get("scale", [1.0, 1.0, 1.0]), dtype=float)
    rz = _rot_z(math.radians(rotation[2]))
    ry = _rot_y(math.radians(rotation[1]))
    rx = _rot_x(math.radians(rotation[0]))
    return rx @ ry @ rz, translation, scale


def _transform_element(corners, rotation):
    if not rotation:
        return corners
    angle = math.radians(float(rotation.get("angle", 0.0)))
    axis = rotation.get("axis", "y")
    origin = np.array(rotation.get("origin", [0.0, 0.0, 0.0]), dtype=float)
    matrix = {"x": _rot_x, "y": _rot_y, "z": _rot_z}[axis](angle)
    return (np.asarray(corners) - origin) @ matrix.T + origin


def model_faces(model):
    """Yield outward-wound vertices, UVs in 0..1, and the texture slot."""
    for element in model.get("elements", []):
        low, high = element["from"], element["to"]
        for direction, face in element.get("faces", {}).items():
            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                continue
            u0, v0, u1, v1 = np.asarray(uv, dtype=float) / 16.0
            uvs = np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            uvs = np.roll(uvs, face.get("rotation", 0) // 90, axis=0)
            corners = np.asarray(FACE_CORNERS[direction](low, high), dtype=float)
            corners = _transform_element(corners, element.get("rotation"))
            # FACE_CORNERS traverses the four corners opposite to the
            # outward-facing order used by Minecraft's mesh surfaces.
            yield corners[::-1], uvs[::-1], face.get("texture", "#0")
    for facet in model.get("mesh_faces", []):
        # Facets have explicit per-vertex UVs in pixels; preserve pointed tips
        # and non-rectangular belts instead of treating UV bounds as a mask.
        yield (np.asarray(facet["points"], dtype=float),
               np.asarray(facet["uv_px"], dtype=float) / facet["texture_size"],
               facet["texture"])


def _rasterize(faces, texture, size, project, view, background, lighting,
               *, cull, cutout, full_bright=()):
    """Rasterize both cuboids and single-sided mesh facets into one depth buffer."""
    textures = texture if isinstance(texture, dict) else {"#0": texture}
    slots = {k: np.asarray(v.convert("RGBA")) for k, v in textures.items()}
    fallback = next(iter(slots.values()))
    color = np.empty((size, size, 4), dtype=np.uint8)
    color[:] = background
    depth = np.full((size, size), -np.inf)
    for corners, uvs, key in faces:
        normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        magnitude = np.linalg.norm(normal)
        if magnitude < 1e-12:
            continue
        normal /= magnitude
        if cull and normal @ view <= 1e-8:
            continue
        xy = project(corners)
        zs = corners @ view
        atlas = slots.get(key, fallback)
        h, w = atlas.shape[:2]
        shade = 1.0 if key in full_bright else lighting(normal)
        # The game submits a quad as (0,1,2) and (0,2,3); a cap has only
        # three distinct vertices and contributes just its one real triangle.
        for i in range(1, len(corners) - 1):
            ia, ib, ic = 0, i, i + 1
            a, b, c = xy[[ia, ib, ic]]
            ab, ac = b - a, c - a
            determinant = ab[0]*ac[1] - ab[1]*ac[0]
            if abs(determinant) < 1e-8:
                continue
            lo = np.maximum(0, np.floor(np.minimum(a, np.minimum(b, c))).astype(int))
            hi = np.minimum(size, np.ceil(np.maximum(a, np.maximum(b, c))).astype(int))
            if np.any(lo >= hi):
                continue
            y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
            dx, dy = x + .5 - a[0], y + .5 - a[1]
            t = (dx*ac[1] - dy*ac[0]) / determinant
            s = (ab[0]*dy - ab[1]*dx) / determinant
            inside = (t >= -1e-9) & (s >= -1e-9) & (s + t <= 1 + 1e-9)
            z = zs[ia] + t*(zs[ib] - zs[ia]) + s*(zs[ic] - zs[ia])
            inside &= z > depth[y, x]
            if not np.any(inside):
                continue
            x, y = x[inside], y[inside]
            uv = uvs[ia] + t[inside, None]*(uvs[ib] - uvs[ia]) + s[inside, None]*(uvs[ic] - uvs[ia])
            coords = np.clip(np.floor(uv * (w, h)).astype(int), 0, (w-1, h-1))
            sample = atlas[coords[:, 1], coords[:, 0]]
            keep = sample[:, 3] >= 128 if cutout else np.ones(len(sample), dtype=bool)
            x, y = x[keep], y[keep]
            depth[y, x] = z[inside][keep]
            color[y, x, :3] = np.clip(sample[keep, :3] * shade, 0, 255)
            color[y, x, 3] = 255
    return Image.fromarray(color, "RGBA")


def render_model(
    model: dict,
    texture: Image.Image,
    *,
    size: int = 512,
    display: dict | None = None,
    view=(0.0, 0.0, -1.0),
    up=(0.0, 1.0, 0.0),
    background=(24, 25, 32, 255),
    fit: float = 0.86,
    shading: float = 0.28,
    supersample: int = 2,
    cutout: bool = True,
    cull: bool = False,
    full_bright=(),
):
    """Draw an auto-fit view; the view vector points from the model to the camera."""
    rotation, translation, scale = _display_matrix(display)
    faces = [((coords * scale) @ rotation.T + translation, uv, key)
             for coords, uv, key in model_faces(model)]
    view = _unit(view)
    if abs(_unit(up) @ view) > .999999:
        up = (0., 0., 1.) if abs(view[2]) < .9 else (1., 0., 0.)
    right = _unit(np.cross(up, view))
    up = np.cross(view, right)

    def project_plane(points):
        return np.column_stack((points @ right, -(points @ up)))

    bounds = project_plane(np.concatenate([face[0] for face in faces]))
    center = (bounds.min(axis=0) + bounds.max(axis=0)) / 2
    extent = max(float(np.ptp(bounds, axis=0).max()), 1e-6)
    canvas_size = size * supersample
    scale_factor = canvas_size * fit / extent
    def project(coords):
        return (project_plane(coords) - center) * scale_factor + canvas_size / 2

    light = _unit((0.25, 0.65, 0.72))
    image = _rasterize(faces, texture, canvas_size, project, view, (0, 0, 0, 0),
                       lambda n: 1.0 - shading + shading * max(0.0, float(n @ light)),
                       cull=cull, cutout=cutout, full_bright=full_bright)
    if supersample != 1:
        image = image.resize((size, size), Image.Resampling.LANCZOS)
    base = Image.new("RGBA", (size, size), background)
    base.alpha_composite(image)
    return base


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
