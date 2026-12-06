#!/usr/bin/env python3
"""Generate the static 1.21.1 wreath staff body and its atlas.

Use Pillow 12.3.0 to reproduce the published sprite edges pixel for pixel.

Run from any directory: python tools/generate_wreath_staff_gpt_model.py
The two output paths below are the only files written by this generator.
"""
from __future__ import annotations

from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
import random

from PIL import Image, ImageDraw


ASSETS = Path(__file__).resolve().parents[1] / "src/main/resources/assets/irons_spells_addenda"
MODEL = ASSETS / "models/item/wreath_staff_body.json"
TEXTURE = ASSETS / "textures/item/wreath_staff_body.png"
TEXTURE_ID = "irons_spells_addenda:item/wreath_staff_body"
ANGLES = (-45, -22.5, 0, 22.5, 45)
FACE_AXES = (("west", "east"), ("down", "up"), ("north", "south"))
CENTER = (11.0, 19.4)
RADIUS = 5.25
ARC_START, ARC_SWEEP = 258.75, 292.5
# The main shoot changes direction at natural knuckles. Width tapers separately.
SHAFT = (
    (5.62, -15.40, 8.15), (5.62, -13.85, 8.17), (6.66, -11.34, 8.20),
    (6.66, -6.65, 8.25), (7.80, -3.90, 8.20), (7.80, 1.38, 8.12),
    (8.77, 3.72, 8.03), (8.77, 8.00, 8.08), (9.59, 9.98, 8.20),
    (9.59, 11.64, 8.22), (10.39, 13.57, 8.14), (11.82, 14.16, 8.07),
)


def rounded(values):
    return [round(v, 5) for v in values]


