#!/usr/bin/env python3
"""Measure the exported Gemini staff, including painted ear tips and the moving GUI prism."""

import json
import math
from itertools import product

import numpy as np
from PIL import Image

from gemini_staff_prism import PERIOD_TICKS, star_faces
from generate_gemini_staff_assets import ASSETS, PREVIEWS, ROOT, STAFF, composite_model
from gui_slot_preview import project_quad, render_slot
from holy_cross_render import _display_matrix, model_faces
from validate_ender_scepter import corners


def require(condition, message):
    if not condition:
        raise ValueError(message)


def painted_tip(elements, alpha):
    """Return the midpoint of the highest opaque texel edge, in model coordinates."""
    points = []
    for vertices, uv, _ in model_faces({"elements": elements}):
        texels = uv * alpha.size
        low, high = texels.min(axis=0), texels.max(axis=0)
        basis = np.linalg.solve(texels[[1, 3]] - texels[0], vertices[[1, 3]] - vertices[0])
        for u, v in product(*(range(math.floor(a), math.ceil(b)) for a, b in zip(low, high))):
            if alpha.getpixel((u, v)) < 128:
                continue
            start = np.maximum(low, (u, v))
            end = np.minimum(high, (u + 1, v + 1))
            texel_corners = np.array(list(product(*zip(start, end))))
            points.extend(vertices[0] + (texel_corners - texels[0]) @ basis)
    points = np.array(points)
    tip_y = points[:, 1].max()
    tip_x = points[np.isclose(points[:, 1], tip_y, rtol=0, atol=1e-6), 0]
    return (tip_x.min() + tip_x.max()) / 2, tip_y


def convex_distance(a, b):
    """Exact 2D distance between convex hulls using vertex/edge and vertex/vertex axes."""
    edges = np.vstack(((a[:, None] - a).reshape(-1, 2), (b[:, None] - b).reshape(-1, 2)))
    normals = edges[:, ::-1] * (-1, 1)
    axes = np.vstack((normals, (a[:, None] - b).reshape(-1, 2)))
    axes = axes[np.linalg.norm(axes, axis=1) > 1e-8]
    axes /= np.linalg.norm(axes, axis=1)[:, None]
    pa, pb = a @ axes.T, b @ axes.T
    return max(0, (pa.min(axis=0) - pb.max(axis=0)).max(), (pb.min(axis=0) - pa.max(axis=0)).max())


def check_body(body, atlas):
    require("display" not in body and body["gui_light"] == "front" and body["texture_size"] == [64, 64]
            and body["textures"]["0"] == f"irons_spells_addenda:item/{STAFF}", "Wrong body or atlas")
    require(atlas.size == (64, 64) and set(atlas.getchannel("A").getdata()) == {0, 255}, "Expected a cutout atlas")
    boxes = {element["name"]: corners(element) for element in body["elements"]}
    require(len(boxes) == len(body["elements"]) and 70 <= len(boxes) <= 100, "Unexpected body elements")
    geometry = {tuple(sorted(map(tuple, np.round(points, 5)))) for points in boxes.values()}
    require(len(geometry) == len(boxes), "Duplicate cuboids")
    vertices = np.vstack(list(boxes.values()))
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    length = high[1] - low[1]
    require(40 <= length <= 41 and abs(low[1] + 15) <= .5 and abs(high[1] - 25) <= .5, "Incorrect length")
    require(low[0] >= 3 and high[0] <= 13 and low[2] >= 5.5 and high[2] <= 11, "Incorrect body envelope")
    for name in ("shaft_upper", "shaft_lower", "white_spiral_wrap"):
        width = np.ptp(boxes[name], axis=0)[[0, 2]]
        minimum, maximum = (1.7, 1.8) if name == "white_spiral_wrap" else (1.5, 1.7)
        require(np.all((width >= minimum) & (width <= maximum)), f"{name} cross-section {width}")
    disc = np.vstack([v for n, v in boxes.items() if n.startswith("disc_neon_rim_")])
    diameter = np.ptp(disc, axis=0)[[0, 2]]
    require(np.all((diameter >= 3.2) & (diameter <= 3.5)), "Incorrect base diameter")

    tips = [painted_tip([e for e in body["elements"] if e["name"].startswith(f"ear_{side}_")],
                        atlas.getchannel("A")) for side in ("left", "right")]
    ear_vertices = np.vstack([v for n, v in boxes.items() if n.startswith("ear_")])
    cuboid_span = np.ptp(ear_vertices[:, 0])
    tip_span = tips[1][0] - tips[0][0]
    require(9 <= cuboid_span <= 9.5 and 9 <= tip_span <= 9.5, "Check cuboid and painted ear-tip span")
    print(f"Body: {len(boxes)} cuboids, {sum(len(e['faces']) for e in body['elements'])} faces, "
          f"AABB {low.round(3)} to {high.round(3)}, length {length:.3f}.")
    print(f"Ears: bounds {cuboid_span:.3f}, painted tips {tip_span:.3f} at {np.round(tips, 3).tolist()}. "
          f"Grip {np.ptp(boxes['shaft_upper'][:, 0]):.2f}, wrap {np.ptp(boxes['white_spiral_wrap'][:, 0]):.2f}, "
          f"base {diameter.round(3)}.")
    return boxes, vertices


