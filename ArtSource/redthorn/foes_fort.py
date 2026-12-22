"""Campaign 7, Giant's Fortress: ogres and gnomes in frost-blue iron, led by a king as tall as his gate."""
import math
from forge import INK, RAMP, ramp, catmull
from rig import *
from heroes_mage import _spark

OGRE = ("#47687a", "#6f97a8", "#a8cdd4")
GNOME = ("#a85f52", "#d98a72", "#ffc0a0")
FROST = ("#3f6db0", "#79b8ee", "#dff6ff")
FURW = ("#a9a6b8", "#e2dfe8", "#ffffff")


def horned(c, y, w=1.0, col="iron"):
    for sd in (-1, 1): c.st([(1 + sd * 11 * w, y - 4), (1 + sd * 19 * w, y - 7), (1 + sd * 22 * w, y - 17)], 6 * w, 2, "bone", sh=1)
    h = c.sp([(-14 * w, y, 1), (-13 * w, y - 10), (1, y - 16 * w), (15 * w, y - 10), (16 * w, y, 1), (1, y - 3)], col, sh=2); c.dst(h, [(-8 * w, y - 7), (-3, y - 12 * w)], 2, 1.4, ramp(col)[2])
    c.st([(-14 * w, y), (1, y - 3), (16 * w, y)], 3.4, 3.4, "gold", ol=1, sh=0)


def ogre_face(c, y=0, eye=YEL):
    m = c.sp([(-13, -18 + y), (-14, -30 + y), (-4, -36 + y), (8, -36 + y), (16, -30 + y), (17, -18 + y), (8, -12 + y), (-5, -12 + y)], OGRE, sh=2)
    c.on(m, [catmull([(-7, -24 + y), (-7, -31 + y), (3, -33 + y), (14, -31 + y), (13, -24 + y), (3, -22 + y)])], INK); vfoe(c, 0, -30 + y, 8, 4, 4, eye)
    c.dst(m, [(0, -17 + y), (13, -17 + y)], 1.6, 1.6, INK)
    for x in (2, 11): c.pg([(x - 2, -16 + y), (x + 2, -16 + y), (x, -22 + y)], "bone", ol=1, sh=0)
    return m


def guard(c, p):
    """Gate guard: tower shield and spear."""
    p.thrust(7, 13)
    feet(c, p, "coal", 6.4, 5, 3.6)
    with c.at(p.x, p.y, p.lean):
        c.sp([(-11, -2, 1), (-12, -13), (0, -18), (11, -12), (10, -2, 1)], "iron", sh=2); c.pg([(-4, -15), (6, -15), (7, -3), (-5, -3)], "navy", ol=1, sh=1)
        with c.at(0, p.head - 1): ogre_face(c); horned(c, -30)
        with c.at(17 + p.hand[0], -12 + p.hand[1], 6 if p.k < 0 else 0):
            if p.smear > .3: c.on(None, [[(14, -5), (46, -.6), (46, .6), (14, 5)]], "#dff6ff", a=int(200 * p.smear))
            spear(c, 12, 14, FROST, "bark", 1.15)
        hand(c, 17 + p.hand[0], -12 + p.hand[1], OGRE, 4.2)
        with c.at(-9 + p.off[0], -13 + p.off[1]):
            m = c.pg([(-10, -16), (0, -19), (10, -16), (10, 11), (0, 15), (-10, 11)], "iron", sh=2); q = c.dpg(m, [(-7, -13), (0, -15), (7, -13), (7, 9), (0, 12), (-7, 9)], "navy")
            c.dst(m, [(0, -14), (0, 11)], 2.4, 2.4, FROST[1]); c.dst(m, [(-7, -2), (7, -2)], 2.4, 2.4, FROST[1]); c.el(0, -2, 3, 3, "gold", ol=1, sh=0)


