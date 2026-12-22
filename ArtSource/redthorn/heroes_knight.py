"""Rowan, the Shield: Squire -> Iron Knight -> Royal Guardian -> Dawn Paladin."""
from forge import INK, RAMP, ramp
from rig import *


def _shield_round(c):
    m = c.el(0, 0, 9.5, 10, "wood", sh=2)
    for x in (-4, 1, 6):
        c.dst(m, [(x, -10), (x, 10)], 1, 1, RAMP["wood"][0])
    c.on(m, [c.ell(0, 0, 9.5, 10)], "#000000", a=0)
    r = c.raster([c.ell(0, 0, 9.5, 10)]) & ~c.raster([c.ell(0, 0, 7.3, 7.8)])
    c.put(r, RAMP["iron"][1])
    c.put(r & c.raster([[(-12, -12), (12, -12), (-12, 6)]]), RAMP["iron"][2])
    c.el(0, 0, 3, 3, "steel", ol=1, sh=1)


def _shield_kite(c, base, rim, crest, s=1.0, tall=1.0):
    P = lambda k: [(0, -13 * s * k * tall, 1), (6 * s * k, -11 * s * k * tall), (10.5 * s * k, -10 * s * k * tall, 1), (10.5 * s * k, 1 * k), (6 * s * k, 9 * s * k * tall), (0, 15 * s * k * tall, 1),
                   (-6 * s * k, 9 * s * k * tall), (-10.5 * s * k, 1 * k), (-10.5 * s * k, -10 * s * k * tall, 1), (-6 * s * k, -11 * s * k * tall)]
    c.sp(P(1), rim, sh=2)
    m = c.sp(P(.76), base, ol=0, sh=2)
    c.dpg(m, [(-12, -14 * tall), (0, -14 * tall), (0, 16 * tall), (-12, 16 * tall)], ramp(base)[2])
    crest(c, m)


def _cross(c, m):
    c.dst(m, [(0, -14), (0, 14)], 3, 3, "#fff1cf")
    c.dst(m, [(-10, -3), (10, -3)], 3, 3, "#fff1cf")


def _lion(c, m):
    c.el(0, -1, 4.2, 4.6, "gold", ol=1, sh=1)
    c.dot(-2, -2, 1, 2, INK); c.dot(1, -2, 1, 2, INK); c.dot(-1, 1, 2, 1, INK)
    c.pg([(-4, -7), (-2, -5), (0, -8), (2, -5), (4, -7), (3.4, -3.6), (-3.4, -3.6)], "gold", ol=1, sh=0)


def _sun(c, m):
    import math
    for i in range(8):
        a = i * math.pi / 4
        c.dst(m, [(0, -1), (12 * math.cos(a), -1 + 12 * math.sin(a))], 3.2, .8, "#fff1cf")
    c.el(0, -1, 4.6, 4.6, "gold", ol=1, sh=1)
    c.dot(-2, -3, 2, 2, "#ffffff")


def _visor(c, x, y):
    """Dark slot of a helmet with two bright eyes in it."""
    c.st([(x - 5, y), (x + 9, y)], 5.4, 5.4, "void", ol=0, sh=0)


def squire(c, p):
    p.melee()
    feet(c, p, "bark")
    with c.at(p.x, p.y, p.lean):
        # off hand (behind the shield) and scarf tail
        c.sp([(-6, -16), (-14, -17 + p.sway * 2), (-19 - p.sway, -13 + p.sway * 3, 1), (-13, -12), (-6, -12)], "blue", sh=1)
        c.sp([(-8, -3, 1), (-9, -12), (-5, -17), (6, -17), (9, -11), (8, -3, 1)], "cream", sh=2)
        c.dst(None, [(-8, -7), (8, -7)], 2.6, 2.6, RAMP["brown"][1]); c.dot(1, -9, 3, 3, RAMP["gold"][1])
        with c.at(0, p.head):
            m = c.sp([(-11, -20), (-12, -30), (-5, -38), (6, -39), (14, -31), (14, -21), (6, -15), (-5, -15)], "skin", sh=2)
            c.sp([(-13, -27), (-14, -21), (-10, -17, 1), (-7, -22), (-6, -28)], "ochre", sh=1)    # hair
            eyes(c, 2, -25, 8, 3, 4, glint="#ffffff")
            c.dot(5, -19, 4, 1, RAMP["skin"][0]); c.dot(0, -21, 2, 1, "#f79a94"); c.dot(12, -21, 2, 1, "#f79a94")
            # cooking pot for a helmet
            h = c.sp([(-14, -29, 1), (-14, -40), (-9, -45), (6, -46), (14, -41), (15, -29, 1)], "steel", sh=3)
            c.dst(h, [(-9, -41), (-9, -34)], 2.4, 2.4, RAMP["steel"][2])
            c.st([(-16, -29.5), (17, -29.5)], 3.6, 3.6, "iron", sh=1)
            c.st([(-15, -38), (-21, -40), (-26, -38)], 3, 3.4, "bark", sh=1)
            c.sp([(-10, -15), (3, -13), (12, -15), (9, -11), (0, -9), (-9, -11)], "blue", sh=1)   # scarf
        with c.at(-10 + p.off[0], -10 + p.off[1]):
            _shield_round(c)
        if p.smear:
            arc_smear(c, 14, -14, 12, 32, 84, -34, a=int(235 * p.smear))
        with c.at(15 + p.hand[0], -12 + p.hand[1], 52 + p.wa):
            sword(c, 17, 4.6, "wood", "bark", "brown")
        hand(c, 15 + p.hand[0], -12 + p.hand[1])


