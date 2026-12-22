"""Otto, the Tinker: Scrapper -> Engineer -> Steam Baron -> Clockwork King, plus the machines he builds."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_hook import face
from heroes_mage import _spark

BRASS = ("#8f5a2a", "#c98a3c", "#f3c66a")
HAIR = ("#a8492a", "#dd7038", "#ffa858")


def gear(c, x, y, r, col=BRASS, rot=0, n=8, ol=1, hole=True):
    pts = []
    for i in range(n):
        a = math.radians(rot + i * 360 / n); d = math.pi / n
        for k, q in ((-.55, r * .78), (-.32, r), (.32, r), (.55, r * .78)):
            pts.append((x + q * math.cos(a + d * k), y - q * math.sin(a + d * k)))
    c.pg(pts, col, ol=ol, sh=1)
    if hole: c.put(c.raster([c.ell(x, y, r * .32)]), INK)


def goggles(c, y, col="sky", band="bark"):
    c.dst(None, [(-13, y + 1), (16, y + 1)], 2.6, 2.6, RAMP[band][0])
    for x in (2.5, 11.5):
        c.el(x, y, 5, 5, BRASS, ol=1, sh=1); c.on(None, [c.ell(x, y, 3.2)], RAMP[col][1]); c.dot(x - 2, y - 2, 2, 2, "#ffffff")


def puff(c, x, y, p, k=0):
    for i in range(3):
        t = (p.t + i / 3 + k) % 1
        c.on(None, [c.ell(x - 5 * t, y - 13 * t, 1.6 + 2.8 * t)], "#e8edf0", a=int(190 * (1 - t)))


def wrench(c, L=16, s=1.0):
    c.st([(-5, 0), (L, 0)], 3 * s, 3 * s, "steel", sh=1)
    c.sp([(L - 3, -4 * s), (L + 6 * s, -6 * s, 1), (L + 7 * s, -2 * s, 1), (L + 3 * s, -1 * s), (L + 3 * s, 1 * s), (L + 7 * s, 2 * s, 1), (L + 6 * s, 6 * s, 1), (L - 3, 4 * s)], "steel", sh=1)
    c.st([(-6, 0), (0, 0)], 3.6 * s, 3.6 * s, "red", ol=1, sh=0)


def scrapper(c, p):
    p.cast(6)
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        # junk backpack
        c.pg([(-20, -20), (-8, -22), (-8, -3), (-19, -4)], "brown", sh=2); gear(c, -18, -22, 6, rot=p.t * 45); c.st([(-12, -21), (-14, -30)], 2.6, 2.6, "steel", ol=1, sh=0)
        hand(c, -12 + p.off[0], -9 + p.off[1], "brown")
        m = c.sp([(-10, -2, 1), (-10, -12), (-5, -17), (6, -17), (10, -12), (10, -2, 1)], "moss", sh=2)
        c.pg([(-4, -14), (6, -14), (7, -2), (-5, -2)], "wood", ol=1, sh=1); c.dot(-1, -9, 5, 3, RAMP["wood"][0])
        with c.at(0, p.head):
            face(c, "skin", blush="#f79a94"); c.dot(4, -19, 5, 2, INK); c.dot(5, -19, 3, 1, "#ffffff")
            c.dot(-1, -23, 2, 2, RAMP["skin"][0])                            # smudge
            c.sp([(-9, -30, 1), (-20 - s, -33, 1), (-15, -27), (-21 - s, -23, 1), (-13, -20), (-9, -17, 1)], HAIR, sh=1)
            h = c.sp([(-12, -28, 1), (-13, -37), (-5, -43), (7, -43), (15, -37), (16, -29, 1), (2, -31)], "wood", sh=2)
            c.dst(h, [(-9, -37), (-4, -40.6)], 1.8, 1.2, RAMP["wood"][2])
            goggles(c, -36)
            c.sp([(8, -42), (10, -50, 1), (4, -47), (1, -52, 1), (-2, -46), (-7, -49, 1), (-6, -42)], HAIR, ol=2, sh=1)
        x, y = 16 + p.hand[0], -11 + p.hand[1]
        with c.at(x, y, 58 + p.wa): wrench(c, 12)
        hand(c, x, y, "brown")


def engineer(c, p):
    p.cast(7)
    s = p.sway
    feet(c, p, "bark", 6.6, 5, 3.6)
    with c.at(p.x, p.y, p.lean):
        c.pg([(-23, -24), (-9, -26), (-8, -3), (-21, -4)], BRASS, sh=2); c.dst(None, [(-22, -17), (-9, -18)], 2, 2, BRASS[0]); c.dst(None, [(-21, -10), (-9, -10)], 2, 2, BRASS[0])
        c.st([(-18, -24), (-18, -33)], 5, 5, "iron", sh=1); puff(c, -18, -36, p)
        hand(c, -14 + p.off[0], -10 + p.off[1], "brown", 4)
        c.sp([(-11, -2, 1), (-11, -13), (-6, -18), (7, -18), (11, -12), (11, -2, 1)], "red", sh=2)
        c.pg([(-5, -16), (7, -16), (9, -2), (-7, -2)], "wood", ol=1, sh=2); c.dst(None, [(-10, -8), (11, -8)], 2.4, 2.4, RAMP["bark"][0]); c.dot(4, -7, 4, 4, RAMP["wood"][0])
        with c.at(0, p.head):
            face(c, "skin", -1, blush="#f79a94")
            c.sp([(-3, -22), (5, -24), (13, -22), (17, -18, 1), (10, -18), (5, -20), (0, -18), (-8, -18, 1)], HAIR, ol=1, sh=0)         # moustache
            c.sp([(-9, -31, 1), (-17 - s, -31, 1), (-14, -25), (-17 - s, -20, 1), (-9, -18, 1)], HAIR, sh=1)
            h = c.sp([(-14, -31, 1), (-14, -41), (-5, -48), (7, -48), (16, -41), (17, -31, 1), (2, -34)], BRASS, sh=3)
            c.dst(h, [(-9, -39), (-4, -44)], 2.4, 1.4, BRASS[2]); c.dst(h, [(1, -49), (2, -33)], 2.6, 2.6, BRASS[0])
            c.st([(-17, -32), (2, -34.6), (20, -32)], 3.6, 3.6, "bark", ol=1, sh=0)
            c.el(7, -42, 5, 5, "steel", ol=1, sh=1); c.on(None, [c.ell(7, -42, 3.4)], "#ffe48a"); c.dot(5, -44, 2, 2, "#ffffff")
            if p.glow > .8: c.on(None, [[(10, -45), (40, -56), (44, -36), (10, -39)]], "#ffe48a", a=70)
        x, y = 18 + p.hand[0], -13 + p.hand[1]
        with c.at(x, y, 55 + p.wa): wrench(c, 17, 1.25)
        hand(c, x, y, "brown", 4)


def baron(c, p):
    p.cast(8)
    s = p.sway
    feet(c, p, BRASS, 7, 5.4, 3.8)
    with c.at(p.x, p.y, p.lean):
        for x, k in ((-24, 0), (-16, .4)):
            c.st([(x + 4, -16), (x, -26), (x, -38)], 6, 6, BRASS, sh=1); c.st([(x - 3.4, -38), (x + 3.4, -38)], 3, 3, "iron", ol=1, sh=0); puff(c, x, -42, p, k)
        gear(c, -20, -14, 10, rot=p.t * 45, col="iron")
        hand(c, -16 + p.off[0], -11 + p.off[1], "white", 4)
        c.sp([(-16 - s, -1, 1), (-12, -15), (-6, -21), (8, -21), (13, -14), (16, -1, 1), (7, -4), (0, -2), (-8, -4)], "plum", sh=3)
        c.pg([(-4, -20), (7, -20), (8, -4), (2, -2), (-5, -4)], "gold", ol=1, sh=1); c.dst(None, [(2, -19), (2, -4)], 1.2, 1.2, RAMP["gold"][0])
        c.st([(-2, -11), (4, -8), (10, -12)], 1.2, 1.2, "#fff1cf", ol=0, sh=0)
        with c.at(0, p.head):
            face(c, "skin", -2, blush="#f79a94")
            c.sp([(-9, -32, 1), (-18 - s, -31, 1), (-15, -25), (-19 - s, -19, 1), (-9, -17, 1)], HAIR, sh=1)
            c.sp([(-2, -23), (5, -25), (13, -23), (20, -27, 1), (18, -19), (10, -18), (5, -20), (0, -18), (-8, -19), (-11, -27, 1)], HAIR, ol=1, sh=1)
            c.el(11.5, -28, 5, 5, "gold", ol=1, sh=0); c.on(None, [c.ell(11.5, -28, 3.2)], "#c4f2f7"); c.dot(10, -29, 3, 4, INK)
            # gear banded top hat
            h = c.pg([(-11, -36), (-14, -60), (-2, -62), (13, -61), (15, -36)], "plum", sh=3)
            c.dst(h, [(-9, -57), (-7, -42)], 2.4, 2, RAMP["plum"][2])
            c.sp([(-22, -40, 1), (-10, -36), (2, -37), (14, -36), (25, -40, 1), (18, -32), (2, -31), (-15, -32)], "plum", sh=2)
            c.st([(-11, -41), (2, -42), (15, -41)], 5, 5, "red", ol=1, sh=1)
            gear(c, 7, -45, 7, rot=-p.t * 45); gear(c, -3, -43, 4.6, "gold", rot=p.t * 60 + 20, n=6)
        # mechanical arm with a spanner claw
        x, y = 21 + p.hand[0], -15 + p.hand[1]
        c.st([(11, -17), (x - 6, y - 6), (x, y)], 5, 4.4, BRASS, sh=1); c.el(x - 6, y - 6, 3.4, 3.4, "iron", ol=1, sh=1)
        with c.at(x, y, 58 + p.wa): wrench(c, 19, 1.4)
        c.el(x, y, 5, 5, BRASS, sh=1); c.dot(x - 1, y - 1, 2, 2, INK)


def clockking(c, p):
    """Otto in the cockpit of his own machine."""
    p.melee(70, -40, 9, -9)
    s = p.sway
    for x, f in ((-10, p.fl), (12, p.fr)):
        c.st([(x * .8 + p.x * .5, -14 + p.y), (x + f[0] + p.x * .4, -6 + f[1])], 7, 7, "iron", sh=1)
        c.sp([(x - 9 + f[0] + p.x * .4, 1 + f[1], 1), (x - 8 + f[0] + p.x * .4, -5 + f[1]), (x + f[0] + p.x * .4, -8 + f[1]), (x + 9 + f[0] + p.x * .4, -5 + f[1]), (x + 11 + f[0] + p.x * .4, 1 + f[1], 1)], BRASS, sh=2)
    with c.at(p.x, p.y, p.lean * .6):
        for x, k in ((-25, 0), (-17, .5)):
            c.st([(x + 6, -24), (x, -36), (x, -50)], 6.6, 6.6, "iron", sh=1); c.st([(x - 4, -50), (x + 4, -50)], 3, 3, "gold", ol=1, sh=0); puff(c, x, -54, p, k)
        # far arm
        ax, ay = -22 + p.off[0], -14 + p.off[1]
        c.st([(-14, -28), (-24 + p.off[0], -24), (ax, ay)], 7, 7, "iron", sh=1); c.el(ax, ay, 7, 6.4, BRASS, sh=2)
        # hull
        m = c.sp([(-20, -12), (-23, -28), (-16, -40), (2, -43), (20, -39), (25, -26), (21, -11), (2, -6)], BRASS, sh=4)
        c.dsp(m, [(-18, -30), (-13, -37), (-4, -39), (-12, -31)], BRASS[2])
        c.dst(m, [(-23, -17), (24, -17)], 2, 2, BRASS[0])
        for x in (-15, -7, 11, 18): c.dot(x, -14, 2, 2, BRASS[2])
        # clock face
        c.el(2, -22, 11, 11, "gold", sh=2); c.on(None, [c.ell(2, -22, 8.4)], "#fff1cf")
        for i in range(12):
            a = i * math.pi / 6; c.dot(1.4 + 7 * math.cos(a), -22.6 + 7 * math.sin(a), 1, 1, INK)
        a = p.t * 2 * math.pi
        c.dst(None, [(2, -22), (2 + 6 * math.sin(a), -22 - 6 * math.cos(a))], 1.6, 1.2, INK); c.dst(None, [(2, -22), (6, -24)], 1.8, 1.4, RAMP["red"][1])
        # pilot
        with c.at(2, -26 + p.head, 0, .92, snap=False):
            face(c, "skin", 0, blush="#f79a94")
            c.sp([(-9, -30, 1), (-19 - s, -30, 1), (-15, -24), (-19 - s, -18, 1), (-9, -15, 1)], HAIR, sh=1)
            c.sp([(-3, -21), (5, -23), (13, -21), (21, -26, 1), (18, -17), (10, -16), (5, -18), (0, -16), (-8, -17), (-12, -25, 1)], HAIR, ol=1, sh=1)
            goggles(c, -27, "orange")
            c.pg([(-13, -33), (-16, -46), (-8, -40), (-4, -51), (2, -42), (7, -52), (11, -41), (19, -47), (17, -33), (2, -36)], "gold", sh=2)
            gear(c, 2, -39, 5.4, "red", rot=p.t * 45)
        # cockpit rim in front of the pilot
        c.sp([(-17, -42, 1), (-8, -37), (2, -36), (13, -37), (22, -41, 1), (21, -35), (2, -31), (-17, -36)], "iron", sh=1)
        if p.smear: arc_smear(c, 24, -24, 18, 50, 66, -24, "#ffe48a", a=int(235 * p.smear))
        x, y = 28 + p.hand[0], -18 + p.hand[1]
        c.st([(18, -30), (x - 4, y - 8), (x, y)], 7.6, 7.6, "iron", sh=1)
        with c.at(x, y, 24 + p.wa):
            wrench(c, 20, 1.9)
        c.el(x, y, 7.4, 7, BRASS, sh=2)
    c.aura("#ffd98a", 1, 200)


# ---------------------------------------------------------------------- machines
def turret(c, p):
    k = p.k; kick = [0, -5, -3, -1, 0, 0][k] if k >= 0 else 0
    if p.anim == "walk": kick = 0
    for a in ((-12, 0), (10, 0), (0, 2)): c.st([(0, -11), a], 4, 3.4, "iron", sh=1)
    c.el(0, -12, 7, 5, BRASS, sh=2); gear(c, 0, -12, 4.4, "gold", rot=(p.i * 15))
    with c.at(kick, -22, 4 + p.head):
        c.pg([(-13, -8), (6, -9), (8, 7), (-12, 7)], "red", sh=2); c.dst(None, [(-12, -1), (7, -1)], 2, 2, RAMP["red"][0]); c.dot(-9, -5, 2, 2, RAMP["red"][2])
        for y in (-4, 3): c.st([(7, y), (22, y)], 5, 5, "iron", sh=1); c.st([(21, y - 2), (21, y + 2)], 2.4, 2.4, "gold", ol=1, sh=0)
        c.el(-2, -12, 3, 3, "sky", ol=1, sh=1)
        if k in (0, 1):
            for y in (-4, 3): c.pg([(24, y - 3), (35, y), (24, y + 3)], "magma", ol=0, sh=0); c.dot(24, y - 1, 5, 2, "#ffffff")


def flamer(c, p):
    k = p.k
    for a in ((-12, 0), (10, 0), (0, 2)): c.st([(0, -11), a], 4, 3.4, "iron", sh=1)
    c.el(0, -12, 7, 5, BRASS, sh=2)
    c.el(-11, -25, 7.4, 9, "orange", sh=2); c.dst(None, [(-17, -25), (-5, -25)], 2, 2, RAMP["orange"][0])
    with c.at(0, -22, 2 + p.head):
        c.sp([(-9, -8), (6, -9), (12, -2), (6, 7), (-9, 7)], "iron", sh=2)
        c.st([(9, -1), (18, -1)], 6, 6, BRASS, sh=1); c.st([(19, -5), (19, 3)], 3.4, 3.4, "gold", ol=1, sh=0); c.dot(-3, -5, 4, 4, RAMP["magma"][1])
        if k in (0, 1, 2, 3):
            L = (20, 30, 28, 16)[k]
            c.sp([(21, -2), (21 + L * .6, -9), (21 + L, -4 - k, 1), (21 + L * .7, -1), (21 + L * .95, 4, 1), (21 + L * .5, 6), (21, 1)], "magma", ol=0, sh=0); c.sp([(21, -1.6), (21 + L * .4, -4), (21 + L * .6, -1, 1), (21 + L * .4, 2), (21, .6)], "#ffe27a", ol=0, sh=0)
        else: c.on(None, [c.ell(22, -1, 2.4)], RAMP["magma"][1])


def barricade(c, p):
    j = [0, 1, -1, 0, 0, 0][p.k] if p.k >= 0 else 0
    with c.at(j, 0):
        c.st([(-19, -1), (-19, -22)], 5.4, 5, "bark", sh=1); c.st([(19, -1), (19, -22)], 5.4, 5, "bark", sh=1)
        for y, r in ((-7, 2), (-16, -2)):
            with c.at(0, y, r):
                m = c.pg([(-25, -4.4), (25, -4.4), (25, 4), (-25, 4)], "wood", sh=2)
                for x in (-19, 19): c.dot(x - 1, -1, 2, 2, INK)
                c.dst(m, [(-12, 0), (-4, .6)], 1.2, 1, RAMP["wood"][0]); c.dst(m, [(5, -1), (13, -.6)], 1.2, 1, RAMP["wood"][0])
        for x, r in ((-14, 104), (-4, 92), (6, 86), (15, 76)):
            with c.at(x, -19, r): c.pg([(-2, -3.6), (15, 0), (-2, 3.6)], "steel", sh=1)
        gear(c, 0, -10, 6.4, "gold")


def titan(c, p):
    p.melee(80, -50, 11, -10)
    s = p.sway
    for x, f in ((-13, p.fl), (13, p.fr)):
        c.st([(x * .7 + p.x * .5, -18 + p.y), (x + f[0] + p.x * .4, -7 + f[1])], 9, 9, "iron", sh=2)
        c.sp([(x - 11 + f[0] + p.x * .4, 1 + f[1], 1), (x - 9 + f[0] + p.x * .4, -7 + f[1]), (x + 9 + f[0] + p.x * .4, -7 + f[1]), (x + 12 + f[0] + p.x * .4, 1 + f[1], 1)], BRASS, sh=2)
    with c.at(p.x, p.y, p.lean * .6):
        c.st([(-14, -42), (-18, -60)], 7, 7, "iron", sh=1); puff(c, -18, -64, p)
        ax, ay = -29 + p.off[0], -17 + p.off[1]
        c.st([(-18, -40), (-30, -32), (ax, ay)], 9, 9, "iron", sh=2); c.el(ax, ay, 10, 9, BRASS, sh=3)
        m = c.sp([(-20, -16), (-26, -34), (-17, -48), (2, -51), (21, -47), (28, -32), (21, -15), (2, -10)], BRASS, sh=5)
        c.dsp(m, [(-20, -36), (-14, -44), (-4, -47), (-13, -36)], BRASS[2]); c.dst(m, [(-24, -22), (25, -22)], 2.4, 2.4, BRASS[0])
        g = 9 + p.glow; c.el(2, -32, 11, 11, "iron", sh=2); c.on(None, [c.ell(2, -32, 7.6)], RAMP["magma"][0]); c.on(None, [c.ell(2, -32, 4.4 + p.glow)], RAMP["magma"][2])
        for i in range(4): c.dst(None, [(-4 + i * 4, -40), (-4 + i * 4, -24)], 1.4, 1.4, INK)
        with c.at(4, p.head):
            c.sp([(-11, -50, 1), (-12, -62), (0, -67), (13, -62), (14, -50, 1)], "iron", sh=3); c.dst(None, [(-8, -56), (13, -56)], 6, 6, INK); vfoe(c, 1, -59, 7, 4, 4, "#ffb557")
            c.pg([(-3, -66), (2, -78), (7, -66)], "red", sh=1)
        if p.smear: arc_smear(c, 24, -26, 20, 58, 80, -34, "#fff1cf", a=int(235 * p.smear))
        x, y = 33 + p.hand[0], -20 + p.hand[1]
        c.st([(20, -40), (x - 2, y - 12), (x, y)], 9.6, 9.6, "iron", sh=2); c.el(x, y, 11.4, 10.4, BRASS, sh=3)
        for k in range(3): c.dst(None, [(x + 2 + k, y - 6 + k * 6), (x + 10, y - 6 + k * 6)], 1.6, 1.6, BRASS[0])


clockking.shadow = 27; turret.shadow = 15; flamer.shadow = 15; barricade.shadow = 26; titan.shadow = 32
FORMS = {"hero_tink_f1": scrapper, "hero_tink_f2": engineer, "hero_tink_f3": baron, "hero_tink_f4": clockking,
         "sum_turret": turret, "sum_flamer": flamer, "sum_barricade": barricade, "sum_titan": titan}
