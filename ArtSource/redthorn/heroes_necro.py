"""Morrow, the Grave: Gravedigger -> Bone Caller -> Lich -> Death King, plus the bones he raises."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_hook import face
from heroes_mage import _spark

PALE = ("#8f9f92", "#c8d2ba", "#edf1de")
SOUL = ("#2f9a6a", "#5fe08a", "#d4ffc8")
ROBE = ("#262a40", "#3a3f5c", "#5c6488")


def flame(c, x, y, r, p, k=0, col=SOUL):
    """Soul fire: a licking drop shape."""
    w = 1.6 * math.sin(p.t * 6.283 + k)
    c.sp([(x - r, y), (x - r * .9, y - r), (x - r * .2 + w, y - r * 2.5, 1), (x + r * .35, y - r * 1.3), (x + r * .9 + w * .5, y - r * 1.8, 1), (x + r, y - r * .2), (x, y + r * .8)], col, ol=1, sh=1)
    c.on(None, [c.ell(x, y - r * .2, r * .45, r * .6)], col[2] if not isinstance(col, str) else RAMP[col][2])


def skull(c, x, y, s=1.0, col="bone", eye=INK, glowing=None, jaw=True):
    m = c.sp([(x - 7 * s, y + 2 * s), (x - 8 * s, y - 5 * s), (x - 2 * s, y - 10 * s), (x + 5 * s, y - 9 * s), (x + 9 * s, y - 3 * s), (x + 8 * s, y + 3 * s), (x + 5 * s, y + 6 * s), (x - 3 * s, y + 6 * s)], col, sh=1 if s < .9 else 2)
    for ex in (-1.5, 4.5):
        c.on(m, [c.ell(x + ex * s, y - 1.5 * s, 2.3 * s, 2.7 * s)], eye)
        if glowing: c.dot(x + ex * s - 1, y - 2.5 * s, max(2, round(1.6 * s)), max(2, round(2 * s)), glowing)
    if jaw:
        for k in (-1, 1.5, 4): c.dot(x + k * s, y + 3.6 * s, 1, max(1, round(2 * s)), INK)
    return m


def digger(c, p):
    p.melee(70, -40, 7, -7)
    s = p.sway
    feet(c, p, "coal", 6)
    with c.at(p.x, p.y, p.lean):
        hand(c, -13 + p.off[0], -10 + p.off[1], PALE)
        c.sp([(-12, -2, 1), (-10, -13), (-5, -17), (6, -17), (10, -12), (11, -2, 1), (4, -4, 1), (0, -1, 1), (-5, -4, 1)], ROBE, sh=2)
        c.dst(None, [(-9, -8), (10, -8)], 2, 2, RAMP["wood"][1])
        with c.at(-14 + p.off[0], -4 + p.off[1]):                                   # lantern
            c.pg([(-3.6, -4), (3.6, -4), (3.6, 4), (-3.6, 4)], "iron", ol=1, sh=0); c.dot(-2, -3, 4, 5, SOUL[1]); c.dot(-1, -2, 2, 2, SOUL[2])
        with c.at(0, p.head):
            face(c, PALE, blush=None)
            c.dot(1, -23, 4, 1, PALE[0]); c.dot(10, -23, 4, 1, PALE[0]); c.dot(4, -18, 6, 1, PALE[0])
            c.sp([(-9, -30, 1), (-15 - s, -26), (-16 - s, -17, 1), (-10, -20), (-7, -26)], "coal", ol=1, sh=0)
            h = c.sp([(-13, -31, 1), (-11, -41), (-6, -52 - s, 1), (2, -49), (12, -42), (15, -31, 1)], ROBE, sh=2)
            c.sp([(-22, -28, 1), (-12, -34), (2, -36), (14, -34), (25, -29, 1), (14, -29), (2, -30), (-10, -29)], ROBE, sh=2)
            c.st([(-12, -36), (1, -38), (14, -36)], 3, 3, "moss", ol=1, sh=0); c.dst(h, [(-7, -46), (-4, -42)], 1.4, 1, ROBE[2])
        if p.smear: arc_smear(c, 14, -14, 14, 36, 78, -30, a=int(225 * p.smear))
        x, y = 16 + p.hand[0], -11 + p.hand[1]
        with c.at(x, y, 62 + p.wa):
            c.st([(-11, 0), (13, 0)], 2.8, 2.8, "wood", sh=1)
            c.sp([(12, -5, 1), (20, -5.4), (26, 0, 1), (20, 5.4), (12, 5, 1)], "steel", sh=1); c.dst(None, [(14, 0), (22, 0)], 1.2, 1, RAMP["steel"][0])
        hand(c, x, y, PALE)


def bonecaller(c, p):
    p.cast()
    s = p.sway
    feet(c, p, "coal", 6)
    with c.at(p.x, p.y, p.lean):
        cape(c, -3, -20, 17, 20, "moss", p.sway, tatter=True)
        hand(c, -15 + p.off[0], -11 + p.off[1], PALE)
        c.sp([(-13, -1, 1), (-11, -14), (-6, -19), (7, -19), (11, -13), (13, -1, 1), (6, -3, 1), (1, 0, 1), (-5, -3, 1)], ROBE, sh=3)
        for y, w in ((-15, 6), (-11, 5), (-7, 4)): c.dst(None, [(1 - w, y), (1 + w, y)], 1.8, 1.8, RAMP["bone"][1])
        c.dst(None, [(1, -17), (1, -5)], 1.6, 1.6, RAMP["bone"][1])
        with c.at(0, p.head):
            c.sp([(-14, -16, 1), (-15, -32), (-6, -41), (8, -41), (17, -32), (15, -16, 1), (1, -12)], ROBE, sh=2)       # hood
            # goat skull mask
            for sd, bx in ((-1, -7), (1, 11)):
                c.st([(bx, -36), (bx + sd * 9, -44), (bx + sd * 14, -53 - s * .5), (bx + sd * 9, -60)], 5.6, 2.2, "bone", sh=1)
            m = c.sp([(-9, -32), (-7, -39), (3, -41), (13, -38), (15, -31), (12, -23), (9, -14, 1), (2, -12), (-2, -15, 1), (-6, -23)], "bone", sh=2)
            for x in (-2, 9): c.on(m, [c.ell(x, -29, 3.3, 3.6)], INK); c.dot(x - 1, -30, 2, 3, SOUL[1])
            c.dot(2, -18, 1, 3, INK); c.dot(6, -18, 1, 3, INK); c.dst(m, [(4, -38), (4, -34)], 1.2, 1, RAMP["bone"][0])
        x, y = 19 + p.hand[0], -14 + p.hand[1]
        with c.at(x, y, 86 + p.wa):
            staff(c, 32, 16, "bone", 3.2); c.el(16, -3, 2.6, 2.6, "bone", ol=1, sh=0); c.el(16, 3, 2.6, 2.6, "bone", ol=1, sh=0)
        with c.at(x + 1, y - 24, p.wa * .4):
            if p.glow > .3: c.on(None, [c.ell(1, -1, 9 + 3 * min(1.6, p.glow))], SOUL[2], a=70)
            skull(c, 0, 0, .8, glowing=SOUL[1])
        hand(c, x, y, PALE)


def lich(c, p):
    p.cast(9)
    s = p.sway
    with c.at(p.x, p.y - 1, p.lean):
        cape(c, -3, -26, 24, 26, "plum", p.sway, tatter=True)
        hand(c, -18 + p.off[0], -14 + p.off[1], "bone")
        flame(c, -18 + p.off[0], -20 + p.off[1], 4.4, p)
        c.sp([(-17 - s, 0, 1), (-13, -16), (-7, -23), (8, -23), (14, -15), (18 - s, 0, 1), (11, -4, 1), (6 - s, 2, 1), (1, -3, 1), (-5 - s, 2, 1), (-10, -4, 1)], ROBE, sh=3)
        c.pg([(-3, -20), (6, -20), (7, -5), (2, -1), (-4, -5)], "plum", ol=1, sh=1)
        c.sp([(-16, -21), (0, -17), (17, -21), (20, -12, 1), (12, -14), (7, -9, 1), (1, -13), (-5, -9, 1), (-10, -14), (-18, -12, 1)], "bone", sh=1)
        c.el(1, -17, 3.2, 3.2, SOUL, ol=1, sh=0)
        with c.at(0, p.head):
            c.sp([(-16, -17, 1), (-18, -36), (-8, -48), (8, -48), (19, -36), (17, -17, 1), (1, -13)], "plum", sh=3)
            c.on(None, [catmull([(-11, -20), (-12, -33), (0, -41), (13, -34), (13, -20), (1, -15)])], INK)
            m = c.sp([(-9, -23), (-11, -33), (-3, -39), (7, -39), (14, -33), (13, -24), (9, -21), (8, -15, 1), (-2, -15, 1), (-3, -20)], "bone", sh=2)
            for x in (-3, 7): c.on(m, [c.ell(x + 1, -29, 3.6, 4)], INK); c.dot(x, -30, 3, 3, SOUL[1]); c.dot(x, -30, 1, 1, "#ffffff")
            c.pg([(2, -25), (4, -22), (1, -22)], INK, ol=0, sh=0)
            for x in (0, 3, 6): c.dot(x, -19, 1, 4, INK)
            c.pg([(-14, -39), (-17, -53), (-9, -46), (-4, -58), (2, -47), (8, -58), (12, -46), (20, -53), (18, -39), (2, -43)], "iron", sh=2)
            c.el(2, -46, 3, 3, SOUL, ol=1, sh=0)
        x, y = 21 + p.hand[0], -17 + p.hand[1]
        with c.at(x, y, 88 + p.wa):
            staff(c, 38, 20, "iron", 3.2)
            for f in (-1, 1): c.sp([(17, f * 2), (21, f * 9), (31, f * 9, 1), (26, f * 4), (24, f * 1)], "bone", sh=1)
        flame(c, x + 1 - p.wa * .35, y - 28, 5.4 + min(1.6, p.glow), p, 2)
        hand(c, x, y, "bone", 4)


def deathking(c, p):
    p.cast(9)
    s = p.sway
    hov = [0, 1, 2, 3, 2, 1][p.i] if p.anim != "attack" else 2
    with c.at(p.x, p.y - hov - 1, p.lean):
        t = p.t * 2 * math.pi
        orb = [(t, 0), (t + 2.09, 1), (t + 4.19, 2)]
        def ring(front):
            for a, k in orb:
                x, y = 34 * math.cos(a), 9 * math.sin(a)
                if (y > 0) == front:
                    flame(c, x - 3, -27 + y, 4, p, k); skull(c, x, -24 + y, .62, glowing=SOUL[1], jaw=False)
        ring(False)
        cape(c, -2, -32, 34, 34, "red", p.sway, tatter=True)
        hand(c, -22 + p.off[0], -17 + p.off[1], "bone", 4.4)
        c.sp([(-20 - s, 2, 1), (-15, -18), (-9, -28), (10, -28), (17, -17), (22 - s, 2, 1), (13, -4, 1), (7 - s, 4, 1), (1, -3, 1), (-6 - s, 4, 1), (-12, -4, 1)], "coal", sh=3)
        for y, w in ((-20, 8), (-15, 7), (-10, 5)): c.dst(None, [(1 - w, y + 1), (1, y - 1), (1 + w, y + 1)], 2.4, 2.4, RAMP["bone"][1])
        c.dst(None, [(1, -23), (1, -7)], 2, 2, RAMP["bone"][1])
        for sd in (-1, 1): c.sp([(sd * 8 + 1, -28), (sd * 15 + 1, -37, 1), (sd * 21 + 1, -31), (sd * 27 + 1, -34, 1), (sd * 24 + 1, -21), (sd * 14 + 1, -20)], "gold", sh=2)
        with c.at(0, p.head):
            for sd in (-1, 1):
                c.st([(1 + sd * 11, -46), (1 + sd * 24, -50), (1 + sd * 30, -63 - s), (1 + sd * 23, -74 - s)], 9, 2.4, "coal", sh=2)
                for k in (.35, .6): c.dot(1 + sd * (14 + 14 * k) - 1, -48 - 14 * k, 2, 2, RAMP["coal"][2])
            m = c.sp([(-13, -24), (-16, -38), (-7, -49), (9, -49), (19, -38), (17, -25), (12, -22), (11, -14, 1), (-4, -14, 1), (-5, -21)], "bone", sh=3)
            for x in (-3, 9): c.on(m, [c.ell(x, -33, 4.8, 5.2)], INK); flame(c, x, -32, 2.2, p, x)
            c.pg([(3, -28), (6, -24), (1, -24)], INK, ol=0, sh=0)
            for x in (-1, 2, 5, 8): c.dot(x, -20, 1, 5, INK)
            c.pg([(-15, -42), (-18, -58), (-9, -51), (-4, -65), (2, -53), (9, -65), (13, -51), (22, -58), (20, -42), (2, -46)], "gold", sh=2)
            c.el(2, -50, 3.4, 3.4, SOUL, ol=1, sh=0); c.el(-10, -47, 2, 2, "red", ol=1, sh=0); c.el(14, -47, 2, 2, "red", ol=1, sh=0)
        x, y = 25 + p.hand[0], -20 + p.hand[1]
        with c.at(x, y, 80 + p.wa):                                                 # soul scythe
            c.st([(-20, 0), (30, 0)], 3.4, 3.4, "iron", sh=1)
            c.sp([(26, 3, 1), (31, -4), (26, -20), (14, -32, 1), (34, -22), (39, -4), (36, 4, 1)], SOUL, sh=2); c.el(30, 0, 4.4, 4.4, "gold", ol=1, sh=1)
        hand(c, x, y, "bone", 4.6)
        ring(True)
    c.aura("#5fe08a", 1, 210)


# ---------------------------------------------------------------------- the raised
def skeleton(c, p):
    p.melee()
    s = p.sway
    for x, f in ((-4, p.fl), (5, p.fr)):
        c.st([(x * .6 + p.x * .5, -10 + p.y), (x + f[0] + p.x * .4, -2 + f[1])], 3, 3, "bone", sh=0); c.el(x + 1.6 + f[0] + p.x * .4, -1.6 + f[1], 3.4, 2, "bone", ol=2, sh=0)
    with c.at(p.x, p.y, p.lean):
        c.st([(-5, -16), (-10 + p.off[0], -10 + p.off[1])], 2.8, 2.8, "bone", sh=0); hand(c, -11 + p.off[0], -8 + p.off[1], "bone", 2.8)
        c.sp([(-6, -9), (-7, -17), (0, -19), (7, -17), (6, -9), (0, -7)], "coal", sh=0)
        for y in (-16, -13, -10): c.dst(None, [(-5, y), (6, y)], 1.6, 1.6, RAMP["bone"][1])
        with c.at(0, p.head):
            skull(c, 0, -27, 1.4, glowing=SOUL[1])
            c.sp([(-12, -32, 1), (-10, -41), (0, -44), (10, -40), (13, -32, 1), (0, -35)], "iron", sh=2); c.dot(-6, -40, 3, 2, RAMP["iron"][2]); c.dst(None, [(4, -42), (7, -36)], 1.4, 1, INK)
        if p.smear: arc_smear(c, 12, -13, 10, 29, 84, -34, a=int(230 * p.smear))
        with c.at(12 + p.hand[0], -11 + p.hand[1], 52 + p.wa): sword(c, 14, 4.4, "steel", "iron", "bark")
        hand(c, 12 + p.hand[0], -11 + p.hand[1], "bone", 3)


def colossus(c, p):
    p.melee(80, -50, 11, -10)
    s = p.sway
    for x, f in ((-12, p.fl), (12, p.fr)):
        c.st([(x * .7 + p.x * .5, -20 + p.y), (x + f[0] + p.x * .4, -5 + f[1])], 7, 7, "bone", sh=2); c.sp([(x - 8 + f[0] + p.x * .4, 1 + f[1], 1), (x - 6 + f[0] + p.x * .4, -5 + f[1]), (x + 6 + f[0] + p.x * .4, -6 + f[1]), (x + 11 + f[0] + p.x * .4, 1 + f[1], 1)], "bone", sh=1)
    with c.at(p.x, p.y, p.lean * .6):
        ax, ay = -28 + p.off[0], -14 + p.off[1]
        c.st([(-18, -42), (-28, -30), (ax, ay)], 8, 7, "bone", sh=2); c.el(ax, ay, 8, 7.4, "bone", sh=2)
        c.sp([(-17, -18), (-24, -36), (-15, -49), (3, -51), (20, -48), (27, -35), (19, -17), (2, -11)], "coal", sh=3)
        for y, w in ((-43, 19), (-36, 21), (-29, 19), (-22, 14)): c.st([(2 - w, y + 3), (2, y), (2 + w, y + 3)], 4, 4, "bone", ol=1, sh=1)
        flame(c, 2, -28, 7 + p.glow, p)
        for x in (-20, 24): c.el(x, -45, 8, 7, "bone", sh=2); c.pg([(x - 3, -50), (x + (3 if x > 0 else -3), -62), (x + 4, -50)], "bone", sh=1)
        with c.at(4, p.head):
            skull(c, 0, -58, 1.9, glowing=SOUL[1])
            for sd in (-1, 1): c.st([(sd * 12, -66), (sd * 21, -70), (sd * 23, -80)], 6, 2.4, "bone", sh=1)
        if p.smear: arc_smear(c, 24, -26, 20, 60, 84, -34, SOUL[2], a=int(235 * p.smear))
        x, y = 32 + p.hand[0], -18 + p.hand[1]
        c.st([(22, -42), (x, y - 13), (x, y)], 8, 8, "bone", sh=2)
        with c.at(x, y, 40 + p.wa):
            c.st([(-10, 0), (22, 0)], 6, 8, "bone", sh=2); c.el(26, -4, 6.4, 6, "bone", sh=1); c.el(26, 4, 6.4, 6, "bone", sh=1); c.st([(20, 0), (27, 0)], 7, 7, "bone", ol=0, sh=0)
        c.el(x, y, 7.4, 7, "bone", sh=2)
    c.aura("#5fe08a", 1, 160)


lich.shadow = 15; deathking.shadow = 18; skeleton.shadow = 11; colossus.shadow = 29
FORMS = {"hero_necro_f1": digger, "hero_necro_f2": bonecaller, "hero_necro_f3": lich, "hero_necro_f4": deathking, "sum_skeleton": skeleton, "sum_colossus": colossus}
