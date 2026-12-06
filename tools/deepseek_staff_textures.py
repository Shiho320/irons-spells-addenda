"""Native-texel islands for the Whale-Tide Staff's baked body and moving sapphire."""

import math

from PIL import Image, ImageDraw


# Exclusive pixel edges. The three front fluke regions share one continuous painting.
TILES = {
    "shaft_front": (0, 0, 8, 36), "shaft_plain": (8, 0, 16, 36),
    "lace_wrap": (16, 0, 24, 20), "lace_pleat": (52, 22, 64, 32),
    "ring": (24, 0, 40, 6), "ring_outer": (24, 6, 40, 9),
    "ring_inner": (24, 9, 40, 12), "navy": (24, 12, 40, 22),
    "streamer": (40, 0, 48, 20), "little_bow": (48, 0, 60, 8),
    "gold": (48, 8, 56, 15), "silver": (56, 8, 64, 15),
    "anchor": (48, 15, 56, 21), "ivory": (56, 15, 64, 21),
    "eyelet": (16, 22, 24, 30), "chain": (24, 22, 29, 36),
    "bell_mouth": (16, 30, 23, 36), "ribbon_hem": (52, 32, 60, 36),
    "blue_stone": (32, 24, 40, 32), "pommel": (40, 22, 52, 36),
    "fluke_root": (0, 36, 9, 52), "fluke_tip": (9, 36, 16, 52),
    "fluke_mid": (0, 52, 16, 64), "fluke_back_root": (16, 36, 25, 52),
    "fluke_back_tip": (25, 36, 32, 52), "fluke_back_mid": (16, 52, 32, 63),
    "fluke_tip_wall": (16, 63, 32, 64),
    "spiral": (32, 36, 64, 64),
}

# Right-hand lobe, measured outward from the staff axis. Each segment has its
# own depth; the same XY transform registers the painting to all three solids.
FLUKE_SEGMENTS = {
    # center X/Y/Z, width/height/depth, Z tilt
    "root": (1.07, 21.66, 8.01, 2.14, 3.76, 1.22, 0),
    "mid": (2.43, 22.35, 7.98, 2.96, 2.45, 1.14, 22.5),
    "tip": (3.765, 23.28, 7.96, 1.42, 3.44, 1.00, 0),
}

INK = "#1F2A44"
NAVY = "#232B4A"
WHALE_BLUE = "#A9C4E8"
BELLY = "#D9E6F5"
PEARL = "#F6F8FC"
LACE_SHADE = "#D8DEE9"
GOLD = "#C9A86A"
GILT = "#E6CE96"
SILVER = "#B9C4D4"
STEEL = "#7C8CA6"


def _tile(name, base):
    x1, y1, x2, y2 = TILES[name]
    return Image.new("RGBA", (x2 - x1, y2 - y1), base)


def _shaft(embroidered):
    image = _tile("shaft_plain", NAVY)
    d = ImageDraw.Draw(image)
    d.line((0, 0, 0, 35), fill="#1B243C")
    d.line([(2, 0), (2, 10), (3, 14), (3, 20), (2, 26), (2, 35)], fill="#34415F")
    d.line([(4, 1), (4, 8), (5, 12), (5, 22), (4, 28), (4, 34)], fill="#2C3854")
    d.line([(6, 0), (6, 8), (7, 13), (7, 19), (6, 27), (6, 35)], fill=INK)
    if embroidered:
        for cy in (4, 18, 32):
            for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                petal = GILT if dy < 0 else GOLD
                d.point((3 + dx, cy + dy), fill=petal)
                d.point((3 + 2 * dx, cy + dy), fill=GOLD)
                d.point((3 + dx, cy + 2 * dy), fill=petal)
            d.point((3, cy), fill="#FAECD1")
    return image


def _lace_wrap():
    image = _tile("lace_wrap", "#E9EFF6")
    d = ImageDraw.Draw(image)
    d.line((0, 0, 0, 19), fill="#C5D1E0")
    d.line((7, 0, 7, 19), fill=LACE_SHADE)
    for cy in (1, 7, 13):
        d.line([(1, cy + 2), (3, cy), (5, cy + 2), (3, cy + 4), (1, cy + 2)],
               fill=LACE_SHADE)
        d.point((3, cy + 2), fill="#B5C5D7")
        d.line([(4, cy + 1), (5, cy + 2), (4, cy + 3)], fill=PEARL)
        d.point((6, cy + 5), fill="#B5C5D7")
    d.line([(0, 17), (2, 19), (3, 19), (5, 17), (7, 19)], fill="#B6C5D4")
    d.line([(0, 16), (2, 18), (3, 18), (5, 16), (7, 18)], fill=PEARL)
    return image