def iron(c, p):
    p.melee()
    feet(c, p, "iron", 6.5, 4.6, 3.2)
    with c.at(p.x, p.y, p.lean):
        cape(c, -4, -19, 13, 15, "blue", p.sway)
        c.sp([(-9, -3, 1), (-10, -13), (-5, -18), (7, -18), (10, -12), (9, -3, 1)], "steel", sh=3)
        c.pg([(-4, -15), (6, -15), (7, -2), (1, 0), (-5, -2)], "blue", ol=1, sh=1)
        c.dst(None, [(-9, -7.5), (9, -7.5)], 2.4, 2.4, RAMP["brown"][0])
        with c.at(0, p.head):
            # plume
            c.sp([(-1, -45, 1), (-6, -54), (-16, -55 - p.sway), (-24 - p.sway, -46 + p.sway * 2, 1), (-16, -46), (-12, -42)], "blue", sh=2)
            c.dst(None, [(-4, -48), (-11, -51), (-18, -49)], 1.6, 1, RAMP["blue"][2])
            m = c.sp([(-13, -20), (-15, -33), (-7, -44), (6, -45), (15, -35), (16, -22), (11, -15, 1), (-7, -15, 1)], "steel", sh=3)
            c.dsp(m, [(-10, -37), (-5, -42), (-2, -41), (-7, -35), (-8, -30)], RAMP["steel"][2])
            c.on(m, c.stroke_poly([(-2, -28), (18, -28)], 7, 7, cap=False), INK)
            eyes(c, 3, -30, 8, 3, 4, "#dff6ff")
            c.dst(m, [(8, -24), (8, -14)], 1.4, 1.4, INK)
            for y in (-21, -18):
                c.dot(11, y, 2, 1, INK); c.dot(4, y, 2, 1, INK)
            c.dst(m, [(-15, -32), (16, -32.6)], 1.6, 1.6, RAMP["gold"][1])
            c.dst(m, [(4, -46), (5, -33)], 2, 2, RAMP["gold"][1])
        with c.at(-10 + p.off[0], -11 + p.off[1]):
            _shield_kite(c, "blue", "steel", _cross)
        if p.smear:
            arc_smear(c, 16, -15, 13, 38, 84, -34, a=int(235 * p.smear))
        with c.at(17 + p.hand[0], -13 + p.hand[1], 52 + p.wa):
            sword(c, 21, 5.4)
        hand(c, 17 + p.hand[0], -13 + p.hand[1], "iron", 4)


def royal(c, p):
    p.melee(reach=10)
    feet(c, p, "gold", 7.5, 5.2, 3.6)
    with c.at(p.x, p.y, p.lean):
        cape(c, -3, -23, 20, 20, "red", p.sway, trim=RAMP["cream"][1])
        c.sp([(-11, -3, 1), (-12, -15), (-6, -21), (8, -21), (13, -14), (11, -3, 1)], "steel", sh=3)
        c.pg([(-5, -17), (8, -17), (9, -2), (2, 1), (-6, -2)], "blue", ol=1, sh=1)
        c.dst(None, [(-10, -8.5), (11, -8.5)], 3, 3, RAMP["gold"][0]); c.el(2, -8.5, 2.6, 2.6, "gold", ol=1, sh=0)
        c.el(11, -19, 5.5, 4.6, "gold", sh=2)                 # shoulder guard
        with c.at(0, p.head):
            c.sp([(2, -50, 1), (-3, -61), (-14, -65 - p.sway), (-26 - p.sway, -58 + p.sway, 1), (-22, -52), (-28 - p.sway * 2, -44 + p.sway * 2, 1), (-17, -44), (-12, -46)], "red", sh=3)
            c.dst(None, [(-3, -55), (-12, -60), (-20, -58)], 2, 1, RAMP["red"][2])
            m = c.sp([(-14, -23), (-17, -36), (-9, -49), (6, -51), (16, -40), (18, -25), (12, -16, 1), (-8, -16, 1)], "steel", sh=3)
            c.dsp(m, [(-12, -41), (-6, -47), (-2, -46), (-8, -39), (-10, -33)], RAMP["steel"][2])
            c.on(m, c.stroke_poly([(-3, -32), (20, -32)], 7.4, 7.4, cap=False), INK)
            eyes(c, 5, -34, 8, 3, 5, "#dff6ff")
            c.pg([(-17, -37), (19, -38), (19, -34.6), (5, -34.5), (-17, -33.8)], "gold", ol=1, sh=1)
            c.pg([(-1, -52), (3.5, -52.5), (4.5, -38), (0.5, -38)], "gold", ol=1, sh=1)
            for y in (-24, -21):
                c.dot(12, y, 3, 1, INK); c.dot(1, y, 3, 1, INK)
            c.el(-10, -31, 3.2, 3.2, "gold", ol=1, sh=1)
        with c.at(-13 + p.off[0], -12 + p.off[1]):
            _shield_kite(c, "blue", "gold", _lion, 1.18, 1.08)
        if p.smear:
            arc_smear(c, 18, -16, 14, 44, 86, -34, "#ffe48a", a=int(240 * p.smear))
        with c.at(20 + p.hand[0], -15 + p.hand[1], 54 + p.wa):
            sword(c, 26, 6.4, "steel", "gold", "red", 1)
        hand(c, 20 + p.hand[0], -15 + p.hand[1], "gold", 4.4)