def thrower(c, p):
    """Rock thrower: hurls boulders across half the field."""
    if p.k >= 0: p.x, p.lean, p.sway = [(-5, 10, -.5), (2, -4, .4), (6, -12, 1), (5, -8, .6), (2, -2, .2), (0, 0, 0)][p.k]
    s = p.sway
    feet(c, p, "coal", 8, 6, 4)
    up = [(-6, -40), (4, -44), (18, -26), (16, -16), (8, -14), (0, -12)][p.k] if p.k >= 0 else None
    with c.at(p.x, p.y, p.lean):
        b = c.sp([(-16, -3, 1), (-18, -18), (-10, -29), (6, -30), (17, -20), (15, -3, 1)], OGRE, sh=3); c.dsp(b, [(-6, -4), (-6, -16), (4, -21), (13, -14), (11, -4)], OGRE[2])
        c.sp([(-17, -11), (16, -11), (16, -2, 1), (8, -5, 1), (2, 0, 1), (-6, -5, 1), (-16, -1, 1)], "brown", ol=2, sh=2)
        c.sp([(-19, -22), (-13, -31), (2, -31), (17, -29), (20, -21), (11, -21, 1), (4, -26, 1), (-4, -20, 1), (-11, -25, 1)], FURW, sh=1)
        with c.at(2, -8 + p.head): ogre_face(c); c.sp([(-13, -29), (-10, -38), (2, -42), (14, -37), (16, -30), (8, -33, 1), (2, -30, 1), (-6, -34, 1)], "bark", sh=1)
        # both hands under the boulder
        hx, hy = up if up else (18, -22 + p.hand[1])
        if p.k not in (2, 3, 4):
            c.st([(-13, -24), (hx - 9, hy + 4)], 8, 7, OGRE, sh=1)
            m = c.sp([(hx - 11, hy - 4), (hx - 8, hy - 14), (hx + 2, hy - 18), (hx + 12, hy - 12), (hx + 13, hy - 2), (hx + 4, hy + 4), (hx - 6, hy + 3)], "iron", sh=3); c.dsp(m, [(hx - 7, hy - 9), (hx - 2, hy - 14), (hx + 2, hy - 13), (hx - 4, hy - 7)], RAMP["iron"][2]); c.dst(m, [(hx + 4, hy - 12), (hx + 6, hy - 5), (hx + 2, hy - 1)], 1.4, 1.2, RAMP["iron"][0])
            c.st([(14, -24), (hx + 8, hy + 5)], 8, 7, OGRE, sh=1); c.el(hx + 8, hy + 3, 5, 4.6, OGRE, sh=1)
        else:
            c.st([(-13, -24), (-20, -12)], 8, 7, OGRE, sh=1); c.st([(14, -24), (hx + 6, hy + 4)], 8, 7, OGRE, sh=1); c.el(hx + 6, hy + 4, 5.4, 5, OGRE, sh=1)


def hammerer(c, p):
    """Tough: hammer ogre."""
    p.melee(95, -60, 10, -11)
    s = p.sway
    feet(c, p, "coal", 9, 6.6, 4.4)
    with c.at(p.x, p.y, p.lean * .8):
        c.st([(-15, -28), (-25 + p.off[0], -20), (-23 + p.off[0], -11 + p.off[1])], 9, 8, OGRE, sh=2)
        b = c.sp([(-17, -3, 1), (-20, -20), (-12, -34), (6, -36), (20, -27), (19, -12), (16, -3, 1), (0, -1)], "iron", sh=4); c.pg([(-8, -30), (10, -31), (12, -8), (2, -3), (-9, -8)], OGRE, ol=1, sh=2); c.st([(-18, -11), (18, -11)], 5, 5, "brown", ol=1, sh=1); c.el(1, -11, 4, 4, FROST, ol=1, sh=1)
        for x in (-16, 18): c.el(x, -32, 7.4, 6, "iron", sh=2); c.pg([(x - 3, -36), (x, -45), (x + 3, -36)], "steel", ol=1, sh=0)
        with c.at(3, -13 + p.head, 0, 1.08, snap=False): ogre_face(c); horned(c, -30, 1.05, "navy")
        if p.smear: arc_smear(c, 22, -22, 20, 58, 90, -36, "#dff6ff", a=int(235 * p.smear))
        x, y = 24 + p.hand[0], -17 + p.hand[1]
        c.st([(17, -29), (x, y)], 9, 8, OGRE, sh=2)
        with c.at(x, y, 40 + p.wa):
            c.st([(-10, 0), (24, 0)], 4, 4, "bark", sh=1); m = c.pg([(19, -14), (34, -14), (34, 14), (19, 14)], "steel", sh=3); c.dst(m, [(19, -8), (34, -8)], 2.4, 2.4, RAMP["iron"][0]); c.dst(m, [(19, 8), (34, 8)], 2.4, 2.4, RAMP["iron"][0]); c.el(26.5, 0, 4, 4, FROST, ol=1, sh=1)
        c.el(x, y, 6, 5.6, OGRE, sh=1)


