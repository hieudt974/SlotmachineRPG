"""Brunn, the Axe: Woodcutter -> Raider -> Bear Chief -> Storm Jarl."""
from forge import INK, RAMP, ramp
from rig import *


def _beard(c, x, y, w, h, col, p, braids=0):
    s = p.sway * 1.5
    m = c.sp([(x - w, y - 5), (x - w * .9, y + h * .45), (x - w * .45 - s, y + h * .8), (x - s, y + h, 1), (x + w * .5 - s, y + h * .78), (x + w * .95, y + h * .4), (x + w, y - 5), (x + w * .4, y - 2), (x, y - 3), (x - w * .4, y - 2)], col, sh=2)
    c.dst(m, [(x - w * .35, y + 2), (x - w * .2 - s, y + h * .7)], 1.4, 1, ramp(col)[0])
    c.dst(m, [(x + w * .35, y + 2), (x + w * .15 - s, y + h * .7)], 1.4, 1, ramp(col)[0])
    c.dst(m, [(x - w * .75, y), (x - w * .5, y + h * .4)], 1.6, 1, ramp(col)[2])
    for i in range(braids):
        k = -1 if i == 0 else 1
        bx = x + k * w * .5 - s
        c.el(bx, y + h * .85, 2.4, 2.4, "gold", ol=1, sh=0)
        c.sp([(bx - 2, y + h * .9), (bx - 2.4, y + h * 1.15), (bx, y + h * 1.4, 1), (bx + 2.4, y + h * 1.15), (bx + 2, y + h * .9)], col, ol=1, sh=1)
    return m


def _horn(c, x, y, k, L, w, col="bone"):
    m = c.sp([(x, y - w * .5), (x + k * L * .55, y - w * .7), (x + k * L * .9, y - L * .95, 1), (x + k * L * 1.05, y - L * .2), (x + k * L * .5, y + w * .8), (x, y + w * .6)], col, sh=2)
    c.dst(m, [(x + k * L * .45, y - w), (x + k * L * .42, y + w)], 1.2, 1.2, ramp(col)[0])
    return m


def woodcutter(c, p):
    p.melee()
    feet(c, p, "bark")
    with c.at(p.x, p.y, p.lean):
        hand(c, -13 + p.off[0], -9 + p.off[1])
        m = c.sp([(-10, -3, 1), (-11, -12), (-6, -17), (7, -17), (11, -11), (10, -3, 1)], "red", sh=2)
        for x in (-6, 0, 6):
            c.dst(m, [(x, -18), (x, 0)], 1, 1, RAMP["red"][0])
        c.dst(m, [(-12, -10), (12, -10)], 1, 1, RAMP["red"][0])
        with c.at(0, p.head):
            c.sp([(-11, -20), (-12, -31), (-4, -38), (7, -38), (14, -30), (13, -20), (6, -14), (-5, -14)], "skin", sh=2)
            eyes(c, 2, -31, 8, 3, 4, glint="#ffffff")
            _beard(c, 2, -20, 11, 12, "orange", p)
            c.el(7, -24, 3, 2.4, "skin", ol=1, sh=0)
            with c.at(0, -4):
                # knitted cap
                h = c.sp([(-14, -30, 1), (-13, -41), (-3, -47), (8, -45), (15, -32, 1)], "teal", sh=2)
                c.sp([(-16, -34), (1, -36), (17, -35), (17, -30), (1, -31), (-16, -29)], "cream", sh=1)
                for x in range(-13, 16, 4):
                    c.dst(None, [(x, -34), (x, -31)], 1, 1, RAMP["cream"][0])
                c.el(-6, -48, 3.6, 3.6, "cream", ol=1, sh=1)
        if p.smear:
            arc_smear(c, 16, -14, 12, 36, 84, -34, a=int(235 * p.smear))
        with c.at(18 + p.hand[0], -12 + p.hand[1], 44 + p.wa):
            axe(c, 17, "steel", "wood", .72)
        hand(c, 18 + p.hand[0], -12 + p.hand[1])


