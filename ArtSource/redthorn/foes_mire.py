"""Campaign 2, Glowmire: teal, plum and toxic lime. Same void faces and yellow eyes as the Redthorn band."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_bow import _leaf


def _reed(c, x, y, L, rot, p, col="brown"):
    with c.at(x, y, rot + p.sway * 5):
        c.st([(0, 0), (L, 0)], 1.8, 1.8, "moss", ol=1, sh=0)
        c.st([(L * .55, 0), (L * .85, 0)], 4.4, 4.4, col, ol=1, sh=1)


def tadling(c, p):
    """Swarmer: hopping frog under a lily pad, all mouth."""
    if p.k >= 0:
        p.x, p.y, p.lean, p.sq = [(-3, 0, 8, .16), (5, -9, -10, -.12), (12, -6, -16, -.06), (12, 0, -6, .14), (5, 0, 0, .05), (1, 0, 0, 0)][p.k]
        op = [0, .7, 1, .3, 0, 0][p.k]
    else:
        op = 0
        if p.anim == "walk":
            h = [0, .6, 1, .8, .3, 0][p.i]
            p.y, p.sq, p.lean, p.fl, p.fr = -11 * h, .14 - .24 * h, 8 - 16 * p.t, (-3 * h, 3 * h), (-3 * h, 3 * h)
    with c.at(p.x, p.y, p.lean, 1 + p.sq, 1 - p.sq, snap=False):
        for x, f in ((-12, p.fl), (12, p.fr)):
            c.el(x + f[0], -4 + f[1], 7, 5, "teal", sh=1); c.el(x + 3 + f[0], -1.6 + f[1], 5, 2.2, "mint", ol=1, sh=0)
        m = c.sp([(-17, -6), (-17, -17), (-8, -26), (8, -26), (18, -18), (18, -7), (8, -1), (-8, -1)], "teal", sh=3)
        c.dsp(m, [(-10, -4), (0, -9 - op * 3), (17, -10), (14, -2), (0, 0)], RAMP["mint"][1])
        for x, y in ((-12, -16), (-9, -20), (-14, -10)): c.del_(m, x, y, 1.6, 1.3, RAMP["teal"][2])
        # brow band of void with eyes on stalks
        for x in (0, 12):
            c.el(x, -27, 6, 6, "teal", sh=1); c.el(x + 1, -27, 4.4, 4.4, "void", ol=0, sh=0); c.dot(x - 0, -29, 4, 4, YEL)
        if op > .1:
            c.on(m, [catmull([(-4, -13), (8, -16 - op * 3), (19, -14), (17, -6), (6, -4 + op)])], INK); c.dsp(m, [(3, -7), (10, -9), (15, -7), (10, -4)], RAMP["rose"][1])
            if op >= .7: c.st([(14, -10), (24, -13), (32 + op * 4, -11)], 4, 5, "rose", ol=2, sh=1)
        else:
            c.dst(m, [(-6, -14), (6, -11), (18, -15)], 1.8, 1.8, INK)
        c.dot(8, -18, 1, 2, INK); c.dot(12, -18, 1, 2, INK)
        with c.at(-5, -31, 10 + p.sway * 3):
            l = c.sp([(-12, 1), (-8, -4), (2, -6), (11, -3), (13, 1), (3, 0, 1), (4, 4), (-5, 4)], "lime", sh=1); c.dst(l, [(3, 0), (-9, 0)], 1, 1, RAMP["lime"][0]); c.dst(l, [(3, 0), (-2, -5)], 1, 1, RAMP["lime"][0])
            c.sp([(-3, -4), (-5, -9, 1), (-1, -7), (1, -11, 1), (3, -7), (7, -9, 1), (5, -4)], "pink", ol=1, sh=1)


def shellback(c, p):
    """Snail knight: hides behind a door-sized shell, short club."""
    p.melee(80, -60, 10, -6)
    s = p.sway
    with c.at(p.x, p.y * .4, p.lean * .5):
        sl = (math.cos(p.t * 2 * math.pi) * 2) if p.anim == "walk" else 0
        c.sp([(-26 - sl, 0, 1), (-16, -5), (0, -10), (12, -9), (17 + sl, -2), (12, 1), (-10, 1)], "plum", sh=2)
        c.dst(None, [(-20, -.6), (12, -.4)], 2, 2, RAMP["plum"][2])
        with c.at(6, p.head):
            m = c.sp([(-8, -6), (-9, -18), (-6, -28), (4, -31), (12, -26), (13, -14), (8, -6)], "plum", sh=2)
            c.on(m, [catmull([(-3, -18), (-1, -26), (8, -27), (13, -22), (10, -15), (3, -14)])], INK)
            vfoe(c, 0, -24, 7, 4, 4)
            for x, a in ((-2, 108), (7, 72)):
                with c.at(x, -30, a + s * 6):
                    c.st([(0, 0), (9, 0)], 2.6, 2.6, "plum", ol=2, sh=0); c.el(11, 0, 3, 3, "lime", ol=1, sh=1)
        if p.smear: arc_smear(c, 18, -14, 12, 32, 84, -36, a=int(230 * p.smear))
        with c.at(19 + p.hand[0], -10 + p.hand[1], 40 + p.wa):
            c.st([(-5, 0), (6, 0), (14, 0)], 3.4, 8, "wood", sh=2)
            for x, y in ((9, -5), (15, -5), (13, 5)): c.pg([(x - 1.6, y * .7), (x + 1.6, y * .7), (x, y * 1.7)], "bone", ol=1, sh=0)
        hand(c, 19 + p.hand[0], -10 + p.hand[1], "plum", 4)
        with c.at(-9 + p.off[0] * .4, -20 + p.off[1], -4):
            m = c.el(0, 0, 17, 17, "turq", sh=4)
            pts = [(1 + (14.5 - i * .56) * math.cos(i * .42 + .4), (14.5 - i * .56) * -math.sin(i * .42 + .4)) for i in range(25)]
            c.dst(m, pts, 2.6, 1.6, RAMP["teal"][0])
            c.dsp(m, [(-12, -8), (-6, -14), (0, -14), (-7, -9)], RAMP["turq"][2])
            for a in (100, 145, 190): c.pg([(17 * math.cos(math.radians(a - 8)), -17 * math.sin(math.radians(a - 8))), (24 * math.cos(math.radians(a)), -24 * math.sin(math.radians(a))), (17 * math.cos(math.radians(a + 8)), -17 * math.sin(math.radians(a + 8)))], "bone", sh=1)


def dartfly(c, p):
    """Ranged: a mosquito that spits stingers."""
    hov = [0, 1, 2, 3, 2, 1][p.i]
    wing = p.i % 2
    if p.k >= 0: p.x, p.lean = [(-3, 12), (-5, 18), (4, -8), (3, -4), (1, 0), (0, 0)][p.k]
    s = p.sway
    with c.at(p.x, -13 - hov, p.lean):
        c.alpha = 215
        for k, a in enumerate(((150, 118) if wing else (172, 140))):
            with c.at(-2, -20, a):
                w = c.sp([(0, 0, 1), (10, -7), (25, -6), (28, 0), (20, 5), (8, 3)], "ghost", ol=1, sh=0); c.dst(w, [(2, 0), (24, -2)], 1, 1, RAMP["ghost"][2])
        c.alpha = 255
        for x, x2 in ((-3, -9), (2, -2), (7, 6)):
            c.st([(x, -7), (x2 + s, 1), (x2 - 2 + s, 7)], 1.8, 1.4, INK, ol=0, sh=0)
        b = c.sp([(-2, -14), (-12, -13), (-23, -4 + s), (-30, 4 + s, 1), (-20, 3 + s), (-8, -2), (0, -5)], "violet", sh=2)
        for x in (-9, -15, -21): c.dst(b, [(x, -16), (x - 2, 6)], 2.4, 2.4, RAMP["lime"][1])
        c.sp([(-7, -5), (-9, -15), (0, -22), (9, -17), (9, -6), (1, -2)], "plum", sh=2)
        c.sp([(-8, -14), (0, -20), (10, -14), (8, -10, 1), (4, -13), (0, -8, 1), (-4, -12), (-8, -9, 1)], "lime", ol=1, sh=1)
        with c.at(6, p.head):
            m = c.sp([(-10, -20), (-9, -30), (1, -35), (11, -30), (12, -20), (3, -15)], "violet", sh=2)
            c.on(m, [catmull([(-4, -21), (-3, -29), (6, -31), (13, -26), (10, -18), (3, -17)])], INK)
            vfoe(c, -1, -27, 7, 4, 4)
            c.st([(-3, -34), (-7, -41), (-14, -42 + s * 2)], 1.8, 1.4, INK, ol=0, sh=0); c.st([(4, -35), (5, -42), (0, -46 + s * 2)], 1.8, 1.4, INK, ol=0, sh=0)
            L = 20 if p.k not in (2, 3) else 12
            c.pg([(8, -23.4), (8 + L, -20), (8, -18.6)], "bone", sh=0, ol=2)
            c.pg([(8, -20.4), (8 + L, -20), (8, -18.6)], RAMP["bone"][0], ol=0, sh=0)
            if p.k == 2: c.on(None, [[(22, -22), (46, -20), (22, -18)]], RAMP["lime"][2], a=230)


def eel(c, p):
    """Lancer: an eel in a kelp cloak with a trident."""
    p.thrust(9, 16)
    s = p.sway
    with c.at(p.x, p.y * .5, p.lean * .8):
        w = math.sin(p.t * 2 * math.pi) * 3
        c.st([(-26 + w, -4), (-20, -1 - w * .3), (-10, -3), (0, -5)], 4, 13, "teal", sh=2)
        c.pg([(-24 + w, -4), (-35 + w, -13), (-32 + w, -4), (-36 + w, 3)], "turq", sh=1)
        m = c.sp([(-9, -2), (-10, -14), (-8, -28), (2, -32), (9, -26), (10, -12), (8, -1), (0, 1)], "teal", sh=3)
        c.dsp(m, [(1, -1), (0, -14), (7, -16), (10, -6)], RAMP["mint"][1])
        c.sp([(-13, -13, 1), (-11, -23), (0, -20), (12, -23), (14, -14, 1), (9, -17), (5, -10, 1), (0, -16), (-5, -10, 1), (-8, -16)], "moss", sh=1)
        with c.at(0, p.head):
            c.sp([(-8, -30), (-17, -38), (-19 - s, -48, 1), (-12, -45), (-10, -54 - s, 1), (-4, -47), (1, -55, 1), (3, -44)], "turq", sh=2)
            m = c.sp([(-11, -28), (-10, -40), (0, -46), (13, -41), (21, -32), (19, -26), (6, -22), (-6, -22)], "teal", sh=3)
            c.dsp(m, [(-4, -22), (4, -27), (20, -28), (14, -23)], RAMP["mint"][1])
            c.on(m, [catmull([(-2, -32), (0, -40), (9, -40), (15, -35), (11, -30), (4, -29)])], INK)
            vfoe(c, 2, -37, 7, 4, 4)
            c.dst(m, [(6, -26.6), (20, -28.4)], 1.4, 1.4, INK)
            for x in (10, 15): c.pg([(x - 1.6, -27.6), (x + 1.6, -27.8), (x, -23.4)], "white", ol=0, sh=0)
        with c.at(15 + p.hand[0], -13 + p.hand[1], 12 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(20, -7), (52, -.6), (52, .6), (20, 7)]], "#b4ecc4", a=int(200 * p.smear))
            c.st([(-20, 0), (17, 0)], 2.8, 2.8, "bark", sh=1)
            c.st([(17, -5.6), (17, 5.6)], 2.6, 2.6, "gold", ol=2, sh=0)
            for y, L in ((-5.6, 27), (0, 31), (5.6, 27)):
                c.pg([(16, y - 1.6), (L - 4, y - 2.2), (L, y), (L - 4, y + 2.2), (16, y + 1.6)], "gold", ol=1, sh=0)
        hand(c, 15 + p.hand[0], -13 + p.hand[1], "teal", 4); hand(c, 3 + p.hand[0], -12 + p.hand[1], "teal", 3.6)


def hexwitch(c, p):
    """Elite: Bog Hexer, a hunched toad witch with a will-o'-wisp lantern."""
    p.cast(8)
    s = p.sway
    feet(c, p, "moss", 9, 6, 3.4)
    with c.at(p.x, p.y, p.lean):
        m = c.sp([(-20, -1, 1), (-19, -16), (-12, -28), (6, -29), (17, -18), (18, -1, 1), (9, -4, 1), (2, 0, 1), (-6, -4, 1), (-13, 0, 1)], "plum", sh=4)
        c.dst(m, [(-14, -20), (-16, -5)], 2, 1.4, RAMP["plum"][0]); c.dst(m, [(10, -14), (12, -4)], 2, 1.4, RAMP["plum"][0])
        for x, y, w in ((-10, -12, 5), (4, -9, 6), (-3, -19, 4)):
            q = c.raster([[(x - w, y - w), (x + w, y - w), (x + w, y + w), (x - w, y + w)]]) & m; c.put(q, RAMP["teal"][1]); c.dst(m, [(x - w, y), (x + w, y)], 1, 1, RAMP["teal"][0])
        c.sp([(-18, -20), (-8, -30), (4, -27), (16, -30), (20, -18, 1), (12, -20), (8, -14, 1), (0, -20), (-6, -13, 1), (-11, -20), (-19, -14, 1)], "moss", sh=2)
        for x, y in ((-9, -17), (3, -18)): c.pg([(x - 1.8, y), (x + 1.8, y), (x, y + 6)], "bone", ol=1, sh=0)
        with c.at(2, p.head):
            m = c.sp([(-19, -28), (-18, -39), (-8, -47), (10, -47), (21, -39), (22, -29), (12, -21), (-10, -21)], "croc", sh=3)
            c.dsp(m, [(-14, -23), (0, -28), (20, -30), (14, -21), (0, -19)], RAMP["croc"][2])
            c.on(m, [catmull([(-9, -34), (-6, -42), (6, -43), (18, -41), (20, -34), (6, -31)])], INK)
            vfoe(c, -1, -40, 10, 5, 5)
            c.dst(m, [(-12, -28), (4, -26), (21, -30)], 1.8, 1.8, INK)
            for x, y in ((-14, -34), (-12, -31), (17, -26)): c.del_(m, x, y, 1.8, 1.6, RAMP["lime"][1])
            # witch hat of bark and moss
            h = c.sp([(-14, -45, 1), (-11, -57), (-13, -66), (-26 - s * 1.5, -73 + s, 1), (-6, -74), (5, -63), (14, -46, 1)], "violet", sh=3)
            c.dst(h, [(-7, -52), (-6, -60), (-10, -68)], 2, 1, RAMP["violet"][2])
            c.sp([(-27, -42), (-12, -49), (4, -50), (18, -48), (31, -40), (16, -42), (2, -43), (-14, -41)], "violet", sh=2)
            c.st([(-13, -50.5), (1, -52), (14, -50)], 4, 4, "lime", ol=1, sh=0); c.sp([(4, -56), (9, -51), (4, -46), (-1, -51)], "gold", ol=1, sh=1)
        hand(c, -19 + p.off[0], -13 + p.off[1], "croc", 5)
        x, y = 24 + p.hand[0], -15 + p.hand[1]
        with c.at(x, y, 80 + p.wa):
            c.st([(-15, 0), (4, 1), (20, -1), (28, -8), (24, -14)], 4, 3, "bark", sh=1)
        lx, ly = x + 9 + (p.wa * -.25), y - 20 + (0 if p.k < 0 else 3)
        g = min(1.6, p.glow)
        c.on(None, [c.ell(lx, ly + 6, 9 + 4 * g)], RAMP["lime"][2], a=70)
        c.pg([(lx - 5, ly), (lx + 5, ly), (lx + 6.5, ly + 12), (lx - 6.5, ly + 12)], "coal", ol=2, sh=1)
        c.pg([(lx - 3.4, ly + 2.4), (lx + 3.4, ly + 2.4), (lx + 4.4, ly + 10), (lx - 4.4, ly + 10)], RAMP["lime"][1], ol=0, sh=0)
        c.sp([(lx - 2, ly + 9), (lx - 2.4, ly + 6), (lx, ly + 2.4, 1), (lx + 2.4, ly + 6), (lx + 2, ly + 9)], "#ffffff", ol=0, sh=0)
        hand(c, x, y, "croc", 5)


