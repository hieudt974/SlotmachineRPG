"""Campaign 1, Redthorn Glade (after Concept/Campaign01_Redthorn_v01.png): red, bark brown, sage."""
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_bow import _leaf


def briar(c, p):
    """Briar hedgehog: rolls forward teeth first."""
    if p.k >= 0:
        p.x, p.lean, p.sq = [(-4, 10, .1), (6, -14, -.05), (13, -20, -.08), (11, -12, .05), (5, -4, .02), (1, 0, 0)][p.k]
    s = p.sway
    with c.at(p.x, p.y, p.lean, 1 + p.sq, 1 - p.sq, snap=False):
        for x, f in ((-9, p.fl), (9, p.fr)):
            c.el(x + f[0], -2 + f[1], 4.4, 3, "bark", sh=1)
        # snout and jaw
        m = c.sp([(-15, -3), (-16, -10), (4, -17), (17, -13), (20, -6), (15, -1), (0, 0)], "ochre", sh=2)
        c.dst(m, [(-12, -4), (-6, -5)], 1.2, 1.2, RAMP["ochre"][0])
        # bristle coat
        b = c.sp([(20, -14, 1), (15, -13, 1), (13, -9, 1), (9, -14, 1), (4, -10, 1), (1, -15, 1), (-4, -9, 1), (-9, -12, 1), (-12, -5, 1), (-17, -7, 1), (-21 - s, -10, 1), (-19, -15, 1), (-24 - s, -19, 1), (-19, -23, 1), (-20 - s, -30, 1), (-13, -31), (-4, -37), (7, -36), (16, -29), (19, -21)], "brown", sh=3)
        c.on(b, [catmull([(3, -19), (5, -23), (16, -22), (18, -16), (14, -14), (5, -15)])], INK)
        c.dsp(b, [(-12, -27), (-7, -31), (-4, -30), (-10, -25)], RAMP["brown"][2]); c.dsp(b, [(-15, -21), (-12, -23), (-11, -21), (-14, -19)], RAMP["brown"][2])
        for x, y in ((-8, -19), (-14, -14), (0, -26)):
            c.dst(b, [(x, y), (x - 3, y + 3)], 1.6, 1, RAMP["brown"][0])
        # thorns
        for x, y, r, L in ((-13, -29, 128 + s * 3, 12), (0, -36, 96 + s * 3, 14), (12, -32, 62 + s * 3, 12)):
            with c.at(x, y, r):
                t = c.pg([(-2, -5), (L, 0), (-2, 5)], "red", sh=1); c.dst(t, [(1, -2), (L * .5, -.6)], 1.4, 1, RAMP["red"][2])
        vfoe(c, 6, -21, 7, 3, 4, mad=True)
        for x in (8, 15):
            c.pg([(x - 2.6, -11), (x + 2.2, -11), (x, -5)], "cream", ol=1, sh=0)


