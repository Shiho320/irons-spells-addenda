#!/usr/bin/env python3
"""Generate the 0.4.1 High Seal item sprite.

Design reference: ``docs/art/evocation_staff/reference_high_seal_art.jpg`` — an
octagonal black-stone seal with a thick gold rim, gold illager-style runes, a
large faceted emerald at the centre, a small green gem to the right, and a
faceted purple crown/loop at the top, joined by gold fittings.

The item itself stays a normal 16x16 ``item/generated`` item; this script only
draws the icon.  Run:
    python tools/generate_high_seal_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "irons_spells_addenda"
TEXTURE_DIR = ASSETS / "textures" / "item"
MODEL_DIR = ASSETS / "models" / "item"
PREVIEW_DIR = ROOT / "docs" / "preview"

# Each character is one inventory pixel. The empty cells inside the clasp
# are transparent just like the background. Light falls from the upper left.
ROWS = (
    "......vVVp......",
    ".....QVddVp.....",
    ".....Vq..vp.....",
    "......vQvp......",
    ".....g.LnGg.....",
    "...aYLHHLLGga...",
    "..aHLisSrsnLGa..",
    ".aYLsrsnsrsnLga.",
    ".aHsrKnmhesmSGa.",
    ".aLssnWhMenesGa.",
    ".aLsKshMMensKGa.",
    ".aLsKshMEesKsGa.",
    ".aGsnrneeSsKnba.",
    "..agGsKsrsKnba..",
    "...agLGGLGGba...",
    "....abggggba....",
)

# Purple clasp, antique gold, charcoal tablet, recessed engravings, emerald.
PALETTE = {
    "p": "#341C40", "d": "#472253", "v": "#61316F",
    "V": "#834699", "q": "#9152A5", "Q": "#B878C6",
    "a": "#443322", "b": "#69491F", "g": "#95702C", "G": "#BC9038",
    "L": "#DDB14A", "H": "#F0CA69", "Y": "#FFDF8C",
    "n": "#242328", "s": "#333238", "S": "#403E42", "i": "#555052",
    "K": "#A77E38", "r": "#78603B",
    "e": "#065637", "E": "#097844", "M": "#09A660",
    "m": "#189B59", "h": "#41D488", "W": "#91F1AB",
}


def make_icon() -> Image.Image:
    icon = Image.new("RGBA", (16, 16))
    for y, row in enumerate(ROWS):
        for x, symbol in enumerate(row):
            if symbol != ".":
                icon.putpixel((x, y), ImageColor.getcolor(PALETTE[symbol], "RGBA"))
    return icon


def make_model() -> str:
    return """{
  "parent": "minecraft:item/generated",
  "textures": {
    "layer0": "irons_spells_addenda:item/high_seal"
  }
}
"""


def main() -> None:
    TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    icon = make_icon()
    icon.save(TEXTURE_DIR / "high_seal.png")
    icon.resize((256, 256), Image.Resampling.NEAREST).save(PREVIEW_DIR / "high_seal_icon.png")
    (MODEL_DIR / "high_seal.json").write_text(make_model(), encoding="utf-8")
    print("High Seal: 16x16 octagonal seal icon, item/generated model, preview in docs/preview")


if __name__ == "__main__":
    main()
