"""Nyx, the Blade: Cutpurse -> Duelist -> Shadow Stalker -> Void Reaper."""
from forge import INK, RAMP, ramp
from rig import *


def _scarf(c, x, y, L, col, p, w=5, two=False):
    s = p.sway
    c.st([(x, y), (x - L * .4, y - 3 - s * 2), (x - L * .75, y + 2 + s * 3), (x - L, y - 2 - s * 4)], w, w * .55, col, sh=1)
    if two:
        c.st([(x, y + 2), (x - L * .35, y + 4 + s * 2), (x - L * .7, y + 6 - s * 3), (x - L * .9, y + 11 + s * 2)], w * .9, w * .5, col, sh=1)


def _hood(c, col, k=1.0, tip=(-16, -47), sh=3):
    m = c.sp([(-13 * k, -15, 1), (-16 * k, -27), (-13 * k, -39), tip + (1,), (0, -45 * k), (11 * k, -40 * k), (16 * k, -28), (14 * k, -16, 1), (0, -12)], col, sh=sh)
    return m


def cutpurse(c, p):
    p.melee(80, -60, 11, -6)
    feet(c, p, "bark")
    with c.at(p.x, p.y, p.lean):
        hand(c, -12 + p.off[0], -9 + p.off[1])
        c.sp([(-9, -3, 1), (-10, -12), (-5, -17), (6, -17), (10, -11), (8, -3, 1)], "plum", sh=2)
        c.dst(None, [(-8, -7), (8, -7)], 2.4, 2.4, RAMP["wood"][1]); c.el(-7, -5, 3, 3.4, "wood", ol=1, sh=1)
        with c.at(0, p.head):
            _hood(c, "violet", 1.0, (-19 - p.sway, -44))
            m = c.sp([(-7, -20), (-8, -29), (-1, -34), (9, -34), (14, -28), (12, -19), (4, -16)], "skin", sh=1)
            c.sp([(-8, -30, 1), (-4, -36), (6, -37), (14, -32, 1), (8, -31), (3, -28, 1), (0, -31)], "coal", ol=1, sh=1)  # fringe
            eyes(c, 1, -26, 8, 3, 4, glint="#ffffff")
            c.dst(None, [(5, -19), (9, -20)], 1.2, 1.2, INK)
            c.sp([(-9, -16), (3, -14), (13, -17), (12, -11), (2, -9), (-9, -11)], "pink", sh=1)
        if p.smear:
            arc_smear(c, 16, -13, 10, 29, 72, -40, a=int(235 * p.smear))
        with c.at(16 + p.hand[0], -11 + p.hand[1], 40 + p.wa):
            dagger(c, 13)
        hand(c, 16 + p.hand[0], -11 + p.hand[1])


def duelist(c, p):
    p.melee(80, -60, 12, -6)
    feet(c, p, "coal", 6, 4.4, 3)
    with c.at(p.x, p.y, p.lean):
        _scarf(c, -6, -16, 24, "pink", p, 6, True)
        with c.at(-15 + p.off[0], -10 + p.off[1], 200 - p.wa * .5):
            dagger(c, 13)
        hand(c, -14 + p.off[0], -10 + p.off[1], "coal")
        c.sp([(-9, -3, 1), (-10, -13), (-5, -18), (6, -18), (10, -12), (8, -3, 1)], "plum", sh=2)
        c.dst(None, [(-7, -17), (8, -5)], 2.4, 2.4, RAMP["steel"][0]); c.dst(None, [(-8, -6), (8, -6)], 2.6, 2.6, RAMP["coal"][1]); c.dot(0, -8, 3, 3, RAMP["gold"][1])
        with c.at(0, p.head):
            m = _hood(c, "violet", 1.08, (-22 - p.sway * 1.5, -50))
            c.dst(m, [(-12, -24), (-14, -36), (-6, -44)], 1.6, 1.6, RAMP["violet"][0])
            c.sp([(-8, -20), (-9, -31), (-1, -37), (9, -37), (15, -30), (13, -19), (4, -16)], "void", ol=1, sh=0)
            c.on(None, [catmull([(-7, -24), (-7, -31), (4, -33), (14, -31), (14, -24), (4, -23)])], RAMP["skin"][1])
            c.dst(None, [(-6, -31.5), (4, -33), (13, -31.5)], 2, 2, RAMP["skin"][0])
            eyes(c, 2, -30, 8, 3, 4, glint="#ffb0d2")
            c.sp([(-10, -21), (3, -23), (15, -22), (14, -13), (2, -10), (-10, -13)], "pink", sh=2)
            c.dst(None, [(-4, -19), (8, -18)], 1.4, 1, RAMP["pink"][0])
        if p.smear:
            arc_smear(c, 17, -13, 11, 34, 74, -42, "#ffb0d2", a=int(235 * p.smear))
        with c.at(17 + p.hand[0], -12 + p.hand[1], 40 + p.wa):
            dagger(c, 16, 5)
        hand(c, 17 + p.hand[0], -12 + p.hand[1], "coal")


