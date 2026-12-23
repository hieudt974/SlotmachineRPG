"""Simplified hero symbols for the slot reels, four style options: python build.py
A  heads      flat front-facing head, headgear + dot eyes, no body or weapon
B  objects    one signature object per hero
C  shadows    headgear only, the face is a dark void with glowing eyes
D  badges     coloured plaque per hero with a two-tone cream emblem
Every symbol is 48 x 48, the size of UI/Field/slot_cell. Nothing is written into the Unity project."""
import os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art/")
N, K = 48, 8
HEROES = "knight axe blade bow mage hook necro tink heal luck".split()
INK = "#1d1430"
R = {k: ["#" + c for c in v.split()] for k, v in dict(       # shade, base, light
    steel="7d8fc0 b9c9ea f1f7ff", iron="4d5684 7f8fc0 b9c9ea", blue="233a9c 2f62d9 5fa0ff", sky="1c86d6 35bdf7 c6f3ff",
    navy="2b2a55 454a86 6f78b8", violet="4a2080 7534b4 a45fe0", pink="a62a6c e2478f ff8dbb", red="a3203c dd3b45 ff7a66",
    green="1c6b40 35a04b 7bd05a", teal="135f5c 1f8a7c 4cc0a0", mint="12a070 3fe39a c8ffe0", gold="c9741c f8b62c ffe680",
    orange="c04a18 f27a26 ffae4a", brown="4f2a2a 7a4330 a8643c", wood="7a4028 b0673a d8925a", cream="d9b98c f7e6c2 fffbe8",
    white="b4bfe0 eef2ff ffffff", skin="e09a72 fbc99c ffe0bc", tan="a9663f cf8a58 e6a878", dark="7a4530 a5643f c08052",
    grey="7f9a8c a9c2ac cbdcc4", umber="33191c 54292a 7a4330", coal="2a2140 40345c 62548a", plum="4a2468 74389a a060c4").items()}
