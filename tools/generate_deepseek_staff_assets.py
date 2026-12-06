#!/usr/bin/env python3
"""Generate the Whale-Tide Staff's 1.21.1 item models, pixel art and offline views."""

import json
import math
from pathlib import Path

from deepseek_staff_preview import composite_model, write_previews
from deepseek_staff_textures import TILES, make_atlas, make_gem_texture
from gui_slot_preview import centered_translation


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
NAME = "deepseek_staff"
DIRECTIONS = ("north", "south", "west", "east", "up", "down")


def face(tile, window=(0, 0, 1, 1), turn=0):
    x0, y0, x1, y1 = TILES[tile]
    u0, v0, u1, v1 = window
    result = {"uv": [round(n / 4, 5) for n in
                     (x0 + (x1 - x0) * u0, y0 + (y1 - y0) * v0,
                      x0 + (x1 - x0) * u1, y0 + (y1 - y0) * v1)], "texture": "#0"}
    if turn:
        result["rotation"] = turn
    return result


def box(name, center, size, tile, angle=0, axis="z", **faces):
    element = {
        "name": name,
        "from": [round(c - s / 2, 5) for c, s in zip(center, size)],
        "to": [round(c + s / 2, 5) for c, s in zip(center, size)],
        "faces": {side: faces.get(side) or face(tile) for side in DIRECTIONS},
    }
    if angle:
        element["rotation"] = {"axis": axis, "angle": angle,
                               "origin": [round(n, 5) for n in center]}
    return element


def handle():
    def sleeve(name, low, high, width, depth, tile, **faces):
        return box(name, (8, (low + high) / 2, 8), (width, high - low, depth), tile, **faces)

    panels = {side: face("spiral", (n / 4, 0, (n + 1) / 4, 1))
              for n, side in enumerate(("south", "east", "north", "west"))}
    elements = [
        box("anchor_eye", (8, -14.61, 8.06), (.42, .42, .25), "gold",
            south=face("eyelet"), north=face("eyelet")),
        box("anchor_shank", (8, -15.055, 8.07), (.18, .69, .28), "anchor"),
        box("pommel_lower_facet", (8, -13.72, 8), (1.34, 1.34, 1.54), "pommel", 45),
        box("pommel_shoulders", (8, -12.98, 8), (1.46, 1.00, 1.70), "pommel",
            south=face("pommel", (0, 0, 1, .52))),
        sleeve("pommel_silver_cap", -12.62, -12.23, 1.90, 1.77, "silver"),
        sleeve("pommel_gilt_bead", -12.23, -11.81, 1.83, 1.68, "gold"),
        sleeve("spiral_ferrule", -11.81, -11.00, 1.72, 1.63, "silver"),
        sleeve("spiral_grip", -11.00, -5.50, 1.55, 1.55, "ivory", **panels),
        sleeve("grip_gilt_band", -5.50, -5.02, 1.79, 1.72, "gold"),
        sleeve("lacquered_shaft", -5.02, 4.00, 1.56, 1.56, "shaft_plain",
               south=face("shaft_front")),
        sleeve("lace_gilt_band", 4.00, 4.17, 1.71, 1.68, "gold"),
        sleeve("lace_cuff_hem", 4.17, 4.62, 1.68, 1.65, "lace_pleat"),
        sleeve("lace_wrap", 4.62, 8.20, 1.56, 1.56, "lace_wrap"),
        sleeve("cuff_shadow_seam", 8.20, 8.67, 1.50, 1.44, "shaft_plain"),
    ]
    for sign, side in ((-1, "left"), (1, "right")):
        elements.append(box(f"anchor_{side}_arm", (8 + sign * .35, -15.155, 8.07),
                            (.78, .18, .24), "anchor", sign * 22.5))
        elements.append(box(f"anchor_{side}_fluke", (8 + sign * .656, -14.99, 8.07),
                            (.23, .36, .21), "silver", -sign * 22.5))
    return elements


def ruffles():
    elements = []
    # Four folds at the front and four at the back. The hem rises towards each
    # side like the reference apron, with a shallower ellipse in the side view.
    for layer, width, base_y, z_center in (("outer", 1.0, 8.62, 8.08), ("inner", .86, 9.18, 8.13)):
        for front in (False, True):
            which = "front" if front else "back"
            for n, offset in enumerate((-1.48, -.51, .51, 1.48)):
                outer = abs(offset) > 1
                sign = 1 if offset > 0 else -1
                y = base_y + (.22 if outer else 0) + (0 if front else .09)
                z = z_center + (1 if front else -1) * (.34 if outer else .53)
                w = (1.31 if outer else 1.20) * width
                elements.append(box(f"lace_{layer}_{which}_{n + 1}",
                                    (8 + offset * width, y, z), (w, .62, .83 if outer else .78),
                                    "lace_pleat", sign * 22.5 if outer else 0,
                                    up=face("ivory"), down=face("ivory")))
    return elements