def gnash(c, p):
    """Boss: Captain Gnash, a crocodile who swings a ship's anchor."""
    p.melee(105, -58, 12, -13)
    s = p.sway
    c.sp([(-8, -16), (-24, -14), (-38, -5 + s), (-50, -11 + s * 2, 1), (-44, 0 + s), (-26, 0), (-8, -2)], "croc", sh=3)
    for x in (-20, -28, -36): c.pg([(x - 4, -13 - (x + 36) * .1 + s * .5), (x - 1, -20 - (x + 36) * .1 + s * .5), (x + 4, -13 - (x + 36) * .15 + s * .5)], "moss", sh=1)
    for x, f in ((-12, p.fl), (12, p.fr)):
        c.el(x + f[0] + p.x * .4, -4 + f[1], 8, 5.6, "croc", sh=2)
        for k in (2, 6): c.dot(x + f[0] + p.x * .4 + k, -2 + f[1], 2, 2, RAMP["bone"][2])
    with c.at(p.x, p.y, p.lean * .7):
        c.sp([(2, -40), (-16, -42), (-27 - s, -28), (-31 - s * 2, -6, 1), (-22 - s, -9), (-10, -4, 1)], "navy", sh=3)          # coat tail
        b = c.sp([(-17, -4), (-20, -20), (-13, -36), (5, -38), (18, -30), (20, -16), (15, -3)], "croc", sh=4)
        b2 = c.dsp(b, [(-3, -3), (-3, -20), (6, -28), (17, -20), (14, -2)], RAMP["bone"][1])
        for y in (-8, -13, -18, -23): c.dst(b, [(-4, y), (18, y - 1)], 1.2, 1.2, RAMP["bone"][0])
        c.sp([(-18, -4, 1), (-22, -20), (-14, -38), (-4, -38), (-7, -20), (-6, -3, 1)], "navy", sh=3)                             # open coat
        c.dst(None, [(-5, -36), (-8, -20), (-7, -4)], 2.4, 2.4, RAMP["gold"][1])
        c.sp([(12, -35), (19, -30), (21, -16), (17, -5, 1), (15, -18)], "navy", sh=1)
        c.st([(-20, -8), (0, -6), (18, -8)], 4.6, 4.6, "red", ol=1, sh=1); c.el(2, -6.6, 4, 4, "gold", ol=1, sh=1)
        c.el(-20 + p.off[0], -22 + p.off[1], 7.4, 7.4, "navy", sh=2); c.el(-23 + p.off[0], -12 + p.off[1], 5.6, 5.4, "croc", sh=1)
        # hook hand
        c.st([(-23 + p.off[0], -8 + p.off[1]), (-23 + p.off[0], -2 + p.off[1]), (-28 + p.off[0], 0 + p.off[1]), (-30 + p.off[0], -4 + p.off[1])], 2.6, 2, "steel", ol=1, sh=0)
        with c.at(4, p.head - 1, 0):
            op = 0 if p.k < 0 else [2, 5, 7, 5, 2, 0][p.k]
            # lower jaw
            c.sp([(-6, -37), (8, -34 + op * .4), (26, -33 + op), (35, -35 + op), (33, -30 + op), (18, -26 + op), (-2, -28)], "croc", sh=2)
            c.on(None, [catmull([(0, -40), (30, -40), (33, -35 + op), (8, -34 + op * .5)])], INK)
            for x in (12, 19, 26): c.pg([(x - 2.4, -34 + op * x / 30), (x + 2.4, -34 + op * x / 30), (x, -39.5 + op * x / 30)], "white", ol=1, sh=0)
            m = c.sp([(-17, -34), (-18, -48), (-8, -57), (6, -57), (13, -50), (24, -48), (33, -48), (39, -43), (36, -38), (20, -38), (6, -36), (-6, -32)], "croc", sh=3)
            c.dsp(m, [(-10, -50), (-2, -54), (6, -53), (-4, -48)], RAMP["croc"][2]); c.dst(m, [(18, -45.6), (32, -45.6)], 1.8, 1.4, RAMP["croc"][2])
            c.dot(33, -46, 3, 2, INK)
            for x in (10, 17, 24, 31): c.pg([(x - 2.4, -38.6), (x + 2.4, -38.6), (x, -32.6)], "white", ol=1, sh=0)
            c.on(m, [catmull([(-7, -45), (-3, -53), (6, -53), (11, -47), (6, -42), (-3, -41)])], INK)
            c.dot(2, -50, 5, 5, YEL); c.dot(2, -50, 2, 1, INK)
            c.el(-7, -45, 0.1, 0.1, INK, ol=0, sh=0)
            # captain's hat with skull
            h = c.sp([(-25, -50), (-18, -61), (-8, -70), (4, -71), (14, -63), (22, -55, 1), (8, -56), (-8, -53)], "navy", sh=3)
            c.dst(h, [(-24, -51), (-8, -55), (8, -58), (22, -56)], 2.6, 2.6, RAMP["gold"][1])
            c.el(-2, -62, 3.6, 3.2, "bone", ol=1, sh=0); c.dot(-4, -63, 2, 2, INK); c.dot(0, -63, 2, 2, INK); c.dot(-2, -60, 1, 2, INK)
            c.sp([(-14, -64), (-24 - s, -72), (-33 - s * 2, -68 + s, 1), (-25 - s, -63), (-17, -60)], "red", sh=2)
        if p.smear: arc_smear(c, 26, -20, 22, 62, 92, -34, "#8ae8cf", a=int(235 * p.smear))
        hx, hy = 28 + p.hand[0], -17 + p.hand[1]
        c.el(hx - 8, hy, 7, 7, "navy", sh=2)
        with c.at(hx, hy, -4 + p.wa * (1.45 if p.wa > 0 else .55)):
            c.st([(-14, 0), (30, 0)], 4.4, 4.4, "iron", sh=1)
            q = c.raster([c.ell(-17, 0, 5.6)]) & ~c.raster([c.ell(-17, 0, 2.6)]); c.put(c.raster([c.ell(-17, 0, 7.4)]) & ~c.raster([c.ell(-17, 0, 1.2)]), INK); c.put(q, RAMP["iron"][1])
            c.st([(-6, -7), (-6, 7)], 3.6, 3.6, "bark", sh=1)
            c.st([(18, -17), (28, -13), (33, 0), (28, 13), (18, 17)], 6, 6, "iron", sh=2)
            for k in (-1, 1): c.pg([(22, k * 13), (10, k * 17), (21, k * 23)], "iron", sh=1)
            c.st([(24, -13), (30, -2)], 1.6, 1.6, "iron", ol=0, sh=0); c.dst(None, [(20, -15.6), (29, -9)], 1.6, 1.2, RAMP["iron"][2])
        c.el(hx, hy, 6, 5.6, "croc", sh=1)


tadling.shadow = 18; shellback.shadow = 22; dartfly.shadow = 11; eel.shadow = 15; hexwitch.shadow = 22; gnash.shadow = 30
FORMS = {"mon_mire_tadling": tadling, "mon_mire_shellback": shellback, "mon_mire_dartfly": dartfly, "mon_mire_eel": eel, "mon_mire_hexer": hexwitch, "mon_mire_gnash": gnash}
