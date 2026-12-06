#!/usr/bin/env python3
"""Extract Iron's Spells staff models and textures for modelling reference.

The output goes to ``docs/irons_staff_models/`` and contains the untouched
model JSONs and PNGs from the Iron's Spells jar, plus rendered previews and a
machine-readable metadata summary.  These files are reference material only;
they are not part of this addon's resources and must not be redistributed as
the addon's own assets.

Run:
    python tools/extract_irons_staff_models.py
"""

from __future__ import annotations

import io
import json
import zipfile
from copy import deepcopy
from pathlib import Path

from PIL import Image, ImageDraw

from holy_cross_render import render_model

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "irons_staff_models"
MODELS = OUT / "models"
TEXTURES = OUT / "textures"
PREVIEW = OUT / "preview"
IRONS = next((ROOT / "libs").glob("*irons_spellbooks*.jar"))

# id, English name, Chinese name, in #irons_spellbooks:staff, note
STAFFS = [
    ("graybeard_staff", "Graybeard Staff", "长者手杖", True,
     "最基础的法杖；1px 细杖身 + 顶端晶体，适合作为比例基准。"),
    ("artificer_cane", "Artificer's Cane", "匠师之杖", True,
     "细杖身 + 金色杖头，末影权杖的合成基底。"),
    ("ice_staff", "Ice Staff", "冰霜魔杖", True,
     "冰晶杖头 + 交叉护手，编号 0.3.0 花环手杖沿用它的手部 display。"),
    ("lightning_rod", "Rod o' Lightning", "雷霆之杖", True,
     "只有 3 个元素；避雷针/闪电主题的极简法杖。"),
    ("blood_staff", "The Blood Staff", "猩红神杖", True,
     "10 个元素，大量零厚度平面；贴图 32×32 但未声明 texture_size，UV 0–16 按整张图使用。"),
    ("pyrium_staff", "Pyrium Staff", "炽金魔杖", True,
     "custom renderer（parent=builtin/entity），没有普通 JSON 几何；"
     "只提取 item JSON 与 head/orb 两张贴图。"),
    ("staff_of_the_nines", "Staff of the Nines", "九神魔杖", False,
     "特殊法杖，不在 #irons_spellbooks:staff 中；13 个元素、两张 16×16 贴图。"),
    ("dev_staff", "Staff of Testing", "测试魔杖", False,
     "开发者测试法杖，不在 staff 标签中；只作几何/UV 参考。"),
]


def _read(z: zipfile.ZipFile, path: str) -> bytes:
    return z.read(path)


def _load_model(z: zipfile.ZipFile, staff_id: str) -> dict:
    return json.loads(z.read(f"assets/irons_spellbooks/models/item/{staff_id}.json"))


def _prepare_model_for_preview(model: dict) -> dict:
    """Drop edge-on faces of zero-thickness plates.

    Several Iron's staffs use flat planes for cross-guards and staff heads
    (``blood_staff`` is entirely built this way).  A normal six-face renderer
    would draw the edge-on faces as degenerate quads, so keep only the faces
    perpendicular to the zero axis.
    """
    preview = deepcopy(model)
    for element in preview.get("elements", []):
        zeros = [axis for axis in range(3) if element["from"][axis] == element["to"][axis]]
        if len(zeros) == 1:
            keep = {
                0: {"east", "west"},
                1: {"up", "down"},
                2: {"north", "south"},
            }[zeros[0]]
            element["faces"] = {
                name: face for name, face in element.get("faces", {}).items() if name in keep
            }
    return preview


def _render_inputs(staff_id: str, model: dict, texture_bytes: dict[str, bytes]):
    """Return the model texture image(s) as the renderer expects them."""
    if staff_id == "staff_of_the_nines":
        return {
            "#1": Image.open(io.BytesIO(texture_bytes["staff_of_the_nines_stick"])).convert("RGBA"),
            "#3": Image.open(io.BytesIO(texture_bytes["staff_of_the_nines_orb"])).convert("RGBA"),
        }
    image = Image.open(io.BytesIO(next(iter(texture_bytes.values())))).convert("RGBA")
    return image


def _save_previews(staff_id: str, model: dict, texture_inputs) -> None:
    gui = model["display"]["gui"]
    render_model(
        model, texture_inputs, size=256, display=gui,
        background=(0, 0, 0, 0), fit=0.84, shading=0.18,
    ).save(PREVIEW / f"{staff_id}_icon.png")
    render_model(
        model, texture_inputs, size=512, display=None,
        view=(-0.55, -0.42, -0.72), background=(47, 49, 57, 255),
        fit=0.84, shading=0.36,
    ).save(PREVIEW / f"{staff_id}_model.png")


def _contact_sheet(icons: list[tuple[str, Image.Image]]) -> None:
    cell, gap, header = 160, 12, 26
    cols = 4
    rows = (len(icons) + cols - 1) // cols
    width = cols * cell + (cols + 1) * gap
    height = rows * (cell + header) + (rows + 1) * gap
    canvas = Image.new("RGBA", (width, height), (26, 27, 34, 255))
    draw = ImageDraw.Draw(canvas)
    for index, (label, icon) in enumerate(icons):
        row, col = divmod(index, cols)
        x = gap + col * (cell + gap)
        y = gap + row * (cell + header + gap)
        canvas.alpha_composite(icon.resize((cell, cell), Image.Resampling.NEAREST), (x, y))
        draw.text((x, y + cell + 4), label, fill=(232, 234, 244, 255))
    canvas.save(PREVIEW / "contact_sheet.png")