def sapper(c, p):
    """Bomber: a gnome with a lit keg on his back."""
    if p.k >= 0: p.x, p.lean = [(-3, 6), (5, -10), (9, -12), (6, -4), (3, 0), (0, 0)][p.k]
    s = p.sway
    feet(c, p, "bark", 5, 4.2, 2.8)
    with c.at(p.x, p.y, p.lean - 4):
        with c.at(-12, -16, 14):
            m = c.sp([(-9, -9, 1), (-11, 0), (-9, 9, 1), (9, 9, 1), (11, 0), (9, -9, 1)], "red", sh=2); c.st([(-10, -5), (10, -5)], 2.4, 2.4, "iron", ol=1, sh=0); c.st([(-10, 5), (10, 5)], 2.4, 2.4, "iron", ol=1, sh=0); c.on(m, [c.ell(0, 0, 3)], INK)
            c.st([(0, -10), (3, -16)], 2, 1.6, "cream", ol=1, sh=0); f = 3 + 1.4 * abs(math.sin(p.t * 9.4)); c.on(None, [c.ell(3, -18, f)], RAMP["magma"][1]); c.on(None, [c.ell(3, -18, f * .5)], "#ffffff")
        c.sp([(-7, -2, 1), (-7, -10), (1, -14), (8, -9), (7, -2, 1)], "blue", sh=1)
        with c.at(1, p.head):
            m = c.sp([(-8, -14), (-9, -23), (0, -28), (9, -26), (13, -18), (8, -11), (-2, -11)], GNOME, sh=2); c.on(m, [catmull([(-3, -18), (-3, -24), (4, -26), (11, -22), (9, -17)])], INK); vfoe(c, 0, -23, 6, 3, 4); c.el(13, -17, 3.4, 3, GNOME, ol=1, sh=1)
            c.sp([(-6, -15), (2, -14), (11, -15), (9, -8), (3 - s, -3, 1), (-3, -8)], FURW, ol=1, sh=1)
            c.sp([(-10, -23, 1), (-7, -33), (-9 - s * 2, -45 - s, 1), (3, -36), (12, -23, 1), (1, -27)], "navy", sh=2); c.dst(None, [(-9, -24), (1, -27.6), (11, -24)], 2.4, 2.4, FURW[1])
        hand(c, -8 + p.off[0], -8 + p.off[1], GNOME, 3.2); hand(c, 11 - p.off[0], -8, GNOME, 3.2)


