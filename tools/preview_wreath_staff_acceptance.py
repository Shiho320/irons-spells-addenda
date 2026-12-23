"""Reproduce the historical Wreath Staff palette and crystal comparisons.

Requires Python 3, Pillow and NumPy. By default, the PNGs are verified in memory.
Use --output-dir to export the same filenames to a directory of your choice.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import generate_wreath_staff_crystal as crystal
import preview_wreath_staff_crystal as renderer

EVIDENCE = renderer.ROOT / "docs/art/staff_acceptance/evidence"
PREVIEWS = renderer.ROOT / "docs/preview"
WIDTH, HEIGHT = 1920, 1080
FOCAL = 0.5 * HEIGHT / math.tan(math.radians(35))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_texture(path):
    with Image.open(path) as source:
        return source.convert("RGBA")


def panels(assets):
    faces, display = assets
    return (
        renderer.render(faces,(632,483),(-.72,.05,0),renderer.yaw_eye(0),23.7,display=display),
        renderer.render(faces,(299,266),(10.8,19.65,8),renderer.yaw_eye(0),18.1),
        renderer.render(faces,(302,266),(8.37,5.0,8.05),renderer.yaw_eye(7),33,
                        display=None),
    )


def palette_sheet(baseline, current):
    versions=panels(baseline),panels(current)
    changed=0
    for before,after in zip(*versions):
        assert before.getchannel("A").tobytes()==after.getchannel("A").tobytes(),"Geometry, cutout or display changed"
        delta=ImageChops.difference(before.convert("RGB"),after.convert("RGB"))
        changed+=sum(1 for rgb in delta.getdata() if max(rgb)>0)
    if not changed:
        raise ValueError("Old and current rendered colors are identical.")
    paper=(30,37,41)
    ink=(231,232,224)
    muted=(170,182,179)
    rule=(76,86,86)
    sheet=Image.new("RGB",(1396,1024),paper)
    draw=ImageDraw.Draw(sheet)
    def label(x,y,txt,size,color=ink,bold=False):
        draw.text((x,y),txt,font=renderer.font(size,bold,cjk=True),fill=color)
    label(35,20,"花环手杖",44,bold=True)
    label(251,48,"配色对照",20,muted)
    draw.line((35,98,1361,98),fill=rule)
    draw.line((698,122,698,950),fill=rule)
    for col,x,desc in [(0,34,"调整前"),(1,732,"调整后")]:
        label(x+10,118,desc,27,bold=True)
        full,crown,shaft=versions[col]
        # Identical camera and lights on both sides. Each inset uses a fixed region.
        sheet.paste(full,(x+3,157),full)
        draw.line((x+6,661,x+628,661),fill=rule)
        label(x+9,676,"花环与晶石",18,muted)
        label(x+348,676,"木纹与缠藤",18,muted)
        sheet.paste(crown,(x+6,712),crown)
        sheet.paste(shaft,(x+326,712),shaft)
    draw.line((35,981,1361,981),fill=rule)
    label(35,987,"离线渲染   /   两版使用相同的视角、倍率和光照",16,muted)
    return sheet


def hand_render(qs, display):
    canvas=np.zeros((HEIGHT,WIDTH,4),dtype=np.uint8)
    zbuffer=np.zeros((HEIGHT,WIDTH),float)
    for face in qs:
        raw=np.asarray([renderer.display_point(x,display) for x in face.verts])/16+np.array([.56,-.52,-.72])
        n=np.cross(raw[1]-raw[0],raw[2]-raw[0])
        if n@(-raw[0])<=1e-9:
            continue
        inv=1/-raw[:,2]
        if np.any(inv<=0) or np.any(inv>20):
            raise ValueError("Clip plane crossed")
        projection=np.column_stack((WIDTH/2+raw[:,0]*FOCAL*inv,HEIGHT/2-raw[:,1]*FOCAL*inv))
        texdata=np.asarray(face.texture.convert("RGBA"))
        shade=1 if face.crystal else .74+.26*max(0,float(n@np.array([-.25,.48,.75]))/np.linalg.norm(n))
        for j in range(1,len(raw)-1):
            pick=[0,j,j+1]
            pts=projection[pick]
            x0,y0=np.maximum((0,0),np.floor(pts.min(axis=0)).astype(int))
            x1,y1=np.minimum((WIDTH,HEIGHT),np.ceil(pts.max(axis=0)).astype(int)+1)
            if x1<=x0 or y1<=y0:
                continue
            y,x=np.mgrid[y0:y1,x0:x1]
            dx,dy=x+.5-pts[0,0],y+.5-pts[0,1]
            a,b=pts[1]-pts[0],pts[2]-pts[0]
            det=a[0]*b[1]-a[1]*b[0]
            if abs(det)<1e-8:
                continue
            s=(dx*b[1]-dy*b[0])/det
            t=(a[0]*dy-a[1]*dx)/det
            weights=np.stack((1-s-t,s,t),axis=-1)
            z=weights@inv[pick]
            inside=(weights.min(axis=2)>=0)&(z>zbuffer[y,x])
            if not inside.any(): continue
            coords=((weights[inside]*inv[pick])@np.asarray(face.uv)[pick])/z[inside,None]
            uv=np.clip(np.floor(coords).astype(int),0, [texdata.shape[1]-1,texdata.shape[0]-1])
            colors=texdata[uv[:,1],uv[:,0]]
            keep=colors[:,3]>25
            ys,xs=y[inside][keep],x[inside][keep]
            zbuffer[ys,xs]=z[inside][keep]
            canvas[ys,xs,:3]=np.rint(colors[keep,:3]*shade)
            canvas[ys,xs,3]=255
    return Image.fromarray(canvas,"RGBA")


def shoulder_measure(vertices,center,tilt,display):
    placed = [renderer.add(renderer.rotate(x,"z",tilt),center) for x in vertices]
    camera = np.asarray([renderer.display_point(x,display) for x in placed])/16 + [.56,-.52,-.72]
    uv = [WIDTH/2,HEIGHT/2] + camera[:,:2]/-camera[:,2,None] * [FOCAL,-FOCAL]
    side_count=(len(vertices)-2)//2
    entries=[]
    def wrap(angle):
        return (angle+90)%180-90
    for i in range(side_count):
        j=(i+1)%side_count
        raw0, raw1, raw2 = (camera[k] for k in (1+i,1+side_count+i,1+side_count+j))
        if np.dot(np.cross(raw1-raw0,raw2-raw0),-raw0) < 1e-7:
            continue
        upper=uv[[1+side_count+i,1+side_count+j]]
        lower=uv[[1+i,1+j]]
        def angle_of(edge):
            dx,dy=edge[1]-edge[0]
            return wrap(math.degrees(math.atan2(-dy,dx)))
        a,b=angle_of(upper),angle_of(lower)
        entries.append(dict(side=i,upper=upper.tolist(),lower=lower.tolist(),upper_angle_deg=a,lower_angle_deg=b,
                            difference_deg=abs(wrap(a-b)),width_px=min(np.linalg.norm(upper[1]-upper[0]),
                                                                      np.linalg.norm(lower[1]-lower[0]))))
    entries.sort(key=lambda e:-e["width_px"])
    return entries


def card(draw,image,x,title,mesh,data,display):
    ink=(231,230,223)
    muted=(177,190,185)
    draw.text((x,124),title,fill=ink,font=renderer.font(24,True,True))
    # Explicit, identical crop on the virtual 1920 x 1080 screen.
    rect=(1560,230,1830,490)
    scene=hand_render(mesh, display)
    part=scene.crop(rect).resize((540,520),Image.Resampling.NEAREST)
    image.paste(part,(x,167),part)
    def coord(v):
        return tuple(np.array((x,167))+(np.array(v)-rect[:2])*2)
    for key,color in [("upper",(254,213,137)),("lower",(114,209,207))]:
        a,b=map(coord,data[key])
        # Delimit endpoints at the outer edge of the cut. Show the edge itself, not an invented extension.
        draw.line((a,b),fill=(27,40,41),width=5)
        draw.line((a,b),fill=color,width=2)
        for xx,yy in (a,b):
            draw.ellipse((xx-3,yy-3,xx+3,yy+3),fill=color,outline=(29,40,40))
    draw.text((x,711),f"对应切边夹角   {data['difference_deg']:.1f}°",fill=ink,font=renderer.font(25,True,True))
    draw.text((x,755),f"上缘  {data['upper_angle_deg']:.1f}°       下缘  {data['lower_angle_deg']:.1f}°",
              fill=muted,font=renderer.font(19,cjk=True))


def crystal_sheet(old_body, gem_texture, current_gem, display):
    baseline = read_json(EVIDENCE / "crystal_before_parallel.json")
    old_gem = renderer.crystal_faces(baseline["verts"], baseline["faces"], gem_texture,
                                     baseline["center"], baseline["tilt"])
    old_edges = shoulder_measure(baseline["verts"],baseline["center"],baseline["tilt"],display)
    vertices, _ = crystal.build_mesh()
    new_edges = shoulder_measure(vertices,crystal.PLACEMENT,crystal.TILT,display)
    expected = read_json(EVIDENCE / "crystal_edge_angles.json")
    for label, measured in (("before", old_edges), ("after", new_edges)):
        if len(expected[label]) != len(measured):
            raise ValueError(f"Visible facet count changed for {label}")
        for reference, actual in zip(expected[label], measured):
            for key in reference:
                if not np.allclose(reference[key], actual[key], rtol=0, atol=1e-7):
                    raise ValueError(f"{label}, facet {reference['side']}: {key} changed")
    print(f"Projected shoulder angle: {old_edges[0]['difference_deg']:.4f} to {new_edges[0]['difference_deg']:.4f} degrees")
    image=Image.new("RGB",(1196,857),(31,43,42))
    draw=ImageDraw.Draw(image)
    ink=(232,232,222)
    draw.text((36,18),"晶体切边 · 右手视角",fill=ink,font=renderer.font(39,True,True))
    draw.text((36,79),"同一相机、同一倍率。标线沿着主侧面真实的上下切边。",fill=(173,191,180),font=renderer.font(18,cjk=True))
    draw.line((599,122,599,796),fill=(67,86,78))
    card(draw,image,38,"调整前",old_body + old_gem, old_edges[0], display)
    card(draw,image,622,"调整后",old_body + current_gem, new_edges[0], display)
    draw.line((36,803,1160,803),fill=(67,86,78))
    draw.text((36,818),"离线透视渲染　·　右手静止持杖　·　1920 × 1080　·　垂直视场 70°",
              fill=(173,191,180),font=renderer.font(16,cjk=True))
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="export both comparisons as PNG to this directory")
    args = parser.parse_args()
    model = read_json(renderer.ASSETS / "models/item/wreath_staff_body.json")
    display = read_json(renderer.ASSETS / "models/item/wreath_staff.json")["display"]
    old_body = renderer.body_faces(model, {"#0": load_texture(EVIDENCE / "wreath_staff_body_before_palette.png")})
    new_body = renderer.body_faces(model, {"#0": load_texture(renderer.ASSETS / "textures/item/wreath_staff_body.png")})
    gem_texture = load_texture(renderer.ASSETS / "textures/item/wreath_staff_crystal.png")
    gem = renderer.crystal_faces(*crystal.build_mesh(), gem_texture, crystal.PLACEMENT, crystal.TILT)
    sheets = {
        "wreath_staff_palette_comparison.png": palette_sheet((old_body + gem, display["gui"]), (new_body + gem, display["gui"])),
        "wreath_staff_crystal_parallel.png": crystal_sheet(old_body, gem_texture, gem, display["firstperson_righthand"]),
    }
    for name, img in sheets.items():
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            path = args.output_dir / name
            img.save(path)
            print(f"Exported {path}")
        else:
            with Image.open(PREVIEWS/name) as reference:
                if img.size != reference.size or img.tobytes() != reference.convert(img.mode).tobytes():
                    raise ValueError(f"{name} differs from the checked-in PNG. Check fonts and resource versions.")
            print(f"Pixel-identical: {name}")


if __name__ == "__main__":
    main()
