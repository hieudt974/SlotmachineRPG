"""Jinx, the Gambler: Street Hustler -> Card Sharp -> High Roller -> Fortune King."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_hook import face
from heroes_mage import _star, _spark

SKIN = ("#c9855f", "#eab48a", "#ffd9b3")
GREEN = ("#1f5f4a", "#2f8f63", "#6fd08c")


def suit(c, x, y, k, s=1.0):
    col = RAMP["red"][1] if k in (0, 1) else INK
    if k == 0: c.on(None, [c.ell(x - 1.3 * s, y - .8 * s, 1.6 * s), c.ell(x + 1.3 * s, y - .8 * s, 1.6 * s), [(x - 2.8 * s, y - .2 * s), (x + 2.8 * s, y - .2 * s), (x, y + 3.2 * s)]], col)
    elif k == 1: c.on(None, [[(x, y - 3.2 * s), (x + 2.4 * s, y), (x, y + 3.2 * s), (x - 2.4 * s, y)]], col)
    elif k == 2: c.on(None, [c.ell(x - 1.4 * s, y + .8 * s, 1.6 * s), c.ell(x + 1.4 * s, y + .8 * s, 1.6 * s), [(x - 2.8 * s, y + .4 * s), (x + 2.8 * s, y + .4 * s), (x, y - 3.2 * s)], [(x - .6, y), (x + .6, y), (x + 1.2 * s, y + 3.2 * s), (x - 1.2 * s, y + 3.2 * s)]], col)
    else: c.on(None, [c.ell(x, y - 1.6 * s, 1.5 * s), c.ell(x - 1.6 * s, y + .6 * s, 1.5 * s), c.ell(x + 1.6 * s, y + .6 * s, 1.5 * s), [(x - .5, y), (x + .5, y), (x + 1 * s, y + 3 * s), (x - 1 * s, y + 3 * s)]], col)


def card(c, x, y, rot=0, k=0, s=1.0, back=None):
    with c.at(x, y, rot):
        c.pg([(-4.4 * s, -6.4 * s), (4.4 * s, -6.4 * s), (4.4 * s, 6.4 * s), (-4.4 * s, 6.4 * s)], back or "white", ol=1, sh=0)
        if back: c.on(None, [[(0, -4 * s), (2.6 * s, 0), (0, 4 * s), (-2.6 * s, 0)]], "#ffe48a")
        else: suit(c, 0, 0, k, .95 * s)


def fan(c, x, y, rot, n=3, s=1.0, r=9):
    for i in range(n):
        a = (i - (n - 1) / 2) * -22
        with c.at(x, y, rot + a): card(c, 0, -r * s, 0, i % 4, s)


def die(c, x, y, r, rot=0, col="red", face_=5):
    with c.at(x, y, rot):
        c.pg([(-r, -r), (r, -r), (r, r), (-r, r)], col, ol=1, sh=1)
        P = {1: [(0, 0)], 3: [(-.5, -.5), (0, 0), (.5, .5)], 5: [(-.5, -.5), (.5, -.5), (0, 0), (-.5, .5), (.5, .5)], 6: [(-.5, -.6), (.5, -.6), (-.5, 0), (.5, 0), (-.5, .6), (.5, .6)]}[face_]
        for a, b in P: c.on(None, [c.ell(a * r, b * r, max(.9, r * .17))], "#ffffff")


def coin(c, x, y, r, t):
    w = max(.8, abs(math.cos(t)) * r)
    c.el(x, y, w, r, "gold", ol=1, sh=1)
    if w > r * .6: c.on(None, [c.ell(x, y, w * .45, r * .5)], RAMP["gold"][2])


def throw(p):
    """Card throw: wind back, flick forward."""
    if p.k >= 0:
        p.x, p.lean, p.hand, p.wa, p.smear, p.sway = [(-3, 7, (-10, -5), 40, 0, -.4), (4, -7, (6, -3), -30, 1, .8), (6, -9, (9, 0), -60, .6, 1.1), (5, -6, (8, 2), -60, .2, .7), (2, -2, (3, 1), -20, 0, .2), (0, 0, (0, 0), 0, 0, 0)][p.k]
        p.fl = (-p.x * .8, 0)
    return p


def _fling(c, p, x, y, k=0, s=1.0, col="#fff1cf"):
    if p.smear > .5:
        c.on(None, [[(x + 2, y - 4), (x + 26, y - 1.4), (x + 26, y + .4), (x + 2, y + 4)]], col, a=200)


def hustler(c, p):
    throw(p)
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        fan(c, -14 + p.off[0], -11 + p.off[1], 18, 3, .8, 8); hand(c, -13 + p.off[0], -9 + p.off[1], SKIN)
        c.sp([(-10, -2, 1), (-10, -12), (-5, -17), (6, -17), (10, -12), (10, -2, 1)], "white", sh=2)
        c.sp([(-10, -2, 1), (-10, -13), (-5, -17, 1), (0, -8, 1), (6, -17, 1), (10, -13), (10, -2, 1), (3, -2, 1), (0, -5, 1), (-3, -2, 1)], GREEN, ol=1, sh=1)
        c.pg([(-9, -8), (-4, -8), (-4, -3), (-9, -3)], "violet", ol=1, sh=0)
        with c.at(0, p.head):
            face(c, SKIN); c.dst(None, [(3, -18.4), (8, -17.4), (13, -20)], 1.8, 1.4, INK)
            c.sp([(-10, -26, 1), (-14 - s, -31), (-15 - s, -20, 1), (-10, -17), (-7, -24)], "violet", sh=1)
            c.sp([(4, -31, 1), (12, -34), (17, -29), (15, -23, 1), (11, -28)], "violet", ol=1, sh=1)
            # flat cap
            h = c.sp([(-16, -32), (-13, -41), (0, -45), (13, -42), (18, -34), (10, -32), (-6, -30)], GREEN, sh=2)
            c.dst(h, [(-8, -37), (0, -41), (6, -41)], 1.6, 1.2, GREEN[2]); c.dst(h, [(2, -45), (3, -33)], 1.2, 1.2, GREEN[0])
            c.sp([(4, -34, 1), (14, -36), (25, -31, 1), (16, -29), (6, -31)], GREEN, sh=1); c.el(1, -45, 2.2, 1.8, GREEN, ol=1, sh=0)
        x, y = 19 + p.hand[0], -11 + p.hand[1]
        _fling(c, p, x, y)
        if p.k not in (2, 3): card(c, x + 2, y - 7, -14 + p.wa * .5, 0, .9)
        hand(c, x, y, SKIN)


def sharp(c, p):
    throw(p)
    s = p.sway
    feet(c, p, "coal", 6.4)
    with c.at(p.x, p.y, p.lean):
        fan(c, -16 + p.off[0], -13 + p.off[1], 16, 4, .95, 9); hand(c, -15 + p.off[0], -10 + p.off[1], "white")
        c.sp([(-12, -2, 1), (-11, -14), (-6, -19), (7, -19), (11, -13), (12, -2, 1)], "white", sh=2)
        c.sp([(-13, -1, 1), (-11, -14), (-5, -19, 1), (1, -8, 1), (7, -19, 1), (12, -13), (13, -1, 1), (4, -2, 1), (1, -6, 1), (-3, -2, 1)], "violet", ol=2, sh=2)
        c.pg([(-4, -20), (1, -17.6), (6, -20), (6, -14), (1, -16), (-4, -14)], "red", ol=1, sh=0)
        for y in (-6, -3): c.dot(5, y, 2, 2, RAMP["gold"][1])
        with c.at(0, p.head):
            face(c, SKIN, -1); c.dst(None, [(3, -19.4), (8, -18.4), (13, -21)], 1.8, 1.4, INK); c.dot(6, -18, 4, 1, "#ffffff")
            c.sp([(-10, -28, 1), (-16 - s, -30), (-18 - s, -18, 1), (-11, -17), (-7, -25)], "violet", sh=1)
            # wide hat with a card in the band
            h = c.sp([(-12, -34, 1), (-12, -47), (-4, -49), (1, -46), (7, -50), (14, -46), (15, -34, 1)], "coal", sh=3)
            c.dst(h, [(-8, -45), (-8, -38)], 2, 1.6, RAMP["coal"][2])
            c.st([(-12, -38), (1, -40), (15, -38)], 4.4, 4.4, "red", ol=1, sh=0)
            card(c, 9, -46, -16, 2, .9)
            c.sp([(-27 - s, -36 - s, 1), (-13, -33), (2, -35), (15, -33), (28, -38, 1), (18, -28), (2, -29), (-16, -28)], "coal", sh=2)
            c.dst(None, [(6, -34), (17, -31)], 2, 2, INK)
        x, y = 17 + p.hand[0], -14 + p.hand[1]
        _fling(c, p, x, y)
        if p.k not in (2, 3): fan(c, x + 1, y, -16 + p.wa * .5, 2, 1, 7)
        hand(c, x, y, "white")


def highroller(c, p):
    throw(p)
    s = p.sway
    feet(c, p, "coal", 7, 5.2, 3.6)
    with c.at(p.x, p.y, p.lean):
        # diamond lined cape
        m = cape(c, -2, -24, 24, 24, "violet", p.sway, trim=RAMP["gold"][1])
        for x, y in ((-14, -12), (-20 - s * 2, -6), (-10, -4), (-18, -17)): c.on(None, [[(x, y - 3.4), (x + 2.6, y), (x, y + 3.4), (x - 2.6, y)]], GREEN[1])
        hand(c, -17 + p.off[0], -12 + p.off[1], "white", 4)
        coin(c, -18 + p.off[0], -22 + p.off[1] - 5 * abs(math.sin(p.t * 3.14)), 4.6, p.t * 6.28)
        c.sp([(-15, -1, 1), (-12, -16), (-7, -22), (8, -22), (13, -15), (16, -1, 1), (8, -5, 1), (1, -2), (-6, -5, 1)], GREEN, sh=3)
        c.pg([(-4, -21), (7, -21), (8, -6), (1, -3), (-5, -6)], "white", ol=1, sh=1); c.sp([(-4, -21), (1, -16), (7, -21), (5, -11, 1), (1, -8, 1), (-2, -11, 1)], "red", ol=1, sh=1); c.el(1.4, -17, 2, 2, "gold", ol=1, sh=0)
        with c.at(0, p.head):
            face(c, SKIN, -3); c.dst(None, [(2, -21.4), (8, -20), (14, -24)], 2.2, 1.6, INK); c.dst(None, [(5, -20.8), (11, -21.6)], 1.2, 1.2, "#ffffff")
            c.el(11.6, -29, 5, 5, "gold", ol=1, sh=0); c.on(None, [c.ell(11.6, -29, 3.2)], "#c4f2f7"); c.dot(10, -30, 3, 4, INK); c.dst(None, [(15, -26), (17, -17)], 1, 1, RAMP["gold"][1])
            c.sp([(-10, -30, 1), (-17 - s, -32), (-21 - s, -19, 1), (-12, -17), (-7, -26)], "violet", sh=1)
            h = c.pg([(-11, -36), (-15, -62), (0, -65), (16, -63), (15, -36)], "coal", sh=3)
            c.dst(h, [(-10, -59), (-8, -44)], 2.4, 2, RAMP["coal"][2])
            c.st([(-11, -41), (2, -42.6), (15, -41)], 6, 6, GREEN, ol=1, sh=1)
            c.sp([(-23, -41, 1), (-10, -36), (2, -37.6), (14, -36), (27, -41, 1), (18, -31), (2, -32), (-15, -31)], "coal", sh=2)
            die(c, 7, -49, 5, 12, "red", 5); die(c, -3, -46, 4, -18, "white", 1); c.dot(-4, -47, 2, 2, INK)
        x, y = 24 + p.hand[0], -12 + p.hand[1]
        _fling(c, p, x, y, col="#ffe48a")
        if p.k not in (2, 3): fan(c, x + 1, y + 1, -14 + p.wa * .5, 5, 1.05, 10)
        hand(c, x, y, "white", 4)


def fortuneking(c, p):
    throw(p)
    s = p.sway
    hov = [0, 1, 2, 3, 2, 1][p.i] if p.anim != "attack" else 2
    with c.at(p.x, p.y - hov - 1, p.lean):
        t = p.t * 2 * math.pi
        def ring(front):
            for i in range(6):
                a = t + i * math.pi / 3
                x, y = 35 * math.cos(a), 9 * math.sin(a)
                if (y > 0) != front: continue
                if i % 2: coin(c, x, -25 + y, 4.8, a * 2)
                else: card(c, x, -25 + y, 12 * math.sin(a), i // 2, .85)
        ring(False)
        cape(c, -2, -29, 30, 30, "red", p.sway, trim=RAMP["cream"][1])
        hand(c, -21 + p.off[0], -16 + p.off[1], "white", 4.2)
        # harlequin coat, half green and half violet
        m = c.sp([(-19 - s, 1, 1), (-14, -17), (-8, -26), (9, -26), (16, -16), (20 - s, 1, 1), (12, -4, 1), (7 - s, 3, 1), (1, -3, 1), (-6 - s, 3, 1), (-11, -4, 1)], "violet", sh=3)
        c.dpg(m, [(1, -30), (30, -30), (30, 8), (1, 8)], GREEN[1])
        for x, y in ((-8, -10), (-13, -4), (-4, -4)): c.on(m, [[(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)]], GREEN[1])
        for x, y in ((10, -10), (15, -4), (6, -4)): c.on(m, [[(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)]], RAMP["violet"][1])
        c.sp([(-17, -26), (-6, -22), (1, -24), (8, -22), (19, -26), (21, -17, 1), (13, -19), (8, -13, 1), (1, -18), (-6, -13, 1), (-11, -19), (-19, -17, 1)], "gold", sh=1); c.el(1, -20, 3.6, 3.6, "red", ol=1, sh=1)
        with c.at(0, p.head):
            # jester horns with bells
            for sd, col in ((-1, "violet"), (1, GREEN)):
                c.sp([(1 + sd * 4, -44), (1 + sd * 15, -58), (1 + sd * 29, -58 - s), (1 + sd * 34 , -46 - s, 1), (1 + sd * 25, -48), (1 + sd * 15, -38)], col, sh=2); c.el(1 + sd * 34, -43 - s, 3.8, 3.8, "gold", ol=1, sh=1)
            f = face(c, SKIN, -5, blush=None)
            # half golden mask
            mk = c.raster([catmull([(-11, -24), (-12, -34), (-4, -41), (8, -41), (15, -34), (14, -24), (6, -19), (-4, -19)])]) & c.raster([[(5, -60), (40, -60), (40, -10), (7, -10)]])
            c.put(mk, RAMP["gold"][1]); c.on(None, [c.ell(11, -31, 3.6, 3.2)], INK); c.dot(10, -33, 3, 3, "#ffffff"); c.dst(None, [(6, -40), (7, -19)], 1.4, 1.4, INK)
            c.dst(None, [(-2, -23), (5, -21), (13, -25)], 2.6, 1.8, INK); c.dst(None, [(0, -22.6), (11, -23.4)], 1.2, 1.2, "#ffffff"); c.dot(1, -29, 3, 1, RAMP["violet"][1]); c.dot(2, -28, 1, 3, RAMP["violet"][1])
            c.pg([(-14, -41), (-18, -58), (-8, -50), (-4, -66), (2, -52), (9, -66), (12, -50), (22, -58), (19, -41), (2, -45)], "gold", sh=2)
            c.dot(-12, -46, 3, 3, RAMP["red"][1]); c.dot(14, -46, 3, 3, RAMP["red"][1])
            with c.at(2, -49): c.on(None, [], INK); c.pg([(-4.6, -5), (4.6, -5), (4.6, -2.4), (1.4, 5), (-2.4, 5), (.8, -2), (-4.6, -2)], "red", ol=1, sh=0)      # lucky seven
        x, y = 23 + p.hand[0], -19 + p.hand[1]
        _fling(c, p, x, y, col="#ffe48a")
        with c.at(x, y, 70 + p.wa * .6):
            c.st([(-9, 0), (15, 0)], 3.4, 3.4, "gold", sh=1); die(c, 22, 0, 8, 12 + 8 * p.sway, "red", 6)
            if p.smear > .4: _spark(c, 22, 0, 17, "#ffffff", 220)
        hand(c, x, y, "white", 4.4)
        ring(True)
    c.aura("#ffe48a", 1, 210)


fortuneking.shadow = 17
FORMS = {"hero_luck_f1": hustler, "hero_luck_f2": sharp, "hero_luck_f3": highroller, "hero_luck_f4": fortuneking}