def shaman(c, p):
    """Elite: the rune shaman, who mends and shields the others."""
    p.cast(9)
    s = p.sway
    feet(c, p, "coal", 8, 6, 4)
    with c.at(p.x, p.y, p.lean):
        c.st([(-14, -28), (-23 + p.off[0], -21 + p.off[1])], 8, 7, OGRE, sh=1); c.el(-24 + p.off[0], -20 + p.off[1], 5, 4.6, OGRE, sh=1)
        g = min(1.6, p.glow)
        with c.at(-24 + p.off[0], -32 + p.off[1] - 2 * s): c.on(None, [c.ell(0, 0, 7 + 2 * g)], FROST[2], a=90); c.pg([(0, -7), (5, 0), (0, 7), (-5, 0)], FROST, ol=1, sh=1); c.dot(-1, -3, 2, 2, "#ffffff")
        c.sp([(-20 - s, -1, 1), (-16, -20), (-10, -32), (8, -33), (17, -21), (21 - s, -1, 1), (12, -5, 1), (6, 0, 1), (0, -4, 1), (-6, 0, 1), (-12, -5, 1)], "navy", sh=4)
        for x, y in ((-10, -14), (0, -10), (10, -15)): c.pg([(x, y - 4), (x + 3, y), (x, y + 4), (x - 3, y)], FROST, ol=1, sh=0)
        c.sp([(-20, -24), (-12, -34), (2, -34), (17, -32), (22, -23), (12, -24, 1), (5, -18, 1), (-3, -24, 1), (-11, -18, 1)], FURW, sh=2)
        with c.at(2, -11 + p.head):
            ogre_face(c, eye="#79b8ee")
            c.dst(None, [(4, -36), (4, -33)], 2, 2, FROST[1])
            c.sp([(-6, -15), (2, -13), (13, -15), (12, -5), (5 - s, 3, 1), (-3, -5)], FURW, ol=1, sh=1)
            for sd in (-1, 1):
                c.st([(2 + sd * 9, -37), (2 + sd * 15, -47), (2 + sd * 13, -58)], 4.6, 2.4, "bone", sh=1); c.st([(2 + sd * 15, -47), (2 + sd * 23, -52)], 3.4, 2, "bone", ol=1, sh=0)
            c.sp([(-13, -30), (-12, -38), (2, -43), (16, -38), (17, -31), (2, -35)], FURW, sh=1); c.el(2, -38, 3.6, 3.6, FROST, ol=1, sh=1)
        x, y = 23 + p.hand[0], -20 + p.hand[1]
        c.st([(15, -28), (x, y)], 8, 7, OGRE, sh=1)
        with c.at(x, y, 86 + p.wa):
            staff(c, 42, 22, "bark", 3.6)
            m = c.sp([(20, -10), (30, -13), (41, -8), (43, 4), (34, 11), (22, 9)], "iron", sh=2); c.dst(m, [(26, -4), (32, 5), (37, -5)], 2.4, 2.4, FROST[2] if p.glow > .5 else FROST[1])
            if p.glow > .9: _spark(c, 32, 0, 18, "#dff6ff", 210)
        c.el(x, y, 5.4, 5, OGRE, sh=1)
    c.aura("#79b8ee", 1, 130)


