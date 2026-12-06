"""Ivory horns, silver fork and folded-ribbon rose for the Answering Wyrm."""

import math

from PIL import Image, ImageDraw


# Centers, Z rotations and depths describe one horn, measured from the shaft axis.
# The first three sections overlap at the bend. The painted tips reach y=25.
HORN_RUNS = (
    ("root", (2.52, 14.84, 8.014), (1.60, 4.55, 1.46), -45, (0, 10)),
    ("bow", (4.17, 17.96, 7.996), (1.48, 3.89, 1.32), 0, (10, 19)),
    ("sweep", (3.24, 21.51, 7.988), (1.06, 4.61, 1.02), 22.5, (19, 26)),
    ("tip", (1.55, 24.208, 7.982), (.54, 2.06, .34), 45, (26, 32)),
)
TIP_ROWS = ((3, 3), (3, 3), (2, 3), (2, 4), (2, 4), (1, 4), (1, 5), (0, 5), (0, 5))
# (height, center, slope, radius perpendicular to the curve).
PROFILE = (
    (12.70, .42, .84, .83), (13.63, 1.30, 1.01, .83),
    (14.98, 2.65, .97, .82), (16.14, 3.68, .61, .78),
    (16.98, 4.05, .23, .74), (17.96, 4.16, .00, .72),
    (18.84, 4.10, -.15, .67), (19.71, 3.95, -.30, .64),
    (21.45, 3.26, -.44, .57), (22.90, 2.61, -.49, .47),
    (23.58, 2.25, -.65, .36), (24.16, 1.74, -.96, .25),
    (25.00, .87, -1.00, .06),
)
ROSE = (0, 34, 24, 58)
ROSE_BACK = (24, 34, 32, 42)
SOCKET = (24, 42, 32, 54)
EYE = (24, 54, 32, 62)
IVORY_EDGE = (10, 58, 24, 64)
SILVER = (48, 36, 56, 44)
SILVER_DARK = (56, 36, 64, 44)


def _section_at(y):
    for lower, upper in zip(PROFILE, PROFILE[1:]):
        if y <= upper[0]:
            break
    y0, x0, slope0, r0 = lower
    y1, x1, slope1, r1 = upper
    length = y1 - y0
    t = max(0, min(1, (y - y0) / length))
    # A Hermite centerline joins the generous root to a fine swept point.
    center = ((2*t**3 - 3*t**2 + 1)*x0 + (t**3 - 2*t**2 + t)*length*slope0
              + (-2*t**3 + 3*t**2)*x1 + (t**3 - t**2)*length*slope1)
    slope = ((6*t*t - 6*t)*x0/length + (3*t*t - 4*t + 1)*slope0
             + (-6*t*t + 6*t)*x1/length + (3*t*t - 2*t)*slope1)
    return center, ((1-t)*r0 + t*r1) * math.hypot(1, slope)


def _bone_ink(x, y, reverse):
    center, half_width = _section_at(y)
    t = (x - center) / half_width
    ivory = ("#8C829C", "#B3A7C1", "#CABED2", "#DDD3E2", "#EBE4ED",
             "#F3EEF5", "#FCF9FA") if not reverse else (
                 "#827993", "#A99DB8", "#BEB3CA", "#CEC3D8", "#DFD7E4",
                 "#E9E2EC", "#F3EEF6")
    ridge = t + .12 * math.sin((y - 13)*.79)
    if t > .92 or t < -.94:
        shade = 1
    elif ridge > .58:
        shade = 2
    elif ridge > .26 or ridge < -.71:
        shade = 3
    elif ridge > .07 or ridge < -.51:
        shade = 4
    elif ridge < -.11 and (y > 15 or ridge < -.25):
        shade = 6
    else:
        shade = 5
    # Shallow growth seams end on the shadow flank, leaving the ivory ridge clear.
    for seam in (14.75, 18.07, 22.00):
        if .29 < t < .93 and abs(y - (seam + .43*t)) < .092:
            shade = max(1, shade - 1)
    if y > 24.36 and -.70 < t < .70:
        shade = min(6, shade + 1)
    return ivory[shade]


def _paint_horn(atlas, run, reverse):
    part, (cx, cy, _), (width, height, _), angle, (u0, u1) = run
    tile = Image.new("RGBA", (u1-u0, 17))
    c = math.cos(math.radians(angle))
    s = math.sin(math.radians(angle))
    draw = ImageDraw.Draw(tile)
    for row in range(tile.height):
        for col in range(tile.width):
            dx = ((col + .5)/tile.width - .5) * width
            dy = (.5 - (row + .5)/tile.height) * height
            ink = _bone_ink(cx + c*dx - s*dy, cy + s*dx + c*dy, reverse)
            if part == "tip" and row < len(TIP_ROWS):
                # The last bright texel marks the physical silhouette at either end of the gap.
                first, last = TIP_ROWS[row]
                if not first <= col <= last:
                    continue
                if col == 3 and row < 5:
                    ink = "#EBE5EF" if reverse else "#FBF8FF"
            draw.point((col, row), fill=ink)
    atlas.paste(tile, (u0, 17 if reverse else 0))


