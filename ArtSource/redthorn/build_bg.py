"""Backdrops: python build_bg.py [name...]. 360x800 art pixels (13.5 x 30 world units at 26.667 px per unit).

The ground is quiet: flat blobs, no ink. Only things that stand at the sides carry the ink outline, so units pop."""
import math, multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from forge import Forge, INK, RAMP, rgb, shifted, catmull

OUT = os.path.join(HERE, "..", "..", "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art", "Bg")
W, H = 360, 800
WALL = 707      # row of the wall line; the courtyard is below


def noise(rng, cx, cy=None, w=W, h=H):
    cy = cy or cx
    g = (rng.random((h // cy + 5, w // cx + 5)) * 255).astype(np.uint8)
    a = np.asarray(Image.fromarray(g).resize((g.shape[1] * cx, g.shape[0] * cy), Image.BICUBIC), np.float32)[cy:cy + h, cx:cx + w] / 255
    lo, hi = np.percentile(a, 2), np.percentile(a, 98)
    return np.clip((a - lo) / (hi - lo), 0, 1)


def fill(img, m, c):
    img[m] = rgb(c)


def stamp(img, spr, x, y):
    """Alpha-composite a Forge whose origin goes to (x, y)."""
    p = spr.px
    X, Y = int(x) - spr.ox, int(y) - spr.oy
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(img.shape[1], X + spr.w), min(img.shape[0], Y + spr.h)
    if x0 >= x1 or y0 >= y1:
        return
    q = p[y0 - Y:y1 - Y, x0 - X:x1 - X].astype(np.float32)
    a = q[..., 3:4] / 255
    img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - a) + q[..., :3] * a).round().astype(np.uint8)


def shade(img, x, y, rx, ry, k=.72):
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1
    img[m] = (img[m] * np.array([k, k, min(1, k + .1)])).astype(np.uint8)


# ---------------------------------------------------------------- props (origin = foot point)
def canopy(c, rng, cy, R, col, n=6, creases=True):
    lumps = [(0, cy, R * .72)]
    for i in range(n):
        a = i / n * 2 * math.pi + rng.random() * .5
        lumps.append((math.cos(a) * R * .58, cy + math.sin(a) * R * .46, R * (.4 + rng.random() * .12)))
    m = c.part([c.ell(x, y, r, r * .92) for x, y, r in lumps], col, sh=5)
    for x, y, r in lumps[1:]:
        if y < cy + R * .1 and x < R * .35:
            q = c.raster([c.ell(x - 1, y - 1, r * .72, r * .64)]) & ~c.raster([c.ell(x + 2, y + 2.4, r * .74, r * .68)]) & m
            c.put(q, RAMP[col][2])
        if creases and y > cy - R * .2:
            c.on(m, c.stroke_poly([(x - r * .5, y + r * .3), (x, y + r * .62), (x + r * .55, y + r * .28)], 1.6, 1.2), RAMP[col][0])
    return m


def tree(rng, R=22, col="leaf", trunk="bark", th=12, fruit=None):
    c = Forge(R * 3 + 12, R * 3 + th + 10, oy=R * 3 + th + 4)
    c.st([(-1, 0), (0, -th * .6), (0, -th - R * .5)], 9, 7, trunk, sh=2)
    c.st([(-4, 0), (-8, 2)], 4, 2, trunk, sh=0); c.st([(3, 0), (8, 1)], 4, 2, trunk, sh=0)
    m = canopy(c, rng, -th - R * .85, R, col)
    if fruit:
        for _ in range(6):
            a = rng.random() * 6.28; r = R * .7 * rng.random() ** .5
            c.el(math.cos(a) * r, -th - R * .8 + math.sin(a) * r * .8, 2.6, 2.6, fruit, ol=1, sh=1)
    return c


def bush(rng, R=13, col="moss", thorn=None, berry=None):
    c = Forge(R * 3 + 14, R * 3 + 8, oy=R * 2 + 12)
    if thorn:
        for a in (30, 62, 95, 128, 158):
            b = math.radians(a + rng.random() * 10); x, y = math.cos(b), -math.sin(b)
            c.pg([(x * R * .7 - y * 3.4, -R * .7 + y * R * .6 + x * 3.4), (x * R * 1.32, -R * .7 + y * R * 1.22), (x * R * .7 + y * 3.4, -R * .7 + y * R * .6 - x * 3.4)], thorn, sh=1)
    canopy(c, rng, -R * .72, R, col, 5)
    if berry:
        for _ in range(4): c.el((rng.random() - .5) * R * 1.3, -R * (.3 + rng.random() * .8), 2.2, 2.2, berry, ol=1, sh=1)
    return c


def mushroom(rng, s=1.0, cap="red", spot="cream", stem="bone", glow=None):
    c = Forge(int(54 * s) + 20, int(52 * s) + 20, oy=int(52 * s) + 14)
    if glow: c.on(None, [c.ell(0, -22 * s, 25 * s, 21 * s)], glow, a=50)
    with c.at(0, 0, 0, s, snap=False):
        c.sp([(-5, 0), (-3.4, -10), (-4, -20), (4, -20), (3.6, -10), (6, 0), (0, 1.4)], stem, sh=2)
        m = c.sp([(-19, -17), (-15, -28), (-4, -36), (7, -35), (17, -26), (19, -17), (10, -14), (-10, -14)], cap, sh=3)
        for x, y, r in ((-8, -26, 3.6), (4, -30, 3), (10, -21, 3.2), (-13, -19, 2)): c.del_(m, x, y, r, r * .85, RAMP[spot][1] if spot in RAMP else spot)
    return c


def rock(rng, R=11, col="steel", moss=None):
    c = Forge(R * 3 + 10, R * 3, oy=R * 2 + 6)
    p = [(-R, 0), (-R * 1.05, -R * .5), (-R * .5, -R * (1 + rng.random() * .3)), (R * .3, -R * 1.15), (R * .95, -R * .6), (R * 1.1, -1), (0, 2)]
    m = c.pg(p, col, sh=4)
    c.dpg(m, [(-R * .8, -R * .55), (-R * .4, -R * .95), (R * .2, -R), (-R * .3, -R * .6)], RAMP[col][2])
    c.dst(m, [(R * .1, -R * .5), (R * .35, -R * .2), (R * .25, 0)], 1.4, 1, RAMP[col][0])
    if moss: c.dsp(m, [(-R * .5, -R * 1.2), (R * .4, -R * 1.2), (R * .7, -R * .7), (R * .1, -R * .8), (-R * .3, -R * .65)], RAMP[moss][1])
    return c


def reeds(rng, col="moss", tip="brown", n=5):
    c = Forge(44, 60, oy=54)
    for i in range(n):
        x = (i - n / 2) * 4.6; L = 24 + rng.random() * 18; b = (i - n / 2) * 1.8
        c.st([(x, 0), (x + b * .4, -L * .5), (x + b, -L)], 2.2, 1.6, col, ol=1, sh=0)
        if i % 2 == 0: c.st([(x + b * .8, -L * .8), (x + b * 1.2, -L * 1.08)], 4.6, 4.6, tip, ol=1, sh=1)
    return c


def cactus(rng, s=1.0):
    c = Forge(int(48 * s) + 10, int(58 * s) + 10, oy=int(58 * s) + 6)
    with c.at(0, 0, 0, s, snap=False):
        c.st([(5, -16), (14, -17), (14, -28)], 7, 7, "leaf", sh=2); c.st([(-5, -12), (-14, -14), (-14, -23)], 7, 7, "leaf", sh=2)
        m = c.sp([(-7, 0), (-7.6, -24), (-5, -40), (0, -44), (5, -40), (7.6, -24), (7, 0)], "leaf", sh=3)
        for x in (-2.5, 2.5): c.dst(m, [(x, -40), (x * 1.2, -2)], 1.2, 1.2, RAMP["leaf"][0])
        c.el(0, -45, 4, 3.4, "pink", ol=1, sh=1)
    return c


def column(rng, h=44, broken=True):
    c = Forge(48, h + 26, oy=h + 16)
    c.pg([(-14, 2), (-14, -6), (14, -6), (14, 2)], "sand", sh=2)
    top = [(-10, -h), (-4, -h - 5), (1, -h + 2), (6, -h - 4), (10, -h + 3)] if broken else [(-10, -h), (10, -h)]
    m = c.pg([(-10, -6)] + top + [(10, -6)], "sand", sh=4)
    for x in (-5, 0, 5): c.dst(m, [(x, -h), (x, -6)], 1.4, 1.4, RAMP["sand"][0])
    c.dst(m, [(-11, -h * .55), (11, -h * .55)], 5, 5, RAMP["turq"][1]); c.dst(m, [(-11, -h * .55 + 3), (11, -h * .55 + 3)], 1.4, 1.4, RAMP["gold"][1])
    if not broken: c.pg([(-14, -h), (-14, -h - 8), (14, -h - 8), (14, -h)], "sand", sh=2)
    return c


def obelisk(rng):
    c = Forge(50, 100, oy=90)
    m = c.pg([(-13, 0), (-9, -66), (0, -78), (9, -66), (13, 0)], "sand", sh=5)
    c.dpg(m, [(-9, -66), (0, -78), (9, -66), (0, -62)], RAMP["gold"][1])
    for i, y in enumerate((-52, -40, -28, -16)):
        if i % 2: c.dst(m, [(-4, y), (4, y)], 2, 2, RAMP["turq"][1]); c.dst(m, [(0, y - 3), (0, y + 3)], 2, 2, RAMP["turq"][1])
        else: c.del_(m, 0, y, 4, 3, RAMP["turq"][1]); c.del_(m, 0, y, 1.6, 1.4, INK)
    return c


def deadtree(rng, s=1.0, col="plum", flip=1):
    c = Forge(int(80 * s) + 10, int(80 * s) + 10, oy=int(80 * s) + 4)
    with c.at(0, 0, 0, s * flip, s, snap=False):
        for p, a, b in (([(1, -34), (12, -46), (26, -48), (32, -60)], 6, 2), ([(0, -30), (-12, -44), (-24, -46), (-31, -56)], 6, 2), ([(1, -40), (4, -56), (-2, -70)], 7, 2.4), ([(12, -46), (17, -60)], 4, 2), ([(-14, -44), (-13, -57)], 4, 2)):
            c.st(p, a, b, col, sh=1)
        m = c.sp([(-11, 1, 1), (-6, -10), (-6, -28), (-4, -42), (5, -42), (6, -26), (7, -10), (14, 1, 1), (4, -1), (-3, -1)], col, sh=3)
        c.del_(m, 0, -20, 3, 4.4, INK); c.dot(-1, -22, 2, 2, "#ffd166")
    return c


def crystal(rng, col="arc"):
    c = Forge(46, 50, oy=42)
    c.on(None, [c.ell(0, -12, 20, 16)], RAMP[col][1], a=45)
    for x, h, w, r in ((-9, 17, 4, 18), (9, 21, 4.6, -16), (0, 32, 6, 0)):
        with c.at(x, 0, r):
            m = c.pg([(-w, 0), (-w, -h + 6), (0, -h), (w, -h + 6), (w, 0)], col, sh=3); c.dpg(m, [(-w, -h + 6), (0, -h), (0, -4), (-w + 1, -2)], RAMP[col][2], a=150)
    return c


def log(rng):
    c = Forge(64, 36, oy=28)
    c.st([(-20, -7), (18, -7)], 14, 14, "brown", sh=3, smooth=False) if False else c.part(c.stroke_poly([(-20, -7), (18, -7)], 14, 14, False), "brown", sh=3)
    c.el(20, -7, 6, 7, "tan", sh=1); c.st([(20, -10), (17, -7), (20, -4), (22, -7)], 1.2, 1.2, "brown", ol=0, sh=0)
    c.sp([(-18, -14), (-6, -17), (4, -13), (-4, -10), (-14, -10)], "moss", ol=1, sh=1)
    return c


def stump(rng):
    c = Forge(44, 36, oy=28)
    c.sp([(-13, 0, 1), (-9, -6), (-9, -14), (9, -14), (9, -6), (14, 0, 1), (0, 2)], "brown", sh=3); c.el(0, -14, 9, 4.4, "tan", sh=1); c.st([(-4, -14), (0, -16), (4, -14), (0, -12.6)], 1.2, 1.2, "brown", ol=0, sh=0)
    return c


# ---------------------------------------------------------------- battle grounds
def ground(rng, pal, path, seed_edge=.5):
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = rgb(pal["base"])
    yy, xx = np.mgrid[0:H, 0:W]
    a, b = noise(rng, 56, 40), noise(rng, 34, 24)
    side = np.clip((np.abs(xx - W / 2) - 112) / 68, 0, 1)
    f = a * .7 + b * .3
    lit = f > .66
    fill(img, lit, pal["lit"])
    fill(img, lit & ~shifted(lit, 0, -2), pal["lit2"])
    dk = f - side * .22 < .26
    fill(img, dk, pal["dark"])
    edge = side + (b - .5) * .55 > .62
    fill(img, edge, pal["dark"]); fill(img, side + (a - .5) * .5 > .86, pal["deep"])
    if path:
        cx = W / 2 + 20 * np.sin(yy / 104 + 1) + 9 * np.sin(yy / 41 + 2)
        w = 21 + 5 * np.sin(yy / 33) + (b - .5) * 12
        m = np.abs(xx - cx) < w
        fill(img, np.abs(xx - cx) < w + 3, pal["path0"]); fill(img, m, pal["path"]); fill(img, m & (a > .62), pal["path1"])
    return img, f


def scatter(img, rng, n, fn, x0=6, x1=W - 6, y0=8, y1=WALL - 10):
    for _ in range(n):
        fn(img, int(rng.integers(x0, x1)), int(rng.integers(y0, y1)))


def px(img, x, y, c):
    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]: img[y, x] = rgb(c)


