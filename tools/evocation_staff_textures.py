"""Native-texel artwork for the grimoire staff. Box UVs use Minecraft's 16-unit grid."""

from PIL import Image, ImageDraw


# Pixel-edge rectangles; the caller can flip U/V when mapping an opposite face.
TILES = {
    "wood": (0, 0, 16, 32), "wrap": (16, 0, 32, 24),
    "ribbon": (32, 0, 40, 32), "spine": (40, 0, 48, 16),
    "iron": (40, 16, 48, 32), "arcane_dark": (16, 24, 32, 32),
    "silver": (48, 0, 64, 16), "gold": (48, 16, 64, 32),
    "cover": (0, 32, 16, 64), "cover_back": (16, 32, 32, 64),
    "gem": (32, 32, 48, 48), "arcane": (32, 48, 48, 64),
    "paper": (48, 32, 64, 48), "edges": (48, 48, 64, 56),
    "leather": (48, 56, 64, 64),
}


def tile_uv(key):
    return [edge / 4 for edge in TILES[key]]


def _diamond(draw, x, y, r, color):
    draw.line([(x, y-r), (x+r, y), (x, y+r), (x-r, y), (x, y-r)], fill=color)


def _metal(size, colors):
    """Bevelled metal stock: one broad lit plane with a narrower opposing return."""
    w, h = size
    deep, shadow, mid, light, gleam = colors
    tile = Image.new('RGBA', size, mid)
    d = ImageDraw.Draw(tile)
    d.rectangle((0, 0, 1, h-1), fill=shadow)
    d.line((2, 1, 2, h-3), fill=light)
    d.polygon([(3, 0), (w-4, 0), (4, h-1), (3, h-1)], fill=light)
    d.line((3, 0, w-3, 0), fill=gleam)
    d.line((0, 1, 1, 1), fill=light)
    d.line((w-3, 1, w-3, h-2), fill=shadow)
    d.line((w-2, 2, w-2, h-2), fill=deep)
    d.line((1, h-1, w-1, h-1), fill=deep)
    d.line((2, h-2, w-3, h-2), fill=shadow)
    return tile


def _cover(back):
    tile = Image.new('RGBA', (16, 32), '#302136')
    d = ImageDraw.Draw(tile)
    d.rectangle((0, 0, 15, 31), outline='#1E1B24')
    d.line([(1, 26), (1, 3), (3, 1), (13, 1)], fill='#79556B')
    d.line([(3, 29), (13, 29), (14, 28), (14, 4)], fill='#493247')
    for x,y in [(3,8),(10,5),(2,21),(9,26),(10,12),(5,24)]:
        d.line((x,y,x+2,y-1), fill='#4B3551')
    # A broken gold orbit around a star, shared with the closed grimoire's jacket.
    d.ellipse((2, 8, 13, 23), outline='#987240')
    d.arc((4, 11, 11, 20), 68, 272, fill='#BF934B')
    for x,y in [(6,7),(10,9),(13,13),(13,20),(7,24),(4,21),(2,16),(3,11)]:
        d.point((x,y), fill='#E2B967')
    d.line((8, 11, 8, 20), fill='#A6771F')
    _diamond(d, 8, 16, 3, '#D9A441')
    if back:
        _diamond(d, 8, 16, 1, '#F0C96A')
    else:
        d.polygon([(8,13),(10,15),(10,17),(8,19),(6,17),(6,15)], fill='#125D42')
        d.line((7,15,8,14), fill='#7FE3A8')
        d.line((7,16,8,17), fill='#2FBF71')
    for x,y,sx,sy in [(0,0,1,1),(15,0,-1,1),(0,31,1,-1),(15,31,-1,-1)]:
        d.polygon([(x,y),(x+5*sx,y),(x+4*sx,y+sy),(x+sx,y+4*sy),(x,y+6*sy)], fill='#A67739')
        d.line((x+sx,y+sy,x+3*sx,y+sy), fill='#F0C96A')
        d.point((x+sx,y+2*sy), fill='#D8AF67')
    return tile


