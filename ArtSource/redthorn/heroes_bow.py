"""Fern, the Bow: Hunter -> Ranger -> Leaf Marksman -> Sylvan Queen."""
from forge import INK, RAMP, ramp
from rig import *


def _leaf(c, x, y, L, rot, col="leaf", w=.34, ol=2):
    with c.at(x, y, rot):
        m = c.sp([(0, 0, 1), (L * .35, -L * w), (L, 0, 1), (L * .35, L * w)], col, ol=ol, sh=1)
        c.dst(m, [(1, 0), (L * .8, 0)], 1, 1, ramp(col)[0])
    return m


def _quiver(c, x, y, rot, col, fl="cream", n=3):
    with c.at(x, y, rot):
        for i in range(n):
            o = (i - (n - 1) / 2) * 3.4
            c.st([(8, o), (17 + (i % 2) * 2, o)], 1.6, 1.6, "wood", ol=1, sh=0)
            c.pg([(14 + (i % 2) * 2, o - 2.4), (20 + (i % 2) * 2, o - 2), (18.5 + (i % 2) * 2, o), (20 + (i % 2) * 2, o + 2), (14 + (i % 2) * 2, o + 2.4)], fl, ol=1, sh=0)
        c.pg([(-8, -4), (10, -5.4), (10, 5.4), (-8, 4)], col, sh=2)
        c.dst(None, [(8.6, -5), (8.6, 5)], 2.2, 2.2, RAMP["gold"][1])


def _face(c, p, y=0, lip=True, glint="#ffffff", lash=True):
    c.sp([(-9, -19 + y), (-11, -29 + y), (-3, -36 + y), (8, -36 + y), (14, -29 + y), (13, -19 + y), (5, -14 + y), (-4, -14 + y)], "skin", sh=1)
    eyes(c, 2, -27 + y, 8, 3, 5, glint=glint)
    if lash:
        c.dot(1, -27 + y, 1, 1, INK); c.dot(13, -27 + y, 1, 1, INK)
    c.dot(-1, -21 + y, 3, 1, "#f79a94"); c.dot(12, -21 + y, 2, 1, "#f79a94")
    c.dot(6, -19 + y, 3, 1, RAMP["clay"][1])


def _bow_arm(c, p, x, y, H, **k):
    """Bow in the leading hand; the other hand pulls the string."""
    with c.at(x + p.hand[0], y + p.hand[1], p.wa * .4):
        if p.smear > .9:
            c.on(None, [[(10, -2.4), (44, -.8), (44, .8), (10, 2.4)]], "#fff1cf", a=220)
        bow(c, H, p.pull, showarrow=not (p.k in (2, 3)), **k)
        hx = -4 - p.pull * 10
        if p.k in (2, 3, 4):
            hx = -14 if p.k == 2 else -9
        hand(c, 1, 0, k.get("hcol", "skin")) if "hcol" in k else hand(c, 1, 0)
    return x + p.hand[0] + hx, y + p.hand[1]


def hunter(c, p):
    p.shoot()
    feet(c, p, "bark")
    with c.at(p.x, p.y, p.lean):
        _quiver(c, -10, -15, 118, "wood")
        c.sp([(-9, -3, 1), (-10, -12), (-5, -17), (6, -17), (10, -11), (8, -3, 1)], "moss", sh=2)
        c.dst(None, [(-8, -7), (8, -7)], 2.4, 2.4, RAMP["bark"][1])
        with c.at(0, p.head):
            # pony tail
            c.sp([(-8, -32), (-17 - p.sway, -31), (-21 - p.sway * 2, -21 + p.sway), (-16 - p.sway, -13, 1), (-13, -21), (-8, -24)], "clay", sh=2)
            _face(c, p)
            c.sp([(-11, -22, 1), (-13, -31), (-6, -39), (7, -39), (15, -31, 1), (8, -32), (0, -29, 1), (-6, -31), (-8, -24, 1)], "clay", sh=1)
            # feathered cap
            c.sp([(-14, -33), (-9, -45), (2, -48), (9, -42), (18, -33, 1), (4, -36), (-6, -34)], "leaf", sh=2)
            c.sp([(-15, -31), (-5, -35), (8, -36), (19, -31, 1), (6, -31.5), (-6, -30)], "moss", sh=1)
            _leaf(c, -5, -42, 17, 143 + p.sway * 5, "red", .22)
        hx, hy = _bow_arm(c, p, 17, -13, 14)
        hand(c, hx, hy)


