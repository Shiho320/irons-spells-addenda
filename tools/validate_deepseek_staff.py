#!/usr/bin/env python3
"""Check the exported Whale-Tide Staff assets, fixed GUI framing and item wiring."""

import json
import math
import sys
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from gui_slot_preview import project_quad
from holy_cross_render import FACE_CORNERS, _display_matrix, model_faces

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "src/main/resources"
ASSETS = RES / "assets/irons_spells_addenda"
JAVA = ROOT / "src/main/java/com/ironpatch/ironsspells"
STAFF = "irons_spells_addenda:deepseek_staff"
EPS = 0.00001


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"{path.name} has duplicate key {key!r}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def vector(value, length):
    return (isinstance(value, list) and len(value) == length
            and all(type(n) in (float, int) and math.isfinite(n) for n in value))


def png_alpha(path, size):
    with Image.open(path) as image:
        require(image.format == "PNG" and image.size == size and image.mode == "RGBA",
                f"{path.name} must be an RGBA PNG of size {size}")
        return image.getchannel("A")


def element_corners(element, alpha):
    name = element["name"]
    low, high = element["from"], element["to"]
    require(vector(low, 3) and vector(high, 3) and all(-16 <= a < b <= 32 for a, b in zip(low, high)),
            f"{name} has invalid element coordinates")
    rotation = element.get("rotation", {})
    if "rotation" in element:
        origin = rotation["origin"]
        require(rotation["axis"] in ("x", "y", "z") and rotation["angle"] in (-45, -22.5, 0, 22.5, 45)
                and vector(origin, 3) and all(-16 <= n <= 32 for n in origin),
                f"{name} has an invalid element rotation")
    faces = element["faces"]
    require(faces.keys() == FACE_CORNERS.keys(), f"{name} must have all six faces")
    for direction, face in faces.items():
        uv = face["uv"]
        require(face["texture"] == "#0" and face.get("rotation", 0) in (0, 90, 180, 270)
                and vector(uv, 4) and all(0 <= n <= 16 for n in uv)
                and uv[0] != uv[2] and uv[1] != uv[3], f"{name}.{direction} has invalid UVs")
        u0, u1 = sorted((uv[0] * 4, uv[2] * 4))
        v0, v1 = sorted((uv[1] * 4, uv[3] * 4))
        pixel_box = (math.floor(u0), math.floor(v0), math.ceil(u1), math.ceil(v1))
        require(alpha.crop(pixel_box).getbbox(), f"{name}.{direction} samples only blank atlas pixels")
    points = np.concatenate([vertices for vertices, _, _ in model_faces({"elements": [element]})])
    if rotation.get("rescale") and rotation["angle"]:
        scale = np.full(3, 1 / math.cos(math.radians(rotation["angle"])))
        scale["xyz".index(rotation["axis"])] = 1
        pivot = np.array(rotation["origin"])
        points = pivot + (points - pivot) * scale
    return np.unique(points, axis=0)


def check_body(body, alpha):
    require("display" not in body and body.get("gui_light") == "front", "Body must use front light and no display")
    require(body["texture_size"] == [64, 64] and body["textures"]["0"] == "irons_spells_addenda:item/deepseek_staff",
            "Body must use the 64x64 staff atlas")
    require(alpha.getextrema() == (0, 255), "Body atlas needs painted pixels on a transparent background")
    elements = body["elements"]
    require(60 <= len(elements) <= 85, f"Body has {len(elements)} elements, expected 60 through 85")
    placed = {}
    seen = {}
    for element in elements:
        name = element.get("name")
        require(isinstance(name, str) and name and name not in placed, f"Missing or duplicate element name {name!r}")
        points = element_corners(element, alpha)
        key = tuple(sorted(tuple(point) for point in points.round(6)))
        require(key not in seen, f"{name} duplicates the geometry of {seen.get(key)!r}")
        seen[key] = name
        placed[name] = points
    vertices = np.concatenate(list(placed.values()))
    low, high = vertices.min(axis=0), vertices.max(axis=0)
    span = high - low
    head = vertices[vertices[:, 1] >= 19]
    require(len(head) > 0, "Missing whale-fluke crown")
    head_width = np.ptp(head[:, 0])
    require(low.min() >= -16 and high.max() <= 32, "Rotated geometry extends outside [-16,32]")
    require(40 - EPS <= span[1] <= 40.6 + EPS and abs(low[1] + 15.4) <= 0.5 and abs(high[1] - 25) <= 0.5,
            f"Body length {span[1]:.4f} or end heights {low[1]:.4f}, {high[1]:.4f} exceed the brief")
    require(8.8 - EPS <= head_width <= 9 + EPS and span[0] <= 9 + EPS
            and low[0] >= 3.4 - EPS and high[0] <= 12.6 + EPS, f"Head or body width exceeds the brief: {span[0]:.4f}")
    require(span[2] <= 2.5 + EPS and low[2] >= 5.5 - EPS and high[2] <= 10.5 + EPS,
            f"Body depth {span[2]:.4f} or Z bounds {low[2]:.4f}, {high[2]:.4f} exceed the brief")
    grips = []
    for name in ("spiral_grip", "lacquered_shaft", "lace_wrap"):
        require(name in placed, f"Missing grip segment {name}")
        widths = np.ptp(placed[name], axis=0)[[0, 2]]
        require(np.all((widths >= 1.5 - EPS) & (widths <= 1.7 + EPS)), f"{name} cross section is {widths}")
        grips.append(f"{name} {widths[0]:g}x{widths[1]:g}")
    print(f"Body: {len(elements)} unique elements, {6 * len(elements)} mapped faces, AABB {low.round(4)} to {high.round(4)}")
    print(f"Length {span[1]:.4f}, head width {head_width:.4f}, depth {span[2]:.4f}. " + ", ".join(grips))
    return vertices