def body_texture():
    atlas = Image.new('RGBA', (64, 64))
    for key, colors in {
        'arcane': ('#302741','#433961','#63578A','#8A7BC0','#C2B2E2'),
        'arcane_dark': ('#251F32','#3A2F50','#55476B','#706287','#A69ABB'),
        'iron': ('#251F2D','#3D3545','#54495F','#776B87','#A59CB4'),
        'silver': ('#303044','#4A5670','#6A7A9A','#94A4C1','#C9D4E3'),
        'gold': ('#68442B','#946333','#BC8841','#DDB35F','#F4D786'),
    }.items():
        x, y, u, v = TILES[key]
        tile = _metal((u-x, v-y), colors)
        if key == 'gold':
            d = ImageDraw.Draw(tile)
            d.line((1,4,14,4), fill='#F0C96A')
            d.line((1,12,14,12), fill='#9F7136')
            for cx in (3, 10):
                _diamond(d, cx, 8, 2, '#A4783C')
                d.point((cx,6), fill='#E4BF72')
        atlas.paste(tile,(x,y))

    wood = Image.new('RGBA', (16,32), '#3A2A20')
    d = ImageDraw.Draw(wood)
    for line, color in [([(0,0),(0,31)],'#241C18'), ([(2,0),(2,7),(3,10),(3,19),(2,23),(2,31)],'#604635'),
                        ([(4,0),(4,7),(6,12),(6,20),(4,25),(4,31)],'#4E3828'),
                        ([(9,0),(9,8),(8,12),(8,16),(10,20),(10,31)],'#261E1B'),
                        ([(11,0),(10,9),(9,13),(9,15),(11,19),(11,27)],'#5D4230'),
                        ([(14,0),(14,4),(13,9),(14,18),(14,31)],'#2C221C')]:
        d.line(line,fill=color)
    d.line([(4,12),(5,14),(5,17),(4,20)],fill='#2A201B')
    atlas.paste(wood, TILES['wood'][:2])
    wrap = Image.new('RGBA',(16,24))
    # Weft, overhanging lip and its shadow are continuous across a repeated wrap.
    wrap_bands = ['#2D2233','#493244','#77546D','#66475E','#56394E','#4A3246','#3D293D','#271D2C']
    for y in range(24):
        for x in range(16):
            wrap.putpixel((x,y), tuple(bytes.fromhex(wrap_bands[(y+x//2)%8][1:]))+(255,))
    d = ImageDraw.Draw(wrap)
    for x,y in [(1,9),(9,4),(6,23),(10,12),(3,16)]:
        d.line((x,y,x+2,y-1), fill='#99728C')
    atlas.paste(wrap,TILES['wrap'][:2])
    silk = Image.new('RGBA',(8,32),'#A51D52')
    d = ImageDraw.Draw(silk)
    d.line((0,0,0,31),fill='#6D2246')
    d.polygon([(1,0),(4,0),(3,8),(2,17),(2,25),(1,31)],fill='#C82B68')
    d.line([(3,1),(3,6),(2,11),(2,15)],fill='#E25082')
    d.polygon([(5,0),(7,0),(7,31),(4,31),(5,20),(6,16),(6,8)],fill='#7D2147')
    d.line([(6,20),(5,26),(5,31)],fill='#C2185B')
    atlas.paste(silk,TILES['ribbon'][:2])

    atlas.paste(_cover(False),TILES['cover'][:2])
    atlas.paste(_cover(True),TILES['cover_back'][:2])
    gem = Image.new('RGBA',(16,16),'#10583E')
    d = ImageDraw.Draw(gem)
    d.polygon([(0,5),(3,1),(10,0),(14,3),(12,5),(5,5),(3,11)], fill='#4CCD8B')
    d.polygon([(5,4),(11,3),(13,6),(10,11),(5,12),(3,9)], fill='#1E8F55')
    d.polygon([(6,5),(10,4),(11,6),(8,8),(5,9)], fill='#2FBF71')
    d.polygon([(0,7),(3,9),(5,13),(3,14),(0,11)], fill='#21916B')
    d.polygon([(11,11),(14,5),(15,5),(15,9),(12,14),(6,15)], fill='#2CA576')
    d.line([(2,5),(3,3),(6,2)], fill='#B5F5CE')
    d.line([(5,4),(8,3),(10,3)], fill='#7FE3A8')
    atlas.paste(gem,TILES['gem'][:2])
    d = ImageDraw.Draw(atlas)
    d.rectangle((40,0,47,15),fill='#3D2B41')
    d.line((41,0,41,15),fill='#705067')
    for h in (0,6,13):
        d.line((40,h,47,h),fill='#AE8851')
        d.line((40,h+1,47,h+1),fill='#533841')
    d.rectangle((48,32,63,47),fill='#E8D7B8')
    d.line((49,32,49,47),fill='#D7BE94')
    d.line((61,33,61,46),fill='#F4E7CD')
    d.line((51,34,58,34),fill='#DDCCAE')
    for y,c in enumerate(['#EEDCC0','#BD9C76','#DFCAAA','#F2E4C9','#CCAE89','#E6D4B3','#AF906F','#D5BD9D']):
        d.line((48,48+y,63,48+y),fill=c)
    d.line((53,49,58,49),fill='#CDAE88')
    d.rectangle((48,56,63,63),fill='#2E2138')
    d.line([(49,58),(53,58),(55,57),(60,57)], fill='#533951')
    d.line([(55,62),(58,60),(62,60)], fill='#432B44')
    return atlas


# Disconnected strokes for the tiny manuscript signs; these double as the
# punched silhouettes of the floating gold/verdigris seals on the same atlas.
SIGNS = (
    (((3,0),(5,2),(3,4),(1,2),(3,0)), ((3,4),(3,6),(4,5))),
    (((2,1),(4,1),(5,2),(4,3),(2,3),(1,4),(1,5),(3,6)), ((4,5),(5,5))),
    (((3,0),(3,4),(1,6)), ((1,2),(3,3),(5,1)), ((4,5),(5,6))),
    (((1,3),(3,1),(5,3),(3,5),(1,3)), ((0,5),(2,6)), ((5,1),(6,0))),
    (((1,1),(4,1),(5,2),(5,4),(3,6)), ((2,2),(2,4),(3,4))),
    (((1,2),(2,1),(3,2),(3,5),(4,6)), ((1,4),(5,4),(6,3))),
    (((3,0),(1,3),(3,5),(5,3),(3,0)), ((0,5),(1,6)), ((5,6),(6,5))),
    (((0,3),(2,1),(4,3),(6,1)), ((2,1),(2,5),(3,6),(5,5))),
)


def _folio(left, verso):
    """One upright 24 by 32 leaf. The shadow near the binding faces the gutter."""
    tile = Image.new('RGBA',(24,32), '#EDE1CA' if verso else '#F2E7D1')
    d = ImageDraw.Draw(tile)
    def margin(distance):
        return 23-distance if left else distance

    for distance,color in enumerate(('#B99D7C','#CCB591','#DFCBAB','#E7D6B9')):
        x = margin(distance)
        d.line((x,0,x,31),fill=color)
    fore = margin(23)
    d.line((fore,1,fore,30),fill='#CEB998')
    d.line((3,0,19,0),fill='#FAF0DA')
    d.line((3,31,19,31),fill='#D5BC96')
    # Temper the broad parchment with a few warm, connected marks. The empty
    # paper lets the lines of the two facing pages stay legible in the GUI.
    for x,y in ([(6,3),(18,12),(5,26),(10,29)] if left else [(6,28),(17,7),(12,2),(15,25)]):
        d.line((x,y,x+2,y), fill='#E7D6B8')
    rich, foil, lit = ('#AD8552','#D0AC68','#EDD39C') if verso else ('#9E6930','#C99846','#FFE3A1')
    # The outside corners have gilt triangular mounts and a small chased notch.
    for y, dy in [(0,1),(31,-1)]:
        def point(out,down):
            return (margin(23-out),y+dy*down)
        d.polygon([point(0,0),point(5,0),point(4,1),point(2,2),point(0,5)],fill=foil)
        d.line([point(0,1),point(1,1),point(1,0),point(3,0)],fill=lit)
        d.point(point(1,3),fill=rich)

    def sign(x,y,index):
        # Compress a full seal to four texels of handwriting.
        for stroke in SIGNS[index]:
            d.line([(x+u//2,y+v//2) for u,v in stroke],fill=rich)
        d.point((x+1,y),fill=foil)

    if left:
        # An illuminated initial with an empty trefoil centre and star point.
        d.line([(4,5),(5,4),(11,4),(12,5),(12,11),(11,12),(5,12),(4,11),(4,5)],fill=foil)
        d.line([(6,9),(8,6),(10,9),(8,10),(6,9)],fill=rich)
        d.point((8,7),fill=lit)
        d.line((14,6,17,6),fill=foil)
        d.line((14,9,16,9),fill=rich)
        rows = ((15,(1,4,6)), (20,(7,2,3)), (25,(0,5)))
        columns = (4,9,15)
    else:
        # Opposing page opens with a brass astrolabe: open orbit, meridian,
        # polar star and two satellite ticks. Nothing encodes Latin text.
        d.arc((9,4,17,12),196,138,fill=foil)
        d.line([(8,10),(10,10),(15,7),(18,7)], fill=rich)
        _diamond(d,13,8,2,foil)
        d.point((13,7),fill=lit)
        d.point((11,3),fill=rich)
        rows = ((15,(6,1,7)), (20,(4,3)), (25,(2,0,5)))
        columns = (5,11,16)
    if verso:
        rows = (rows[0],rows[2])
    for y, glyphs in rows:
        for i, glyph in enumerate(glyphs):
            sign(columns[i],y+(i%2),glyph)
    return tile


def pages_texture():
    atlas = Image.new('RGBA',(64,64))
    for left,x in ((True,0),(False,24)):
        for verso,y in ((False,0),(True,32)):
            atlas.paste(_folio(left,verso),(x,y))
    for index, strokes in enumerate(SIGNS):
        tile=Image.new('RGBA',(8,8))
        d=ImageDraw.Draw(tile)
        green=index in (2,6)
        dark, mid, hot = ('#318D69','#67DCAB','#C3FFE6') if green else ('#B7803B','#F2CF77','#FFF2BE')
        for stroke in strokes:
            d.line([(x+1,y+1) for x,y in stroke],fill=dark)
        for stroke in strokes:
            d.line(stroke,fill=mid)
            d.point(stroke[0],fill=hot)
        atlas.paste(tile,(48+8*(index%2),8*(index//2)))
    link=Image.new('RGBA',(8,12))
    d=ImageDraw.Draw(link)
    contour=[(3,0),(4,0),(6,2),(6,8),(4,11),(2,11),(1,9),(1,3),(3,0)]
    d.line(contour,fill='#42394E',width=2)
    d.line([(2,8),(2,4),(3,2),(4,1)],fill='#9A8DA9')
    d.line([(5,2),(6,3),(6,5)],fill='#746582')
    d.line([(3,10),(4,10),(5,9)],fill='#93899F')
    d.point((3,2),fill='#C6BBD0')
    atlas.paste(link,(48,32))
    return atlas
