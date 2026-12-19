"""Bake Pixelta.ttf (Blankids Studio, supplied by the project owner) into the atlases used by the
game's PixelLabel renderer.

Pixelta is drawn on a 30-unit grid (1000 units per em, capitals 22 grid pixels tall). Every glyph is
sampled back onto that grid, so one atlas cell = one font pixel. The atlas is then enlarged K times
(nearest) and shipped with mipmaps + bilinear filtering, which keeps pixel edges sharp at any scale.

Pixelta only has 89 characters (A-Z a-z 0-9 and basic punctuation); the symbols the game needs on
top of that (quotes, arrows, star, tick ...) are drawn here on the same grid.

usage: python bake_pixelta.py <Pixelta.ttf> <out_dir> [preview.png]
outputs: font_px.png / font_px_glyphs.txt (regular), font_pxb.png / font_pxb_glyphs.txt (bold)
"""
import sys
from PIL import Image, ImageDraw, ImageFont

TTF, OUT = sys.argv[1], sys.argv[2]
PREVIEW = sys.argv[3] if len(sys.argv) > 3 else None

G = 30            # font units per pixel
K = 4             # atlas texels per font pixel
CAP = 22          # capital height in font pixels
LINE = 34         # line height in font pixels
ASCENT = (LINE + CAP) // 2   # baseline position: capitals sit centred in the line box
DESCENT = LINE - ASCENT
PAD = 3           # empty font pixels between atlas cells (mip bleeding)
ATLAS_W = 256     # in font pixels

CHARS = ' !#%&()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[]_`abcdefghijklmnopqrstuvwxyz'

font = ImageFont.truetype(TTF, 1000)
OX, BASE = 300, 1200


def sample(ch):
    """-> (bitmap rows top-down as lists of 0/1, xo, top row above baseline, adv)"""
    im = Image.new("L", (1900, 1600), 0)
    ImageDraw.Draw(im).text((OX, BASE), ch, font=font, fill=255, anchor="ls")
    adv = font.getlength(ch)
    bb = im.getbbox()
    if not bb:
        return [], 0, 0, max(1, round(adv / G))
    x0, y0, x1, y1 = bb
    w = max(1, round((x1 - x0) / G))
    top = round((BASE - y0) / G)          # rows above the baseline
    bot = round((BASE - y1) / G)          # negative below the baseline
    px = im.load()
    rows = []
    for j in range(top - 1, bot - 1, -1):
        cy = int(BASE - (j + 0.5) * G)
        rows.append([1 if px[int(x0 + (i + 0.5) * G), cy] > 127 else 0 for i in range(w)])
    lsb = x0 - OX
    rsb = adv - (x1 - OX)
    xo = int(round(lsb / G - 0.01))
    gap = max(1, int(round(rsb / G - 0.01)))
    return rows, xo, top, xo + w + gap


def bitmap(rows_txt):
    return [[1 if c == '#' else 0 for c in r] for r in rows_txt]


def draw_glyph(w, h, fn):
    im = Image.new("1", (w, h), 0)
    fn(ImageDraw.Draw(im))
    px = im.load()
    return [[1 if px[x, y] else 0 for x in range(w)] for y in range(h)]


def trim(rows):
    while rows and not any(rows[0]): rows = rows[1:]
    while rows and not any(rows[-1]): rows = rows[:-1]
    return rows


glyphs = {}   # ch -> (rows, xo, top, adv)
for ch in CHARS:
    glyphs[ch] = sample(ch)

# ---- extra symbols on the same grid ------------------------------------------------------------
comma = glyphs[',']
c_rows = comma[0]
ch_h = len(c_rows)
glyphs["'"] = (c_rows, comma[1], CAP + 1, comma[3])
dq = [r + [0, 0] + r for r in c_rows]
glyphs['"'] = (dq, comma[1], CAP + 1, comma[1] + len(dq[0]) + 2)
glyphs['’'] = glyphs['‘'] = glyphs["'"]
glyphs['“'] = glyphs['”'] = glyphs['"']

hy = glyphs['-']
hy_h = len(hy[0])
for name, w in (('–', 12), ('—', 18)):
    glyphs[name] = ([[1] * w for _ in range(hy_h)], 1, hy[2], w + 2)

