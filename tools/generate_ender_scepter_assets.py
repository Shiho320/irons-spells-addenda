#!/usr/bin/env python3
"""Generate the Ender Scepter item texture, model and documentation previews.

The Ender Scepter is a hybrid BEWLR staff: ``ender_scepter.json`` is a
``builtin/entity`` shell, ``ender_scepter_body.json`` is a long static body close
to Iron's own staff length, and ``EnderScepterRenderer`` draws a code-driven 3x3x3
Eye of Ender floating above the violet calyx. The body uses the same 32x32
pixel-art atlas and 3D JSON conventions as Iron's staves; the Eye has a 16x16
texture and bobs vertically at full brightness.

Run:
    python tools/generate_ender_scepter_assets.py
"""

from __future__ import annotations

import json
import math
import zipfile
from pathlib import Path

from PIL import Image

from holy_cross_render import render_model
from gui_slot_preview import centered_translation, render_slot

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
ASSETS = RES / "assets" / "irons_spells_addenda"
MODEL_PATH = ASSETS / "models" / "item" / "ender_scepter.json"
BODY_MODEL_PATH = ASSETS / "models" / "item" / "ender_scepter_body.json"
TEXTURE_PATH = ASSETS / "textures" / "item" / "ender_scepter.png"
EYE_TEXTURE_PATH = ASSETS / "textures" / "item" / "ender_scepter_eye.png"
DOCS = ROOT / "docs" / "preview"
IRONS = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))

# Each material is a hand-pixelled island. Coordinates are atlas pixels;
# the JSON uses half these values on Minecraft's 0–16 UV grid.
TILES = {
    "grip": (0, 0, 6, 32),
    "shaft": (6, 0, 4, 14),
    "gold": (10, 0, 8, 4),
    "scale": (10, 4, 8, 12),
    "petal": (18, 0, 6, 8),
    "petal_shadow": (24, 0, 6, 8),
    "petal_tip": (18, 8, 6, 8),
    "chorus_base": (6, 24, 8, 8),
    "chorus_belly": (14, 24, 8, 8),
    "chorus_fold": (22, 24, 8, 8),
    "chorus_tip": (24, 8, 8, 8),
    "end_rod": (16, 16, 4, 8),
    "dark": (20, 16, 2, 2),
}


def make_texture() -> Image.Image:
    atlas = Image.new("RGBA", (32, 32))

    def paint(tile, colors, rows):
        x, y, width, height = TILES[tile]
        assert len(rows) == height and all(len(row) == width for row in rows), tile
        palette = {format(i, "x"): bytes.fromhex(color + "ff")
                   for i, color in enumerate(colors.split())}
        palette["."] = bytes(4)
        pixels = b"".join(palette[ink] for row in rows for ink in row)
        atlas.paste(Image.frombytes("RGBA", (width, height), pixels), (x, y))

    # The alternating lap and tuck make the leather read as a woven cord.
    leather = "1a1420 282230 342b3a 44374a 59465a"
    wrap = ("312201", "031112", "103122", "211322",
            "221143", "232104", "123210", "013221")
    paint("grip", leather, wrap * 4)

    paint("shaft", "171323 262031 393144 52465b 6b5970",
          ("1320", "1320", "1420", "1320", "1320", "1320", "1220",
           "1220", "1220", "1320", "1320", "1320", "1320", "1220"))
    paint("gold", "61432f 8a6239 b78a4c deb46c f9d994 fff0b4",
          ("12344432", "13455432", "23344321", "01122110"))
    # Overlapping shield-shaped scales: a lit shoulder and dark pointed edge.
    paint("scale", "23152f 392447 52315f 754487 9359a3 ba7ac1",
          ("01344310", "12343321", "34323343", "43301434",
           "32210123", "32122213", "21034410", "10134321",
           "01343231", "12332212", "34211223", "43100134"))

    petals = "301b3e 452753 61346c 82498a a762a2 c88bb8 e1b7ce"
    # The central rib follows the sepal, rather than outlining each box.
    paint("petal_shadow", petals,
          ("123431", "123421", "123321", "013321",
           "013211", "012211", "012110", "011100"))
    paint("petal", petals,
          ("245542", "244532", "234432", "234432",
           "233421", "123321", "122321", "122211"))
    paint("petal_tip", petals,
          ("456654", "355543", "345543", "344432",
           "234432", "233422", "233421", "123321"))

    # Read from the last row of the base upwards to the first row of the tip.
    # Matching rows carry the darker pleat and its lit rim around each bend.
    chorus = ("2c183d 452653 613568 7b477f 94578f ae6d9f c287af "
              "d7a3bb e5bdc9 ead0ce efe0d2 f6ebd7 fff4de")
    paint("chorus_base", chorus,
          ("23454321", "23454321", "23443211", "12343211",
           "12332110", "12331110", "01222100", "01221100"))
    paint("chorus_belly", chorus,
          ("45787654", "45687654", "34577643", "34567543",
           "34566532", "23456532", "23455432", "23454321"))
    paint("chorus_fold", chorus,
          ("79abba98", "789aba98", "679aaa87", "6689a987",
           "56899876", "55789875", "45788765", "45787654"))
    paint("chorus_tip", chorus,
          ("....c...", "...cb...", "...cba..", "..bccb..",
           "..bccba.", ".abcbba.", ".9abcb98", "79abba98"))
    paint("end_rod", "a59889 c4b8a2 dbd0b8 f1e9cf fff9e4",
          ("1342", "1342", "1242", "1242", "1232", "1332", "1332", "0231"))
    paint("dark", "211329 342039", ("01", "00"))
    return atlas


