#!/usr/bin/env python3
"""Generate the code-driven Wreath Staff model (0.3.1 model experiment).

The item renders through a ``BlockEntityWithoutLevelRenderer``: the static body
is a baked sub-model and the ring crystal is a ``ModelPart`` layer that the
renderer draws full-bright.  This script owns both the body geometry and the two
pixel-art atlases, so a re-run reproduces exactly what the mod ships:

    src/main/resources/assets/irons_spells_addenda/models/item/wreath_staff.json
    src/main/resources/assets/irons_spells_addenda/models/item/wreath_staff_body.json
    src/main/resources/assets/irons_spells_addenda/textures/item/wreath_staff_body.png
    src/main/resources/assets/irons_spells_addenda/textures/item/wreath_staff_crystal.png

It also writes ``build/wreath_staff_crystal_preview.json``: the crystal layer
converted back to a plain item-model JSON so the software preview can draw the
whole composite.  That file is a documentation helper, never a game resource.

Design notes
------------
* The staff follows the concept art ``docs/reference_wreath_staff_concept.jpg``:
  a gnarly wooden shaft wrapped by a climbing vine, a C-shaped open wreath of
  twisted branches above it, lavender flowers with cyan hearts, and a floating
  faceted crystal inside the ring.
* The shaft samples one continuous 16x128 bark strip down the left edge of the
  atlas, so its segments share a single grain instead of restarting every box.
* Flowers, leaves, moss tufts and buds are transparent sprites on zero-thickness
  planes, like vanilla's own flat item art.  Box-stacked petals read as paper
  fans at this scale, while a painted 16x16 blossom stays readable.
* Vanilla item models only allow single-axis element rotations of
  -45/-22.5/0/22.5/45 degrees.  The wreath arc is split into 26 segments of
  11.25 degrees so neighbouring branch segments snap to legal tangents.
* One model unit is one GUI pixel; the model keeps the ~40-unit height of Iron's
  staves and of the previous Blockbench wreath so the tuned display block keeps
  framing the item the same way.
* The crystal layer is authored at 12x and scaled down by the renderer
  (``1/12``).  ``ModelPart`` UVs are one texture pixel per model unit, so the
  scale-up is what gives the gem sprite crisp facets on a 128x128 texture.

Run:
    python tools/generate_wreath_staff_code_model.py
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
SHELL_MODEL = ASSETS / "models" / "item" / "wreath_staff.json"
BODY_MODEL = ASSETS / "models" / "item" / "wreath_staff_body.json"
BODY_TEXTURE = ASSETS / "textures" / "item" / "wreath_staff_body.png"
CRYSTAL_TEXTURE = ASSETS / "textures" / "item" / "wreath_staff_crystal.png"
CRYSTAL_PREVIEW = ROOT / "build" / "wreath_staff_crystal_preview.json"

ATLAS_SIZE = 128
TILE_PX = 16
PX_PER_UNIT = ATLAS_SIZE / 16.0
UV_INSET_PX = 1.0
FACE_NAMES = ("north", "south", "east", "west", "up", "down")

ALLOWED_ANGLES = (-45.0, -22.5, 0.0, 22.5, 45.0)
MIN_EXTENT, MAX_EXTENT = -16.0, 32.0

#: the shaft samples this 16x128 strip so its segments share one bark grain
HAFT_STRIP_UV = (0.0, 0.0, 2.0, 16.0)
HAFT_MIN_Y, HAFT_MAX_Y = -15.6, 13.9

#: 16x16 opaque material tiles, addressed by (column, row)
TILES = {
    "bark_end": (1, 0),
    "vine_a": (2, 0),
    "vine_b": (3, 0),
    "moss": (4, 0),
    "twig": (5, 0),
    "ring_braid": (6, 0),
    "ring_braid_dark": (7, 0),
    "ring_a": (1, 1),
    "ring_b": (2, 1),
    "ring_pale": (3, 1),
    "petal_pink": (4, 1),
    "petal_lilac": (5, 1),
    "heart_cyan": (6, 1),
    "bud_tile": (7, 1),
}

#: sprite regions (x, y, width, height in atlas pixels) on a transparent ground
SPRITES = {
    "flower_pink": (16, 80, 16, 16),
    "flower_lilac": (32, 80, 16, 16),
    "flower_pale": (48, 80, 16, 16),
    "flower_white": (64, 80, 16, 16),
    "leaf_a": (80, 80, 12, 12),
    "leaf_b": (92, 80, 12, 12),
    "leaf_c": (104, 80, 8, 8),
    "bud_blue": (16, 96, 8, 12),
    "bud_pale": (24, 96, 8, 12),
    "moss_tuft": (32, 96, 12, 8),
    "sparkle": (44, 96, 4, 4),
}

#: Wreath ring: centre, radius and arc.  The arc is split into 26 segments of
#: 11.25 degrees so the branch stays smooth with legal element rotations.
RING_CENTER = (11.0, 19.4)
RING_RADIUS = 5.25
RING_START_DEG = 281.25
RING_SEGMENTS = 13
RING_SEGMENT_DEG = 22.5
RING_Z = 8.0

#: Crystal: four single-faced sprite planes authored at 12x, scaled down by the
#: renderer so a 128x128 texture keeps a crisp 21x39 px gem sprite.
CRYSTAL_SCALE = 1.0 / 12.0
CRYSTAL_CENTER = (11.0, 19.6, 8.05)
CRYSTAL_TILT_DEG = -22.0
CRYSTAL_PLANES = (
    # name, visible face, texoff (u, v), from (x, y, z), size (w, h, d)
    ("front", "south", (0, 0), (-10.8, -18.0, 5.4), (21.6, 39.0, 1.2)),
    ("back", "north", (48, 0), (-10.8, -18.0, -6.6), (21.6, 39.0, 1.2)),
    ("left", "west", (0, 48), (-5.4, -18.0, -7.2), (1.2, 39.0, 14.4)),
    ("right", "east", (16, 48), (4.2, -18.0, -7.2), (1.2, 39.0, 14.4)),
)

#: display block moved verbatim from the previous Blockbench model: the GUI
#: framing was tuned against the 16 px slot and the hand poses reuse Iron's own
#: ice_staff transforms.
SHELL_DISPLAY = {
    "thirdperson_righthand": {"translation": [0.0, 3.0, 1.25]},
    "thirdperson_lefthand": {"translation": [0.0, 3.0, 1.25]},
    "firstperson_righthand": {"translation": [1.5, 0.0, -2.75]},
    "firstperson_lefthand": {"translation": [1.5, 0.0, -2.75]},
    "ground": {"translation": [0.0, 9.5, 0.0], "scale": [0.5, 0.5, 0.5]},
    "gui": {
        "rotation": [0.0, 0.0, -35.0],
        "translation": [-0.7123, 1.1881, 0.0],
        "scale": [0.58, 0.58, 0.58],
    },
    "fixed": {
        "rotation": [0.0, -180.0, 0.0],
        "translation": [0.0, 1.75, -0.75],
        "scale": [0.5, 0.5, 0.5],
    },
}


# --------------------------------------------------------------------------- #
# Geometry helpers
# --------------------------------------------------------------------------- #
def tile_uv(tile: str) -> list[float]:
    column, row = TILES[tile]
    x0 = column * TILE_PX + UV_INSET_PX
    y0 = row * TILE_PX + UV_INSET_PX
    x1 = (column + 1) * TILE_PX - UV_INSET_PX
    y1 = (row + 1) * TILE_PX - UV_INSET_PX
    return [
        round(x0 / PX_PER_UNIT, 4),
        round(y0 / PX_PER_UNIT, 4),
        round(x1 / PX_PER_UNIT, 4),
        round(y1 / PX_PER_UNIT, 4),
    ]


def sprite_uv(sprite: str) -> list[float]:
    x, y, width, height = SPRITES[sprite]
    # Half-pixel inset: keep mipmap bleeding from pulling neighbouring
    # transparent pixels into the bloom's edge.
    inset = 0.5
    return [
        round((x + inset) / PX_PER_UNIT, 4),
        round((y + inset) / PX_PER_UNIT, 4),
        round((x + width - inset) / PX_PER_UNIT, 4),
        round((y + height - inset) / PX_PER_UNIT, 4),
    ]


def haft_uv(y_low: float, y_high: float) -> list[float]:
    span = HAFT_MAX_Y - HAFT_MIN_Y
    v0 = (HAFT_MAX_Y - y_high) / span * 16.0
    v1 = (HAFT_MAX_Y - y_low) / span * 16.0
    return [0.08, round(max(0.05, min(15.95, v0)), 4), 1.92, round(max(0.05, min(15.95, v1)), 4)]


def snap_angle(angle: float) -> float:
    return min(ALLOWED_ANGLES, key=lambda candidate: abs(angle - candidate))


def line_angle(dx: float, dy: float) -> float:
    """Angle of the undirected line in (-90, 90] degrees."""
    theta = math.degrees(math.atan2(dy, dx))
    while theta > 90.0:
        theta -= 180.0
    while theta <= -90.0:
        theta += 180.0
    return theta


class Model:
    """Collects item-model elements and enforces vanilla's hard limits."""

    def __init__(self) -> None:
        self.elements: list[dict] = []
        self.seen: set[str] = set()

    def _unique(self, name: str) -> str:
        unique = name
        suffix = 2
        while unique in self.seen:
            unique = f"{name}_{suffix}"
            suffix += 1
        self.seen.add(unique)
        return unique

    def add(
        self,
        name: str,
        low,
        high,
        tile: str | None = None,
        rotation: dict | None = None,
        faces: dict[str, tuple[list[float], str]] | None = None,
    ) -> None:
        unique = self._unique(name)
        low = [min(a, b) for a, b in zip(low, high)]
        high = [max(a, b) for a, b in zip(low, high)]
        for axis, (a, b) in enumerate(zip(low, high)):
            if b - a < 0.02:
                grow = (0.02 - (b - a)) / 2
                low[axis] -= grow
                high[axis] += grow
        for value in (*low, *high):
            if not (MIN_EXTENT <= value <= MAX_EXTENT):
                raise ValueError(f"{unique}: coordinate {value} outside [{MIN_EXTENT}, {MAX_EXTENT}]")

        if faces is None:
            if tile is None:
                raise ValueError(f"{unique}: either tile or faces is required")
            uv = tile_uv(tile)
            faces = {direction: (uv, "#0") for direction in FACE_NAMES}

        element = {
            "name": unique,
            "from": [round(v, 4) for v in low],
            "to": [round(v, 4) for v in high],
            "faces": {
                direction: {"uv": uv, "texture": texture}
                for direction, (uv, texture) in faces.items()
            },
        }
        if rotation is not None:
            angle = rotation["angle"]
            if angle not in ALLOWED_ANGLES:
                raise ValueError(f"{unique}: illegal rotation {angle}")
            element["rotation"] = {
                "origin": [round(v, 4) for v in rotation["origin"]],
                "axis": rotation["axis"],
                "angle": round(angle, 4),
                "rescale": False,
            }
        self.elements.append(element)

    def box(
        self,
        name: str,
        center,
        size,
        tile: str | None = None,
        angle: float = 0.0,
        axis: str = "z",
        faces: dict[str, tuple[list[float], str]] | None = None,
    ) -> None:
        half = [s / 2.0 for s in size]
        low = [c - h for c, h in zip(center, half)]
        high = [c + h for c, h in zip(center, half)]
        rotation = None
        if abs(angle) > 1e-9:
            rotation = {"origin": list(center), "axis": axis, "angle": snap_angle(angle)}
        self.add(name, low, high, tile=tile, rotation=rotation, faces=faces)

    def plane_xy(self, name: str, center, width: float, height: float, sprite: str,
                 yaw: float = 0.0) -> None:
        """A front-facing sprite plane (both z faces, zero thickness)."""
        low = [center[0] - width / 2, center[1] - height / 2, center[2]]
        high = [center[0] + width / 2, center[1] + height / 2, center[2]]
        uv = sprite_uv(sprite)
        faces = {"north": (uv, "#0"), "south": (uv, "#0")}
        rotation = None
        if abs(yaw) > 1e-9:
            rotation = {"origin": list(center), "axis": "y", "angle": snap_angle(yaw)}
        self.add(name, low, high, faces=faces, rotation=rotation)

    def plane_yz(self, name: str, center, depth: float, height: float, sprite: str) -> None:
        """A side-facing sprite plane (both x faces)."""
        low = [center[0], center[1] - height / 2, center[2] - depth / 2]
        high = [center[0], center[1] + height / 2, center[2] + depth / 2]
        uv = sprite_uv(sprite)
        self.add(name, low, high, faces={"east": (uv, "#0"), "west": (uv, "#0")})

    def segment_xy(
        self,
        name: str,
        start: tuple[float, float],
        end: tuple[float, float],
        thickness: float,
        depth: float,
        z: float,
        tile: str,
        overlap: float = 1.3,
    ) -> None:
        """A box centred on the XY segment, snapped to a legal rotation."""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = max(math.hypot(dx, dy) * overlap, thickness * 1.05)
        theta = line_angle(dx, dy)
        center = ((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0, z)
        if abs(theta) <= 45.0:
            size = (length, thickness, depth)
            angle = snap_angle(theta)
        else:
            size = (thickness, length, depth)
            # theta is in (-90, 90]; theta - 90 can fall below -90, where
            # snap_angle would pick the wrong end of the allowed range.
            offset = theta - 90.0
            if offset <= -90.0:
                offset += 180.0
            angle = snap_angle(offset)
        self.box(name, center, size, tile, angle=angle, axis="z")


# --------------------------------------------------------------------------- #
# Body geometry
# --------------------------------------------------------------------------- #
def haft_point(t: float) -> tuple[float, float, float]:
    """Centre line of the wooden shaft, ``t`` from 0 (pommel) to 1 (wreath)."""
    y = -14.2 + 27.8 * t
    x = 6.05 + 3.9 * (t ** 1.5)
    z = 8.1 + 0.20 * math.sin(t * math.pi * 1.3)
    return x, y, z


def haft_radius(t: float) -> float:
    return 0.84 - 0.27 * t


def ring_point(theta_deg: float, radius: float = RING_RADIUS) -> tuple[float, float]:
    theta = math.radians(theta_deg)
    return (
        RING_CENTER[0] + radius * math.cos(theta),
        RING_CENTER[1] + radius * math.sin(theta),
    )


def ring_z(theta_deg: float) -> float:
    """Depth wobble so the wreath reads as a tilted, twisted ring."""
    return RING_Z + 0.36 * math.sin(math.radians(theta_deg - 25.0))


def add_haft(model: Model, rng: random.Random) -> None:
    steps = 11
    for index in range(steps):
        t0 = index / steps
        t1 = (index + 1) / steps
        p0 = haft_point(t0)
        p1 = haft_point(t1)
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        radius = haft_radius((t0 + t1) / 2.0)
        wobble = rng.uniform(-0.04, 0.04)
        theta = line_angle(p1[0] - p0[0], p1[1] - p0[1])
        length = max(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 1.6, 2.6)
        low = mid[1] - length / 2.0
        high = mid[1] + length / 2.0
        side_uv = haft_uv(low, high)
        cap_uv = tile_uv("bark_end")
        faces = {
            "north": (side_uv, "#0"),
            "south": (side_uv, "#0"),
            "east": (side_uv, "#0"),
            "west": (side_uv, "#0"),
            "up": (cap_uv, "#0"),
            "down": (cap_uv, "#0"),
        }
        model.box(
            f"wood_haft_{index:02d}",
            mid,
            (2 * radius + wobble, length, 2 * radius * 0.9 + wobble),
            angle=snap_angle(theta - 90.0),
            axis="z",
            faces=faces,
        )

    base = haft_point(0.0)
    for index, (angle, offset) in enumerate(((45.0, -0.5), (-45.0, 0.5))):
        model.box(
            f"wood_root_{index}",
            (base[0] + offset, base[1] - 0.3, base[2]),
            (0.6, 2.0, 1.3),
            "bark_end",
            angle=angle,
            axis="z",
        )
    model.box("wood_pommel", (base[0], base[1] - 0.9, base[2]), (1.35, 0.7, 1.15), "bark_end")
    model.box("wood_pommel_band", (base[0], base[1] + 0.4, base[2]), (1.8, 0.34, 1.55), "ring_braid")

    for index in range(2):
        t = 0.24 + index * 0.30
        center = haft_point(t)
        radius = haft_radius(t)
        model.plane_xy(
            f"moss_{index}",
            (center[0] + radius * 0.5, center[1] + 0.2, center[2] + radius * 0.86),
            1.1,
            0.7,
            "moss_tuft",
            yaw=rng.choice((-22.5, 22.5)),
        )


def add_haft_vine(model: Model, rng: random.Random) -> None:
    steps = 30
    points = []
    for index in range(steps):
        t = 0.03 + 0.94 * (index / (steps - 1))
        center = haft_point(t)
        radius = haft_radius(t) + 0.10
        phase = t * math.pi * 2.0 * 2.2
        points.append(
            (
                center[0] + radius * math.cos(phase),
                center[1],
                center[2] + radius * math.sin(phase),
            )
        )
    for index in range(steps - 1):
        a, b = points[index], points[index + 1]
        model.segment_xy(
            f"vine_haft_{index:02d}",
            (a[0], a[1]),
            (b[0], b[1]),
            thickness=0.32,
            depth=0.32,
            z=(a[2] + b[2]) / 2.0,
            tile="vine_a" if index % 4 else "vine_b",
            overlap=1.5,
        )
    for index in range(0, steps, 4):
        t = 0.03 + 0.94 * (index / (steps - 1))
        center = haft_point(t)
        radius = haft_radius(t)
        side = 1.0 if (index // 4) % 2 else -1.0
        add_leaf(
            model,
            f"leaf_haft_{index:02d}",
            (center[0] + side * radius * 0.55, center[1] + 0.3, center[2] + radius * 1.04 + 0.05),
            1.15 if index % 8 else 1.35,
            "leaf_a" if index % 8 == 0 else "leaf_b",
        )
    for index, (t, sign) in enumerate(((0.20, 1.0), (0.52, -1.0))):
        center = haft_point(t)
        add_curl(
            model,
            f"vine_tendril_{index}",
            (center[0] + sign * 0.9, center[1], center[2] + 0.3),
            45.0 if sign > 0 else 135.0,
            1.0,
            4,
            sign,
        )


def add_leaf(model: Model, name: str, center, size: float, sprite: str = "leaf_a") -> None:
    model.plane_xy(name, center, size, size, sprite)


def add_flower(model: Model, name: str, center, size: float, sprite: str,
               yaw: float = 0.0) -> None:
    model.plane_xy(name, center, size, size, sprite, yaw=yaw)


def add_bud(model: Model, name: str, anchor, direction: tuple[float, float],
            length: float, size: float, sprite: str = "bud_blue") -> None:
    dx, dy = direction
    model.segment_xy(
        f"{name}_stem",
        (anchor[0], anchor[1]),
        (anchor[0] + dx * length, anchor[1] + dy * length),
        thickness=0.19,
        depth=0.19,
        z=anchor[2],
        tile="vine_b",
        overlap=1.0,
    )
    center = (
        anchor[0] + dx * (length + size * 0.55),
        anchor[1] + dy * (length + size * 0.55),
        anchor[2] + 0.05,
    )
    model.plane_xy(f"{name}_sprite", center, size, size * 1.5, sprite)


def add_curl(model: Model, name: str, start, angle_deg: float, radius: float,
             segments: int, sign: float) -> None:
    """A tapered tendril that curls away from ``start``."""
    points = [start]
    angle = math.radians(angle_deg)
    step = math.radians(38.0) * sign
    for _ in range(segments):
        radius *= 0.80
        angle += step
        points.append(
            (
                points[-1][0] + math.cos(angle) * radius * 0.85,
                points[-1][1] + math.sin(angle) * radius * 0.85,
                points[-1][2],
            )
        )
    for index in range(segments):
        thickness = 0.26 - index * 0.05
        model.segment_xy(
            f"{name}_{index}",
            (points[index][0], points[index][1]),
            (points[index + 1][0], points[index + 1][1]),
            thickness=thickness,
            depth=thickness,
            z=points[index][2],
            tile="twig" if index < 2 else "vine_b",
            overlap=1.0,
        )


def add_ring(model: Model, rng: random.Random) -> None:
    arc = RING_SEGMENTS * RING_SEGMENT_DEG
    for index in range(RING_SEGMENTS):
        theta0 = RING_START_DEG + index * RING_SEGMENT_DEG
        theta1 = theta0 + RING_SEGMENT_DEG
        mid = theta0 + RING_SEGMENT_DEG * 0.5
        thickness = 0.94
        model.segment_xy(
            f"wood_ring_{index:02d}",
            ring_point(theta0),
            ring_point(theta1),
            thickness=thickness,
            depth=thickness * 0.98,
            z=ring_z(mid),
            tile="ring_a" if index % 3 else "ring_b",
            overlap=1.12,
        )

    # Vine climbing around the ring branch.
    vine_steps = 26
    vine_points = []
    for index in range(vine_steps):
        theta = RING_START_DEG + arc * (index / (vine_steps - 1))
        phase = math.radians(theta - RING_START_DEG) * 3.4
        radial = 0.56 * math.cos(phase)
        zoff = 0.56 * math.sin(phase)
        center = ring_point(theta, RING_RADIUS + radial)
        vine_points.append((center[0], center[1], ring_z(theta) + zoff))
    for index in range(0, vine_steps - 1, 2):
        a, b = vine_points[index], vine_points[index + 1]
        model.segment_xy(
            f"vine_ring_{index:02d}",
            (a[0], a[1]),
            (b[0], b[1]),
            thickness=0.28,
            depth=0.28,
            z=(a[2] + b[2]) / 2.0,
            tile="vine_a" if index % 4 else "vine_b",
            overlap=1.8,
        )

    # Open ends: cut branch cap + a curling tendril on the left tip.
    left_tip = ring_point(RING_START_DEG + arc)
    add_curl(
        model,
        "vine_ring_tip_curl",
        (left_tip[0] - 0.1, left_tip[1] - 0.15, ring_z(RING_START_DEG + arc) + 0.08),
        205.0,
        1.2,
        4,
        -1.0,
    )

    # Twigs sprouting off the wreath.
    for index, (theta, angle, sign) in enumerate(
        ((22.5, 55.0, 1.0), (78.75, 20.0, 1.0), (168.75, 130.0, -1.0))
    ):
        anchor = ring_point(theta, RING_RADIUS + 0.5)
        add_curl(
            model,
            f"vine_sprig_{index}",
            (anchor[0], anchor[1], ring_z(theta) + 0.12),
            angle,
            1.0,
            3,
            sign,
        )

    # Leaves tucked along the wreath.
    leaf_specs = (
        (6.0, 1.35, "leaf_a"),
        (38.0, 1.15, "leaf_b"),
        (68.0, 1.40, "leaf_a"),
        (104.0, 1.20, "leaf_b"),
        (136.0, 1.35, "leaf_a"),
        (170.0, 1.15, "leaf_c"),
        (205.0, 1.25, "leaf_a"),
        (243.0, 1.10, "leaf_b"),
        (270.0, 1.30, "leaf_a"),
        (318.0, 1.15, "leaf_b"),
    )
    for index, (theta, size, sprite) in enumerate(leaf_specs):
        anchor = ring_point(theta, RING_RADIUS + 0.82)
        model.plane_xy(
            f"leaf_ring_{index:02d}",
            (anchor[0], anchor[1], ring_z(theta) + 0.66),
            size,
            size,
            sprite,
            yaw=22.5 if index % 2 else -22.5,
        )

    # Flowers: mostly front-facing on the wreath, two turning outward.
    flower_specs = (
        (8.0, 2.25, "flower_pink"),
        (46.0, 1.95, "flower_lilac"),
        (100.0, 2.30, "flower_pink"),
        (140.0, 1.95, "flower_pale"),
        (186.0, 1.80, "flower_white"),
        (231.0, 1.85, "flower_lilac"),
        (296.0, 2.05, "flower_pink"),
    )
    for index, (theta, size, sprite) in enumerate(flower_specs):
        center = ring_point(theta, RING_RADIUS + 0.10)
        add_flower(
            model,
            f"flower_ring_{index}",
            (center[0], center[1], ring_z(theta) + 0.68),
            size,
            sprite,
        )

    # Blue buds hanging inside the wreath opening.
    bud_specs = (
        (124.0, 4.70, (0.0, -1.0), 0.52, 0.46, "bud_blue"),
        (163.0, 4.62, (0.2, -1.0), 0.44, 0.42, "bud_pale"),
        (76.0, 4.74, (0.0, -1.0), 0.40, 0.38, "bud_blue"),
    )
    for index, (theta, radius, direction, length, size, sprite) in enumerate(bud_specs):
        anchor = ring_point(theta, radius)
        add_bud(
            model,
            f"vine_ring_bud_{index}",
            (anchor[0], anchor[1], ring_z(theta) + 0.62),
            direction,
            length,
            size,
            sprite,
        )


def add_lower_wreath_arm(model: Model) -> None:
    """Thick branch that joins the shaft to the open wreath's right end."""
    top = haft_point(1.0)
    junction = ring_point(RING_START_DEG, RING_RADIUS + 0.02)
    mid = ((top[0] + junction[0]) / 2.0, (top[1] + junction[1]) / 2.0)
    start_z = top[2] - 0.04
    end_z = ring_z(RING_START_DEG) + 0.02
    mid_z = (start_z + end_z) / 2.0
    model.segment_xy(
        "wood_wreath_arm_lower",
        (top[0], top[1] - 0.55),
        (mid[0] - 0.2, mid[1] + 0.3),
        thickness=1.0,
        depth=0.96,
        z=start_z,
        tile="ring_a",
        overlap=1.6,
    )
    model.segment_xy(
        "wood_wreath_arm_upper",
        (mid[0] - 0.2, mid[1] + 0.3),
        (junction[0], junction[1]),
        thickness=0.95,
        depth=0.9,
        z=mid_z,
        tile="ring_a",
        overlap=1.6,
    )
    model.box(
        "wood_wreath_elbow",
        (mid[0] - 0.2, mid[1] + 0.3, mid_z),
        (1.02, 1.02, 0.95),
        "ring_a",
    )
    add_flower(
        model,
        "flower_wreath_arm",
        (mid[0] + 0.25, mid[1] + 0.5, mid_z + 0.64),
        1.9,
        "flower_pink",
    )
    model.plane_xy(
        "leaf_wreath_arm",
        (mid[0] - 0.7, mid[1] + 0.4, mid_z + 0.62),
        1.3, 1.3, "leaf_a", yaw=22.5,
    )


def add_shaft_flowers(model: Model) -> None:
    flower_specs = (
        ("flower_shaft_low", 0.12, 1.0, 1.95, "flower_pink"),
        ("flower_shaft_mid", 0.46, -1.0, 2.05, "flower_lilac"),
        ("flower_shaft_high", 0.72, 1.0, 1.85, "flower_pale"),
    )
    for name, t, side, size, sprite in flower_specs:
        center = haft_point(t)
        radius = haft_radius(t)
        add_flower(
            model,
            name,
            (center[0] + side * radius * 0.35, center[1], center[2] + radius * 1.04 + 0.05),
            size,
            sprite,
        )

    bud_specs = (
        ("vine_shaft_bud_low", 0.26, -1.0, "bud_blue"),
        ("vine_shaft_bud_high", 0.60, 1.0, "bud_pale"),
    )
    for name, t, side, sprite in bud_specs:
        center = haft_point(t)
        radius = haft_radius(t)
        add_bud(
            model,
            name,
            (center[0] + side * radius * 0.7, center[1] - 0.25, center[2] + radius * 0.95 + 0.1),
            (side * 0.2, -1.0),
            0.3,
            0.34,
            sprite,
        )


def build_body_model() -> dict:
    rng = random.Random(2026031)
    model = Model()
    add_haft(model, rng)
    add_haft_vine(model, rng)
    add_shaft_flowers(model)
    add_lower_wreath_arm(model)
    add_ring(model, rng)
    return {
        "credit": "Generated by tools/generate_wreath_staff_code_model.py for Iron's Spells: Addenda",
        "texture_size": [ATLAS_SIZE, ATLAS_SIZE],
        "gui_light": "front",
        "textures": {
            "0": "irons_spells_addenda:item/wreath_staff_body",
            "particle": "irons_spells_addenda:item/wreath_staff_body",
        },
        "elements": model.elements,
    }


# --------------------------------------------------------------------------- #
# Pixel art
# --------------------------------------------------------------------------- #
def paint_tile(image: Image.Image, tile: str, painter, rng: random.Random) -> None:
    column, row = TILES[tile]
    region = Image.new("RGBA", (TILE_PX, TILE_PX), (0, 0, 0, 0))
    painter(ImageDraw.Draw(region), rng)
    image.paste(region, (column * TILE_PX, row * TILE_PX))


def bark_strip_painter():
    """One continuous 16x128 bark column for the whole shaft."""
    base = (126, 96, 64)
    shades = ((108, 80, 50), (148, 116, 76), (88, 64, 42), (138, 108, 72))

    def paint(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
        height = ATLAS_SIZE
        draw.rectangle([0, 0, TILE_PX - 1, height - 1], fill=base)
        # Wandering grain strands (no full-height columns, or the shaft reads as
        # a bundle of planks).
        for _ in range(26):
            x = rng.uniform(0, TILE_PX - 1)
            y = rng.uniform(0, height - 8)
            length = rng.uniform(6, 24)
            drift = rng.uniform(-1.2, 1.2)
            color = rng.choice(shades)
            draw.line([(x, y), (x + drift, y + length)], fill=color)
        for _ in range(18):
            x = rng.uniform(0, TILE_PX - 1)
            y = rng.uniform(0, height - 10)
            length = rng.uniform(3, 8)
            draw.line([(x, y), (x + rng.uniform(-0.7, 0.7), y + length)], fill=shades[2])
        # Knots with a highlight.
        for _ in range(7):
            x = rng.uniform(2, TILE_PX - 5)
            y = rng.uniform(0, height - 9)
            draw.ellipse([x, y, x + rng.uniform(2, 4), y + rng.uniform(2, 4)],
                         outline=shades[2], fill=shades[1])
        # Moss patches, heavier near the pommel.
        for _ in range(14):
            x = rng.uniform(0, TILE_PX - 3)
            y = rng.uniform(height * 0.40, height - 4)
            draw.rectangle([x, y, x + rng.uniform(1, 3), y + rng.uniform(1, 3)],
                           fill=rng.choice(((108, 130, 70), (88, 108, 56), (132, 152, 88))))

    return paint


def bark_tile_painter(base, shades, cracks: int = 3):
    def paint(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
        draw.rectangle([0, 0, TILE_PX - 1, TILE_PX - 1], fill=base)
        for _ in range(46):
            x = rng.randrange(TILE_PX)
            y = rng.randrange(TILE_PX)
            draw.point((x, y), fill=rng.choice(shades))
        for _ in range(cracks):
            x = rng.randrange(TILE_PX - 3)
            y = rng.randrange(TILE_PX - 5)
            draw.line([(x, y), (x + rng.randrange(1, 3), y + rng.randrange(2, 5))], fill=shades[2])
        for _ in range(2):
            x = rng.randrange(TILE_PX - 4)
            y = rng.randrange(TILE_PX - 4)
            draw.rectangle([x, y, x + 2, y + 2], outline=shades[0])

    return paint


def bark_end_painter():
    def paint(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
        draw.rectangle([0, 0, TILE_PX - 1, TILE_PX - 1], fill=(84, 62, 40))
        for radius in range(7, 0, -1):
            color = (112, 84, 55) if radius % 2 else (142, 108, 70)
            draw.ellipse([8 - radius, 8 - radius, 7 + radius, 7 + radius], outline=color)
        draw.rectangle([0, 0, 1, TILE_PX - 1], fill=(68, 49, 32))
        draw.rectangle([TILE_PX - 2, 0, TILE_PX - 1, TILE_PX - 1], fill=(68, 49, 32))

    return paint


def vine_painter():
    def paint(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
        draw.rectangle([0, 0, TILE_PX - 1, TILE_PX - 1], fill=(86, 114, 64))
        for y in range(TILE_PX):
            wobble = int(2.6 * math.sin(y * 0.6))
            draw.point((3 + wobble, y), fill=(58, 82, 46))
            draw.point((6 + wobble, y), fill=(122, 152, 96))
            draw.point((11 + wobble, y), fill=(64, 90, 50))
        for _ in range(8):
            draw.point((rng.randrange(1, TILE_PX - 1), rng.randrange(1, TILE_PX - 1)),
                       fill=rng.choice(((76, 104, 56), (110, 138, 84), (54, 78, 44))))

    return paint


def flat_painter(base, spots):
    def paint(draw: ImageDraw.ImageDraw, rng: random.Random) -> None:
        draw.rectangle([0, 0, TILE_PX - 1, TILE_PX - 1], fill=base)
        for _ in range(30):
            draw.point((rng.randrange(TILE_PX), rng.randrange(TILE_PX)), fill=rng.choice(spots))

    return paint


# ---------------------------------------------------------------- sprites ---
def draw_flower_sprite(image: Image.Image, sprite: str, petal_base, petal_light,
                       petal_dark, heart_dark, heart_mid, heart_light) -> None:
    x0, y0, _, _ = SPRITES[sprite]
    region = Image.new("RGBA", (22, 22), (0, 0, 0, 0))
    draw = ImageDraw.Draw(region)
    center = (11.0, 11.0)
    for index in range(5):
        angle = math.radians(-90 + index * 72)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        # Leave a transparent gap between the petals and around the heart, or
        # the bloom reads as a flat pink card when held close to the camera.
        r0, r1, half_width = 2.6, 9.0, 2.0

        def petal_point(radius: float, offset: float):
            return (center[0] + cos_a * radius - sin_a * offset,
                    center[1] + sin_a * radius + cos_a * offset)

        outline = []
        for t, w in ((0.0, 0.5), (0.22, 1.4), (0.52, half_width), (0.80, half_width * 0.7),
                     (1.0, 0.0)):
            outline.append(petal_point(r0 + (r1 - r0) * t, w))
        for t, w in ((1.0, 0.0), (0.80, half_width * 0.7), (0.52, half_width), (0.22, 1.4)):
            outline.append(petal_point(r0 + (r1 - r0) * t, -w))
        draw.polygon(outline, fill=petal_dark)
        inner = []
        for t, w in ((0.12, 0.4), (0.24, 1.0), (0.52, half_width * 0.66),
                     (0.78, half_width * 0.46), (0.94, 0.0)):
            inner.append(petal_point(r0 + (r1 - r0) * t, w))
        for t, w in ((0.94, 0.0), (0.78, half_width * 0.46), (0.52, half_width * 0.66),
                     (0.24, 1.0)):
            inner.append(petal_point(r0 + (r1 - r0) * t, -w))
        draw.polygon(inner, fill=petal_base)
        # pale centre vein, short enough not to white-wash the petal tip
        draw.line([petal_point(r0 + 1.2, 0.0), petal_point(r0 + (r1 - r0) * 0.62, 0.0)],
                  fill=petal_light)
    draw.ellipse([11 - 1.8, 11 - 1.8, 11 + 1.8, 11 + 1.8], fill=heart_dark)
    draw.ellipse([11 - 1.1, 11 - 1.1, 11 + 1.1, 11 + 1.1], fill=heart_mid)
    draw.ellipse([11 - 0.5, 11 - 0.5, 11 + 0.5, 11 + 0.5], fill=heart_light)
    region = region.crop((3, 3, 19, 19))
    image.paste(region, (x0, y0))


def draw_leaf_sprite(image: Image.Image, sprite: str, base, light, dark) -> None:
    x0, y0, width, height = SPRITES[sprite]
    region = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(region)
    if width == 12:
        # Pointed leaf: a slim lens from the stem at the lower-left to the tip
        # at the upper-right, with a visible vein.  Broad blobs read as green
        # cards once the staff is held close to the camera.
        points = [(1.6, 10.6), (3.2, 7.6), (5.2, 4.4), (7.2, 2.0), (9.4, 1.4),
                  (8.6, 4.2), (7.4, 6.8), (5.6, 9.2), (3.2, 11.0)]
        draw.polygon(points, fill=base)
        draw.line([(1.6, 10.6), (9.4, 1.4)], fill=dark)
        draw.line([(2.2, 10.0), (8.8, 2.0)], fill=light)
        for start, end in (((4.4, 7.0), (2.8, 5.2)), ((5.8, 5.4), (4.6, 3.6)),
                           ((6.2, 6.2), (8.0, 7.0)), ((5.0, 8.2), (6.4, 9.4))):
            draw.line([start, end], fill=light)
    else:
        points = [(1.2, 6.6), (2.8, 3.4), (5.2, 1.4), (6.8, 2.6), (6.0, 4.8),
                  (4.6, 6.6), (2.6, 7.4)]
        draw.polygon(points, fill=base)
        draw.line([(1.4, 6.6), (6.6, 2.2)], fill=light)
    image.paste(region, (x0, y0))


def draw_bud_sprite(image: Image.Image, sprite: str, base, light, dark) -> None:
    x0, y0, width, height = SPRITES[sprite]
    region = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(region)
    draw.polygon([(4, 0.5), (6.5, 2), (7.2, 5.5), (6.5, 9.5), (4, 11.5), (1.5, 9.5), (0.8, 5.5),
                  (1.5, 2)], fill=base)
    draw.polygon([(4, 1.5), (5.6, 2.8), (6.0, 5.8), (5.4, 8.8), (4, 9.8), (2.6, 8.8), (2.0, 5.8),
                  (2.4, 2.8)], fill=light)
    draw.line([(4, 1), (4, 11)], fill=(255, 255, 255))
    draw.point((2.6, 3.2), fill=dark)
    draw.point((5.2, 7.2), fill=dark)
    draw.point((2.6, 8.2), fill=dark)
    image.paste(region, (x0, y0))


def draw_moss_sprite(image: Image.Image, sprite: str) -> None:
    x0, y0, width, height = SPRITES[sprite]
    region = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(region)
    for x, y, w, h, color in (
        (0, 3, 5, 4, (102, 126, 66)),
        (3, 1, 5, 5, (122, 146, 82)),
        (7, 3, 4, 4, (86, 108, 56)),
        (5, 4, 4, 3, (134, 158, 92)),
    ):
        draw.ellipse([x, y, x + w, y + h], fill=color)
    image.paste(region, (x0, y0))


def draw_crystal_sprite(image: Image.Image, x: int, y: int, width: int, height: int,
                        mirror: bool = False) -> None:
    """A faceted lavender gem silhouette; ``x``/``y`` is the top-left pixel."""
    if width > 16:
        outline = [(11, 0), (18, 7), (21, 17), (18, 29), (11, 39), (4, 29), (1, 17), (4, 7)]
        left = [(11, 0), (4, 7), (1, 17), (4, 29), (11, 39), (8, 29), (7, 17), (8, 7)]
        centre = [(11, 0), (8, 7), (7, 17), (8, 29), (11, 39), (14, 29), (15, 17), (14, 7)]
        right = [(11, 0), (14, 7), (15, 17), (14, 29), (11, 39), (18, 29), (21, 17), (18, 7)]
    else:
        outline = [(7, 0), (11, 7), (13, 17), (11, 29), (7, 39), (3, 29), (1, 17), (3, 7)]
        left = [(7, 0), (3, 7), (1, 17), (3, 29), (7, 39), (5, 29), (4, 17), (5, 7)]
        centre = [(7, 0), (5, 7), (4, 17), (5, 29), (7, 39), (9, 29), (10, 17), (9, 7)]
        right = [(7, 0), (9, 7), (10, 17), (9, 29), (7, 39), (11, 29), (13, 17), (11, 7)]
    canvas = Image.new("RGBA", (width + 2, height + 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    shift = (lambda p: (p[0] + 1, p[1] + 1))
    outline_t = [shift(p) for p in outline]
    draw.polygon(outline_t, fill=(184, 162, 240))
    draw.polygon([shift(p) for p in left], fill=(138, 108, 210))
    draw.polygon([shift(p) for p in right], fill=(206, 190, 250))
    draw.polygon([shift(p) for p in centre], fill=(222, 208, 250))
    for yy in (7, 17, 29):
        draw.line([(2, yy + 1), (width - 1, yy + 1)], fill=(166, 140, 228))
    cx = 11 if width > 16 else 7
    draw.line([(cx + 1, 3), (cx + 1, height - 3)], fill=(248, 244, 255))
    draw.line([(cx + 3, 9), (cx + 3, height - 10)], fill=(232, 222, 250))
    draw.line([outline_t[1], outline_t[2]], fill=(130, 100, 200))
    draw.line([outline_t[0], outline_t[1]], fill=(196, 246, 255))
    draw.line([outline_t[2], outline_t[3]], fill=(196, 246, 255))
    # Clip to the gem silhouette so facet lines cannot leak outside it.
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).polygon(outline_t, fill=255)
    canvas.putalpha(Image.composite(canvas.getchannel("A"), Image.new("L", canvas.size, 0), mask))
    sx, sy = (15, 12) if width > 16 else (10, 12)
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        canvas.putpixel((sx + 1 + dx, sy + 1 + dy), (255, 255, 255, 255))
    if mirror:
        canvas = canvas.transpose(Image.FLIP_LEFT_RIGHT)
    image.paste(canvas, (x, y))


def build_body_texture() -> Image.Image:
    rng = random.Random(77)
    image = Image.new("RGBA", (ATLAS_SIZE, ATLAS_SIZE), (0, 0, 0, 0))
    strip = Image.new("RGBA", (TILE_PX, ATLAS_SIZE), (0, 0, 0, 0))
    bark_strip_painter()(ImageDraw.Draw(strip), rng)
    image.paste(strip, (0, 0))

    paint_tile(image, "bark_end", bark_end_painter(), rng)
    paint_tile(image, "vine_a", vine_painter(), rng)
    paint_tile(image, "vine_b", vine_painter(), rng)
    paint_tile(image, "moss", flat_painter((104, 128, 68), ((84, 104, 54), (128, 150, 86))), rng)
    paint_tile(image, "twig", bark_tile_painter((148, 126, 94), ((126, 106, 78), (170, 148, 114),
                                                                  (104, 86, 62))), rng)
    paint_tile(image, "ring_braid", bark_tile_painter((150, 128, 100), ((128, 108, 84),
                                                                        (172, 150, 120),
                                                                        (106, 88, 66))), rng)
    paint_tile(image, "ring_braid_dark", bark_tile_painter((118, 98, 74), ((100, 82, 62),
                                                                          (136, 116, 90),
                                                                          (82, 66, 48))), rng)
    paint_tile(image, "ring_a", bark_tile_painter((128, 110, 86), ((108, 90, 70), (150, 130, 102),
                                                                    (92, 76, 58), (118, 100, 78))), rng)
    paint_tile(image, "ring_b", bark_tile_painter((118, 100, 78), ((100, 84, 64), (140, 120, 94),
                                                                    (84, 70, 52))), rng)
    paint_tile(image, "ring_pale", bark_tile_painter((146, 130, 104), ((124, 110, 88), (166, 150, 122),
                                                                       (106, 94, 74))), rng)
    paint_tile(image, "petal_pink", flat_painter((238, 190, 230), ((250, 216, 244), (206, 148, 200))), rng)
    paint_tile(image, "petal_lilac", flat_painter((206, 190, 246), ((226, 212, 252), (166, 146, 220))), rng)
    paint_tile(image, "heart_cyan", flat_painter((146, 236, 230), ((230, 255, 252), (72, 170, 168))), rng)
    paint_tile(image, "bud_tile", flat_painter((156, 208, 244), ((206, 238, 254), (92, 148, 204))), rng)

    draw_flower_sprite(image, "flower_pink", (198, 132, 182), (228, 180, 214), (154, 92, 144),
                       (48, 112, 114), (114, 190, 184), (218, 242, 238))
    draw_flower_sprite(image, "flower_lilac", (158, 140, 196), (192, 176, 224), (116, 98, 158),
                       (48, 112, 114), (114, 190, 184), (218, 242, 238))
    draw_flower_sprite(image, "flower_pale", (208, 172, 196), (232, 204, 220), (164, 126, 154),
                       (48, 112, 114), (118, 194, 188), (220, 244, 240))
    draw_flower_sprite(image, "flower_white", (222, 202, 216), (242, 232, 240), (180, 158, 180),
                       (48, 112, 114), (114, 188, 182), (216, 240, 236))
    draw_leaf_sprite(image, "leaf_a", (92, 124, 82), (126, 156, 104), (66, 94, 62))
    draw_leaf_sprite(image, "leaf_b", (104, 136, 88), (142, 172, 112), (74, 102, 66))
    draw_leaf_sprite(image, "leaf_c", (84, 114, 76), (118, 146, 98), (58, 84, 56))
    draw_bud_sprite(image, "bud_blue", (128, 190, 236), (196, 232, 252), (78, 132, 190))
    draw_bud_sprite(image, "bud_pale", (168, 212, 244), (222, 244, 255), (108, 158, 212))
    draw_moss_sprite(image, "moss_tuft")
    return image


def build_crystal_texture() -> Image.Image:
    image = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    # Front and back gem sprites.  ModelPart's south face for texOffs(0, 0) on
    # the 21.6x39x1.2 plane lands at u 24.0..45.6, v 1.2..40.2.
    draw_crystal_sprite(image, 24, 1, 22, 40)
    # North face of the back plane at texOffs(48, 0) lands at u 49.2..70.8.
    draw_crystal_sprite(image, 49, 1, 22, 40, mirror=True)
    # Side planes: west face of the left plane (texOffs(0, 48)) at u 0..14.4,
    # v 62.4..101.4; east face of the right plane (texOffs(16, 48)) at 31.6..46.
    draw_crystal_sprite(image, 0, 62, 14, 40)
    draw_crystal_sprite(image, 31, 62, 14, 40, mirror=True)
    return image


# --------------------------------------------------------------------------- #
# Crystal preview + shell model output
# --------------------------------------------------------------------------- #
def cube_face_pixels(texoff: tuple[float, float], width: float, height: float, depth: float):
    """Replicate ModelPart.Cube's box UV unwrap (pixel coordinates)."""
    u, v = texoff
    f4, f5 = u, u + depth
    f6 = u + depth + width
    f7 = f6 + width
    f8 = f6 + depth
    f9 = f8 + width
    f10, f11 = v, v + depth
    f12 = v + depth + height
    return {
        "down": (f5, f10, f6, f11),
        "up": (f6, f11, f7, f10),
        "west": (f4, f11, f5, f12),
        "north": (f5, f11, f6, f12),
        "east": (f6, f11, f8, f12),
        "south": (f8, f11, f9, f12),
    }


def build_crystal_preview() -> dict:
    """Crystal layer at final scale, ready for the software preview renderer."""
    elements = []
    for name, visible, texoff, origin, size in CRYSTAL_PLANES:
        width, height, depth = size
        low = [
            CRYSTAL_CENTER[0] + origin[0] * CRYSTAL_SCALE,
            CRYSTAL_CENTER[1] + origin[1] * CRYSTAL_SCALE,
            CRYSTAL_CENTER[2] + origin[2] * CRYSTAL_SCALE,
        ]
        high = [
            low[0] + width * CRYSTAL_SCALE,
            low[1] + height * CRYSTAL_SCALE,
            low[2] + depth * CRYSTAL_SCALE,
        ]
        u1, v1, u2, v2 = cube_face_pixels(texoff, width, height, depth)[visible]
        elements.append({
            "name": f"crystal_{name}",
            "from": [round(v, 4) for v in low],
            "to": [round(v, 4) for v in high],
            "faces": {
                visible: {
                    "uv": [round(u1 / 8.0, 4), round(v1 / 8.0, 4),
                           round(u2 / 8.0, 4), round(v2 / 8.0, 4)],
                    "texture": "#1",
                }
            },
            "rotation": {
                "origin": list(CRYSTAL_CENTER),
                "axis": "z",
                "angle": CRYSTAL_TILT_DEG,
                "rescale": False,
            },
        })
    return {
        "texture_size": [128, 128],
        "textures": {"1": "irons_spells_addenda:item/wreath_staff_crystal"},
        "elements": elements,
    }


def build_shell_model() -> dict:
    return {
        "parent": "builtin/entity",
        "display": SHELL_DISPLAY,
    }


def main() -> None:
    body = build_body_model()
    crystal_preview = build_crystal_preview()
    shell = build_shell_model()

    BODY_MODEL.parent.mkdir(parents=True, exist_ok=True)
    BODY_TEXTURE.parent.mkdir(parents=True, exist_ok=True)
    BODY_MODEL.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    SHELL_MODEL.write_text(json.dumps(shell, indent=2) + "\n", encoding="utf-8")
    body_texture = build_body_texture()
    body_texture.save(BODY_TEXTURE)
    crystal_texture = build_crystal_texture()
    crystal_texture.save(CRYSTAL_TEXTURE)
    CRYSTAL_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    CRYSTAL_PREVIEW.write_text(json.dumps(crystal_preview, indent=2) + "\n", encoding="utf-8")

    low = [min(element["from"][axis] for element in body["elements"]) for axis in range(3)]
    high = [max(element["to"][axis] for element in body["elements"]) for axis in range(3)]
    print(f"Generated {BODY_MODEL.relative_to(ROOT)} "
          f"({len(body['elements'])} elements, {BODY_MODEL.stat().st_size} bytes)")
    print(f"Generated {SHELL_MODEL.relative_to(ROOT)} (builtin/entity shell)")
    print(f"Generated {BODY_TEXTURE.relative_to(ROOT)} "
          f"({body_texture.width}x{body_texture.height}, {BODY_TEXTURE.stat().st_size} bytes)")
    print(f"Generated {CRYSTAL_TEXTURE.relative_to(ROOT)} "
          f"({crystal_texture.width}x{crystal_texture.height}, {CRYSTAL_TEXTURE.stat().st_size} bytes)")
    print(f"Body bounds: {[round(v, 2) for v in low]} .. {[round(v, 2) for v in high]}")


if __name__ == "__main__":
    main()
