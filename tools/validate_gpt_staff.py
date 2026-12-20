#!/usr/bin/env python3
"""Verify the exported Wyrm Staff, including its rotating pendant in a 16px slot."""

import json
import math
from itertools import product

import numpy as np
from PIL import Image

from generate_gpt_staff_assets import ASSETS, ROOT, SIDES, composite_model
from gpt_staff_pendant import PERIOD_TICKS, PIVOT
from gui_slot_preview import project_quad, render_slot
from holy_cross_render import _display_matrix, _transform_element, model_faces


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def painted_x_extent(element, alpha):
    """Map the opaque texel rectangles on each rotated face back to model space."""
    xs = []
    for vertices, uv, _ in model_faces({"elements": [element]}):
        texels = uv * (alpha.width, alpha.height)
        uv_low, uv_high = texels.min(axis=0), texels.max(axis=0)
        uv_to_model = np.linalg.solve(texels[[1, 3]] - texels[0], vertices[[1, 3]] - vertices[0])
        for u, v in product(*(range(math.floor(a), math.ceil(b)) for a, b in zip(uv_low, uv_high))):
            if alpha.getpixel((u, v)) == 0:
                continue
            start = np.maximum(uv_low, (u, v))
            end = np.minimum(uv_high, (u + 1, v + 1))
            corners = np.array(list(product(*zip(start, end))))
            xs.extend(vertices[0, 0] + (corners - texels[0]) @ uv_to_model[:, 0])
    return min(xs), max(xs)


def check_body(body, atlas):
    check("display" not in body and body["gui_light"] == "front" and body["texture_size"] == [64, 64]
          and body["textures"]["0"] == "irons_spells_addenda:item/gpt_staff", "Invalid baked body")
    alpha = atlas.getchannel("A")
    check(atlas.size == (64, 64) and set(alpha.getdata()) == {0, 255}, "Expected a 64px cutout atlas")
    boxes = {}
    seen = set()
    for element in body["elements"]:
        name, low, high = element["name"], element["from"], element["to"]
        check(name not in boxes and all(-16 <= a < b <= 32 for a, b in zip(low, high)), f"{name}: bounds")
        rotation = element.get("rotation")
        if rotation:
            check(rotation["axis"] in ("x", "y", "z") and rotation["angle"] in (-45, -22.5, 0, 22.5, 45)
                  and not rotation.get("rescale"), f"{name}: rotation")
        corners = _transform_element(np.array(list(product(*zip(low, high)))), rotation)
        key = tuple(sorted(map(tuple, np.round(corners, 5))))
        check(key not in seen, f"{name}: duplicate geometry")
        seen.add(key)
        boxes[name] = corners
        check(set(element["faces"]) == set(SIDES), f"{name}: missing face")
        for side, face in element["faces"].items():
            u, v, s, t = face["uv"]
            check(face["texture"] == "#0" and face.get("rotation", 0) in (0, 90, 180, 270)
                  and all(0 <= n <= 16 for n in (u, v, s, t)) and u != s and v != t, f"{name}.{side}: UV")
            rect = (math.floor(4 * min(u, s)), math.floor(4 * min(v, t)),
                    math.ceil(4 * max(u, s)), math.ceil(4 * max(v, t)))
            check(alpha.crop(rect).getbbox(), f"{name}.{side}: face samples only transparent pixels")

    vertices = np.vstack(list(boxes.values()))
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    width, length, depth = high - low
    horns = np.vstack([v for n, v in boxes.items() if n.startswith(("horn_left_", "horn_right_"))])
    horn_width = np.ptp(horns[:, 0])
    tips = {e["name"]: painted_x_extent(e, alpha) for e in body["elements"]
            if e["name"] in ("horn_right_tip", "horn_left_tip")}
    tip_gap = tips["horn_right_tip"][0] - tips["horn_left_tip"][1]
    grip = np.ptp(boxes["braided_grip"], axis=0)[[0, 2]]
    check(60 <= len(boxes) <= 90 and 40 <= length <= 41 and abs(low[1]+15) <= .5 and abs(high[1]-25) <= .5,
          "Body length or element count outside the design")
    check(10.5 <= width <= 11 and 2.2 <= low[0] and high[0] <= 13.8
          and depth <= 2.5 and 5.5 <= low[2] and high[2] <= 11, "Body width or depth outside the design")
    check(9.5 <= horn_width <= 10.5 and 1.2 <= tip_gap <= 1.8
          and np.all((grip >= 1.7) & (grip <= 1.9)), "Horn or grip dimensions outside the design")
    print(f"{len(boxes)} static elements, {len(boxes)*6} painted faces; bounds {low.round(3)} to {high.round(3)}")
    print(f"Length {length:.3f}, span {width:.3f}, depth {depth:.3f}, grip {grip.round(3)}, "
          f"horn spread {horn_width:.3f}, visible tip gap {tip_gap:.3f}")
    return boxes, vertices