def tuft(c):
    def f(img, x, y):
        for dx, h in ((0, 3), (2, 5), (4, 4), (6, 2)):
            for k in range(h): px(img, x + dx + (k > 2 and dx > 3), y - k, c)
    return f


def flower(petal, core="#ffe48a", stem=None):
    def f(img, x, y):
        for dx, dy in ((0, -1), (1, -2), (2, -1), (1, 0)): px(img, x + dx, y + dy, petal)
        for dx, dy in ((0, -2), (2, -2), (0, 0), (2, 0)):
            pass
        px(img, x + 1, y - 1, core)
        if stem: px(img, x + 1, y + 1, stem); px(img, x + 1, y + 2, stem)
    return f


def pebble(hi, lo):
    def f(img, x, y):
        for dx in range(4): px(img, x + dx, y, hi); px(img, x + dx, y + 1, lo)
        px(img, x + 1, y - 1, hi); px(img, x + 2, y - 1, hi)
    return f


def border(img, rng, makers, step=26, inset=16):
    """Two ragged rows of props along the sides, drawn top to bottom."""
    L = []
    for side in (0, 1):
        y = 4
        i = int(rng.integers(0, len(makers)))
        while y < WALL + 6:
            fn, w = makers[i % len(makers)]
            x = -2 + rng.random() * inset * w
            L.append((y, x if side == 0 else W - x, fn))
            i += 1 + int(rng.random() * 1.6)
            y += int(step * (.75 + rng.random() * .5))
    for y, x, fn in sorted(L, key=lambda q: q[0]):
        s = fn(rng)
        shade(img, x + 3, y, s.w * .3, 5)
        stamp(img, s, x, y)


