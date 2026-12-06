#!/usr/bin/env python3
"""Generate the Weave Staff Blank's 16x16 pixel icon and its preview."""

from pathlib import Path

from PIL import Image, ImageColor


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/irons_spells_addenda"
PREVIEWS = ROOT / "docs/preview"

# The transparent pixels around the weave core let the inventory slot show through.
SPRITE = (
    "...........smm..",
    "..........mLlVv.",
    ".........mS...a.",
    ".........l..c.Ss",
    ".........sm...l.",
    ".........#SmlmsS",
    "........#wbss..m",
    ".......mSb.....s",
    "......#wm.......",
    ".....#wh........",
    "....#db.........",
    "...smS..........",
    "..#wm...........",
    ".#wb............",
    ".dh.............",
    ".#..............",
)

PALETTE = {
    ".": "#00000000", "#": "#121620",
    "d": "#2B2A33", "w": "#4A4552", "b": "#726763", "h": "#A89B8F",  # wood
    "s": "#3E4B65", "m": "#687C9C", "S": "#93A7C1",                 # shaded silver
    "l": "#B9C4D4", "L": "#E3EDF3",                                  # lit silver
    "a": "#593F79", "v": "#8C6AE6", "V": "#D3AEF2",                 # amethyst
    "c": "#9CC8F0",                                                  # weave core
}


def make_icon() -> Image.Image:
    """Draw the inventory sprite at its native resolution."""
    if len(SPRITE) != 16 or any(len(row) != 16 for row in SPRITE):
        raise ValueError("The weave staff blank sprite must be 16x16")
    pigments = {key: ImageColor.getcolor(color, "RGBA") for key, color in PALETTE.items()}
    image = Image.new("RGBA", (16, 16))
    image.putdata([pigments[pixel] for row in SPRITE for pixel in row])
    return image


def main() -> None:
    icon = make_icon()
    icon.save(ASSETS / "textures/item/weave_staff_blank.png")
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    icon.resize((256, 256), Image.Resampling.NEAREST).save(
        PREVIEWS / "weave_staff_blank_icon.png")
    print("weave_staff_blank: generated 16x16 icon and preview")


if __name__ == "__main__":
    main()
