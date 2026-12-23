"""Key Knight concept. Every pixel is drawn at 1x on a 200x150 scene, then scaled by whole numbers."""
from math import cos, sin, radians, hypot
import numpy as np
from PIL import Image, ImageDraw

W, H, SS = 200, 150, 8
INK = '#12081c'
# ramps: deep, dark, mid, light, glint
RED = ['#4e0b38', '#9c1140', '#e02a34', '#ff7048', '#ffd2a0']
RED_FAR = ['#430a30', '#780f38', '#ab1a3a', '#d83a3e', '#ff6a4a']
RED_E = '#30082a'
STEEL = ['#24407c', '#4579a8', '#7fc0ee', '#c4ecff', '#ffffff']
STEEL_E = '#131c4a'
GOLD = ['#8a3f24', '#c9762a', '#f5b638', '#ffe76e', '#fffbd0']
GOLD_E = '#4a1c22'
CREAM = ['#8d7a78', '#bfae95', '#e9dcb4', '#fff8e0', '#ffffff']
CREAM_E = '#4e2b38'
MAIL = ['#1d1030', '#352049', '#523466', '#6f4c80', '#8f6a9c']
ROCK_E = '#38182c'


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def sh(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = m[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]
    return o


def grow(m): return m | sh(m, 1, 0) | sh(m, -1, 0) | sh(m, 0, 1) | sh(m, 0, -1)


def curve(pts, n=8):
    """Closed Catmull-Rom; a third value on a point makes it a hard corner."""
    k, out = len(pts), []
    for i in range(k):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        a = p1 if len(p1) > 2 else p0; b = p2 if len(p2) > 2 else p3
        c1 = [p1[q] + (p2[q] - a[q]) / 6 for q in (0, 1)]; c2 = [p2[q] - (b[q] - p1[q]) / 6 for q in (0, 1)]
        for j in range(n):
            t = j / n; s = 1 - t
            out.append(tuple(s**3 * p1[q] + 3*s*s*t * c1[q] + 3*s*t*t * c2[q] + t**3 * p2[q] for q in (0, 1)))
    return out


class Art:
    def __init__(s):
        s.p = np.zeros((H, W, 4), np.uint8); s.last = None
        s.yy, s.xx = np.mgrid[0:H, 0:W] + .5

    def mask(s, pts):
        im = Image.new('L', (W * SS, H * SS))
        ImageDraw.Draw(im).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        return np.asarray(im.resize((W, H), Image.BOX)) > 127

    def put(s, m, c): s.p[m] = (*rgb(c), 255)

    def shape(s, pts, c, edge=None, smooth=True):
        m = s.mask(curve(pts) if smooth else [q[:2] for q in pts])
        if edge: s.put(grow(m) & ~m, edge)
        s.put(m, c); s.last = m; return m

    def on(s, pts, c, m=None, smooth=True):
        k = s.mask(curve(pts) if smooth else [q[:2] for q in pts]) & (s.last if m is None else m)
        s.put(k, c); return k

    def ball(s, x, y, rx, ry=None, ramp=RED, edge=RED_E, glint=True, cuts=(-.36, .12, .52)):
        """Armour sphere: hard light bands falling away from the top left."""
        ry = ry or rx
        m = ((s.xx - x) / rx)**2 + ((s.yy - y) / ry)**2 <= 1
        if edge: s.put(grow(m) & ~m, edge)
        d = (s.xx - x) / rx * .5 + (s.yy - y) / ry * .87
        s.put(m, ramp[0])
        for t, c in zip(cuts[::-1], ramp[1:4]): s.put(m & (d < t), c)
        if glint:
            gx, gy = int(x - rx * .38), int(y - ry * .62)
            s.p[gy, gx:gx + (2 if rx > 3 else 1)] = (*rgb(ramp[4]), 255)
        s.last = m; return m

    def px(s, c, *pts):
        for x, y in pts: s.p[y, x] = (0, 0, 0, 0) if c is None else (*rgb(c), 255)

    def ink(s, soft=(CREAM_E, GOLD_E, ROCK_E)):
        """Armour and steel seams stay coloured inside, but turn to ink on the silhouette."""
        a = s.p[..., 3] > 0
        rim = a & ~(sh(a, 1, 0) & sh(a, -1, 0) & sh(a, 0, 1) & sh(a, 0, -1))
        for c in soft: rim &= ~(s.p[..., :3] == rgb(c)).all(-1)
        s.put(rim, INK)


def rot(pts, x, y, a):
    c, d = cos(radians(a)), sin(radians(a))
    return [(x + q[0] * c - q[1] * d, y + q[0] * d + q[1] * c, *q[2:]) for q in pts]


def key(s, x, y, a):
    """Origin is the grip. The bit sits at the far end, an open ring bow is the pommel."""
    R = lambda pts: rot(pts, x, y, a)
    # shaft
    m = s.shape(R([(-2, 9), (-2, -37), (2, -37), (2, 9)]), STEEL[2], STEEL_E, False)
    s.on(R([(.6, 9), (.6, -39), (3, -39), (3, 9)]), STEEL[1], m, False)
    s.on(R([(-3, 9), (-3, -39), (-1, -39), (-1, 9)]), STEEL[3], m, False)
    # bit, cut like a battle axe with two notches
    bit = [(1, -37), (17, -37), (17, -30.6), (8.4, -30.6), (8.4, -24.4), (15, -24.4), (15, -18), (1, -18)]
    m = s.shape(R(bit), STEEL[2], STEEL_E, False)
    s.on(R([(1, -21.4), (24, -21.4), (24, -8), (1, -8)]), STEEL[1], m, False)
    s.on(R([(0, -46), (24, -46), (24, -34.4), (0, -34.4)]), STEEL[3], m, False)
    s.on(R([(13.4, -46), (24, -46), (24, -28), (13.4, -28)]), STEEL[4], m, False)
    s.on(R([(11.6, -28), (24, -28), (24, -8), (11.6, -8)]), STEEL[3], m, False)
    # ring bow with a small finial
    (bx, by), = R([(0, 16)])
    bx, by = round(bx), round(by)
    d = np.hypot(s.xx - bx, s.yy - by)
    s.ball(*R([(0, 24.5)])[0], 2.3, ramp=GOLD, edge=GOLD_E, glint=False)
    s.put(d < 8, GOLD_E)
    ring = (d < 7) & (d > 4)
    q = (s.xx - bx) * .5 + (s.yy - by) * .87
    s.put(ring, GOLD[2]); s.put(ring & (q < -3), GOLD[3]); s.put(ring & (q > 2.6), GOLD[1]); s.put(ring & (q > 5.4), GOLD[0])
    s.p[d < 3] = 0
    s.px(GOLD[4], (bx - 4, by - 5), (bx - 3, by - 5), (bx - 5, by - 4))
    # collars
    for t, w in ((-39, 3), (-15.4, 3), (7, 3.2)):
        m = s.shape(R([(-w, t - 1.7), (w, t - 1.7), (w, t + 1.7), (-w, t + 1.7)]), GOLD[2], GOLD_E, False)
        s.on(R([(-w - 1, t - 3), (-.5, t - 3), (-.5, t + 3), (-w - 1, t + 3)]), GOLD[3], m, False)


def fist(s, x, y, a=0, ramp=RED):
    """Mitten sphere with a row of three fat fingers; a turns the knuckles."""
    s.ball(x, y, 4.5, 4.5, ramp)
    for q in rot([(4.4, -3.6), (5.4, 0), (4.4, 3.6)], x, y, a):
        s.ball(*q[:2], 2.3, ramp=[ramp[1], ramp[1], ramp[2], ramp[3], ramp[4]], glint=False)


def boot(s, x, y, a, ramp=RED):
    """Short cuffed shaft and one big round toe cap."""
    R = lambda pts: rot(pts, x, y, a)
    m = s.shape(R([(-4.5, -5), (3, -5), (4, 0), (4, 5.5, 1), (-4, 5.5, 1), (-5.5, 1)]), ramp[2], RED_E)
    s.on(R([(-8, 1), (14, 1), (14, 8), (-8, 8)]), ramp[1], m, False)
    s.on(R([(-8, 3.6), (14, 3.6), (14, 8), (-8, 8)]), ramp[0], m, False)
    s.on(R([(-3.5, -4.5), (1, -4.6), (1, -2), (-3.5, -1)]), ramp[3], m)
    m = s.shape(R([(2, 5.5, 1), (1.4, 0), (4, -4), (9, -4), (12.4, 0), (12.4, 5.5, 1)]), ramp[2], RED_E)
    q = (s.xx - x) * .5 + (s.yy - y) * .87
    c = R([(7, .8)])[0]; q0 = (c[0] - x) * .5 + (c[1] - y) * .87
    s.put(m & (q > q0 + .8), ramp[1]); s.put(m & (q > q0 + 3.2), ramp[0]); s.put(m & (q < q0 - 1.9), ramp[3])
    if ramp is RED: s.px(ramp[4], (int(c[0] - 1.5), int(c[1] - 2.8)), (int(c[0] - .5), int(c[1] - 2.8)))
    c = s.shape(R([(-5.8, -7), (4.4, -7), (4.4, -4), (-5.8, -4)]), GOLD[2], GOLD_E, False)
    s.on(R([(-7, -9), (-1, -9), (-1, -2), (-7, -2)]), GOLD[3], c, False)


def hero(s, x=88, y=63, lean=11):
    def L(pts): return rot(pts, x, y + 9, lean)              # everything above the belt leans into the jump
    U = lambda pts: L([(q[0], q[1] - 9, *q[2:]) for q in pts])
    def BU(dx, dy, *a, **k): s.ball(*U([(dx, dy)])[0], *a, **k)
    B = lambda dx, dy, *a, **k: s.ball(x + dx, y + dy, *a, **k)
    P = lambda pts: [(x + q[0], y + q[1], *q[2:]) for q in pts]
    # plume: swept feather with torn tips
    m = s.shape(U([(2, -23), (-4, -32), (-15, -35), (-27, -31), (-35, -20, 1), (-28, -23), (-31, -13, 1), (-22, -19), (-21, -10, 1), (-13, -17), (-3, -16)]), CREAM[2], CREAM_E)
    s.on(U([(0, -25), (-6, -31), (-16, -34), (-26, -30), (-34, -20), (-24, -27), (-11, -29)]), CREAM[3], m)
    s.on(U([(0, -16), (-8, -21), (-17, -20), (-24, -17), (-32, -11), (-20, -6), (-6, -8)]), CREAM[1], m)
    s.on(U([(-2, -14), (-8, -18), (-15, -17), (-21, -12), (-22, -6), (-6, -8)]), CREAM[0], m)
    for a in ([(-31, -21), (-22, -26), (-12, -27)], [(-23, -17), (-16, -21), (-8, -22)]):
        q = U(a); im = Image.new('1', (W, H)); ImageDraw.Draw(im).line([(int(u), int(v)) for u, v in q], fill=1)
        s.put(np.asarray(im) & m, CREAM[0])
    # rear leg, kicked back
    B(-8, 14, 5, ramp=RED_FAR)
    B(-14, 16, 4.2, ramp=RED_FAR)
    boot(s, x - 21, y + 20, 54, RED_FAR)
    # raised arm, key planted across it
    hx, hy = x + 27, y - 15
    BU(11, -3, 4.8, ramp=RED_FAR)
    B(20, -9, 3.8, ramp=RED_FAR)
    key(s, hx, hy, 14)
    # torso
    m = s.shape(U([(-9, -4), (0, -7), (9, -4), (9.5, 4), (6, 10), (-5, 10), (-9, 4)]), RED[2], RED_E)
    s.on(U([(-9, 3), (0, 5), (10, 0), (12, 12), (-10, 12)]), RED[1], m)
    s.on(U([(-6, 7), (3, 7), (10, 2), (12, 12), (-8, 13)]), RED[0], m)
    s.on(U([(-3, -4), (5, -3), (5, 1), (-2, 1)]), RED[3], m)
    # skirt and belt
    m = s.shape(P([(-8, 9), (8, 10), (9, 15, 1), (4, 15), (-1, 19, 1), (-4, 15), (-11, 16, 1)]), CREAM[2], CREAM_E)
    s.on(P([(1, 7), (10, 7), (10, 22), (1, 22)]), CREAM[1], m, False)
    s.on(P([(-9, 9), (-5, 9), (-7, 14), (-10, 15)]), CREAM[3], m, False)
    m = s.shape(P([(-8, 7), (8, 8), (8, 11), (-8, 10)]), MAIL[1], INK, False)
    m = s.shape(P([(-1, 6), (4, 6), (4, 11), (-1, 11)]), GOLD[2], GOLD_E, False)
    s.on(P([(-1, 6), (4, 6), (4, 8), (-1, 8)]), GOLD[3], m, False)
    # front leg, knee up
    B(9, 15, 5.4)
    boot(s, x + 17, y + 25, -16)
    B(16, 15, 4.9)
    # helmet: domed crown, flared cheeks
    m = s.shape(U([(-10, -14), (-8, -22), (0, -27), (8, -24), (11, -16), (13, -6, 1), (6, -3), (-6, -3), (-12, -6, 1)]), RED[2], RED_E)
    s.on(U([(-13, -9), (-4, -8), (2, -5), (10, -12), (12, -22), (15, 0), (-13, 0)]), RED[1], m)
    s.on(U([(-12, -5), (0, -5), (9, -7), (12, -13), (15, 0), (-13, 0)]), RED[0], m)
    s.on(U([(-9, -15), (-7, -22), (0, -26), (1, -22), (-4, -19), (-6, -12)]), RED[3], m)
    s.on(U([(-6, -21), (-2, -24.5), (-1, -22), (-5, -19)]), RED[4], m)
    s.on(U([(1.6, -29), (5, -29), (6, -19), (2.6, -19)]), GOLD[2], m, False)
    s.on(U([(1.6, -29), (3.4, -29), (4.4, -19), (2.6, -19)]), GOLD[3], m, False)
    # keyhole visor
    cx, cy = map(round, U([(4, -14)])[0])
    disc = lambda r: (s.xx - cx - .5)**2 + (s.yy - cy - .5)**2 <= r * r
    tri = lambda w0, w1, h: s.mask([(cx + .5 - w0, cy), (cx + .5 + w0, cy), (cx - .5 + w1, cy + h), (cx - .5 - w1, cy + h)])
    s.put((disc(4.9) | tri(3.2, 4.8, 9)) & m, GOLD[1])
    s.put((sh(disc(4.9) | tri(3.2, 4.8, 9), -1, -1)) & (disc(4.9) | tri(3.2, 4.8, 9)) & m, GOLD[2])
    s.put(disc(3.6) | tri(1.6, 3.4, 8), INK)
    s.px(GOLD[3], (cx, cy - 1), (cx + 1, cy - 1), (cx, cy), (cx + 1, cy))
    s.px(GOLD[4], (cx, cy - 1))
    # hinge bolt
    BU(-7.5, -11, 2.1, ramp=GOLD, edge=GOLD_E, glint=False)
    # near arm swung back
    BU(-18, 3, 3.8)
    fist(s, *U([(-24.5, 6)])[0], a=165)
    BU(-11, -1, 6)
    s.on([(q[0], q[1]) for q in U([(-18, 2.4), (-4, 2.4), (-4, 4.2), (-18, 4.2)])], GOLD[2], s.last, False)
    # key hand, drawn over the shaft
    fist(s, hx - .5, hy, a=0)


def block(s, x, y, a, b, h, chips=(), spots=()):
    """Isometric chunk, 2:1: a to the right, b to the left. The underside tapers to broken steps."""
    T, Rr, L, D = (x, y), (x + a, y + a / 2), (x - b, y + b / 2), (x + a - b, y + (a + b) / 2)
    dx, dy = D
    under = [(Rr[0], Rr[1] + 2), (Rr[0] - 2, Rr[1] + h * .5), (Rr[0] - a * .28, Rr[1] + h * .85), (dx + a * .32, dy + h * .8),
             (dx + 2, dy + h), (dx - b * .3, dy + h * .95), (dx - b * .62, dy + h * .5), (L[0] + 2, L[1] + h * .5), (L[0], L[1] + 2)]
    full = s.shape([T, Rr, *under, L], '#73426a', ROCK_E, False)
    left = s.on([L, D, (dx, dy + 40), (L[0], L[1] + 40)], '#47325e', full, False)
    s.on([(dx, dy - 1), (dx + 1.5, dy - 2), (dx + 1.5, dy + 40), (dx, dy + 40)], '#855072', full, False)
    s.on([(L[0], L[1] + h * .55), (dx, dy + h * .62), (dx, dy + 40), (L[0], dy + 40)], '#352450', full, False)
    s.on([(dx + 2.5, dy + h * .66), (Rr[0], Rr[1] + h * .4), (Rr[0], dy + 40), (dx + 2.5, dy + 40)], '#5a3560', full, False)
    s.on([T, Rr, D, L], '#f0c874', full, False)
    top = s.on([(x, y - 1), (Rr[0], Rr[1] - 1.6), (dx, dy - 1.8), (L[0], L[1] - 1.6)], '#bd8656', full, False)
    for side, f, n in chips:                                 # bites out of the front rim, on the 2:1 edge
        for i in range(n):
            px, py = (int(x - b + f + i), int(y + b / 2 + (f + i) / 2)) if side == 'l' else (int(dx + f + i), int(dy - (f + i) / 2))
            s.px('#47325e' if side == 'l' else '#73426a', (px, py - 1), (px, py)); s.px('#f0c874', (px, py - 2))
            if 0 < i < n - 1: s.px('#47325e' if side == 'l' else '#73426a', (px, py - 2)); s.px('#f0c874', (px, py - 3))
    for hx, hy, w, g, c in spots: s.put((s.xx >= x + hx) & (s.xx < x + hx + w) & (s.yy >= y + hy) & (s.yy < y + hy + g) & full, c)
    return top


def coin(s, x, y, w, h):
    """Spinning coin: rounded slab w by h with a lit face and a shaded edge."""
    m = (np.abs((s.xx - x) / (w / 2))**2.6 + np.abs((s.yy - y) / (h / 2))**2.6) <= 1
    s.put(grow(m) & ~m, GOLD_E); s.put(m, GOLD[2])
    s.put(m & ~sh(m, -1, -1), GOLD[1]); s.put(m & ~sh(m, 1, 1), GOLD[3])
    if w > 4 and h > 4: s.put((np.abs(s.xx - x) < 1) & (np.abs(s.yy - y) < 2), GOLD[0])


def props(s):
    top = block(s, 94, 98, 27, 25, 16, chips=[('l', 5, 5), ('r', 6, 6), ('r', 19, 4)], spots=[(17, 23, 4, 3, '#5a3560'), (8, 31, 3, 2, '#5a3560'), (22, 16, 2, 2, '#98587a'), (-20, 17, 4, 2, '#5d4676'), (-9, 24, 3, 2, '#352450'), (-16, 21, 2, 2, '#352450'), (-15, 9, 3, 1, '#98663f'), (17, 11, 4, 1, '#98663f'), (12, 17, 3, 1, '#98663f')])
    # keyhole carved into the top face, laid out in the block's own isometric plane
    hole = ((s.xx - 95.5) / 7.5)**2 + ((s.yy - 106.5) / 3.8)**2 <= 1
    hole |= s.mask([(92.5, 108), (98.5, 108), (101.5, 115), (89.5, 115)])
    hole &= top
    s.put(sh(hole, 0, 1) & top, '#f0c874'); s.put(hole, '#6e3f68'); s.put(hole & ~sh(hole, 0, 2), '#38182c')
    block(s, 64, 114, 17, 14, 12, chips=[('r', 6, 5)], spots=[(9, 17, 3, 2, '#5a3560'), (-8, 14, 3, 2, '#5d4676'), (-2, 7, 4, 1, '#98663f'), (5, 10, 2, 1, '#98663f')])
    block(s, 131, 124, 10, 9, 8, chips=[('l', 3, 3)], spots=[(4, 10, 2, 2, '#5a3560')])
    coin(s, 52, 106, 7, 8); coin(s, 133, 103, 4, 8); coin(s, 143, 114, 8, 4)


def scene(sprite):
    yy, xx = np.mgrid[0:H, 0:W]
    dia = np.abs((xx + 4) % 16 - 7.5) + np.abs((yy + 3) % 16 - 7.5) < 8
    out = np.zeros((H, W, 3), np.uint8)
    out[:] = rgb('#eac869'); out[dia] = rgb('#fadb51')
    a = sprite[..., 3] > 0
    out[sh(a, 2, 2)] = rgb('#cf9553')
    out[a] = sprite[a][:, :3]
    return Image.fromarray(out)


if __name__ == '__main__':
    h = Art(); hero(h); h.ink()
    pr = Art(); props(pr); pr.ink()
    full = pr.p.copy(); a = h.p[..., 3] > 0; full[a] = h.p[a]
    img = scene(full)
    img.save('concept_1x.png'); img.resize((W * 8, H * 8), 0).save('concept.png')
    spr = Image.fromarray(h.p); spr = spr.crop(spr.getbbox())
    spr.save('hero_1x.png'); spr.resize((spr.width * 8, spr.height * 8), 0).save('hero_8x.png')
    print(spr.size, len(spr.getcolors()))
