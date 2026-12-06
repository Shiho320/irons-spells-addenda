"""Pixel materials and baked lower body of the Twin-Star Neko Staff."""

import math

from PIL import Image, ImageDraw


SHAFT = (0, 32, 8, 56)
WRAP = (8, 32, 24, 48)
GOLD = (8, 48, 16, 56)
LEATHER = (16, 48, 24, 56)
BASE = (24, 48, 32, 56)
ROSE = (8, 56, 16, 64)
AMBER = (16, 56, 24, 64)
NEON = (24, 56, 32, 64)
FUR = ((32, 56, 48, 64), (32, 32, 48, 48), (48, 32, 64, 48), (48, 48, 64, 64))
FUR_SIDE = tuple((24 + 2*i, 32, 26 + 2*i, 48) for i in range(4))
LINK = (32, 48, 40, 56)
CHARM = (40, 48, 48, 56)
BUCKLE = (0, 56, 8, 64)

# The pelt is drawn in model space so the hair and curl can cross a joint
# without changing direction. The last curve turns over at the pink tip.
TAIL_PARTS = (
    ("root", 9.84, -8.14, 8.48, 2.90, 2.25, 1.62, 0),
    ("outer_curve", 11.55, -5.89, 8.62, 2.82, 6.03, 1.55, 0),
    ("return_curve", 10.80, -1.60, 8.74, 2.10, 5.31, 1.43, 22.5),
    ("pink_tip", 11.12, 1.38, 8.84, 2.10, 3.10, 1.30, -45),
)
TAIL_CURVES = (
    ((8.45, -8.04), (9.08, -8.63), (10.05, -8.83), (10.79, -8.13)),
    ((10.79, -8.13), (12.27, -6.73), (12.48, -5.24), (11.57, -3.65)),
    ((11.57, -3.65), (10.82, -2.34), (9.68, -1.05), (10.30, .64)),
    ((10.30, .64), (10.78, 1.95), (11.53, 2.48), (12.30, 1.93)),
)
TAIL_CORES = (
    (9.67, -8.42, 2.45, .73, 1.48, 0),
    (11.41, -6.31, .70, 4.65, 1.42, -22.5),
    (11.10, -1.79, .69, 5.70, 1.32, 22.5),
    (10.91, 1.33, .71, 2.60, 1.12, -45),
)


