"""Campaign 4, Red Rock Hills: kobold miners, living stone and fire. Clay red, iron and magma."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *

KOB = ("#8a4a35", "#bd6d45", "#e89a62")
ROCK = ("#6b4a47", "#94695c", "#c0937a")
DARK = ("#33303f", "#4d4a5c", "#777488")


def lamp_helmet(c, y, col="gold", w=1.0):
    h = c.sp([(-13 * w, y, 1), (-13 * w, y - 9), (-5, y - 15), (7, y - 15), (15 * w, y - 9), (16 * w, y, 1), (2, y - 2)], col, sh=2)
    c.dst(h, [(-9, y - 7), (-4, y - 11.6)], 2, 1.2, ramp(col)[2])
    c.st([(-16 * w, y), (2, y - 2.4), (20 * w, y)], 3.4, 3.4, col, sh=1)
    c.el(8, y - 8, 4, 4, "iron", ol=1, sh=0); c.on(None, [c.ell(8, y - 8, 2.6)], "#ffe48a"); c.dot(7, y - 10, 2, 2, "#ffffff")


def kobold_head(c, p, eye=YEL):
    s = p.sway
    c.sp([(-9, -30), (-19, -36 - s), (-27 - s, -34 - s * 2, 1), (-19, -27), (-10, -22)], KOB, sh=1)         # ear
    m = c.sp([(-12, -21), (-12, -31), (-3, -36), (8, -34), (14, -28), (23, -24), (25, -19), (16, -15), (4, -13), (-7, -14)], KOB, sh=2)      # snout
    c.on(m, [catmull([(-5, -22), (-4, -30), (6, -32), (13, -27), (11, -22), (2, -20)])], INK)
    vfoe(c, 0, -29, 7, 4, 4, eye); c.dot(22, -23, 2, 2, INK)
    c.dst(m, [(8, -17), (22, -18.4)], 1.4, 1.2, INK); c.pg([(17, -18), (20, -18), (18.5, -14)], "bone", ol=0, sh=0)
    return m


def miner(c, p):
    """Kobold miner: pickaxe and a lamp helmet."""
    p.melee()
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        c.st([(-8, -7), (-17, -5), (-23 - s, -10 - s * 2)], 5, 2, KOB, sh=1)
        hand(c, -12 + p.off[0], -9 + p.off[1], KOB, 4)
        c.sp([(-9, -2, 1), (-10, -11), (0, -16), (9, -10), (9, -2, 1)], "blue", sh=2); c.pg([(-9, -7), (9, -7), (9, -2), (-9, -2)], "brown", ol=1, sh=1)
        with c.at(0, p.head):
            kobold_head(c, p); lamp_helmet(c, -31)
        if p.smear: arc_smear(c, 16, -13, 14, 37, 84, -36, a=int(230 * p.smear))
        with c.at(16 + p.hand[0], -10 + p.hand[1], 48 + p.wa):
            c.st([(-7, 0), (19, 0)], 3, 3, "wood", sh=1)
            c.sp([(15, -14, 1), (20, -8), (22, 0), (20, 8), (13, 15, 1), (16, 6), (17, 0), (17, -7)], "steel", sh=1)
        hand(c, 16 + p.hand[0], -10 + p.hand[1], KOB, 4)


def blaster(c, p):
    """Kobold blaster: lobs dynamite."""
    if p.k >= 0:
        p.x, p.lean, p.hand, p.wa, p.smear, p.sway = [(-4, 9, (-12, -9), 30, 0, -.5), (3, -6, (2, -8), 0, .4, .6), (6, -9, (7, -1), -40, 1, 1), (5, -6, (6, 1), -40, .2, .6), (2, -2, (2, 0), 0, 0, .2), (0, 0, (0, 0), 0, 0, 0)][p.k]
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        c.pg([(-20, -19), (-8, -20), (-8, -4), (-19, -5)], "wood", sh=2)
        for x in (-18, -14, -10): c.st([(x, -18), (x, -26)], 4, 4, "red", ol=1, sh=1); c.st([(x, -27), (x + 1, -30)], 1.2, 1, "cream", ol=0, sh=0)
        hand(c, -11 + p.off[0], -8 + p.off[1], KOB, 4)
        c.sp([(-9, -2, 1), (-10, -11), (0, -16), (9, -10), (9, -2, 1)], "ochre", sh=2); c.st([(-8, -15), (8, -4)], 3, 3, "bark", ol=1, sh=0)
        with c.at(0, p.head):
            kobold_head(c, p, "#ffb557")
            c.st([(-14, -31), (15, -33)], 3, 3, "bark", ol=1, sh=0)
            for x in (0, 9): c.el(x, -34, 5, 4.6, "gold", ol=1, sh=1); c.on(None, [c.ell(x, -34, 3)], RAMP["orange"][1]); c.dot(x - 2, -36, 2, 1, "#ffffff")
            c.sp([(-9, -34), (-12, -44, 1), (-5, -39), (-2, -47, 1), (3, -39), (8, -44, 1), (9, -35)], "coal", sh=1)     # singed hair
        x, y = 17 + p.hand[0], -13 + p.hand[1]
        if p.k not in (2, 3):
            with c.at(x, y - 5, 70 + p.wa):
                c.st([(-5, 0), (6, 0)], 5.4, 5.4, "red", sh=1); c.dst(None, [(0, -3), (0, 3)], 1.6, 1.6, "#fff1cf"); c.st([(7, 0), (11, 2)], 1.4, 1.2, "cream", ol=0, sh=0)
                c.on(None, [c.ell(12, 2, 2.4 + p.glow)], RAMP["magma"][1]); c.dot(11, -3, 2, 2, "#ffffff")
        hand(c, x, y, KOB, 4)


def boulderback(c, p):
    """Armoured: a tortoise under a slab of red rock."""
    p.thrust(6, 11)
    s = p.sway
    for x, f in ((-13, p.fl), (12, p.fr)): c.el(x + f[0] + p.x * .4, -3 + f[1], 6, 4.4, "sand", sh=1)
    with c.at(p.x, p.y, p.lean * .6):
        with c.at(7 + p.hand[0] * .7, p.head):
            m = c.sp([(8, -8), (10, -20), (18, -25), (28, -21), (30, -13), (24, -7), (14, -5)], "sand", sh=2)
            c.on(m, [catmull([(15, -15), (17, -22), (26, -20), (26, -14), (20, -12)])], INK); vfoe(c, 17, -20, 5, 3, 4)
            c.dst(m, [(18, -9.6), (28, -11)], 1.4, 1.2, INK); c.pg([(23, -22), (31, -28, 1), (28, -19)], ROCK, ol=1, sh=1)
        b = c.sp([(-26, -6, 1), (-28, -18), (-22, -31, 1), (-13, -33), (-8, -42, 1), (3, -40), (9, -33, 1), (17, -27), (17, -8, 1), (0, -3)], ROCK, sh=4)
        c.dsp(b, [(-20, -28), (-10, -32), (-7, -38), (-12, -26)], ROCK[2])
        c.dst(b, [(-9, -40), (-4, -28), (-12, -18), (-8, -5)], 1.8, 1.2, ROCK[0]); c.dst(b, [(-4, -28), (8, -24), (15, -28)], 1.6, 1.2, ROCK[0]); c.dst(b, [(-12, -18), (-26, -16)], 1.4, 1, ROCK[0])
        for x, y, r, h in ((-15, -31, 104, 12), (2, -38, 80, 14), (10, -30, 58, 10)):
            with c.at(x, y, r): m = c.pg([(-1, -4), (h, -1), (h - 2, 3), (-1, 4)], "clay", sh=1)
        c.sp([(-30, -8), (-26, -12), (18, -11), (20, -6), (0, -3), (-24, -4)], "sand", sh=1)


def cavebat(c, p):
    """Flying swarm: ember bat."""
    if p.k >= 0: p.x, p.lean = [(-4, 10), (6, -14), (13, -18), (10, -8), (4, 0), (1, 0)][p.k]
    a = p.t * 2 * math.pi
    fl = math.sin(a * 2 if p.anim != "idle" else a * 1) * 1.0
    with c.at(p.x, -13 + 2 * math.sin(a), p.lean):
        for sd in (-1, 1):
            k = 1 if sd > 0 else 1.1
            y = -10 * fl
            m = c.sp([(sd * 5, -6), (sd * 15 * k, -15 + y), (sd * 28 * k, -11 + y * 1.3, 1), (sd * 24 * k, -2 + y, 1), (sd * 18 * k, -5 + y * .6), (sd * 15 * k, 3 + y * .5, 1), (sd * 9, 0), (sd * 5, 3)], "plum", sh=2)
            c.dst(m, [(sd * 6, -6), (sd * 15 * k, -12 + y), (sd * 26 * k, -10 + y * 1.3)], 1.8, 1.2, RAMP["violet"][1])
        b = c.sp([(-10, -2), (-10, -11), (-9, -21, 1), (-4, -15), (4, -15), (9, -21, 1), (11, -11), (10, -2), (0, 5)], DARK, sh=2)
        c.on(b, [catmull([(-5, -4), (-6, -10), (1, -12), (8, -10), (7, -4), (1, -1)])], INK)
        vfoe(c, -3, -10, 6, 4, 4, "#ff8a3c", mad=True)
        c.pg([(-2, -2), (1, -2), (-.5, 3)], "bone", ol=0, sh=0); c.pg([(4, -2), (7, -2), (5.5, 3)], "bone", ol=0, sh=0)


def geode(c, p):
    """Elite, armoured: a golem with an amethyst heart."""
    p.melee(80, -50, 10, -10)
    s = p.sway
    for x, f in ((-12, p.fl), (12, p.fr)): c.sp([(x - 9 + f[0] + p.x * .4, 1 + f[1], 1), (x - 8 + f[0] + p.x * .4, -9 + f[1], 1), (x + 7 + f[0] + p.x * .4, -10 + f[1], 1), (x + 10 + f[0] + p.x * .4, 1 + f[1], 1)], ROCK, sh=2)
    with c.at(p.x, p.y, p.lean * .6):
        ax, ay = -29 + p.off[0], -14 + p.off[1]
        c.st([(-16, -34), (-27, -27), (ax, ay)], 9, 9, ROCK, sh=2); c.sp([(ax - 11, ay - 7), (ax - 2, ay - 11), (ax + 9, ay - 6), (ax + 8, ay + 7), (ax - 8, ay + 8)], ROCK, sh=3)
        for x, y, r, h, cc in ((-16, -42, 116, 17, "violet"), (-6, -46, 96, 21, "violet"), (18, -41, 62, 16, "violet")):
            with c.at(x, y, r): m = c.pg([(-2, -5), (h * .7, -4), (h, 0), (h * .7, 4), (-2, 5)], cc, sh=1); c.dst(m, [(1, -2), (h * .7, -2)], 1.6, 1.2, RAMP["violet"][2])
        b = c.sp([(-20, -9, 1), (-24, -24), (-20, -42, 1), (-4, -48), (16, -46, 1), (25, -32), (21, -10, 1), (0, -6)], ROCK, sh=5)
        c.dsp(b, [(-18, -38), (-6, -45), (4, -45), (-10, -33)], ROCK[2])
        hole = c.on(b, [catmull([(-11, -12), (-12, -24), (-3, -31), (9, -30), (15, -22), (12, -12), (0, -9)])], INK)
        for x, y, r, h in ((-9, -13, 70, 11), (-1, -11, 92, 15), (7, -12, 104, 13), (12, -15, 130, 9), (-10, -22, 20, 8)):
            with c.at(x, y, r): m = c.pg([(-1, -3.2), (h * .7, -2.6), (h, 0), (h * .7, 2.6), (-1, 3.2)], "violet", ol=0, sh=1); c.dst(m, [(1, -1), (h * .7, -1)], 1.2, 1, RAMP["pink"][2])
        with c.at(4, p.head):
            h = c.sp([(-11, -40, 1), (-12, -53), (-3, -59, 1), (9, -57), (15, -49), (13, -39, 1), (1, -37)], ROCK, sh=2)
            c.dst(h, [(-9, -48), (13, -48)], 7, 7, INK); vfoe(c, -1, -50, 8, 4, 4, "#ffb0d2", mad=True); c.dsp(h, [(-8, -54), (-1, -57), (2, -56), (-6, -52)], ROCK[2])
        if p.smear: arc_smear(c, 24, -24, 18, 56, 84, -34, a=int(230 * p.smear))
        x, y = 32 + p.hand[0], -17 + p.hand[1]
        c.st([(20, -36), (x - 1, y - 10), (x, y)], 9.6, 10, ROCK, sh=2); c.sp([(x - 10, y - 8), (x + 2, y - 12), (x + 12, y - 5), (x + 10, y + 8), (x - 6, y + 9)], ROCK, sh=3)
        with c.at(x + 4, y - 8, 70): c.pg([(0, -3), (8, 0), (0, 3)], "violet", ol=1, sh=1)


def foreman(c, p):
    """Elite: the drill foreman."""
    p.thrust(10, 15)
    s = p.sway
    feet(c, p, "coal", 9, 6.6, 4.4)
    with c.at(p.x, p.y, p.lean * .7):
        c.st([(-12, -9), (-24, -6), (-32 - s, -13 - s * 2)], 7, 2.4, KOB, sh=1)
        c.st([(-14, -30), (-20, -40)], 6, 6, "iron", sh=1)
        for i in range(2):
            t = (p.t + i * .5) % 1; c.on(None, [c.ell(-22 - 6 * t, -44 - 12 * t, 2 + 3 * t)], "#c3cde4", a=int(180 * (1 - t)))
        m = c.sp([(-16, -3, 1), (-18, -18), (-10, -29), (8, -30), (17, -20), (16, -3, 1)], "red", sh=4)
        c.pg([(-8, -26), (9, -27), (11, -4), (-9, -4)], "wood", ol=1, sh=2); c.dst(None, [(-17, -10), (17, -10)], 4, 4, RAMP["bark"][0]); c.dot(-1, -13, 6, 6, RAMP["gold"][1])
        with c.at(2, -14 + p.head, 0, 1.25, snap=False):
            kobold_head(c, p); lamp_helmet(c, -31, "orange", 1.05)
        # steam drill held with both hands
        x, y = 16 + p.hand[0], -13 + p.hand[1]
        with c.at(x, y, 2):
            if p.smear > .3: c.on(None, [[(30, -9), (62, -1), (62, 1), (30, 9)]], "#fff1cf", a=int(190 * p.smear))
            c.pg([(-12, -9), (12, -10), (13, 9), (-12, 8)], "gold", sh=2); c.dst(None, [(-4, -10), (-4, 9)], 2, 2, RAMP["gold"][0]); c.st([(13, -11), (13, 10)], 4, 4, "iron", ol=1, sh=1)
            d = c.pg([(16, -9), (24, -7), (40, 0), (24, 7), (16, 9)], "steel", sh=2)
            for k in range(4):
                xx = 17 + ((k * 6 + p.i * 2) % 24); c.dst(d, [(xx, -9), (xx + 4, 9)], 1.8, 1.8, RAMP["iron"][0])
        hand(c, x - 7, y + 6, KOB, 5); hand(c, x + 5, y - 10, KOB, 4.6)


def cinderjaw(c, p):
    """Boss: Cinderjaw, a magma salamander with a furnace throat."""
    p.thrust(8, 13)
    s = p.sway
    a = p.t * 2 * math.pi
    BODY = ("#3a2632", "#5c3a40", "#8a5a52")
    # tail
    with c.at(p.x, p.y, 0):
        c.st([(-18, -14), (-36, -8), (-50, -14 - s * 2), (-57 - s, -28 - s * 3)], 17, 5, BODY, sh=3)
        c.sp([(-61 - s, -26 - s * 3), (-64 - s, -38 - s * 3), (-57 - s * 2, -50 - s * 2, 1), (-53 - s, -38 - s * 3), (-49 - s, -43 - s * 2, 1), (-51 - s, -28 - s * 3)], "magma", sh=1); c.on(None, [c.ell(-56 - s, -32 - s * 3, 3, 5)], RAMP["magma"][2])
    for x, f, k in ((-20, p.fr, .9), (22, p.fl, .9)): c.el(x + f[0] + p.x * .4 + 5, -4 + f[1], 8, 5, BODY[0], sh=0)
    with c.at(p.x, p.y, p.lean * .5):
        b = c.sp([(-30, -10), (-31, -25), (-20, -38), (2, -42), (22, -36), (28, -20), (22, -7), (-4, -4)], BODY, sh=5)
        c.dsp(b, [(-24, -5), (-18, -16), (4, -18), (24, -14), (20, -4)], "ochre")
        for i in range(4): c.dst(b, [(-16 + i * 11, -15), (-14 + i * 11, -3)], 1.4, 1.2, RAMP["ochre"][0])
        for pts in ([(-24, -28), (-17, -24), (-19, -18)], [(-10, -36), (-5, -29), (-9, -24), (-3, -20)], [(8, -36), (6, -28), (12, -24)]): c.dst(b, pts, 2.2, 1.4, RAMP["magma"][1])
        for x, y, h in ((-25, -33, 13), (-13, -39, 17), (1, -42, 17)):
            m = c.pg([(x - 6, y + 4), (x - 3 - s, y - h), (x + 6, y + 1)], "magma", sh=1); c.dpg(m, [(x - 2, y + 3), (x - 2 - s * .6, y - h * .5), (x + 3, y + 2)], RAMP["magma"][2])
        with c.at(p.hand[0] * .5, p.head):
            # jaw opens when it bites
            op = 0 if p.k < 0 else [3, 10, 12, 8, 3, 0][p.k]
            j = c.sp([(16, -24 + op * .3), (30, -22 + op), (46, -23 + op), (50, -18 + op), (38, -12 + op), (20, -11 + op * .5)], BODY, sh=2)
            if op > 2:
                c.sp([(20, -27), (44, -30), (46, -22 + op), (30, -20 + op), (18, -20)], "magma", ol=0, sh=0); c.on(None, [c.ell(30, -25 + op * .4, 8, 2 + op * .35)], RAMP["magma"][2])
                for x in (32, 38, 44): c.pg([(x - 2, -22 + op), (x + 2, -22 + op), (x, -28 + op)], "bone", ol=1, sh=0)
            h = c.sp([(10, -24), (9, -40), (18, -52), (30, -52), (38, -42), (50, -38), (54, -30), (48, -24), (30, -23)], BODY, sh=4)
            c.dsp(h, [(16, -47), (24, -50), (30, -49), (20, -43)], BODY[2])
            for x in (34, 40, 46): c.pg([(x - 2, -25), (x + 2, -25), (x, -18)], "bone", ol=1, sh=0)
            c.on(h, [catmull([(22, -38), (24, -45), (32, -45), (36, -39), (30, -35)])], INK); c.dot(27, -43, 5, 5, "#ffe27a"); c.dot(29, -43, 2, 5, INK)
            c.dst(h, [(20, -47), (35, -42)], 2.6, 2.6, BODY[0]); c.dot(49, -34, 2, 2, INK)
            for x, y, L in ((14, -48, 19), (22, -53, 16)): c.st([(x, y), (x - L * .6, y - 5), (x - L, y - 13 - s)], 7, 2.2, "bone", sh=1)
    for x, f in ((-15, p.fl), (17, p.fr)):
        c.st([(x + p.x * .6, -15 + p.y), (x + 2 + f[0] + p.x * .4, -5 + f[1])], 10, 9, BODY, sh=2); c.sp([(x - 7 + f[0] + p.x * .4, 1 + f[1], 1), (x - 5 + f[0] + p.x * .4, -5 + f[1]), (x + 7 + f[0] + p.x * .4, -6 + f[1]), (x + 14 + f[0] + p.x * .4, 1 + f[1], 1)], BODY, sh=1)
        for k in (4, 8, 12): c.dot(x + k - 1 + f[0] + p.x * .4, -1 + f[1], 2, 2, RAMP["bone"][1])


boulderback.shadow = 25; cavebat.shadow = 11; geode.shadow = 27; foreman.shadow = 22; cinderjaw.shadow = 40
FORMS = {"mon_rock_miner": miner, "mon_rock_blaster": blaster, "mon_rock_boulderback": boulderback, "mon_rock_bat": cavebat, "mon_rock_geode": geode, "mon_rock_foreman": foreman, "mon_rock_cinderjaw": cinderjaw}