def court(img, col, ledge):
    d, b, l = RAMP[col]
    img[WALL - 4:] = rgb(b)
    rng = np.random.default_rng(3)
    y = WALL - 4
    r = 0
    while y < H:
        x = -(r % 2) * 18
        while x < W:
            w = 32 + int(rng.integers(-5, 9))
            q = rng.random()
            img[y:y + 14, max(0, x):max(0, x + w)] = rgb(l if q > .9 else b if q > .22 else [int(u * .5 + v * .5) for u, v in zip(rgb(b), rgb(d))])
            img[y + 12:y + 14, max(0, x):max(0, x + w)] = rgb(d); img[y:y + 14, max(0, x + w - 2):max(0, x + w)] = rgb(d)
            x += w
        y += 14; r += 1
    img[WALL - 4:WALL + 22] = (img[WALL - 4:WALL + 22] * .72).astype(np.uint8)


def meadow():
    rng = np.random.default_rng(11)
    pal = dict(base="#7ea55b", lit="#90b564", lit2="#749a55", dark="#668c50", deep="#4c7049", path0="#6f7f4c", path="#b99a68", path1="#c9ac77")
    img, f = ground(rng, pal, True)
    scatter(img, rng, 90, tuft("#668c50")); scatter(img, rng, 45, tuft("#a4c673"))
    scatter(img, rng, 26, flower("#f8f1dd", stem="#5f7f4f")); scatter(img, rng, 20, flower("#ba4848", stem="#5f7f4f")); scatter(img, rng, 22, pebble("#c9bfa2", "#6f7f5a"))
    leaves = lambda im, x, y: [px(im, x + a, y + b, "#c4584a") for a, b in ((0, 0), (1, 0), (1, -1), (2, -1), (2, 0))]
    scatter(img, rng, 40, leaves)
    mk = [(lambda r: tree(r, 24, "leaf"), .7), (lambda r: bush(r, 14, "bark", thorn="red"), 1.6), (lambda r: tree(r, 21, "red"), .8), (lambda r: bush(r, 13, "moss", berry="red"), 1.8), (lambda r: mushroom(r, .8), 2), (lambda r: tree(r, 26, "moss", fruit="ochre"), .6), (stump, 2), (lambda r: bush(r, 15, "leaf"), 1.5), (lambda r: rock(r, 11, "steel", "moss"), 2)]
    border(img, rng, mk); court(img, "steel", None)
    return img


