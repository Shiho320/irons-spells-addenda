#!/usr/bin/env python3
"""Validate the hybrid BEWLR Ender Scepter, recipe, advancement and built jar.

Run:
    python tools/validate_ender_scepter.py [--jar build/libs/xxx.jar]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import zipfile
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from gui_slot_preview import project_quad
from holy_cross_render import _display_matrix, _transform_element

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets" / "irons_spells_addenda"
MODEL = ASSETS / "models" / "item" / "ender_scepter.json"
BODY = ASSETS / "models" / "item" / "ender_scepter_body.json"
TEXTURE = ASSETS / "textures" / "item" / "ender_scepter.png"
EYE_TEXTURE = ASSETS / "textures" / "item" / "ender_scepter_eye.png"
RECIPE = RES / "data" / "irons_spells_addenda" / "recipe" / "ender_scepter.json"
ADVANCEMENT = RES / "data" / "irons_spells_addenda" / "advancement" / "ender_scepter.json"
STAFF_TAG = RES / "data" / "irons_spellbooks" / "tags" / "item" / "staff.json"
IRONS_JAR = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))

ALLOWED_ANGLES = {-45.0, -22.5, 0.0, 22.5, 45.0}
FACE_NAMES = {"north", "south", "east", "west", "up", "down"}

errors: list[str] = []


def check(ok: bool, message: str) -> None:
    print(f"[{'ok' if ok else 'FAIL'}] {message}")
    if not ok:
        errors.append(message)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def vector(value, size: int) -> bool:
    return (isinstance(value, list) and len(value) == size
            and all(type(v) in (int, float) and math.isfinite(v) for v in value))


def painted_uv(alpha: Image.Image, uv: list) -> bool:
    u0, v0, u1, v1 = uv
    region = (math.floor(min(u0, u1) * alpha.width / 16),
              math.floor(min(v0, v1) * alpha.height / 16),
              math.ceil(max(u0, u1) * alpha.width / 16),
              math.ceil(max(v0, v1) * alpha.height / 16))
    return alpha.crop(region).getextrema()[0] == 255


def corners(element: dict) -> np.ndarray:
    points = np.array(list(product(*zip(element["from"], element["to"]))), dtype=float)
    rotation = element.get("rotation")
    points = _transform_element(points, rotation)
    if rotation and rotation.get("rescale") and rotation["angle"]:
        # FaceBakery scales both axes perpendicular to the rotation axis.
        scale = np.full(3, 1 / math.cos(math.radians(rotation["angle"])))
        scale["xyz".index(rotation["axis"])] = 1
        origin = np.asarray(rotation["origin"])
        points = origin + (points - origin) * scale
    return points


def separation(box: np.ndarray, eye_center: np.ndarray, eye_half: np.ndarray) -> float:
    """Positive if a baked cuboid stays clear of the entire Y sweep of the Eye."""
    # A vanilla element rotates about one world axis, so both boxes share
    # that axis. Their face normals include all separating axes (2D SAT in
    # the perpendicular plane plus the common axis). AABB alone overstates
    # the occupied volume of the angled petals.
    edges = box[[4, 2, 1]] - box[0]
    axes = np.vstack((np.eye(3), edges / np.linalg.norm(edges, axis=1)[:, None]))
    body_projection = (box - eye_center) @ axes.T
    eye_radius = np.abs(axes) @ eye_half
    return float(np.maximum(body_projection.min(axis=0) - eye_radius,
                            -eye_radius - body_projection.max(axis=0)).max())


def float_constant(source: str, name: str) -> float:
    match = re.search(rf"\bfloat\s+{name}\s*=\s*(-?\d+(?:\.\d+)?)F?\s*;", source)
    return float(match.group(1)) if match else math.nan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jar", default="")
    args = parser.parse_args()

    shell = load(MODEL)
    body = load(BODY)
    texture = Image.open(TEXTURE).convert("RGBA")
    eye_texture = Image.open(EYE_TEXTURE).convert("RGBA")
    recipe = load(RECIPE)
    advancement = load(ADVANCEMENT)
    tag = load(STAFF_TAG)
    en = load(ASSETS / "lang" / "en_us.json")
    zh = load(ASSETS / "lang" / "zh_cn.json")

    # ---------------------------------------------------------- shell model --
    check(shell.get("parent") == "builtin/entity",
          "ender_scepter: shell parent is builtin/entity")
    check("elements" not in shell,
          "ender_scepter: shell has no geometry of its own")
    check("textures" not in shell,
          "ender_scepter: shell has no textures of its own")

    # ----------------------------------------------------------- body model --
    check(body.get("texture_size") == [32, 32], "ender_scepter_body: 32x32 texture_size")
    check(body.get("gui_light") == "front", "ender_scepter_body: gui_light is front")
    check(body.get("textures", {}).get("0") == "irons_spells_addenda:item/ender_scepter",
          "ender_scepter_body: body uses the staff texture")
    check(body.get("textures", {}).get("particle") == "irons_spells_addenda:item/ender_scepter",
          "ender_scepter_body: particle uses the staff texture")
    check("display" not in body,
          "ender_scepter_body: no display (the shell owns the outer framing)")
    check(texture.size == (32, 32), f"ender_scepter: body texture is 32x32 (got {texture.size})")
    check(texture.getchannel("A").getextrema()[0] == 0,
          "ender_scepter: body texture has transparent unused pixels")

    elements = body.get("elements", [])
    check(len(elements) >= 20,
          f"ender_scepter_body: full-length body has {len(elements)} elements")
    geometry_ok = True
    faces_ok = True
    uv_ok = True
    painted = True
    alpha = texture.getchannel("A")
    bounds_ok = True
    angles_ok = True
    placed = {}
    for element in elements:
        low, high = element.get("from"), element.get("to")
        if not (vector(low, 3) and vector(high, 3)
                and all(a < b for a, b in zip(low, high))):
            geometry_ok = False
            continue
        if not all(-16.0 <= value <= 32.0 for value in low + high):
            bounds_ok = False
        if set(element.get("faces", {})) != FACE_NAMES:
            faces_ok = False
        for face in element.get("faces", {}).values():
            uv = face.get("uv")
            if not (vector(uv, 4) and uv[0] != uv[2] and uv[1] != uv[3]
                    and all(0.0 <= value <= 16.0 for value in uv)
                    and face.get("texture") == "#0" and face.get("rotation", 0) in (0, 90, 180, 270)):
                uv_ok = False
            elif not painted_uv(alpha, uv):
                painted = False
        rotation = element.get("rotation")
        if rotation is not None and not (
                isinstance(rotation, dict) and rotation.get("axis") in ("x", "y", "z")
                and rotation.get("angle") in ALLOWED_ANGLES
                and vector(rotation.get("origin"), 3)
                and all(-16 <= v <= 32 for v in rotation["origin"])):
            angles_ok = False
            continue
        placed[element.get("name", "")] = corners(element)
    check(geometry_ok, "ender_scepter_body: every element is a positive-size box")
    check(bounds_ok, "ender_scepter_body: every element stays inside [-16, 32]")
    check(faces_ok and uv_ok, "ender_scepter_body: every element has six UV-mapped faces")
    check(painted and uv_ok, "ender_scepter_body: face UVs use painted pixels of the body atlas")
    check(angles_ok, "ender_scepter_body: every rotation has a valid axis, origin and vanilla angle")

    check(len(placed) == len(elements) and "" not in placed,
          "ender_scepter_body: each baked element has a distinct name")
    for required in ("end_rod", "grip", "shaft_upper", "cradle", "cradle_rim"):
        check(required in placed, f"ender_scepter_body: model contains '{required}'")
    for side in ("left", "right", "back"):
        parts = ("base", "belly", "fold", "tip", "point")
        check(all(f"{side}_petal_{part}" in placed for part in parts),
              f"ender_scepter_body: {side} chorus petal has a complete blade and a tapered point")
    for side, outward in (("left", -1), ("right", 1)):
        centreline = [placed[f"{side}_petal_{part}"].mean(axis=0)[0] * outward
                      for part in ("base", "fold", "lip") if f"{side}_petal_{part}" in placed]
        check(len(centreline) == 3 and centreline[1] > max(centreline[0], centreline[2]),
              f"ender_scepter_body: {side} chorus petal opens and curves back toward the Eye")

    if placed:
        points = np.concatenate(list(placed.values()))
        width, length, _ = np.ptp(points, axis=0)
        check(points.min() >= -16 and points.max() <= 32,
              "ender_scepter_body: rotated corners also stay in [-16, 32]")
        check(40 <= length <= 42, f"ender_scepter_body: baked length {length:.2f} units (40-42)")
        check(7 <= width <= 10, f"ender_scepter_body: baked width {width:.2f} units (7-10)")
    for part, minimum, maximum in (("grip", 1.48, 1.56), ("shaft_upper", 1.32, 1.40)):
        if part in placed:
            x, _, z = np.ptp(placed[part], axis=0)
            check(minimum - 1e-6 <= min(x, z) and max(x, z) <= maximum + 1e-6,
                  f"ender_scepter_body: {part} cross section {x:.2f} x {z:.2f} units")

    # ----------------------------------------------------------- eye assets --
    check(eye_texture.size == (16, 16),
          f"ender_scepter_eye: eye texture is 16x16 (got {eye_texture.size})")
    eye_width, eye_height = eye_texture.size
    check(all(eye_texture.getpixel((x, y))[3] == 0
              for x in (0, eye_width - 1) for y in (0, eye_height - 1)),
          "ender_scepter_eye: eye texture keeps transparent corners")

    # ---------------------------------------------------------- client code --
    client_dir = ROOT / "src" / "main" / "java" / "com" / "ironpatch" / "ironsspells" / "client"
    for relative in ("EnderScepterRenderer.java", "EnderScepterEyeModel.java",
                     "EnderScepterClientExtensions.java"):
        check((client_dir / relative).is_file(),
              f"ender_scepter: client/{relative} exists")
    renderer_source = (client_dir / "EnderScepterRenderer.java").read_text(encoding="utf-8")
    eye_source = (client_dir / "EnderScepterEyeModel.java").read_text(encoding="utf-8")
    item_source = (ROOT / "src/main/java/com/ironpatch/ironsspells/item/EnderScepter.java").read_text(encoding="utf-8")
    setup_source = (client_dir / "ClientSetup.java").read_text(encoding="utf-8")
    check("extends BlockEntityWithoutLevelRenderer" in renderer_source
          and "ender_scepter_body" in renderer_source,
          "ender_scepter: BEWLR draws the baked body")
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", renderer_source, flags=re.S)
    compact = "".join(source.split())
    check("FULL_BRIGHT=0xF000F0;" in compact
          and re.search(r"EnderScepterEyeModel\.render\([^;]*,FULL_BRIGHT,", compact),
          "ender_scepter: BEWLR draws the floating Eye full-bright")
    check("itemRenderer.render(stack," in compact
          and 0 <= compact.find("itemRenderer.render(stack,") < compact.find("floatbob="),
          "ender_scepter: static baked item renders with the original stack before the Eye bob")
    center = np.array([float_constant(source, f"EYE_{axis}") for axis in "XYZ"])
    half = float_constant(eye_source, "HALF")
    amplitude = float_constant(source, "BOB_AMPLITUDE")
    check(np.isfinite(center).all() and half == 1.5,
          "ender_scepter_eye: render center is defined and the cube is 3 x 3 x 3")
    bob_frequency = re.search(r"floatbob=Mth\.sin\(ticks\*(\d+(?:\.\d+)?)F?\)\*BOB_AMPLITUDE;", compact)
    eye_translation = "pose.translate(EYE_X*MODEL_UNIT,(EYE_Y+bob)*MODEL_UNIT,EYE_Z*MODEL_UNIT);"
    fixed_scale = "pose.scale(MODEL_UNIT,MODEL_UNIT,MODEL_UNIT);"
    check(0.35 <= amplitude <= 0.5 and "getGameTimeDeltaPartialTick(" in source
          and bob_frequency is not None and float(bob_frequency.group(1)) > 0
          and eye_translation in compact and fixed_scale in compact
          and compact.count("pose.scale(") == 1 and "pose.mulPose" not in compact,
          f"ender_scepter_eye: partial-tick Y bob +/-{amplitude:g} units at fixed orientation and size")
    if placed and np.isfinite([*center, half, amplitude]).all():
        # The union of all translated 3x3x3 cubes is one taller box.
        sweep_half = np.array([half, half + amplitude, half])
        gap, nearest = min((separation(box, center, sweep_half), name)
                           for name, box in placed.items())
        check(gap > 1e-6, f"ender_scepter_eye: full bob sweep clears the body "
                          f"(smallest separating-axis gap {gap:.3f} units at '{nearest}')")
        if "cradle_rim" in placed:
            rim_offset = center[1] - placed["cradle_rim"][:, 1].max()
            check(0.8 - 1e-6 <= rim_offset <= 1.0 + 1e-6,
                  f"ender_scepter_eye: rest center is {rim_offset:.2f} units above the open rim")
    check("entityCutoutNoCull" in eye_source and "addVertex" in eye_source,
          "ender_scepter: eye mesh uses its own cutout material")
    check("hasCustomRendering" in item_source,
          "ender_scepter: item opts out of the generic staff extension")
    check("EnderScepterRenderer.BODY_MODEL" in setup_source
          and "new EnderScepterClientExtensions" in setup_source,
          "ender_scepter: client setup registers body model and BEWLR extension")

    # ---------------------------------------------------------- shell display --
    with zipfile.ZipFile(IRONS_JAR) as jar:
        ice = json.loads(jar.read("assets/irons_spellbooks/models/item/ice_staff.json"))
    display = shell.get("display", {})
    for perspective in ("thirdperson_righthand", "thirdperson_lefthand",
                        "firstperson_righthand", "firstperson_lefthand",
                        "ground", "fixed"):
        check(display.get(perspective) == ice["display"][perspective],
              f"ender_scepter: {perspective} matches Iron's ice_staff")
    check(display.get("gui", {}).get("scale") == [0.72, 0.72, 0.72],
          "ender_scepter: GUI scale is 0.72")
    check(display.get("gui", {}).get("rotation") == ice["display"]["gui"]["rotation"],
          "ender_scepter: GUI rotation matches Iron's ice_staff")
    if placed and np.isfinite([*center, half, amplitude]).all():
        eye_corners = np.array(list(product(*zip(center - sweep_half, center + sweep_half))))
        points = np.concatenate([*placed.values(), eye_corners])
        rotation, translation, scale = _display_matrix(display["gui"])
        xy = project_quad(points, rotation, scale, translation)[:, :2]
        span = np.ptp(xy, axis=0)
        # The first three staff icons fill or slightly clip the 16px slot; the
        # Ender Scepter matches their visual length rather than shrinking to fit.
        check(-9.5 <= xy.min() and xy.max() <= 9.5 and 17.0 <= span[0] <= 20.0
              and 17.0 <= span[1] <= 20.0,
              f"ender_scepter: GUI silhouette matches the other staff icons "
              f"({span[0]:.2f} x {span[1]:.2f})")

    # -------------------------------------------------------------- data ----
    check(recipe.get("type") == "minecraft:crafting_shaped",
          "ender_scepter: recipe is shaped")
    check(recipe.get("pattern") == [" CF", "KAC", "RK "],
          "ender_scepter: recipe pattern matches the approved grid")
    keys = recipe.get("key", {})
    expected = {
        "C": "minecraft:chorus_flower",
        "F": "minecraft:ender_eye",
        "K": "irons_spellbooks:dragonskin",
        "A": "irons_spellbooks:artificer_cane",
        "R": "minecraft:end_rod",
    }
    for key, item in expected.items():
        check(keys.get(key, {}).get("item") == item, f"ender_scepter: key {key} = {item}")
    check(recipe.get("result", {}).get("id") == "irons_spells_addenda:ender_scepter",
          "ender_scepter: recipe result")
    check(recipe.get("result", {}).get("count") == 1, "ender_scepter: recipe yields one")

    check(advancement.get("parent") == "irons_spellbooks:irons_spellbooks/staff_artificer",
          "ender_scepter: advancement follows staff_artificer")
    check(advancement.get("display", {}).get("icon", {}).get("id")
          == "irons_spells_addenda:ender_scepter", "ender_scepter: advancement icon")
    check(advancement.get("display", {}).get("frame") == "challenge",
          "ender_scepter: advancement is a challenge")
    criteria = advancement.get("criteria", {}).get("crafted", {})
    check(criteria.get("trigger") == "minecraft:inventory_changed",
          "ender_scepter: advancement triggers on inventory_changed")
    check(any("irons_spells_addenda:ender_scepter" in entry.get("items", [])
              for entry in criteria.get("conditions", {}).get("items", [])),
          "ender_scepter: advancement checks the staff item")

    check("irons_spells_addenda:ender_scepter" in tag.get("values", []),
          "ender_scepter: is in Iron's staff tag")
    check(en.get("item.irons_spells_addenda.ender_scepter") == "Ender Scepter",
          "ender_scepter: English item name is Ender Scepter")
    check(zh.get("item.irons_spells_addenda.ender_scepter") == "末影权杖",
          "ender_scepter: Chinese item name is 末影权杖")
    check(en.get("advancements.irons_spells_addenda.ender_scepter.title") == "The End-Crowned",
          "ender_scepter: English advancement name is The End-Crowned")
    check(zh.get("advancements.irons_spells_addenda.ender_scepter.title") == "终末加冕者",
          "ender_scepter: Chinese advancement name is 终末加冕者")
    check(en.get("advancements.irons_spells_addenda.ender_scepter.description")
          == "Rebuild an Artificer's Cane with dragonskin, a chorus flower, an End Rod and an Eye of Ender.",
          "ender_scepter: English advancement description is unchanged")
    check(zh.get("advancements.irons_spells_addenda.ender_scepter.description")
          == "用龙鳞、紫颂花、末地烛与末影之眼重铸匠师之杖。",
          "ender_scepter: Chinese advancement description is unchanged")
    for lang, label in ((en, "en_us"), (zh, "zh_cn")):
        for key in ("tooltip.irons_spells_addenda.ender_scepter.desc",
                    "advancements.irons_spells_addenda.ender_scepter.title",
                    "advancements.irons_spells_addenda.ender_scepter.description"):
            check(key in lang, f"ender_scepter: {label} has {key}")

    if args.jar:
        jar_path = ROOT / args.jar
        with zipfile.ZipFile(jar_path) as jar:
            names = set(jar.namelist())
            for entry in (
                    "assets/irons_spells_addenda/models/item/ender_scepter.json",
                    "assets/irons_spells_addenda/models/item/ender_scepter_body.json",
                    "assets/irons_spells_addenda/textures/item/ender_scepter.png",
                    "assets/irons_spells_addenda/textures/item/ender_scepter_eye.png",
                    "data/irons_spells_addenda/recipe/ender_scepter.json",
                    "data/irons_spells_addenda/advancement/ender_scepter.json",
                    "com/ironpatch/ironsspells/item/EnderScepter.class",
                    "com/ironpatch/ironsspells/client/EnderScepterRenderer.class",
                    "com/ironpatch/ironsspells/client/EnderScepterEyeModel.class",
                    "com/ironpatch/ironsspells/client/EnderScepterClientExtensions.class"):
                check(entry in names, f"ender_scepter: jar contains {entry}")
            cls = jar.read("com/ironpatch/ironsspells/item/EnderScepter.class")
            for token in (b"ENDER_SPELL_POWER", b"SPELL_POWER", b"SPELL_RESIST",
                          b"CAST_TIME_REDUCTION", b"StaffTier", b"ADD_MULTIPLIED_BASE",
                          b"hasCustomRendering"):
                check(token in cls, f"ender_scepter: class contains {token.decode()}")
            items = jar.read("com/ironpatch/ironsspells/registry/ModItems.class")
            check(b"ender_scepter" in items, "ender_scepter: item registry contains the id")
            client = jar.read("com/ironpatch/ironsspells/client/ClientSetup.class")
            check(b"EnderScepterRenderer" in client and b"EnderScepterClientExtensions" in client,
                  "ender_scepter: client setup registers the BEWLR extension and body")

    print()
    if errors:
        print(f"{len(errors)} error(s)")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("All Ender Scepter checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