def raider(c, p):
    p.melee()
    feet(c, p, "bark", 6.5, 4.8, 3.4)
    with c.at(p.x, p.y, p.lean):
        hand(c, -15 + p.off[0], -10 + p.off[1], r=4)
        m = c.sp([(-11, -3, 1), (-13, -13), (-7, -19), (8, -19), (13, -12), (11, -3, 1)], "brown", sh=3)
        c.dst(m, [(-12, -7), (12, -7)], 3, 3, RAMP["bark"][0]); c.el(1, -7, 2.8, 2.8, "gold", ol=1, sh=0)
        # fur collar
        c.sp([(-14, -15, 1), (-13, -20), (0, -22), (13, -20), (15, -14, 1), (9, -15), (5, -12, 1), (0, -15), (-5, -12, 1), (-9, -15)], "cream", sh=1)
        with c.at(0, p.head):
            c.sp([(-12, -22), (-13, -34), (-4, -41), (8, -41), (15, -33), (14, -22), (6, -16), (-6, -16)], "skin", sh=2)
            eyes(c, 3, -33, 8, 3, 5, glint="#ffffff")
            _beard(c, 2, -21, 13, 14, "orange", p, 2)
            c.el(8, -25.5, 3.2, 2.6, "skin", ol=1, sh=0)
            with c.at(0, -4):
                _horn(c, -11, -41, -1, 12, 6)
                _horn(c, 13, -41, 1, 11, 6)
                h = c.sp([(-15, -33, 1), (-14, -46), (-4, -52), (8, -51), (17, -44), (17, -33, 1)], "iron", sh=3)
                c.dsp(h, [(-10, -44), (-4, -49), (0, -48), (-6, -43)], RAMP["iron"][2])
                c.st([(-15, -34.5), (17, -34.5)], 3.6, 3.6, "gold", sh=1)
                c.pg([(3, -52), (7, -52), (8, -28), (6, -26), (4, -28)], "gold", ol=1, sh=1) if False else c.pg([(-1, -52), (3, -52), (3, -36), (-1, -36)], "gold", ol=1, sh=0)
        if p.smear:
            arc_smear(c, 18, -15, 14, 43, 86, -36, a=int(235 * p.smear))
        with c.at(21 + p.hand[0], -13 + p.hand[1], 42 + p.wa):
            axe(c, 21, "steel", "bark", .9, True)
        hand(c, 21 + p.hand[0], -13 + p.hand[1], r=4)


def chief(c, p):
    p.melee(reach=10)
    feet(c, p, "bark", 7.5, 5.4, 3.8)
    with c.at(p.x, p.y, p.lean):
        # second axe on the far side
        with c.at(-17 + p.off[0], -15 + p.off[1], 122 - p.wa * .4):
            axe(c, 18, "steel", "bark", .82)
        hand(c, -17 + p.off[0], -14 + p.off[1], r=4.2)
        cape(c, -3, -24, 21, 21, "bark", p.sway, True)
        m = c.sp([(-13, -3, 1), (-15, -15), (-8, -22), (10, -22), (15, -14), (13, -3, 1)], "skin", sh=3)
        c.dst(m, [(-12, -22), (12, -4)], 4, 4, RAMP["bark"][1])
        c.dst(m, [(-14, -6), (14, -6)], 4.4, 4.4, RAMP["brown"][0]); c.el(1, -6.5, 3.6, 3.6, "gold", ol=1, sh=1)
        c.dst(m, [(6, -18), (11, -15)], 1.6, 1.6, "#ba4848")
        with c.at(0, p.head):
            c.sp([(-13, -24), (-14, -37), (-4, -44), (9, -44), (16, -36), (15, -24), (6, -18), (-6, -18)], "skin", sh=2)
            c.dst(None, [(4, -27), (4, -36)], 0.1, 0.1, INK)
            c.dst(None, [(-2, -30.5), (17, -30.5)], 2.4, 2.4, "#ba4848")            # war paint
            eyes(c, 3, -36, 9, 3, 5, glint="#ffffff")
            _beard(c, 2, -23, 15, 17, "orange", p, 2)
            c.el(9, -28, 3.4, 2.8, "skin", ol=1, sh=0)
            with c.at(0, -6):
                # bear hood: ears, muzzle and fangs over the brow
                c.el(-10, -58, 5.4, 5.4, "brown", sh=2); c.el(-9.5, -57.5, 2.4, 2.4, "clay", ol=0, sh=0)
                c.el(11, -59, 5.0, 5.0, "brown", sh=2); c.el(11, -58.5, 2.2, 2.2, "clay", ol=0, sh=0)
                h = c.sp([(-17, -28, 1), (-19, -42), (-12, -56), (3, -60), (17, -54), (22, -42), (19, -37, 1), (4, -40), (-11, -37), (-13, -29, 1)], "brown", sh=3)
                c.dsp(h, [(-13, -50), (-6, -56), (0, -56), (-8, -49)], RAMP["brown"][2])
                c.sp([(4, -50), (14, -52), (24, -47), (23, -41), (12, -40), (5, -43)], "wood", sh=2)
                c.el(22, -48, 3, 2.4, INK, ol=0, sh=0)
                c.dot(2, -51, 3, 2, INK); c.dot(11, -54, 3, 2, INK)
                for x in (8, 14, 19):
                    c.pg([(x - 1.8, -41), (x + 1.8, -41), (x, -36)], "white", ol=1, sh=0)
        if p.smear:
            arc_smear(c, 19, -16, 15, 49, 88, -36, "#ffb557", a=int(240 * p.smear))
        with c.at(24 + p.hand[0], -15 + p.hand[1], 42 + p.wa):
            axe(c, 24, "steel", "bark", 1.08, True)
        hand(c, 24 + p.hand[0], -15 + p.hand[1], r=4.4)