def mire():
    rng = np.random.default_rng(23)
    pal = dict(base="#4b7a6b", lit="#578a72", lit2="#426f64", dark="#3e695f", deep="#2f5450", path0="#3b625a", path="#7d7a62", path1="#8c886c")
    img, f = ground(rng, pal, True)
    # pools
    yy, xx = np.mgrid[0:H, 0:W]
    n = noise(rng, 48, 26)
    pool = (n - np.clip((78 - np.abs(xx - W / 2)) / 40, 0, 1) - np.clip((yy - WALL + 90) / 60, 0, 1) > .7)
    rim = (shifted(pool, 0, -3) | shifted(pool, 3, 0) | shifted(pool, -3, 0) | shifted(pool, 0, 2)) & ~pool
    fill(img, rim, "#33574f"); fill(img, pool, "#4fae93"); fill(img, pool & ~shifted(pool, 0, 5), "#347a72")
    inner = pool & shifted(pool, 0, 9) & shifted(pool, 0, -5)
    glint = inner & ((yy // 2 + (xx // 16) * 3) % 9 == 0) & ((xx // 6) % 3 != 0)
    fill(img, glint, "#a9ecbf")
    pads = np.argwhere(inner)
    for k in range(26):
        y, x = pads[int(rng.integers(0, len(pads)))]
        c = Forge(26, 18, oy=9); m = c.el(0, 0, 7, 4, "lime", ol=1, sh=1); c.on(m, [[(0, 0), (8, -4), (8, 1)]], "#4fae93")
        if k % 3 == 0: c.el(-2, -3, 2.4, 2, "pink", ol=1, sh=0)
        stamp(img, c, x, y)
    scatter(img, rng, 90, tuft("#3a655b")); scatter(img, rng, 45, tuft("#7fb36f")); scatter(img, rng, 26, flower("#c98be8", "#f0fffa")); scatter(img, rng, 20, pebble("#8a9a8a", "#355a52"))
    spark = lambda im, x, y: [px(im, x + a, y + b, "#e2f57d") for a, b in ((0, 0), (1, 0), (0, 1), (1, 1))]
    scatter(img, rng, 34, spark)
    mk = [(lambda r: tree(r, 25, "teal", "plum"), .7), (lambda r: mushroom(r, 1.0, "violet", "lime", "ghost", "#e2f57d"), 1.4), (reeds, 2), (lambda r: tree(r, 21, "moss", "plum"), .8), (lambda r: mushroom(r, .75, "turq", "ghost", "ghost", "#8ae8cf"), 2), (lambda r: bush(r, 14, "teal", berry="lime"), 1.6), (lambda r: rock(r, 12, "iron", "moss"), 2), (lambda r: deadtree(r, .8, "bark"), 1), (reeds, 2)]
    border(img, rng, mk); court(img, "iron", None)
    return img


def desert():
    rng = np.random.default_rng(37)
    pal = dict(base="#dcb476", lit="#e8c588", lit2="#cda366", dark="#cfa368", deep="#b98853", path0="#c69a5f", path="#cba883", path1="#d8b792")
    img, f = ground(rng, pal, False)
    yy, xx = np.mgrid[0:H, 0:W]
    # wind ripples: broken wavy lines
    n = noise(rng, 40, 30)
    wave = (yy + 5 * np.sin(xx / 17 + yy / 60)) % 26
    fill(img, (wave < 2) & (n > .55), pal["lit2"]); fill(img, (wave >= 2) & (wave < 3) & (n > .55), "#f0d39a")
    # sunken causeway of slabs down the middle
    for r in range(0, WALL // 22 + 1):
        cx = W / 2 + 16 * math.sin(r / 5 + 1)
        for k in (-1, 0, 1):
            if rng.random() < .28: continue
            x0, y0 = int(cx + k * 25 - 11), r * 22 + int(rng.integers(0, 3))
            w, h = 22 - int(rng.integers(0, 4)), 17 - int(rng.integers(0, 3))
            img[y0:y0 + h, x0:x0 + w] = rgb("#c4a27c"); img[y0:y0 + 2, x0:x0 + w] = rgb("#d6b893"); img[y0 + h - 2:y0 + h, x0:x0 + w] = rgb("#a27f5b")
            if rng.random() < .2: img[y0 + 5:y0 + h - 5, x0 + 6:x0 + w - 6] = rgb("#63a79c")
    scatter(img, rng, 36, pebble("#f0d39a", "#a87c4c")); scatter(img, rng, 24, tuft("#9a8a4c"))
    def bone(im, x, y):
        for a in range(7): px(im, x + a, y, "#f8f1dd")
        for a, b in ((0, -1), (0, 1), (6, -1), (6, 1)): px(im, x + a, y + b, "#f8f1dd")
        for a in range(7): px(im, x + a, y + 2 if a in (0, 6) else y + 1, "#a87c4c")
    scatter(img, rng, 9, bone)
    mk = [(lambda r: column(r, 44), 1.4), (lambda r: cactus(r, .9), 1.8), (lambda r: rock(r, 15, "clay"), 1.5), (obelisk, 1.1), (lambda r: rock(r, 11, "sand"), 2), (lambda r: cactus(r, .8), 2), (lambda r: rock(r, 13, "clay"), 2), (lambda r: column(r, 58, False), 1.3), (lambda r: cactus(r, .65), 2.2), (lambda r: rock(r, 18, "clay"), 1.2)]
    border(img, rng, mk, 36); court(img, "sand", None)
    return img


def darkwood():
    rng = np.random.default_rng(51)
    pal = dict(base="#515788", lit="#5c6496", lit2="#474c7a", dark="#454a78", deep="#343760", path0="#3f4371", path="#7a7299", path1="#887fa6")
    img, f = ground(rng, pal, True)
    scatter(img, rng, 90, tuft("#3f4470")); scatter(img, rng, 45, tuft("#7c86ba")); scatter(img, rng, 26, flower("#8ae8cf", "#f0fffa")); scatter(img, rng, 22, pebble("#9a9cc6", "#3a3d66"))
    mk = [(lambda r: deadtree(r, 1.0, "plum"), 1), (lambda r: tree(r, 25, "navy", "plum"), .7), (crystal, 2), (lambda r: tree(r, 22, "violet", "bark"), .8), (lambda r: mushroom(r, .85, "sky", "ghost", "bone", "#8ae8cf"), 1.8), (lambda r: rock(r, 13, "iron"), 1.8), (lambda r: deadtree(r, .85, "bark", -1), 1.1), (lambda r: bush(r, 14, "plum", thorn="arc"), 1.6)]
    border(img, rng, mk); court(img, "iron", None)
    return img


def mesa(rng, h=60, w=26, col="clay"):
    """Layered sandstone tower."""
    c = Forge(w * 3 + 10, h + 30, oy=h + 18)
    m = c.pg([(-w, 3), (-w * .92, -h * .3), (-w * .78, -h * .34), (-w * .74, -h * .66), (-w * .56, -h * .7), (-w * .5, -h), (w * .5, -h - 3), (w * .62, -h * .68), (w * .8, -h * .62), (w * .86, -h * .3), (w, -h * .26), (w * 1.04, 3)], col, sh=5)
    for k, y in ((0, .16), (2, .46), (0, .56), (2, .84)): c.dst(m, [(-w * 1.1, -h * y), (w * 1.1, -h * y - 2)], 3, 3, RAMP[col][k])
    return c


def minecart(rng):
    c = Forge(64, 50, oy=40)
    c.st([(-28, 1), (28, 1)], 2.4, 2.4, "iron", ol=1, sh=0)
    for x in (-10, 10): c.el(x, -3, 5, 5, "iron", sh=1); c.el(x, -3, 1.6, 1.6, "gold", ol=0, sh=0)
    for x, y, r in ((-8, -23, 6), (2, -26, 7), (11, -22, 5)): c.pg([(x - r, y + r), (x - r * .6, y - r * .6), (x + r * .5, y - r), (x + r, y + r)], ("arc", "gold", "clay")[(x + 8) // 9 % 3], sh=2)
    m = c.pg([(-20, -20), (20, -20), (15, -5), (-15, -5)], "brown", sh=3); c.dst(m, [(-20, -18), (20, -18)], 3, 3, RAMP["iron"][1])
    return c


def crates(rng):
    c = Forge(64, 62, oy=54)
    def box(x, y, s, col="wood"):
        m = c.pg([(x - s, y), (x - s, y - 2 * s), (x + s, y - 2 * s), (x + s, y)], col, sh=2); c.dst(m, [(x - s, y - 2 * s), (x + s, y)], 2.4, 2.4, RAMP[col][0]); c.dst(m, [(x - s, y - 2 * s + 1.4), (x + s, y - 2 * s + 1.4)], 2.4, 2.4, RAMP[col][2])
    box(-8, 0, 10); box(12, 0, 8, "tan"); box(-4, -21, 8, "tan")
    return c


def barrels(rng):
    c = Forge(58, 48, oy=40)
    for x, y in ((-9, -2), (9, 0)):
        m = c.sp([(x - 8, y, 1), (x - 10, y - 11), (x - 8, y - 22, 1), (x + 8, y - 22, 1), (x + 10, y - 11), (x + 8, y, 1)], "wood", sh=3); [c.dst(m, [(x - 11, y - k), (x + 11, y - k)], 2.6, 2.6, RAMP["iron"][1]) for k in (5, 17)]; c.el(x, y - 22, 7.6, 2.8, "brown", ol=1, sh=0)
    return c


def loot(rng):
    c = Forge(60, 40, oy=30)
    c.sp([(-22, 1, 1), (-12, -8), (0, -13), (13, -8), (23, 1, 1), (0, 3)], "gold", sh=3)
    for x, y in ((-12, -7), (-3, -13), (8, -9), (15, -3), (2, -5), (-6, -2)): c.el(x, y, 3.2, 2.8, "gold", ol=1, sh=1)
    c.pg([(-2, -18), (3, -23), (8, -18), (3, -11)], "red", ol=1, sh=1); c.st([(12, -10), (16, -20)], 2.4, 2.4, "steel", ol=1, sh=0)
    return c


def lantern(rng, h=46):
    c = Forge(44, h + 22, 16, h + 14)
    c.on(None, [c.ell(14, -h + 14, 15, 15)], "#ffd166", a=60)
    c.st([(0, 0), (0, -h)], 4, 3.4, "bark", sh=1); c.st([(0, -h + 2), (14, -h + 1)], 3, 2.6, "bark", ol=1, sh=0)
    c.pg([(9, -h + 7), (19, -h + 7), (18, -h + 18), (10, -h + 18)], "gold", ol=1, sh=0); c.on(None, [c.ell(14, -h + 13, 2.6, 3.4)], "#ffffff"); c.pg([(8, -h + 7), (14, -h + 2), (20, -h + 7)], "iron", ol=1, sh=0)
    return c


def bandittent(rng):
    c = Forge(96, 78, oy=68)
    m = c.sp([(-34, 1, 1), (-16, -28), (0, -52, 1), (16, -28), (34, 1, 1), (0, 4)], "plum", sh=4)
    for k in (-1, 1): c.dsp(m, [(k * 1, -54, 1), (k * 11, -26), (k * 22, 4, 1), (k * 13, 4, 1), (k * 6, -26)], RAMP["red"][0])
    c.sp([(-9, 3, 1), (-5, -17), (0, -30, 1), (5, -17), (9, 3, 1)], "void", sh=0); c.dot(-4, -10, 3, 3, "#ffd166"); c.dot(2, -10, 3, 3, "#ffd166")
    return c


def pine(rng, R=20, snow=True, col="teal"):
    c = Forge(R * 3 + 8, R * 4 + 16, oy=R * 4 + 6)
    c.st([(0, 0), (0, -12)], 7, 6, "bark", sh=1)
    for y, w, h in ((-8, 1, 1.5), (-R * .9, .8, 1.4), (-R * 1.75, .58, 1.35)):
        m = c.pg([(-R * w, y), (-R * w * .5, y - R * .45), (0, y - R * h), (R * w * .5, y - R * .45), (R * w, y), (R * w * .4, y + 3), (0, y + 1), (-R * w * .4, y + 3)], col, sh=4)
        if snow: c.dpg(m, [(-R * w * .62, y - R * .3), (0, y - R * h), (R * w * .62, y - R * .3), (R * w * .3, y - R * .42), (0, y - R * .3), (-R * w * .3, y - R * .42)], "#e8edf0")
    return c


def frostpillar(rng, h=56, broken=False):
    c = Forge(50, h + 28, oy=h + 18)
    c.pg([(-15, 2), (-15, -7), (15, -7), (15, 2)], "steel", sh=2)
    top = [(-11, -h * .7), (-4, -h * .8), (1, -h * .66), (6, -h * .78), (11, -h * .62)] if broken else [(-11, -h), (11, -h)]
    m = c.pg([(-11, -7)] + top + [(11, -7)], "steel", sh=4); [c.dst(m, [(x, -h), (x, -7)], 1.6, 1.6, RAMP["steel"][0]) for x in (-5, 1, 6)]
    if not broken:
        c.pg([(-16, -h), (-16, -h - 9), (16, -h - 9), (16, -h)], "steel", sh=2); b = c.pg([(-7, -h + 2), (7, -h + 2), (7, -h + 27), (0, -h + 33), (-7, -h + 27)], "navy", sh=2); c.dst(b, [(0, -h + 6), (0, -h + 24)], 2.2, 2.2, "#79b8ee"); c.dst(b, [(-5, -h + 13), (5, -h + 13)], 2.2, 2.2, "#79b8ee")
    c.sp([(-16, -h - 9 if not broken else -h * .7), (0, -h - 14 if not broken else -h * .84), (16, -h - 9 if not broken else -h * .66), (8, -h - 6 if not broken else -h * .6), (-8, -h - 6 if not broken else -h * .62)], "white", ol=1, sh=1)
    return c


def snowrock(rng, R=13):
    c = rock(rng, R, "iron"); c.sp([(-R * .7, -R * .95), (R * .1, -R * 1.25), (R * .8, -R * .8), (R * .2, -R * .72), (-R * .3, -R * .6)], "white", ol=1, sh=1); return c


def redrock():
    rng = np.random.default_rng(61)
    pal = dict(base="#b5694a", lit="#c47a55", lit2="#a55c42", dark="#a35a42", deep="#7f4338", path0="#8a4a3b", path="#cf9468", path1="#dba77b")
    img, f = ground(rng, pal, False)
    yy, xx = np.mgrid[0:H, 0:W]
    n = noise(rng, 46, 34)
    # cracks glowing far below
    k = np.abs(noise(rng, 60, 44) - .5) < .011
    keep = n > .52
    fill(img, (shifted(k, 0, 1) | shifted(k, 1, 0) | k) & keep, "#7f4338"); fill(img, k & keep & (n > .66), "#ff8a3c")
    # mine track down the middle
    cx = W / 2 + 14 * np.sin(yy / 120 + .6)
    for r in range(0, WALL // 13 + 1):
        x = int(W / 2 + 14 * math.sin((r * 13 + 4) / 120 + .6)); w = 21 + int(rng.integers(-2, 3)); y = r * 13
        img[y:y + 6, x - w:x + w] = rgb("#7a4f3f"); img[y:y + 2, x - w:x + w] = rgb("#96664f"); img[y + 6:y + 8, x - w:x + w] = rgb("#8a4a3b")
    for d in (-13, 13): m = (np.abs(xx - cx - d) < 2) & (yy < WALL); fill(img, m, "#8fa2b9"); fill(img, (np.abs(xx - cx - d - 2) < 1) & (yy < WALL), "#4a4f66")
    scatter(img, rng, 60, pebble("#e0a27c", "#8a4a3b")); scatter(img, rng, 30, tuft("#8a6a3f"))
    mk = [(lambda r: mesa(r, 62, 25), .9), (lambda r: rock(r, 15, "clay"), 1.6), (minecart, 1.3), (lambda r: mesa(r, 44, 20), 1.2), (lambda r: crystal(r, "violet"), 1.8), (lambda r: rock(r, 12, "clay"), 2), (lambda r: cactus(r, .7), 1.8), (lambda r: lantern(r, 40), 1.6), (lambda r: rock(r, 18, "clay"), 1.3), (lambda r: crystal(r, "magma"), 1.8)]
    border(img, rng, mk, 34); court(img, "clay", None)
    return img


def hideout():
    rng = np.random.default_rng(73)
    pal = dict(base="#6b6a58", lit="#78775f", lit2="#5f5f50", dark="#5c5b4e", deep="#3f4141", path0="#54503f", path="#9a805c", path1="#a98f69")
    img, f = ground(rng, pal, True)
    yy, xx = np.mgrid[0:H, 0:W]
    scatter(img, rng, 80, tuft("#54584a")); scatter(img, rng, 40, tuft("#8d9468")); scatter(img, rng, 30, pebble("#a8a28a", "#4c4b40"))
    gold = lambda im, x, y: [px(im, x + a, y + b, c) for a, b, c in ((0, 0, "#f0b541"), (1, 0, "#f0b541"), (2, 0, "#c07a2c"), (0, -1, "#ffe48a"), (1, -1, "#f0b541"))]
    scatter(img, rng, 46, gold)
    def planks(im, x, y):
        for a in range(18): px(im, x + a, y, "#a87658"); px(im, x + a, y + 1, "#835a4c"); px(im, x + a, y + 2, "#4c4b40")
    scatter(img, rng, 12, planks, 80, 260)
    mk = [(bandittent, .8), (crates, 1.6), (lambda r: tree(r, 24, "moss", "bark"), .8), (lambda r: lantern(r), 1.6), (barrels, 1.6), (loot, 1.7), (lambda r: tree(r, 21, "ochre", "bark"), .9), (lambda r: rock(r, 13, "iron", "moss"), 1.8), (crates, 1.6), (lambda r: bush(r, 14, "moss", berry="red"), 1.6)]
    border(img, rng, mk, 32); court(img, "mud", None)
    return img


def fortress():
    rng = np.random.default_rng(89)
    pal = dict(base="#c3cfe0", lit="#d6dfeb", lit2="#aebcd2", dark="#b0bed5", deep="#8b9cbd", path0="#8b9cbd", path="#7f8ea8", path1="#8fa0b8")
    img, f = ground(rng, pal, False)
    yy, xx = np.mgrid[0:H, 0:W]
    n = noise(rng, 30, 22)
    # paved causeway half buried in snow
    for r in range(0, WALL // 20 + 1):
        x = 100 + (r % 2) * 12
        while x < 262:
            w = 22 + int(rng.integers(-3, 5)); y = r * 20
            if n[min(H - 1, y + 8), min(W - 1, x + 10)] < .66:
                img[y:y + 18, x:x + w] = rgb("#8493ad" if rng.random() < .75 else "#92a1b8"); img[y:y + 2, x:x + w] = rgb("#a4b2c8"); img[y + 16:y + 18, x:x + w] = rgb("#66748f")
            x += w + 2
    for y in range(110, WALL - 60, 190):                                           # rune circles
        q = np.hypot(xx - 180, (yy - y) * 1.5); fill(img, (np.abs(q - 44) < 2) | (np.abs(q - 34) < 1.2), "#79b8ee")
        for a in range(6): X, Y = 180 + 39 * math.cos(a * 1.047), y + 26 * math.sin(a * 1.047); fill(img, (np.abs(xx - X) + np.abs(yy - Y)) < 4, "#dff6ff")
    scatter(img, rng, 90, pebble("#f4f8ff", "#a4b2c8")); scatter(img, rng, 26, tuft("#7f94b5"))
    mk = [(lambda r: frostpillar(r, 58), 1.3), (lambda r: pine(r, 21), .9), (lambda r: snowrock(r, 14), 1.8), (lambda r: pine(r, 17), 1.4), (lambda r: frostpillar(r, 50, True), 1.6), (lambda r: crystal(r, "sky"), 1.9), (lambda r: pine(r, 23), .8), (lambda r: snowrock(r, 11), 2), (barrels, 1.6)]
    border(img, rng, mk, 34); court(img, "steel", None)
    return img


# ---------------------------------------------------------------- wall: 360 x 72, bottom edge at the wall line - 0.25
def wall():
    c = Forge(360, 72, 180, 70)
    for x in range(-176, 181, 22):
        c.pg([(x - 8, -38), (x - 8, -54), (x + 6, -54), (x + 6, -38)], "steel", sh=3)
    m = c.pg([(-190, 6), (-190, -44), (190, -44), (190, 6)], "steel", sh=0)
    c.dst(m, [(-190, -42), (190, -42)], 3, 3, RAMP["steel"][2]); c.on(m, [[(-190, -8), (190, -8), (190, 6), (-190, 6)]], RAMP["steel"][0])
    rng = np.random.default_rng(5)
    for r in range(4):
        y = -34 + r * 9
        for k in range(16):
            x = -180 + k * 24 + (r % 2) * 12
            if rng.random() < .62: c.dst(m, [(x, y), (x + 12, y)], 1.6, 1.6, RAMP["steel"][0]); c.dst(m, [(x + 12, y), (x + 12, y + 5)], 1.6, 1.6, RAMP["steel"][0])
    for x in (-162, 162):                                                       # corner towers
        t = c.pg([(x - 17, 4), (x - 17, -52), (x + 17, -52), (x + 17, 4)], "steel", sh=4)
        for k in (-12, 0, 12): c.pg([(x + k - 5, -50), (x + k - 5, -62), (x + k + 5, -62), (x + k + 5, -50)], "steel", sh=2)
        c.pg([(x - 3, -22), (x - 3, -34), (x, -38), (x + 3, -34), (x + 3, -22)], "coal", ol=1, sh=0)
        c.dst(t, [(x - 14, -48), (x + 14, -48)], 2, 2, RAMP["steel"][2])
    for x in (-98, 98):                                                         # banners
        b = c.pg([(x - 11, -40), (x + 11, -40), (x + 11, -12), (x, -4), (x - 11, -12)], "red", sh=2); c.dst(b, [(x - 11, -36), (x + 11, -36)], 2.4, 2.4, RAMP["gold"][1])
        c.pg([(x, -31), (x + 5, -24), (x, -17), (x - 5, -24)], "gold", ol=1, sh=1)
    c.pg([(-34, 4), (-34, -44), (34, -44), (34, 4)], "steel", sh=4)            # gatehouse
    for k in (-24, -8, 8, 24): c.pg([(k - 6, -44), (k - 6, -57), (k + 6, -57), (k + 6, -44)], "steel", sh=2)
    g = c.sp([(-22, 4, 1), (-22, -18), (-14, -32), (0, -37), (14, -32), (22, -18), (22, 4, 1)], "brown", sh=3)
    for x in (-14, -7, 0, 7, 14): c.dst(g, [(x, -40), (x, 6)], 1.4, 1.4, RAMP["brown"][0])
    for y in (-22, -8): c.dst(g, [(-23, y), (23, y)], 4, 4, RAMP["iron"][1]); [c.dot(x, y - 1, 2, 2, RAMP["iron"][2]) for x in (-17, -9, 7, 15)]
    c.el(-3, -14, 2.4, 2.4, "gold", ol=1, sh=0); c.el(4, -14, 2.4, 2.4, "gold", ol=1, sh=0)
    return c.px


# ---------------------------------------------------------------- home: a camp in the glade at dusk
def home():
    rng = np.random.default_rng(9)
    img = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    bands = ["#2b2f5c", "#373a6d", "#4a4580", "#6a5390", "#93628f", "#c17886", "#e59a7a", "#f7bd78", "#ffdc8f"]
    for i, c in enumerate(bands):
        y0 = [0, 78, 138, 186, 226, 258, 284, 306, 324][i]
        img[(yy + 3 * np.sin(xx / 29 + i)) >= y0] = rgb(c)
    for _ in range(60):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, 170)); s = 2 if rng.random() < .2 else 1; img[y:y + s, x:x + s] = rgb("#fff1cf")
    m = (xx - 246) ** 2 + (yy - 322) ** 2 < 34 ** 2; fill(img, m, "#fff1cf")
    for cx, cy, s in ((60, 150, 1.1), (290, 110, .9), (150, 228, 1.3), (330, 250, 1)):      # clouds
        cl = np.zeros_like(m)
        for dx, dy, r in ((-20, 0, 9), (-8, -5, 12), (8, -3, 13), (22, 1, 9)): cl |= (xx - cx - dx * s) ** 2 + (yy - cy - dy * s) ** 2 < (r * s) ** 2
        cl &= yy < cy + 6 * s
        base = np.clip(img[cy, cx].astype(int) + 26, 0, 255); img[cl] = base; img[cl & ~shifted(cl, 0, 3)] = np.clip(base + 24, 0, 255)
    def hills(base, amp, col, lite, k, ph):
        h = base + amp * np.sin(xx / k + ph) + amp * .5 * np.sin(xx / (k * .43) + ph * 2)
        q = yy > h; fill(img, q, col); fill(img, q & (yy < h + 3), lite)
    hills(312, 22, "#6d5590", "#8a6aa2", 44, .4)
    # castle on the far hill
    c = Forge(150, 130, 75, 120)
    for x, w, h, r in ((-34, 9, 44, 16), (34, 9, 52, 16), (0, 14, 70, 24), (-17, 8, 52, 0), (17, 8, 50, 0)):
        c.pg([(x - w, 0), (x - w, -h), (x + w, -h), (x + w, 0)], ("#3e3a68", "#524c84", "#6f66a4"), sh=3)
        if r: c.pg([(x - w - 4, -h), (x, -h - r), (x + w + 4, -h)], "red", sh=3)
        c.pg([(x - 2, -h + 16), (x - 2, -h + 9), (x + 2, -h + 9), (x + 2, -h + 16)], "#ffd166", ol=1, sh=0)
    c.pg([(-46, 4), (-46, -26), (46, -26), (46, 4)], ("#3e3a68", "#524c84", "#6f66a4"), sh=3)
    c.st([(0, -94), (0, -108)], 2, 2, "bark", ol=1, sh=0); c.pg([(1, -108), (16, -104), (1, -99)], "gold", ol=1, sh=1)
    stamp(img, c, 112, 330)
    hills(338, 14, "#4b4a7c", "#5f5c92", 58, 2.1); hills(366, 9, "#3c5f66", "#4b7672", 40, 1.2)
    # forest line
    for i in range(26):
        t = tree(rng, int(rng.integers(13, 19)), ["teal", "moss", "leaf"][i % 3], th=6); stamp(img, t, i * 15 - 6, 398 + int(rng.integers(-5, 6)))
    # glade
    g = yy > 392 + 4 * np.sin(xx / 23)
    n = noise(rng, 50, 26)
    fill(img, g, "#6b9556"); fill(img, g & (n > .64), "#7ea55b"); fill(img, g & (n < .28), "#5b844f")
    d = ((xx - 180) / 132) ** 2 + ((yy - 520) / 62) ** 2 + (n - .5) * .3
    fill(img, d < 1.08, "#86804f"); fill(img, d < 1, "#b99a68"); fill(img, (d < 1) & (n > .6), "#c9ac77")
    pth = np.abs(xx - (182 + 24 * np.sin((yy - 560) / 70))) < 24 + (yy - 560) * .05
    fill(img, pth & (yy > 556), "#b99a68"); fill(img, pth & (yy > 556) & (n > .6), "#c9ac77")
    scatter(img, rng, 90, tuft("#5b844f"), y0=410, y1=H); scatter(img, rng, 26, flower("#f8f1dd"), y0=410, y1=H); scatter(img, rng, 22, flower("#ba4848"), y0=410, y1=H)
    def tent(x, y, s, a, b):
        c = Forge(int(130 * s), int(110 * s), oy=int(100 * s))
        with c.at(0, 0, 0, s, snap=False):
            m = c.sp([(-46, 2, 1), (-22, -34), (-2, -70, 1), (2, -70, 1), (22, -34), (46, 2, 1), (0, 6)], a, sh=5)
            for k in (-1, 1): c.dsp(m, [(k * 2, -72, 1), (k * 14, -34), (k * 30, 6, 1), (k * 18, 6, 1), (k * 8, -34)], RAMP[b][1])
            c.dst(m, [(-46, 0), (0, 5), (46, 0)], 4, 4, RAMP["gold"][1])
            c.sp([(-11, 4, 1), (-6, -22), (0, -40, 1), (6, -22), (11, 4, 1)], "void", sh=0); c.pg([(0, -40), (-6, -22), (-12, 4), (-18, 3), (-9, -22)], a, ol=1, sh=1)
            c.st([(0, -70), (0, -86)], 2.6, 2.6, "bark", ol=1, sh=0); c.pg([(1, -87), (17, -81), (1, -75)], b, sh=1)
        shade(img, x, y + 3, 52 * s, 9 * s); stamp(img, c, x, y)
    tent(180, 474, 1.15, "cream", "red"); tent(62, 512, .85, "cream", "blue"); tent(300, 512, .85, "cream", "teal")
    c = Forge(120, 90, 60, 74)                                                 # campfire
    for x, y in ((-22, 0), (-14, 7), (0, 10), (14, 7), (22, 0), (13, -7), (-13, -7)): c.el(x, y, 5.6, 4.6, "steel", sh=1)
    for r in (22, 158): 
        with c.at(0, 2, r): c.part(c.stroke_poly([(-15, 0), (15, 0)], 7, 7, False), "brown", sh=2)
    c.sp([(-13, 0), (-13, -14), (-8, -24), (-6, -18), (0, -40, 1), (5, -24), (9, -29, 1), (13, -12), (11, 0), (0, 4)], "orange", sh=0); c.sp([(-7, 0), (-7, -11), (0, -26, 1), (6, -12), (7, -1), (0, 3)], "gold", ol=0, sh=0); c.sp([(-3, 0), (-3, -6), (0, -14, 1), (3, -6), (3, 0)], "#fff1cf", ol=0, sh=0)
    glow = ((xx - 180) / 86) ** 2 + ((yy - 556) / 36) ** 2 < 1; img[glow] = np.clip(img[glow] * np.array([1.12, 1.05, .9]), 0, 255).astype(np.uint8)
    stamp(img, c, 180, 556)
    for x, y in ((108, 556), (252, 558)): shade(img, x, y + 1, 26, 5); stamp(img, log(rng), x, y)
    for x, y, f in ((14, 470, "leaf"), (348, 466, "red"), (4, 560, "moss"), (356, 570, "leaf"), (10, 660, "red"), (352, 676, "moss"), (-2, 760, "leaf"), (362, 776, "red")):
        t = tree(rng, 27, f, th=13); shade(img, x + 3, y, 24, 6); stamp(img, t, x, y)
    for x, y, s in ((34, 600, .8), (326, 616, .9), (52, 716, 1), (318, 742, .8)): t = mushroom(rng, s); shade(img, x + 2, y, 14, 4); stamp(img, t, x, y)
    for x, y in ((70, 640), (292, 676), (90, 780)): t = bush(rng, 13, "bark", thorn="red"); shade(img, x + 2, y, 18, 4); stamp(img, t, x, y)
    return img


ALL = {"bg_meadow": meadow, "bg_mire": mire, "bg_desert": desert, "bg_darkwood": darkwood, "bg_redrock": redrock, "bg_hideout": hideout, "bg_fortress": fortress, "bg_home": home, "wall": wall}


def run(n):
    a = ALL[n]()
    Image.fromarray(a).save(os.path.join(OUT, n + ".png"))
    return n, a.shape


if __name__ == "__main__":
    names = sys.argv[1:] or list(ALL)
    with multiprocessing.Pool(min(6, len(names))) as p:
        for r in p.imap_unordered(run, names): print(*r)
