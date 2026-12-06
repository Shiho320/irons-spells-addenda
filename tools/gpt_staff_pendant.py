"""The Answering Wyrm's earring, in the same pivot space as GptStaffCrystalModel."""

import math

from PIL import Image, ImageDraw


PIVOT = (10.2, 21.2, 8.3)
CENTER = (10.2, 19.35, 8.3)
WIDTH, HEIGHT, DEPTH = 1.50, 2.80, .80
PERIOD_TICKS = 72
SWING_DEGREES = 5.0
_CENTER_Y = CENTER[1] - PIVOT[1]
_LINK_OUTLINE = ((0, 1), (-1, .5), (-1, -.5), (0, -1), (1, -.5), (1, .5))


def make_crystal_texture():
    image = Image.new("RGBA", (16, 16), "#AD8AE1")
    ink = ImageDraw.Draw(image)
    # Columns 0..11 are one continuous painting across the four front facets.
    ink.rectangle((0, 0, 11, 7), fill="#AD8AE1")
    ink.polygon([(6, 0), (0, 8), (5, 8)], fill="#C4A7EC")
    ink.polygon([(6, 0), (5, 8), (8, 8)], fill="#AB82DD")
    ink.polygon([(6, 0), (9, 5), (11, 8), (8, 7)], fill="#9972D0")
    ink.polygon([(1, 7), (4, 3), (4, 5), (3, 7)], fill="#D9C2F7")
    ink.line([(4, 3), (4, 4), (3, 5)], fill="#FAF5FF")
    ink.polygon([(0, 8), (5, 8), (6, 15)], fill="#9270CA")
    ink.polygon([(0, 8), (2, 8), (6, 15)], fill="#7E5BC4")
    ink.polygon([(5, 8), (11, 8), (6, 15)], fill="#B69BE8")
    ink.polygon([(8, 8), (11, 8), (6, 15)], fill="#A281D6")
    ink.line([(5, 8), (6, 8), (7, 8)], fill="#BEA1ED")
    for x, crown, pavilion in ((12, "#9877CE", "#7959AC"), (13, "#AD91D8", "#9271C0")):
        ink.line((x, 0, x, 7), fill=crown)
        ink.line((x, 8, x, 15), fill=pavilion)
    # The links and ferrule sample the centers of these four silver bands.
    for y, color in enumerate(("#ECF0F8", "#C0C9D9", "#97A1B5", "#747D92")):
        ink.rectangle((14, y * 4, 15, y * 4 + 3), fill=color)
    return image


def _crystal():
    top = (0, _CENTER_Y + HEIGHT / 2, 0)
    bottom = (0, _CENTER_Y - HEIGHT / 2, 0)
    waist = ((-WIDTH / 2, _CENTER_Y, 0), (-.08, _CENTER_Y, DEPTH / 2),
             (WIDTH / 2, _CENTER_Y, 0), (.08, _CENTER_Y, -DEPTH / 2))
    for side in range(4):
        a, b = waist[side], waist[(side + 1) % 4]
        for points in ((top, a, b), (bottom, b, a)):
            uvs = [(6 + x * 11 / WIDTH if side < 2 else 12.5 + side - 2,
                    8 - (y - _CENTER_Y) * 15 / HEIGHT) for x, y, _ in points]
            yield points, uvs


def _silver(points, band):
    return points, [(15.0, 2.0 + 4.0 * band)] * len(points)


def _link(center_y, yaw):
    cos_y, sin_y = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def contour(rx, ry, depth):
        return [(x * rx * cos_y + depth * sin_y, center_y + y * ry,
                 -x * rx * sin_y + depth * cos_y) for x, y in _LINK_OUTLINE]

    outer_front, outer_back = (contour(.150, .180, z) for z in (.031, -.031))
    inner_front, inner_back = (contour(.105, .140, z) for z in (.031, -.031))
    for i in range(6):
        j = (i + 1) % 6
        band = (0, 1, 2, 3, 2, 1)[i]
        yield _silver((outer_front[i], outer_front[j], inner_front[j], inner_front[i]), band)
        yield _silver((outer_back[i], inner_back[i], inner_back[j], outer_back[j]), 2)
        yield _silver((outer_front[i], outer_back[i], outer_back[j], outer_front[j]), band)
        yield _silver((inner_front[i], inner_front[j], inner_back[j], inner_back[i]), 3)


def _cap():
    def rim(y, rx, rz):
        return ((-rx, y, 0), (0, y, rz), (rx, y, 0), (0, y, -rz))

    top = rim(-.415, .068, .050)
    base = rim(-.665, .156, .094)
    yield _silver(top, 0)
    yield _silver(base[::-1], 3)
    for i, band in enumerate((0, 1, 3, 2)):
        j = (i + 1) % 4
        yield _silver((top[i], base[i], base[j], top[j]), band)


def pendant_faces(ticks=0.0):
    phase = math.tau * (ticks % PERIOD_TICKS) / PERIOD_TICKS
    angle = math.radians(SWING_DEGREES * math.sin(phase))
    cos_z, sin_z = math.cos(angle), math.sin(angle)
    faces = []
    for group in (_crystal(), _link(-.085, 65), _link(-.310, -25), _cap()):
        for vertices, uvs in group:
            points = [(PIVOT[0] + x * cos_z - y * sin_z,
                       PIVOT[1] + x * sin_z + y * cos_z, PIVOT[2] + z) for x, y, z in vertices]
            faces.append({"points": points, "uv_px": uvs, "texture_size": 16, "texture": "#crystal"})
    return faces
