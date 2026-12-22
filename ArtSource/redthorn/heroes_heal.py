"""Mira, the Light: Acolyte -> Priestess -> High Oracle -> Seraph."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_mage import _star, _spark
from heroes_hook import face

DUSK = ("#7d4a38", "#a9694b", "#cf8f6a")
HAIR = ("#2b2238", "#43334f", "#6d5478")


def halo(c, x, y, rx, ry, col="gold", w=2.2):
    m = c.raster([c.ell(x, y, rx + w * .5 + 1, ry + w * .5 + 1)]) & ~c.raster([c.ell(x, y, rx - w * .5 - 1, ry - w * .5 - 1)])
    c.put(m, INK); c.put(c.raster([c.ell(x, y, rx + w * .5, ry + w * .5)]) & ~c.raster([c.ell(x, y, rx - w * .5, ry - w * .5)]), RAMP[col][2])


def glow(c, x, y, r, g, col="#ffe48a"):
    if g > .2: c.on(None, [c.ell(x, y, r + 3 * min(1.6, g))], col, a=int(60 + 45 * min(1.6, g)))


def acolyte(c, p):
    p.cast(6)
    s = p.sway
    feet(c, p, "wood")
    with c.at(p.x, p.y, p.lean):
        hand(c, -13 + p.off[0], -10 + p.off[1], DUSK)
        m = c.sp([(-13, -1, 1), (-10, -13), (-5, -18), (6, -18), (10, -12), (13, -1, 1), (0, .5)], "white", sh=3)
        c.dst(m, [(-14, -2), (14, -2)], 2, 2, RAMP["sky"][1]); c.pg([(-2, -17), (4, -17), (4, -5), (1, -2), (-2, -5)], "sky", ol=1, sh=1)
        with c.at(0, p.head):
            c.sp([(-16, -16, 1), (-16, -32), (-6, -41), (8, -41), (17, -32), (16, -16, 1), (0, -12)], "white", sh=3)      # hood
            face(c, DUSK, blush="#e07d6a")
            c.sp([(-10, -26, 1), (-10, -35), (3, -38), (14, -33), (14, -28, 1), (6, -32), (-3, -31)], HAIR, ol=1, sh=0)
            c.dot(4, -28, 1, 2, "#ffffff"); c.dot(12, -28, 1, 2, "#ffffff"); c.dot(5, -19, 4, 1, DUSK[0])
            c.dst(None, [(-15, -33), (0, -40.6), (15, -33)], 2, 2, RAMP["sky"][1])
        x, y = 17 + p.hand[0], -13 + p.hand[1]
        with c.at(x, y, 80 + p.wa):
            staff(c, 26, 12, "wood", 2.6); c.st([(11, 0), (16, 3), (20, 7)], 2.4, 2, "wood", ol=1, sh=0)
        glow(c, x + 8, y - 13, 5, p.glow); c.el(x + 8, y - 13, 3.8, 4.8, "gold", sh=1); c.dot(x + 7, y - 15, 2, 3, "#ffffff")      # lantern
        c.dst(None, [(x + 5, y - 18), (x + 11, y - 18)], 2, 2, RAMP["brown"][1])
        hand(c, x, y, DUSK)


def priestess(c, p):
    p.cast()
    s = p.sway
    feet(c, p, "gold", 5.6)
    with c.at(p.x, p.y, p.lean):
        hand(c, -15 + p.off[0], -11 + p.off[1], DUSK)
        c.sp([(-8, -34), (-17, -28), (-20 - s, -14), (-16 - s, -8, 1), (-9, -16)], HAIR, sh=2)
        m = c.sp([(-16, -1, 1), (-11, -14), (-6, -20), (7, -20), (12, -13), (17, -1, 1), (0, .6)], "white", sh=3)
        c.dst(m, [(-17, -2.4), (18, -2.4)], 2.6, 2.6, RAMP["gold"][1])
        c.sp([(-12, -20), (0, -16), (13, -20), (14, -13), (1, -9), (-13, -13)], "rose", sh=1); c.el(1, -13, 3, 3, "gold", ol=1, sh=0)
        with c.at(0, p.head):
            face(c, DUSK, -1, blush="#e07d6a")
            c.dot(4, -29, 1, 2, "#ffffff"); c.dot(12, -29, 1, 2, "#ffffff"); c.dot(5, -20, 4, 1, DUSK[0])
            c.sp([(-12, -24, 1), (-13, -35), (0, -40), (14, -35), (16, -25, 1), (12, -32), (3, -33), (-6, -32)], HAIR, ol=2, sh=1)
            # tall headdress
            h = c.sp([(-13, -36, 1), (-15, -50), (-4, -59, 1), (2, -53), (9, -59, 1), (18, -49), (16, -36, 1), (2, -39)], "white", sh=3)
            c.dst(h, [(-14, -38), (2, -41), (17, -38)], 3.4, 3.4, RAMP["gold"][1]); _star(c, 2, -47, 4.6, "gold", 1, n=4, rot=90)
            for x in (-14, 16): c.sp([(x - 2, -37), (x + 2, -37), (x + 1 - s, -20, 1), (x - 3 - s, -20, 1)], "rose", ol=1, sh=1)
        x, y = 19 + p.hand[0], -15 + p.hand[1]
        with c.at(x, y, 86 + p.wa):
            staff(c, 34, 18, "gold", 2.8)
            glow(c, 24, 0, 7, p.glow)
            halo(c, 24, 0, 7, 7); _star(c, 24, 0, 4.4, "sky", 1, n=4, rot=0)
            if p.glow > .9: _spark(c, 24, 0, 12, "#ffffff", 220)
        hand(c, x, y, DUSK)


def oracle(c, p):
    p.cast(9)
    s = p.sway
    feet(c, p, "gold", 6)
    with c.at(p.x, p.y, p.lean):
        # sun disc behind the head
        for i in range(12):
            a = math.radians(i * 30 + p.t * 30)
            c.pg([(1 + 20 * math.cos(a - .1), -38 - 20 * math.sin(a - .1)), (1 + (29 if i % 2 else 25) * math.cos(a), -38 - (29 if i % 2 else 25) * math.sin(a)), (1 + 20 * math.cos(a + .1), -38 - 20 * math.sin(a + .1))], "gold", ol=1, sh=0)
        halo(c, 1, -38, 19, 19, w=3.4)
        c.sp([(-8, -38), (-20, -30), (-25 - s, -12), (-20 - s * 2, 0, 1), (-13, -6), (-8, -20)], HAIR, sh=3)
        hand(c, -18 + p.off[0], -13 + p.off[1], DUSK)
        m = c.sp([(-20 - s, 0, 1), (-13, -15), (-7, -23), (8, -23), (14, -14), (20 - s, 0, 1), (8, -2), (0, 1), (-8, -2)], "white", sh=3)
        c.pg([(-4, -20), (6, -20), (8, 0), (-5, 0)], "rose", ol=1, sh=1); c.dst(None, [(-5, -1.6), (8, -1.6)], 2, 2, RAMP["gold"][1])
        c.sp([(-15, -21), (0, -17), (16, -21), (18, -13, 1), (8, -14), (1, -8, 1), (-6, -14), (-16, -12, 1)], "gold", sh=1); c.el(1, -14, 2.8, 2.8, "sky", ol=1, sh=0)
        with c.at(0, p.head):
            face(c, DUSK, -3, eye="#ffe48a", glint=None, blush="#e07d6a")
            c.dot(5, -22, 4, 1, DUSK[0]); c.dot(6, -34, 3, 3, RAMP["gold"][2])
            h = c.sp([(-13, -24, 1), (-16, -38), (-6, -47), (8, -47), (18, -38), (17, -25, 1), (13, -35), (3, -37), (-7, -35)], HAIR, sh=2)
            c.dst(h, [(-10, -40), (-3, -44)], 1.8, 1, HAIR[2])
            c.pg([(-14, -40), (-13, -50), (-7, -45), (-3, -54), (2, -47), (7, -56, 1), (10, -46), (15, -51), (18, -40), (2, -43)], "gold", sh=1)
            c.el(2, -46, 2.4, 2.4, "rose", ol=1, sh=0)
        x, y = 21 + p.hand[0], -17 + p.hand[1]
        with c.at(x, y, 88 + p.wa):
            staff(c, 38, 20, "white", 3); glow(c, 28, 0, 9, p.glow)
            c.sp([(18, -2), (22, -9), (32, -9, 1), (27, -3), (27, 3), (32, 9, 1), (22, 9), (18, 2)], "gold", sh=1)
            c.el(27, 0, 4.4, 4.4, "rose", ol=1, sh=1); c.dot(26, -2, 2, 2, "#ffffff")
            if p.glow > .9: _spark(c, 27, 0, 14, "#ffffff", 220)
        hand(c, x, y, DUSK, 4)


def seraph(c, p):
    p.cast(9)
    s = p.sway
    hov = [0, 1, 3, 4, 3, 1][p.i] if p.anim != "attack" else 3
    with c.at(p.x, p.y - hov - 4, p.lean):
        # three pairs of wings
        for sd in (-1, 1):
            for k, (a, L) in enumerate(((-30, 25), (-10, 32), (10, 39), (30, 44), (50, 45), (68, 38))):
                aa = a + s * 1.4 * (k + 1)
                with c.at(sd * 5, -26, aa if sd > 0 else 180 - aa):
                    c.sp([(3, -4), (L * .6, -6.5), (L, 0, 1), (L * .6, 5), (3, 4)], "white" if k % 2 else "cream", sh=2)
        hand(c, -19 + p.off[0], -15 + p.off[1], DUSK)
        m = c.sp([(-8, -25), (-13, -14), (-18 - s, -1, 1), (-9 - s, -4), (-5 - s, 4, 1), (1, -2), (7 - s, 4, 1), (10, -4), (18 - s, -1, 1), (14, -14), (9, -25)], "white", sh=3)
        c.pg([(-3, -22), (6, -22), (7, -3), (2, 2), (-4, -3)], "gold", ol=1, sh=1)
        c.sp([(-13, -23), (0, -19), (14, -23), (15, -16), (1, -12), (-14, -16)], "gold", sh=1); c.el(1, -16, 3.2, 3.2, "sky", ol=1, sh=0); c.dot(0, -17, 1, 1, "#ffffff")
        with c.at(0, p.head):
            c.sp([(-9, -40), (-19, -33), (-24 - s, -18), (-19 - s * 2, -6, 1), (-13, -14), (-8, -24)], "gold", sh=2)
            face(c, DUSK, -5, eye="#ffffff", glint=None, blush="#e07d6a")
            c.dot(5, -24, 4, 1, DUSK[0])
            h = c.sp([(-13, -25, 1), (-17, -40), (-6, -50), (8, -50), (19, -40), (19, -26, 1), (13, -37), (3, -40), (-7, -37)], "gold", sh=2)
            c.dst(h, [(-11, -42), (-3, -47)], 2, 1, RAMP["gold"][2])
            c.sp([(-13, -40), (-22, -46), (-24, -57, 1), (-16, -51), (-12, -46)], "white", sh=1); c.sp([(15, -40), (23, -46), (26, -57, 1), (18, -52), (13, -46)], "white", sh=1)
            halo(c, 2, -60 + s, 15, 4.4, w=2.6)
        x, y = 22 + p.hand[0], -19 + p.hand[1]
        with c.at(x, y, 88 + p.wa):
            staff(c, 42, 22, "white", 3.2); glow(c, 31, 0, 11, p.glow, "#c4f2f7")
            halo(c, 31, 0, 9, 9, w=2.8); _star(c, 31, 0, 7, "sky", 1, n=4, rot=0); c.dot(30, -1, 2, 2, "#ffffff")
            if p.glow > .8: _spark(c, 31, 0, 16, "#ffffff", 220)
        hand(c, x, y, DUSK, 4)
    c.aura("#ffe48a", 1, 210)


seraph.shadow = 14
FORMS = {"hero_heal_f1": acolyte, "hero_heal_f2": priestess, "hero_heal_f3": oracle, "hero_heal_f4": seraph}
