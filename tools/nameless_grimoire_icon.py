"""Hand-pixelled inventory art for the closed Nameless Grimoire."""

from PIL import Image, ImageColor


# Iron's inventory books lie diagonally, with the near corner at (6, 11).
# The silk follows the long edge and folds over the short end of the pages.
SPRITE = (
    "................",
    "........ka#.....",
    "......kvvHGk....",
    "....kvpppMrGk...",
    "..kvvppMRpavvk..",
    "#HGpvMrpGHapvGk.",
    "#apMrpaGSedaGHa#",
    "#sRMpvaeddappGs.",
    "#siMpppaGavkswi.",
    "#ksMrvHGakswwivk",
    ".#ksMraGiwwipk##",
    "..#kswiwwipk##..",
    "...#kiwipk##....",
    "....#kpk##......",
    ".....###........",
    "................",
)

PALETTE = {
    ".": "#00000000", "#": "#0f0a14",
    "k": "#1e1b24", "p": "#2a1b3d", "v": "#4b2a6b",  # leather
    "a": "#a6771f", "G": "#d9a441", "H": "#f0c96a",  # gold
    "d": "#1e8f55", "e": "#2fbf71", "S": "#7fe3a8",  # emerald
    "r": "#87103e", "M": "#c2185b", "R": "#e91e63",  # silk
    "s": "#928475", "i": "#cfc7ba", "w": "#f2ede4",  # paper
}


def make_icon() -> Image.Image:
    """Return the inventory sprite at its native 16×16 resolution."""
    pigments = {key: ImageColor.getcolor(color, "RGBA") for key, color in PALETTE.items()}
    icon = Image.new("RGBA", (16, 16))
    icon.putdata([pigments[pixel] for row in SPRITE for pixel in row])
    return icon