def goblin(c, p):
    """Leaf-eared goblin with a notched cleaver."""
    p.melee()
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        c.sp([(-9, -15), (-15, -18), (-21 - s, -15 + s, 1), (-20 - s, -8 + s, 1), (-12, -11)], "red", sh=1)
        c.sp([(-9, -2, 1), (-10, -9), (0, -15), (10, -9), (9, -2, 1)], "brown", sh=2)
        c.pg([(-9, -17), (10, -17), (1, -6)], "red", sh=2)
        with c.at(0, p.head):
            c.sp([(8, -30), (15, -36), (18, -41, 1), (24, -40, 1), (20, -30), (12, -23)], "sage", sh=1)                 # near ear
            m = c.sp([(-13, -26), (-24, -28 - s), (-33 - s, -38 - s * 2, 1), (-22, -38 - s), (-10, -32), (6, -33), (13, -28), (13, -20), (5, -15), (-6, -16)], "sage", sh=2)
            c.dsp(m, [(-14, -28), (-22, -33 - s), (-28 - s, -36 - s * 2, 1), (-18, -33)], RAMP["teal"][0])
            c.on(None, [catmull([(-8, -27), (-6, -34), (14, -33), (15, -25), (10, -21), (5, -23), (1, -21), (-5, -23)])], INK)
            vfoe(c, 0, -28, 8, 4, 4)
            h = c.sp([(-14, -29, 1), (-14, -38), (-6, -46), (5, -47), (14, -41), (17, -32, 1), (3, -33)], "red", sh=2)
            c.dst(h, [(-10, -36), (-4, -40), (2, -40)], 1.8, 1.2, RAMP["red"][0]); c.dst(h, [(-9, -32), (-6, -33)], 1.6, 1.2, RAMP["red"][0])
            _leaf(c, -12, -42, 14, 138 + s * 6, "red", .36)
        hand(c, -12 + p.off[0], -8 + p.off[1], "sage", 4)
        if p.smear: arc_smear(c, 16, -13, 12, 32, 84, -36, a=int(230 * p.smear))
        with c.at(16 + p.hand[0], -10 + p.hand[1], 34 + p.wa):
            c.st([(-4, 0), (4, 0)], 3, 3, "wood", ol=2, sh=0)
            m = c.pg([(5, -4), (17, -5.4), (21, 3), (16, 5), (13, 3), (11, 5), (8, 3), (5, 4)], ("#5d5f6b", "#8b8d96", "#fff1cf"), sh=0)
            c.dst(m, [(18.5, -5), (20.4, 4)], 3, 3, "#fff1cf")
        hand(c, 16 + p.hand[0], -10 + p.hand[1], "sage", 4)


def _acorn_cap(c, p, y, k=1.0):
    s = p.sway
    c.st([(-2, y - 13), (-3, y - 19), (-9 - s, y - 23)], 5.6, 6, "brown", sh=2)
    h = c.sp([(-19 * k, y, 1), (-18 * k, y - 8), (-8 * k, y - 14.5), (5 * k, y - 15), (17 * k, y - 9), (20 * k, y, 1), (14 * k, y + 1.5, 1), (10 * k, y - .5, 1), (5 * k, y + 1.5, 1), (0, y - .5, 1), (-5 * k, y + 1.5, 1), (-10 * k, y - .5, 1), (-14 * k, y + 1.5, 1)], "brown", sh=3)
    c.dsp(h, [(-10, y - 9), (-5, y - 13), (0, y - 13), (-6, y - 8)], RAMP["brown"][2])
    for x, yy in ((-14, -4), (-8, -5), (3, -10), (0, -5), (8, -6), (14, -4), (11, -10)):
        c.dsp(h, [(x - 1.6, y + yy - 1.6), (x + 1.4, y + yy - 1), (x + 1, y + yy + 1.6), (x - 1.4, y + yy + 1)], RAMP["bark"][1])


def archer(c, p):
    """Acorn-capped archer in a red hood."""
    p.shoot()
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        for a, L in ((165, 18), (196, 17), (228, 14)):
            _leaf(c, -8, -11, L, a - s * 6, "sage", .38)
        c.sp([(-9, -2, 1), (-9, -10), (0, -15), (9, -10), (9, -2, 1)], "brown", sh=2)
        c.sp([(-14, -4, 1), (-10, -14), (0, -17), (11, -14), (14, -4, 1), (8, -5, 1), (1, -11), (-7, -4, 1)], "red", sh=2)
        with c.at(0, p.head):
            c.sp([(-15, -21), (-14, -32), (-4, -37), (8, -36), (16, -29), (15, -20), (8, -14), (-8, -14)], "red", sh=2)
            c.on(None, [catmull([(-7, -22), (-5, -30), (6, -33), (14, -29), (14, -20), (5, -16)])], INK)
            c.dst(None, [(3, -18), (10, -18)], 2, 2, RAMP["sage"][0])
            vfoe(c, 0, -27, 8, 4, 4)
            c.dst(None, [(-12, -27), (-10, -21)], 1.8, 1, RAMP["red"][0])
            _acorn_cap(c, p, -33, .95)
        with c.at(16 + p.hand[0], -12 + p.hand[1], p.wa * .4):
            if p.smear > .9: c.on(None, [[(10, -2.4), (40, -.8), (40, .8), (10, 2.4)]], "#fff1cf", a=220)
            bow(c, 16, p.pull, "brown", 3.6, tip="red", showarrow=not (p.k in (2, 3)), curve=6)
            hand(c, 1, 0, "sage", 4)
            hand(c, -14 if p.k == 2 else -5 - p.pull * 9, 0, "sage", 3.8)