def rotate(point, axis, degrees):
    """Right-handed rotation around a local origin, as used by FaceBakery."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    x, y, z = point
    if axis == "x":
        return x, c*y - s*z, s*y + c*z
    if axis == "y":
        return c*x + s*z, y, -s*x + c*z
    return c*x - s*y, s*x + c*y, z


def box(name, center, size, faces, axis="z", angle=0):
    e = {"name": name, "from": rounded(c-d/2 for c,d in zip(center,size)),
         "to": rounded(c+d/2 for c,d in zip(center,size)), "faces": faces}
    if angle:
        assert angle in ANGLES
        e["rotation"] = {"axis": axis, "angle": angle, "origin": rounded(center)}
    return e


def face(rect, turns=0):
    f = {"uv": rounded(v / 8 for v in rect), "texture": "#0"}
    if turns:
        f["rotation"] = turns
    return f


def tile(key, inset=.5):
    x, y, u, v = ATLAS_RECTS[key]
    return x+inset, y+inset, u-inset, v-inset


def line_angle(a, b):
    theta = math.degrees(math.atan2(b, a))
    return (theta + 90) % 180 - 90 if abs(theta) != 90 else 90


def snap_line(du, dv):
    theta = line_angle(du, dv)
    vertical = abs(theta) > 45
    offset = theta - 90 if vertical else theta
    if offset <= -90:
        offset += 180
    return vertical, min(ANGLES, key=lambda a: abs(a-offset))


def segment(name, start, end, width, depth, material, along_uv=None):
    """One continuous length of wood or vine, with both shared endpoints inside.

    Choose XY or YZ according to the vine's travel. In the selected plane the
    undirected angle is normalized before snapping, including descending chords.
    Account for the small off-axis remainder so consecutive boxes really touch.
    """
    dx, dy, dz = (b-a for a,b in zip(start,end))
    center = tuple((a+b)/2 for a,b in zip(start,end))
    in_yz = abs(dz) > abs(dx) and abs(dz) > .14
    if in_yz:
        vertical, angle = snap_line(dy, dz)
        axis, long_axis = "x", (2 if vertical else 1)
    else:
        vertical, angle = snap_line(dx, dy)
        axis, long_axis = "z", (1 if vertical else 0)
    residual = rotate((dx, dy, dz), axis, -angle)
    # Overlap only at the joint. Long faces carry the grain, caps the growth rings.
    size = [abs(v) + (depth if i == 2 else width) for i,v in enumerate(residual)]
    size[long_axis] = abs(residual[long_axis]) + min(.17, width * .31)
    sides = along_uv if along_uv is not None else tile(material)
    faces = {}
    for i, pair in enumerate(FACE_AXES):
        for direction in pair:
            if i == long_axis:
                faces[direction] = face(tile("end" if material in ("shaft","ring") else material))
            else:
                # In vanilla's face frame, V follows Y on vertical faces and Z on top/bottom.
                v_axis = 2 if i == 1 else 1
                faces[direction] = face(sides, 0 if long_axis == v_axis else 90)
    return box(name, center, size, faces, axis, angle)


def corners(e):
    rot = e.get("rotation")
    for p in product(*zip(e["from"], e["to"])):
        if rot:
            origin = rot["origin"]
            local = rotate([v-o for v,o in zip(p,origin)], rot["axis"], rot["angle"])
            p = tuple(v+o for v,o in zip(local,origin))
        yield p


def bounds(elements):
    axes = list(zip(*(p for e in elements for p in corners(e))))
    return tuple(map(min,axes)), tuple(map(max,axes))


def depth_range(e, x, y):
    """Intersect a front-view ray with the actual rotated cuboid."""
    r = e.get("rotation", {"axis":"z", "angle":0, "origin":(0,0,0)})
    o = r["origin"]
    p = rotate((x-o[0], y-o[1], -o[2]), r["axis"], -r["angle"])
    v = rotate((0,0,1), r["axis"], -r["angle"])
    near, far = -math.inf, math.inf
    for a,b,base,speed,offset in zip(e["from"],e["to"],p,v,o):
        base += offset
        if abs(speed) < 1e-9:
            if not a-1e-6 <= base <= b+1e-6:
                return None
        else:
            t0, t1 = (a-base)/speed, (b-base)/speed
            near, far = max(near,min(t0,t1)), min(far,max(t0,t1))
    return (near,far) if near <= far else None


def stem_at(y):
    for a,b in zip(SHAFT,SHAFT[1:]):
        if a[1] <= y <= b[1]:
            t = (y-a[1]) / (b[1]-a[1])
            return tuple(i+(j-i)*t for i,j in zip(a,b))
    raise ValueError(f"Outside shaft: {y}")


def stem_width(y):
    t = (y-SHAFT[0][1]) / (SHAFT[-1][1]-SHAFT[0][1])
    return 1.64 - .60*t


def wreath(theta, radial=0):
    a = math.radians(theta)
    r = RADIUS + radial
    return CENTER[0]+r*math.cos(a), CENTER[1]+r*math.sin(a), 8.09+.24*math.sin(a-.55)


def add_wood(elements):
    dist = [0.]
    for a,b in zip(SHAFT,SHAFT[1:]):
        dist.append(dist[-1] + math.dist(a,b))
    for i,(a,b) in enumerate(zip(SHAFT,SHAFT[1:])):
        # Unwrap by arc length. The top of one row continues exactly into the next.
        uv = (.5, 127.5-127*dist[i+1]/dist[-1], 15.5, 127.5-127*dist[i]/dist[-1])
        w = stem_width((a[1]+b[1])/2)
        elements.append(segment(f"wood_haft_{i:02}",a,b,w,w*.85,"shaft",uv))
    # The rising fork meets the lower-right arc, leaving a sliver of light at the throat.
    fork = [stem_at(9.55), (10.13,11.09,7.99), (11.58,12.54,7.97),
            (13.34,13.27,8.01), wreath(304)]
    for i,(a,b) in enumerate(zip(fork,fork[1:])):
        elements.append(segment(f"wood_crook_{i:02}",a,b,.57-.038*i,.50,"ring"))
    for i in range(13):
        a, b = ARC_START+i*22.5, ARC_START+(i+1)*22.5
        w = .95 - .16*i/12 - .38*(i/12)**5
        if i == 0:
            # Grow the foot of the arc from inside the crook. Its old full-width
            # flat cut would stick out of the left edge of the ascending shoot.
            start = (10.38,13.65,8.13)
        else:
            start = wreath(a)
        elements.append(segment(f"wood_wreath_{i:02}",start,wreath(b),w,w*.91,"ring"))


def add_vines(elements):
    # Square-section helix: slide around the corners as well as across front/back.
    # 2 3/8 turns, sampled on the face / corner transitions of the woody core.
    points = []
    for i in range(39):
        t = i/38
        y = -14.94 + 27.98*t
        x, _, z = stem_at(y)
        angle = math.pi*(4.75*t-.44)
        cs, sn = math.cos(angle), math.sin(angle)
        radius = (.5*stem_width(y)+.045)/max(abs(cs),abs(sn))
        points.append((x+radius*cs, y, z+.86*radius*sn))
    for i,(a,b) in enumerate(zip(points,points[1:])):
        w = .23+.075*math.sin(math.pi*(i+.5)/38)
        elements.append(segment(f"vine_haft_{i:02}",a,b,w,.24,"vine"))
    # A second, slender living shoot braids the wreath; its relief alternates sides.
    points = []
    for i in range(27):
        t = i/26
        twist = math.tau*(2.15*t+.11)
        cs,sn = math.cos(twist), math.sin(twist)
        rim = (.48-.08*t-.18*t**5) / max(abs(cs),abs(sn))
        x,y,z = wreath(ARC_START+ARC_SWEEP*t, rim*cs)
        points.append((x,y,z+.94*rim*sn))
    for i,(a,b) in enumerate(zip(points,points[1:])):
        w = .31-.11*(i/25)**2
        elements.append(segment(f"vine_wreath_{i:02}",a,b,w,w,"vine"))
    # Three tapering tendrils break the ring silhouette at its end, crown and flank.
    sprays = [
        [wreath(551.25), (5.59,18.12,8.12), (5.00,17.89,8.14), (4.53,17.89,8.15)],
        [wreath(451), (10.66,24.99,8.18), (10.03,25.25,8.20), (9.66,25.62,8.23)],
        [wreath(383), (16.12,21.92,8.10), (16.51,22.31,8.12), (17.04,22.53,8.16)],
    ]
    for j, path in enumerate(sprays):
        for i,(a,b) in enumerate(zip(path,path[1:])):
            elements.append(segment(f"vine_tip_{j}_{i}",a,b,.25-.066*i,.20-.040*i,"vine"))
    # The last bud grows on the taper, where the inner lip is too narrow
    # to reach radius 4.73. A short shoot carries its peduncle off the wood.
    elements.append(segment("vine_bud_spur", wreath(146.25,-.12), wreath(146.25,-.52),
                            .16,.16,"twig"))
    elements.append(segment("vine_flower_spur", wreath(484,.12), wreath(484,.75),
                            .16,.15,"vine"))


def plane(name, center, size, key, angle, reverse=False, axis="z"):
    u,v,r,b = tile(key, .12)
    if reverse:
        v,b = b,v
    # North's face coordinate runs towards -X. Mirror U so cutouts coincide in 3D.
    faces = {"south": face((u,v,r,b)), "north": face((r,v,u,b))}
    return box(name, center, (*size,.02), faces, axis, angle)


def add_foliage(elements):
    hosts = list(elements)
    host_bounds = [bounds([h]) for h in hosts]

    def graft(name, xy, size, key, angle=0, side=1, reverse=False, axis="z"):
        """Give every spray a real stalk into the nearest face. The painted root
        meets the stalk. Keep the whole visible plane clear of the local relief.
        """
        w,h = size
        role = name.split("_")[0]
        # Leaf artwork roots at pixel 7/8 of 16, buds at 7.5/16 at the upper edge.
        root_u = (-.032 if key == "leaf_sage" else .032) if role == "leaf" else 0
        root_v = {"flower":0, "leaf":-.465, "bud":.465}[role] * (-1 if reverse else 1)
        off = rotate((w*root_u,h*root_v,0),axis,angle)
        center = (xy[0]-off[0], xy[1]-off[1], -off[2])
        test = plane(name,center,size,key,angle,reverse,axis)
        lo,hi = bounds([test])
        hits = [depth_range(h,*xy) for h in hosts]
        hits = [hit for hit in hits if hit]
        assert hits, f"{name}: root misses a supporting branch"
        near = max(b for a,b in hits) if side == 1 else min(a for a,b in hits)
        local = [(l[2],u[2]) for l,u in host_bounds if l[0] <= hi[0] and u[0] >= lo[0]
                 and l[1] <= hi[1] and u[1] >= lo[1]]
        surface = max(b for a,b in local) if side == 1 else min(a for a,b in local)
        root_z = surface + .19-lo[2] if side == 1 else surface - .19-hi[2]
        center = (center[0],center[1],center[2]+root_z)
        ornament = plane(name,center,size,key,angle,reverse,axis)
        # Stop at the back of the sprite; a cut stem must not show through a petal.
        z0,z1 = near-.075*side, root_z-.009*side
        diameter = {"flower":.18, "leaf":.095, "bud":.115}[role]
        faces = {f: face(tile("vine")) for pair in FACE_AXES for f in pair}
        elements.append(box("vine_stalk_"+name,(*xy,(z0+z1)/2),
                            (diameter,diameter,abs(z1-z0)),faces))
        elements.append(ornament)

    # Flower groupings leave the open end and the crystal's silhouette legible.
    flowers = [(285, .10, 2.46, "rose", -22.5), (323, .27, 1.48, "dusk", 22.5),
               (361, .22, 1.91, "rose", 0), (413, .21, 2.23, "lilac", -22.5),
               (467, .13, 2.30, "rose", 22.5), (510, .13, 1.56, "dusk", -45)]
    for i,(a,r,s,k,angle) in enumerate(flowers):
        graft(f"flower_wreath_{i}",wreath(a,r)[:2],(s,s),"flower_"+k,angle,
              axis="y" if i == 1 else "z")
    # The smaller companion to the crown bloom faces out over the back rim.
    graft("flower_wreath_6",wreath(484,.75)[:2],(1.52,1.52),
          "flower_lilac",22.5,side=-1,axis="y")
    for i,(y,xoff,s,k) in enumerate([(-6.4,-.53,1.91,"lilac"),(6.05,.39,1.72,"dusk")]):
        x,_,_ = stem_at(y)
        graft(f"flower_haft_{i}",(x+xoff,y),(s,s),"flower_"+k,-22.5+45*i)

    leaves = [(271,.23,1.46,-45,True), (298,.27,1.78,-45,True),
              (334,.18,1.37,45,True), (353,.24,1.57,45,True),
              (386,.10,1.70,-45,False), (408,.22,1.46,22.5,False),
              (437,.17,1.82,-22.5,False), (474,.24,1.60,45,False),
              (492,.19,1.74,45,False), (527,.14,1.45,45,True)]
    for i,(a,r,h,angle,rev) in enumerate(leaves):
        key = "leaf_sage" if i%3 else "leaf_olive"
        graft(f"leaf_wreath_{i:02}",wreath(a,r)[:2],(h*.70,h),key,angle,
              side=-1 if i in (1,5,8) else 1,reverse=rev)
    for i,(y,dx,angle,h) in enumerate([(-10.6,-.52,45,1.44),(-6.0,.50,-45,1.52),
              (-1.9,-.59,45,1.15),(4.7,.42,-45,1.43),(7.4,-.49,45,1.72),
              (10.5,.43,-45,1.33)]):
        x,_,_ = stem_at(y)
        graft(f"leaf_haft_{i:02}",(x+dx,y),(h*.72,h),
              "leaf_olive" if i%2 else "leaf_sage",angle,side=-1 if i in (1,5) else 1)

    # Inner roots sit on the wood within radius 4.75. Each bud is a single
    # drooping sprite with its own painted peduncle and a three-dimensional graft.
    for i,(a,h,angle) in enumerate([(22.5,2.10,-45), (78.75,2.48,-22.5), (146.25,2.21,22.5)]):
        xy = wreath(a,-.52)[:2]
        graft(f"bud_inner_{i}",xy,(h*.60,h),"bud_mauve" if i==1 else "bud_blue",angle)


def build_model():
    elements = []
    add_wood(elements)
    add_vines(elements)
    add_foliage(elements)
    return {"texture_size":[128,128], "gui_light":"front",
            "textures":{"0":TEXTURE_ID,"particle":TEXTURE_ID}, "elements":elements}


# Atlas rectangles in pixels, in Pillow's (left, top, right, bottom) convention.
ATLAS_RECTS = {
    "shaft": (0, 0, 16, 128),
    "ring": (16, 0, 32, 16),
    "vine": (32, 0, 48, 16),
    "twig": (48, 0, 64, 16),
    "end": (64, 0, 80, 16),
    "flower_rose": (16, 24, 36, 44),
    "flower_lilac": (40, 24, 60, 44),
    "flower_dusk": (64, 24, 84, 44),
    "leaf_sage": (16, 48, 32, 68),
    "leaf_olive": (40, 48, 56, 68),
    "bud_blue": (16, 72, 32, 96),
    "bud_mauve": (40, 72, 56, 96),
}


def paint_bark(height, tones, rng):
    """Build ribbons of long grain. Taper each split into its neighbour."""
    image = Image.new("RGBA", (16, height), tones[2])
    brush = ImageDraw.Draw(image)
    for ridge in range(-2, 6):
        phase = rng.uniform(-2.0, 2.0)
        centers = [round(4.6 * ridge + 1.65 * math.sin(y / 13 + phase)
                         + .9 * math.sin(y / 5.1 + ridge / 2))
                   for y in range(height)]
        for y, center in enumerate(centers):
            brush.line((center - 1, y, center, y), fill=tones[1])
            brush.point((center + 1, y), fill=tones[3])
            if math.sin(y / 7 + phase) > .15:
                brush.point((center + 2, y), fill=tones[4])
        for y in range(rng.randrange(2, 9), height - 4, rng.randrange(13, 21)):
            for step in range(min(rng.randrange(4, 11), height - y)):
                brush.point((centers[y + step] - min(2, step // 3), y + step),
                            fill=tones[0])
    return image


def paint_shaft(rng):
    tones = ("#4c3e35", "#65513f", "#80664e", "#997d5e", "#af9271")
    image = paint_bark(128, tones, rng)
    d = ImageDraw.Draw(image)
    for x, y in ((10, 22), (4, 60), (11, 97)):
        d.polygon([(x, y-8), (x-2, y-3), (x-3, y+2), (x-1, y+5),
                   (x, y+9), (x+1, y+5), (x+2, y+2), (x+1, y-3)],
                  fill=tones[3])
        d.line([(x-1, y-6), (x-3, y), (x-2, y+3), (x, y+6)],
               fill=tones[0])
        d.line([(x, y-3), (x-1, y), (x, y+2), (x+1, y)], fill=tones[1])
        d.point((x-2, y+1), fill=tones[4])
    # Lichen follows the shaded furrows in a handful of connected patches.
    for x, y in ((1, 15), (11, 38), (6, 72), (1, 109), (10, 118)):
        d.polygon([(x, y), (x+1, y-3), (x+3, y-5), (x+2, y-1),
                   (x+2, y+1), (x, y+4)], fill="#64613e")
        d.line([(x, y+1), (x+1, y-1), (x+1, y-2)], fill="#808050")
        d.point((x+2, y-4), fill="#9a9460")
    return image


def paint_endgrain():
    image = Image.new("RGBA", (16, 16), "#605042")
    d = ImageDraw.Draw(image)
    for bounds, color in (((1, 0, 16, 14), "#9d8264"),
                          ((2, 1, 14, 13), "#735e49"),
                          ((3, 2, 14, 12), "#ac916e"),
                          ((4, 3, 13, 11), "#87735b"),
                          ((6, 4, 12, 10), "#a18a6b"),
                          ((7, 5, 10, 8), "#715d4a")):
        d.ellipse(bounds, fill=color)
    d.line([(1, 14), (4, 11), (4, 10), (6, 9)], fill="#594b3f")
    return image


def paint_flower(tones, tilt):
    # Each petal has a pointed rim, a lit fold, and a shadowed throat.
    image = Image.new("RGBA", (20, 20))
    d = ImageDraw.Draw(image)
    for i, (length, width) in enumerate(((8.6, 2.7), (8.5, 2.8), (8.2, 2.8),
                                          (9.2, 3.0), (8.3, 2.8))):
        theta = math.radians(-103 + 72*i + tilt)
        ux, uy = math.cos(theta), math.sin(theta)

        def coords(points):
            return [(round(9.5 + length*t*ux - width*s*uy),
                     round(9.5 + length*t*uy + width*s*ux)) for t, s in points]

        d.polygon(coords([(.04, 0), (.38, -.66), (.62, -1), (.86, -.78),
                          (1, -.36), (.95, .32), (.70, .89), (.48, .84),
                          (.24, .50)]), fill=tones[0])
        d.polygon(coords([(.17, 0), (.46, -.60), (.65, -.79), (.88, -.58),
                          (.92, -.30), (.79, .36), (.58, .68), (.41, .51)]),
                  fill=tones[2])
        d.polygon(coords([(.40, -.22), (.56, -.60), (.73, -.66),
                          (.89, -.40), (.63, -.14)]), fill=tones[3])
        d.polygon(coords([(.11, 0), (.48, .04), (.69, .28), (.44, .40)]),
                  fill=tones[1])
    d.polygon([(8, 8), (10, 7), (12, 9), (11, 11), (9, 12), (7, 10)],
              fill="#50677a")
    d.polygon([(8, 9), (10, 8), (11, 9), (10, 11), (8, 10)], fill="#81cfda")
    d.line([(9, 9), (10, 9)], fill="#b1edf1")
    return image


def paint_leaf(sage):
    tones = (("#41585a", "#5e7e7c", "#88a5a2", "#a8c2c1") if sage else
             ("#454f47", "#647767", "#879783", "#a2ad96"))
    image = Image.new("RGBA", (16, 20))
    d = ImageDraw.Draw(image)
    d.polygon([(13, 0), (12, 4), (13, 7), (11, 11), (8, 14), (6, 16),
               (4, 14), (3, 10), (4, 7), (8, 4)], fill=tones[0])
    d.polygon([(11, 3), (10, 7), (9, 10), (6, 14), (4, 11), (5, 8),
               (7, 6)], fill=tones[2])
    d.polygon([(11, 5), (12, 7), (10, 11), (7, 14), (8, 10)],
              fill=tones[1])
    d.line([(7, 19), (6, 17), (6, 14), (8, 10), (9, 8), (10, 5)],
           fill=tones[2])
    d.line([(6, 14), (7, 12), (8, 11), (9, 9)], fill=tones[3])
    d.line([(7, 12), (5, 9)], fill=tones[1])
    d.point((9, 9), fill=tones[3])
    if not sage:
        image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return image


def paint_bud(mauve):
    tones = (("#625c79", "#8c7da7", "#b6a8d2", "#c1c5e4", "#d9dfef") if mauve else
             ("#4d657d", "#7189a7", "#91b7cb", "#a9d2de", "#c6e4e6"))
    image = Image.new("RGBA", (16, 24))
    d = ImageDraw.Draw(image)
    # The stem actually enters the branch at the top edge of the UV island.
    d.line([(7, 0), (7, 3), (6, 6), (6, 10)], fill="#455e57", width=2)
    d.line([(8, 0), (8, 3), (7, 6), (7, 8)], fill="#90a49a")
    d.polygon([(6, 8), (9, 9), (12, 12), (12, 16), (10, 19), (8, 22),
               (6, 20), (3, 18), (2, 14), (3, 11)], fill=tones[0])
    d.polygon([(6, 10), (8, 10), (11, 13), (11, 16), (8, 20), (5, 18),
               (3, 14)], fill=tones[1])
    d.polygon([(6, 11), (8, 12), (9, 15), (8, 20), (6, 18), (4, 15)],
              fill=tones[2])
    d.polygon([(7, 12), (8, 14), (8, 18), (7, 19), (5, 16)], fill=tones[3])
    d.line([(6, 15), (7, 17)], fill=tones[4])
    d.polygon([(6, 8), (8, 8), (10, 9), (12, 8), (14, 6), (13, 10),
               (10, 12), (9, 15), (7, 12), (5, 11), (4, 13), (2, 12),
               (0, 8), (3, 10)], fill="#49665e")
    d.line([(2, 9), (4, 11), (6, 9), (8, 9), (9, 11)], fill="#819d94")
    d.line([(10, 11), (12, 10), (13, 8)], fill="#95b0a8")
    return image


def draw_atlas():
    rng = random.Random(310714)
    tiles = {
        "shaft": paint_shaft(rng),
        "ring": paint_bark(16, ("#4b403a", "#605348", "#796a59",
                                "#8e7d67", "#a49278"), rng),
        "vine": paint_bark(16, ("#354843", "#455e56", "#5b756b",
                                "#768c80", "#94a99b"), rng),
        "twig": paint_bark(16, ("#414d45", "#566359", "#70796a",
                                "#869183", "#9da797"), rng),
        "end": paint_endgrain(),
        "flower_rose": paint_flower(("#806887", "#a884b2", "#c7a6d5", "#dec3e6"), -6),
        "flower_lilac": paint_flower(("#726888", "#998ab6", "#b7aade", "#d5c7ee"), 8),
        "flower_dusk": paint_flower(("#746681", "#9581a6", "#b49ecc", "#cdb5df"), 2),
        "leaf_sage": paint_leaf(True), "leaf_olive": paint_leaf(False),
        "bud_blue": paint_bud(False), "bud_mauve": paint_bud(True),
    }
    atlas = Image.new("RGBA", (128, 128))
    for key, tile in tiles.items():
        atlas.paste(tile, ATLAS_RECTS[key])
    return atlas


def validate(model, atlas):
    elements = model["elements"]
    assert atlas.mode == "RGBA" and atlas.size == (128, 128)
    assert len({e["name"] for e in elements}) == len(elements) <= 200
    assert set(model) == {"texture_size", "gui_light", "textures", "elements"}
    all_faces = set(sum(FACE_AXES, ()))
    for e in elements:
        name = e["name"]
        assert all(-16 <= v <= 32 for v in e["from"]+e["to"]), name
        assert all(b >= a for a,b in zip(e["from"],e["to"])), name
        assert any(b > a for a,b in zip(e["from"],e["to"])), name
        rot = e.get("rotation", {"axis":"z","angle":0})
        assert rot["axis"] in ("x","y","z") and rot["angle"] in ANGLES, name
        sprite = name.startswith(("flower_", "leaf_", "bud_"))
        assert set(e["faces"]) == ({"north", "south"} if sprite else all_faces), name
        for f in e["faces"].values():
            assert f["texture"] == "#0" and "cullface" not in f, name
            u,v,r,b = f["uv"]
            assert all(0 <= c <= 16 for c in (u,v,r,b)) and u != r and v != b, name
            role = name.split("_")[0]
            if sprite:
                assert any(key.startswith(role+"_") and x <= min(u,r)*8 <= max(u,r)*8 <= xx
                           and y <= min(v,b)*8 <= max(v,b)*8 <= yy
                           for key,(x,y,xx,yy) in ATLAS_RECTS.items()), name
    lo, hi = bounds(elements)
    assert 38 <= hi[1]-lo[1] <= 44, (lo,hi)
    alpha = atlas.getchannel("A")
    assert set(alpha.getdata()) == {0,255}
    for key, rect in ATLAS_RECTS.items():
        extrema = alpha.crop(rect).getextrema()
        assert extrema == ((0,255) if "_" in key else (255,255)), key
        alpha.paste(0, rect)
    assert alpha.getbbox() is None, "opaque pixels outside all assigned UV islands"
    return lo, hi


def main():
    model, atlas = build_model(), draw_atlas()
    lo, hi = validate(model, atlas)
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    TEXTURE.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_text(json.dumps(model, indent=2)+"\n", encoding="utf-8")
    atlas.save(TEXTURE)
    categories = Counter(e["name"].split("_")[0] for e in model["elements"])
    print(f"{len(model['elements'])} elements {dict(categories)}")
    print(f"Rotated bounds: {rounded(lo)} .. {rounded(hi)}; height {hi[1]-lo[1]:.2f}")
    print(f"Atlas: {atlas.width} x {atlas.height} {atlas.mode}")


if __name__ == "__main__":
    main()