def paint_crown(atlas):
    for run in HORN_RUNS:
        for reverse in (False, True):
            _paint_horn(atlas, run, reverse)

    def paint(rect, polygons, lines=()):
        x, y, right, bottom = rect
        tile = Image.new("RGBA", (right-x, bottom-y))
        pen = ImageDraw.Draw(tile)
        for ink, path in polygons:
            pen.polygon(path, fill=ink)
        for ink, path in lines:
            pen.line(path, fill=ink)
        atlas.paste(tile, (x, y))

    # One continuous painting registers the four physical folds. The large
    # planes of the ribbon meet at short, dark creases around the rolled center.
    paint(ROSE, (
        ("#ABA3B4", [(0,11),(2,7),(4,5),(5,2),(8,1),(12,2),(16,0),(19,0),(21,4),
                     (21,8),(23,11),(23,15),(20,18),(18,21),(15,23),(11,23),(8,20),(3,19),(0,16)]),
        ("#D6CDDD", [(1,11),(3,7),(5,5),(6,3),(8,2),(12,3),(16,1),(19,1),(20,4),
                     (20,8),(22,11),(22,15),(19,18),(17,21),(15,22),(11,22),(8,19),(4,18),(1,15)]),
        ("#F7F3F8", [(5,8),(6,3),(8,2),(12,3),(15,1),(19,1),(20,4),(20,8),(17,7),
                     (13,5),(10,5),(7,7)]),
        ("#E9E2EC", [(6,4),(8,2),(12,3),(15,1),(17,1),(14,3),(11,4),(8,3)]),
        ("#FBF8FA", [(12,4),(16,2),(18,2),(19,4),(17,3),(15,4)]),
        ("#EAE4EF", [(1,12),(3,8),(7,5),(11,5),(9,8),(8,12),(8,16),(10,18),
                     (5,17),(2,16),(1,14)]),
        ("#FBF8FA", [(2,12),(4,8),(8,6),(10,6),(7,10),(6,14),(7,16),(3,15)]),
        ("#F4F0F5", [(7,18),(11,18),(15,16),(17,12),(18,9),(18,15),(16,20),
                     (14,22),(11,22),(9,20)]),
        ("#E1D9E8", [(14,21),(16,18),(17,14),(17,11),(18,9),(18,14),(17,18),(15,21)]),
        ("#F6F1F7", [(14,5),(18,7),(21,10),(22,12),(22,15),(20,17),(18,18),
                     (19,14),(18,10),(16,8)]),
        ("#E0D8E6", [(17,7),(19,8),(22,11),(22,14),(20,11)]),
        ("#F8F4F8", [(9,8),(12,6),(15,7),(17,9),(17,12),(15,15),(12,16),
                     (10,15),(9,12),(10,10),(12,9),(15,10),(14,8),(12,7)]),
        ("#CDC4D5", [(9,10),(11,8),(14,9),(15,10),(13,10),(11,11),(10,13),(11,15),(10,14)]),
        ("#EEE8F1", [(11,11),(13,10),(15,11),(14,13),(12,14),(11,13)]),
    ), (("#A9A0B8", [(5,6),(7,5),(10,5),(13,5),(16,7)]),
        ("#B6ADBF", [(18,19),(17,21),(15,22),(11,22),(9,20)]),
        ("#A9A0B8", [(2,16),(5,17),(9,18),(12,17),(15,15),(17,12)]),
        ("#A9A0B8", [(18,18),(19,15),(19,12),(17,9),(15,8)]),
        ("#9F96A9", [(11,11),(13,10),(15,11),(13,13),(12,13)])))
    paint(ROSE_BACK, (
        ("#ACA3B7", [(0,0),(7,0),(7,7),(0,7)]),
        ("#D2C9DA", [(0,1),(2,0),(5,0),(4,3),(2,7),(0,5)]),
        ("#E2DAE7", [(1,2),(3,0),(4,0),(3,2),(1,5)]),
        ("#C4BBCE", [(2,7),(3,4),(6,1),(7,2),(6,5),(4,7)]),
    ))
    paint(SOCKET, (
        ("#8C93A4", [(0,0),(6,0),(6,11),(0,11)]),
        ("#B2B8CA", [(0,0),(4,0),(5,6),(3,11),(1,11),(2,6)]),
        ("#D2D6E2", [(1,0),(4,0),(4,5),(3,8),(2,11),(1,11),(2,5)]),
        ("#F0F0F4", [(1,0),(2,0),(3,4),(2,8),(2,5)]),
    ))
    paint(EYE, (
        ("#7C798C", [(0,2),(2,0),(5,0),(7,2),(7,5),(5,7),(2,7),(0,5)]),
        ("#B9C0D0", [(1,2),(2,1),(5,1),(6,2),(6,5),(5,6),(2,6),(1,5)]),
    ), (("#F3F3F7", [(0,4),(0,2),(2,0),(4,0)]),
        ("#E2E5EF", [(6,5),(5,6),(3,6)])))
    pen = ImageDraw.Draw(atlas)
    pen.rectangle((26,56,29,59), fill=(0,0,0,0))
    for dy, shade in enumerate(("#D4CAD9","#E9E2EC","#F5EFF6","#E9E2EC","#C6BCCF","#B0A6BC")):
        pen.line([(10,58+dy),(23,58+dy)], fill=shade)


