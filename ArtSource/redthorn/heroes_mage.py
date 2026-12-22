"""Pip, the Mage: Apprentice -> Wizard -> Archmage -> Astral Sage."""
import math
from forge import INK, RAMP, ramp
from rig import *


def _star(c, x, y, r, col, ol=1, r2=.42, n=5, rot=90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        q = r if i % 2 == 0 else r * r2
        pts.append((x + q * math.cos(a), y - q * math.sin(a)))
    return c.pg(pts, col, ol=ol, sh=0)


def _spark(c, x, y, r, col="#ffffff", a=255):
    """Four pointed twinkle without outline."""
    c.on(None, [[(x - r, y), (x, y - .9), (x + r, y), (x, y + .9)], [(x, y - r), (x + .9, y), (x, y + r), (x - .9, y)]], col, a=a)


def _hat(c, col, band, p, tip, bw=20, top=-37, brim=None, star=None, wide=1.0):
    """Pointy hat: crooked cone with a floppy brim."""
    tx, ty = tip
    s = p.sway
    h = c.sp([(-12 * wide, top + 3, 1), (-9 * wide, top - 11), (-7, top - 19), (tx - s * 1.5, ty + s, 1), (3, top - 21), (10 * wide, top - 9), (14 * wide, top + 3, 1)], col, sh=3)
    c.dst(h, [(-8 * wide, top - 2), (-5 * wide, top - 12), (-3, top - 17)], 1.8, 1, ramp(col)[2])
    c.dst(h, [(5, top - 14), (0, top - 17)], 1.4, 1, ramp(col)[0])
    b = c.sp([(-bw, top + 3), (-bw * .5, top - .5), (1, top - 1.4), (bw * .6, top - .2), (bw + 3, top + 5), (bw * .5, top + 6), (0, top + 6.6), (-bw * .6, top + 6.6)], brim or col, sh=2)
    c.st([(-11 * wide, top - 1.6), (1, top - 2.6), (13 * wide, top - 1.2)], 4, 4, band, ol=1, sh=0)
    if star:
        _star(c, 2, top - 11, 4.4, star, 1)
    return h


def _face(c, y=0, beard=None, p=None, glint="#ffffff", eye=INK):
    c.sp([(-10, -19 + y), (-11, -29 + y), (-3, -36 + y), (8, -36 + y), (14, -29 + y), (13, -19 + y), (5, -14 + y), (-4, -14 + y)], "skin", sh=1)
    eyes(c, 2, -28 + y, 8, 3, 5, col=eye, glint=glint)
    c.dot(-1, -21 + y, 3, 1, "#f79a94"); c.dot(12, -21 + y, 2, 1, "#f79a94")


def _orb(c, x, y, r, col, g):
    if g > .2:
        c.on(None, [c.ell(x, y, r + 2 + 2.6 * min(1.6, g))], ramp(col)[2], a=int(70 + 50 * min(1.6, g)))
    m = c.el(x, y, r, r, col, ol=1, sh=1)
    c.dot(x - r * .5, y - r * .6, 2, 2, "#ffffff")
    if g > .9:
        _spark(c, x, y, r + 5 + 3 * (g - .9), "#ffffff", 230)


def _cast_ring(c, p, x, y, col):
    if p.smear > .4:
        r = 9 + 5 * p.smear
        c.on(None, [], col)
        m = c.raster([c.ell(x, y, r)]) & ~c.raster([c.ell(x, y, r - 2)])
        c.put(m, col, 200)


def apprentice(c, p):
    p.cast(6)
    feet(c, p, "bark")
    with c.at(p.x, p.y, p.lean):
        hand(c, -13 + p.off[0], -10 + p.off[1])
        c.sp([(-11, -2, 1), (-9, -13), (-5, -17), (6, -17), (9, -12), (12, -2, 1), (0, -.5)], "blue", sh=2)
        c.dst(None, [(-9, -7), (9, -7)], 2.2, 2.2, RAMP["cream"][1])
        with c.at(0, p.head):
            c.sp([(-9, -34), (-14, -28), (-15, -19), (-10, -16, 1), (-7, -24)], "wood", sh=1)
            _face(c, 0)
            c.dot(5, -19, 4, 1, RAMP["clay"][1])
            c.sp([(-10, -26, 1), (-11, -34), (8, -36), (14, -30, 1), (8, -31), (3, -29, 1), (-3, -31), (-7, -26, 1)], "wood", ol=1, sh=0)
            _hat(c, "blue", "cream", p, (-17, -55), 19, -37)
            c.pg([(4, -48), (9, -47), (8.6, -42), (3.6, -43)], "red", ol=1, sh=0)      # patch
        x, y = 17 + p.hand[0], -12 + p.hand[1]
        with c.at(x, y, 62 + p.wa):
            c.st([(-6, 0), (6, .8), (13, -.6)], 3, 2.2, "wood", sh=1)
            _orb(c, 16, 0, 2.8, "sky", p.glow)
            _cast_ring(c, p, 16, 0, RAMP["sky"][2])
        hand(c, x, y)


def wizard(c, p):
    p.cast()
    feet(c, p, "navy", 6)
    with c.at(p.x, p.y, p.lean):
        hand(c, -15 + p.off[0], -11 + p.off[1])
        m = c.sp([(-13, -1, 1), (-10, -14), (-6, -19), (7, -19), (11, -13), (14, -1, 1), (0, .5)], "blue", sh=3)
        c.dst(m, [(-14, -2.4), (15, -2.4)], 2.4, 2.4, RAMP["gold"][1]); c.pg([(-2, -18), (5, -18), (6, 0), (-3, 0)], "navy", ol=1, sh=1)
        c.dst(None, [(-10, -8.5), (11, -8.5)], 2.8, 2.8, RAMP["gold"][1])
        with c.at(0, p.head):
            c.sp([(-9, -34), (-15, -28), (-17, -17), (-11, -13, 1), (-7, -22)], "wood", sh=1)
            _face(c, -1)
            # goatee
            c.sp([(-3, -19), (5, -20), (12, -19), (10, -12), (6 - p.sway, -7, 1), (1, -12)], "wood", sh=1); c.dot(5, -19, 4, 1, INK)
            _hat(c, "blue", "gold", p, (-20, -62), 22, -39, star="gold", wide=1.08)
        x, y = 19 + p.hand[0], -14 + p.hand[1]
        with c.at(x, y, 84 + p.wa):
            staff(c, 32, 17, "brown", 3)
            c.st([(16, 0), (20, 5), (26, 5.5), (28, 1)], 2.8, 2.2, "brown", sh=1)
            _orb(c, 23.5, 0, 4, "sky", p.glow)
            _cast_ring(c, p, 23.5, 0, RAMP["sky"][2])
        hand(c, x, y)


def archmage(c, p):
    p.cast()
    feet(c, p, "gold", 6.4)
    with c.at(p.x, p.y, p.lean):
        # floating tome
        by = -26 + 2 * p.sway + p.off[1]
        with c.at(-23 + p.off[0], by, 8):
            c.pg([(-9, -5), (0, -3), (9, -5), (9, 7), (0, 9), (-9, 7)], "red", sh=1)
            m = c.pg([(-7, -7), (0, -4.6), (7, -7), (7, 4), (0, 6.4), (-7, 4)], "cream", ol=1, sh=0)
            for i in range(3):
                c.dst(m, [(-5, -3 + i * 3), (-2, -2 + i * 3)], 1, 1, RAMP["brown"][2]); c.dst(m, [(5, -3 + i * 3), (2, -2 + i * 3)], 1, 1, RAMP["brown"][2])
            c.dst(m, [(0, -5), (0, 7)], 1, 1, INK)
        cape(c, -2, -22, 20, 21, "violet", p.sway, trim=RAMP["gold"][1])
        m = c.sp([(-14, -1, 1), (-11, -15), (-7, -21), (8, -21), (12, -14), (16, -1, 1), (0, .5)], "navy", sh=3)
        c.dst(m, [(-15, -2.4), (17, -2.4)], 2.6, 2.6, RAMP["gold"][1]); c.pg([(-3, -20), (6, -20), (8, 0), (-4, 0)], "violet", ol=1, sh=1)
        _star(c, 2, -9, 3.6, "gold", 0)
        with c.at(0, p.head):
            c.sp([(-9, -36), (-16, -30), (-19, -17), (-13, -11, 1), (-7, -22)], "white", sh=2)
            _face(c, -2)
            b = c.sp([(-9, -22), (-3, -20), (4, -21), (10, -20), (14, -22), (14, -14), (9, -8), (3 - p.sway * 2, 0, 1), (-3, -8), (-8, -15)], "white", sh=2)
            c.dst(b, [(0, -18), (2 - p.sway, -7)], 1.4, 1, RAMP["white"][0]); c.dst(b, [(8, -18), (6 - p.sway, -9)], 1.4, 1, RAMP["white"][0])
            h = _hat(c, "violet", "gold", p, (-23, -72), 25, -41, star=None, wide=1.2)
            mo = c.raster([c.ell(1, -53, 5)]) & ~c.raster([c.ell(3.4, -54.6, 4.4)])
            c.put(mo, RAMP["gold"][2])
            for x, y in ((-5, -46), (9, -48), (-6, -60)):
                c.dot(x, y, 2, 2, RAMP["gold"][1])
        x, y = 21 + p.hand[0], -16 + p.hand[1]
        with c.at(x, y, 86 + p.wa):
            staff(c, 38, 20, "gold", 3.2)
            c.sp([(19, -2), (22, -8), (30, -9, 1), (26, -4), (25, 0), (26, 4), (30, 9, 1), (22, 8), (19, 2)], "gold", sh=1)
            _orb(c, 28, 0, 4.6, "arc", p.glow)
            _cast_ring(c, p, 28, 0, RAMP["arc"][2])
        hand(c, x, y)


def sage(c, p):
    p.cast(9)
    s = p.sway
    hov = [0, 1, 3, 3, 2, 1][p.i] if p.anim != "attack" else 2
    NIGHT = ("#1d1f4a", "#2e2f73", "#5a4fd0")
    with c.at(p.x, p.y - hov - 2, p.lean):
        # orbiting planets behind
        t = p.t * 2 * math.pi
        planets = [(t, 3.6, "orange"), (t + 2.1, 3, "sky"), (t + 4.2, 2.6, "pink")]
        def orbit(front):
            for a, r, col in planets:
                x, y = 30 * math.cos(a), 8 * math.sin(a)
                if (y > 0) == front:
                    c.el(x, y - 22, r, r, col, ol=1, sh=1); c.dot(x - 1, y - 23, 1, 1, "#ffffff")
        ring = lambda f: c.put((c.raster([c.ell(0, -22, 30.6, 8.6)]) & ~c.raster([c.ell(0, -22, 29.4, 7.4)])) & (c.raster([[(-60, -22), (60, -22), (60, 40), (-60, 40)]]) if f else c.raster([[(-60, -22), (60, -22), (60, -80), (-60, -80)]])), RAMP["arc"][2], 210)
        ring(False); orbit(False)
        hand(c, -17 + p.off[0], -15 + p.off[1], "sky")
        m = c.sp([(-8, -24), (-12, -13), (-19 - s, 0, 1), (-11 - s, -3), (-7 - s, 4, 1), (-1, -1), (4 - s, 5, 1), (9, -2), (17 - s, 1, 1), (13, -13), (9, -24)], NIGHT, sh=3)
        for x, y, w in ((-9, -8, 1), (-4, -14, 1), (3, -5, 2), (9, -10, 1), (12, -3, 1), (-12, -2, 2), (-1, -8, 1)):
            c.dot(x, y, w, w, "#fff1cf")
        c.sp([(-13, -22), (0, -18), (14, -22), (15, -15, 1), (7, -15), (1, -10, 1), (-6, -15), (-14, -14, 1)], "gold", sh=1)
        with c.at(0, p.head):
            c.sp([(-9, -40), (-19, -32), (-23 - s, -17), (-20 - s * 2, -5, 1), (-14, -13), (-8, -24)], "sky", sh=2)
            _face(c, -4, eye="#3f74c9", glint="#c4f2f7")
            b = c.sp([(-9, -23), (-3, -21), (4, -22), (10, -21), (14, -23), (15, -15), (10, -7), (4 - s * 2, 4, 1), (0, -4), (-4 - s, 0, 1), (-9, -15)], "sky", sh=2)
            c.dst(b, [(1, -20), (3 - s, -5)], 1.6, 1, RAMP["sky"][2]); c.dst(b, [(9, -20), (7 - s, -8)], 1.4, 1, RAMP["sky"][0])
            h = _hat(c, NIGHT, "gold", p, (-25, -80), 27, -43, wide=1.3)
            for x, y, w in ((-8, -48, 1), (8, -50, 2), (-3, -58, 1), (3, -62, 1), (-9, -66, 1), (-13, -72, 1), (11, -46, 1)):
                c.dot(x, y, w, w, "#fff1cf")
            _star(c, 1, -53, 5.6, "gold", 1)
            _star(c, -25 - s * 1.5, -80 + s, 5, "gold", 1, rot=90 + s * 12)
        x, y = 23 + p.hand[0], -18 + p.hand[1]
        with c.at(x, y, 88 + p.wa):
            staff(c, 42, 22, "gold", 3.2)
            r = c.raster([c.ell(31, 0, 9.6)]) & ~c.raster([c.ell(31, 0, 6.6)])
            c.put(c.raster([c.ell(31, 0, 11.4)]) & ~c.raster([c.ell(31, 0, 5)]), INK); c.put(r, RAMP["gold"][1])
            _star(c, 31, 0, 6.4, "sky", 1, rot=0)
            c.dot(31, 0, 2, 2, "#ffffff")
            if p.glow > .8: _spark(c, 31, 0, 12, "#ffffff", 220)
            _cast_ring(c, p, 31, 0, RAMP["sky"][2])
        hand(c, x, y, "sky", 4)
        ring(True); orbit(True)
    c.aura("#8f8cff", 1, 200)


sage.shadow = 14
FORMS = {"hero_mage_f1": apprentice, "hero_mage_f2": wizard, "hero_mage_f3": archmage, "hero_mage_f4": sage}