def jarl(c, p):
    p.melee(reach=11)
    feet(c, p, "iron", 8, 5.6, 4)
    fl = p.sway * 2
    with c.at(p.x, p.y, p.lean):
        with c.at(-19 + p.off[0], -16 + p.off[1], 122 - p.wa * .4):
            axe(c, 21, "coal", "iron", .95, False, "magma")
        hand(c, -19 + p.off[0], -15 + p.off[1], "iron", r=4.4)
        cape(c, -3, -26, 24, 24, "plum", p.sway, True, trim=RAMP["orange"][1])
        m = c.sp([(-14, -3, 1), (-16, -16), (-8, -24), (10, -24), (16, -15), (14, -3, 1)], "coal", sh=3)
        c.dst(m, [(-4, -20), (0, -14), (-3, -9), (2, -3)], 2, 1.4, RAMP["magma"][1])
        c.dst(m, [(8, -20), (6, -13), (10, -8)], 2, 1.2, RAMP["magma"][2])
        c.dst(m, [(-15, -5), (15, -5)], 3.4, 3.4, RAMP["gold"][0])
        c.sp([(-18, -18), (-14, -27, 1), (-6, -24), (-8, -17)], "iron", sh=2); c.sp([(8, -24), (17, -28, 1), (20, -18), (11, -17)], "iron", sh=2)
        with c.at(0, p.head):
            c.sp([(-13, -26), (-14, -39), (-4, -46), (9, -46), (16, -38), (15, -26), (6, -20), (-6, -20)], "skin", sh=2)
            c.dst(None, [(-2, -36), (17, -36)], 8, 8, INK)
            eyes(c, 2, -38, 9, 4, 5, "#ff8a3c")
            c.dot(3, -37, 2, 3, "#ffe27a"); c.dot(12, -37, 2, 3, "#ffe27a")
            # burning beard
            b = c.sp([(-13, -30), (-17 - fl, -20, 1), (-11, -21), (-12 - fl, -9, 1), (-5, -14), (-2 - fl, -2, 1), (3, -13), (9 - fl, -6, 1), (10, -17), (17 - fl, -14, 1), (17, -30), (9, -26), (2, -28), (-5, -26)], "magma", sh=3)
            c.dsp(b, [(-7, -24), (-6, -17), (-2 - fl, -9, 1), (2, -17), (8, -14, 1), (10, -24), (2, -25)], RAMP["magma"][2])
            c.el(9, -29, 3.4, 2.8, "skin", ol=1, sh=0)
            with c.at(0, -5):
                # antler helm
                for k, x in ((-1, -12), (1, 14)):
                    c.st([(x, -51), (x + k * 9, -56), (x + k * 13, -68)], 5, 2.6, "bone", sh=1)
                    c.st([(x + k * 8, -56), (x + k * 17, -59)], 3.4, 2, "bone", sh=1)
                    c.st([(x + k * 11, -61), (x + k * 5, -68)], 3, 2, "bone", sh=1)
                    c.st([(x, -51), (x + k * 9, -56), (x + k * 13, -68)], 2.4, 1.4, "bone", ol=0, sh=0)
                h = c.sp([(-17, -36, 1), (-16, -50), (-5, -57), (9, -56), (19, -49), (19, -36, 1)], "coal", sh=3)
                c.dsp(h, [(-12, -48), (-5, -54), (0, -53), (-7, -47)], RAMP["coal"][2])
                c.st([(-17, -38.5), (19, -38.5)], 4, 4, "gold", sh=1)
                c.el(1, -47, 3.6, 4.4, "magma", ol=1, sh=1); c.dot(0, -50, 2, 2, "#fff1cf")
        if p.smear:
            arc_smear(c, 20, -17, 16, 55, 90, -38, "#ff8a3c", a=int(250 * p.smear))
            arc_smear(c, 20, -17, 32, 51, 74, -34, "#ffe27a", a=int(250 * p.smear))
        with c.at(26 + p.hand[0], -16 + p.hand[1], 42 + p.wa):
            axe(c, 27, "coal", "iron", 1.22, True, "magma")
        hand(c, 26 + p.hand[0], -16 + p.hand[1], "iron", 4.6)
    c.aura("#ff8a3c", 1, 190)


FORMS = {"hero_axe_f1": woodcutter, "hero_axe_f2": raider, "hero_axe_f3": chief, "hero_axe_f4": jarl}