def _katana(c, L, blade="steel"):
    c.st([(-7, 1), (2, 0)], 2.8, 2.8, "pink", ol=1, sh=0)
    m = c.sp([(2, -2.4, 1), (L * .5, -4), (L * .9, -3.2), (L + 4, 1.4, 1), (L * .85, 1), (L * .5, .8), (2, 2, 1)], blade, sh=0)
    c.dst(m, [(3, 1.2), (L * .5, .2), (L + 2, 1.2)], 2.2, 1.4, ramp(blade)[2])
    c.el(2, 0, 1.6, 3.8, "gold", ol=1, sh=0)


def stalker(c, p):
    p.melee(95, -70, 12, -9)
    feet(c, p, "coal", 6.5, 4.8, 3.2)
    with c.at(p.x, p.y, p.lean):
        _scarf(c, -7, -19, 31, "pink", p, 7, True)
        with c.at(-9, -17, 128):
            c.st([(-12, 0), (17, 0)], 4, 4, "coal", sh=1); c.el(18, 0, 1.8, 4, "gold", ol=1, sh=0); c.st([(19, 0), (25, 0)], 3, 3, "pink", ol=1, sh=0)
        hand(c, -15 + p.off[0], -11 + p.off[1], "coal")
        m = c.sp([(-10, -3, 1), (-12, -14), (-6, -20), (7, -20), (12, -13), (10, -3, 1)], "coal", sh=3)
        c.pg([(-5, -19), (0, -12), (7, -19), (5, -4), (-4, -4)], "plum", ol=1, sh=1)
        c.dst(m, [(-11, -7), (11, -7)], 3, 3, RAMP["pink"][0])
        with c.at(0, p.head):
            # mask with fox ears
            c.pg([(-14, -36), (-15, -54), (-3, -45)], "coal", sh=2); c.pg([(5, -46), (15, -55), (16, -37)], "coal", sh=2)
            c.pg([(-11.5, -41), (-12, -48), (-6, -44)], "pink", ol=0, sh=0); c.pg([(9, -45), (13, -49), (13.4, -41)], "pink", ol=0, sh=0)
            m = c.sp([(-13, -20), (-16, -32), (-9, -44), (3, -47), (13, -43), (18, -31), (15, -19), (3, -14)], "coal", sh=3)
            f = c.sp([(-8, -21), (-10, -32), (0, -39), (10, -38), (17, -31), (14, -20), (5, -16)], "white", ol=1, sh=2)
            c.dst(f, [(3, -39), (4, -33)], 2.4, 1.2, RAMP["pink"][1]); c.dst(f, [(-9, -24), (-4, -23)], 1.4, 1, RAMP["pink"][1]); c.dst(f, [(17, -25), (12, -23)], 1.4, 1, RAMP["pink"][1])
            c.on(f, [catmull([(-2, -28, 1), (2, -32), (6, -28, 1), (2, -27)])], INK); c.on(f, [catmull([(9, -28, 1), (13, -32), (16, -28, 1), (13, -27)])], INK)
            c.dot(2, -30, 2, 2, "#ff7ad0"); c.dot(12, -30, 2, 2, "#ff7ad0")
            c.dst(f, [(5, -22), (8, -20), (11, -22)], 1.2, 1.2, INK)
            c.sp([(-11, -17), (3, -15), (14, -18), (13, -11), (2, -9), (-11, -11)], "pink", sh=2)
        if p.smear:
            arc_smear(c, 18, -15, 13, 46, 90, -40, "#ffb0d2", a=int(240 * p.smear))
        with c.at(18 + p.hand[0], -13 + p.hand[1], 50 + p.wa):
            _katana(c, 27)
        hand(c, 18 + p.hand[0], -13 + p.hand[1], "coal", 4)