def main_bow():
    elements = [
        box("bow_knot", (8, 10.28, 8.92), (.82, 1.00, 1.30), "navy",
            south=face("blue_stone", (.17, .15, .81, .92))),
        box("bell_chain", (8, 9.14, 9.38), (.24, 1.32, .12), "silver",
            south=face("chain"), north=face("chain")),
        box("bell_crown", (8, 8.49, 9.30), (.54, .34, .44), "silver"),
        box("bell_skirt", (8, 8.16, 9.29), (.79, .44, .54), "silver"),
        box("bell_lip", (8, 7.92, 9.28), (1.00, .17, .58), "gold", down=face("bell_mouth")),
        box("bell_clapper", (8, 7.78, 9.28), (.22, .27, .22), "silver"),
        box("charm_chain", (9.44, 8.56, 9.30), (.22, 1.32, .16), "silver",
            south=face("chain"), north=face("chain")),
        box("charm_tail_stock", (9.42, 7.79, 9.32), (.18, .37, .22), "silver"),
    ]
    for sign, side in ((-1, "left"), (1, "right")):
        u0, u1 = (0, 1) if sign > 0 else (1, 0)
        # A broad tilted fold sits in front of the narrow return. The small gap
        # between them shows the inside of the loop at the outer edge.
        elements.append(box(f"bow_{side}_fold", (8 + sign * 1.15, 10.47, 8.94),
                            (1.97, 1.57, 1.08), "navy", sign * 22.5,
                            south=face("navy", (u0, 0, u1, 1)),
                            north=face("navy", (u1, 0, u0, 1))))
        elements.append(box(f"bow_{side}_return", (8 + sign * 1.32, 10.06, 8.71),
                            (1.58, .44, .89), "navy", -sign * 22.5,
                            south=face("navy", (u0, .64, u1, 1))))
        elements.append(box(f"bow_{side}_streamer",
                            (8 + sign * (.77 if sign < 0 else 1.16),
                             9.17 if sign < 0 else 8.75, 9.03 if sign < 0 else 9.06),
                            (.90 if sign < 0 else 1.02, 2.15 if sign < 0 else 3.10, .34),
                            "streamer", sign * 22.5, south=face("streamer", (u0, 0, u1, 1)),
                            north=face("streamer", (u1, 0, u0, 1)), down=face("ribbon_hem")))
        elements.append(box(f"charm_{side}_fluke", (9.42 + sign * .294, 7.52, 9.32),
                            (.71, .31, .23), "silver", -sign * 22.5))
    return elements


def echo_ring():
    y = 14.8
    tube, apothem = .84, 3.38
    span = 2 * (apothem + tube / 2) * math.tan(math.pi / 8)
    elements = [box("ring_neck", (8, 9.99, 8.14), (.80, 3.10, .78), "shaft_plain")]

    def rim(name, center, size, angle=0, *, top=True, vertical=0):
        window = (0, 0, 1, 1) if top else (0, 1, 1, 0)
        if vertical:
            # A quarter turn lays the crosswise blue bands around an upright rail.
            a, b = (90, 270) if vertical > 0 else (270, 90)
            faces = {"south": face("ring", turn=a), "north": face("ring", turn=b),
                     "east": face("ring_outer" if vertical > 0 else "ring_inner"),
                     "west": face("ring_inner" if vertical > 0 else "ring_outer")}
        else:
            faces = {"south": face("ring", window), "north": face("ring", window),
                     "up": face("ring_outer" if top else "ring_inner"),
                     "down": face("ring_inner" if top else "ring_outer")}
        elements.append(box(f"echo_ring_{name}", center, size, "ring_inner", angle, **faces))

    rim("base", (8, y - apothem, 8), (span, tube, .84), top=False)
    for sign, side in ((-1, "left"), (1, "right")):
        # The top rail is interrupted by the tail stock. Adjacent diagonals lap
        # very slightly forward of the square-cut rails at their mitres.
        gap = .80
        rim("top_" + side, (8 + sign * (span + gap) / 4, y + apothem, 8),
            ((span - gap) / 2, tube, .84))
        rim(side, (8 + sign * apothem, y, 8), (tube, span, .84), vertical=sign)
        for sy, level in ((1, "upper"), (-1, "lower")):
            d = apothem / math.sqrt(2)
            rim(level + "_" + side, (8 + sign * d, y + sy * d, 8.009),
                (span, tube, .86), -sign * sy * 45, top=sy > 0)
    return elements


