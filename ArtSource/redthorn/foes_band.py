"""Campaign 6, Bandit Hideout: a gang of masked animals. Charcoal, wine red and stolen gold."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_hook import anchor
from heroes_necro import cape

COON = ("#4f5468", "#7a8199", "#b4bccf")
FOX = ("#a84f2c", "#db7a3b", "#ffb06a")
RAT = ("#5c4a4c", "#8a7270", "#bda39a")
BEAR = ("#4a3430", "#6e4d42", "#9a7360")
CROW = ("#1f2238", "#343a5c", "#5d6796")


def cutthroat(c, p):
    """Raccoon with a sabre."""
    p.melee()
    s = p.sway
    feet(c, p, "coal", 6)
    with c.at(p.x, p.y, p.lean):
        t = [(-8, -7), (-18, -9), (-26 - s, -18 - s), (-23 - s, -29 - s)]
        c.st(t, 9, 7, COON, sh=2)
        for k in (.45, .72, .95):
            i = min(2, int(k * 3)); f = k * 3 - i; x = t[i][0] + (t[i + 1][0] - t[i][0]) * f; y = t[i][1] + (t[i + 1][1] - t[i][1]) * f; c.el(x, y, 4.4, 2.2, "coal", rot=-40 if k < .6 else 0, ol=0, sh=0)
        hand(c, -12 + p.off[0], -9 + p.off[1], COON, 4)
        c.sp([(-9, -2, 1), (-10, -11), (0, -16), (10, -10), (9, -2, 1)], "coal", sh=2); c.st([(-9, -6), (9, -6)], 3, 3, "red", ol=1, sh=0); c.dot(0, -8, 3, 3, RAMP["gold"][1])
        with c.at(0, p.head):
            for x in (-9, 11): c.el(x, -36, 5, 5, COON, sh=1); c.on(None, [c.ell(x, -36, 2.4)], INK)
            m = c.sp([(-13, -20), (-14, -31), (-3, -38), (9, -37), (16, -29), (21, -22), (17, -16), (3, -13), (-8, -14)], COON, sh=2)
            c.on(m, [catmull([(-9, -23), (-9, -30), (2, -33), (15, -30), (15, -23), (8, -21), (4, -25), (-2, -21)])], INK); vfoe(c, 0, -30, 9, 4, 4)
            c.dsp(m, [(4, -20), (12, -23), (21, -21), (16, -16)], RAMP["white"][1]); c.dot(18, -22, 3, 3, INK)
            c.sp([(-15, -29, 1), (-13, -38), (1, -42), (15, -38), (18, -31, 1), (1, -35)], "red", sh=1); c.sp([(-13, -33), (-21 - s, -36, 1), (-19, -30), (-23 - s, -25, 1), (-13, -28)], "red", ol=1, sh=1)
        if p.smear: arc_smear(c, 16, -13, 13, 36, 84, -36, a=int(230 * p.smear))
        with c.at(16 + p.hand[0], -10 + p.hand[1], 46 + p.wa):
            c.st([(-4, 0), (3, 0)], 2.6, 2.6, "bark", ol=1, sh=0); m = c.sp([(3, -2.4, 1), (12, -5), (23, -9, 1), (20, -2), (12, 3), (3, 2.4, 1)], "steel", sh=1); c.st([(3, -4), (3, 4)], 2.4, 2.4, "gold", ol=1, sh=0)
        hand(c, 16 + p.hand[0], -10 + p.hand[1], COON, 4)


def crossbow(c, p):
    """Fox with a crossbow."""
    p.shoot()
    s = p.sway
    feet(c, p, "coal", 6)
    with c.at(p.x, p.y, p.lean):
        m = c.sp([(-8, -9), (-17, -8), (-27 - s, -14 - s), (-31 - s, -27 - s * 2, 1), (-20 - s, -22), (-10, -15)], FOX, sh=2); c.dsp(m, [(-25 - s, -17 - s), (-31 - s, -28 - s * 2, 1), (-22 - s, -22)], "#fff1cf")
        c.sp([(-9, -2, 1), (-10, -11), (0, -16), (9, -10), (9, -2, 1)], "moss", sh=2)
        c.sp([(-14, -5, 1), (-11, -14), (0, -17), (11, -14), (14, -5, 1), (5, -8, 1), (0, -4, 1), (-6, -8, 1)], "plum", sh=2)
        with c.at(0, p.head):
            c.pg([(-11, -30), (-13, -46, 1), (-2, -36)], FOX, sh=1); c.pg([(5, -36), (13, -46, 1), (14, -30)], FOX, sh=1); c.pg([(-9, -34), (-11, -42), (-5, -36)], INK, ol=0, sh=0); c.pg([(9, -35), (12, -42), (12, -33)], INK, ol=0, sh=0)
            m = c.sp([(-13, -21), (-13, -31), (-3, -37), (8, -36), (15, -29), (27, -21), (18, -15), (4, -13), (-8, -14)], FOX, sh=2); c.dsp(m, [(2, -14), (10, -21), (27, -21), (16, -14)], "#fff1cf"); c.dot(24, -23, 3, 3, INK)
            c.on(m, [catmull([(-7, -24), (-7, -31), (4, -34), (14, -30), (13, -24), (6, -22)])], INK); vfoe(c, 0, -30, 8, 4, 4, mad=True)
            c.st([(-13, -31), (2, -36), (14, -32)], 2.6, 2.6, "plum", ol=1, sh=0)
        with c.at(13 + p.hand[0], -11 + p.hand[1], p.wa * .4):
            if p.smear > .9: c.on(None, [[(18, -2), (44, -.8), (44, .8), (18, 2)]], "#fff1cf", a=220)
            c.st([(-8, 1), (14, 0)], 4, 4, "wood", sh=1); f = p.pull * 3
            c.st([(8 - f, -13), (13, -7), (14, 0), (13, 7), (8 - f, 13)], 3, 3, "iron", sh=1); c.put(c.raster(c.stroke_poly([(8 - f, -13), (9 - p.pull * 11, 0), (8 - f, 13)], 1.1, 1.1, smooth=False)), "#f1d198")
            if p.k not in (2, 3): c.st([(0, -1), (18, -1)], 1.6, 1.6, "cream", ol=0, sh=0); c.pg([(17, -4), (23, -1), (17, 2)], "steel", ol=1, sh=0)
            hand(c, -3, 3, FOX, 3.8); hand(c, 8, 3, FOX, 3.6)


def barrel(c, p):
    """Tough: a bear wearing a barrel, which soaks up the first blows."""
    p.melee(80, -50, 9, -9)
    s = p.sway
    feet(c, p, BEAR, 8, 6, 4)
    with c.at(p.x, p.y, p.lean * .8):
        c.st([(-13, -24), (-21 + p.off[0], -17), (-20 + p.off[0], -9 + p.off[1])], 8, 7, BEAR, sh=1)
        with c.at(1, p.head):
            for x in (-11, 11): c.el(x, -51, 5, 5, BEAR, sh=1)
            m = c.sp([(-14, -32), (-15, -45), (-5, -53), (8, -53), (17, -45), (17, -32), (1, -27)], BEAR, sh=3)
            c.on(m, [catmull([(-9, -37), (-9, -45), (2, -48), (14, -45), (14, -37), (2, -35)])], INK); vfoe(c, -1, -44, 9, 4, 4)
            c.sp([(1, -36), (6, -40), (14, -39), (17, -35), (12, -30), (3, -31)], BEAR[2], sh=1); c.dot(11, -39, 4, 3, INK)
            c.st([(-14, -47), (1, -51), (16, -47)], 3, 3, "red", ol=1, sh=0)
        b = c.sp([(-14, -4, 1), (-19, -17), (-16, -32, 1), (17, -32, 1), (20, -17), (15, -4, 1)], "wood", sh=4)
        for x in (-9, -2, 5, 12): c.dst(b, [(x, -32), (x * 1.1, -18), (x, -4)], 1.4, 1.4, RAMP["wood"][0])
        for y, w in ((-27, 17.6), (-9, 17.6)): c.st([(-w, y), (0, y + 2), (w + 1, y)], 4, 4, "iron", ol=1, sh=1)
        c.el(1, -17, 6, 5.4, "bone", ol=1, sh=1); c.dot(-2, -19, 2, 2, INK); c.dot(2, -19, 2, 2, INK); c.dot(-1, -15, 4, 1, INK)
        if p.smear: arc_smear(c, 20, -20, 16, 46, 80, -34, a=int(230 * p.smear))
        x, y = 23 + p.hand[0], -15 + p.hand[1]
        c.st([(15, -25), (x, y)], 8, 7, BEAR, sh=1)
        with c.at(x, y, 40 + p.wa):
            m = c.sp([(-6, -2.4), (8, -4), (22, -7), (29, -3), (29, 3), (22, 7), (8, 4), (-6, 2.4)], "bark", sh=2)
            for xx, yy in ((14, -5), (22, -6), (27, 0), (20, 5)): c.el(xx, yy, 2, 2, "steel", ol=1, sh=0)
        c.el(x, y, 5.6, 5.2, BEAR, sh=1)


def looter(c, p):
    """Runner: a rat that ignores everybody and makes for the gate with a sack of gold."""
    if p.k >= 0: p.x, p.lean = [(-3, 6), (5, -9), (9, -11), (6, -4), (3, 0), (0, 0)][p.k]
    s = p.sway
    feet(c, p, RAT, 5.4, 4.4, 2.8)
    with c.at(p.x, p.y, p.lean - 6):
        c.st([(-6, -5), (-16, -3), (-25 - s, -7 - s * 3)], 3, 1.6, "rose", ol=1, sh=0)
        k = c.sp([(-8, -9), (-21, -11), (-25, -23), (-17, -33), (-8, -34, 1), (-5, -38, 1), (-2, -33, 1), (1, -22)], "sand", sh=3); c.st([(-9, -33), (-1, -31)], 2.4, 2.4, "red", ol=1, sh=0)
        c.el(-14, -21, 4.6, 4.6, "gold", ol=1, sh=1); c.dot(-15, -23, 2, 4, RAMP["gold"][0])
        for x, y in ((-10, -36), (-4, -39)): c.el(x, y, 2.6, 2.4, "gold", ol=1, sh=0)
        c.sp([(-7, -2, 1), (-7, -10), (1, -14), (8, -9), (7, -2, 1)], "coal", sh=1)
        with c.at(1, p.head):
            c.el(-3, -29, 6, 6, RAT, sh=1); c.on(None, [c.ell(-3, -29, 3.4)], RAMP["rose"][2])
            m = c.sp([(-7, -14), (-7, -23), (1, -28), (10, -26), (22, -17), (18, -12), (5, -10)], RAT, sh=2); c.dot(20, -18, 3, 3, RAMP["rose"][1])
            c.on(m, [catmull([(-2, -18), (-2, -24), (6, -25), (13, -21), (8, -17)])], INK); vfoe(c, 1, -23, 6, 3, 4); c.dst(None, [(14, -14), (22, -11)], 1, 1, INK); c.dst(None, [(14, -14), (22, -15)], 1, 1, INK)
        hand(c, -5, -28, RAT, 3.4); hand(c, 11 + p.off[0], -9 + p.off[1], RAT, 3.4)


def powderbaron(c, p):
    """Elite: the powder baron, a boar in a fine coat who throws bombs by the handful."""
    p.cast(9)
    s = p.sway
    feet(c, p, "coal", 9, 6.4, 4.4)
    HOG = ("#94585a", "#c98480", "#f0b3a6")
    with c.at(p.x, p.y, p.lean * .7):
        for x, y in ((-24, -8), (-31, -5)): pass
        c.st([(-15, -30), (-25 + p.off[0], -21), (-24 + p.off[0], -10 + p.off[1])], 9, 8, "red", sh=2); hand(c, -24 + p.off[0], -8 + p.off[1], HOG, 5)
        b = c.sp([(-20 - s, -1, 1), (-20, -18), (-14, -34), (4, -38), (18, -32), (22, -17), (21 - s, -1, 1), (10, -4), (0, -1), (-10, -4)], "red", sh=4)
        c.sp([(-8, -34), (3, -37), (13, -33), (16, -16), (12, -4, 1), (1, -2), (-9, -4, 1), (-12, -17)], "cream", ol=1, sh=2); c.dst(None, [(2, -34), (2, -4)], 1.4, 1.4, RAMP["cream"][0])
        for y in (-26, -19, -12): c.dot(0, y, 4, 4, RAMP["gold"][1])
        c.st([(-16, -10), (19, -10)], 4, 4, "bark", ol=1, sh=0)
        for x in (-12, -4, 9, 16): c.el(x, -8, 4, 4, "coal", ol=1, sh=1); c.st([(x, -12), (x + 1, -15)], 1.4, 1, "cream", ol=0, sh=0)
        with c.at(3, -8 + p.head):
            c.sp([(-9, -44), (-19, -49, 1), (-15, -37)], HOG, sh=1)
            m = c.sp([(-14, -28), (-15, -42), (-5, -51), (9, -51), (19, -42), (19, -29), (6, -22), (-7, -23)], HOG, sh=3)
            for x in (0, 13): c.on(m, [c.ell(x, -40, 3.6, 3.6)], INK); c.dot(x - 2, -41, 4, 3, YEL)
            c.dst(m, [(-5, -46), (4, -43)], 2.4, 2.4, INK); c.dst(m, [(10, -43), (19, -46)], 2.4, 2.4, INK)
            c.sp([(1, -33), (5, -37), (15, -37), (20, -33), (16, -28), (5, -28)], HOG[2], sh=1); c.dot(7, -34, 3, 4, INK); c.dot(14, -34, 3, 4, INK)
            c.sp([(-1, -26), (8, -29), (18, -26), (26, -31, 1), (22, -22), (12, -22), (8, -25), (4, -22), (-6, -21), (-10, -29, 1)], "white", ol=1, sh=1)
            for x, k in ((0, 1), (20, 1)): c.pg([(x - 2, -28), (x + 2, -28), (x + 1, -35)], "bone", ol=1, sh=0)
            c.sp([(-20, -46, 1), (-10, -52), (3, -50), (15, -52), (26, -47, 1), (17, -60), (3, -64), (-11, -59)], "coal", sh=3); c.dst(None, [(-19, -47), (-9, -51.6), (3, -49.6), (15, -51.6), (25, -48)], 2, 2, RAMP["gold"][1])
            c.sp([(-9, -56), (-20 - s, -64 - s), (-28 - s, -56, 1), (-18, -54)], "red", sh=1)
        x, y = 26 + p.hand[0], -20 + p.hand[1]
        c.st([(18, -30), (x - 1, y + 4)], 9, 8, "red", sh=2)
        c.el(x + 2, y - 9, 8, 8, "coal", sh=3); c.dot(x - 2, y - 14, 3, 3, RAMP["coal"][2]); c.st([(x + 3, y - 17), (x + 6, y - 22)], 2, 1.6, "cream", ol=1, sh=0); c.on(None, [c.ell(x + 7, y - 24, 3 + p.glow)], RAMP["magma"][1]); c.dot(x + 6, y - 25, 2, 2, "#ffffff")
        hand(c, x, y, HOG, 5.4)


def duelist(c, p):
    """Elite: the vixen blade dancer with two rapiers."""
    p.thrust(11, 17)
    s = p.sway
    feet(c, p, "coal", 8, 5.4, 3.8)
    with c.at(p.x, p.y, p.lean):
        for a, k in ((0, 0), (1, 1)):
            m = c.sp([(-7, -14), (-20, -12 - 10 * a), (-34 - s, -18 - 13 * a - s * 2), (-42 - s, -33 - 12 * a - s * 3, 1), (-27 - s, -29 - 12 * a), (-9, -22)], FOX, sh=2); c.dsp(m, [(-34 - s, -20 - 13 * a - s), (-43 - s, -34 - 12 * a - s * 3, 1), (-29 - s, -28 - 12 * a)], "#fff1cf")
        x2, y2 = -18 + p.off[0], -17 + p.off[1]
        with c.at(x2, y2, 150 + s * 5): sword(c, 23, 3.2, "steel", "gold", "bark")
        c.st([(-9, -25), (x2, y2)], 6, 5, "plum", sh=1); hand(c, x2, y2, FOX, 4.2)
        c.sp([(-14 - s, 0, 1), (-10, -16), (-8, -28), (3, -31), (12, -27), (12, -15), (16 - s, 0, 1), (6, -5), (1, -2, 1), (-5, -5)], "plum", sh=3)
        c.st([(-9, -16), (12, -16)], 4, 4, "red", ol=1, sh=1); c.sp([(-8, -17), (-15 - s, -10), (-19 - s, -3, 1), (-10, -8)], "red", ol=1, sh=1); c.pg([(-4, -29), (8, -29), (2, -19)], "white", ol=1, sh=1)
        with c.at(2, -10 + p.head):
            c.pg([(-12, -32), (-15, -51, 1), (-2, -39)], FOX, sh=2); c.pg([(5, -39), (14, -51, 1), (15, -32)], FOX, sh=2); c.pg([(-10, -37), (-12, -46), (-5, -39)], INK, ol=0, sh=0); c.pg([(9, -38), (13, -46), (13, -36)], INK, ol=0, sh=0)
            m = c.sp([(-14, -23), (-14, -33), (-3, -40), (9, -39), (16, -31), (29, -22), (19, -16), (4, -13), (-8, -14)], FOX, sh=2); c.dsp(m, [(2, -14), (10, -22), (29, -22), (17, -15)], "#fff1cf"); c.dot(26, -24, 3, 3, INK)
            # masquerade mask
            c.on(m, [catmull([(-10, -25), (-12, -34, 1), (3, -34), (18, -33, 1), (15, -25), (8, -23), (3, -27), (-3, -23)])], INK); vfoe(c, -1, -31, 10, 4, 4, "#ffb0d2", mad=True); c.dst(m, [(-11, -34), (3, -35), (17, -33.4)], 1.6, 1.6, RAMP["gold"][1])
            c.sp([(-11, -34), (-18, -42), (-27 - s, -44 - s, 1), (-20, -36)], "red", sh=1); c.el(-11, -34, 3.4, 3.4, "red", ol=1, sh=1)
        x, y = 17 + p.hand[0], -18 + p.hand[1]
        with c.at(x, y, 14 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(16, -5), (52, -.6), (52, .6), (16, 5)]], "#fff1cf", a=int(210 * p.smear))
            sword(c, 27, 3.2, "steel", "gold", "bark")
        c.st([(11, -21), (x, y)], 6, 5, "plum", sh=1); hand(c, x, y, FOX, 4.4)


def raven(c, p):
    """Boss: the Raven Queen, thief of thieves."""
    p.cast(10)
    s = p.sway
    a = p.t * 2 * math.pi
    hov = 2 + 1.6 * math.sin(a)
    with c.at(p.x, p.y - hov, p.lean * .8):
        # great feathered cloak that opens like wings
        op = [0, 8, 14, 12, 5, 0][p.k] if p.k >= 0 else 3 * math.sin(a)
        for sd in (-1, 1):
            for k, (an, L) in enumerate(((-52, 40), (-32, 46), (-12, 48), (8, 46), (26, 40))):
                aa = an + op * (1 + k * .4)
                with c.at(sd * 8, -36, aa if sd > 0 else 180 - aa): c.sp([(2, -6), (L * .6, -7), (L, 0, 1), (L * .6, 6), (2, 6)], CROW if k % 2 else "plum", sh=2)
        c.sp([(-20 - s, 4, 1), (-15, -16), (-12, -36), (2, -42), (16, -36), (18, -16), (23 - s, 4, 1), (14, -2, 1), (8 - s, 6, 1), (1, -2, 1), (-6 - s, 6, 1), (-12, -2, 1)], CROW, sh=4)
        c.pg([(-6, -38), (9, -38), (12, -6), (2, 1), (-9, -6)], "red", ol=1, sh=2); c.dst(None, [(2, -36), (2, -3)], 1.6, 1.6, RAMP["red"][0])
        c.st([(-13, -19), (16, -19)], 5, 5, "gold", ol=1, sh=1)
        for x in (-9, -2, 5, 12): c.el(x, -15, 3, 3, "gold", ol=1, sh=0)
        # stolen necklaces
        c.st([(-11, -37), (-5, -29), (2, -27), (9, -29), (15, -37)], 3, 3, "gold", ol=1, sh=0); c.el(2, -26, 4, 4, "red", ol=1, sh=1)
        for sd in (-1, 1): c.sp([(sd * 7 + 1, -42), (sd * 13 + 1, -52, 1), (sd * 17 + 1, -46), (sd * 24 + 1, -50, 1), (sd * 23 + 1, -40), (sd * 29 + 1, -39, 1), (sd * 20 + 1, -31), (sd * 11 + 1, -33)], CROW, sh=2)
        with c.at(2, -18 + p.head):
            c.sp([(-9, -38), (-19, -42 - s, 1), (-15, -34), (-22, -30 - s, 1), (-13, -26), (-8, -28)], CROW, sh=1)
            m = c.sp([(-13, -24), (-14, -36), (-4, -45), (9, -44), (17, -35), (15, -24), (4, -18), (-6, -19)], CROW, sh=3); c.dsp(m, [(-10, -36), (-3, -42), (1, -41), (-6, -33)], CROW[2])
            # plague beak and golden mask
            c.sp([(9, -36), (20, -36), (33, -30), (42, -20, 1), (30, -23), (17, -23), (9, -25)], "gold", sh=2); c.dst(None, [(17, -28), (34, -26)], 1.6, 1.2, RAMP["gold"][0]); c.dot(20, -33, 3, 2, INK)
            c.on(m, [catmull([(-7, -28), (-6, -36), (3, -39), (13, -35), (12, -28), (3, -26)])], INK); c.dot(-2, -35, 5, 5, "#ff5c6c"); c.dot(7, -35, 4, 5, "#ff5c6c"); c.dot(-2, -35, 2, 1, INK); c.dot(10, -35, 1, 1, INK)
            c.pg([(-14, -39), (-19, -57), (-9, -49), (-5, -64), (2, -50), (9, -64), (13, -49), (22, -56), (17, -39), (2, -44)], "gold", sh=2)
            for x, y in ((-5, -47), (9, -47)): c.dot(x - 1, y, 3, 3, RAMP["red"][1])
            c.el(2, -48, 3, 3, "sky", ol=1, sh=0)
        # fans of daggers
        for sd, (hx, hy) in ((-1, (-26 + p.off[0], -22 + p.off[1])), (1, (27 + p.hand[0], -24 + p.hand[1]))):
            for r in (-26, 0, 26):
                if p.k in (2, 3) and sd > 0: continue
                with c.at(hx, hy, (r if sd > 0 else 180 - r) + 14 * sd): c.pg([(3, -2.6), (13, -2.2), (18, 0), (13, 2.2), (3, 2.6)], "steel", sh=0)
            hand(c, hx, hy, "coal", 5)
    c.aura("#ff8a9c", 1, 170)


looter.shadow = 15; barrel.shadow = 23; powderbaron.shadow = 25; duelist.shadow = 19; raven.shadow = 28
FORMS = {"mon_band_cutthroat": cutthroat, "mon_band_crossbow": crossbow, "mon_band_barrel": barrel, "mon_band_looter": looter, "mon_band_powder": powderbaron, "mon_band_duelist": duelist, "mon_band_raven": raven}
