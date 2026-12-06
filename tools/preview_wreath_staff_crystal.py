#!/usr/bin/env python3
"""Render the wreath staff's baked JSON body and its actual crystal facets.

Offline orthographic QA, with back-face culling, depth testing, nearest texture
sampling and alpha cutout. Requires Python 3 and Pillow; does not launch Minecraft.
Run from any directory: python tools/preview_wreath_staff_crystal.py
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
import os
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
OUT = ROOT / "docs/preview/wreath_staff_crystal_3d.png"


def add(a, b):
    return tuple(i + j for i, j in zip(a, b))


def sub(a, b):
    return tuple(i - j for i, j in zip(a, b))


def dot(a, b):
    return sum(i*j for i, j in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    length = math.sqrt(dot(a, a))
    return tuple(i / length for i in a)


def rotate(p, axis, degrees):
    if not degrees:
        return p
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    result = list(p)
    result[i], result[j] = p[i]*c-p[j]*s, p[i]*s+p[j]*c
    return tuple(result)


@dataclass
class Face:
    verts: tuple
    uv: tuple
    texture: Image.Image
    crystal: bool


# Vanilla FaceInfo vertex order TL, BL, BR, TR for outward counter-clockwise winding.
FACE_VERTS = {
    "down": (1, 0, 4, 5), "up": (2, 3, 7, 6),
    "north": (6, 4, 0, 2), "south": (3, 1, 5, 7),
    "west": (2, 0, 1, 3), "east": (7, 5, 4, 6),
}


def body_faces(model, materials):
    faces = []
    for elem in model["elements"]:
        lo, hi = elem["from"], elem["to"]
        verts = [tuple((hi if index & bit else lo)[i] for i, bit in enumerate((4,2,1)))
                 for index in range(8)]
        rotation = elem.get("rotation")
        if rotation:
            if rotation.get("rescale"):
                raise ValueError("This staff's body does not use rotation.rescale")
            axis, angle, origin = (rotation[k] for k in ("axis", "angle", "origin"))
            verts = [add(rotate(sub(p, origin), axis, angle), origin) for p in verts]
        for direction, face in elem["faces"].items():
            tex = materials[face["texture"]]
            u0, v0, u1, v1 = face["uv"]
            uv = [(u*tex.width/16, v*tex.height/16) for u,v in
                  ((u0,v0),(u0,v1),(u1,v1),(u1,v0))]
            r = face.get("rotation",0)//90
            faces.append(Face(tuple(verts[i] for i in FACE_VERTS[direction]),
                              tuple(uv[r:]+uv[:r]), tex, False))
    return faces


def display_point(p, display):
    p = tuple((v-8)*s for v,s in zip(p,display.get("scale",(1,1,1))))
    for axis, angle in zip("zyx", reversed(display.get("rotation",(0,0,0)))):
        p = rotate(p,axis,angle)
    return add(p,display.get("translation",(0,0,0)))


def yaw_eye(yaw, pitch=0):
    yaw, pitch = map(math.radians,(yaw,pitch))
    return (math.sin(yaw)*math.cos(pitch), math.sin(pitch), math.cos(yaw)*math.cos(pitch))


def render(faces, size, center, eye, pixels_per_unit, display=None, *, face_ids=False):
    """Orthographic textured faces. center is in the displayed coordinate system."""
    w, h = size
    img = Image.new("RGBA",size)
    pixels = img.load()
    zbuf = [-math.inf] * (w*h)
    idbuf = [-1] * (w*h) if face_ids else None
    eye = unit(eye)
    upright = (0,1,0) if abs(eye[1]) < .99 else (0,0,-1)
    side = unit(cross(upright, eye))
    up = cross(eye,side)
    light = unit(add(add(tuple(v*.75 for v in eye),tuple(v*.48 for v in up)),tuple(v*-.25 for v in side)))
    screen = lambda p: (w/2+dot(sub(p,center),side)*pixels_per_unit,
                        h/2-dot(sub(p,center),up)*pixels_per_unit,dot(p,eye))
    for index, face in enumerate(faces):
        verts = face.verts if display is None else tuple(display_point(p,display) for p in face.verts)
        normal = cross(sub(verts[1],verts[0]),sub(verts[2],verts[0]))
        if dot(normal,eye) <= 1e-9:
            continue
        proj = [screen(p) for p in verts]
        # Full-bright material colors for the gem, a neutral soft light for the body.
        shade = 1 if face.crystal else .74+.26*max(0,dot(unit(normal),light))
        tex, tex_w, tex_h = face.texture.load(), face.texture.width, face.texture.height
        for j in range(1,len(proj)-1):
            p,a,b = proj[0],proj[j],proj[j+1]
            uv,uva,uvb = face.uv[0],face.uv[j],face.uv[j+1]
            ax,ay,az=sub(a,p)
            bx,by,bz=sub(b,p)
            den=ax*by-ay*bx
            if abs(den)<1e-10:
                continue
            left=max(0,int(math.floor(min(p[0],a[0],b[0]))))
            right=min(w-1,int(math.ceil(max(p[0],a[0],b[0]))))
            top=max(0,int(math.floor(min(p[1],a[1],b[1]))))
            bottom=min(h-1,int(math.ceil(max(p[1],a[1],b[1]))))
            au,av=sub(uva,uv)
            bu,bv=sub(uvb,uv)
            for y in range(top,bottom+1):
                dy=y+.5-p[1]
                row=y*w
                for x in range(left,right+1):
                    dx=x+.5-p[0]
                    s=(dx*by-dy*bx)/den
                    t=(ax*dy-ay*dx)/den
                    if s < -1e-9 or t < -1e-9 or s+t>1+1e-9:
                        continue
                    z=p[2]+s*az+t*bz
                    idx=row+x
                    if z<=zbuf[idx]:
                        continue
                    u=min(tex_w-1,max(0,int(uv[0]+s*au+t*bu)))
                    v=min(tex_h-1,max(0,int(uv[1]+s*av+t*bv)))
                    r,g,bv_,a_=tex[u,v]
                    if a_<26:
                        continue
                    pixels[x,y]=(round(r*shade),round(g*shade),round(bv_*shade),255)
                    zbuf[idx]=z
                    if face_ids:
                        idbuf[idx] = index
    return (img, idbuf, zbuf) if face_ids else img


def cjk_font_file(bold=False):
    win_font = "msyhbd.ttc" if bold else "msyh.ttc"
    paths=(str(Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / win_font), win_font,
           ("/System/Library/Fonts/PingFang.ttc"),
           ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
    for name in paths:
        try:
            ImageFont.truetype(name,16)
            return name
        except OSError:
            pass
    return None


def font(size, bold=False, cjk=False):
    if cjk:
        name=cjk_font_file(bold) or cjk_font_file()
        if name:
            return ImageFont.truetype(name,size)
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"),
                 ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name,size)
        except OSError:
            pass
    return ImageFont.load_default()


def qa_sheet(gem, body, center, display, counts):
    """A crown detail, intact staff for scale, and four equal-scale rotation samples."""
    paper=(23,34,35)
    surface=(32,45,46)
    ink=(224,231,220)
    secondary=(161,181,172)
    rule=(66,84,80)
    image=Image.new("RGB",(1376,852),paper)
    draw=ImageDraw.Draw(image)
    chinese=cjk_font_file() is not None
    def tr(ch,en):
        return ch if chinese else en
    def label(x,y,text,size,color=ink,bold=False):
        draw.text((x,y),text,font=font(size,bold,cjk=any(ord(c)>127 for c in text)),fill=color)
    def layer(img,pos):
        image.paste(img,pos,img)
    label(38,17,tr("环心晶石","Wreath Staff"),42,bold=True)
    label(39,78,"CRYSTAL STUDY   /   MINECRAFT 1.21.1",17,secondary)
    label(1055,51,"STATIC MESH   /   0.3.1",17,secondary)
    draw.line((39,119,1337,119),fill=rule)
    label(40,140,tr("花环手杖","Wreath & setting"),23,bold=True)
    label(40,177,tr("杖冠正面  /  下方为物品栏姿态","Crown detail   /   front"),15,secondary)
    label(817,140,tr("晶石切面","Facets in rotation"),23,bold=True)
    label(817,177,tr("同一比例，四个观察角度","Four views at the same scale"),15,secondary)
    draw.line((783,147,783,774),fill=rule)
    crown=render(body+gem,(680,495),center,yaw_eye(0),34)
    layer(crown,(47,215))
    thumb=render(body+gem,(162,161),(0,0,0),yaw_eye(0),7.1,display=display)
    layer(thumb,(39,615))
    label(220,730,tr("整杖  /  物品栏姿态","Entire staff in the item's GUI pose"),15,secondary)
    for x,y,yaw,pitch,caption in [(807,213,0,0,tr("01   正面","01   FRONT")),
                                 (1074,213,46,12,tr("02   斜视","02   THREE-QUARTER")),
                                 (807,487,90,0,tr("03   侧面","03   SIDE")),
                                 (1074,487,180,0,tr("04   背面","04   BACK"))]:
        draw.rounded_rectangle((x,y,x+252,y+248),radius=12,fill=surface)
        img=render(gem,(234,194),center,yaw_eye(yaw,pitch),45)
        layer(img,(x+9,y+7))
        label(x+15,y+209,caption,14,secondary,True)
    draw.line((39,786,1337,786),fill=rule)
    label(39,803,tr("离线正交渲染  /  使用游戏资源中的模型与像素贴图",
                    "Offline projection  /  original body atlas  /  pixel sampling"),16,secondary)
    label(817,803,tr(f"{counts[0]} 个顶点  /  {counts[1]} 个三角切面  /  {counts[2]} px 图集",
                     f"{counts[0]} vertices   /   {counts[1]} triangles   /   {counts[2]} px atlas"),16,secondary)
    return image


def crystal_faces(vertices, facets, texture, center, tilt):
    verts = [add(rotate(v,"z",tilt),center) for v in vertices]
    return [Face(tuple(verts[i] for i in indices),tuple(uv),texture,True) for indices,uv in facets]


def connected(mask, width, height, seed):
    """Flood a mutable 0/1 mask in four directions; return the component area."""
    stack=[seed]
    visited=0
    while stack:
        i=stack.pop()
        if not mask[i]:
            continue
        mask[i]=0
        visited+=1
        x,y=i%width,i//width
        if x and mask[i-1]: stack.append(i-1)
        if x+1<width and mask[i+1]: stack.append(i+1)
        if y and mask[i-width]: stack.append(i-width)
        if y+1<height and mask[i+width]: stack.append(i+width)
    return visited


def check_mask(image):
    alpha=image.getchannel("A")
    bbox=alpha.getbbox()
    if bbox is None:
        raise ValueError("Crystal disappeared on a verification view")
    silhouette=bytearray(1 if v else 0 for v in alpha.tobytes())
    negative=bytearray(1-v for v in silhouette)
    if 0 in bbox[:2] or bbox[2]==image.width or bbox[3]==image.height:
        raise ValueError("Verification viewport cropped the crystal")
    connected(silhouette,image.width,image.height,silhouette.index(1))
    connected(negative,image.width,image.height,0)
    if any(silhouette) or any(negative):
        raise ValueError("The visible crystal is disconnected or contains a hole")
    return bbox[2]-bbox[0], bbox[3]-bbox[1]


def verify(vertices, facets, mesh, center):
    """Check mesh topology and actual rasterized silhouettes with back-face culling."""
    oriented=Counter()
    adjacent=[set() for _ in vertices]
    volume=0.
    for ids,_ in facets:
        if len(set(ids))!=len(ids) or len(ids) not in (3,4):
            raise ValueError("Invalid facet: duplicated indices or unsupported face size")
        for a,b in zip(ids, (*ids[1:],ids[0])):
            oriented[a,b]+=1
            adjacent[a].add(b)
            adjacent[b].add(a)
        for i in range(1,len(ids)-1):
            a,b,c=(vertices[idx] for idx in (ids[0],ids[i],ids[i+1]))
            if dot(cross(sub(b,a),sub(c,a)),cross(sub(b,a),sub(c,a)))<1e-12:
                raise ValueError("Zero-area crystal triangle")
            volume+=dot(a,cross(b,c))/6
    if any(n!=1 or oriented.get((b,a))!=1 for (a,b),n in oriented.items()):
        raise ValueError("One or more edges are open, nonmanifold or inconsistently wound")
    if volume<=0 or len(vertices)-len(oriented)//2+len(facets)!=2:
        raise ValueError("The crystal is not an outward-wound genus-zero enclosure")
    reached={0}
    stack=[0]
    while stack:
        todo=adjacent[stack.pop()]-reached
        reached.update(todo)
        stack.extend(todo)
    if len(reached)!=len(vertices):
        raise ValueError("Isolated vertices or multiple mesh components")
    projected={}
    seen=set()
    seen_vertices=set()
    incident=[set() for _ in vertices]
    placed={}
    for fi,((idx,_),face) in enumerate(zip(facets,mesh)):
        for vertex,position in zip(idx,face.verts):
            incident[vertex].add(fi)
            placed[vertex]=position
    for yaw,pitch in ([(yaw,0) for yaw in range(0,360,30)] +
                      [(yaw,pitch) for pitch in (45,-45) for yaw in range(0,360,90)] +
                      [(0,88),(0,-88)]):
        eye=yaw_eye(yaw,pitch)
        img,ids,zbuf=render(mesh,(236,236),center,eye,49,face_ids=True)
        projected[yaw,pitch]=check_mask(img)
        seen.update(set(ids)-{-1})
        right=unit(cross((0,1,0) if abs(eye[1])<.99 else (0,0,-1),eye))
        up=cross(eye,right)
        for vi,p in placed.items():
            if vi in seen_vertices:
                continue
            u=round(118+49*dot(sub(p,center),right)-.5)
            v=round(118-49*dot(sub(p,center),up)-.5)
            z=dot(p,eye)
            # The geometric corner lies between pixels. An incident face must
            # win the depth test beside it in at least one sampled direction.
            for yy in range(max(0,v-1),min(236,v+2)):
                for xx in range(max(0,u-1),min(236,u+2)):
                    i=yy*236+xx
                    if ids[i] in incident[vi] and abs(zbuf[i]-z)<.085:
                        seen_vertices.add(vi)
    if len(seen_vertices)!=len(vertices) or len(seen)!=len(facets):
        raise ValueError("Hidden facets/unused vertices under the sampled orientations: "
                         f"{len(seen)}/{len(facets)} facets, {len(seen_vertices)}/{len(vertices)} vertices")
    side,front=projected[90,0][0],projected[0,0][0]
    if side<front*.3:
        raise ValueError(f"Insufficient side profile: {side} px at side versus {front} px at front")
    return {"visible_vertices":len(seen_vertices), "visible_facets":len(seen),
            "closed_shared_edges":len(oriented)//2,"enclosed_volume_model_units3":round(volume,4),
            "connected_hole_free_views":len(projected),"front_width_px":front,"side_width_px":side,
            "pixels_per_model_unit":49}


def main():
    from generate_wreath_staff_crystal import PLACEMENT, TILT, SIZE, build_mesh
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify",action="store_true",help="also check topology and multi-view raster silhouettes")
    parser.add_argument("--output",type=Path,default=OUT,help="destination PNG")
    args=parser.parse_args()
    def read_model(name):
        return json.loads((ASSETS/f"models/item/{name}.json").read_text(encoding="utf-8"))
    def texture(name):
        with Image.open(ASSETS/f"textures/item/{name}.png") as image:
            return image.convert("RGBA")
    vertices, facets = build_mesh()
    center=PLACEMENT
    tilt=TILT
    actual=texture("wreath_staff_crystal")
    if actual.size!=(SIZE,SIZE):
        raise ValueError(f"Expected the facet atlas ({SIZE} x {SIZE}), found {actual.size}. Run the crystal generator first.")
    mesh=crystal_faces(vertices,facets,actual,center,tilt)
    body=body_faces(read_model("wreath_staff_body"),{"#0":texture("wreath_staff_body")})
    gui=read_model("wreath_staff")["display"]["gui"]
    if args.verify:
        print(json.dumps(verify(vertices,facets,mesh,center),indent=2))
    sheet=qa_sheet(mesh,body,center,gui,(len(vertices),len(facets),SIZE))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(args.output)
    print(args.output)


if __name__=="__main__":
    main()
