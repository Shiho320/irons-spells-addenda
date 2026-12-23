"""Generate the cherry staff's two textures against the current wreath staff UVs.

The original Sakura model has plum wood, yellow-green tender twigs, pink young
leaves and ivory stamens. Its 201-element UV layout is archived in
docs/art/sakura_staff/sakura_staff_java. The current staff shares the 159-element wreath body
and faceted crystal. Use their actual texels as masks for the new materials.

Run with Python and Pillow. Pass --check to compare without writing.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageColor

from generate_wreath_staff_gpt_model import ATLAS_RECTS


TEXTURES = (Path(__file__).resolve().parents[1] / "src/main/resources/assets"
            / "irons_spells_addenda/textures/item")
BODY = TEXTURES / "sakura_wreath_staff_body.png"
CRYSTAL = TEXTURES / "sakura_wreath_staff_crystal.png"

# Each ramp follows the furrows, midtone and ridges in one source material.
# The wood highlights are lifted from the dark legacy palette so that the
# handle's grain remains visible when the whole staff fits the inventory slot.
WOOD = ("#2a1b27", "#432c39", "#593b49", "#77545c", "#956d70")
RING = ("#493e3a", "#606047", "#778059", "#93a06c", "#b0bb82")
TENDER_TWIG = ("#536044", "#647149", "#85945d", "#a6b776", "#c9d596")
SHOOT = ("#566241", "#6c7c51", "#899a63", "#a6b776", "#bbc991")
ENDGRAIN = ("#4c3340", "#5b3c48", "#744d59", "#795663",
            "#89656c", "#aa7c81", "#c29191", "#d3a39d")
LICHEN = ("#64613e", "#808050", "#9a9460")
SAKURA_LICHEN = ("#645a4d", "#877563", "#ab9177")

# Keep the pale stamens distinct from the three kinds of pink petals.
HEART = ("#50677a", "#81cfda", "#b1edf1")
SAKURA_HEART = ("#a85c64", "#efc493", "#fff2ce")
CALYX = ("#455e57", "#49665e", "#90a49a", "#819d94", "#95b0a8")
SAKURA_CALYX = ("#566241", "#647149", "#a6b776", "#85945d", "#b3c587")

SPRITES = {
    "flower_rose": ("#a45473", "#c0718d", "#e199af", "#ffe0e4"),
    "flower_lilac": ("#ac6b81", "#d295a7", "#f0bdca", "#fff3ee"),
    "flower_dusk": ("#914765", "#ae617c", "#ce859f", "#f8d0db"),
    "leaf_sage": ("#a0526b", "#c5768d", "#edb5c3", "#ffe1e3"),
    "leaf_olive": ("#86445e", "#ae637e", "#dfa8b8", "#f8d0db"),
    "bud_blue": ("#8d3d59", "#c0718d", "#e199af", "#f6bfd0", "#fff3ee"),
    "bud_mauve": ("#86445e", "#ae617c", "#ce859f", "#f2bed2", "#ffe0e4"),
}


def rgb(hex_color):
    return ImageColor.getrgb(hex_color)


def luminance(color):
    return 0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]


def recolor_island(tile, ramp, features=()):
    """Map shading in brightness order and map exceptional features by pigment."""
    colors = {p[:3] for p in tile.getdata() if p[3]}
    accents = {rgb(before): rgb(after) for before, after in features}
    if not accents.keys() <= colors:
        raise ValueError("Missing reserved pigment in the base art")
    shades = sorted(colors - accents.keys(), key=luminance)
    if len(shades) != len(ramp):
        raise ValueError(f"Source material has {len(shades)} shades, expected {len(ramp)}")
    colors_to_sakura = dict(zip(shades, map(rgb, ramp)))
    colors_to_sakura.update(accents)
    result = Image.new("RGBA", tile.size)
    result.putdata([(*colors_to_sakura[p[:3]], p[3]) if p[3] else p for p in tile.getdata()])
    return result


def draw_body(source):
    if source.size != (128, 128):
        raise ValueError("Expected the current 128×128 wreath staff body")
    result = source.copy()
    ramps = {"shaft": WOOD, "ring": RING, "vine": TENDER_TWIG, "twig": SHOOT,
             "end": ENDGRAIN, **SPRITES}
    for name, rect in ATLAS_RECTS.items():
        accents = ()
        if name == "shaft":
            accents = zip(LICHEN, SAKURA_LICHEN)
        elif name.startswith("flower_"):
            accents = zip(HEART, SAKURA_HEART)
        elif name.startswith("bud_"):
            accents = zip(CALYX, SAKURA_CALYX)
        result.paste(recolor_island(source.crop(rect), ramps[name], accents), rect)
    assert result.getchannel("A").tobytes() == source.getchannel("A").tobytes()
    return result


# Each 16×32 UV island covers one side of the crystal. Keep the original
# reflection pattern, with cool rose in shadow and warm, near-white glints.
GEM_STOPS = ((85, "#893e62"), (122, "#ae5b7e"), (149, "#cb809d"),
             (172, "#e4a1b8"), (195, "#f1bdd0"), (217, "#ffdae2"),
             (242, "#fff2ec"))


def quartz(pigment):
    value = luminance(pigment)
    stops = GEM_STOPS
    if value <= stops[0][0]:
        return rgb(stops[0][1])
    for (low, color_a), (high, color_b) in zip(stops, stops[1:]):
        if value <= high:
            part = (value - low) / (high - low)
            return tuple(round(a + part * (b-a)) for a, b in zip(rgb(color_a), rgb(color_b)))
    return rgb(stops[-1][1])


def draw_crystal(source):
    if source.size != (64, 64):
        raise ValueError("Expected the current 64×64 crystal facet atlas")
    colors = {pixel: quartz(pixel) for pixel in set(source.getdata())}
    result = Image.new("RGB", source.size)
    result.putdata([colors[pixel] for pixel in source.getdata()])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify both runtime PNGs")
    args = parser.parse_args()
    with Image.open(TEXTURES / "wreath_staff_body.png") as body:
        bark = draw_body(body.convert("RGBA"))
    with Image.open(TEXTURES / "wreath_staff_crystal.png") as gem:
        quartz_atlas = draw_crystal(gem.convert("RGB"))
    for path, texture in ((BODY, bark), (CRYSTAL, quartz_atlas)):
        if args.check:
            with Image.open(path) as actual:
                if (actual.size != texture.size or actual.mode != texture.mode
                        or actual.tobytes() != texture.tobytes()):
                    raise SystemExit(f"Stale texture: {path.name}")
        else:
            texture.save(path)
        print(f"{path.name}: {texture.width}×{texture.height} {texture.mode}")


if __name__ == "__main__":
    main()