def ranger(c, p):
    p.shoot()
    feet(c, p, "bark", 6.4, 4.6, 3.2)
    with c.at(p.x, p.y, p.lean):
        _quiver(c, -11, -17, 118, "brown", "red")
        cape(c, -3, -19, 16, 16, "leaf", p.sway)
        c.sp([(-9, -3, 1), (-11, -13), (-5, -18), (7, -18), (11, -12), (9, -3, 1)], "brown", sh=2)
        c.dst(None, [(-7, -18), (8, -6)], 2.4, 2.4, RAMP["wood"][1]); c.dst(None, [(-9, -7), (9, -7)], 2.6, 2.6, RAMP["bark"][1]); c.dot(0, -9, 3, 3, RAMP["gold"][1])
        with c.at(0, p.head):
            h = c.sp([(-13, -15, 1), (-17, -28), (-14, -42), (-22 - p.sway * 1.4, -50, 1), (-2, -50), (11, -44), (17, -31), (14, -16, 1), (0, -12)], "leaf", sh=3)
            c.dst(h, [(-12, -24), (-13, -37), (-6, -45)], 1.8, 1.4, RAMP["leaf"][2])
            _face(c, p, -1)
            c.sp([(-9, -23, 1), (-11, -31), (-3, -38), (8, -38), (15, -30, 1), (9, -33), (4, -29, 1), (-1, -32), (-6, -28, 1)], "clay", ol=1, sh=1)
            c.sp([(-11, -16), (3, -14), (14, -17), (13, -11), (2, -9), (-10, -11)], "moss", sh=1)
            c.el(2, -11, 2.6, 2.6, "gold", ol=1, sh=1)
        hx, hy = _bow_arm(c, p, 19, -14, 18, w=3.4, wood="brown", tip="leaf")
        hand(c, hx, hy)


def marksman(c, p):
    p.shoot()
    feet(c, p, "gold", 6.6, 4.6, 3.2)
    with c.at(p.x, p.y, p.lean):
        _quiver(c, -13, -19, 118, "gold", "leaf", 4)
        # leaf cape: three big leaves
        for a, L in ((196, 24), (216, 25), (238, 22)):
            _leaf(c, -4, -19, L, a - p.sway * 6, "leaf", .3)
        c.sp([(-10, -3, 1), (-12, -14), (-6, -20), (8, -20), (12, -13), (10, -3, 1)], "cream", sh=2)
        c.pg([(-6, -19), (1, -11), (8, -19), (6, -4), (-5, -4)], "leaf", ol=1, sh=1)
        c.dst(None, [(-10, -7), (10, -7)], 2.8, 2.8, RAMP["gold"][1]); c.el(1, -7, 2.6, 2.6, "red", ol=1, sh=0)
        with c.at(0, p.head):
            s = p.sway
            c.sp([(-8, -42), (-19 - s, -36), (-24 - s * 2, -22), (-19 - s * 2, -8, 1), (-14 - s, -17), (-9, -20)], "ochre", sh=3)     # long hair
            c.dst(None, [(-13, -34), (-18 - s, -24), (-18 - s * 2, -14)], 1.6, 1, RAMP["ochre"][2])
            c.sp([(-8, -28), (-17, -36), (-26, -38, 1), (-19, -28), (-9, -23)], "skin", sh=1)                                     # elf ear
            _face(c, p, -2)
            c.sp([(-11, -22, 1), (-14, -34), (-6, -43), (8, -43), (16, -33, 1), (10, -36), (6, -31, 1), (0, -36), (-6, -31, 1), (-9, -23, 1)], "ochre", ol=1, sh=1)
            # leaf crown
            for x, a, L, col in ((-9, 128, 13, "leaf"), (-3, 106, 16, "moss"), (3, 88, 18, "leaf"), (9, 66, 15, "moss"), (13, 44, 11, "leaf")):
                _leaf(c, x, -39, L, a + s * 3, col, .3, 1 if L < 12 else 2)
            c.st([(-12, -37), (2, -40.5), (16, -37)], 3, 3, "gold", ol=1, sh=1)
            c.el(3, -40, 2.8, 2.8, "red", ol=1, sh=0)
        hx, hy = _bow_arm(c, p, 20, -15, 21, w=3.8, wood="gold", tip="leaf", orn="leaf", arrow="leaf")
        hand(c, hx, hy)