dot = glyphs['.']
dw = len(dot[0][0])
glyphs['…'] = ([r + [0, 0] + r + [0, 0] + r for r in dot[0]], dot[1], dot[2], dot[1] + 3 * dw + 4 + 2)

glyphs['|'] = ([[1, 1, 1] for _ in range(30)], 2, 25, 7)

# Pixelta's ';' is drawn like its ':' - rebuild it as the upper dot of ':' over a comma
col = glyphs[':']
upper = []
for r in col[0]:
    if not any(r): break
    upper.append(r)
cw = max(len(col[0][0]), len(c_rows[0]))
semi = [r + [0] * (cw - len(r)) for r in upper]
semi += [[0] * cw for _ in range(col[2] - len(upper) - comma[2])]
semi += [r + [0] * (cw - len(r)) for r in c_rows]
glyphs[';'] = (semi, col[1], col[2], col[1] + cw + 2)

def cross(d):
    for i in range(12):
        for t in range(-1, 3):
            x = i + t
            if 0 <= x < 12:
                d.point((x, i), 1); d.point((x, 11 - i), 1)
glyphs['×'] = (draw_glyph(12, 12, cross), 1, 15, 14)

glyphs['•'] = (draw_glyph(8, 8, lambda d: d.ellipse((0, 0, 7, 7), fill=1)), 2, 14, 12)
glyphs['°'] = (draw_glyph(8, 8, lambda d: d.ellipse((0, 0, 7, 7), outline=1, width=2)), 1, CAP + 1, 10)

def arrow_right(d):
    d.rectangle((0, 6, 12, 9), fill=1)
    d.polygon([(10, 0), (18, 7), (18, 8), (10, 15)], fill=1)
ar = draw_glyph(19, 16, arrow_right)
glyphs['→'] = (ar, 1, 18, 21)
glyphs['←'] = ([list(reversed(r)) for r in ar], 1, 18, 21)
up = [[ar[x][18 - y] for x in range(16)] for y in range(19)]      # rotate
glyphs['↑'] = (up, 1, 20, 18)
glyphs['↓'] = (list(reversed(up)), 1, 20, 18)

def star(d):
    import math
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 10.5 if i % 2 == 0 else 4.4
        pts.append((10 + r * math.cos(a), 10.5 + r * math.sin(a)))
    d.polygon(pts, fill=1)
glyphs['★'] = (trim(draw_glyph(21, 21, star)), 1, 21, 23)

def tick(d):
    d.line([(1, 10), (6, 15), (17, 2)], fill=1, width=4)
glyphs['✓'] = (trim(draw_glyph(19, 18, tick)), 1, 19, 21)

glyphs['~'] = (bitmap(["..####.....##",
                       ".#######..###",
                       "###..#######.",
                       "##.....####.."]), 1, 13, 15)
glyphs['^'] = (draw_glyph(13, 8, lambda d: d.line([(1, 7), (6, 1), (11, 7)], fill=1, width=3)), 1, CAP + 1, 15)
glyphs['\\'] = ([list(reversed(r)) for r in glyphs['/'][0]],) + glyphs['/'][1:]
glyphs['$'] = None   # not drawn
del glyphs['$']
glyphs['{'] = glyphs['(']; glyphs['}'] = glyphs[')']


def bolden(g):
    rows, xo, top, adv = g
    if not rows: return g
    out = []
    for r in rows:
        n = r + [0]
        for i, v in enumerate(r):
            if v: n[i + 1] = 1
        out.append(n)
    return out, xo, top, adv + 1


def bake(name, table):
    order = sorted(table.keys(), key=ord)
    x = y = PAD; rowh = 0; pos = {}
    for ch in order:
        rows = table[ch][0]
        h = len(rows); w = len(rows[0]) if rows else 0
        if x + w + PAD > ATLAS_W: x = PAD; y += rowh + PAD; rowh = 0
        pos[ch] = (x, y); x += w + PAD; rowh = max(rowh, h)
    H = 64
    while H < y + rowh + PAD: H *= 2
    small = Image.new("L", (ATLAS_W, H), 0)
    px = small.load()
    lines = [f"{CAP} {ASCENT} {DESCENT} {LINE} {K}"]
    for ch in order:
        rows, xo, top, adv = table[ch]
        gx, gy = pos[ch]
        h = len(rows); w = len(rows[0]) if rows else 0
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v: px[gx + i, gy + j] = 255
        lines.append(f"{ord(ch)} {gx} {gy} {w} {h} {xo} {ASCENT - top} {adv}")
    big = small.resize((ATLAS_W * K, H * K), Image.NEAREST)
    white = Image.new("L", big.size, 255)
    Image.merge("RGBA", (white, white, white, big)).save(f"{OUT}/{name}.png")
    open(f"{OUT}/{name}_glyphs.txt", "w", encoding="ascii", newline="\n").write("\n".join(lines) + "\n")
    print(name, len(order), "glyphs, atlas", big.size)
    return small, pos