def check_display(shell, body, boxes, vertices, textures):
    display = shell["display"]
    ice = read_json(ROOT / "docs/irons_staff_models/models/ice_staff.json")["display"]
    # The checked-in reference is a 3.16.3 snapshot. Iron's 3.16.5 changed the
    # shared staff ground preset to a -45 degree diagonal with this translation;
    # the other display contexts used below are unchanged.
    ice["ground"] = {
        "rotation": [0, 0, -45],
        "translation": [1, 6.25, 0],
        "scale": [0.5, 0.5, 0.5],
    }
    check(set(shell) == {"parent", "display"} and shell["parent"] == "builtin/entity", "Invalid shell")
    check(display.keys() == ice.keys() and all(display[k] == ice[k] for k in ice if k != "gui"),
          "Hand, ground and fixed transforms must match the ice staff")
    gui = display["gui"]
    rotation, translation, scale = _display_matrix(gui)
    check(gui["rotation"] == [0, 0, -45], "GUI rotation must match the other staves' -45 degree diagonal")
    check(len(set(scale)) == 1 and .60 <= scale[0] <= .64, "GUI scale outside the design")
    check(textures["#crystal"].size == (16, 16), "Expected a 16px crystal texture")
    eye = boxes["horn_cuff_fixed_eye"]
    check(np.all(eye.min(axis=0) < PIVOT) and np.all(PIVOT < eye.max(axis=0)), "Pivot outside fixed eye")

    for ticks in (0, PERIOD_TICKS / 4, 3 * PERIOD_TICKS / 4, PERIOD_TICKS):
        model = composite_model(body, ticks)
        triangles = [f for f in model["mesh_faces"] if len(f["points"]) == 3]
        check(len(triangles) == 8, "Expected eight amethyst facets")
        if ticks == 0:
            crystal = np.vstack([f["points"] for f in triangles])
            check(np.allclose(np.ptp(crystal, axis=0), (1.5, 2.8, .8)), "Crystal dimensions changed")
        moving = np.vstack([f["points"] for f in model["mesh_faces"]])
        xy = project_quad(np.vstack([vertices, moving]), rotation, scale, translation)[:, :2]
        low, high = xy.min(axis=0), xy.max(axis=0)
        check(np.all(low > -9.6) and np.all(high < 9.6) and np.max(np.abs(low + high)) <= .5,
              f"GUI overflows or is off center at tick {ticks}")
        no_stone = {**body, "mesh_faces": [f for f in model["mesh_faces"] if len(f["points"]) != 3]}
        opts = {"size": 16, "display": gui, "full_bright": ("#crystal",)}
        image = np.array(render_slot(model, textures, **opts))
        background = np.array(render_slot(no_stone, textures, **opts))
        check(np.any(image != background), f"Crystal disappears from the native slot at tick {ticks}")
    print(f"16x16 slot, XY bounds {low.round(3)} to {high.round(3)}; crystal visible at both extremes")


def main():
    body = read_json(ASSETS / "models/item/gpt_staff_body.json")
    shell = read_json(ASSETS / "models/item/gpt_staff.json")
    with Image.open(ASSETS / "textures/item/gpt_staff.png") as atlas, \
            Image.open(ASSETS / "textures/item/gpt_staff_crystal.png") as gem:
        boxes, vertices = check_body(body, atlas)
        check_display(shell, body, boxes, vertices, {"#0": atlas, "#crystal": gem})


if __name__ == "__main__":
    main()
