"""Bo, the Harpoon: Deckhand -> Harpooner -> Sea Captain -> Kraken Lord."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *

TAN = ("#a8704f", "#d19b6d", "#edc598")
DEEP = ("#17405a", "#23667a", "#4fa3a8")


def face(c, col=TAN, y=0, eye=INK, glint="#ffffff", blush="#e58a72"):
    m = c.sp([(-11, -19 + y), (-12, -29 + y), (-4, -36 + y), (8, -36 + y), (15, -29 + y), (14, -19 + y), (6, -14 + y), (-4, -14 + y)], col, sh=2)
    eyes(c, 2, -28 + y, 8, 3, 5, col=eye, glint=glint)
    if blush:
        c.dot(-1, -21 + y, 3, 1, blush); c.dot(12, -21 + y, 2, 1, blush)
    return m


def rope(c, pts, w=2.4, col="cream"):
    c.st(pts, w, w, col, ol=1, sh=0)


def coil(c, x, y, r=5):
    c.el(x, y, r, r, "cream", ol=1, sh=1)
    m = c.raster([c.ell(x, y, r * .45)]); c.put(m, INK)
    q = c.raster([c.ell(x, y, r * .78)]) & ~c.raster([c.ell(x, y, r * .62)]); c.put(q, RAMP["cream"][0])


def harpoon(c, L=26, back=14, head="steel", haft="wood", s=1.0):
    c.st([(-back, 0), (L, 0)], 2.8, 2.8, haft, sh=1)
    m = c.pg([(L - 2, -2.4 * s), (L + 6 * s, -2.6 * s), (L + 3 * s, -7 * s), (L + 17 * s, 0), (L + 3 * s, 7 * s), (L + 6 * s, 2.6 * s), (L - 2, 2.4 * s)], head, sh=0)
    c.dpg(m, [(L - 4, .3), (L + 20 * s, .3), (L, 9 * s)], ramp(head)[0])
    c.st([(L - 3, -2.4), (L - 3, 2.4)], 3, 3, "red", ol=1, sh=0)


def anchor(c, L=22, s=1.0, col="iron", glow=None):
    """Anchor swung by its ring end: shank along +x, flukes at the far end."""
    c.st([(-7, 0), (L, 0)], 4 * s, 4 * s, col, sh=1)
    c.st([(8, -7 * s), (8, 7 * s)], 3.4 * s, 3.4 * s, "wood", sh=1)
    m = c.sp([(L - 1, -3 * s), (L - 5 * s, -9 * s), (L - 12 * s, -15 * s, 1), (L - 3 * s, -15 * s), (L + 5 * s, -9 * s), (L + 8 * s, 0), (L + 5 * s, 9 * s), (L - 3 * s, 15 * s), (L - 12 * s, 15 * s, 1), (L - 5 * s, 9 * s), (L - 1, 3 * s)], col, sh=2)
    c.dst(m, [(L + 1 * s, -11 * s), (L + 5 * s, -3 * s), (L + 5 * s, 3 * s)], 1.8, 1.4, ramp(glow or col)[2])
    q = c.raster([c.ell(-10, 0, 5 * s)]) & ~c.raster([c.ell(-10, 0, 2.4 * s)])
    c.put(c.raster([c.ell(-10, 0, 6.4 * s)]) & ~c.raster([c.ell(-10, 0, 1.4 * s)]), INK); c.put(q, ramp(col)[1])


def deckhand(c, p):
    p.thrust(8, 13)
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        hand(c, -13 + p.off[0], -9 + p.off[1], TAN)
        m = c.sp([(-10, -2, 1), (-11, -12), (-6, -17), (7, -17), (10, -11), (10, -2, 1)], "white", sh=2)
        for y in (-13, -9): c.dst(m, [(-13, y), (13, y)], 2, 2, RAMP["blue"][1])
        c.pg([(-10, -6), (10, -6), (10, -1), (-10, -1)], "brown", ol=1, sh=1); c.dot(0, -5, 3, 3, RAMP["gold"][1])
        coil(c, -8, -5, 5)
        with c.at(0, p.head):
            face(c)
            c.dst(None, [(3, -18), (10, -18)], 1.6, 1.6, RAMP["clay"][0])
            c.sp([(-11, -30), (-18, -33 - s), (-24 - s, -29 + s, 1), (-18, -28), (-22 - s, -22 + s, 1), (-11, -25)], "red", sh=1)      # knot tails
            h = c.sp([(-13, -27, 1), (-13, -36), (-5, -42), (7, -42), (15, -36), (16, -28, 1), (2, -31)], "red", sh=2)
            for x, y in ((-6, -36), (3, -38), (10, -34)): c.dot(x, y, 2, 2, "#fff1cf")
            c.dst(h, [(-10, -36), (-4, -40)], 1.6, 1, RAMP["red"][2])
            c.dot(-11, -20, 3, 3, RAMP["gold"][1])                                 # ear ring
        x, y = 15 + p.hand[0], -11 + p.hand[1]
        rope(c, [(-8, -5), (2, -3), (x - 12, y + 1)], 2)
        with c.at(x, y, 10 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(12, -4), (42, -.6), (42, .6), (12, 4)]], "#fff1cf", a=int(200 * p.smear))
            harpoon(c, 11, 12, s=.72)
        hand(c, x, y, TAN)


def harpooner(c, p):
    p.thrust(9, 14)
    s = p.sway
    feet(c, p, "coal", 6.4, 5, 3.6)
    with c.at(p.x, p.y, p.lean):
        hand(c, -15 + p.off[0], -10 + p.off[1], TAN)
        m = c.sp([(-14, -2, 1), (-11, -14), (-6, -19), (8, -19), (12, -13), (14, -2, 1), (0, -.5)], "ochre", sh=3)
        c.dst(m, [(1, -19), (1, 0)], 1.4, 1.4, RAMP["ochre"][0])
        for y in (-14, -9, -4): c.dot(3, y, 2, 2, INK)
        c.st([(-10, -17), (0, -10), (11, -5)], 3, 3, "brown", ol=1, sh=0); coil(c, -9, -6, 6)
        with c.at(0, p.head):
            face(c, y=-1)
            # short beard
            c.sp([(-11, -25), (-8, -20), (4, -20), (13, -23), (14, -16), (5, -11), (-5, -12)], "bark", sh=1); c.dot(4, -19, 5, 1, TAN[0])
            # sou'wester
            h = c.sp([(-14, -32, 1), (-13, -41), (-5, -47), (7, -47), (15, -40), (17, -32, 1)], "ochre", sh=3)
            c.dst(h, [(-9, -37), (-5, -43), (1, -44)], 2, 1.2, RAMP["ochre"][2])
            c.sp([(-28 - s, -21 + s, 1), (-20, -33), (-6, -36), (10, -36), (23, -31, 1), (10, -31), (-6, -30), (-16, -25)], "ochre", sh=2)
            c.st([(-14, -36), (1, -38), (16, -35.6)], 3, 3, "brown", ol=1, sh=0)
        x, y = 17 + p.hand[0], -13 + p.hand[1]
        rope(c, [(-9, -6), (2, -3), (x - 14, y + 2)], 2.2)
        with c.at(x, y, 10 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(14, -5), (50, -.6), (50, .6), (14, 5)]], "#fff1cf", a=int(200 * p.smear))
            harpoon(c, 15, 15, s=.95)
        hand(c, x, y, TAN, 4)


def captain(c, p):
    p.thrust(10, 14)
    s = p.sway
    feet(c, p, "coal", 7.2, 5.4, 3.8)
    with c.at(p.x, p.y, p.lean):
        hand(c, -17 + p.off[0], -11 + p.off[1], "white", 4.2)
        m = c.sp([(-18 - s, -1, 1), (-13, -15), (-7, -22), (9, -22), (14, -14), (18, -1, 1), (9, -3), (0, -1), (-9, -3)], "navy", sh=3)
        c.pg([(-4, -20), (7, -20), (8, -2), (-5, -2)], "white", ol=1, sh=1)
        c.dst(None, [(-5, -19), (-6, -2)], 1.8, 1.8, RAMP["gold"][1]); c.dst(None, [(8, -19), (9, -2)], 1.8, 1.8, RAMP["gold"][1])
        c.st([(-14, -8), (14, -8)], 3.6, 3.6, "red", ol=1, sh=0); c.el(2, -8, 3, 3, "gold", ol=1, sh=0)
        for x in (-12, 14): c.el(x, -20, 5, 3.4, "gold", sh=1); c.dst(None, [(x - 3, -17), (x - 3, -14)], 1.2, 1.2, RAMP["gold"][1]); c.dst(None, [(x + 2, -17), (x + 2, -14)], 1.2, 1.2, RAMP["gold"][1])
        with c.at(0, p.head):
            face(c, y=-3)
            b = c.sp([(-12, -28), (-9, -21), (2, -23), (12, -25), (16, -27), (17, -16), (10, -8), (3 - s, -3, 1), (-5, -9), (-11, -16)], "bark", sh=2)
            c.dst(b, [(0, -18), (2 - s, -8)], 1.4, 1, RAMP["bark"][2]); c.dst(b, [(8, -19), (7 - s, -10)], 1.4, 1, RAMP["bark"][2]); c.dot(4, -21, 5, 1, TAN[0])
            c.dst(None, [(-12, -36), (14, -32)], 1.4, 1.4, INK)
            # tricorn with a white plume
            with c.at(0, -4):
                c.sp([(-8, -44, 1), (-14, -55), (-25 - s, -58 - s, 1), (-30 - s * 2, -48), (-22, -46), (-14, -40)], "white", sh=2)
                h = c.sp([(-13, -36, 1), (-12, -46), (-3, -52), (8, -51), (15, -44), (17, -36, 1)], "navy", sh=3)
                t = c.sp([(-23, -44, 1), (-14, -37), (0, -42), (12, -39), (27, -45, 1), (21, -34), (8, -31), (-8, -32), (-19, -35)], "navy", sh=2)
                c.dst(t, [(-22, -43), (-13, -35), (0, -39.4), (12, -36.6), (26, -44)], 1.8, 1.8, RAMP["gold"][1])
                c.el(1, -44, 4, 4, "gold", ol=1, sh=1); c.dot(-1, -45, 1, 2, INK); c.dot(2, -45, 1, 2, INK)
        x, y = 18 + p.hand[0], -14 + p.hand[1]
        for k in range(4):                                                         # chain to the belt
            t = k / 3.4; c.el(2 + (x - 14) * t, -6 + 3 * math.sin(t * 3) + (y + 6) * t, 2.4, 1.9, "steel", ol=1, sh=0)
        with c.at(x, y, 12 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(14, -9), (48, -1), (48, 1), (14, 9)]], "#fff1cf", a=int(200 * p.smear))
            anchor(c, 21, .92, "steel")
        hand(c, x, y, "white", 4.4)


def krakenlord(c, p):
    p.thrust(10, 15)
    s = p.sway
    G = ("#1f7a80", "#34b3a8", "#8ae8cf")
    def tent(pts, w, ph=0):
        m = c.st(pts, w, 2.4, "plum", sh=2)
        for i in range(1, len(pts)):
            c.dot(pts[i][0] - 1, pts[i][1], 2, 2, RAMP["pink"][2])
    with c.at(p.x, p.y, p.lean):
        a = p.t * 2 * math.pi
        w = lambda k: 2.4 * math.sin(a + k)
        # tentacles behind and below
        tent([(-8, -20), (-22, -26 + w(0)), (-33, -20 + w(1)), (-38, -30 + w(2))], 8)
        tent([(-8, -10), (-22, -10 + w(1)), (-32, -4), (-36, -12 + w(3))], 8)
        tent([(-4, -8), (-14, -3), (-22, 0), (-27, -4 + w(2) * .5)], 8)
        tent([(6, -8), (14, -3), (21, 0), (27, -4 + w(1) * .5)], 8)
        tent([(1, -6), (0, -2), (-6, 0), (-11, -2)], 8); tent([(3, -6), (6, -2), (10, 1), (14, -1)], 7)
        m = c.sp([(-15, -6, 1), (-14, -17), (-8, -25), (10, -25), (16, -16), (16, -6, 1), (0, -3)], DEEP, sh=3)
        c.pg([(-5, -22), (8, -22), (9, -6), (2, -3), (-6, -6)], "plum", ol=1, sh=1)
        c.st([(-14, -9), (15, -9)], 3.4, 3.4, "gold", ol=1, sh=0); c.el(2, -9, 3.6, 3.6, G, ol=1, sh=0)
        c.sp([(-19, -21), (-15, -30, 1), (-9, -27), (-6, -20), (-12, -17)], "clay", sh=2); c.sp([(9, -21), (14, -30, 1), (19, -27), (21, -19), (15, -16)], "clay", sh=2)     # coral shoulders
        hand(c, -19 + p.off[0], -14 + p.off[1], G, 4.4)
        with c.at(0, p.head):
            face(c, G, -5, eye="#fff6c8", glint=None, blush=None)
            c.dst(None, [(-1, -35), (6, -33)], 2, 2, G[0]); c.dst(None, [(9, -33), (15, -35)], 2, 2, G[0])
            # tentacle beard
            for x, L, k in ((-9, 15, 0), (13, 14, 3), (-3, 20, 1), (8, 19, 2), (3, 23, 4)):
                c.st([(x, -23), (x - 1 + w(k) * .5, -23 + L * .5), (x + w(k), -23 + L)], 5.6, 2, "plum", sh=1); c.dot(x - 1, -18, 2, 1, RAMP["pink"][2])
            # coral crown
            h = c.sp([(-14, -38, 1), (-15, -46), (-9, -52), (8, -53), (16, -46), (17, -38, 1), (2, -41)], DEEP, sh=3)
            for x, r, L in ((-11, 112, 15), (-3, 98, 20), (6, 82, 20), (14, 64, 15)):
                with c.at(x, -48, r):
                    c.st([(0, 0), (L * .5, 1), (L, -1)], 4, 2.6, "clay", sh=1); c.st([(L * .45, 0), (L * .75, 5)], 3, 2.2, "clay", ol=1, sh=0)
            c.st([(-15, -42), (1, -45), (17, -42)], 4.4, 4.4, "gold", ol=1, sh=1); c.el(2, -45, 3.4, 3.4, "pink", ol=1, sh=1)
        x, y = 20 + p.hand[0], -17 + p.hand[1]
        with c.at(x, y, 12 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(14, -11), (52, -1), (52, 1), (14, 11)]], G[2], a=int(210 * p.smear))
            anchor(c, 24, 1.05, "gold", None)
            c.el(24, 0, 4, 4, G, ol=1, sh=0); c.dot(23, -1, 2, 2, "#ffffff")
        hand(c, x, y, G, 4.6)
    c.aura("#8ae8cf", 1, 200)


krakenlord.shadow = 26; captain.shadow = 19
FORMS = {"hero_hook_f1": deckhand, "hero_hook_f2": harpooner, "hero_hook_f3": captain, "hero_hook_f4": krakenlord}


def tentacle(c, p):
    a = p.t * 2 * math.pi
    w = lambda k, m: m * math.sin(a + k)
    pts = [(0, 1), (-3 + w(0, 2), -14), (4 + w(.8, 5), -28), (-1 + w(1.6, 8), -42), (8 + w(2.4, 11), -52)]
    m = c.st(pts, 15, 4, "plum", sh=3)
    for i in range(1, 9):
        q = catmull(pts, False, 8)[i * 3]; c.on(m, [c.ell(q[0] + 2.4 * (1 - i / 11), q[1], 2.6 * (1 - i / 14), 2 * (1 - i / 14))], RAMP["pink"][2])
    c.on(None, [c.ell(0, 1, 13, 4)], "#34b3a8", a=170); c.on(None, [c.ell(0, 1, 9, 2.4)], "#8ae8cf", a=170)


tentacle.shadow = 15
FORMS["sum_tentacle"] = tentacle