def _lace_pleat():
    image = _tile("lace_pleat", PEARL)
    d = ImageDraw.Draw(image)
    d.polygon([(0, 0), (3, 0), (3, 2), (1, 6), (0, 7)], fill=LACE_SHADE)
    d.polygon([(6, 0), (8, 0), (10, 4), (11, 6), (9, 6), (7, 3)], fill="#E0E7F1")
    d.line([(5, 1), (6, 2), (6, 4)], fill="#E8EDF4")
    d.point((2, 6), fill="#AEBED2")
    d.point((5, 7), fill="#B6C6D9")
    d.point((8, 6), fill="#C0CDE0")
    hem = [6, 7, 8, 8, 9, 9, 9, 9, 8, 8, 7, 6]
    for x, y in enumerate(hem):
        d.line((x, y, x, 9), fill=LACE_SHADE)
        d.point((x, y), fill=GOLD if x in (0, 1, 10, 11) else GILT)
    return image


def _bow(small):
    dark, body, fold, light = (
        ("#3B527B", "#6784AE", "#7E9BD0", "#ABC1DE") if small
        else ("#182239", "#25314D", "#35415F", "#475373")
    )
    name = "little_bow" if small else "navy"
    image = _tile(name, body)
    w, h = image.size
    d = ImageDraw.Draw(image)
    # U runs from the pinched knot into the broad folded loop.
    d.polygon([(0, h // 2), (w // 2, 1), (w - 2, 0), (w - 4, 3)], fill=fold)
    d.polygon([(0, h // 2), (w - 5, h // 2 - 1), (w - 1, 3),
               (w - 2, h // 2 + 1), (w // 2, h // 2 + 2)], fill=dark)
    d.line([(2, h // 2), (w // 2, 2), (w - 4, 1)], fill=light)
    d.line([(3, h // 2 + 1), (w // 2, h - 3), (w - 3, h - 2)], fill=fold)
    d.line((w - 1, 1, w - 1, h - 2), fill=dark)
    d.line([(1, h - 2), (4, h - 2), (5, h - 1), (w - 2, h - 1)], fill=GOLD)
    return image


def _streamer():
    image = _tile("streamer", "#28334F")
    d = ImageDraw.Draw(image)
    d.line([(0, 0), (0, 11), (1, 14), (1, 19)], fill=INK)
    d.polygon([(2, 0), (5, 0), (4, 6), (2, 10), (2, 17), (1, 12)], fill="#3C4866")
    d.polygon([(6, 0), (7, 0), (7, 19), (4, 15), (5, 8)], fill="#202A42")
    for x, edge in enumerate((19, 18, 17, 15, 15, 17, 18, 19)):
        if edge < 19:
            d.line((x, edge + 1, x, 19), fill=(0, 0, 0, 0))
        d.point((x, edge), fill=GILT if x in (1, 2, 5) else GOLD)
    return image


def _metal(name, colors):
    shade, base, face, glint = colors
    image = _tile(name, base)
    w, h = image.size
    d = ImageDraw.Draw(image)
    d.polygon([(1, 0), (5, 0), (3, h - 2), (1, h - 2)], fill=face)
    d.line((1, 0, w - 2, 0), fill=glint)
    d.line((1, 1, 1, h - 3), fill=glint)
    d.line((w - 1, 1, w - 1, h - 1), fill=shade)
    d.line((0, h - 1, w - 1, h - 1), fill=shade)
    return image


def _eyelet():
    image = _tile("eyelet", (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.ellipse((0, 0, 7, 7), outline="#917A57", width=2)
    d.arc((0, 0, 7, 7), 120, 310, fill=GILT)
    d.arc((1, 1, 6, 6), 318, 100, fill=GOLD)
    return image


def _chain():
    image = _tile("chain", (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    for y in (0, 7):
        d.ellipse((0, y, 4, y + 5), outline=STEEL)
        d.line([(0, y + 3), (0, y + 2), (1, y + 1), (2, y + 1)], fill="#E0EAF2")
        d.line((2, y + 5, 2, y + 6), fill=GOLD)
    return image


def _bell_mouth():
    image = _tile("bell_mouth", STEEL)
    d = ImageDraw.Draw(image)
    d.ellipse((0, 0, 6, 5), fill=SILVER)
    d.ellipse((1, 1, 5, 4), fill="#556882")
    d.line((2, 1, 4, 1), fill=INK)
    d.line((2, 5, 4, 5), fill="#E0EAF2")
    return image


def _fluke(part, reverse):
    image = _tile(("fluke_back_" if reverse else "fluke_") + part, "#303C5B" if reverse else NAVY)
    cx, cy, _, width, height, _, tilt = FLUKE_SEGMENTS[part]
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def pixels(line):
        result = []
        for x, y in line:
            dx, dy = x - cx, y - cy
            u = .5 + (c * dx + s * dy) / width
            v = .5 - (-s * dx + c * dy) / height
            result.append((round(u * image.width - .5), round(v * image.height - .5)))
        return result

    # Model-space contours continue through the laps between the three UV islands.
    leading = [(0, 22.10), (.34, 22.70), (.82, 23.12), (1.42, 23.42), (2.17, 23.55),
               (2.86, 23.61), (3.48, 23.81), (3.88, 24.14), (4.15, 24.57), (4.34, 25)]
    trailing = [(0, 19.82), (.44, 19.86), (.91, 20.22), (1.42, 20.58), (2.18, 20.87),
                (2.82, 21.14), (3.30, 21.54), (3.72, 22.08), (4.06, 22.70), (4.32, 23.45),
                (4.46, 24.28), (4.43, 24.94)]
    belly = [(0, 19.82), (.48, 20.09), (1.10, 20.73), (1.80, 21.25), (2.49, 21.69),
             (3.13, 22.18), (3.65, 22.77), (4.03, 23.42), (4.32, 24.20), (4.37, 24.83)]
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon(pixels(leading + trailing[::-1]), fill=255)
    d = ImageDraw.Draw(image)
    d.polygon(pixels([(.04, 22.01), (.48, 22.68), (1.09, 23.15), (2.12, 23.47),
                      (3.03, 23.55), (3.89, 24.08), (3.18, 23.36), (2.13, 23.13),
                      (1.12, 22.67), (.51, 22.10)]), fill="#414E6D" if reverse else "#343F5D")
    d.polygon(pixels([(.29, 20.05), (1.17, 20.72), (2.15, 21.49), (3.09, 22.40),
                      (3.98, 23.78), (3.68, 23.10), (3.11, 22.14), (2.32, 21.39),
                      (1.25, 20.66)]), fill="#424F6D" if reverse else "#354260")
    d.polygon(pixels(belly + trailing[::-1]), fill=BELLY if reverse else "#C7D9EB")
    d.line(pixels(belly), fill="#A2BAD5")
    d.line(pixels([(.48, 20.08), (1.25, 20.72), (2.10, 21.24), (2.76, 21.63),
                   (3.28, 22.15)]), fill="#F1F6FC")
    d.line(pixels([(2.63, 21.39), (3.22, 21.87), (3.69, 22.43), (4.12, 23.27)]), fill="#E9F3FE")
    d.line(pixels([(.86, 20.69), (1.44, 21.21), (1.94, 21.63), (2.30, 21.92)]), fill="#AEBFD4")
    d.line(pixels([(1.28, 20.61), (1.73, 20.81), (2.10, 20.98)]), fill="#D1BE97")
    d.line(pixels([(3.16, 21.53), (3.49, 21.88), (3.77, 22.29)]), fill="#CAB997")
    d.line(pixels(trailing), fill="#849BB9")
    image.putalpha(mask)
    return image


def _spiral():
    image = _tile("spiral", PEARL)
    bands = ("#7896BC", "#90ACD2", "#A9C7E8", "#B6CEE8", "#E1E9F1",
             "#F2F4F8", "#F6F8FC", "#D1DFED")
    colors = [tuple(bytes.fromhex(c[1:])) + (255,) for c in bands]
    w, h = image.size
    image.putdata([colors[(y + x // 2) % 8] for y in range(h) for x in range(w)])
    return image


def _pommel():
    image = _tile("pommel", "#2A3550")
    d = ImageDraw.Draw(image)
    d.polygon([(0, 1), (5, 0), (3, 5), (1, 7)], fill="#52678C")
    d.polygon([(5, 0), (9, 1), (8, 4), (5, 6), (3, 5)], fill="#6C82B8")
    d.polygon([(3, 5), (5, 6), (5, 12), (1, 7)], fill="#45577E")
    d.polygon([(5, 6), (8, 4), (10, 5), (6, 12), (5, 13)], fill="#3E4A78")
    d.polygon([(10, 2), (11, 1), (11, 11), (6, 13), (9, 7)], fill="#1F2941")
    d.line([(2, 3), (3, 2), (4, 2)], fill="#9AAECF")
    return image


def make_gem_texture():
    """The mesh projects onto 14 front columns. The final pair feed its dark facets."""
    image = Image.new("RGBA", (16, 16), "#294D86")
    d = ImageDraw.Draw(image)
    # The shoulders sit on the two model cross-sections; the table catches
    # the light on its upper left, with a much darker pavilion to the right.
    d.polygon([(7, 0), (0, 5), (6, 5)], fill="#5483C1")
    d.polygon([(7, 0), (6, 5), (13, 5)], fill="#2F5FA8")
    d.polygon([(0, 5), (3, 6), (4, 8), (0, 11)], fill="#3766A5")
    d.polygon([(0, 11), (4, 8), (6, 11), (7, 15)], fill="#4B77B8")
    d.polygon([(6, 11), (13, 11), (7, 15)], fill="#3968AE")
    d.polygon([(13, 5), (13, 11), (9, 9)], fill="#284D86")
    d.polygon([(7, 2), (10, 5), (8, 6), (5, 5)], fill="#4D7DC4")
    d.polygon([(5, 5), (8, 6), (8, 9), (6, 12), (3, 8)], fill="#6FA3E8")
    d.polygon([(8, 6), (10, 5), (11, 8), (9, 11), (6, 12)], fill="#497BC3")
    d.polygon([(9, 11), (12, 9), (11, 12), (7, 14)], fill="#5C8CCF")
    d.polygon([(2, 5), (4, 3), (5, 3), (4, 5)], fill="#A9C9FF")
    d.point((6, 12), fill="#729CD9")
    d.rectangle((14, 0, 15, 15), fill="#24477E")
    d.line((14, 0, 14, 6), fill="#31578C")
    d.line((15, 8, 15, 15), fill="#203C68")
    return image


def make_atlas():
    atlas = Image.new("RGBA", (64, 64))

    def put(name, tile):
        atlas.paste(tile, TILES[name][:2])

    put("shaft_front", _shaft(True))
    put("shaft_plain", _shaft(False))
    put("lace_wrap", _lace_wrap())
    put("lace_pleat", _lace_pleat())
    put("navy", _bow(False))
    put("little_bow", _bow(True))
    put("streamer", _streamer())
    hem = _tile("ribbon_hem", (0, 0, 0, 0))
    ImageDraw.Draw(hem).line((0, 0, 0, 3), fill=GOLD)
    ImageDraw.Draw(hem).line((7, 0, 7, 3), fill=GOLD)
    put("ribbon_hem", hem)
    put("gold", _metal("gold", ("#8F7959", GOLD, GILT, "#F4DFC0")))
    put("silver", _metal("silver", (STEEL, SILVER, "#D2DCE8", "#F0F5F9")))
    put("anchor", _metal("anchor", ("#697D99", "#A1B2C7", "#B9CBDC", "#E0EAF2")))
    put("ivory", _tile("ivory", "#E5EDF6"))
    put("eyelet", _eyelet())
    put("chain", _chain())
    put("bell_mouth", _bell_mouth())
    for name, bands in (
        ("ring", (WHALE_BLUE, "#8FAED8", "#7E9BD0", "#7E9BD0", "#718CB9", "#5C77A8")),
        ("ring_outer", ("#8DA9D2", WHALE_BLUE, "#9CB7DE")),
        ("ring_inner", ("#657FAE", "#5C77A8", "#4D668F")),
    ):
        tile = _tile(name, bands[0])
        d = ImageDraw.Draw(tile)
        for y, color in enumerate(bands):
            d.line((0, y, tile.width - 1, y), fill=color)
        put(name, tile)
    for part in FLUKE_SEGMENTS:
        put("fluke_" + part, _fluke(part, False))
        put("fluke_back_" + part, _fluke(part, True))
    wall = _tile("fluke_tip_wall", (0, 0, 0, 0))
    wall_draw = ImageDraw.Draw(wall)
    tip = _fluke("tip", False)
    for row in range(tip.height):
        if any(tip.getpixel((x, row))[3] for x in range(tip.width - 2, tip.width)):
            wall_draw.point((row, 0), fill="#72849F" if row < 2 else "#92A8C2")
    put("fluke_tip_wall", wall)
    put("pommel", _pommel())
    put("spiral", _spiral())
    stone = make_gem_texture().crop((0, 0, 14, 16)).resize((8, 8), Image.Resampling.NEAREST)
    put("blue_stone", stone)
    return atlas