def _fur_tiles(atlas):
    samples = []
    for i, (a, b, c, d) in enumerate(TAIL_CURVES):
        for step in range(65):
            t = step / 64
            u = 1 - t
            x, y = (u**3 * a[k] + 3*u*u*t*b[k] + 3*u*t*t*c[k] + t**3*d[k] for k in (0, 1))
            dx, dy = (u*u*(b[k] - a[k]) + 2*u*t*(c[k] - b[k]) + t*t*(d[k] - c[k])
                      for k in (0, 1))
            length = math.hypot(dx, dy)
            samples.append((x, y, -dy / length, dx / length, i + t))

    shades = (
        ("5E4B91", "7658B0", "8C6AE6", "A085E9", "B49AEF"),
        ("7054A2", "886BB9", "A78BDF", "B9A0ED", "CFB2F3"),
        ("8E69AB", "A782BB", "C79CD1", "D9ADE1", "E6BDEB"),
        ("AC79A6", "C58ABA", "E19CCE", "F29CD8", "F7B8E6"),
        ("BE84AD", "D590BA", "EFA6D5", "F7B8E6", "FAD1E9"),
    )
    colors = [[tuple(bytes.fromhex(value + "ff")) for value in row] for row in shades]
    locks = ((.24, .12, .37, .31), (.83, -.25, .48, .26),
             (1.24, .48, .34, .27), (1.66, -.05, .34, .33),
             (2.12, -.44, .45, .26), (2.28, .40, .37, .32),
             (2.73, -.10, .45, .34), (3.06, .48, .39, .31),
             (3.38, -.24, .42, .34), (3.62, .39, .25, .30))

    for i, (_, cx, cy, _, width, height, _, degrees) in enumerate(TAIL_PARTS):
        left, top, right, bottom = FUR[i]
        nx, ny = right - left, bottom - top
        image = Image.new("RGBA", (nx, ny))
        angle = math.radians(degrees)
        local = [sample for sample in samples if i - .19 <= sample[-1] <= i + 1.19]
        for v in range(ny):
            for h in range(nx):
                lx, ly = ((h + .5) / nx - .5) * width, (.5 - (v + .5) / ny) * height
                x = cx + lx * math.cos(angle) - ly * math.sin(angle)
                y = cy + lx * math.sin(angle) + ly * math.cos(angle)
                px, py, normal_x, normal_y, t = min(
                    local, key=lambda p: (x - p[0])**2 + (y - p[1])**2)
                distance = math.hypot(x - px, y - py)
                side = (x - px) * normal_x + (y - py) * normal_y
                radius = .75 + .08 * math.sin(t * 3.02)
                if t > 3.45:
                    radius *= max(.04, (4 - t) / .55) ** .68
                tooth = (t * 5 + (.3 if side > 0 else .7)) % 1
                radius *= .94 + .18 * max(0, (tooth - .46) / .54)
                if distance > radius:
                    continue
                s = side / radius
                pigment = t + .12 * s + .065 * math.sin(5.3 * t + 2 * s)
                palette = sum(pigment > boundary for boundary in (1.43, 2.49, 2.96, 3.62))
                tone = 0 if s < -.82 else 1 if s < -.47 else 2 if s < .21 else 3 if s < .82 else 1
                for start, offset, span, breadth in locks:
                    phase = (t - start) / span
                    if 0 < phase < 1 and abs(s - offset - .34 * phase) < breadth * (1 - phase):
                        tone = min(4, tone + 1)
                        break
                image.putpixel((h, v), colors[palette][tone])
        atlas.paste(image, (left, top))
        wall = Image.new("RGBA", (2, 16))
        for row in range(16):
            t = i + (15.5 - row) / 16
            palette = sum(t > boundary for boundary in (1.43, 2.49, 2.96, 3.62))
            wall.putpixel((0, row), colors[palette][1])
            wall.putpixel((1, row), colors[palette][2 + int(row in (4, 5, 11))])
        atlas.paste(wall, FUR_SIDE[i][:2])


def _tile(atlas, rect, colors, rows):
    x, y, right, bottom = rect
    swatches = [bytes.fromhex(color + "ff") for color in colors.split()]
    assert len(rows) == bottom - y and all(len(row) == right - x for row in rows)
    data = b"".join(bytes(4) if digit == "." else swatches[int(digit, 16)]
                    for row in rows for digit in row)
    atlas.paste(Image.frombytes("RGBA", (right - x, bottom - y), data), (x, y))


