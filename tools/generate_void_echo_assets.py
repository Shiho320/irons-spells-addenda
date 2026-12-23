#!/usr/bin/env python3
"""Generate the Void Echo's 16x16 item sprite and preview.

The chosen initial icon is candidate E supplied in
``docs/art/void_echo_candidates/void_echo_e.png`` (2026-12-19): a hollow
amethyst ring around a dark void core, with a mint-teal echo suspended inside.
The icon is ordinary ``item/generated`` art; the floating behaviour lives in
code.

Run:
    python tools/generate_void_echo_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
PREVIEWS = ROOT / "docs/preview"


# One character is one inventory pixel.  This is the semantic re-encoding of
# candidate E: a hollow amethyst ring (violet facets, lavender highlights and
# blue-grey inner rim) around the transparent void core, with the mint/teal
# echo floating in the middle.
ROWS = (
    "................",
    ".......K........",
    "......KWK.......",
    "...K..KpWK......",
    "..KLKKvpLEK..K..",
    "..KpLVTvVbKKLK..",
    "..KVpE....TEVK..",
    "...KT..E...bK...",
    "..KLE..Tt..TVK..",
    "..KpbT.t..EpK...",
    "...KvE...bVK....",
    "....KVTEEVK.....",
    ".....KVpvK......",
    "......KpK.......",
    ".......K........",
    "................",
)

PALETTE = {
    ".": "#00000000",
    "K": "#150C2B",  # deepest outline / void
    "v": "#332054",  # deep violet shadow
    "V": "#593485",  # violet shadow
    "p": "#9253C7",  # main amethyst colour
    "L": "#D391F6",  # lavender highlight
    "W": "#F5DDFF",  # brightest lavender-white tip
    "b": "#496588",  # blue-grey inner rim shade
    "t": "#388480",  # deep teal echo shadow
    "T": "#74CFBA",  # mint-teal echo
    "E": "#C3FFDF",  # pale mint echo highlight
}


def make_icon() -> Image.Image:
    if len(ROWS) != 16 or any(len(row) != 16 for row in ROWS):
        raise ValueError("The Void Echo sprite must be 16x16")
    pigments = {key: ImageColor.getcolor(color, "RGBA") for key, color in PALETTE.items()}
    image = Image.new("RGBA", (16, 16))
    image.putdata([pigments[pixel] for row in ROWS for pixel in row])
    return image


def make_model() -> str:
    return """{
  "parent": "minecraft:item/generated",
  "textures": {
    "layer0": "irons_spells_addenda:item/void_echo"
  }
}
"""


def main() -> None:
    (ASSETS / "textures/item").mkdir(parents=True, exist_ok=True)
    (ASSETS / "models/item").mkdir(parents=True, exist_ok=True)
    PREVIEWS.mkdir(parents=True, exist_ok=True)

    icon = make_icon()
    icon.save(ASSETS / "textures/item/void_echo.png")
    icon.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEWS / "void_echo_icon.png")
    (ASSETS / "models/item/void_echo.json").write_text(make_model(), encoding="utf-8")
    print("Void Echo: candidate E (hollow amethyst echo ring), item/generated model, preview in docs/preview")


if __name__ == "__main__":
    main()