def check_framing(shell, body_points):
    require(shell.keys() == {"parent", "display"} and shell["parent"] == "builtin/entity",
            "Shell must contain only the builtin/entity parent and display")
    ice = load(ROOT / "docs/irons_staff_models/models/ice_staff.json")["display"]
    # The checked-in reference is a 3.16.3 snapshot. Iron's 3.16.5 changed the
    # shared staff ground preset to a -45 degree diagonal with this translation;
    # the other display contexts used below are unchanged.
    ice["ground"] = {
        "rotation": [0, 0, -45],
        "translation": [1, 6.25, 0],
        "scale": [0.5, 0.5, 0.5],
    }
    display = shell["display"]
    for slot in ("firstperson_righthand", "firstperson_lefthand", "thirdperson_righthand",
                 "thirdperson_lefthand", "ground", "fixed"):
        require(display[slot] == ice[slot], f"{slot} differs from ice_staff")
    gui = display["gui"]
    require(all(vector(gui[key], 3) for key in ("scale", "rotation", "translation")), "Invalid GUI transform")
    require(gui["rotation"] == [0, 0, -45], "GUI rotation must match the other staves' -45 degree diagonal")
    require(len(set(gui["scale"])) == 1 and 0.56 <= gui["scale"][0] <= 0.60,
            "GUI scale must be uniform and 0.56-0.60")
    rotation, translation, scale = _display_matrix(gui)
    # Bounding the complete gemstone box at both scales also covers every intermediate facet.
    half_size = np.array([1.45, 2.0, 0.425])
    center = np.array([8.0, 14.8, 8.55])
    signed_corners = np.array(list(product((-1, 1), repeat=3)))
    for pulse in (0.96, 1.04):
        gem = center + signed_corners * half_size * pulse
        xy = project_quad(np.vstack([body_points, gem]), rotation, scale, translation)[:, :2]
        low, high = xy.min(axis=0), xy.max(axis=0)
        require(low.min() >= -9.5 - EPS and high.max() <= 9.5 + EPS, f"GUI overflows at scale {pulse}: {low} to {high}")
        require(np.max(np.abs((low + high) / 2)) <= 0.2, f"GUI is off-center at scale {pulse}: {low} to {high}")
    print(f"16x16 GUI at both breathing extremes: {low.round(3)} to {high.round(3)}")


def check_item():
    recipe = load(RES / "data/irons_spells_addenda/recipe/deepseek_staff.json")
    keys = {"H": "minecraft:heart_of_the_sea", "L": "minecraft:lapis_lazuli", "N": "minecraft:nautilus_shell",
            "P": "minecraft:prismarine_shard", "S": "irons_spells_addenda:weave_staff_blank"}
    require(recipe["type"] == "minecraft:crafting_shaped" and recipe["pattern"] == ["PHP", "LSL", " N "]
            and recipe["key"] == {k: {"item": v} for k, v in keys.items()}
            and recipe["result"]["id"] == STAFF and recipe["result"].get("count", 1) == 1, "Invalid 3x3 staff recipe")
    tag = load(RES / "data/irons_spellbooks/tags/item/staff.json")
    require(tag["values"].count(STAFF) == 1, "Iron's staff tag must contain the staff once")
    entries = {
        "zh_cn": ("鲸汐法杖", "鲸尾冠下嵌着一枚深海色的宝石；握住它时，潮声会替你把咒语想得更深。"),
        "en_us": ("Whale-Tide Staff", "A deep-sea gem lies beneath a whale-fluke crown. "
                  "Hold it, and the tide will think the rest of the spell for you."),
    }
    for locale, (name, tooltip) in entries.items():
        lang = load(ASSETS / "lang" / f"{locale}.json")
        require(lang["item.irons_spells_addenda.deepseek_staff"] == name
                and lang["tooltip.irons_spells_addenda.deepseek_staff.desc"] == tooltip, f"Missing or incorrect {locale} text")
    setup = (JAVA / "client/ClientSetup.java").read_text(encoding="utf-8")
    registry = (JAVA / "registry/ModItems.java").read_text(encoding="utf-8")
    tabs = (JAVA / "registry/ModCreativeTabs.java").read_text(encoding="utf-8")
    require(registry.count('"deepseek_staff"') == 1 and tabs.count("ModItems.DEEPSEEK_STAFF.get()") == 2,
            "Check the item registry and the two creative tab entries")
    require(setup.count("DeepseekStaffRenderer.BODY_MODEL") == setup.count("new DeepseekStaffClientExtensions()")
            == setup.count("ModItems.DEEPSEEK_STAFF.get()") == 1, "Check body and custom client extension registration")
    print("Item recipe, staff tag, translations and registration references passed.")


def main():
    alpha = png_alpha(ASSETS / "textures/item/deepseek_staff.png", (64, 64))
    stone = png_alpha(ASSETS / "textures/item/deepseek_staff_gem.png", (16, 16))
    require(stone.getextrema() == (255, 255), "The sapphire's front and reverse texture columns must be opaque")
    points = check_body(load(ASSETS / "models/item/deepseek_staff_body.json"), alpha)
    check_framing(load(ASSETS / "models/item/deepseek_staff.json"), points)
    check_item()


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"Whale-Tide Staff validation failed: {error}")