def paint_haft(atlas):
    lacquer = Image.new("RGBA", (8, 24), "#30294F")
    pen = ImageDraw.Draw(lacquer)
    pen.rectangle((0, 0, 1, 31), fill="#231F3F")
    pen.line([(0, 1), (0, 30)], fill="#1B1633")
    pen.line([(7, 0), (7, 31)], fill="#251F42")
    pen.line([(3, 0), (3, 14), (2, 21), (2, 31)], fill="#49406E")
    pen.line([(4, 0), (4, 20), (3, 24), (3, 31)], fill="#3A3160")
    pen.line([(3, 4), (3, 8)], fill="#5A4E80")
    pen.line([(5, 23), (5, 30)], fill="#393056")
    atlas.paste(lacquer, SHAFT[:2])

    cloth = ("A18BBF", "BCAACF", "D6CEEB", "EAE3F2",
             "F6F4FC", "F6F4FC", "F6F4FC", "E1D9EE")
    wrap = Image.new("RGBA", (16, 16))
    for y in range(wrap.height):
        for x in range(wrap.width):
            fold = (y + x) % 8
            wrap.putpixel((x, y), tuple(bytes.fromhex(cloth[fold] + "ff")))
    atlas.paste(wrap, WRAP[:2])

    gold = "584052 917054 BD945F D1AD72 E6C57A F3DCA6 FBEBCD"
    _tile(atlas, GOLD, gold, (
        "34455432", "45566543", "34455543", "23344432",
        "22344332", "12233321", "12233221", "01222110"))
    _tile(atlas, LEATHER, "171328 201B34 302841 44374F 63516A", (
        "11222211", "22333332", "12334321", "01233221",
        "01222221", "01122210", "22333322", "01111110"))
    _tile(atlas, BASE, "141123 1B1633 251E3A 342844 493655 664B74 947CB3", (
        "34455443", "22333332", "23344332", "23344332",
        "12233221", "12233221", "01222210", "01111110"))
    _tile(atlas, NEON, "151125 211A35 302344 493455 665176 8A6BFF 928BFF A7C8FF", (
        "34444443", "22333332", "22333322", "12222221",
        "55566555", "66677666", "12222221", "01111110"))
    gem = (
        "44bbbba2", "4bcc99a3", "3bc999a2", "3baaa882",
        "3aa99872", "3a998772", "2a988772", "27987711")
    _tile(atlas, ROSE, gold + " 6D294F A43760 C5416E E6538C F888AB FFC8D8", gem)
    _tile(atlas, AMBER, gold + " 905033 B96A36 DE8B3D F5B841 FAD572 FFE9A3", gem)
    _tile(atlas, LINK, gold, (
        "..2332..", ".345543.", "244..432", "35....42",
        "35....32", "24....32", ".234432.", "..1221.."))
    _tile(atlas, CHARM, gold, (
        "...3....", "...54...", "...65...", "35565442",
        ".345543.", "..3443..", "..3..32.", ".2....1."))
    _tile(atlas, BUCKLE, gold + " 211A34 302942", (
        "23344332", "45666553", "35888843", "34844553",
        "34833343", "34777743", "24444432", "12233221"))

    _fur_tiles(atlas)