def _pyrium_components(texture_bytes: dict[str, bytes]) -> None:
    head = Image.open(io.BytesIO(texture_bytes["pyrium_staff_head"])).convert("RGBA")
    orb = Image.open(io.BytesIO(texture_bytes["pyrium_staff_orb"])).convert("RGBA")
    scale = 8
    head_big = head.resize((head.width * scale, head.height * scale), Image.Resampling.NEAREST)
    orb_big = orb.resize((orb.width * scale, orb.height * scale), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (head_big.width + orb_big.width + 60, 320), (26, 27, 34, 255))
    canvas.alpha_composite(head_big, (20, 30))
    canvas.alpha_composite(orb_big, (head_big.width + 40, 30))
    draw = ImageDraw.Draw(canvas)
    draw.text((20, 8), "pyrium_staff_head.png (32x32)", fill=(232, 234, 244, 255))
    draw.text((head_big.width + 40, 8), "pyrium_staff_orb.png (16x16)", fill=(232, 234, 244, 255))
    canvas.save(PREVIEW / "pyrium_staff_components.png")


def main() -> None:
    for directory in (MODELS, TEXTURES, PREVIEW):
        directory.mkdir(parents=True, exist_ok=True)

    summary = {
        "source": "Iron's Spells 'n Spellbooks 1.21.1-3.16.3",
        "note": "Extracted for modelling reference only; do not redistribute as addon assets.",
        "code_driven_guide": "code_driven_staff_models.md",
        "staff_tag": "data/irons_spellbooks/tags/item/staff.json",
        "models": [],
    }
    icons: list[tuple[str, Image.Image]] = []
    pyrium_textures: dict[str, bytes] = {}

    with zipfile.ZipFile(IRONS) as z:
        tag = json.loads(z.read("data/irons_spellbooks/tags/item/staff.json"))
        summary["staff_tag_values"] = tag.get("values", [])
        for staff_id, name_en, name_zh, in_tag, note in STAFFS:
            model_bytes = z.read(f"assets/irons_spellbooks/models/item/{staff_id}.json")
            model = json.loads(model_bytes)
            (MODELS / f"{staff_id}.json").write_bytes(model_bytes)

            texture_names: list[str] = []
            texture_bytes: dict[str, bytes] = {}
            if staff_id == "pyrium_staff":
                texture_names = ["pyrium_staff_head", "pyrium_staff_orb"]
            elif staff_id == "staff_of_the_nines":
                texture_names = ["staff_of_the_nines_stick", "staff_of_the_nines_orb"]
            elif staff_id == "blood_staff":
                texture_names = ["blood_staff"]
            else:
                texture_names = [staff_id]
            for texture_name in texture_names:
                data = z.read(f"assets/irons_spellbooks/textures/item/{texture_name}.png")
                (TEXTURES / f"{texture_name}.png").write_bytes(data)
                texture_bytes[texture_name] = data
            if staff_id == "pyrium_staff":
                pyrium_textures = dict(texture_bytes)

            element_count = len(model.get("elements", []))
            bounds = None
            if model.get("elements"):
                lows = [e.get("from", [0, 0, 0]) for e in model["elements"]]
                highs = [e.get("to", [0, 0, 0]) for e in model["elements"]]
                bounds = {
                    "min": [min(v[i] for v in lows) for i in range(3)],
                    "max": [max(v[i] for v in highs) for i in range(3)],
                }

            preview_rendered = False
            if staff_id != "pyrium_staff":
                texture_inputs = _render_inputs(staff_id, model, texture_bytes)
                _save_previews(staff_id, _prepare_model_for_preview(model), texture_inputs)
                icon = Image.open(PREVIEW / f"{staff_id}_icon.png").convert("RGBA")
                icons.append((name_en, icon))
                preview_rendered = True

            summary["models"].append({
                "id": staff_id,
                "name_en": name_en,
                "name_zh": name_zh,
                "in_staff_tag": in_tag,
                "model": f"models/{staff_id}.json",
                "textures": [f"textures/{name}.png" for name in texture_names],
                "texture_png_sizes": {
                    name: list(Image.open(TEXTURES / f"{name}.png").size)
                    for name in texture_names
                },
                "elements": element_count,
                "declared_texture_size": model.get("texture_size"),
                "gui_light": model.get("gui_light"),
                "parent": model.get("parent"),
                "display": model.get("display"),
                "custom_renderer": staff_id == "pyrium_staff",
                "bounds": bounds,
                "preview": preview_rendered,
                "note": note,
            })

    summary["models"].sort(key=lambda item: (not item["in_staff_tag"], item["id"]))
    # The Pyrium Staff's haft is a separate baked item/generated model that the
    # custom renderer looks up via ModelEvent.RegisterAdditional.
    with zipfile.ZipFile(IRONS) as z:
        haft_model = z.read("assets/irons_spellbooks/models/item/pyrium_staff_haft.json")
        (MODELS / "pyrium_staff_haft.json").write_bytes(haft_model)
        haft_texture = z.read("assets/irons_spellbooks/textures/item/pyrium_staff_haft.png")
        (TEXTURES / "pyrium_staff_haft.png").write_bytes(haft_texture)
        summary["pyrium_components"] = {
            "model": "models/pyrium_staff_haft.json",
            "texture": "textures/pyrium_staff_haft.png",
            "texture_png_size": list(Image.open(TEXTURES / "pyrium_staff_haft.png").size),
            "display": json.loads(haft_model).get("display"),
            "note": "custom renderer 的杖身；通过 ModelEvent.RegisterAdditional 单独烘焙。",
        }
    (OUT / "staff_models.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    _contact_sheet(icons)
    _pyrium_components(pyrium_textures)

    print(f"Extracted {len(STAFFS)} staff models to {OUT.relative_to(ROOT)}")
    print("Generated previews, contact_sheet.png, pyrium_staff_components.png and staff_models.json")


if __name__ == "__main__":
    main()
