"""Folded wing webs and their silver fingers for the Staff of the Answering Wyrm."""

import math

from PIL import Image, ImageDraw


# X is distance from the staff axis. The three webs share the wrist and the
# scallops between fingers, while the first web folds forward from the grip.
WRIST = (2.65, 11.51)
INNER_FINGER = (WRIST, (2.55, 10.32), (2.48, 9.25), (2.37, 8.47),
                (2.09, 7.70), (1.82, 7.12))
MIDDLE_FINGER = (WRIST, (3.04, 10.58), (3.54, 9.35), (3.56, 8.03),
                 (3.56, 6.60), (3.48, 6.19))
LEADING_EDGE = (WRIST, (4.25, 9.91), (4.75, 8.75), (5.26, 7.36),
                (5.37, 6.37), (5.40, 5.70), (5.34, 5.20))
SHOULDER = ((.54, 9.68), (1.17, 9.42), (1.65, 9.25), (1.96, 9.91), WRIST)
INNER_HEM = ((1.82, 7.12), (1.78, 7.62), (1.62, 8.10), (1.39, 8.38),
             (1.10, 8.47), (.80, 8.44), (.54, 8.35))
MIDDLE_HEM = ((3.48, 6.19), (3.28, 6.75), (3.07, 7.19), (2.77, 7.54),
              (2.52, 7.68), (2.24, 7.66), (1.99, 7.45), (1.82, 7.12))
OUTER_HEM = ((5.34, 5.20), (5.16, 5.76), (4.94, 6.24), (4.68, 6.56),
             (4.39, 6.77), (4.12, 6.82), (3.85, 6.68), (3.65, 6.47), (3.48, 6.19))

# Each lobe has its own belly highlight and a narrow fold beside the silver finger.
WEB_FOLDS = (
    ("inner",
     (WRIST, (2.32, 9.70), (1.86, 8.12), (1.49, 8.44), (.77, 8.69),
      (1.57, 8.80), (1.81, 9.00)),
     ((2.49, 10.49), (2.46, 9.26), (2.32, 8.42), (1.93, 7.50),
      (2.08, 8.33), (2.22, 8.98))),
    ("middle",
     (WRIST, (3.25, 9.36), (3.37, 7.00), (3.07, 7.53), (2.75, 7.80),
      (2.81, 8.45), (2.95, 9.29)),
     ((2.63, 10.71), (2.61, 8.97), (2.38, 8.11), (1.95, 7.45),
      (2.22, 8.41), (2.37, 9.22))),
    ("outer",
     ((2.86, 11.10), (3.96, 9.88), (4.58, 8.48), (5.18, 6.00),
      (4.73, 6.64), (4.30, 7.00), (4.11, 7.98), (3.71, 9.54)),
     ((3.37, 10.51), (4.16, 9.80), (4.82, 8.21), (5.25, 6.26),
      (5.33, 5.55), (5.06, 6.23), (4.64, 7.89), (4.03, 9.45))),
)

WING = (32, 0, 64, 32)
RIB = (32, 32, 38, 36)
CLAW = (39, 32, 47, 36)
SILVER = (48, 36, 56, 44)
DARK_SILVER = (56, 36, 64, 44)
X_MIN, X_MAX = .54, 5.40
Y_MIN, Y_MAX = 5.20, WRIST[1]


def paint_wings(atlas):
    """Register every crease and scallop on one continuous native-texel island."""
    def pixels(points):
        return [(round((x - X_MIN) * 31 / (X_MAX - X_MIN)),
                 round((Y_MAX - y) * 31 / (Y_MAX - Y_MIN))) for x, y in points]

    skin = Image.new("RGBA", (32, 32), "#C9BDDC")
    ink = ImageDraw.Draw(skin)
    for name, light_fold, dark_fold in WEB_FOLDS:
        ink.polygon(pixels(light_fold), fill="#D8CBE8")
        ink.polygon(pixels(dark_fold), fill="#A89AC1")
        if name == "inner":
            folds = ((2.14, 9.64), (1.92, 9.13), (1.67, 8.84), (1.37, 8.75))
        elif name == "middle":
            folds = ((2.91, 10.31), (2.98, 9.54), (2.95, 8.88), (2.83, 8.34))
        else:
            folds = ((3.38, 10.20), (3.82, 9.44), (4.12, 8.59), (4.28, 7.83))
        ink.line(pixels(folds), fill="#C0B1D6", width=1)
    for hem in (INNER_HEM, MIDDLE_HEM, OUTER_HEM):
        ink.line(pixels(hem), fill="#877C99")
    for rib in (SHOULDER, INNER_FINGER, MIDDLE_FINGER, LEADING_EDGE):
        ink.line(pixels(rib), fill="#81798F")
    ink.line(pixels(((2.61, 11.28), (2.52, 9.26), (2.42, 8.45),
                     (2.14, 7.70), (1.86, 7.20))), fill="#B3ABBD")
    contour = SHOULDER + LEADING_EDGE[1:] + OUTER_HEM[1:] + MIDDLE_HEM[1:] + INNER_HEM[1:]
    mask = Image.new("L", skin.size)
    ImageDraw.Draw(mask).polygon(pixels(contour), fill=255)
    skin.putalpha(mask)
    atlas.paste(skin, WING[:2])

    metal = ImageDraw.Draw(atlas)
    for x, tone in enumerate(("#7D768A", "#B1ADBF", "#DFDDE9",
                              "#CAC8D7", "#B3B0C3", "#8F899D"), start=RIB[0]):
        metal.line((x, RIB[1], x, RIB[3] - 1), fill=tone)
    metal.point((34, 32), fill="#F0EEF5")

    nail = Image.new("RGBA", (8, 4))
    ink = ImageDraw.Draw(nail)
    edge = ((0, 2), (0, 3), (2, 3), (3, 2), (5, 1), (7, 1), (6, 0), (3, 0), (1, 1))
    ink.polygon(edge, fill="#A5A1B2")
    ink.line(((0, 2), (1, 1), (3, 0), (5, 0), (7, 1)), fill="#E0DDE9")
    ink.line(((0, 3), (2, 3), (3, 2), (5, 1), (7, 1)), fill="#777383")
    atlas.paste(nail, CLAW[:2])