def make_haft(box, face):
    sides = ("south", "east", "north", "west")

    def band(name, bottom, top, width, tile, **faces):
        return box(name, (8, (bottom + top) / 2, 8), (width, top - bottom, width),
                   tile, **faces)

    def disk(name, bottom, top, diameter, tile):
        # Four face-to-face bars form the solid regular octagon. Relieve the
        # overlapping lids by a fraction of a texel to leave one surface on top.
        span = diameter * math.tan(math.pi / 8)
        parts = []
        lid = face(BASE, (.48, .24, .52, .26))
        for i, (width, depth, angle) in enumerate(((span, diameter, 0), (diameter, span, 0),
                                                   (span, diameter, 45), (span, diameter, -45))):
            relief = i * .006
            parts.append(box(f"{name}_{i + 1}", (8, (bottom + top) / 2, 8),
                             (width, top - bottom - 2 * relief, depth), tile, angle, "y",
                             up=lid, down=lid))
        return parts

    parts = disk("disc_neon_rim", -15, -14.02, 3.40, NEON)
    parts += disk("disc_upper_tier", -14.02, -13.27, 2.62, BASE)
    parts.extend((
        band("base_socket", -13.27, -12.56, 2.17, BASE),
        band("base_socket_lilac_welt", -12.56, -12.38, 2.02, NEON,
             **{side: face(NEON, (.20, .50, .79, .56)) for side in sides}),
        band("base_neck", -12.38, -11.42, 1.84, BASE),
        band("wrap_lower_clasp", -11.42, -11.17, 1.87, LEATHER),
        band("white_spiral_wrap", -11.17, -6.86, 1.75, WRAP,
             **{side: face(WRAP, (n / 4, 0, (n + 1) / 4, 1)) for n, side in enumerate(sides)}),
        band("wrap_upper_gilt_rim", -6.86, -6.60, 2.04, GOLD),
        band("jeweled_gold_cuff", -6.60, -5.03, 1.95, GOLD),
        band("cuff_rolled_rim", -5.03, -4.78, 2.04, GOLD),
        band("shaft_lower", -4.78, 1.04, 1.55, SHAFT),
        band("leather_strap", 1.04, 2.39, 1.76, LEATHER),
        band("shaft_upper", 2.39, 13.13, 1.55, SHAFT),
    ))
    for name, x, z, size, tile in (("left_rose", 7.30, 8.97, .505, ROSE),
                                   ("center_rose", 8.00, 9.01, .57, ROSE),
                                   ("right_amber", 8.70, 8.97, .505, AMBER)):
        parts.append(box("set_" + name, (x, -5.78, z), (size, size, .24), GOLD, 45,
                         north=face(tile, (1, 0, 0, 1)), south=face(tile)))

    def charm(name, center, size, angle=0):
        return box(name, center, (size, size, .15), CHARM, angle, "y",
                   north=face(CHARM, (1, 0, 0, 1)),
                   west=face(CHARM, (.025, 0, .065, 1)),
                   east=face(CHARM, (.925, 0, .965, 1)),
                   up=face(CHARM, (0, .025, 1, .075)),
                   down=face(CHARM, (0, .925, 1, .975)))

    parts.extend((
        box("strap_gold_buckle", (8.06, 1.71, 8.90), (.73, .67, .16), GOLD,
            south=face(BUCKLE)),
        box("strap_leather_tab", (8.95, 1.51, 8.48), (.56, .47, .24), LEATHER, -22.5),
        box("strap_charm_chain", (9.16, 1.11, 8.53), (.11, .65, .12), GOLD),
        charm("strap_star_charm", (9.16, .60, 8.57), .56),
    ))

    # Each diagonal follows one shaft face. Adjacent runs share endpoints at
    # the corners, so the raised links and charms hang from a continuous wire.
    radius = .80
    path = ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1), (1, -1))
    orientations = (("z", 45), ("x", 45), ("z", -45), ("x", -45),
                    ("z", 45), ("x", 45))
    offsets = ((0, 1), (1, 0), (0, -1), (-1, 0), (0, 1), (1, 0))
    for i, ((ax, az), (bx, bz)) in enumerate(zip(path, path[1:])):
        axis, angle = orientations[i]
        nx, nz = offsets[i]

        def at(t, lift):
            return (8 + ((1 - t) * ax + t * bx) * radius + lift * nx,
                    12.64 - (i + t) * 2 * radius,
                    8 + ((1 - t) * az + t * bz) * radius + lift * nz)

        length = 2 * radius * math.sqrt(2) + .03
        parts.append(box(f"spiral_chain_wire_{i + 1}", at(.5, 0), (.092, length, .092),
                         GOLD, angle, axis))
        panels = ("north", "south") if nz else ("east", "west")
        for j, t in enumerate((.27, .73) if i == 0 else (.50,)):
            dims = (.24, .36, .12) if nz else (.12, .36, .24)
            parts.append(box(f"spiral_chain_link_{i + 1}_{j + 1}", at(t, .048), dims,
                             GOLD, angle, axis, **{side: face(LINK) for side in panels}))
        if i in (0, 2, 4):
            for j, t in enumerate((.045, .95) if nz > 0 else (.28,)):
                parts.append(charm(f"spiral_chain_star_{i + 1}_{j + 1}", at(t, .085), .52))

    for i, (name, x, y, z, width, length, depth, angle) in enumerate(TAIL_PARTS):
        tile = FUR[i]
        # The outline's box is wider than the pelt at a bend. Put the visible
        # side walls inside that outline, where they join its fur from either side.
        empty = face(CHARM, (.02, .02, .09, .09))
        parts.append(box("tail_" + name, (x, y, z), (width, length, depth), tile, angle,
                         north=face(tile, (1, 0, 0, 1)), west=empty, east=empty,
                         up=empty, down=empty))
        cx, cy, w, h, d, tilt = TAIL_CORES[i]
        parts.append(box("pelt_core_" + name, (cx, cy, z), (w, h, d), FUR_SIDE[i], tilt))
    return parts
