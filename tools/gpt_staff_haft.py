"""Wood, woven leather, silk bindings and the silver-tipped tail of the wyrm staff."""

from PIL import Image, ImageDraw


BRAID = (32, 36, 40, 64)
WOOD = (40, 36, 48, 64)
SILVER = (48, 36, 56, 44)
DARK_SILVER = (56, 36, 64, 44)
SILK = (48, 44, 64, 52)
SCALE = (48, 52, 56, 60)
TIP = (56, 52, 64, 64)


def _rows(atlas, rect, colors, pattern):
    left, top, right, bottom = rect
    assert len(pattern) == bottom - top and all(len(row) == right - left for row in pattern)
    palette = [bytes.fromhex(rgb + "ff") for rgb in colors.split()]
    data = b"".join(bytes(4) if mark == "." else palette[int(mark, 16)]
                    for row in pattern for mark in row)
    atlas.paste(Image.frombytes("RGBA", (right - left, bottom - top), data), (left, top))


def paint_haft(atlas):
    leather = "16141c 1e1b24 28232f 352e3c 443c4a 524859"
    plait = ("01323210", "10244321", "21035432", "32104543", "43210354", "34321024", "23432101",
             "12343210", "23453201", "34543012", "45430123", "54301234", "43012343", "20123432")
    _rows(atlas, BRAID, leather, plait * 2)

    wood = Image.new("RGBA", (8, 28), "#4A4058")
    draw = ImageDraw.Draw(wood)
    draw.line([(0, 0), (0, 27)], fill="#332D3E")
    draw.line([(7, 0), (7, 15), (6, 20), (6, 27)], fill="#3B3247")
    draw.line([(2, 0), (2, 7), (3, 13), (3, 21), (2, 27)], fill="#60546C")
    draw.line([(3, 0), (3, 7), (4, 14)], fill="#554A61")
    draw.line([(1, 15), (2, 19), (1, 26)], fill="#3D3449")
    draw.line([(5, 1), (5, 7), (6, 11), (6, 16)], fill="#453B50")
    atlas.paste(wood, WOOD[:2])

    silver = "657080 7c8ca6 97a2b2 b9c4d4 d4dce8 e3e8f0 f5f5fb"
    _rows(atlas, SILVER, silver, (
        "23455432", "34466643", "23455543", "12344432",
        "12344332", "12233321", "01222210", "12233221"))
    _rows(atlas, DARK_SILVER, silver, (
        "12233221", "22344322", "12333221", "01222210",
        "01122110", "00111100", "01111110", "11222211"))
    silk = Image.new("RGBA", (16, 8))
    stripes = [tuple(bytes.fromhex(rgb + "ff")) for rgb in ("aa9dbb", "d6ceeb", "f6f3fa", "ebe6f2")]
    silk.putdata([stripes[(y + x // 2) % 4] for y in range(8) for x in range(16)])
    atlas.paste(silk, SILK[:2])

    _rows(atlas, SCALE, "54475f 766783 9987ac b6a6d6 d1c1e6 e3dcf0", (
        "23344320", "34455420", "34454321", "34543321",
        "34432210", "23322110", "12211100", "01110000"))
    _rows(atlas, TIP, silver, (
        "...6....", "...65...", "..465...", "..454...",
        ".35643..", ".345432.", ".345432.", "23454321",
        "23454321", "23443221", "12343221", "12343221"))


def make_haft(box, face):
    def sleeve(name, low, high, width, depth, tile, **sides):
        return box(name, (8, (low + high) / 2, 8), (width, high - low, depth), tile, **sides)

    sides = ("south", "east", "north", "west")
    panels = {side: face(SILK, (i / 4, 0, (i + 1) / 4, 1)) for i, side in enumerate(sides)}
    elements = []
    # Separate bindings replace the wood at their heights. The grain continues
    # through the three exposed sections in the same model-space coordinates.
    for label, low, high in (("lower", -10.78, -8.95), ("middle", -7.43, -4.96),
                             ("upper", -3.44, -3.00)):
        uv = (0, (-3 - high) / 7.78, 1, (-3 - low) / 7.78)
        elements.append(sleeve("shaft_" + label, low, high, 1.70, 1.67, WOOD,
                               **{side: face(WOOD, uv) for side in sides}))
    elements.extend([
        sleeve("binding_lower", -8.95, -7.43, 1.77, 1.74, SILK, **panels),
        sleeve("binding_upper", -4.96, -3.44, 1.77, 1.74, SILK, **panels),
        sleeve("grip_lower_ferrule", -3.03, -2.72, 1.93, 1.89, SILVER),
        sleeve("braided_grip", -2.72, 5.43, 1.85, 1.85, BRAID),
        sleeve("grip_upper_ferrule", 5.43, 5.72, 1.96, 1.92, SILVER),
        sleeve("braided_neck", 5.72, 11.52, 1.54, 1.53, BRAID,
               **{side: face(BRAID, (0, 0, 1, .7143)) for side in sides}),
        sleeve("tail_ferrule", -10.90, -10.65, 1.80, 1.74, DARK_SILVER),
        box("hook_stem", (7.48, -12.05, 8), (1.16, 2.97, 1.36), WOOD, -22.5),
        box("hook_bend", (7.26, -13.86, 8.045), (1.05, 1.95, 1.21), WOOD, 45),
        box("hook_belly", (8.22, -14.72, 8.10), (1.62, .77, 1.06), WOOD,
            south=face(WOOD, turn=90), north=face(WOOD, turn=270)),
        box("hook_silver_return", (9.18, -14.10, 8.16), (.69, 1.77, .87), SILVER, -45),
        box("hook_silver_point", (9.57, -12.98, 8.18), (.53, 1.47, .63), TIP, 22.5,
            north=face(TIP, (1, 0, 0, 1)), east=face(TIP, (.35, 0, .61, 1)),
            west=face(TIP, (.35, 0, .61, 1)), up=face(TIP, (.41, 0, .49, .08)),
            down=face(SILVER)),
    ])
    for i, (x, y) in enumerate(((7.28, -11.12), (6.92, -11.97), (6.56, -12.82)), 1):
        elements.append(box(f"tail_scale_{i}", (x, y, 8.53), (.48, .54, .46), SCALE, 45))
    return elements