def _uv(name: str, rect: tuple[float, float, float, float] | None = None) -> list[float]:
    """Return a UV rect in the 16-unit model grid for a named texture tile."""
    x, y, w, h = TILES[name]
    if rect is None:
        rect = (0.0, 0.0, 1.0, 1.0)
    rx, ry, rw, rh = rect
    return [
        (x + rx * w) / 2.0,
        (y + ry * h) / 2.0,
        (x + (rx + rw) * w) / 2.0,
        (y + (ry + rh) * h) / 2.0,
    ]


def _faces(tile: str, *, top: str | None = None, bottom: str | None = None,
           front: str | None = None) -> dict:
    side = {"uv": _uv(tile), "texture": "#0"}
    top_face = {"uv": _uv(top or tile), "texture": "#0"}
    bottom_face = {"uv": _uv(bottom or tile), "texture": "#0"}
    front_face = {"uv": _uv(front or tile), "texture": "#0"}
    return {
        "north": dict(front_face),
        "south": dict(side),
        "east": dict(side),
        "west": dict(side),
        "up": top_face,
        "down": bottom_face,
    }


def _box(name: str, frm, to, tile: str, *, top: str | None = None,
         bottom: str | None = None, front: str | None = None,
         rotation: dict | None = None) -> dict:
    element = {
        "name": name,
        "from": list(frm),
        "to": list(to),
        "faces": _faces(tile, top=top, bottom=bottom, front=front),
    }
    if rotation:
        element["rotation"] = rotation
    return element


def _rot(axis: str, angle: float, origin) -> dict:
    return {"angle": angle, "axis": axis, "origin": list(origin)}


def _blade(name, base, size, axis, angle, tile):
    """Make a taper segment hinged on the midpoint of its bottom face."""
    x, y, z = base
    width, length, depth = size
    low = [round(x - width / 2, 4), y, round(z - depth / 2, 4)]
    high = [round(x + width / 2, 4), round(y + length, 4), round(z + depth / 2, 4)]
    return _box(name, low, high, tile,
                rotation=_rot(axis, angle, base) if angle else None)