def paladin(c, p):
    p.melee(reach=11)
    f = p.glow if p.k < 0 else p.smear
    feet(c, p, "gold", 8, 5.4, 3.8)
    with c.at(p.x, p.y, p.lean):
        # wings of light
        w = p.sway * 3
        for s, (ox, k) in enumerate(((-6, 1.0),)):
            for i, (a, L) in enumerate(((172 + w, 33), (156 + w * 1.3, 41), (139 + w * 1.6, 45), (123 + w * 1.8, 42))):
                with c.at(ox, -26, a):
                    c.sp([(4, -3), (L * .6, -5.5), (L, 0, 1), (L * .6, 4), (4, 3)], "white" if i % 2 == 0 else "cream", sh=2)
        cape(c, -2, -24, 20, 21, "white", p.sway, trim=RAMP["gold"][1])
        c.sp([(-11, -3, 1), (-12, -16), (-6, -22), (8, -22), (13, -15), (11, -3, 1)], "gold", sh=3)
        c.pg([(-5, -18), (8, -18), (9, -2), (2, 1), (-6, -2)], "white", ol=1, sh=2)
        c.pg([(2, -15), (4, -11.5), (8, -10), (4, -8.5), (2, -5), (0, -8.5), (-4, -10), (0, -11.5)], "gold", ol=0, sh=0)
        c.sp([(6, -24), (14, -27, 1), (19, -20), (16, -15), (8, -17)], "gold", sh=2)
        with c.at(0, p.head):
            # halo
            c.sp([(3, -50, 1), (0, -59), (-8, -63 - p.sway), (-19 - p.sway, -60 + p.sway, 1), (-15, -55), (-20 - p.sway * 2, -50 + p.sway * 2, 1), (-13, -48), (-9, -47)], "sky", sh=2)
            m = c.sp([(-14, -23), (-17, -36), (-9, -49), (6, -51), (16, -40), (18, -25), (12, -16, 1), (-8, -16, 1)], "gold", sh=3)
            c.dsp(m, [(-12, -41), (-6, -47), (-2, -46), (-8, -39), (-10, -33)], RAMP["gold"][2])
            c.on(m, c.stroke_poly([(-3, -32), (20, -32)], 7.4, 7.4, cap=False), INK)
            eyes(c, 5, -34, 8, 3, 5, "#fff6c8")
            c.pg([(-17, -37), (19, -38), (19, -34.6), (5, -34.5), (-17, -33.8)], "white", ol=1, sh=1)
            c.pg([(-1, -52), (3.5, -52.5), (4.5, -38), (0.5, -38)], "white", ol=1, sh=1)
            for y in (-24, -21):
                c.dot(12, y, 3, 1, INK); c.dot(1, y, 3, 1, INK)
            # helmet wing
            c.sp([(-9, -29, 1), (-17, -34), (-20, -46, 1), (-13, -42), (-13, -48, 1), (-6, -40), (-5, -32)], "white", sh=2)
        with c.at(-14 + p.off[0], -12 + p.off[1]):
            _shield_kite(c, "sky", "gold", _sun, 1.24, 1.08)
        if p.smear:
            arc_smear(c, 18, -16, 14, 50, 88, -36, "#ffe48a", a=int(250 * p.smear))
            arc_smear(c, 18, -16, 30, 47, 70, -32, "#ffffff", a=int(250 * p.smear))
        with c.at(21 + p.hand[0], -16 + p.hand[1], 54 + p.wa):
            sword(c, 30, 7, ("#f0b541", "#fff1cf", "#ffffff"), "gold", "white", 2)
        hand(c, 21 + p.hand[0], -16 + p.hand[1], "gold", 4.4)
    c.aura("#ffe48a", 1, 200)


FORMS = {"hero_knight_f1": squire, "hero_knight_f2": iron, "hero_knight_f3": royal, "hero_knight_f4": paladin}
