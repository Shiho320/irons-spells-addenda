"""Render the current Sakura Staff and compare it with the archived Sakura model.

Run from any directory with Python 3 and Pillow.
    python tools/preview_sakura_staff.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from convert_sakura_staff_bbmodel import DISPLAY_OVERRIDES
from generate_wreath_staff_crystal import PLACEMENT, TILT, build_mesh
from preview_wreath_staff_crystal import ASSETS, ROOT, body_faces, cjk_font_file, crystal_faces, font, render, yaw_eye


DOCS = ROOT / "docs/preview"
ARCHIVE = ROOT / "docs/art/sakura_staff/sakura_staff_java/assets/irons_spells_patch"


def read_model(root: Path, name: str) -> dict:
    return json.loads((root / "models/item" / f"{name}.json").read_text(encoding="utf-8"))


def read_texture(root: Path, resource: str) -> Image.Image:
    namespace, path = resource.split(":")
    if namespace != "irons_spells_addenda":
        raise ValueError(f"Unexpected Sakura texture namespace {namespace!r}")
    with Image.open(root / "textures" / f"{path}.png") as image:
        return image.convert("RGBA")


def archived_staff():
    model = read_model(ARCHIVE, "sakura_wreath_staff_all_tender_twigs")
    materials = {f"#{key}": read_texture(ARCHIVE, path) for key, path in model["textures"].items()
                 if key.isdecimal()}
    # The old converter used the original geometry and atlases, with these game display overrides.
    return body_faces(model, materials), DISPLAY_OVERRIDES["gui"]


def current_staff():
    shell = read_model(ASSETS, "sakura_wreath_staff")
    skin = read_model(ASSETS, "sakura_wreath_staff_body")
    display_parent = read_model(ASSETS, shell["parent"].split(":item/")[1])
    body_parent = read_model(ASSETS, skin["parent"].split(":item/")[1])
    bark = read_texture(ASSETS, skin["textures"]["0"])
    gem = read_texture(ASSETS, "irons_spells_addenda:item/sakura_wreath_staff_crystal")
    faces = body_faces(body_parent, {"#0": bark})
    faces.extend(crystal_faces(*build_mesh(), gem, PLACEMENT, TILT))
    return faces, display_parent["display"]["gui"]


def sheet(before, after):
    canvas = Image.new("RGB", (1380, 1020), (32, 37, 41))
    draw = ImageDraw.Draw(canvas)
    chinese = bool(cjk_font_file())
    def title(x, y, zh, en, size, bold=False, muted=False):
        color = (181, 185, 181) if muted else (239, 232, 229)
        draw.text((x,y), zh if chinese else en, font=font(size, bold, cjk=chinese), fill=color)

    title(34, 17, "落樱手杖", "Sakura Staff", 43, True)
    title(35, 75, "整杖与杖冠", "Full staff and crown detail", 17, muted=True)
    line_color = (81, 87, 91)
    draw.line((34, 112, 1346, 112), fill=line_color)
    draw.line((690, 136, 690, 959), fill=line_color)
    for x, (faces, display), (zh, en) in zip(
            (34, 720), (before, after), (("旧版", "Previous"), ("新版", "Current"))):
        title(x+6, 131, zh, en, 26, True)
        full = render(faces, (625, 454), (-.75, .05, 0), yaw_eye(0), 22.6, display=display)
        canvas.paste(full, (x+1, 170), full)
        draw.line((x+2, 638, x+625, 638), fill=line_color)
        title(x+4, 654, "花环与晶体", "Crown and crystal", 18, muted=True)
        title(x+371, 654, "花枝与木纹", "Blossoms and wood", 18, muted=True)
        crown = render(faces, (338, 278), (10.85,19.55,8), yaw_eye(0), 19.3)
        stem = render(faces, (253, 278), (8.42,5.2,8.1), yaw_eye(8), 30)
        canvas.paste(crown, (x+4,692), crown)
        canvas.paste(stem, (x+369,692), stem)
    draw.line((34, 978, 1346, 978), fill=line_color)
    title(35, 984, "离线渲染  /  对应视图使用相同的观察角度与倍率",
          "Offline render  /  matched camera and scale", 16, muted=True)
    return canvas


def main():
    new = current_staff()
    old = archived_staff()
    DOCS.mkdir(exist_ok=True, parents=True)
    sheet(old, new).save(DOCS / "sakura_wreath_staff_remodel.png")
    faces, gui = new
    slot = render(faces, (256,256), (0,0,0), yaw_eye(0), 16, display=gui)
    slot.save(DOCS / "sakura_wreath_staff_icon.png")
    # Keep the established full-item preview at a fixed scale, outside the slot boundary.
    model = render(faces, (512,512), (-.75,.05,0), yaw_eye(0), 24.4, display=gui)
    background = Image.new("RGB", model.size, (47,49,57))
    background.paste(model,(0,0),model)
    background.save(DOCS / "sakura_wreath_staff_model.png")
    print("Rendered Sakura staff, crown and crystal using the current item resources.")


if __name__ == "__main__":
    main()