def giantking(c, p):
    """Boss: King Gorrum the Giant."""
    p.melee(75, -44, 11, -12)
    s = p.sway
    for x, f in ((-17, p.fl), (17, p.fr)):
        c.st([(x * .8 + p.x * .5, -20 + p.y), (x + f[0] + p.x * .4, -7 + f[1])], 15, 13, OGRE, sh=3); c.sp([(x - 12 + f[0] + p.x * .4, 1 + f[1], 1), (x - 10 + f[0] + p.x * .4, -9 + f[1]), (x + 9 + f[0] + p.x * .4, -10 + f[1]), (x + 15 + f[0] + p.x * .4, 1 + f[1], 1)], "iron", sh=2)
    with c.at(p.x, p.y, p.lean * .5):
        # royal cloak
        c.sp([(8, -62), (-22, -64), (-40 - s, -36), (-46 - s * 2, -2, 1), (-34 - s, -7), (-26 - s, 0, 1), (-10, -14)], "red", sh=4); c.dst(None, [(-24, -56), (-38 - s, -14)], 2.4, 1.6, RAMP["red"][0]); c.dst(None, [(-46 - s * 2, -4), (-34 - s, -9), (-26 - s, -2)], 4, 4, FURW[1])
        ax, ay = -39 + p.off[0], -22 + p.off[1]
        c.st([(-24, -56), (-38, -42), (ax, ay)], 15, 13, OGRE, sh=3); c.st([(ax + 1, ay - 10), (ax, ay - 3)], 16, 16, "iron", sh=2); c.el(ax, ay + 5, 10, 9, OGRE, sh=2)
        b = c.sp([(-25, -14), (-32, -38), (-25, -58), (0, -65), (26, -58), (34, -38), (27, -13), (1, -7)], OGRE, sh=6); c.dsp(b, [(-15, -12), (-17, -31), (2, -40), (21, -30), (19, -11), (2, -8)], OGRE[2]); c.dst(b, [(0, -36), (1, -26)], 2, 1.4, OGRE[1])
        c.sp([(-28, -23), (0, -19), (30, -24), (29, -8, 1), (18, -11), (10, -3, 1), (1, -9), (-9, -3, 1), (-17, -11), (-27, -7, 1)], "navy", sh=2); c.st([(-29, -23), (0, -19), (31, -24)], 7, 7, "gold", ol=2, sh=2); c.el(1, -20, 7, 6.4, "gold", sh=2); c.el(1, -20, 3.4, 3.4, FROST, ol=1, sh=1)
        c.sp([(-34, -48), (-29, -61), (-10, -65), (4, -58), (16, -66), (32, -62), (38, -49), (28, -46, 1), (21, -53, 1), (13, -45, 1), (4, -52, 1), (-6, -44, 1), (-14, -52, 1), (-23, -44, 1)], FURW, sh=3)
        with c.at(5, -40 + p.head, 0, 1.3, snap=False):
            m = c.sp([(-14, -18), (-15, -31), (-5, -38), (9, -38), (17, -31), (19, -18), (9, -11), (-6, -11)], OGRE, sh=3); c.dsp(m, [(-11, -30), (-4, -35.4), (0, -35), (-7, -27)], OGRE[2])
            for x in (0, 11): c.on(m, [c.ell(x, -26, 3.8, 3.4)], INK); c.dot(x - 2, -27, 4, 4, YEL)
            c.dst(m, [(-6, -32), (4, -29)], 3, 3, "#ded8ea"); c.dst(m, [(8, -29), (18, -32)], 3, 3, "#ded8ea")
            c.el(7, -22, 4.4, 3.6, OGRE, ol=1, sh=1)
            br = c.sp([(-13, -20), (-4, -18), (6, -19), (16, -18), (20, -22), (20, -10), (13, -1), (5 - s, 6, 1), (-3, -2), (-11, -9)], FURW, sh=3); c.dst(br, [(1, -14), (3 - s, 0)], 1.4, 1, FURW[0]); c.dst(br, [(10, -14), (8 - s, -2)], 1.4, 1, FURW[0]); c.dst(br, [(2, -16), (11, -16)], 1.8, 1.8, INK)
            for x in (1, 12): c.pg([(x - 2, -15), (x + 2, -15), (x, -22)], "bone", ol=1, sh=0)
            c.pg([(-15, -32), (-18, -49), (-9, -42), (-4, -54), (2, -43), (9, -54), (13, -42), (22, -48), (18, -32), (2, -37)], "gold", sh=3); c.el(2, -40, 2.8, 2.8, FROST, ol=1, sh=1); c.dot(-10, -39, 3, 3, RAMP["red"][1]); c.dot(12, -39, 3, 3, RAMP["red"][1])
        if p.smear: arc_smear(c, 30, -34, 30, 78, 76, -30, "#dff6ff", a=int(235 * p.smear))
        x, y = 42 + p.hand[0], -26 + p.hand[1]
        with c.at(x, y, 26 + p.wa * .9):                                              # club: a pillar of the fortress
            c.st([(-14, 0), (8, 0)], 7, 8, "bark", sh=1)
            m = c.pg([(6, -9), (36, -12), (36, 12), (6, 9)], FURW, sh=4); c.pg([(34, -15), (43, -15), (43, 15), (34, 15)], FURW, sh=3); c.pg([(4, -11), (10, -11), (10, 11), (4, 11)], "gold", ol=1, sh=1)
            for yy in (-5, 1, 6): c.dst(m, [(12, yy), (32, yy * 1.2)], 1.6, 1.6, FURW[0])
        c.st([(26, -55), (40 + p.hand[0] * .6, -42 + p.hand[1] * .6), (x, y)], 15, 13, OGRE, sh=3); c.st([(x - 2, y - 8), (x - 1, y - 3)], 16, 16, "iron", sh=2); c.el(x, y + 2, 9.4, 8.6, OGRE, sh=2)
    c.aura("#79b8ee", 1, 150)


thrower.shadow = 21; hammerer.shadow = 24; sapper.shadow = 14; shaman.shadow = 22; giantking.shadow = 42
FORMS = {"mon_fort_guard": guard, "mon_fort_thrower": thrower, "mon_fort_hammer": hammerer, "mon_fort_sapper": sapper, "mon_fort_shaman": shaman, "mon_fort_king": giantking}
