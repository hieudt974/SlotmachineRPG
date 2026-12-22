"""Campaign 3, Sunken Sands: ochre, bone and turquoise, with royal gold for the tyrant."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *


def scarab(c, p):
    """Swarmer: a scarab with a sun disc between its horns."""
    if p.k >= 0: p.x, p.lean = [(-4, 8), (6, -10), (13, -14), (10, -8), (4, 0), (1, 0)][p.k]
    s = p.sway
    a = p.t * 2 * math.pi
    for i, x in enumerate((-12, -2, 8)):
        o = math.sin(a + i * 2.1) * 2.4 if p.anim == "walk" else 0
        c.st([(x + p.x * .5, -8), (x - 5 + o + p.x * .4, -5), (x - 4 + o * 1.6 + p.x * .3, 0)], 3, 2, "coal", ol=1, sh=0)
    with c.at(p.x, p.y * .6 - 1, p.lean):
        m = c.sp([(-20, -7), (-17, -20), (-6, -27), (7, -25), (14, -16), (13, -6), (0, -3), (-14, -3)], "turq", sh=4)
        c.dst(m, [(8, -26), (-2, -19), (-18, -9)], 1.8, 1.8, RAMP["turq"][0])
        c.dsp(m, [(-12, -18), (-5, -24), (1, -23), (-7, -17)], RAMP["turq"][2])
        for x, y in ((-10, -9), (-3, -13), (4, -9)): c.del_(m, x, y, 1.8, 1.5, RAMP["gold"][1])
        with c.at(12, p.head):
            c.st([(3, -20), (9, -27), (6, -34)], 4, 2, "gold", sh=1); c.st([(-3, -20), (-9, -26), (-7, -34)], 4, 2, "gold", sh=1)
            c.el(-.5, -30, 4.4, 4.4, "red", ol=2, sh=1); c.dot(-3, -33, 2, 2, RAMP["red"][2])
            h = c.sp([(-9, -8), (-10, -17), (0, -23), (10, -17), (11, -8), (2, -3)], "sand", sh=2)
            c.on(h, [catmull([(-5, -10), (-4, -17), (4, -19), (11, -14), (9, -7), (2, -7)])], INK)
            vfoe(c, -2, -15, 7, 4, 4)
            for x, k in ((3, 0), (9, 1)): c.pg([(x - 2, -6), (x + 2.4, -6), (x + 3, -.5)], "bone", ol=1, sh=0)


def cactling(c, p):
    """Bruiser: a cactus boxer in full bloom."""
    p.thrust(8, 15)
    s = p.sway
    feet(c, p, "clay", 6.4, 5, 3.4)
    with c.at(p.x, p.y, p.lean):
        with c.at(-14 + p.off[0], -14 + p.off[1], 0):
            c.st([(6, 2), (-2, 2), (-4, -6)], 8, 8.6, "leaf", sh=2); c.el(-4, -10, 6.4, 6, "red", sh=2)
        m = c.sp([(-12, -3), (-14, -20), (-12, -38), (0, -46), (12, -39), (15, -20), (12, -3), (0, -1)], "leaf", sh=4)
        for x in (-6, 1, 8): c.dst(m, [(x * 1.1, -44), (x * 1.35, -22), (x, -2)], 1.4, 1.4, RAMP["leaf"][0])
        c.dst(m, [(-10, -34), (-11, -20)], 2, 1.4, RAMP["leaf"][2])
        c.on(m, [catmull([(-7, -24), (-6, -34), (4, -37), (14, -33), (14, -23), (4, -20)])], INK)
        vfoe(c, -1, -31, 8, 4, 5, mad=True)
        c.dst(None, [(2, -23.4), (9, -23.4)], 1.4, 1.4, RAMP["leaf"][1])
        for x, y, r in ((-14, -30, 165), (-15, -18, 180), (-13, -8, 195), (15, -14, 0), (15, -36, 25), (-8, -44, 120)):
            with c.at(x, y, r): c.pg([(-1, -1.6), (6, 0), (-1, 1.6)], "bone", ol=1, sh=0)
        # flower
        with c.at(-1, -46 + p.head):
            for a in range(5):
                an = math.radians(90 + a * 72 + s * 6); c.el(6 * math.cos(an), -4 - 5 * math.sin(an), 4, 4, "pink", ol=1, sh=1)
            c.el(0, -4, 3, 3, "gold", ol=1, sh=0)
        with c.at(17 + p.hand[0], -13 + p.hand[1]):
            if p.smear > .3: c.on(None, [[(-22, -6), (4, -7), (4, 7), (-22, 6)]], "#fff1cf", a=int(170 * p.smear))
            c.st([(-8, 3), (-1, 2)], 7, 7, "leaf", sh=1)
            g = c.sp([(-3, -7), (6, -9), (13, -4), (13, 5), (5, 8), (-3, 6)], "red", sh=3); c.dsp(g, [(3, -6), (8, -6), (9, -3), (4, -3)], RAMP["red"][2]); c.st([(-3, -5), (-3, 5)], 3, 3, "cream", ol=1, sh=0)


def jackal(c, p):
    """Lancer: a jackal guard of the tombs."""
    p.thrust(10, 17)
    s = p.sway
    feet(c, p, "coal", 6, 4.6, 3.2)
    with c.at(p.x, p.y, p.lean):
        hand(c, -14 + p.off[0], -10 + p.off[1], "coal", 4)
        c.sp([(-10, -2, 1), (-11, -13), (-5, -18), (7, -18), (12, -12), (10, -2, 1)], "coal", sh=2)
        k = c.pg([(-10, -9), (11, -9), (12, 0), (4, -1), (1, 2), (-3, -1), (-11, 0)], "bone", sh=1); c.dst(None, [(-10, -9), (11, -9)], 2.6, 2.6, RAMP["gold"][1])
        c.pg([(-2, -8), (4, -8), (3, 1), (-1, 1)], "turq", ol=1, sh=0)
        # broad collar
        q = c.sp([(-13, -15), (-9, -21), (1, -19), (12, -21), (15, -15), (8, -11), (1, -9.6), (-7, -11)], "gold", sh=1); c.dst(q, [(-11, -15.4), (1, -12.4), (13, -15.4)], 2, 2, RAMP["turq"][1])
        with c.at(0, p.head):
            for pts in ([(-12, -36), (-16 - s, -52), (-13 - s, -62, 1), (-5, -50), (-3, -40)], [(3, -40), (6, -53), (11 - s, -62, 1), (14, -48), (11, -38)]):
                c.sp(pts, "coal", sh=2)
            c.pg([(-11, -42), (-13 - s, -54), (-7, -45)], "gold", ol=0, sh=0); c.pg([(6.6, -45), (10 - s * .6, -54), (11, -43)], "gold", ol=0, sh=0)
            c.sp([(-11, -38), (-17, -30), (-18 - s, -14, 1), (-9, -17), (-7, -28)], "turq", sh=2)       # headcloth
            for y in (-31, -26, -21): c.dst(None, [(-17, y), (-9, y + 1)], 1.6, 1.6, RAMP["gold"][1])
            m = c.sp([(-11, -22), (-12, -34), (-3, -41), (8, -40), (15, -33), (25, -28), (26, -22), (17, -18), (4, -16)], "coal", sh=3)
            c.dst(m, [(-7, -36), (-2, -39), (4, -38)], 1.8, 1, RAMP["coal"][2])
            c.on(m, [catmull([(-3, -27), (-1, -34), (10, -35), (15, -30), (9, -25)])], INK)
            vfoe(c, 0, -32, 8, 4, 4)
            c.dot(24, -28, 3, 3, INK); c.dst(m, [(14, -21), (25, -23)], 1.4, 1.4, INK); c.pg([(18, -22.4), (21, -22.8), (19.6, -18.6)], "white", ol=0, sh=0)
            c.dst(m, [(12, -28), (17, -25)], 1.6, 1.2, RAMP["gold"][1])
        with c.at(17 + p.hand[0], -13 + p.hand[1], 14 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(22, -6), (54, -.6), (54, .6), (22, 6)]], "#ffe48a", a=int(200 * p.smear))
            spear(c, 17, 20, "gold", "bark", 1.15, tassel="turq")
        hand(c, 17 + p.hand[0], -13 + p.hand[1], "coal", 4)


def mummy(c, p):
    """Ranged: a mummy that slings clay pots of curse dust."""
    p.melee(70, -40, 9, -11)
    s = p.sway
    feet(c, p, "bone", 6, 4.8, 3.2)
    with c.at(p.x, p.y, p.lean):
        c.st([(-8, -15), (-17, -14 - s * 2), (-24 - s * 2, -8 + s * 2)], 4, 3, "bone", sh=1)
        hand(c, -13 + p.off[0], -11 + p.off[1], "bone", 4.2)
        m = c.sp([(-10, -2, 1), (-11, -13), (-5, -18), (7, -18), (12, -12), (10, -2, 1)], "bone", sh=2)
        for a, b in (((-11, -5), (11, -9)), ((-11, -11), (11, -14)), ((-9, -2), (10, -4))): c.dst(m, [a, b], 1.2, 1.2, RAMP["bone"][0])
        with c.at(0, p.head):
            c.st([(-10, -36), (-20 - s, -40), (-26 - s * 2, -34 + s * 2)], 4.4, 3, "bone", sh=1)
            m = c.sp([(-13, -20), (-15, -33), (-6, -44), (7, -44), (16, -34), (15, -20), (6, -14), (-6, -14)], "bone", sh=3)
            c.on(m, [catmull([(-9, -26), (-6, -32), (6, -33), (17, -31), (16, -24), (4, -22)])], INK)
            vfoe(c, 0, -31, 8, 4, 5)
            for a, b in (((-15, -36), (12, -42)), ((-15, -31), (-8, -33)), ((-13, -20), (15, -17)), ((-4, -46), (15, -35)), ((-14, -25), (-8, -25))): c.dst(m, [a, b], 1.3, 1.3, RAMP["bone"][0])
            c.pg([(-13, -39), (2, -44), (16, -38), (16, -34.4), (2, -39), (-14, -34.6)], "gold", ol=1, sh=1); c.el(3, -41, 2.8, 3.2, "turq", ol=1, sh=1)
        x, y = 17 + p.hand[0], -14 + p.hand[1]
        if p.k not in (2, 3):
            with c.at(x + 3, y - 7, p.wa * .3):
                m = c.sp([(-4, -6, 1), (4, -6, 1), (3, -3), (8, 2), (6, 9), (-6, 9), (-8, 2), (-3, -3)], "clay", sh=2); c.dst(m, [(-8, 2), (8, 2)], 2, 2, RAMP["turq"][1]); c.st([(-4.4, -7), (4.4, -7)], 2.4, 2.4, "clay", ol=1, sh=0)
                c.sp([(-2, -9), (-3, -13), (1, -17 - p.glow * 2, 1), (3, -12), (2, -9)], "lime", ol=1, sh=0)
        elif p.k == 2:
            c.on(None, [[(x + 4, y - 14), (x + 28, y - 10), (x + 4, y - 4)]], "#e2f57d", a=210)
        hand(c, x, y, "bone", 4.2)


def golem(c, p):
    """Elite: Sandstone Golem, slams the ground."""
    if p.k >= 0:
        p.y, p.lean, up = [(0, 6, .7), (-2, 8, 1), (0, -8, -.25), (0, -8, -.25), (0, -4, 0), (0, 0, 0)][p.k]
        p.sq = [0, -.04, .05, .03, 0, 0][p.k]
    else: up = 0
    s = p.sway
    for x, f in ((-11, p.fl), (11, p.fr)):
        c.pg([(x - 8 + f[0], f[1]), (x - 7 + f[0], -9 + f[1]), (x + 6 + f[0], -9 + f[1]), (x + 8 + f[0], f[1])], "sand", sh=2)
    def fist(x, y, near):
        h = c.pg([(x - 11, y - 5), (x - 6, y - 11), (x + 7, y - 11), (x + 11, y - 4), (x + 10, y + 7), (x + 4, y + 11), (x - 8, y + 10)], "sand", sh=4)
        c.dst(h, [(x - 6, y + 2), (x + 8, y + 1)], 2, 2, RAMP["turq"][1]); c.dst(h, [(x - 6, y - 6), (x - 1, y - 8)], 2, 1.4, RAMP["sand"][2])
        for k in (-3, 2, 7): c.dst(h, [(x + k, y + 5), (x + k, y + 11)], 1.2, 1.2, RAMP["sand"][0])
    fy = lambda b: b - 34 * max(0, up) + (12 if up < 0 else 0)
    with c.at(p.x, p.y, p.lean * .6, 1 + p.sq, 1 - p.sq, snap=False):
        c.st([(-16, -34), (-24 + p.off[0], fy(-24) + p.off[1])], 9, 8, "clay", sh=2); fist(-27 + p.off[0], fy(-13) + p.off[1], False)
        b = c.pg([(-19, -10), (-23, -30), (-17, -43), (16, -44), (22, -31), (18, -10), (8, -6), (-9, -6)], "sand", sh=5)
        c.dst(b, [(-17, -40), (14, -41)], 2.6, 2.6, RAMP["sand"][2])
        c.dst(b, [(-20, -14), (-10, -18), (-12, -26)], 1.6, 1, RAMP["sand"][0]); c.dst(b, [(17, -36), (11, -30), (14, -22)], 1.6, 1, RAMP["sand"][0])
        # glowing heart rune
        g = min(1.4, p.glow)
        c.on(b, [c.ell(0, -22, 10 + 1.5 * g)], RAMP["sand"][0]); c.el(0, -22, 7, 7, "turq", ol=1, sh=1); c.on(None, [c.ell(0, -22, 3 + g)], RAMP["turq"][2]); c.dst(b, [(0, -12), (0, -7)], 2, 2, RAMP["turq"][1])
        with c.at(2, -42 + p.head):
            m = c.pg([(-14, 2), (-16, -12), (-10, -21), (11, -22), (17, -13), (16, 1), (6, 5), (-6, 5)], "sand", sh=4)
            c.pg([(-18, -13), (-19, -20), (-12, -26), (13, -27), (21, -20), (20, -13), (3, -15)], "clay", sh=2)
            c.on(m, [[(-9, -11), (15, -12), (15, -3), (9, 0), (-5, 0)]], INK)
            vfoe(c, -2, -9, 10, 5, 5)
            c.pg([(-3, -27), (3, -36), (8, -27)], "turq", sh=1)
            c.dst(m, [(-2, 3), (8, 3)], 1.6, 1.6, RAMP["sand"][0])
        c.st([(17, -34), (27 + p.hand[0], fy(-25) + p.hand[1])], 9.6, 8.6, "clay", sh=2); fist(30 + p.hand[0], fy(-13) + p.hand[1], True)
        if p.k in (2, 3):
            for x, L in ((-34, 8), (-27, 5), (38, 8), (30, 5), (4, 4)): c.pg([(x - 3, 2), (x, -L), (x + 3, 2)], "ochre", ol=1, sh=0)


def scorpion(c, p):
    """Elite: Scorpion Duchess, blinks in and stings."""
    s = p.sway
    st = 0
    if p.k >= 0:
        st = [-.6, .4, 1, .9, .4, .1][p.k]; p.x = [-4, 3, 8, 7, 3, 0][p.k]; p.lean = [5, -4, -9, -7, -3, 0][p.k]
    a = p.t * 2 * math.pi
    for i, x in enumerate((-18, -9, 1, 10)):
        o = math.sin(a + i * 1.7) * 2.4 if p.anim == "walk" else 0
        c.st([(x + p.x * .5, -10), (x - 7 + o + p.x * .4, -14), (x - 10 + o * 1.5 + p.x * .3, 0)], 4, 2.4, "red", ol=2, sh=1)
    with c.at(p.x, p.y * .5, p.lean * .4):
        def tail():
            # tail arches overhead, stings forward
            tip = (4 + 42 * max(0, st) - 6 * max(0, -st), -70 + 44 * max(0, st) ** 1.2)
            T = [(-22, -12), (-37 - s, -26), (-36 - s, -48), (-20 + 10 * max(0, st), -66 + 6 * max(0, st)), tip]
            c.st(T, 10, 7, "red", sh=2)
            P = catmull(T, False, 4)
            for i in range(2, len(P) - 1, 2):
                c.on(None, [c.ell(P[i][0], P[i][1], 1.5)], RAMP["red"][0])
            ang = math.degrees(math.atan2(-(tip[1] - P[-3][1]), tip[0] - P[-3][0])) - 25
            with c.at(tip[0], tip[1], ang):
                c.sp([(-5, -5), (3, -6), (8, -2), (16, 5, 1), (5, 5), (-4, 5)], "gold", sh=2)
        if st < .3:
            tail()
        m = c.sp([(-26, -8), (-21, -18), (-6, -21), (12, -19), (18, -10), (12, -4), (-14, -3)], "red", sh=3)
        for x in (-16, -8, 0): c.dst(m, [(x, -22), (x - 3, -4)], 1.6, 1.6, RAMP["red"][0])
        # torso
        c.sp([(1, -14), (0, -26), (7, -32), (16, -31), (21, -24), (19, -13)], "clay", sh=2)
        q = c.sp([(-1, -27), (4, -34), (11, -31), (20, -34), (24, -26), (16, -23), (10, -21), (4, -23)], "gold", sh=1); c.dst(q, [(1, -27.4), (11, -25), (22, -27.4)], 1.8, 1.8, RAMP["turq"][1])
        with c.at(11, p.head):
            c.sp([(-9, -52), (-17, -44), (-18 - s, -28, 1), (-9, -31)], "coal", sh=2)
            c.sp([(-12, -36), (-13, -48), (-3, -56), (8, -55), (15, -47), (14, -36), (6, -31), (-5, -31)], "coal", sh=2)
            c.on(None, [catmull([(-7, -37), (-6, -46), (5, -49), (13, -46), (13, -37), (5, -33)])], INK)
            vfoe(c, -1, -44, 8, 4, 4, mad=True); c.dst(None, [(3, -35.4), (9, -35.4)], 1.6, 1.6, RAMP["red"][1])
            c.pg([(-13, -48), (-15, -60), (-7, -55), (1, -66), (8, -55), (16, -60), (15, -48), (1, -51)], "gold", sh=1); c.el(1, -56, 2.6, 2.8, "red", ol=1, sh=0)
        # claws
        for (x, y, k) in ((-2 + p.off[0], -19 + p.off[1], .8), (27 + 6 * max(0, st), -17 + p.hand[1], 1.0)):
            with c.at(x, y, 10 + 12 * st, k):
                c.sp([(-3, -4), (6, -10), (17, -8), (21, -2, 1), (10, -2), (20, 4, 1), (12, 8), (0, 6)], "red", sh=2)
        if st >= .3:
            tail()


def tyrant(c, p):
    """Boss: the Sun Tyrant, a risen pharaoh behind a golden mask."""
    p.cast(10)
    s = p.sway
    hov = [0, 1, 2, 3, 2, 1][p.i] if p.anim != "attack" else 2
    g = min(1.6, p.glow)
    with c.at(p.x, p.y * .4 - hov - 3, p.lean * .7):
        # sun disc behind the head
        for i in range(12):
            an = i * math.pi / 6 + (p.t * math.pi / 6)
            r1 = 33 + (3 if i % 2 else 0) + g * 2
            c.on(None, [[(2 + 27 * math.cos(an - .12), -56 + 27 * math.sin(an - .12)), (2 + r1 * math.cos(an), -56 + r1 * math.sin(an)), (2 + 27 * math.cos(an + .12), -56 + 27 * math.sin(an + .12))]], RAMP["gold"][1])
        c.el(2, -56, 25, 25, "ochre", sh=3); c.el(2, -56, 20, 20, "gold", ol=0, sh=0); c.on(None, [c.ell(2, -56, 25), ], INK, a=0)
        # shroud instead of legs
        m = c.sp([(-13, -34), (-17, -18), (-25 - s, -2, 1), (-15 - s, -6), (-10 - s, 2, 1), (-3, -4), (3 - s, 3, 1), (9, -4), (17 - s, 1, 1), (18, -16), (15, -34)], "bone", sh=4)
        for a, b in (((-19, -12), (17, -17)), ((-17, -20), (17, -25)), ((-22, -6), (16, -9))): c.dst(m, [a, b], 1.4, 1.4, RAMP["bone"][0])
        c.pg([(-6, -32), (9, -32), (7, -2), (1, 3), (-5, -2)], "turq", sh=2); c.dst(None, [(-5, -24), (8, -24)], 2.4, 2.4, RAMP["gold"][1]); c.dst(None, [(-5, -14), (7, -14)], 2.4, 2.4, RAMP["gold"][1])
        # off hand holds a crook
        ox, oy = -23 + p.off[0], -24 + p.off[1]
        with c.at(ox, oy, 100 - p.wa * .4): c.st([(-14, 0), (16, 0), (24, 4), (25, 11), (18, 12)], 3.6, 3, "gold", sh=1); [c.on(None, [c.ell(x, 0, 1.4)], RAMP["turq"][1]) for x in (-8, 0, 8, 15)]
        c.el(ox, oy, 5, 5, "bone", sh=1)
        q = c.sp([(-22, -33), (-14, -42), (2, -39), (18, -42), (26, -33), (15, -26), (2, -23), (-11, -26)], "gold", sh=2); c.dst(q, [(-19, -33), (2, -27), (22, -33)], 2.4, 2.4, RAMP["turq"][1]); c.dst(q, [(-15, -37), (2, -32), (18, -37)], 2, 2, RAMP["red"][1])
        with c.at(2, p.head):
            # nemes headdress
            m = c.sp([(-16, -72), (-25, -58), (-27, -34, 1), (-15, -31), (0, -34), (15, -31), (27, -34, 1), (25, -58), (16, -72), (0, -79)], "gold", sh=3)
            for i in range(5):
                y = -64 + i * 7; c.dst(m, [(-30, y + 3), (-12, y)], 2.6, 2.6, RAMP["navy"][1]); c.dst(m, [(30, y + 3), (12, y)], 2.6, 2.6, RAMP["navy"][1])
            f = c.sp([(-13, -44), (-14, -61), (-6, -69), (8, -69), (16, -61), (15, -44), (6, -36), (-4, -36)], "gold", sh=3)
            c.dsp(f, [(-9, -62), (-4, -67), (0, -66), (-6, -59)], RAMP["gold"][2])
            c.on(f, [catmull([(-9, -53), (-3, -59), (2, -53), (-3, -49)])], INK); c.on(f, [catmull([(5, -53), (10, -59), (15, -53), (10, -49)])], INK)
            c.dst(f, [(-9, -53), (-13, -48)], 2, 1.4, INK); c.dst(f, [(14, -53), (17, -49)], 2, 1.4, INK)
            c.dot(-4, -56, 4, 4, "#8ae8cf"); c.dot(9, -56, 4, 4, "#8ae8cf"); c.dot(-3, -56, 2, 2, "#ffffff"); c.dot(10, -56, 2, 2, "#ffffff")
            c.dst(f, [(1, -44), (8, -44)], 1.8, 1.8, INK)
            c.pg([(1, -38), (7, -38), (6, -27), (2, -27)], "navy", ol=2, sh=1)                                      # beard
            c.dst(m, [(-16, -68), (2, -71), (18, -68)], 3.4, 3.4, RAMP["navy"][1])
            c.st([(3, -70), (6, -77), (2, -82), (7, -86)], 4, 4.6, "turq", sh=1); c.dot(7, -88, 2, 2, "#ba4848")     # cobra
        x, y = 28 + p.hand[0], -26 + p.hand[1]
        with c.at(x, y, 84 + p.wa):
            staff(c, 48, 24, "gold", 4)
            c.on(None, [c.ell(33, 0, 11 + 4 * g)], "#8ae8cf", a=80)
            for k in (-1, 1): c.sp([(22, k * 1), (26, k * 9), (36, k * 11), (42, k * 7, 1), (35, k * 6), (29, k * 4)], "gold", sh=1)
            c.el(33, 0, 5.4, 5.4, "turq", ol=2, sh=1); c.dot(32, -2, 2, 2, "#ffffff")
            if p.smear > .4: q = c.raster([c.ell(33, 0, 17)]) & ~c.raster([c.ell(33, 0, 14)]); c.put(q, "#8ae8cf", 210)
        c.el(x, y, 5.4, 5.2, "bone", sh=1)


scarab.shadow = 20; golem.shadow = 32; scorpion.shadow = 26; tyrant.shadow = 22
FORMS = {"mon_sand_scarab": scarab, "mon_sand_cactling": cactling, "mon_sand_jackal": jackal, "mon_sand_mummy": mummy, "mon_sand_golem": golem, "mon_sand_scorpion": scorpion, "mon_sand_tyrant": tyrant}