def _chorus_petal(name, base, axis, direction, runs):
    """Walk a petal's centre line, clipping UVs to each section of the same lamina."""
    x, y, z = base
    elements = []
    for part, tile, tilt, length, width, depth, uv_rect in runs:
        angle = direction * tilt
        radians = math.radians(angle)
        sine, cosine = math.sin(radians), math.cos(radians)
        dx, dz = (-sine, 0) if axis == "z" else (0, sine)
        # Mitre overlap only at the joint. The centre-line length is measured
        # to the next joint, independently of the thickness of each section.
        overlap = 0.09
        origin = (round(x - overlap * dx, 4), round(y - overlap * cosine, 4),
                  round(z - overlap * dz, 4))
        element = _blade(f"{name}_petal_{part}", origin, (width, length + overlap, depth),
                         axis, angle, tile)
        u, v, w, h = uv_rect
        broad = _uv(tile, (u, v, w, h))
        element["faces"]["north"]["uv"] = broad
        element["faces"]["south"]["uv"] = [broad[2], broad[1], broad[0], broad[3]]
        # The thin edges catch the colour at the edge of the blade. End faces
        # use a single horizontal stripe so the vein doesn't restart at a joint.
        for face, edge in (("east", u), ("west", u + w - 0.125)):
            element["faces"][face]["uv"] = _uv(tile, (edge, v, 0.125, h))
        element["faces"]["up"]["uv"] = _uv(tile, (u, v, w, 0.125))
        element["faces"]["down"]["uv"] = _uv(tile, (u, v + h - 0.125, w, 0.125))
        elements.append(element)
        x, y, z = x + length * dx, y + length * cosine, z + length * dz
    return elements


