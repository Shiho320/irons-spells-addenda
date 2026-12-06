"""Shared Iron's Spells texture access and spellbook model previews."""

from __future__ import annotations

import io
import json
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IRON_ASSETS = "assets/irons_spellbooks/"


@lru_cache(maxsize=1)
def iron_jar() -> Path:
    jars = sorted((ROOT / "libs").glob("*irons_spellbooks*.jar"))
    if not jars:
        raise FileNotFoundError("The Iron's Spells jar is required in libs/ to regenerate book art")
    return jars[0]


def read_iron_asset(path: str) -> bytes:
    with zipfile.ZipFile(iron_jar()) as jar:
        return jar.read(IRON_ASSETS + path)


def read_iron_texture(path: str) -> Image.Image:
    return Image.open(io.BytesIO(read_iron_asset(path))).convert("RGBA")


def remap_colors(image: Image.Image, mapping: dict) -> Image.Image:
    result = Image.new("RGBA", image.size, (0, 0, 0, 0))
    for y in range(image.height):
        for x in range(image.width):
            pixel = image.getpixel((x, y))
            result.putpixel((x, y), mapping.get(pixel, pixel))
    return result


def _normal(vector):
    vector = np.asarray(vector, dtype=float)
    return vector / np.linalg.norm(vector)


def _face_corners(frm, to, direction):
    x1, y1, z1 = frm
    x2, y2, z2 = to
    return {
        "down": [(x1, y1, z2), (x1, y1, z1), (x2, y1, z1), (x2, y1, z2)],
        "up": [(x1, y2, z1), (x1, y2, z2), (x2, y2, z2), (x2, y2, z1)],
        "north": [(x2, y2, z1), (x2, y1, z1), (x1, y1, z1), (x1, y2, z1)],
        "south": [(x1, y2, z2), (x1, y1, z2), (x2, y1, z2), (x2, y2, z2)],
        "west": [(x1, y2, z1), (x1, y1, z1), (x1, y1, z2), (x1, y2, z2)],
        "east": [(x2, y2, z2), (x2, y1, z2), (x2, y1, z1), (x2, y2, z1)],
    }[direction]


def render_model(atlas: Image.Image, template_name: str, scale: float) -> Image.Image:
    """Render a documentation preview using the original book template and UVs."""
    model = json.loads(read_iron_asset(f"models/item/{template_name}.json"))
    tex = np.asarray(atlas, dtype=np.uint8)
    size = 480
    view = _normal((-0.78, -0.52, -0.72))
    right = _normal(np.cross(view, [0.0, 1.0, 0.0]))
    up = np.cross(right, view)
    light = _normal((0.4, 0.8, 0.45))
    normals = {
        "east": np.array([1.0, 0.0, 0.0]),
        "west": np.array([-1.0, 0.0, 0.0]),
        "up": np.array([0.0, 1.0, 0.0]),
        "down": np.array([0.0, -1.0, 0.0]),
        "north": np.array([0.0, 0.0, -1.0]),
        "south": np.array([0.0, 0.0, 1.0]),
    }
    quads = []
    for element in model["elements"]:
        for direction, face in element["faces"].items():
            normal = normals[direction]
            if float(np.dot(normal, view)) >= -1e-6:
                continue
            corners = np.array(_face_corners(element["from"], element["to"], direction), dtype=float)
            u1, v1, u2, v2 = (float(value) * 4 for value in face["uv"])
            depth = float(np.mean(corners @ view))
            quads.append((depth, corners, normal, (u1, v1, u2, v2)))
    quads.sort(key=lambda quad: -quad[0])

    all_points = np.array(
        [point for element in model["elements"] for point in (element["from"], element["to"])],
        dtype=float,
    )
    center = (all_points.min(axis=0) + all_points.max(axis=0)) / 2
    canvas = np.zeros((size, size, 4), dtype=np.float32)

    def project(point):
        point = point - center
        return np.array([np.dot(point, right) * scale + size / 2, -np.dot(point, up) * scale + size / 2])

    for _depth, corners, normal, uv in quads:
        pts = np.array([project(point) for point in corners])
        u1, v1, u2, v2 = uv
        source = np.array([[u1, v1], [u2, v1], [u2, v2], [u1, v2]], dtype=float)
        matrix = np.column_stack([source, np.ones(4)])
        cx = np.linalg.lstsq(matrix, pts[:, 0], rcond=None)[0]
        cy = np.linalg.lstsq(matrix, pts[:, 1], rcond=None)[0]
        xmin, xmax = max(int(np.floor(pts[:, 0].min())), 0), min(int(np.ceil(pts[:, 0].max())), size - 1)
        ymin, ymax = max(int(np.floor(pts[:, 1].min())), 0), min(int(np.ceil(pts[:, 1].max())), size - 1)
        if xmin > xmax or ymin > ymax:
            continue
        ys, xs = np.mgrid[ymin:ymax + 1, xmin:xmax + 1]
        transform = np.array([[cx[0], cx[1]], [cy[0], cy[1]]])
        if abs(np.linalg.det(transform)) < 1e-9:
            continue
        inverse = np.linalg.inv(transform)
        dx, dy = xs.ravel() - cx[2], ys.ravel() - cy[2]
        u = inverse[0, 0] * dx + inverse[0, 1] * dy
        v = inverse[1, 0] * dx + inverse[1, 1] * dy
        inside = (
            (u >= min(u1, u2)) & (u <= max(u1, u2))
            & (v >= min(v1, v2)) & (v <= max(v1, v2))
        )
        if not np.any(inside):
            continue
        tx = np.clip(u[inside].astype(int), 0, tex.shape[1] - 1)
        ty = np.clip(v[inside].astype(int), 0, tex.shape[0] - 1)
        sample = tex[ty, tx].astype(np.float32)
        shade = 0.72 + 0.28 * max(0.0, float(np.dot(normal, light)))
        alpha = sample[:, 3] / 255.0
        fx, fy = xs.ravel()[inside].astype(int), ys.ravel()[inside].astype(int)
        canvas[fy, fx, :3] = canvas[fy, fx, :3] * (1 - alpha[:, None]) + sample[:, :3] * shade * alpha[:, None]
        canvas[fy, fx, 3] = 255

    foreground = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA")
    background = Image.new("RGBA", (size, size), (47, 49, 57, 255))
    background.alpha_composite(foreground)
    return background
