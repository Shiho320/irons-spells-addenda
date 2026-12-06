#!/usr/bin/env python3
"""Generate the Grimoire Staff's baked body, BEWLR shell, atlases and previews."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from evocation_staff_textures import body_texture, pages_texture, tile_uv

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
TEXTURES = ASSETS / "textures/item"
MODELS = ASSETS / "models/item"
PREVIEW = ROOT / "docs/preview"
FACES = ("north", "south", "west", "east", "up", "down")
SPINE = (8.0, 15.7, 8.25)


def box(name, low, high, material, *, surfaces=None, rotation=None):
    surfaces = surfaces or {}
    element = {
        "name": name,
        "from": [round(value, 4) for value in low],
        "to": [round(value, 4) for value in high],
        "faces": {
            face: {"uv": tile_uv(surfaces.get(face, material)), "texture": "#0"}
            for face in FACES
        },
    }
    if rotation is not None:
        axis, angle, origin = rotation
        element["rotation"] = {
            "origin": [round(value, 4) for value in origin], "axis": axis, "angle": angle,
        }
    return element


def strap(name, x, y, length, width, back, front, angle, material, **kwargs):
    """A single flat bar rising from (x,y), bent about Z in a legal model step."""
    return box(name, (x - width / 2, y, back), (x + width / 2, y + length, front),
               material, rotation=("z", angle, (x, y, (back + front) / 2)), **kwargs)


def make_shaft():
    def turned(name, bottom, top, radius, material):
        return box(name, (8 - radius, bottom, 8 - radius), (8 + radius, top, 8 + radius),
                   material, rotation=("y", 22.5, (8, bottom, 8)))

    return [
        turned("walnut_lower_shaft", -12.74, 1.72, 0.64, "wood"),
        turned("wrapped_grip", 1.67, 7.22, 0.78, "wrap"),
        turned("walnut_neck", 7.18, 10.03, 0.70, "wood"),
        turned("lower_grip_binding", 1.56, 1.80, 0.82, "leather"),
        turned("upper_grip_knot", 6.70, 7.20, 0.86, "ribbon"),
        turned("engraved_lower_collar", 7.43, 8.00, 0.99, "gold"),
        turned("engraved_upper_collar", 9.36, 9.99, 1.03, "gold"),
        turned("pommel_neck", -13.01, -12.49, 0.85, "arcane"),
        turned("silver_pommel_cap", -14.23, -12.97, 0.83, "silver"),
        box("cut_silver_finial", (7.05, -15.18, 7.49), (8.95, -13.28, 8.51), "silver",
            rotation=("z", 45, (8, -14.23, 8))),
        # A broad pennon turns back on itself at the bottom. Its raised knot,
        # changing depth, folded tip and shorter split stay legible edge-on.
        box("ribbon_knot", (8.54, 6.49, 8.26), (9.17, 7.03, 8.98), "ribbon",
            rotation=("z", 22.5, (8.82, 6.77, 8.68))),
        strap("sash_upper_fold", 10.36, 3.0, 4.28, 1.04, 8.46, 8.70, 22.5, "ribbon"),
        box("sash_hanging_fold", (9.85, -0.84, 8.54), (10.91, 3.11, 8.80), "ribbon"),
        strap("sash_return_fold", 9.51, -2.80, 2.31, 0.83, 8.64, 8.89, -22.5, "ribbon"),
        strap("sash_split_tip", 9.05, -3.62, 1.09, 0.39, 8.70, 8.93, -22.5, "ribbon"),
        strap("sash_short_tip", 10.48, -2.58, 1.96, 0.39, 8.49, 8.69, 0, "ribbon"),
    ]


def make_cradle():
    elements = [
        box("mount_central_tenon", (7.56, 9.89, 7.18), (8.44, 15.87, 8.14), "arcane_dark"),
        box("mount_square_heel", (7.28, 10.03, 7.19), (8.72, 11.47, 8.56), "arcane",
            rotation=("z", 45, (8, 10.75, 8))),
    ]
    # The side frames are continuous from the shaft up to the outside covers.
    # Separate rails form actual negative spaces around the inner lancet.
    for side, sign in (("left", -1), ("right", 1)):
        def rib(label, offset, height, length, width, back, front, angle, material="arcane"):
            elements.append(strap(f"{side}_{label}", 8 + sign * offset, height, length,
                                  width, back, front, angle * sign, material))

        rib("rising_lower_frame", 0.02, 10.08, 3.04, 0.67, 7.37, 8.58, -45)
        rib("frame_waist", 2.12, 12.18, 1.54, 0.62, 7.43, 8.63, -22.5)
        rib("outer_shoulder", 2.66, 13.54, 2.09, 0.72, 7.39, 8.72, -45)
        rib("inward_top_hook", 4.10, 14.95, 1.74, 0.66, 7.53, 9.07, 22.5)
        rib("inner_arch", 0.31, 13.68, 2.53, 0.50, 7.69, 8.74, -45)
        rib("book_saddle", 2.02, 15.40, 1.06, 0.57, 7.56, 8.86, -22.5)
        rib("chain_lug", 3.95, 12.96, 1.29, 0.40, 7.96, 8.59, 22.5, "iron")
        # The brass peg is stationary. Animated links begin just below its lip.
        x = 8 + sign * 3.95
        elements.append(box(f"{side}_rivet", (x - 0.24, 12.88, 8.29),
                            (x + 0.24, 13.30, 8.70), "gold",
                            rotation=("z", 45, (x, 13.09, 8.5))))
    elements.extend([
        box("central_lozenge", (6.78, 11.88, 7.73), (9.22, 14.32, 8.89), "arcane_dark",
            rotation=("z", 45, (8, 13.1, 8))),
        box("emerald_gold_setting", (6.99, 12.09, 8.83), (9.01, 14.11, 9.17), "gold",
            rotation=("z", 45, (8, 13.1, 8.9))),
        box("raised_emerald", (7.37, 12.20, 9.10), (8.63, 14.00, 9.55), "gem"),
    ])
    return elements


def make_book():
    # Local +Z faces the reader. Both halves fold toward the reader about the
    # same Y axis as the animated leaves, leaving the inked rectos unobstructed.
    elements = [
        box("leather_spine", (7.44, 15.64, 6.73), (8.56, 23.03, 7.63), "leather",
            surfaces={"north": "spine"}),
        box("spine_headband", (7.43, 22.63, 6.69), (8.57, 22.93, 7.64), "gold"),
        box("spine_tailband", (7.43, 15.78, 6.69), (8.57, 16.08, 7.64), "gold"),
        box("silk_in_gutter", (7.77, 15.66, 7.59), (8.23, 22.95, 8.22), "ribbon"),
        box("bookmark_fold", (7.80, 15.63, 8.10), (8.20, 15.92, 8.65), "ribbon"),
        strap("bookmark_tail", 8.14, 14.74, 1.02, 0.42, 8.48, 8.68, 0, "ribbon"),
    ]
    for side, sign in (("left", -1), ("right", 1)):
        rotation = ("y", -sign * 22.5, SPINE)

        def leaf_part(name, inner, outer, bottom, top, back, front, material, **kwargs):
            left, right = sorted((8 + sign * inner, 8 + sign * outer))
            elements.append(box(f"{side}_{name}", (left, bottom, back), (right, top, front),
                                material, rotation=rotation, **kwargs))

        outer_cover = "cover" if side == "right" else "cover_back"
        leaf_part("cover_board", -0.02, 4.65, 15.70, 23.00, 6.93, 7.37, "leather",
                  surfaces={"north": outer_cover})
        # Two inset signatures give the page edges distinct silhouettes. The
        # atlas supplies the finer leaf lines without more geometry.
        leaf_part("lower_signature", 0.08, 4.40, 15.82, 22.91, 7.37, 7.88, "edges",
                  surfaces={"north": "paper", "south": "paper"})
        leaf_part("upper_signature", 0.13, 4.25, 15.93, 22.83, 7.88, SPINE[2], "edges",
                  surfaces={"north": "paper", "south": "paper"})
        for label, bottom, top in (("tail", 15.65, 16.19), ("head", 22.53, 23.05)):
            leaf_part(f"gilt_{label}_corner", 4.28, 4.69, bottom, top, 6.89, 7.46, "gold")
    return elements


def make_staff_body():
    sprite = "irons_spells_addenda:item/evocation_staff"
    return {
        "texture_size": [64, 64], "gui_light": "front",
        "textures": {"0": sprite, "particle": sprite},
        "elements": make_shaft() + make_cradle() + make_book(),
    }


def make_staff_shell():
    # Holy Cross carries the established ice_staff display for all hand slots.
    display = json.loads((MODELS / "holy_cross.json").read_text(encoding="utf-8"))["display"]
    # A pure Z tilt (like the Wreath Staff) keeps the open book's pages facing
    # the GUI camera while matching the first four staves' diagonal framing.
    # -45 / 0.58 gives a projected 18.2 x 18.1 silhouette, close to the Ender
    # Scepter's 18.3 x 18.4, so it fills the slot instead of floating small.
    display["gui"] = {"rotation": [0, 0, -45], "translation": [0.5893, 0.6447, 0],
                      "scale": [0.58, 0.58, 0.58]}
    return {"parent": "builtin/entity", "display": display}


def main():
    from evocation_staff_preview import write_previews

    for directory in (TEXTURES, MODELS, PREVIEW):
        directory.mkdir(parents=True, exist_ok=True)
    shell, body = make_staff_shell(), make_staff_body()
    for name, model in (("evocation_staff", shell), ("evocation_staff_body", body)):
        (MODELS / f"{name}.json").write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    body_image, pages_image = body_texture(), pages_texture()
    for name, preview, image in (("evocation_staff", "evocation_staff_texture", body_image),
                                 ("evocation_staff_pages", "evocation_staff_pages", pages_image)):
        image.save(TEXTURES / f"{name}.png")
        image.resize((512, 512), Image.Resampling.NEAREST).save(PREVIEW / f"{preview}.png")
    write_previews(body, shell, body_image, pages_image, PREVIEW)
    print(f"Grimoire Staff: {len(body['elements'])} baked elements, 2 atlases, previews in {PREVIEW}")


if __name__ == "__main__":
    main()