def sentry(c, p):
    """Acorn-capped spearman behind a log shield."""
    p.thrust()
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        c.sp([(-10, -2, 1), (-11, -11), (0, -16), (10, -10), (9, -2, 1)], "sage", sh=2)
        with c.at(0, p.head):
            c.sp([(-13, -20), (-13, -30), (0, -35), (14, -29), (14, -19), (6, -13), (-7, -13)], "void", sh=0)
            c.sp([(-9, -18), (2, -17), (14, -21), (13, -14), (3, -11), (-9, -12)], "red", ol=1, sh=1)
            vfoe(c, 1, -27, 8, 4, 4)
            _acorn_cap(c, p, -31, 1.0)
        with c.at(16 + p.hand[0], -10 + p.hand[1], 8 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(14, -5), (44, -.6), (44, .6), (14, 5)]], "#fff1cf", a=int(200 * p.smear))
            spear(c, 10, 12, ("#8b8d96", "#fff1cf", "#ffffff"), "wood", 1.1)
            c.st([(8, -2.6), (8, 2.6)], 3, 3, "red", ol=1, sh=0)
        hand(c, 16 + p.hand[0], -10 + p.hand[1], "sage", 4)
        with c.at(-9 + p.off[0], -11 + p.off[1]):
            m = c.el(0, 0, 13, 13, "wood", sh=3)
            q = c.raster([c.ell(0, 0, 10.4)]) & ~c.raster([c.ell(0, 0, 9)]); c.put(q, RAMP["brown"][0])
            c.dst(m, [(4, 12), (4, 6)], 1.4, 1.2, RAMP["brown"][0]); c.dst(m, [(-8, -6), (-6, -9)], 1.8, 1.4, RAMP["wood"][2])
            c.pg([(-5, -6), (0, -2.5), (5, -6), (2.5, 0), (5, 6), (0, 2.5), (-5, 6), (-2.5, 0)], "red", ol=1, sh=1)