def _skin_faces(tile, face, sign):
    """Give the cuboid edges the same cutout coverage as the neighboring texels."""
    width, height = tile[2] - tile[0], tile[3] - tile[1]
    u0, u1 = (0, 1) if sign > 0 else (1, 0)
    west = .50 / width if sign > 0 else 1 - .50 / width
    east = 1 - west
    du, dv = .24 / width, .24 / height
    top, bottom = .5 / height, 1 - .5 / height
    return {
        "south": face(tile, (u0, 0, u1, 1)), "north": face(tile, (u1, 0, u0, 1)),
        "west": face(tile, (west - du, 0, west + du, 1)),
        "east": face(tile, (east - du, 0, east + du, 1)),
        "up": face(tile, (u0, top - dv, u1, top + dv)),
        "down": face(tile, (u0, bottom - dv, u1, bottom + dv)),
    }


def make_wings(box, face):
    elements = []
    for side, sign in (("left", -1), ("right", 1)):
        prefix = f"wing_{side}_"
        # Adjacent web solids meet at common texel columns. Their texture stays
        # registered on both faces even where the shoulder turns back toward the grip.
        for name, u0, v0, u1, v1 in (("inner", 0, 8, 10, 23),
                                     ("middle", 10, 0, 20, 27), ("outer", 20, 5, 32, 32)):
            left, right = [X_MIN + u * (X_MAX - X_MIN) / 32 for u in (u0, u1)]
            top, bottom = [Y_MAX - v * (Y_MAX - Y_MIN) / 32 for v in (v0, v1)]
            tile = (WING[0] + u0, v0, WING[0] + u1, v1)
            x = (right + left) / 2
            yaw = -22.5 if name == "inner" else 0
            if name == "inner":
                z = 8.08 - (right - x) * math.tan(math.radians(22.5))
            else:
                z = 8.08 if name == "middle" else 8.12
            width = (right - left) / math.cos(math.radians(yaw))
            elements.append(box(prefix + name + "_membrane",
                                (8 + sign * x, (top + bottom) / 2, z),
                                (width, top - bottom, .20), tile, yaw * sign, axis="y",
                                **_skin_faces(tile, face, sign)))

        def spar(name, start, angle, length, width, depth, z):
            radians = math.radians(angle)
            x = start[0] + math.sin(radians) * length / 2
            y = start[1] - math.cos(radians) * length / 2
            return box(prefix + name, (8 + sign * x, y, z),
                       (width, length, depth), RIB, sign * angle,
                       up=face(SILVER), down=face(DARK_SILVER))

        elements.extend((
            box(prefix + "shoulder", (8 + sign * 1.10, 9.47, 7.66),
                (1.34, .22, .56), DARK_SILVER, -22.5 * sign,
                south=face(RIB, turn=90), north=face(RIB, turn=270)),
            spar("forearm", WRIST, -22.5, 2.48, .23, .46, 8.025),
            spar("leading_knuckle", WRIST, 45, 2.30, .22, .40, 8.18),
            spar("leading_finger", (4.247, 9.926), 22.5, 2.78, .17, .34, 8.18),
            spar("outer_tip", (5.32, 7.39), 0, 2.14, .13, .22, 8.18),
            spar("middle_knuckle", WRIST, 22.5, 2.38, .16, .31, 8.15),
            spar("middle_finger", (3.55, 9.36), 0, 2.84, .115, .29, 8.15),
            box(prefix + "carpal", (8 + sign * 2.63, 11.45, 8.18),
                (.46, .40, .48), SILVER, -22.5 * sign),
            box(prefix + "thumb_claw", (8 + sign * 2.86, 11.65, 8.17),
                (.55, .38, .26), CLAW, **_skin_faces(CLAW, face, sign)),
        ))
    return elements