def make_body_model() -> dict:
    """Wrapped grip and a chorus flower cradling the floating Eye."""
    elements = [
        # The flared gold ferrule picks up the same light as the three grip rings.
        _box("tail_point", (7.51, -14.68, 7.51), (8.49, -14.33, 8.49), "end_rod"),
        _box("end_rod", (7.34, -14.33, 7.34), (8.66, -12.72, 8.66), "end_rod"),
        _box("pommel_cup", (7.19, -12.72, 7.19), (8.81, -12.26, 8.81), "gold"),
        _box("shaft_lower", (7.32, -12.26, 7.32), (8.68, -11.45, 8.68), "shaft"),
        _box("grip", (7.24, -11.45, 7.24), (8.76, 4.8, 8.76), "grip"),
        _box("grip_band_low", (7.16, -11.56, 7.16), (8.84, -11.2, 8.84), "gold"),
        _box("grip_band_mid", (7.16, -3.42, 7.16), (8.84, -3.08, 8.84), "gold"),
        _box("grip_band_high", (7.15, 4.57, 7.15), (8.85, 4.96, 8.85), "gold"),
        _box("shaft_upper", (7.32, 4.95, 7.32), (8.68, 10.9, 8.68), "shaft"),
        _box("scale_sleeve", (7.025, 10.9, 7.025), (8.975, 15.0, 8.975), "scale"),
        _box("shaft_neck", (7.15, 15.0, 7.15), (8.85, 16.78, 8.85), "shaft"),
        _box("ferrule", (6.90, 16.78, 6.90), (9.10, 17.28, 9.10), "gold"),
        _box("socket", (7.01, 17.28, 7.01), (8.99, 18.73, 8.99), "petal_shadow"),
        # The floor of the open calyx sits 0.9 below the Eye's resting underside.
        _box("cradle", (7.07, 18.73, 7.07), (8.93, 19.9, 8.93), "petal_shadow", top="dark"),
    ]

    # Upright reference: the two outer blades flare past the eye, curl
    # back in, then turn out just at their tips. The centre blade sits behind it.
    whole = (0, 0, 1, 1)
    bottom = (0, 0.5, 1, 0.5)
    top = (0, 0, 1, 0.5)
    # The tapered tip is solid in every view. Sample successively narrower
    # painted bands from the pointed tip island as the actual boxes narrow.
    tip_low = (0.125, 0.625, 0.75, 0.375)
    tip_mid = (0.375, 0.25, 0.25, 0.375)
    tip_end = (0.5, 0, 0.125, 0.25)
    for side, sign, z, rise in (("left", -1, 7.94, 0.04), ("right", 1, 7.85, -0.15)):
        elements.extend(_chorus_petal(side, (8 + sign * 0.36, 17.62 + rise, z), "z", -sign, [
            ("base", "chorus_base", 45, 2.52, 1.24, 1.01, whole),
            ("belly", "chorus_belly", 22.5, 2.50, 1.43, 0.82, whole),
            ("fold", "chorus_fold", 0, 1.06, 1.28, 0.68, bottom),
            ("return", "chorus_fold", -22.5, 1.32, 1.03, 0.60, top),
            ("tip", "chorus_tip", -22.5, 0.67, 0.78, 0.46, tip_low),
            ("lip", "chorus_tip", 0, 0.62, 0.46, 0.33, tip_mid),
            ("point", "chorus_tip", 22.5, 0.43, 0.22, 0.21, tip_end),
        ]))

        # Two short violet sepals lie on the outside of the flower's lower cup.
        elements.extend([
            _blade(f"{side}_outer_sepal", (8 + sign * 0.68, 17.66, 7.43),
                   (0.88, 2.72, 0.90), "z", -sign * 45, "petal_shadow"),
            _blade(f"{side}_outer_sepal_lobe", (8 + sign * 2.49, 19.51, 7.43),
                   (0.70, 1.59, 0.72), "z", -sign * 45, "petal"),
            _blade(f"{side}_outer_sepal_tip", (8 + sign * 3.57, 20.57, 7.43),
                   (0.37, 0.64, 0.47), "z", -sign * 22.5, "petal_tip"),
        ])

    elements.extend(_chorus_petal("back", (8.06, 17.70, 8.31), "x", 1, [
        ("base", "chorus_base", 45, 2.50, 1.27, 1.00, whole),
        ("belly", "chorus_belly", 22.5, 2.04, 1.49, 0.79, whole),
        ("fold", "chorus_fold", 0, 2.18, 1.30, 0.66, whole),
        ("tip", "chorus_tip", 0, 1.08, 0.91, 0.50, tip_low),
        ("lip", "chorus_tip", 0, 0.65, 0.52, 0.38, tip_mid),
        ("point", "chorus_tip", 0, 0.47, 0.23, 0.22, tip_end),
    ]))
    elements.extend([
        _blade("front_petal_base", (8.09, 17.59, 7.68), (1.50, 2.14, 0.88), "x", -45, "petal_shadow"),
        _blade("front_petal_lobe", (8.09, 19.0, 6.27), (1.24, 1.42, 0.72), "x", -22.5, "petal"),
        _blade("front_petal_lip", (8.09, 20.23, 5.76), (0.80, 0.72, 0.52), "x", -22.5, "petal"),
        _blade("cradle_rim", (8.09, 20.87, 5.50), (0.40, 0.55, 0.34), "x", 0, "petal_tip"),
    ])
    return {
        "credit": "Made for Iron's Spells: Addenda",
        "texture_size": [32, 32],
        "textures": {
            "0": "irons_spells_addenda:item/ender_scepter",
            "particle": "irons_spells_addenda:item/ender_scepter",
        },
        "elements": elements,
        "gui_light": "front",
    }


def make_shell_model(display: dict) -> dict:
    """The builtin/entity shell: only the outer display block lives here."""
    return {
        "credit": "Made for Iron's Spells: Addenda",
        "parent": "builtin/entity",
        "display": display,
    }


def make_eye_texture() -> Image.Image:
    """Hand-pixelled jade rim, radial green iris and tapered slit."""
    palette = {
        ".": (0, 0, 0, 0),
        "0": (15, 43, 45, 255),
        "1": (30, 75, 68, 255),
        "2": (50, 108, 78, 255),
        "3": (76, 148, 83, 255),
        "4": (124, 186, 78, 255),
        "5": (184, 218, 105, 255),
        "6": (225, 247, 208, 255),
        "7": (6, 17, 15, 255),
    }
    rows = (
        "..001111111100..",
        ".01222233332210.",
        "0122663333322210",
        "0123645574433210",
        "1233444575434311",
        "1234355775434321",
        "1234455777544321",
        "1234557777544321",
        "1233457777544321",
        "1234545777543321",
        "0123445775543210",
        "0123344575443210",
        "0122334474432210",
        "0112233343322110",
        ".01122222222110.",
        "..001111111100..",
    )
    image = Image.new("RGBA", (16, 16))
    image.putdata([palette[pixel] for row in rows for pixel in row])
    return image


