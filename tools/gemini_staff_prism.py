"""Faceted four-point prism shared by the Gemini item previews."""

import math

from PIL import Image, ImageColor


CENTER = (8.0, 20.6, 8.55)
RADIUS, NOTCH, HALF_DEPTH = 2.1, .60, .45
SEAT_DEPTH = .20
PERIOD_TICKS, BOB, BREATH = 72, .15, .03
OUTLINE = ((0, RADIUS), (-NOTCH, NOTCH), (-RADIUS, 0), (-NOTCH, -NOTCH),
           (0, -RADIUS), (NOTCH, -NOTCH), (RADIUS, 0), (NOTCH, NOTCH))
INNER = tuple((x * (.8 if i % 2 == 0 else .7), y * (.8 if i % 2 == 0 else .7))
              for i, (x, y) in enumerate(OUTLINE))
_UV_SCALE = 15 / RADIUS


def make_star_texture():
    """Paint the champagne setting on the inclined edge of each prism facet."""
    image = Image.new("RGBA", (32, 32))
    gold = ("#E6C57A", "#FFF0CE", "#E6C57A", "#C79B71",
            "#EBC9A0", "#BA896D", "#F3DCA6", "#E6C57A")
    crystal = ("#C2F3FF", "#62C6FF", "#89B6FF", "#A67BFF",
               "#F28CEB", "#CF91F4", "#B59CFF", "#8BDCFC")
    slope = (RADIUS - NOTCH) / NOTCH
    slope_length = math.hypot(1, slope)
    colors = {tone: ImageColor.getcolor(tone, "RGBA") for tone in
              (*gold, *crystal, "#A98469", "#FFF3D7", "#F6F4FC", "#DBC4FF")}
    pixels = image.load()
    for row in range(32):
        for col in range(32):
            x, y = (col + .5 - 16) / _UV_SCALE, (16 - row - .5) / _UV_SCALE
            near, far = sorted((abs(x), abs(y)))
            edge_distance = (RADIUS - far - slope * near) / slope_length
            # A half-texel gutter outside the true mesh keeps the four needle tips solid.
            if edge_distance < -.10:
                continue
            sector = math.floor((math.atan2(-x, y) % math.tau) / (math.pi / 4))
            tone = crystal[sector]
            if edge_distance < .28:
                tone = gold[sector]
                if edge_distance < .025 and sector in (2, 3, 4, 5):
                    tone = "#A98469"
                elif edge_distance > .10 and sector in (0, 1, 4, 6):
                    tone = "#FFF3D7"
            pixels[col, row] = colors[tone]
    pixels[15, 15] = colors["#F6F4FC"]
    pixels[15, 16] = colors["#DBC4FF"]
    pixels[16, 16] = colors["#A67BFF"]
    return image


def _surfaces(side):
    for i, a in enumerate(OUTLINE):
        j = (i + 1) % len(OUTLINE)
        b = OUTLINE[j]
        middle = tuple((u + v) * .5 for u, v in zip(a, b))
        edge = tuple(.99 * v for v in middle)
        lip = tuple(.79 * v for v in middle)
        points = ((*a, 0), (*b, 0), (*INNER[j], side * SEAT_DEPTH), (*INNER[i], side * SEAT_DEPTH))
        yield points, (edge, edge, lip, lip)

    for tip in range(0, len(OUTLINE), 2):
        j, k = (tip + 1) % len(OUTLINE), (tip - 1) % len(OUTLINE)
        # Quad triangulation folds each kite on the line from its tip to the central ridge.
        points = ((*INNER[tip], side * SEAT_DEPTH), (*INNER[j], side * SEAT_DEPTH),
                  (0, 0, side * HALF_DEPTH), (*INNER[k], side * SEAT_DEPTH))
        texels = tuple((x * .52, y * .52) for x, y in (OUTLINE[tip], OUTLINE[j], (0, 0), OUTLINE[k]))
        yield points, texels


def star_faces(ticks=0.0):
    """Place the outward-wound gold bezel and the eight glass kites in body coordinates."""
    wave = math.sin(math.tau * (ticks % PERIOD_TICKS) / PERIOD_TICKS)
    scale = 1 + BREATH * wave
    cx, cy, cz = CENTER
    cy += BOB * wave
    faces = []
    for side in (1, -1):
        for vertices, texels in _surfaces(side):
            winding = (0, 1, 2, 3) if side == 1 else (0, 3, 2, 1)
            faces.append({
                "points": [(cx + vertices[i][0] * scale, cy + vertices[i][1] * scale,
                            cz + vertices[i][2] * scale) for i in winding],
                "uv_px": [(16 + side * texels[i][0] * _UV_SCALE, 16 - texels[i][1] * _UV_SCALE)
                          for i in winding],
                "texture_size": 32, "texture": "#star",
            })
    return faces
