"""Campaign 5, Howling Woods: a moonlit pack and the ghosts of the forest. Slate blue, moon white and violet."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_bow import _leaf

FUR = ("#3a4563", "#5a6b8f", "#8fa3c4")
PELT = ("#2f3350", "#4a5078", "#7a83b0")
BARK = ("#3b3040", "#5c4a55", "#8a7270")
MOON = ("#8fa8d8", "#d4e2ff", "#ffffff")


def wolf(c, p):
    """Dire wolf: runs on all fours, bites."""
    if p.k >= 0: p.x, p.lean = [(-5, 8), (7, -9), (15, -10), (12, -5), (5, 0), (1, 0)][p.k]
    s = p.sway
    a = p.t * 2 * math.pi
    run = p.anim == "walk"
    for i, (x, k) in enumerate(((-15, 0), (-9, 2), (9, 1), (15, 3))):
        o = 6 * math.sin(a + k * 1.57) if run else 0; u = -3 * max(0, math.cos(a + k * 1.57)) if run else 0
        c.st([(x + p.x * .6, -13 + p.y * .5), (x + o * .5 + p.x * .5, -6 + u), (x + o + p.x * .4, -1.6 + u)], 5, 4, FUR if i % 2 else FUR[0], sh=0)
    with c.at(p.x, p.y * .7, p.lean):
        c.sp([(-17, -20), (-26, -22 - s), (-36 - s, -29 - s * 2, 1), (-31 - s, -18 - s), (-20, -13)], FUR, sh=2)
        b = c.sp([(-21, -13), (-19, -23), (-6, -26), (8, -27), (17, -21), (16, -11), (2, -8), (-14, -8)], FUR, sh=3); c.dsp(b, [(-14, -7), (0, -11), (14, -11), (10, -5)], FUR[2])
        c.sp([(-4, -30, 1), (0, -35, 1), (4, -32, 1), (8, -38, 1), (13, -33), (19, -18), (11, -11, 1), (7, -15, 1), (3, -12, 1), (0, -18, 1), (-4, -20, 1), (-1, -25, 1)], PELT, sh=2)     # mane
        with c.at(2, p.head):
            c.pg([(8, -34), (9, -46, 1), (16, -37)], FUR, sh=1); c.pg([(15, -37), (20, -47, 1), (23, -36)], FUR, sh=1)
            m = c.sp([(6, -22), (6, -33), (14, -39), (24, -36), (28, -29), (37, -26), (38, -21), (28, -17), (14, -16)], FUR, sh=2)
            c.dsp(m, [(14, -17), (24, -22), (38, -22), (30, -14)], FUR[2])
            c.on(m, [catmull([(13, -26), (15, -33), (25, -33), (28, -27), (21, -24)])], INK); vfoe(c, 16, -31, 6, 4, 4, mad=True); c.dot(35, -26, 3, 2, INK)
            op = 2 if p.k in (1, 2, 3) else 0; c.dst(m, [(22, -19), (36, -20)], 1.6 + op, 1.4 + op, INK)
            for x in (26, 31): c.pg([(x - 1.6, -20), (x + 1.6, -20), (x, -15.5)], "bone", ol=0, sh=0)


def owl(c, p):
    """Flying: owl witchling with feather darts."""
    p.shoot()
    a = p.t * 2 * math.pi; fl = math.sin(a)
    if p.k >= 0: fl = [-.8, -1, 1, .6, 0, -.3][p.k]
    s = p.sway
    with c.at(p.x, -12 + 2 * fl, p.lean):
        for sd in (-1, 1):
            y = -9 * fl
            c.sp([(sd * 8, -18), (sd * 20, -24 + y), (sd * 31, -18 + y * 1.3, 1), (sd * 28, -11 + y, 1), (sd * 24, -12 + y * .8, 1), (sd * 21, -5 + y * .7, 1), (sd * 17, -8 + y * .6, 1), (sd * 13, -2 + y * .3, 1), (sd * 8, -6)], BARK, sh=2)
        b = c.sp([(-13, -7), (-14, -22), (-10, -31), (1, -34), (12, -31), (16, -21), (14, -7), (1, 0)], BARK, sh=3)
        c.dsp(b, [(-8, -4), (-8, -13), (1, -17), (11, -13), (10, -4), (1, 0)], RAMP["bone"][1])
        for x, y in ((-3, -10), (4, -10), (0, -6), (7, -6), (-6, -6)): c.dst(b, [(x - 1.6, y), (x, y + 1.4), (x + 1.6, y)], 1.2, 1.2, RAMP["bone"][0])
        for x in (-4, 6): c.st([(x, 0), (x, 4)], 2.4, 2, "ochre", ol=1, sh=0)
        for x in (-4, 7): c.el(x, -23, 7, 7, "bone", ol=1, sh=1); c.on(None, [c.ell(x, -23, 4.6)], INK); c.dot(x - 2, -25, 4, 4, YEL); c.dot(x, -24, 2, 2, INK)
        c.pg([(-1, -20), (4, -20), (1.6, -14)], "ochre", ol=1, sh=0)
        # crooked witch hat
        h = c.sp([(-11, -31, 1), (-8, -40), (-7, -48), (-15 - s, -54 - s, 1), (0, -52), (8, -42), (14, -31, 1)], "violet", sh=2)
        c.sp([(-19, -29, 1), (-8, -33), (2, -34), (12, -33), (22, -29, 1), (2, -28)], "violet", sh=1); c.st([(-9, -35), (2, -36.6), (12, -35)], 2.6, 2.6, "gold", ol=1, sh=0)
        if p.smear > .5: _leaf(c, 18, -18, 16, 4, MOON, .3, 1)


def stump(c, p):
    """Tough: a hollow stump that breaks into sprouts."""
    p.melee(70, -40, 8, -8)
    s = p.sway
    for x, f in ((-9, p.fl), (9, p.fr)): c.sp([(x - 6 + f[0] + p.x * .4, 1 + f[1], 1), (x - 4 + f[0] + p.x * .4, -8 + f[1]), (x + 4 + f[0] + p.x * .4, -8 + f[1]), (x + 9 + f[0] + p.x * .4, 1 + f[1], 1), (x + 3 + f[0] + p.x * .4, -1 + f[1], 1)], BARK, sh=1)
    with c.at(p.x, p.y, p.lean):
        c.st([(-13, -22), (-21 + p.off[0], -17), (-22 + p.off[0], -8 + p.off[1])], 6, 5, BARK, sh=1); c.st([(-22 + p.off[0], -8 + p.off[1]), (-26 + p.off[0], -4 + p.off[1])], 3, 2, BARK, ol=1, sh=0)
        b = c.sp([(-16, -4, 1), (-14, -16), (-17, -32), (-15, -40, 1), (16, -40, 1), (17, -30), (15, -16), (17, -4, 1), (0, -2)], BARK, sh=4)
        for pts in ([(-10, -36), (-11, -26), (-8, -14)], [(11, -35), (13, -22), (11, -8)], [(-3, -8), (-2, -3)]): c.dst(b, pts, 1.6, 1.2, BARK[0])
        c.dst(b, [(-13, -34), (-13, -22)], 2, 1.4, BARK[2])
        c.on(b, [catmull([(-8, -13), (-9, -25), (-2, -31), (8, -30), (12, -23), (9, -13), (1, -10)])], INK); vfoe(c, -4, -26, 9, 5, 5, "#a5e6e0"); c.dst(None, [(-3, -16), (1, -18), (5, -15), (8, -17)], 1.8, 1.8, "#a5e6e0")
        c.el(.5, -40, 16, 5.4, "wood", sh=1); c.on(None, [c.ell(.5, -40, 9, 2.8)], RAMP["wood"][2]); c.on(None, [c.ell(.5, -40, 4, 1.2)], RAMP["wood"][0])
        c.st([(-8, -42), (-11, -51), (-6, -57)], 4, 2.4, BARK, sh=1); _leaf(c, -7, -56, 13, 50 + s * 8, "mint", .4); _leaf(c, -10, -52, 11, 150 + s * 8, "mint", .4)
        for x in (10, 14): c.el(x, -45 + (x - 10), 3.4, 2.6, "violet", ol=1, sh=1)
        if p.smear: arc_smear(c, 18, -16, 14, 38, 74, -30, a=int(225 * p.smear))
        x, y = 22 + p.hand[0], -13 + p.hand[1]
        c.st([(14, -24), (x - 1, y - 7), (x, y)], 6.6, 7, BARK, sh=1); c.el(x + 1, y + 1, 7, 6.4, BARK, sh=2); c.dst(None, [(x - 2, y + 1), (x + 5, y)], 1.4, 1.2, BARK[0])


def sprout(c, p):
    """What is left of a stump."""
    if p.k >= 0: p.x, p.lean = [(-3, 8), (5, -12), (10, -14), (7, -6), (3, 0), (0, 0)][p.k]
    s = p.sway
    feet(c, p, BARK, 4.4, 3.6, 2.6)
    with c.at(p.x, p.y, p.lean):
        b = c.sp([(-9, -5), (-9, -16), (0, -21), (10, -16), (10, -5), (0, -2)], BARK, sh=2)
        c.on(b, [catmull([(-4, -8), (-5, -14), (2, -17), (8, -14), (7, -8), (2, -6)])], INK); vfoe(c, -2, -14, 6, 3, 4, "#a5e6e0")
        _leaf(c, -1, -19, 14, 128 + s * 10, "mint", .42); _leaf(c, 2, -19, 14, 55 + s * 10, "mint", .42)


def wisp(c, p):
    """Swarm ghost: half of all blows pass through it."""
    if p.k >= 0: p.x, p.lean = [(-4, 8), (6, -12), (13, -16), (9, -6), (4, 0), (0, 0)][p.k]
    a = p.t * 2 * math.pi; s = math.sin(a)
    with c.at(p.x, -6 + 2 * math.sin(a), p.lean):
        c.on(None, [c.ell(0, -13, 17, 18)], "#a5e6e0", a=60)
        m = c.sp([(-11, -10), (-10, -20), (-3, -26), (1 - s, -36, 1), (6, -26), (12, -19), (12, -9), (8, -2, 1), (4, -6, 1), (0, 0, 1), (-4, -6, 1), (-9, -1, 1)], "ghost", sh=2)
        c.dsp(m, [(-7, -18), (-2, -23), (1, -21), (-4, -13)], "#ffffff")
        for x in (-2, 7): c.on(m, [c.ell(x, -14, 2.4, 3.4)], INK); c.dot(x - 1, -16, 2, 2, YEL)
        c.on(m, [c.ell(3, -8, 2.2, 1.8 + .6 * abs(s))], INK)
        c.st([(-10, -10), (-17, -12 + 3 * s)], 4, 2.4, "ghost", ol=1, sh=0); c.st([(11, -10), (18, -13 - 3 * s)], 4, 2.4, "ghost", ol=1, sh=0)


def banshee(c, p):
    """Elite: the banshee, whose wail slows every heart."""
    p.cast(9)
    s = p.sway
    a = p.t * 2 * math.pi
    with c.at(p.x, p.y - 5 - 1.6 * math.sin(a), p.lean):
        # hair streaming back
        for i, (y, L) in enumerate(((-56, 30), (-48, 36), (-39, 34), (-30, 28))):
            c.st([(-6, y), (-18, y + 2 + 3 * math.sin(a + i)), (-6 - L, y + 6 + 5 * math.sin(a + i + 1))], 10, 2.4, MOON, sh=1)
        c.st([(-12, -27), (-23 + p.off[0], -22 + p.off[1]), (-27 + p.off[0], -30 + p.off[1])], 5, 4, "ghost", sh=1)
        m = c.sp([(-8, -32), (-14, -18), (-21 - s, 3, 1), (-13 - s, -3, 1), (-8 - s, 7, 1), (-1, -2, 1), (5 - s, 8, 1), (10, -3, 1), (19 - s, 4, 1), (15, -18), (9, -32)], "violet", sh=4)
        c.pg([(-4, -30), (6, -30), (8, -8), (2, -2), (-5, -8)], "plum", ol=1, sh=1); c.el(1, -26, 3, 3, MOON, ol=1, sh=0)
        with c.at(0, p.head):
            c.sp([(-13, -30), (-15, -46), (-6, -58), (8, -58), (17, -47), (15, -30), (7, -24), (-5, -24)], MOON, sh=2)
            f = c.sp([(-8, -32), (-9, -43), (-1, -49), (9, -48), (14, -41), (12, -31), (4, -25)], "ghost", ol=1, sh=1)
            for x in (0, 9): c.on(f, [c.ell(x, -40, 3.2, 4.2)], INK); c.dot(x - 1, -42, 2, 3, "#ff8ad0")
            g = 3 + 2.4 * min(1.6, p.glow) if p.k >= 0 else 2.6
            c.on(f, [c.ell(5, -31, 2.8, g)], INK)
            for x, h in ((-9, 9), (-2, 13), (5, 14), (12, 9)): c.pg([(x - 3, -55), (x, -57 - h), (x + 3, -55)], "iron", ol=1, sh=1)
            c.st([(-13, -53), (2, -57), (15, -53)], 3.4, 3.4, "iron", ol=1, sh=0); c.dot(1, -58, 3, 3, "#ff8ad0")
        x, y = 23 + p.hand[0], -23 + p.hand[1]
        c.st([(11, -28), (x - 4, y + 3), (x, y)], 5, 4, "ghost", sh=1)
        for r in (-20, 10, 40):
            with c.at(x, y, r): c.pg([(0, -1.6), (8, 0), (0, 1.6)], "ghost", ol=1, sh=0)
        if p.smear > .3:
            for k in range(3):
                r = 10 + 9 * k + 6 * p.smear; q = c.raster([c.ell(14, -34, r, r, a0=-50, a1=50) + [(14, -34)]]) & ~c.raster([c.ell(14, -34, r - 2.4)]); c.put(q, "#ffb0d2", int(220 - 50 * k))
    c.aura("#a173d1", 1, 170)


def werewolf(c, p, boss=False):
    """Elite: werewolf on two legs, claws first."""
    p.melee(80, -50, 11, -9)
    s = p.sway
    F, M2 = (FUR, PELT) if not boss else (MOON, ("#7c6fb8", "#b3a8e8", "#e8e2ff"))
    for x, f in ((-9, p.fl), (10, p.fr)):
        c.st([(x * .7 + p.x * .5, -17 + p.y), (x - 3 + f[0] * .5 + p.x * .45, -9 + f[1]), (x + f[0] + p.x * .4, -3 + f[1])], 8, 5.4, F, sh=1); c.el(x + 3 + f[0] + p.x * .4, -2.4 + f[1], 6.6, 3.4, F, sh=1)
    with c.at(p.x, p.y, p.lean * .7):
        c.sp([(-12, -18), (-25, -16 - s), (-36 - s, -25 - s * 2, 1), (-28, -10 - s), (-12, -9)], F, sh=2)
        c.st([(-14, -36), (-25 + p.off[0], -27), (-24 + p.off[0], -14 + p.off[1])], 8, 6, F, sh=2)
        for k in (-4, 0, 4): c.pg([(-25 + k + p.off[0], -12 + p.off[1]), (-22 + k + p.off[0], -12 + p.off[1]), (-24 + k + p.off[0], -5 + p.off[1])], "bone", ol=1, sh=0)
        b = c.sp([(-13, -11), (-18, -28), (-14, -42), (4, -46), (18, -39), (19, -25), (13, -11), (0, -8)], F, sh=4); c.dsp(b, [(-4, -12), (-5, -26), (5, -31), (13, -25), (10, -12)], F[2])
        c.pg([(-14, -17), (14, -18), (15, -8), (8, -10), (4, -5), (-1, -10), (-6, -5), (-9, -10), (-15, -8)], "plum" if not boss else "gold", ol=1, sh=1)
        c.sp([(-20, -33, 1), (-23, -42, 1), (-17, -46, 1), (-18, -54, 1), (-8, -54), (8, -54), (21, -46), (24, -34, 1), (17, -34, 1), (13, -28, 1), (7, -33, 1), (1, -27, 1), (-4, -33, 1), (-11, -28, 1), (-13, -34, 1)], M2, sh=3)
        with c.at(1, -15 + p.head):
            c.pg([(-7, -51), (-8, -67, 1), (2, -56)], F, sh=1); c.pg([(4, -56), (10, -68, 1), (13, -54)], F, sh=1)
            m = c.sp([(-10, -36), (-11, -48), (-3, -56), (9, -55), (15, -47), (26, -43), (28, -36), (17, -31), (1, -29)], F, sh=3); c.dsp(m, [(0, -30), (12, -36), (28, -38), (18, -28)], F[2])
            c.on(m, [catmull([(-4, -42), (-2, -50), (9, -50), (14, -43), (6, -39)])], INK); vfoe(c, 0, -47, 8, 4, 5, YEL if not boss else "#ff8ad0", mad=True); c.dot(25, -43, 3, 3, INK)
            op = 3 if p.k in (1, 2, 3) else 0; c.dst(m, [(9, -34), (26, -36)], 1.8 + op, 1.6 + op, INK)
            for x in (13, 18, 23): c.pg([(x - 1.8, -36), (x + 1.8, -36), (x, -31)], "bone", ol=0, sh=0)
            if boss:
                q = c.raster([c.ell(1, -63, 9)]) & ~c.raster([c.ell(3.6, -66, 8)]); c.put(c.raster([c.ell(1, -63, 10.6)]) & ~c.raster([c.ell(3.6, -66, 6.4)]), INK); c.put(q, RAMP["gold"][2])
                c.dst(None, [(16, -52), (11, -42)], 1.4, 1.2, RAMP["rose"][1])
        if p.smear:
            for k in (0, 6, 12): arc_smear(c, 20, -24, 26 + k, 36 + k * 1.4, 80, -34, "#fff1cf" if not boss else "#ffb0d2", a=int(230 * p.smear))
        x, y = 27 + p.hand[0], -19 + p.hand[1]
        c.st([(17, -33), (x + 1, y - 7), (x, y)], 8.6, 7, F, sh=2); c.el(x, y, 6.4, 6, F, sh=1)
        for r in (-30, 0, 30):
            with c.at(x + 2, y, r + p.wa * .4): c.pg([(3, -2), (12, 0), (3, 2)], "bone", ol=1, sh=0)


def moonfang(c, p):
    """Boss: Moonfang, the white alpha."""
    with c.at(0, 0, 0, 1.22, snap=False):
        werewolf(c, p, True)
    c.aura("#b3a8e8", 1, 200)


wolf.shadow = 23; owl.shadow = 14; stump.shadow = 20; sprout.shadow = 11; wisp.shadow = 9; banshee.shadow = 15; werewolf.shadow = 22; moonfang.shadow = 29
FORMS = {"mon_howl_wolf": wolf, "mon_howl_owl": owl, "mon_howl_stump": stump, "mon_howl_sprout": sprout, "mon_howl_wisp": wisp, "mon_howl_banshee": banshee, "mon_howl_werewolf": werewolf, "mon_howl_moonfang": moonfang}