def preview_with_eye(body: dict, bob: float = 0.0) -> dict:
    """Rest pose by default. UV windows match the six quads in EnderScepterEyeModel."""
    iris = [0, 0, 16, 16]
    flank = [13, 3, 16, 13]
    cap = [3, 0, 13, 2]
    eye = {
        "name": "preview_eye",
        "from": [6.5, 20.8 + bob, 6.5],
        "to": [9.5, 23.8 + bob, 9.5],
        "faces": {face: {"texture": "#eye", "uv": window} for face, window in
                  (("north", iris), ("south", iris), ("east", flank), ("west", flank),
                   ("up", cap), ("down", cap))},
    }
    return {**body, "elements": [*body["elements"], eye]}


def main() -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)

    texture = make_texture()
    eye_texture = make_eye_texture()
    body = make_body_model()

    with zipfile.ZipFile(IRONS) as jar:
        ice = json.loads(jar.read("assets/irons_spellbooks/models/item/ice_staff.json"))
    display = json.loads(json.dumps(ice["display"]))
    # Long staff body: use Iron's standard staff/scepter framing.  The larger
    # 0.72 GUI scale matches the visual length of the other staff icons (the
    # first three fill or slightly clip the 16px slot); the shell translation is
    # re-centred below.
    display["gui"]["scale"] = [0.72, 0.72, 0.72]
    shell = make_shell_model(display)

    preview = preview_with_eye(body)
    display["gui"]["translation"] = centered_translation(preview, display["gui"])
    materials = {"#0": texture, "#eye": eye_texture}

    texture.save(TEXTURE_PATH)
    eye_texture.save(EYE_TEXTURE_PATH)
    MODEL_PATH.write_text(json.dumps(shell, indent=2) + "\n", encoding="utf-8")
    BODY_MODEL_PATH.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")

    texture.resize((512, 512), Image.Resampling.NEAREST).save(DOCS / "ender_scepter_texture.png")
    eye_texture.resize((256, 256), Image.Resampling.NEAREST).save(DOCS / "ender_scepter_eye_texture.png")
    gui = shell["display"]["gui"]
    render_slot(
        preview, materials, size=256, display=gui, full_bright={"#eye"}
    ).save(DOCS / "ender_scepter_icon.png")
    render_model(
        preview, materials, size=512, view=(-0.27, 0.13, -1.0), up=(0.94, 1.0, 0.0),
        background=(34, 48, 56, 255), fit=0.86, shading=0.22, cull=True, full_bright={"#eye"}
    ).save(DOCS / "ender_scepter_model.png")
    # Face-on view to inspect both S-curves and the gap around the iris.
    crown = {**preview, "elements": [e for e in preview["elements"] if e["from"][1] >= 16.7]}
    render_model(
        crown, materials, size=384, view=(-0.08, 0.035, -1.0), fit=0.86, shading=0.16,
        background=(34, 48, 56, 255), cull=True, full_bright={"#eye"}
    ).save(DOCS / "ender_scepter_crown.png")
    render_slot(
        preview, materials, size=16, display=gui, full_bright={"#eye"}
    ).save(DOCS / "ender_scepter_gui_slot.png")

    print(f"Generated {TEXTURE_PATH.relative_to(ROOT)}")
    print(f"Generated {EYE_TEXTURE_PATH.relative_to(ROOT)}")
    print(f"Generated {MODEL_PATH.relative_to(ROOT)} (builtin/entity shell)")
    print(f"Generated {BODY_MODEL_PATH.relative_to(ROOT)} ({len(body['elements'])} elements)")
    print("Generated docs/preview/ender_scepter_{texture,eye_texture,icon,model,crown,gui_slot}.png")


if __name__ == "__main__":
    main()