def _scythe(c, L, blade="arc"):
    c.st([(-14, 0), (L * .5, -1.6), (L, 0)], 3, 3, "bark", sh=1)
    m = c.sp([(L - 3, -3, 1), (L + 4, 2), (L + 3, 12), (L - 5, 22), (L - 17, 27, 1), (L - 8, 17), (L - 5, 8), (L - 4, 3)], blade, sh=0)
    c.dsp(m, [(L + 4, 0), (L + 4, 12), (L - 5, 23), (L - 18, 28, 1), (L - 4, 20), (L + 0, 10)], ramp(blade)[2])
    c.dsp(m, [(L - 6, 2), (L - 5, 8), (L - 9, 17), (L - 6, 16), (L - 3, 9)], ramp(blade)[0])
    c.el(L, -1, 3, 3, "gold", ol=1, sh=1)


def reaper(c, p):
    p.melee(80, -62, 10, -9)
    hov = [0, 1, 2, 2, 1, 0][p.i] if p.anim != "attack" else 1
    s = p.sway
    with c.at(p.x, p.y - hov - 1, p.lean):
        hand(c, -16 + p.off[0], -15 + p.off[1], "arc")
        # tattered cloak that fades into wisps instead of feet
        m = c.sp([(-9, -26), (-15 - s, -14), (-22 - s * 2, -2, 1), (-15 - s, -5, 1), (-12 - s * 2, 2, 1), (-6 - s, -4, 1), (-1 - s * 1.5, 3, 1), (4, -4, 1), (10 - s, 1, 1), (12, -13), (10, -26)], "plum", sh=3)
        c.dst(m, [(-8, -20), (-13 - s, -5)], 1.8, 1, RAMP["plum"][0]); c.dst(m, [(3, -18), (2 - s, -2)], 1.8, 1, RAMP["plum"][0])
        c.dst(m, [(-17 - s * 2, -3), (-10, -1), (-1, -1), (9, -2)], 2, 2, RAMP["arc"][0])
        c.sp([(-12, -21), (0, -17), (13, -21), (14, -14, 1), (6, -14), (1, -10, 1), (-5, -14), (-13, -13, 1)], "pink", sh=2)
        with c.at(0, p.head):
            h = c.sp([(-13, -20, 1), (-18, -33), (-15, -47), (-24 - s * 2, -58, 1), (-6, -56), (8, -52), (17, -40), (16, -21, 1), (2, -15)], "plum", sh=3)
            c.dst(h, [(-13, -28), (-14, -41), (-9, -51)], 2, 1.4, RAMP["plum"][2])
            c.dst(h, [(-12, -18), (-10, -33), (0, -44), (11, -41), (17, -28)], 2.4, 2.4, RAMP["gold"][1])
            c.sp([(-8, -21), (-9, -34), (0, -41), (10, -39), (15, -30), (13, -20), (3, -16)], "void", ol=1, sh=0)
            for x in (1, 10):
                c.on(None, [catmull([(x - 1.6, -31, 1), (x + 2, -33), (x + 4.4, -29, 1), (x + 1.5, -26)])], "#dcb0ff")
                c.dot(x + 1, -31, 2, 3, "#ffffff")
            # crown of shards
            for x, y, L in ((-6, -52, 9), (1, -54, 12), (8, -51, 9)):
                c.pg([(x - 2.6, y), (x + .6, y - L), (x + 2.8, y)], "arc", ol=1, sh=1)
        if p.smear:
            arc_smear(c, 14, -18, 14, 54, 92, -40, "#8f8cff", a=int(250 * p.smear))
            arc_smear(c, 14, -18, 32, 50, 76, -34, "#f0e4ff", a=int(250 * p.smear))
        with c.at(17 + p.hand[0], -17 + p.hand[1], 74 + p.wa):
            _scythe(c, 32)
        hand(c, 17 + p.hand[0], -16 + p.hand[1], "arc", 4.2)
    c.aura("#a173d1", 1, 200)


reaper.shadow = 13
FORMS = {"hero_blade_f1": cutpurse, "hero_blade_f2": duelist, "hero_blade_f3": stalker, "hero_blade_f4": reaper}
