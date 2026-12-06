"""Author the suspended Wreath Staff gem. Run with Python 3 + Pillow.

The editable model is in local item units (one unit = 1/16 block). The PNG
contains colour and internal reflections only; the mesh supplies the silhouette.
The generated Java tables are compiled into the mod and shared by all items.
"""
from __future__ import annotations

import argparse
from collections import Counter
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / "src/main/java/com/ironpatch/ironsspells/client/WreathStaffCrystalMesh.java"
TEXTURE = ROOT / "src/main/resources/assets/irons_spells_addenda/textures/item/wreath_staff_crystal.png"
PLACEMENT = (11.0, 19.6, 8.05)
TILT = 0.0
GEM_SCALE = 1.15
SIZE = 64
# One octagonal section for both shoulders. The broad face has constant depth
# so its two rims also read parallel in the resting first-person view.
SECTION = ((.97,.25), (.56,.72), (-.55,.72), (-.96,.30),
           (-.96,-.28), (-.53,-.72), (.54,-.72), (.97,-.27))
SHOULDER_HEIGHTS = (-.74, .68)
TIP_HALF_HEIGHT = 1.72668


def build_mesh():
    """Return shared xyz vertices and outward faces with matching UVs in pixels."""
    vertices = [(0, -TIP_HALF_HEIGHT, 0)]
    for height in SHOULDER_HEIGHTS:
        vertices.extend((x, height, z) for x, z in SECTION)
    vertices.append((0, TIP_HALF_HEIGHT, 0))
    vertices = [tuple(round(GEM_SCALE * coord, 6) for coord in point) for point in vertices]
    faces = []
    for i in range(8):
        j = (i+1) % 8
        u, v = (i % 4)*16, (i//4)*32
        x0,x1 = u+1.5,u+14.5
        mid = u+8
        # Shared UV edges on the two triangles forming each long facet.
        a,b,c,d = (x0,v+23.5),(x1,v+23.5),(x1,v+8.5),(x0,v+8.5)
        lo, nxt, hi, nh = 1+i, 1+j, 9+i, 9+j
        faces.extend([
            ((0,lo,nxt), ((mid,v+30.5),a,b)),
            ((lo,hi,nh), (a,d,c)),
            ((lo,nh,nxt), (a,c,b)),
            ((hi,17,nh), (d,(mid,v+1.5),c)),
        ])
    return vertices, faces


def mix(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def draw_texture():
    # Different facets carry different hues even in full-bright light.
    # Fixed pixel clusters follow the long axis; no transparent cutouts or glow cards.
    tones = ["#8d83c1","#a59cdd","#9db4d7","#8297c4",
             "#a196ce","#b1a3d7","#9784bd","#837aaf"]
    tex = Image.new("RGB",(SIZE,SIZE))
    for i,hexcolor in enumerate(tones):
        base = tuple(bytes.fromhex(hexcolor[1:]))
        crown = mix(base,(225,239,246), .40 if i%4!=3 else .22)
        pavilion = mix(base,(108,75,150),.38)
        inner = mix(base,(193,168,223),.49)
        flash = mix(base,(217,241,240),.66)
        tile = Image.new("RGB",(16,32),base)
        p = ImageDraw.Draw(tile)
        p.rectangle((0,0,15,7),fill=crown)
        p.rectangle((0,24,15,31),fill=pavilion)
        # Refractions run obliquely and break at the girdle, never outlining a card.
        if i in (0,2,4,5,7):
            k = (i*3)%5
            p.polygon([(2,20-k),(4,14-k),(8,10),(6,15),(6,17),(4,20)],
                      fill=mix(base,(188,220,232),.36))
            p.polygon([(4,23),(7,19),(11,17),(10,21),(8,23)],fill=inner)
        if i in (1,3,6):
            p.polygon([(4,16),(6,13),(11,9),(12,9),(9,13),(7,15)],fill=flash)
            p.line([(7,15),(6,17),(6,18)],fill=mix(base,flash,.55))
        if i in (1,2,5):
            p.line([(2,19),(2,14),(3,11),(3,9)],fill=flash)
            p.line([(6,3),(7,3),(9,5)],fill=mix(crown,(241,244,247),.60))
        p.polygon([(2,25),(7,25),(9,26),(8,29)],fill=mix(pavilion,inner,.48))
        tex.paste(tile,((i%4)*16,(i//4)*32))
    return tex


def subtract(a,b):
    return tuple(x-y for x,y in zip(a,b))


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def checked_mesh():
    vertices, faces = build_mesh()
    lower, upper = vertices[1:9], vertices[9:17]
    for ring in (lower, upper):
        assert len({point[1] for point in ring}) == 1, "pyramid base is not level"
    assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(lower, upper)), "staggered rims"
    directed, volume, normals = Counter(),0.,[]
    for indices,uv in faces:
        a,b,c = (vertices[i] for i in indices)
        n = cross(subtract(b,a),subtract(c,a))
        length = math.sqrt(dot(n,n))
        assert length > 1e-6 and dot(n,a)>0, ("zero area or inward winding",indices)
        volume += dot(n,a)/6
        normals.append(tuple(x/length for x in n))
        for i,j in zip(indices,indices[1:]+indices[:1]):
            directed[i,j] += 1
        assert all(.5 <= v <= SIZE-.5 for pt in uv for v in pt)
    assert all(count == 1 and directed[b,a] == 1 for (a,b),count in directed.items())
    assert len({i for f,uv in faces for i in f}) == len(vertices)
    assert len(vertices)-len(directed)//2+len(faces) == 2
    assert volume > 3
    return vertices,faces,normals,volume


def java_source(vertices,faces,normals):
    def row(values,floats):
        return "        {" + ", ".join(f"{v:.6f}F" if floats else str(v) for v in values) + "},"
    entries = [
        ("float[][]","POINTS",vertices,True),
        ("int[][]","FACES",[ids for ids,_ in faces],False),
        ("float[][]","NORMALS",normals,True),
        ("float[][]","UV",[[v/SIZE for pair in uv for v in pair] for _,uv in faces],True),
    ]
    out = ["package com.ironpatch.ironsspells.client;", "",
           "// Generated by tools/generate_wreath_staff_crystal.py; edit the generator to change the cut.",
           "final class WreathStaffCrystalMesh {", "    private WreathStaffCrystalMesh() {}", ""]
    for typ,name,rows,floats in entries:
        out += [f"    static final {typ} {name} = {{",*(row(r,floats) for r in rows),"    };",""]
    return "\n".join(out+["}",""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="compare checked-in runtime outputs without writing")
    args = parser.parse_args()
    vertices,faces,normals,volume = checked_mesh()
    source, tex = java_source(vertices,faces,normals), draw_texture()
    if args.check:
        if JAVA.read_text(encoding="utf-8") != source:
            raise SystemExit("Crystal Java mesh is out of date.")
        with Image.open(TEXTURE) as actual:
            if actual.mode != tex.mode or actual.size != tex.size:
                raise SystemExit("Crystal texture is out of date.")
            if actual.tobytes() != tex.tobytes():
                difference = ImageChops.difference(actual.convert("RGB"), tex.convert("RGB"))
                changed = sum(1 for pixel in difference.getdata() if max(pixel) > 0)
                if changed > 24:
                    raise SystemExit(f"Crystal texture is out of date ({changed} pixels differ).")
                print(f"Crystal texture matches within Pillow rasterizer tolerance ({changed} pixels differ).")
    else:
        JAVA.write_text(source,encoding="utf-8")
        tex.save(TEXTURE)
    print(f"Crystal: {len(vertices)} vertices, {len(faces)} outward triangles, closed volume {volume:.3f}.")


if __name__ == "__main__":
    main()