def shroom(c, p):
    """Elite: Toadstool Mystic, a mushroom mage that heals and slams spores."""
    p.cast(7)
    s = p.sway
    feet(c, p, "bark", 6)
    with c.at(p.x, p.y, p.lean):
        for a, L in ((200, 25), (222, 26)):
            _leaf(c, -4, -16, L, a - s * 6, "teal", .4)
        c.sp([(-11, -2, 1), (-11, -13), (0, -18), (11, -13), (11, -2, 1)], "teal", sh=3)
        c.pg([(-4, -2), (1, -12), (7, -2)], "brown", ol=1, sh=1)
        c.sp([(-15, -10), (-9, -20), (2, -17), (13, -21), (17, -11, 1), (8, -12), (2, -7, 1), (-5, -12)], "teal", sh=2)
        c.sp([(2, -18), (5.6, -13), (2, -8, 1), (-1.6, -13)], "gold", ol=1, sh=1)
        with c.at(0, p.head):
            c.sp([(-13, -20), (-13, -32), (0, -38), (14, -32), (14, -21), (6, -15), (-6, -15)], "void", sh=0)
            vfoe(c, 0, -27, 9, 4, 5)
            g = c.sp([(-27, -34), (-14, -40), (2, -41), (18, -38), (28, -30), (20, -29), (8, -33), (-6, -33), (-20, -30)], "cream", sh=2)
            for x in (-20, -13, -6, 1, 8, 15, 21):
                c.dst(g, [(x, -40), (x * 1.06, -29)], 1.4, 1.4, RAMP["cream"][0])
            h = c.sp([(-29, -36), (-26, -46), (-16, -53), (-10, -64 - s * .5), (-1 + s, -69), (8, -64), (12, -53), (25, -45), (31, -32, 1), (18, -38), (0, -40), (-18, -37)], "red", sh=3)
            c.dst(h, [(-8, -60), (-12, -52), (-20, -46)], 2, 1.2, RAMP["red"][2])
            for x, y, r in ((-1, -57, 5.4), (-15, -45, 4.4), (12, -46, 6), (24, -38, 3)):
                c.del_(h, x, y, r, r * .9, "#fff1cf"); c.del_(h, x + r * .5, y + r * .6, r * .35, r * .25, RAMP["cream"][1])
        hand(c, -14 + p.off[0], -10 + p.off[1], "sage", 4)
        x, y = 19 + p.hand[0], -13 + p.hand[1]
        with c.at(x, y, 82 + p.wa):
            c.st([(-12, 1), (0, 0), (10, 2), (18, -1), (26, 1)], 4.4, 3.4, "brown", sh=1)
            _leaf(c, 14, 1, 10, -50, "sage", .4, 1)
            if p.glow > .3: c.on(None, [c.ell(31, 0, 6 + 4 * min(1.6, p.glow))], "#ffe48a", a=80)
            c.sp([(25, -4), (33, -7, 1), (31, -2), (38, 0, 1), (31, 2), (33, 7, 1), (25, 4)], "gold", ol=2, sh=1)
        hand(c, x, y, "sage", 4)