regular = glyphs
bold = {ch: bolden(g) for ch, g in glyphs.items()}
atlas_r, pos_r = bake("font_px", regular)
atlas_b, pos_b = bake("font_pxb", bold)

tops = {ch: g[2] for ch, g in glyphs.items() if g[0]}
print("tallest:", sorted(((t, c) for c, t in tops.items()), reverse=True)[:8])
print("deepest:", sorted(((g[2] - len(g[0]), c) for c, g in glyphs.items() if g[0]))[:8])

if PREVIEW:
    def text(table, atlas, pos, s, u, col, bg):
        """render at u canvas units per font pixel (device = 1080 wide), supersampled like the GPU would"""
        w = sum(table[c][3] for c in s if c in table) + 4
        hi = Image.new("L", (w * K, (LINE + 8) * K), 0)
        pen = 2
        for c in s:
            if c not in table: continue
            rows, xo, top, adv = table[c]
            if rows:
                gx, gy = pos[c]
                cell = atlas.crop((gx, gy, gx + len(rows[0]), gy + len(rows))).resize((len(rows[0]) * K, len(rows) * K), Image.NEAREST)
                hi.paste(cell, ((pen + xo) * K, (4 + ASCENT - top) * K))
            pen += adv
        out = hi.resize((max(1, round(w * u)), max(1, round((LINE + 8) * u))), Image.BOX if u < K else Image.NEAREST)
        im = Image.new("RGB", out.size, bg)
        im.paste(Image.new("RGB", out.size, col), (0, 0), out)
        return im
    rows = [
        (regular, atlas_r, pos_r, "Prism Caster [Squire]  ATK 495  HP 1485  Nudge: FREE", 1.0),
        (bold, atlas_b, pos_b, "Prism Caster [Squire]  ATK 495  HP 1485  Nudge: FREE", 1.0),
        (regular, atlas_r, pos_r, "Clear 10 waves - Don't let the wall fall! \"Quest\" 20/100", 1.0),
        (regular, atlas_r, pos_r, "Recommended power: 174   Your team: 227  ×3 → ★ ✓ • …", 1.5),
        (bold, atlas_b, pos_b, "Summon  Heroes  Campaign  Quests", 1.5),
        (bold, atlas_b, pos_b, "SPIN   BATTLE   CLAIM   x10", 2.0),
        (bold, atlas_b, pos_b, "CAMP 4  VICTORY!", 2.5),
        (bold, atlas_b, pos_b, "Pick 1 card", 3.5),
        (regular, atlas_r, pos_r, "abcdefghijklmnopqrstuvwxyz 0123456789 !?#%&()*+,-./:;<=>@[]_", 1.0),
        (regular, atlas_r, pos_r, "ABCDEFGHIJKLMNOPQRSTUVWXYZ ' \" | ~ ^ \\ – — ° ← ↑ ↓", 1.0),
        (regular, atlas_r, pos_r, "Half-size preview (540 px wide Game view): Heroes fight on their own.", 0.5),
        (bold, atlas_b, pos_b, "Half-size preview (540 px wide Game view): Heroes fight on their own.", 0.5),
    ]
    ims = [text(t, a, p, s, u, (255, 244, 214), (38, 43, 68)) for t, a, p, s, u in rows]
    sheet = Image.new("RGB", (max(i.width for i in ims) + 20, sum(i.height for i in ims) + 20), (38, 43, 68))
    y = 10
    for i in ims:
        sheet.paste(i, (10, y)); y += i.height
    sheet.save(PREVIEW)
    print("preview", sheet.size)
