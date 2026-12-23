#!/usr/bin/env python3
"""Generate the two Holy Gold Ingot candidate sprites.

Candidate A ("Faceted Holy Light") was adopted as the shipped 1.1.1 icon;
candidate B remains an alternate. Both stay in docs/ and use a transparent
background; candidate A adds the amethyst-to-arcane-blue bevel sheen.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "art" / "holy_gold_ingot_candidates"

PALETTE = {
    "outline": (65, 37, 7, 255),      # #412507
    "deep": (119, 80, 15, 255),       # #77500f
    "shadow": (160, 102, 20, 255),    # #a06614
    "main": (198, 143, 37, 255),      # #c68f25
    "bright": (238, 190, 83, 255),    # #eebe53
    "pale": (255, 229, 148, 255),     # #ffe594
    "ivory": (255, 251, 236, 255),    # #fffbec
    "mid": (222, 171, 57, 255),
}

# Candidate B's cast ingot silhouette.
SHAPE = (
    "................",
    "................",
    "..........##....",
    ".......######...",
    "....#########...",
    ".##############.",
    "################",
    "################",
    "################",
    "###############.",
    "###############.",
    ".############...",
    "..#########.....",
    "...####.........",
    "................",
    "................",
)

# Candidate A follows the ingot in the recipe screenshot. The long bevel
# rises one row every three columns, with an ivory corner at (4, 9).
FACETED_ROWS = (
    "................",
    "................",
    "..........ss....",
    ".......sssbbd...",
    "....sssppppppd..",
    ".sssbppppppppbd.",
    "sippppppppppiipd",
    "sbippppppiiipmbd",
    "sbpippiiipbmmmbd",
    "sbpbiipnmmmmnbbd",
    "dnpbpnmmmmnbboo.",
    ".dnbpnmmnnooo...",
    "..dnbnnooo......",
    "...ddoo.........",
    "................",
    "................",
)

# (x, y, RGB run) over the gold base. Pearl highlights bridge the gold
# and violet, with the same reflected hues muted along the lower rim.
BEVEL_SHEEN = (
    (10, 4, "ffe69b ffe8a3 ffebae 7d541d"),
    (8,  5, "ffe79e ffe9a7 ffedb9 fff3d0 fffbec e3f2f3 775630"),
    (5,  6, "ffe69b ffe8a3 ffeaaf ffeec0 fff4d7 fffbec dceef9 bde5fb a5ddf6 a1d9ef 645055"),
    (1,  7, "f5c859 fffbec ffe69a ffe79e ffe9a7 ffeaba fff1cd fffbec "
            "e1e1fc bed9fb 9dd0f7 83c4f1 6db9eb 74bde6 554c62"),
    (1,  8, "f2c35a ffe594 fffbec ffeab1 ffe7ca f8deed e6cdf9 c9bbf7 "
            "a7b2f3 8fa9ef 78a3e9 679fe5 579be2 61a4de 494762"),
    (1,  9, "efbf53 ffe18d f9d583 fffbec eebde6 d49fea b492e5 9c8de6 "
            "888ce3 738cde 648bdd 5689db 568ed8 5d91d0 403d54"),
    (2, 10, "ffdc83 f3c178 f8cec9 e0a1d3 bc81de a374d9 8b71d5 7871d1 "
            "686fcb 687dd3 6887cf 3e3751 3c374b"),
    (2, 11, "e1ae41 efb572 e2a7b0 c681cd ac6fce 925dc4 8565c7 7c6ac7 443349 41344f 3e364e"),
    (3, 12, "e0a34c cd8e8b b16bbc a063c6 4e3441 493347 48334a"),
    (4, 13, "754524 5d3a32 55353c"),
)


def _cells(shape: tuple[str, ...] = SHAPE) -> set[tuple[int, int]]:
    return {
        (x, y)
        for y, row in enumerate(shape)
        for x, value in enumerate(row)
        if value != "."
    }


def _outline(cells: set[tuple[int, int]]) -> set[tuple[int, int]]:
    edge = set()
    for x, y in cells:
        if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            edge.add((x, y))
    return edge


def _new_sprite(
    color_at, shape: tuple[str, ...] = SHAPE
) -> list[list[tuple[int, int, int, int]]]:
    cells = _cells(shape)
    edge = _outline(cells)
    image = [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if (x, y) not in cells:
                continue
            key = "outline" if (x, y) in edge else color_at(x, y)
            image[y][x] = PALETTE[key]
    return image


def make_faceted_holy_light() -> list[list[tuple[int, int, int, int]]]:
    """Candidate A: pale gold with an iridescent amethyst-to-blue side."""
    colors = {
        ".": (0, 0, 0, 0),
        "o": PALETTE["outline"],
        "d": PALETTE["deep"],
        "s": PALETTE["shadow"],
        "m": PALETTE["main"],
        "n": PALETTE["mid"],
        "b": PALETTE["bright"],
        "p": PALETTE["pale"],
        "i": PALETTE["ivory"],
    }
    image = [[colors[cell] for cell in row] for row in FACETED_ROWS]
    for start, y, shades in BEVEL_SHEEN:
        for x, rgb in enumerate(shades.split(), start):
            image[y][x] = (*bytes.fromhex(rgb), 255)
    return image


def make_cast_band_holy_gold() -> list[list[tuple[int, int, int, int]]]:
    """Candidate B: flatter horizontal cast bands and a restrained ridge."""

    def color_at(x: int, y: int) -> str:
        # Broad bands make this treatment read as cast metal rather than a
        # single faceted flash.
        if y <= 4:
            return "pale"
        if y in (5, 6):
            return "main" if x >= 7 else "bright"
        if y in (7, 8):
            return "bright" if x < 9 else "main"
        if y == 9:
            return "mid"
        if y >= 11:
            return "shadow"
        return "main"

    image = _new_sprite(color_at)
    # A short milk-white ridge marks the upper-left cast edge without forming
    # a symbol or turning the material into a glowing object.
    for x, y in ((5, 5), (6, 5), (4, 6)):
        image[y][x] = PALETTE["ivory"]
    image[5][7] = PALETTE["pale"]
    return image


def _png_chunk(kind: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def save_png(path: Path, pixels: list[list[tuple[int, int, int, int]]]) -> None:
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(
        b"\x00" + b"".join(bytes(pixel) for pixel in row)
        for row in pixels
    )
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(raw, level=9))
        + _png_chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def nearest_preview(
    pixels: list[list[tuple[int, int, int, int]]], scale: int = 16
) -> list[list[tuple[int, int, int, int]]]:
    return [
        [pixels[y // scale][x // scale] for x in range(len(pixels[0]) * scale)]
        for y in range(len(pixels) * scale)
    ]


def save_candidate(name: str, image: list[list[tuple[int, int, int, int]]]) -> None:
    save_png(OUTPUT / f"{name}.png", image)
    save_png(OUTPUT / f"{name}_preview.png", nearest_preview(image))


def main() -> None:
    if any(
        len(shape) != 16 or any(len(row) != 16 for row in shape)
        for shape in (SHAPE, FACETED_ROWS)
    ):
        raise ValueError("Holy Gold Ingot candidate silhouettes must be 16x16")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    save_candidate("holy_gold_ingot_candidate_a", make_faceted_holy_light())
    save_candidate("holy_gold_ingot_candidate_b", make_cast_band_holy_gold())
    print(f"Wrote candidates to {OUTPUT}")


if __name__ == "__main__":
    main()
