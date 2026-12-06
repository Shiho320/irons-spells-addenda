"""Offline composites of the Grimoire Staff's baked body and BEWLR meshes."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gui_slot_preview import project_quad, render_slot
from holy_cross_render import _display_matrix, _unit, model_faces, render_model


RUNES = (
    (2.95, 17.65, 9.25, .65), (3.05, 20.45, 9.90, .93),
    (3.60, 23.57, 9.35, .69), (6.15, 24.12, 8.95, .68),
    (9.22, 24.55, 8.85, .86), (12.52, 23.75, 9.50, .64),
    (13.05, 21.50, 9.75, .91), (13.02, 18.65, 9.35, .75),
)


def add_quad(mesh, points, bounds, material, reverse_bounds=None):
    """Input order on the visible side is lower left, lower right, upper right, upper left."""
    def face(points, box):
        u0, v0, u1, v1 = box
        mesh.append({'points': points, 'uv_px': [(u0,v1),(u1,v1),(u1,v0),(u0,v0)],
                     'texture_size': 64, 'texture': material})

    face(points, bounds)
    # The reverse has its own UV island for the pages; the flat cutout runes
    # and links use the same pixels on both sides.
    reverse = reverse_bounds or bounds
    face([points[i] for i in (1,0,3,2)], (reverse[2], reverse[1], reverse[0], reverse[3]))


def composite_model(body, ticks=16.0):
    """Pose the four page leaves, eight glyphs and two articulated pendants."""
    mesh = []
    for side in (-1, 1):
        side_phase = 0.0 if side == -1 else 1.3
        for upper in (False, True):
            wave = math.sin(.055 * ticks + side_phase + (.65 if upper else 0))
            angle = math.radians(29.8 + 2.4 * wave if upper else 25 + 1.15 * wave)
            width, lift, curl = (4.22, .21, .14) if upper else (3.83, .11, .08)
            low, high = (16.20, 22.57) if upper else (16.05, 22.70)
            edge = []
            for fraction in np.linspace(0, 1, 5):
                r = .27 + (width - .27) * fraction
                x = 8 + side * r * math.cos(angle)
                z = 8.25 + lift + r*math.sin(angle) + curl*4*fraction*(1-fraction)
                u = 24 + side * 24 * fraction
                edge.append((x, z, u))
            for a, b in zip(edge, edge[1:]):
                (x0, z0, u0), (x1, z1, u1) = (a, b) if side == 1 else (b, a)
                add_quad(mesh, [(x0,low,z0), (x1,low,z1), (x1,high,z1), (x0,high,z0)],
                         (u0, 0 if upper else 32, u1, 32 if upper else 64), '#pages',
                         reverse_bounds=(u0,32,u1,64))

        anchor_x = 8 + side * 3.95
        swing = math.radians(side*2.5 + 3.8*math.sin(.075*ticks + side_phase))
        for link in range(4):
            yaw = math.radians(side * (63 if link % 2 else 15))
            points = []
            for ox, oy in ((-.325,-.49),(.325,-.49),(.325,.49),(-.325,.49)):
                x = ox * math.cos(yaw)
                y = -.32 - link*.62 + oy
                points.append((anchor_x + x*math.cos(swing) - y*math.sin(swing),
                               12.95 + x*math.sin(swing) + y*math.cos(swing),
                               8.50 - ox*math.sin(yaw)))
            add_quad(mesh, points, (48,32,56,44), '#pages')

    for i, (x, y, z, size) in enumerate(RUNES):
        phase = i*2.03 + ticks*.062
        x += .065*math.cos(phase)
        y += .22*math.sin(phase)
        roll = math.radians(7*math.sin(phase+.7))
        points = [(x + size*(a*math.cos(roll) - b*math.sin(roll)),
                   y + size*(a*math.sin(roll) + b*math.cos(roll)), z)
                  for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        u, v = 48 + 8*(i % 2), 8*(i // 2)
        add_quad(mesh, points, (u,v,u+8,v+8), '#runes')
    return {**body, 'mesh_faces': mesh}


def studio_view(model, textures, size, view, **kwargs):
    return render_model(model, textures, size=size, view=view, cull=True,
                        background=(0,0,0,0), full_bright=('#runes',),
                        fit=.94, shading=.23, **kwargs)


def stage(width, height):
    """A subdued, cool backdrop keeps dark wood and violet metal readable."""
    y, x = np.ogrid[:height, :width]
    glow = np.exp(-1.8*((x/width-.40)**2 + (y/height-.34)**2))
    color = np.array((21, 22, 30)) + glow[:,:,None]*np.array((32, 34, 41))
    return Image.fromarray(color.astype('uint8'), 'RGB').convert('RGBA')


def paste_center(canvas, sprite, center):
    crop = sprite.getbbox()
    if crop:
        cropped = sprite.crop(crop)
        canvas.alpha_composite(cropped, (center[0]-cropped.width//2, center[1]-cropped.height//2))


def model_plate(model, textures):
    canvas = stage(920, 720)
    draw = ImageDraw.Draw(canvas)
    draw.line([(432,28), (432,692)], fill=(85,85,96))
    draw.line([(460,365), (890,365)], fill=(80,81,93))
    full = studio_view(model, textures, 715, (.42,.20,1), up=(-.24,1,0))
    paste_center(canvas, full, (216,357))
    # Only remove whole elements below the book support from the two studies.
    # Every surviving face still uses its original atlas and model-space position.
    head = {**model, 'elements': [e for e in model['elements'] if e['from'][1] >= 8.4]}
    front = studio_view(head, textures, 352, (-.16,.11,1))
    back = studio_view(head, textures, 348, (.45,.20,-1))
    paste_center(canvas, front, (675,181))
    paste_center(canvas, back, (675,536))
    return canvas.convert('RGB')


def hand_backdrop(width, height):
    """A quiet block horizon and crosshair give the idle pose a screen-space reference."""
    sky = np.array((56, 69, 85))
    haze = np.array((116, 121, 130))
    floor = np.array((54, 65, 65))
    horizon = int(height * .56)
    colors = np.vstack((np.linspace(sky, haze, horizon),
                        np.linspace((86, 94, 92), floor, height-horizon)))
    out = Image.fromarray(np.broadcast_to(colors[:,None,:], (height,width,3)).astype('uint8'))
    draw = ImageDraw.Draw(out)
    # Distant stepped terrain deliberately stays quieter than the actual model.
    for offsets, fill, baseline in (
        ((8,8,12,18,14,21,22,17,15,12,13,12,7,7,4,8), (95,102,112), horizon),
        ((4,6,7,4,2,2,3,1,2,6,8,8,4,4,7,9), (84,93,96), horizon+1),
    ):
        for i, value in enumerate(offsets):
            draw.rectangle((i*width//len(offsets), baseline-value,
                            (i+1)*width//len(offsets)-1, baseline), fill=fill)
    return out


def first_person(model, textures, display, width=864, height=486):
    """Resting right arm in a 70-degree vertical FOV, with perspective-correct UVs."""
    canvas = np.array(hand_backdrop(width, height))
    depth = np.full((height, width), -np.inf)
    atlases = {key: np.asarray(img.convert('RGBA')) for key, img in textures.items()}
    rotation, translation, scale = _display_matrix(display)
    light = _unit((-.32, .65, .75))
    focal = height/(2*math.tan(math.radians(70)/2))
    for corners, uvs, key in model_faces(model):
        # ItemInHandRenderer.applyItemArmTransform(right, equip=0). The resting
        # attack transform's +45/-45 degree rotations cancel at swing=0.
        eye = project_quad(corners, rotation, scale, translation)/16 + (.56, -.52, -.72)
        normal = np.cross(eye[1]-eye[0], eye[2]-eye[0])
        if normal @ -eye[0] <= 1.e-10:
            continue
        inv_z = 1/-eye[:,2]
        xy = eye[:,:2] * inv_z[:,None] * (focal, -focal) + (width/2,height/2)
        shade = 1.0 if key == '#runes' else .74 + .26*max(0.0, _unit(normal) @ light)
        atlas = atlases[key]
        h, w = atlas.shape[:2]
        for i in range(1, len(corners)-1):
            ids = [0, i, i+1]
            a, b, c = xy[ids]
            ab, ac = b-a, c-a
            det = ab[0]*ac[1] - ab[1]*ac[0]
            if abs(det) < 1.e-8:
                continue
            lower = np.maximum(np.floor(np.min(xy[ids], axis=0)).astype(int), (0,0))
            upper = np.minimum(np.ceil(np.max(xy[ids], axis=0)).astype(int), (width,height))
            if np.any(upper <= lower):
                continue
            yy, xx = np.mgrid[lower[1]:upper[1], lower[0]:upper[0]]
            dx, dy = xx+.5-a[0], yy+.5-a[1]
            wb = (dx*ac[1] - dy*ac[0])/det
            wc = (ab[0]*dy - ab[1]*dx)/det
            wa = 1-wb-wc
            zi = wa*inv_z[0] + wb*inv_z[i] + wc*inv_z[i+1]
            mask = (np.minimum(np.minimum(wa,wb),wc) >= -1.e-9) & (zi > depth[yy,xx])
            if not np.any(mask):
                continue
            y, x = yy[mask], xx[mask]
            factors = np.column_stack((wa[mask], wb[mask], wc[mask]))*inv_z[ids]
            uv = (factors @ uvs[ids])/zi[mask,None]
            uvpx = np.clip(np.floor(uv*(w,h)).astype(int), (0,0), (w-1,h-1))
            sample = atlas[uvpx[:,1],uvpx[:,0]]
            keep = sample[:,3] >= 128
            depth[y[keep],x[keep]] = zi[mask][keep]
            canvas[y[keep],x[keep]] = np.clip(sample[keep,:3]*shade, 0, 255)
    out = Image.fromarray(canvas)
    draw = ImageDraw.Draw(out)
    cx, cy = width//2, height//2
    draw.line((cx-5,cy,cx+5,cy), fill=(222,225,224), width=1)
    draw.line((cx,cy-5,cx,cy+5), fill=(222,225,224), width=1)
    draw.text((19,height-30), 'Right hand  /  Idle pose  /  Offline preview',
              fill=(202,210,211), font=ImageFont.load_default())
    return out


def write_previews(body, shell, body_image, pages_image, preview_dir):
    preview_dir = Path(preview_dir)
    preview_dir.mkdir(parents=True, exist_ok=True)
    model = composite_model(body)
    textures = {'#0':body_image, '#pages':pages_image, '#runes':pages_image}
    model_plate(model, textures).save(preview_dir/'evocation_staff_model.png')
    first_person(model, textures, shell['display']['firstperson_righthand']).save(
        preview_dir/'evocation_staff_firstperson.png')
    render_slot(model, textures, size=16, display=shell['display']['gui'],
                full_bright=('#runes',)).save(preview_dir/'evocation_staff_gui_slot.png')
