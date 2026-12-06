"""Hand-pixelled 64x64 skin for Iron's closed spell book (1.21.1)."""

from PIL import Image, ImageColor


# Leather shadow, hide and rubbed edge; antique foil, brass and polished gold;
# emerald facets; silk and its catching edge; old parchment, paper and ivory.
SWATCHES = {
    ".": "#1E1B24", "p": "#2A1B3D", "v": "#4B2A6B",
    "a": "#79533D", "g": "#A6771F", "G": "#D9A441", "H": "#F0C96A",
    "e": "#1E8F55", "E": "#2FBF71", "*": "#7FE3A8",
    "m": "#C2185B", "M": "#E91E63",
    "s": "#A39489", "i": "#CFC7BA", "I": "#F2EDE4",
}
PALETTE = {key: ImageColor.getcolor(value, "RGBA") for key, value in SWATCHES.items()}


def _tile(*rows: str) -> Image.Image:
    """Make a native-texel tile. Row strings are the editable pixel artwork."""
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("Grimoire tile has uneven rows")
    tile = Image.new("RGBA", (width, len(rows)))
    tile.putdata([PALETTE[swatch] for row in rows for swatch in row])
    return tile


def make_skin() -> Image.Image:
    """Return the packed RGBA atlas. Each painted rectangle uses native Iron's UVs."""
    atlas = Image.new("RGBA", (64, 64))

    # Work upright, spine at the left. The two exterior faces reuse this single
    # tile, with reversed U on the west board. The 7x10 cells share the faceted
    # cabochon, its gold bezel, a broken orbit of gilt marks and four mounts.
    cover = _tile(
        "HMvppgH",
        "gMvvpaG",
        "vmpaga.",
        "vmappva",
        "pma*Epa",
        "pmpEe.p",
        "pmapgpa",
        ".Mpaga.",
        "gmpapvg",
        "GmpppgH",
    )
    atlas.paste(cover.transpose(Image.Transpose.TRANSPOSE), (0, 9))

    # Paste-down lining inside each board. The narrow rim at the two short
    # ends uses the same bookmark column as the exterior and the page edges.
    lining = _tile(
        "gmpaaag", "pmpvppv", ".mppvpv", ".mppapp", ".mpppav",
        ".mppppv", ".mppapp", ".mppvpp", "pmpvppv", "gmpaaag",
    )
    atlas.paste(lining.transpose(Image.Transpose.TRANSPOSE), (11, 9))
    atlas.paste(_tile("gMvpvag").transpose(Image.Transpose.TRANSPOSE), (10, 9))
    atlas.paste(_tile("gmpvpag").transpose(Image.Transpose.TRANSPOSE), (21, 9))

    # Long rims: the outer spine strip is continuous across all three pieces.
    # Edge wear and two narrow brass bands follow the 10-texel binding.
    spine = _tile("Gg", "vp", "pp", "Gg", "pv", "vp", "pp", "ga", "vp", "gG")
    atlas.paste(spine, (10, 21))
    atlas.paste(_tile("GvvGpvpgpg").transpose(Image.Transpose.TRANSPOSE), (0, 16))
    atlas.paste(_tile("Ggpvppvvag").transpose(Image.Transpose.TRANSPOSE), (1, 16))
    atlas.paste(_tile("pp", "pp", "p.", "pp", "v.", "v.", "pp", "pp", "pp", "pp"), (12, 21))
    atlas.paste(_tile("gppavpppaggggppavpppaggG"), (0, 31))

    # Page block sides are only two texels thick. Offset the warmer leaf
    # shadows on the long fore edge to keep the edge legible at a distance.
    atlas.paste(_tile("II", "iI", "iI", "II", "Ii", "Ii", "iI", "II"), (22, 8))
    pages = _tile("siiiiisi", "iIIIIIIi", "iIIiiiII", "iIiiiIII", "siiiIIii")
    atlas.paste(pages, (12, 16))
    atlas.paste(pages.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (22, 16))
    # Both short faces show the silk bending over the board into the leaves.
    atlas.paste(_tile("mm", "iI", "II", "iI", "sI"), (20, 16))
    atlas.paste(_tile("Mm", "Ii", "II", "Ii", "Is"), (30, 16))
    # The concealed page/spine joint overlaps the lining UVs at y=9..15.
    atlas.paste(_tile("si"), (20, 8))
    return atlas