def queen(c, p):
    p.shoot()
    s = p.sway
    hov = [0, 1, 2, 2, 1, 0][p.i] if p.anim != "attack" else 1
    with c.at(p.x, p.y - hov, p.lean):
        # leaf wings
        for a, L, col in ((168, 40, "mint"), (150, 46, "leaf"), (131, 42, "mint"), (200, 30, "leaf")):
            _leaf(c, -5, -24, L, a + s * 5, col, .24)
        # flower gown
        m = c.sp([(-9, -22), (-13 - s, -10), (-18 - s, 0, 1), (-10 - s, -2), (-7, 3, 1), (0, -1), (5, 3, 1), (9, -2), (16 - s * .5, 0, 1), (13, -11), (9, -22)], "pink", sh=3)
        c.dst(m, [(-5, -18), (-9 - s, -3)], 1.6, 1, RAMP["pink"][0]); c.dst(m, [(4, -18), (5, -2)], 1.6, 1, RAMP["pink"][0])
        c.pg([(-8, -22), (9, -22), (6, -13), (0, -9), (-6, -13)], "leaf", ol=1, sh=1)
        with c.at(0, p.head):
            c.sp([(-8, -45), (-20 - s, -40), (-27 - s * 2, -24), (-23 - s * 3, -6, 1), (-17 - s, -13), (-15 - s, -5, 1), (-9, -20)], "mint", sh=3)
            c.dst(None, [(-13, -38), (-20 - s, -26), (-20 - s * 2, -14)], 1.8, 1, RAMP["mint"][2])
            c.sp([(-8, -29), (-17, -37), (-27, -39, 1), (-19, -29), (-9, -24)], "skin", sh=1)
            _face(c, p, -3, glint="#b4ecc4")
            c.sp([(-11, -23, 1), (-14, -35), (-6, -45), (8, -45), (17, -34, 1), (11, -37), (7, -32, 1), (1, -37), (-5, -32, 1), (-9, -24, 1)], "mint", ol=1, sh=1)
            # antlers in bloom
            for k, x in ((-1, -7), (1, 10)):
                c.st([(x, -43), (x + k * 7, -52), (x + k * 6, -65)], 4.6, 2.2, "wood", sh=1)
                c.st([(x + k * 6, -53), (x + k * 15, -58)], 3.2, 2, "wood", sh=1)
                c.st([(x, -43), (x + k * 7, -52), (x + k * 6, -65)], 2.4, 1.2, "wood", ol=0, sh=0)
                for fx, fy, r in ((x + k * 6, -66, 3.4), (x + k * 16, -59, 3), (x + k * 7, -53, 2.6)):
                    c.el(fx, fy, r, r, "pink", ol=1, sh=1); c.dot(fx - 1, fy - 1, 2, 2, "#ffe48a")
            c.st([(-11, -40), (3, -44), (16, -39)], 3, 3, "gold", ol=1, sh=1)
            c.sp([(3, -49), (6, -44.5), (3, -40), (0, -44.5)], "leaf", ol=1, sh=0)
        hx, hy = _bow_arm(c, p, 22, -18, 25, w=4, wood="gold", tip="pink", orn="mint", arrow="mint", string="#b4ecc4")
        hand(c, hx, hy)
    c.aura("#b4ecc4", 1, 200)


queen.shadow = 14
FORMS = {"hero_bow_f1": hunter, "hero_bow_f2": ranger, "hero_bow_f3": marksman, "hero_bow_f4": queen}