HALF = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
def shift(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape
    o[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return o
def grow(m, n=1):
    for _ in range(n): m = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    return m
def raster(draw):
    im = Image.new("L", (N * K, N * K)); draw(ImageDraw.Draw(im))
    return np.asarray(im, float).reshape(N, K, N, K).mean((1, 3)) >= 128
def poly(*p):
    p = list(zip(p[::2], p[1::2])); return raster(lambda d: d.polygon([(x * K, y * K) for x, y in p], 255))
def blob(*pts):
    """Closed smooth curve through the points, a third value of 1 keeps a corner sharp."""
    n, out = len(pts), []
    for i in range(n):
        a, b, c, e = (pts[(i + j) % n] for j in (-1, 0, 1, 2))
        t1 = (0, 0) if len(b) > 2 else ((c[0] - a[0]) / 2, (c[1] - a[1]) / 2)
        t2 = (0, 0) if len(c) > 2 else ((e[0] - b[0]) / 2, (e[1] - b[1]) / 2)
        for s in range(12):
            t = s / 12; h = (2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2)
            out += [h[0] * b[k] + h[1] * t1[k] + h[2] * c[k] + h[3] * t2[k] for k in (0, 1)]
    return poly(*out)
def oval(x, y, rx, ry=None):
    ry = ry or rx; return raster(lambda d: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=255))
def ring(x, y, r, w): return oval(x, y, r) & ~oval(x, y, r - w)
def box(x, y, w, h): return poly(x, y, x + w, y, x + w, y + h, x, y + h)
def bar(x0, y0, x1, y1, w):
    d = np.hypot(x1 - x0, y1 - y0); a, b = (y0 - y1) / d * w / 2, (x1 - x0) / d * w / 2
    return poly(x0 + a, y0 + b, x1 + a, y1 + b, x1 - a, y1 - b, x0 - a, y0 - b)
def flip(m): return m[:, ::-1]
def both(m): return m | flip(m)

class Icon:
    """Flat parts with a one pixel ink line, one shade on the lower right and one light on the upper left."""
    def __init__(s, mono=None): s.p = np.zeros((N, N, 4), np.uint8); s.mono = mono
    def fill(s, m, c): s.p[m] = rgb(c)
    def part(s, m, col, sh=2, hi=1, line=True):
        lo, mid, li = R[col]
        if s.mono:
            lo, mid, li = s.mono[1:4] if col not in s.mono[4] else (s.mono[2], s.mono[1], s.mono[1])
            hi = 0
        if line: s.fill(grow(m), s.mono[0] if s.mono else INK)
        s.fill(m, mid)
        if sh: s.fill(m & ~shift(m, -sh, -sh), lo)
        if hi: s.fill(m & ~shift(m, hi, hi) & shift(m, -1, -1), li)
        return s
    def on(s, m, c, clip=None):
        """Flat detail without a line."""
        s.fill(m if clip is None else m & clip, c)
    def done(s): return Image.fromarray(s.p)

# ------------------------------------------------------------------ heads (options A and C)
FACE = blob((12, 26), (13.5, 20), (24, 17), (34.5, 20), (36, 26), (34, 34), (24, 38.5), (14, 34))
EYES = both(box(17, 27, 3, 5))
def face(c, void, skin, glow, brow=None):
    if void:
        c.part(FACE, "coal", 0, 0); c.on(FACE, "#241838")
        c.on(grow(both(box(17, 27, 3, 4))), R[glow][0]); c.on(both(box(17, 27, 3, 4)), R[glow][1]); c.on(both(box(17, 27, 2, 2)), R[glow][2])
    else:
        c.part(FACE, skin, 2, 0); c.on(EYES, INK); c.on(box(17, 27, 1, 2) | box(28, 27, 1, 2), "#ffffff")
        if brow: c.on(both(poly(15, 23, 21, 25, 21, 27, 15, 25)), R[brow][0])

def h_knight(c, v):
    if not v: c.part(both(blob((11, 20), (9, 27), (11, 34), (15, 33), (16, 22))), "brown")
    face(c, v, "skin", "sky")
    c.part(blob((25, 9, 1), (17, 3), (8, 4), (4, 10, 1), (11, 11), (18, 15, 1)), "red")
    c.part(blob((11, 20, 1), (13, 11), (24, 6), (35, 11), (37, 20, 1)), "steel", 3)
    c.part(blob((4, 21), (12, 18), (24, 17), (36, 18), (44, 21), (37, 25), (24, 23.5), (11, 25)), "steel")
def h_axe(c, v):
    face(c, v, "skin", "orange", "orange")
    c.part(blob((9, 25, 1), (14, 30), (24, 31.5), (34, 30), (39, 25, 1), (39, 35), (32, 42), (24, 45), (16, 42), (9, 35)), "orange", 3)
    if not v: c.on(box(20, 35, 8, 2), R["brown"][0])
    c.part(blob((11, 18, 1), (12, 8), (24, 4), (36, 8), (37, 18, 1)), "teal", 3)
    m = blob((8, 17), (10, 14), (24, 13), (38, 14), (40, 17), (39, 22), (24, 21), (9, 22)); c.part(m, "cream")
def h_blade(c, v):
    c.part(blob((24, 3), (35, 7), (41, 18), (40, 32), (33, 41), (15, 41), (8, 32), (7, 18), (13, 7)), "violet", 3)
    face(c, v, "skin", "pink")
    if not v: c.part(blob((12, 25, 1), (13, 18), (24, 15), (35, 18), (36, 25, 1), (30, 22, 1), (27, 26, 1), (23, 22, 1), (18, 26, 1), (16, 22, 1)), "coal", 0)
    c.part(blob((8, 33, 1), (24, 35), (40, 33, 1), (39, 41), (24, 45), (9, 41)), "pink")
def h_bow(c, v):
    c.part(both(blob((14, 25, 1), (3, 21, 1), (8, 31), (14, 32, 1))), "coal" if v else "skin", 2, 0)
    if not v: c.part(both(blob((12, 20), (9, 27), (12, 36), (16, 35), (17, 22))), "orange")
    face(c, v, "skin", "green")
    if not v: c.part(blob((13, 24, 1), (14, 17), (34, 17), (35, 24, 1), (27, 21), (22, 25, 1)), "orange", 0)
    c.part(blob((30, 14, 1), (33, 5), (42, 2, 1), (42, 10), (36, 17, 1)), "red")
    c.part(blob((10, 21, 1), (14, 9), (25, 5), (34, 9), (38, 21, 1), (24, 17)), "green", 3)
    c.part(blob((6, 22), (14, 17), (24, 15.5), (34, 17), (42, 22), (34, 22), (24, 20.5), (14, 22)), "green")
def wizard(c, col, band, d):
    f = (lambda m: m) if d > 0 else flip
    c.part(f(blob((12, 20, 1), (15, 10), (22, 3), (32, 2), (37, 8, 1), (31, 8), (33, 13), (36, 20, 1))), col, 3)
    c.part(f(blob((12, 20, 1), (13.5, 14.5, 1), (24, 13), (34, 14.5, 1), (36, 20, 1), (24, 18))), band, 1)
    c.part(blob((3, 22), (12, 18), (24, 17), (36, 18), (45, 22), (36, 25), (24, 23), (12, 25)), col)
def h_mage(c, v):
    if not v: c.part(both(blob((11, 20), (9, 27), (11, 34), (15, 33), (16, 22))), "brown")
    face(c, v, "skin", "gold"); wizard(c, "blue", "gold", 1)
def h_necro(c, v):
    c.part(both(blob((11, 20), (8, 29), (9, 40, 1), (16, 35), (16, 22))), "coal", 0)
    face(c, v, "grey", "mint")
    if not v: c.on(EYES, R["mint"][0]); c.on(both(box(18, 28, 1, 3)), INK)
    wizard(c, "navy", "mint", -1)
def h_hook(c, v):
    c.part(blob((37, 18, 1), (45, 17, 1), (42, 23), (45, 31, 1), (37, 27)), "red")
    face(c, v, "tan", "sky")
    c.part(blob((10, 24, 1), (12, 12), (24, 6), (36, 12), (38, 24, 1), (24, 19)), "red", 3)
    for x, y in ((17, 14), (25, 10), (31, 16), (23, 16)): c.on(box(x, y, 2, 2), "#ffffff")
    c.part(oval(13, 35, 2.5), "gold", 0, 0)
def h_tink(c, v):
    c.part(blob((9, 30, 1), (4, 23, 1), (9, 20, 1), (5, 12, 1), (13, 12, 1), (15, 3, 1), (23, 8, 1), (32, 2, 1), (34, 10, 1), (43, 9, 1), (39, 18, 1), (44, 23, 1), (39, 30, 1)), "orange", 3)
    if v: c.part(FACE, "coal", 0, 0); c.on(FACE, "#241838")
    else: face(c, v, "skin", "sky")
    y = 27 if v else 18
    c.part(box(10, y - 2, 28, 4), "brown", 1, 0)
    c.part(both(oval(17, y, 6)), "gold", 1); c.part(both(oval(17, y, 3.5)), "sky", 1, 0); c.on(box(15, y - 2, 2, 2) | box(29, y - 2, 2, 2), "#ffffff")
def h_heal(c, v):
    c.part(blob((24, 3), (36, 8), (41, 20), (41, 34), (43, 44, 1), (24, 42), (5, 44, 1), (7, 34), (7, 20), (12, 8)), "white", 3)
    m = blob((24, 11), (34, 15), (38, 25), (37, 36), (24, 41), (11, 36), (10, 25), (14, 15)); c.part(m, "sky", 0, 0)
    face(c, v, "tan", "gold")
    if not v: c.part(blob((12, 27, 1), (13, 18), (24, 15), (35, 18), (36, 27, 1), (32, 22), (24, 18, 1), (16, 22)), "umber", 0)
    c.part(poly(24, 3, 27, 7, 31, 10, 27, 13, 24, 17, 21, 13, 17, 10, 21, 7), "gold", 1)
def h_luck(c, v):
    if not v: c.part(both(blob((12, 18), (7, 25), (9, 35), (14, 36, 1), (16, 22))), "plum")
    face(c, v, "skin", "red")
    if not v:
        c.part(blob((12, 26, 1), (12, 17), (36, 17), (36, 26, 1), (31, 22), (25, 25, 1), (19, 22)), "plum", 0)
        c.on(box(23, 34, 5, 1) | box(27, 33, 1, 1), R["brown"][0])
    c.part(blob((7, 18), (8, 9), (20, 4), (34, 5), (41, 12), (40, 19), (24, 20)), "green", 3)
    c.part(blob((16, 19, 1), (28, 15), (42, 15), (46, 20), (36, 22), (26, 21)), "green")
    c.part(oval(23, 5, 2.5), "gold", 0, 0)

# ------------------------------------------------------------------ objects (options B and D)
def o_knight(c):
    m = blob((7, 8, 1), (24, 5), (41, 8, 1), (40, 25), (24, 44, 1), (8, 25)); c.part(m, "steel", 2)
    i = blob((11, 12, 1), (24, 9.5), (37, 12, 1), (36, 24), (24, 38.5, 1), (12, 24)); c.part(i, "blue", 3)
    c.on(box(21, 8, 6, 32) | box(8, 18, 32, 6), c.mono[2] if c.mono else R["cream"][1], i)
def o_axe(c):
    c.part(bar(24, 6, 24, 44, 5), "wood", 2)
    c.part(both(blob((23, 13, 1), (16, 13), (8, 5, 1), (4, 17), (8, 30, 1), (16, 22), (23, 22, 1))), "steel", 3)
    c.part(box(20, 11, 8, 13), "gold", 2)
def o_blade(c):
    c.part(poly(18, 25, 36, 7, 42, 5, 40, 11, 22, 29), "steel", 2); c.on(bar(21, 27, 39, 8, 1), c.mono[1] if c.mono else R["steel"][0])
    c.part(bar(18, 29, 8, 39, 6), "violet", 2)
    c.part(bar(11, 21, 26, 36, 5), "pink", 2); c.part(oval(8.5, 39, 4), "pink", 1)
def o_bow(c):
    m = blob((14, 3, 1), (29, 7), (38, 24), (29, 41), (14, 45, 1), (24, 38), (30, 24), (24, 10))
    c.on(box(13, 5, 2, 38), c.mono[2] if c.mono else INK); c.part(m, "green", 2); c.part(box(30, 19, 8, 10), "gold", 2)
    c.part(box(8, 22, 29, 4), "wood", 1, 0); c.part(poly(36, 16, 46, 24, 36, 32), "steel", 2)
    c.part(poly(3, 17, 9, 17, 14, 24, 9, 31, 3, 31, 7, 24), "red", 1)
def o_mage(c):
    c.part(box(21.5, 28, 5, 17), "wood", 2)
    c.part(both(blob((25, 34, 1), (16, 32), (8, 24), (7, 13), (12, 5, 1), (13, 14), (17, 23), (25, 27, 1))), "gold", 2)
    c.part(box(19, 31, 10, 4), "gold", 1)
    c.part(oval(24, 14, 9), "sky", 3)
    if not c.mono: c.on(oval(21, 11, 2.5), "#ffffff")
def o_hook(c):
    c.part(ring(24, 9, 6, 3), "steel", 1, 0); c.part(box(21.5, 14, 5, 28), "steel", 2)
    c.part(blob((5, 26, 1), (12, 26, 1), (14, 33), (24, 37), (34, 33), (36, 26, 1), (43, 26, 1), (39, 39), (24, 45), (9, 39)), "steel", 3)
    c.part(both(poly(3, 30, 8, 20, 15, 30)), "steel", 2); c.part(bar(12, 19, 36, 19, 5), "red", 2)
def o_necro(c):
    c.part(blob((15, 32, 1), (33, 32, 1), (32, 42), (24, 44), (16, 42)), "cream", 2)
    m = blob((24, 4), (38, 9), (42, 21), (37, 32), (24, 35), (11, 32), (6, 21), (10, 9)); c.part(m, "cream", 3)
    k = c.mono[0] if c.mono else INK
    e = both(blob((12, 21), (17, 17), (22, 21), (20, 27), (14, 27))); c.on(e, k); c.on(poly(24, 26, 27, 31, 21, 31), k)
    if not c.mono: c.on(both(box(15, 20, 4, 4)), R["mint"][1]); c.on(both(box(15, 20, 2, 2)), R["mint"][2])
    c.on(both(box(19, 38, 2, 6)), k); c.on(box(23, 38, 2, 6), k)
def o_tink(c):
    head = oval(34, 14, 11) & ~bar(33, 15, 46, 2, 8); c.part(head | bar(9, 39, 30, 18, 8), "iron", 3)
    c.part(bar(8, 40, 19, 29, 10), "orange", 3); c.on(oval(11.5, 36.5, 2), c.mono[0] if c.mono else INK)
def o_heal(c):
    c.part(box(21.5, 30, 5, 15), "gold", 2); c.part(ring(24, 19, 15, 4), "gold", 2)
    c.part(poly(24, 6, 28, 15, 37, 19, 28, 23, 24, 32, 20, 23, 11, 19, 20, 15), "white", 2)
def o_luck(c):
    th = np.radians(12); co, si = np.cos(th), np.sin(th)
    def rot(*p): return [(24 + x * co - y * si, 24 + x * si + y * co) for x, y in p]
    b = [(-13, -15), (-10, -18), (10, -18), (13, -15), (13, 15), (10, 18), (-10, 18), (-13, 15)]
    c.part(poly(*[v for p in rot(*b) for v in p]), "white", 2)
    h = [(0, 10, 1), (-9, 0), (-8, -7), (-3, -8), (0, -4, 1), (3, -8), (8, -7), (9, 0)]
    q = rot(*[p[:2] for p in h]); m = blob(*[t + tuple(p[2:]) for t, p in zip(q, h)])
    if c.mono: c.on(m, c.mono[0])
    else: c.part(m, "red", 2, 1, line=False)

# plaque colours of option D: dark, base, light
TILE = dict(knight="2b3f86 4a6fd0 7fa4f4", axe="7a2a1c b8492c e07a4a", blade="431c74 6f34ac 9d62d8", bow="175a38 2f9048 62bf5c",
            mage="0f5f9c 1f97dc 6accf8", hook="0d504f 178078 48b4a0", necro="28264c 464478 6f6ca4", tink="9a4a0c e07c1c fcb04a",
            heal="6e4408 b9820f f0bd3c", luck="861c48 cc2f66 f0709a")
def render():
    out = {k: {} for k in "ABCD"}
    for h in HEROES:
        for k in "AC":
            c = Icon(); globals()["h_" + h](c, k == "C"); out[k][h] = c.done()
        c = Icon(); globals()["o_" + h](c); out["B"][h] = c.done()
        out["D"][h] = emblem(h)
    return out
def emblem(h):
    """The object of option B redrawn at 3/4 scale in two tones, so the emblem keeps the same pixel grid."""
    global poly, oval
    p0, o0 = poly, oval; s = .78; f = lambda v: 24 + (v - 24) * s
    lo, mid, li = ("#" + x for x in TILE[h].split())
    second = () if h == "heal" else ("wood", "violet", "red", "blue", "orange", "gold")
    c = Icon((lo, "#e0c096", "#fff3d6", "#ffffff", second))
    poly = lambda *p: p0(*[f(v) for v in p]); oval = lambda x, y, rx, ry=None: o0(f(x), f(y), rx * s, (ry or rx) * s)
    try: globals()["o_" + h](c)
    finally: poly, oval = p0, o0
    t = Icon(); m = p0(4, 6, 6, 4, 42, 4, 44, 6, 44, 42, 42, 44, 6, 44, 4, 42)
    t.fill(grow(m), INK); t.fill(m, mid); t.fill(m & ~shift(m, 0, -2), lo); t.fill(m & ~shift(m, 0, 1), li)
    im = Image.fromarray(t.p); im.alpha_composite(Image.fromarray(c.p)); return im

if __name__ == "__main__":
    import sheets; sheets.main(render())