def _horn_faces(face, run, sign):
    _, _, _, _, (u0, u1) = run
    front, back = (u0, 0, u1, 17), (u0, 17, u1, 34)
    left, right = (0, 1) if sign > 0 else (1, 0)
    size = u1 - u0
    near, far = .55/size, 1-.55/size
    west, east = (near, far) if sign > 0 else (far, near)
    return {"south": face(front, (left,0,right,1)), "north": face(back, (right,0,left,1)),
            "west": face(front, (west-.2/size,0,west+.2/size,1)),
            "east": face(front, (east-.2/size,0,east+.2/size,1)),
            "up": face(front, (left,.018,right,.054)),
            "down": face(front, (left,.946,right,.982))}


def make_crown(box, face):
    elements = [
        box("fork_stock", (8, 11.86, 8), (1.67, 1.18, 1.78), SOCKET),
        box("fork_ferrule", (8, 11.46, 8), (2.06, .31, 1.94), SILVER),
    ]
    for sign, side in ((-1, "left"), (1, "right")):
        elements.append(box(f"fork_{side}_socket", (8 + sign*.71, 12.54, 8.006),
                            (1.23, 2.26, 1.68), SOCKET, -sign*22.5))
        elements.append(box(f"fork_{side}_rolled_rim", (8 + sign*1.11, 13.43, 8.005),
                            (1.64, .32, 1.74), SILVER, -sign*45))
        for run in HORN_RUNS:
            part, (cx, cy, cz), size, tilt, _ = run
            elements.append(box(f"horn_{side}_{part}", (8 + sign*cx, cy, cz), size, IVORY_EDGE,
                                sign*tilt, **_horn_faces(face, run, sign)))

    # The swing axis passes through the lower half of the bore so the first
    # link can rotate freely underneath the short horizontal cuff arm.
    elements.extend([
        box("horn_cuff", (11.35, 21.22, 7.991), (1.43, .50, 1.43), SOCKET, 22.5,
            south=face(SILVER), north=face(SILVER)),
        box("horn_cuff_earring_arm", (10.68, 21.20, 8.29), (.65, .17, .25), SILVER),
        box("horn_cuff_fixed_eye", (10.2, 21.24, 8.30), (.46, .32, .07), SILVER,
            south=face(EYE), north=face(EYE)),
    ])

    # Each fold samples the same continuous spiral. Their different offsets
    # reveal a slight relief around the small recessed center in oblique views.
    cx, cy = 10.54, 16.19
    radius = 1.55
    petals = (
        ("upper", -.04, .82, 8.982, 2.32, 1.45, .16),
        ("right", .81, .04, 9.021, 1.48, 2.25, .18),
        ("lower", .06, -.79, 9.065, 2.30, 1.49, .19),
        ("left", -.83, -.01, 9.115, 1.44, 2.18, .20),
        ("rolled_heart", .04, .035, 9.314, 1.64, 1.64, .27),
    )
    elements.extend([
        box("rose_mount_pin", (10.98, 16.29, 8.36), (1.20, .64, .58), SILVER_DARK, 22.5),
        box("rose_satin_back", (cx, cy, 8.69), (1.99, 1.99, .62), IVORY_EDGE, 45,
            south=face(ROSE_BACK), north=face(ROSE_BACK, (1,0,0,1))),
    ])
    for name, dx, dy, z, width, height, depth in petals:
        u0, u1 = (.5+(dx+offset)/(2*radius) for offset in (-width/2, width/2))
        v0, v1 = (.5-(dy+offset)/(2*radius) for offset in (height/2, -height/2))
        window = (u0,v0,u1,v1)
        border = .02
        faces = {"south": face(ROSE, window), "north": face(ROSE, (u1,v0,u0,v1)),
                 "west": face(ROSE, (u0,v0,u0+border,v1)), "east": face(ROSE, (u1-border,v0,u1,v1)),
                 "up": face(ROSE, (u0,v0,u1,v0+border)), "down": face(ROSE, (u0,v1-border,u1,v1))}
        elements.append(box(f"rose_{name}_petal", (cx+dx, cy+dy, z), (width,height,depth),
                            IVORY_EDGE, **faces))
    # Five interleaved links draw a little U between the lower petals and fork.
    for i, (x, y, z, w, h, tilt) in enumerate((
            (9.56, 14.94, 8.75, .32, .46, -22.5), (9.65, 14.63, 8.73, .22, .40, 22.5),
            (9.90, 14.49, 8.75, .43, .29, 0), (10.17, 14.61, 8.73, .23, .40, -22.5),
            (10.29, 14.91, 8.75, .33, .44, -22.5))):
        elements.append(box(f"rose_chain_{i+1}", (x,y,z), (w,h,.13), SILVER,
                            tilt, south=face(EYE), north=face(EYE)))
    return elements