def boarking(c, p):
    """Boss: the Boar King with his log hammer."""
    p.melee(100, -62, 12, -12)
    s = p.sway
    for x, f in ((-13, p.fl), (12, p.fr)):
        c.el(x + f[0] + p.x * .4, -3 + f[1], 7.4, 5, "bark", sh=2)
    with c.at(p.x, p.y, p.lean * .7):
        # cloak
        c.sp([(4, -34), (-14, -38), (-28 - s, -26), (-37 - s * 2, -5, 1), (-28 - s, -9), (-24 - s, -2, 1), (-10, -10)], "red", sh=3)
        c.dst(None, [(-18, -30), (-28 - s, -10)], 2, 1.4, RAMP["red"][0])
        b = c.sp([(-17, -3), (-21, -18), (-14, -32), (4, -35), (19, -28), (21, -14), (16, -2)], "brown", sh=4)
        c.dsp(b, [(-6, -4), (-4, -18), (6, -20), (14, -14), (12, -3)], RAMP["wood"][1])
        # off arm
        c.el(-17 + p.off[0], -14 + p.off[1], 8, 7.4, "brown", sh=2); c.el(-20 + p.off[0], -8 + p.off[1], 5.6, 5.2, "brown", sh=2)
        with c.at(6, p.head - 1):
            # mane
            mn = c.sp([(8, -62, 1), (-2, -72 - s, 1), (-6, -66, 1), (-17 - s, -73, 1), (-17, -64, 1), (-29 - s, -66, 1), (-26, -57, 1), (-37 - s * 1.5, -53, 1), (-29, -47, 1), (-37 - s * 1.5, -38, 1), (-26, -38, 1), (-29 - s, -28, 1), (-16, -30), (-8, -46)], "red", sh=3)
            c.dst(mn, [(-8, -62), (-20, -56), (-26, -46)], 2.4, 1.4, RAMP["red"][2])
            c.sp([(-11, -54), (-18, -62, 1), (-17, -48, 1)], "brown", sh=1)
            m = c.sp([(-17, -34), (-17, -48), (-6, -59), (8, -59), (18, -50), (22, -38), (19, -26), (4, -21), (-10, -24)], "brown", sh=4)
            c.dsp(m, [(-6, -57), (6, -59), (16, -52), (6, -53)], RAMP["bark"][1])
            c.pg([(3, -57), (10, -68, 1), (12, -56)], "brown", sh=1)
            # angry eyes
            for x in (2, 14):
                c.on(m, [catmull([(x - 3.4, -44), (x, -47), (x + 4, -45), (x + 3, -40), (x - 2, -40)])], INK)
            c.dot(1, -45, 4, 4, YEL); c.dot(14, -45, 4, 4, YEL); c.dot(1, -45, 2, 1, INK); c.dot(16, -45, 2, 1, INK)
            c.dst(m, [(-4, -51), (6, -47)], 3, 3, RAMP["bark"][0]); c.dst(m, [(11, -47), (20, -51)], 3, 3, RAMP["bark"][0])
            # snout and tusks
            c.sp([(1, -29), (-7, -30), (-9, -40), (-4, -49, 1), (-2, -40), (3, -35)], "cream", sh=2)
            c.sp([(20, -29), (28, -31), (31, -40), (27, -49, 1), (25, -40), (19, -35)], "cream", sh=2)
            c.sp([(1, -31), (4, -39), (12, -41), (20, -38), (22, -31), (17, -26), (6, -26)], "wood", sh=2)
            c.dot(8, -35, 3, 5, INK); c.dot(15, -35, 3, 5, INK)
            # crown
            c.pg([(-11, -57), (-14, -70), (-7, -64), (-2, -74), (3, -65), (10, -70), (8, -58)], "gold", sh=2)
            c.el(-2, -61, 2.2, 2.2, "red", ol=1, sh=0)
        c.sp([(-15, -25), (0, -21), (19, -26), (18, -19), (2, -15), (-14, -18)], "red", sh=1); c.el(0, -19, 3.2, 3.2, "gold", ol=1, sh=1); c.el(7, -19, 3.2, 3.2, "gold", ol=1, sh=1)
        if p.smear:
            arc_smear(c, 24, -20, 20, 58, 92, -34, "#fff1cf", a=int(235 * p.smear))
        hx, hy = 26 + p.hand[0], -17 + p.hand[1]
        c.el(hx - 8, hy + 1, 7.4, 6.8, "brown", sh=2)
        with c.at(hx, hy, 24 + p.wa * (1.25 if p.wa > 0 else .8)):
            c.st([(-9, 0), (24, 0)], 4.6, 4.6, "bark", sh=1)
            with c.at(27, 0, 0):
                m = c.pg([(-9, -17), (9, -17), (10, 17), (-10, 17)], "wood", sh=3)
                c.dst(m, [(-11, -7), (11, -7)], 4, 4, RAMP["brown"][0]); c.dst(m, [(-11, 7), (11, 7)], 4, 4, RAMP["brown"][0])
                c.dst(m, [(-4, -4), (-4, 4)], 1.4, 1.4, RAMP["brown"][1]); c.dst(m, [(3, -14), (3, -10)], 1.4, 1.4, RAMP["brown"][1])
                c.el(0, -17, 10, 4, "cream", ol=1, sh=1); c.el(0, -17, 5, 1.8, "wood", ol=0, sh=0)
        c.el(hx, hy, 5.8, 5.4, "brown", sh=2)


briar.shadow = 18; boarking.shadow = 30; shroom.shadow = 18
FORMS = {"mon_thorn_briar": briar, "mon_thorn_goblin": goblin, "mon_thorn_archer": archer, "mon_thorn_sentry": sentry, "mon_thorn_shroom": shroom, "mon_thorn_boar": boarking}