def setting():
    elements = []
    for sign, side in ((-1, "left"), (1, "right")):
        elements.append(box(f"bezel_{side}", (8 + sign * 1.65, 14.8, 8.53),
                            (.20, 2.10, .25), "gold"))
        for sy, level in ((-1, "lower"), (1, "upper")):
            elements.append(box(f"bezel_{level}_{side}",
                                (8 + sign * .97, 14.8 + sy * 1.65, 8.54),
                                (1.88, .18, .28), "gold", -sign * sy * 45))
            elements.append(box(f"claw_{level}_{side}",
                                (8 + sign * 1.58, 14.8 + sy * 1.58, 8.53),
                                (1.74, .25, .49), "gold", sign * sy * 45))
    for sy, end in ((-1, "bottom"), (1, "top")):
        elements.append(box(f"bezel_{end}", (8, 14.8 + sy * 2.255, 8.52),
                            (.80, .18, .23), "gold"))
    return elements


def crown():
    from deepseek_staff_textures import FLUKE_SEGMENTS

    elements = [
        box("fluke_tail_stock", (8, 19.45, 8.03), (1.14, 2.62, 1.08), "shaft_plain"),
        box("fluke_bow_knot", (8, 19.00, 8.47), (.46, .52, .66), "little_bow"),
    ]
    for sign, side in ((-1, "left"), (1, "right")):
        u0, u1 = (0, 1) if sign > 0 else (1, 0)
        for part, (x, y, z, width, length, depth, tilt) in FLUKE_SEGMENTS.items():
            tile = "fluke_" + part
            tx, ty, tx2, ty2 = TILES[tile]
            du, dv = .5 / (tx2 - tx), .5 / (ty2 - ty)
            west = du if sign > 0 else 1 - du
            east = 1 - west
            # Each physical side picks up the color and silhouette of its neighboring edge.
            side_faces = {"west": face(tile, (west - du / 2, 0, west + du / 2, 1)),
                          "east": face(tile, (east - du / 2, 0, east + du / 2, 1)),
                          "up": face(tile, (u0, dv / 2, u1, 1.5 * dv)),
                          "down": face(tile, (u0, 1 - 1.5 * dv, u1, 1 - dv / 2))}
            if part == "tip":
                side_faces["east" if sign > 0 else "west"] = face("fluke_tip_wall", turn=90)
            elements.append(box(f"{side}_{tile}", (8 + sign * x, y, z), (width, length, depth),
                                tile, sign * tilt, south=face(tile, (u0, 0, u1, 1)),
                                north=face("fluke_back_" + part, (u1, 0, u0, 1)),
                                **side_faces))
        elements.append(box(f"fluke_bow_{side}_ear", (8 + sign * .65, 19.06, 8.43),
                            (1.14, .63, .63), "little_bow", sign * 22.5,
                            south=face("little_bow", (u0, 0, u1, 1))))
        elements.append(box(f"fluke_bow_{side}_tail", (8 + sign * .51, 18.39, 8.40),
                            (.41, 1.43, .32), "little_bow", sign * 22.5))
    return elements


def make_body_model():
    return {"texture_size": [64, 64], "gui_light": "front",
            "textures": {"0": f"irons_spells_addenda:item/{NAME}", "particle": "#0"},
            "elements": handle() + ruffles() + main_bow() + echo_ring() + setting() + crown()}


def make_shell_model(body):
    ice = ROOT / "docs/irons_staff_models/models/ice_staff.json"
    display = json.loads(ice.read_text(encoding="utf-8"))["display"]
    # Match the other staves' GUI framing: a 45-degree in-plane diagonal that
    # shows the ring and flukes face-on; 0.58 matches the Wreath/Grimoire
    # footprint while the 40.4-unit body stays inside the slot.
    gui = {"rotation": [0, 0, -45], "scale": [.58] * 3}
    gui["translation"] = centered_translation(composite_model(body), gui)
    display["gui"] = gui
    return {"parent": "builtin/entity", "display": display}


def main():
    body = make_body_model()
    shell = make_shell_model(body)
    atlas, gem = make_atlas(), make_gem_texture()
    for suffix, model in (("", shell), ("_body", body)):
        path = ASSETS / "models/item" / f"{NAME}{suffix}.json"
        path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    atlas.save(ASSETS / "textures/item" / f"{NAME}.png")
    gem.save(ASSETS / "textures/item" / f"{NAME}_gem.png")
    write_previews(body, shell, atlas, gem, ROOT / "docs/preview")
    print(f"{NAME}: generated shell, {len(body['elements'])} baked elements, 2 textures, 5 previews")


if __name__ == "__main__":
    main()