def check_prism(boxes):
    rest = np.vstack([f["points"] for f in star_faces(0)])
    center = (8, 20.6, 8.55)
    require(np.allclose(np.ptp(rest, axis=0), (4.2, 4.2, .9))
            and np.allclose((rest.min(axis=0) + rest.max(axis=0)) / 2, center), "Incorrect prism at rest")
    extremes = []
    for sign, tick in ((1, PERIOD_TICKS / 4), (-1, 3 * PERIOD_TICKS / 4)):
        facets = [np.array(f["points"]) for f in star_faces(tick)]
        expected = (rest - center) * (1 + sign * .03) + center + np.array((0, sign * .15, 0))
        require(np.allclose(np.vstack(facets), expected), "Incorrect bob, scale or orientation")
        extremes.append(facets)

    # The transform is affine in a single sine. The two extreme projections bound
    # each convex facet's entire sweep. Even the untrimmed ear boxes must clear it.
    swept = [np.vstack(pair)[:, :2] for pair in zip(*extremes)]
    clearance = {n: min(convex_distance(p[:, :2], f) for f in swept)
                 for n, p in boxes.items() if p[:, 1].max() > 17}
    ear_gaps = [min(d for n, d in clearance.items() if n.startswith(f"ear_{side}_"))
                for side in ("left", "right")]
    require(all(.30 <= gap <= .60 for gap in ear_gaps), f"Check ear/prism clearance: {ear_gaps}")
    closest = min(clearance, key=clearance.get)
    require(clearance[closest] >= .30, f"Prism too close to {closest}")
    print(f"Prism: {len(star_faces())} facets, {PERIOD_TICKS} ticks. "
          f"Front-plane clearances through the entire cycle: {np.round(ear_gaps, 3)} to the ears, "
          f"{clearance[closest]:.3f} to the nearest part ({closest}).")
    return np.vstack([facet for pose in extremes for facet in pose])


def check_gui(shell, body, vertices, moving, textures):
    require(set(shell) == {"parent", "display"} and shell["parent"] == "builtin/entity", "Invalid shell")
    display = shell["display"]
    ice = json.loads((ROOT / "docs/irons_staff_models/models/ice_staff.json").read_text(encoding="utf-8"))["display"]
    # The checked-in reference is a 3.16.3 snapshot. Iron's 3.16.5 changed the
    # shared staff ground preset to a -45 degree diagonal with this translation;
    # the other display contexts used below are unchanged.
    ice["ground"] = {
        "rotation": [0, 0, -45],
        "translation": [1, 6.25, 0],
        "scale": [0.5, 0.5, 0.5],
    }
    require(display.keys() == ice.keys() and all(display[s] == ice[s] for s in ice if s != "gui"),
            "Hand, ground and fixed transforms differ from ice_staff")
    gui = display["gui"]
    rotation, translation, scale = _display_matrix(gui)
    require(gui["rotation"] == [0, 0, -45], "GUI rotation must match the other staves' -45 degree diagonal")
    require(len(set(scale)) == 1 and .54 <= scale[0] <= .58, "GUI scale outside the design")
    xy = project_quad(np.vstack([vertices, moving]), rotation, scale, translation)[:, :2]
    require(np.max(np.abs(xy)) < 9.5, f"Slot clipping: {xy.min(axis=0)} to {xy.max(axis=0)}")
    require(np.max(np.abs((xy.max(axis=0) + xy.min(axis=0)) / 2)) <= .30, "Slot is off center")
    opts = {"size": 16, "display": gui, "full_bright": ("#star",)}
    still = np.array(render_slot(body, textures, **opts))
    with Image.open(PREVIEWS / f"{STAFF}_gui_slot.png") as preview:
        require(np.array_equal(preview, render_slot(composite_model(body), textures, **opts)), "Stale slot preview")
    counts = []
    for tick in np.arange(0, PERIOD_TICKS, .5):
        frame = np.array(render_slot(composite_model(body, tick), textures, **opts))
        counts.append(np.any(frame != still, axis=2).sum())
    require(min(counts) > 0, "Prism disappears in the native slot")
    print(f"16x16 slot: {xy.min(axis=0).round(3)} to {xy.max(axis=0).round(3)}, "
          f"{min(counts)}..{max(counts)} visible prism pixels across {len(counts)} half-tick samples.")


def main():
    def model(suffix):
        return json.loads((ASSETS / f"models/item/{STAFF}{suffix}.json").read_text(encoding="utf-8"))

    body = model("_body")
    with Image.open(ASSETS / f"textures/item/{STAFF}.png") as atlas, \
            Image.open(ASSETS / f"textures/item/{STAFF}_star.png") as star:
        require(star.size == (32, 32), "Wrong prism texture dimensions")
        boxes, vertices = check_body(body, atlas)
        moving = check_prism(boxes)
        check_gui(model(""), body, vertices, moving, {"#0": atlas, "#star": star})


if __name__ == "__main__":
    main()
