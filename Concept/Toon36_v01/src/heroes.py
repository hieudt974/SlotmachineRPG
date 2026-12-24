"""Option C, five heroes, four forms. Flat saturated shapes, black line, scowling eyes, small body on big boots."""
from pen import *
L, D = 0, 2
P = Part

EL = """
kkk....
kkkkk..
.awkkkk
.awwkk.
.wwwkk.
..ww...
"""
ER = """
....kk
..kkkk
kkkwa.
.kkww.
.kkww.
..ww..
"""
GL = """
ll....
lllm..
.lllmm
..lll.
"""
GR = """
....ll
..mlll
mmlll.
.lll..
"""
def eyes(p, x=-6, y=-24): p.map(EL, x, y); p.map(ER, x + 10, y); return p
def glow(p, mat, x=-6, y=-23): p.map(GL, x, y, M[mat]); p.map(GR, x + 9, y, M[mat]); return p

BOOT = """
..mddd.
..mddd.
.mmmdd.
lllmmd.
llllmm.
"""
def legs(pants, boot, w=0):
    p = P(); d = M[pants]
    p.rect(-6 - w, -9, 6 + w, -5, d[1]); p.rect(-6 - w, -7, -2, -4, d[D]); p.rect(2, -7, 6 + w, -4, d[1])
    a = P().map(BOOT, -9 - w, -4, M[boot]); b = P().map(BOOT, 3 - w, -4, M[boot]).mirror(3) if 0 else P().map(BOOT, -9 - w, -4, M[boot]).mirror(0)
    return p, a, b
def torso(mat, belt='gold', w=0, trim=None):
    m = M[mat]; p = P().poly([(-6 - w, -15), (6 + w, -15), (7 + w, -6), (-7 - w, -6)], m[1])
    p.rect(-9, -15, -4 - w, -5, m[D], True); p.rect(2, -14, 5, -10, m[L], True)
    if trim: p.poly([(-2, -15), (4, -15), (2, -6), (-1, -6)], M[trim][1], True).rect(1, -15, 2, -6, M[trim][L], True)
    if belt: p.rect(-9 - w, -8, 9 + w, -7, M[belt][1], True).rect(0, -8, 2, -7, M[belt][L], True)
    return p
def ball(x, y, mat, r=5):        # shoulder or fist
    m = M[mat]; return P().ell(x, y, x + r, y + r, m[1]).ell(x + 1, y, x + r - 1, y + r - 2, m[L], True)
def fist(x, y, mat='skin'):
    m = M[mat]; return P().rect(x, y, x + 3, y + 3, m[1]).rect(x + 1, y, x + 3, y + 1, m[L])
def head(mat='skin', x0=-11, y0=-32, x1=11, y1=-13):
    m = M[mat]; p = P().ell(x0, y0, x1, y1, m[1]); p.ell(x0 + 3, y0 + 1, x1 + 3, y1 - 3, m[L], True); return p

def blade(at, deg, n, w=2, mat='steel', guard='gold', grip='brown'):
    p = P(); m, g = M[mat], M[guard]; t = lambda q: p.turn(q, at, deg)
    p.poly(t([(-4, -1), (1, -1), (1, 1), (-4, 1)]), M[grip][1])
    p.poly(t([(3, -w), (n - w - 1, -w), (n, 0), (n - w - 1, w), (3, w)]), m[1])
    p.poly(t([(3, -w), (n - w - 1, -w), (n, 0), (3, 0)]), m[L])
    p.poly(t([(1, -w - 2), (3, -w - 2), (3, w + 2), (1, w + 2)]), g[1]); return p
def heater(cx, cy, w, h_, rim, field, mark):
    r, f = M[rim], M[field]; hw = w // 2
    pts = lambda i: [(cx - hw + i, cy + i), (cx + hw - i, cy + i), (cx + hw - i, cy + h_ * .55), (cx, cy + h_ - i * 1.4), (cx - hw + i, cy + h_ * .55)]
    p = P().poly(pts(0), r[1]); p.rect(cx + 1, cy, cx + hw, cy + h_, r[L], True); p.poly(pts(2), f[1]); p.poly([(cx - hw + 2, cy + 2), (cx, cy + 2), (cx, cy + h_), (cx - hw + 2, cy + h_ - 3)], f[D], True) if 0 else None
    mark(p, cx, cy + h_ * .42); return p
def cross(p, x, y):
    y = round(y); p.rect(x - 1, y - 4, x, y + 4, G['w']); p.rect(x - 3, y - 2, x + 2, y - 1, G['w'])
def crown(p, x, y):
    y = round(y); p.map("Y..Y..Y\nyY.Y.Yy\nyyYYYyy\nyyyyyyy\n.......\nyyyyyyy", x - 3, y - 3)
def sun(p, x, y):
    y = round(y); g = M['gold']; p.poly([(x, y - 6), (x + 2, y - 2), (x + 5, y), (x + 2, y + 2), (x, y + 6), (x - 2, y + 2), (x - 5, y), (x - 2, y - 2)], g[1], True); p.ell(x - 2, y - 2, x + 2, y + 2, g[L]); p.rect(x, y - 1, x + 1, y, G['w'])
def plume(mat, pts, cut):
    m = M[mat]; p = P().poly(pts, m[1]); p.poly(cut, m[L], True); return p
def cape(mat, x0, x1, top=-15, bot=-1, hem=None):
    m = M[mat]; p = P().poly([(-6, top), (6, top), (x1, bot), (x0, bot)], m[1]); p.poly([(-6, top), (-2, top), ((x0 + 4), bot), (x0, bot)], m[D], True); p.poly([(5, top), (6, top), (x1, bot), (x1 - 3, bot)], m[L], True)
    for i in range(x0, x1, 6): p.poly([(i + 2, bot), (i + 4, bot), (i + 3, bot - 2)], None)
    if hem: p.rect(x0, bot - 2, x1, bot, M[hem][1], True)
    return p
def helm(mat, ridge, band):
    m = M[mat]; p = P().ell(-12, -35, 12, -12, m[1]); p.rect(-12, -24, 12, -16, m[1]).ell(-12, -35, 4, -10, m[D], True).ell(-8, -36, 16, -12, m[1], True)
    p.ell(1, -33, 10, -26, m[L], True); r = M[ridge]; p.rect(1, -36, 3, -25, r[1], True)
    p.rect(-7, -24, 13, -17, K, True); b = M[band]; p.rect(-13, -26, 13, -25, b[1], True).rect(3, -26, 9, -26, b[L], True)
    p.rect(2, -17, 3, -13, m[D]); p.rect(6, -16, 6, -14, m[D]); p.rect(-2, -16, -2, -14, m[D]); return p
def wing(x, y, mats=('white',), s=1, tip=None):
    m = M[mats[0]]; q = lambda pts: [(x + a * s, y + b * s) for a, b in pts]
    p = P().poly(q([(0, 0), (4, -10), (14, -18), (17, -17), (14, -11), (17, -11), (13, -6), (15, -5), (10, -1), (10, 1), (3, 4)]), m[1])
    p.poly(q([(4, -10), (14, -18), (17, -17), (12, -12), (6, -7)]), m[L], True); p.poly(q([(0, 0), (6, -4), (10, 0), (3, 4)]), m[D], True)
    p.seg(q([(6, -6), (14, -10)]), 1, m[D], True); p.seg(q([(6, -2), (12, -5)]), 1, m[D], True); return p
def spark(*xy, mat='gold'):
    p = P(False)
    for x, y in xy: p.rect(x, y, x + 1, y + 1, M[mat][L])
    return p

# ------------------------------------------------------------------ Rowan
def rowan(f):
    s = Sprite()
    if f == 1:
        s.add(plume('orange', [(-4, -34), (-8, -42), (-15, -44), (-17, -40), (-12, -36), (-6, -31)], [(-8, -42), (-15, -44), (-15, -42), (-8, -38)]))
        s.add(*legs('dark', 'brown'), torso('blue'), ball(-11, -15, 'blue'))
        p = head(); n = M['brown']; p.rect(-12, -28, -7, -14, n[1], True).rect(-12, -28, -10, -14, n[D], True); p.poly([(-12, -27), (12, -27), (12, -24), (9, -26), (6, -24), (3, -26), (-1, -23), (-5, -26), (-7, -18), (-12, -18)], n[1], True); s.add(eyes(p, -5))
        m = M['steel']; p = P().ell(-10, -37, 10, -19, m[1]); p.rect(-12, -27, 12, -15, None).ell(-10, -37, 2, -18, m[D], True).ell(-7, -38, 14, -18, m[1], True).ell(1, -35, 7, -30, m[L], True); s.add(p)
        s.add(P().poly([(-13, -29), (13, -29), (15, -26), (-15, -26)], m[1]).rect(-15, -27, -8, -26, m[D], True).rect(2, -29, 10, -29, m[L], True))
        s.add(blade((10, -10), 48, 15), fist(9, -12)); b = M['brown']
        s.add(P().ell(-18, -14, -6, -2, b[1]).ell(-16, -14, -7, -5, b[L], True).ell(-16, -12, -8, -4, b[1]).ell(-14, -10, -10, -6, M['steel'][1]).rect(-12, -9, -11, -8, M['steel'][L]))
    if f == 2:
        s.add(plume('blue', [(1, -36), (-3, -43), (-12, -45), (-19, -41), (-21, -33), (-17, -28), (-16, -35), (-10, -38), (-3, -34)], [(-3, -43), (-12, -45), (-18, -41), (-11, -41), (-2, -37)]))
        s.add(*legs('steel', 'steel'), torso('blue'), ball(-12, -16, 'steel', 6)); p = helm('steel', 'gold', 'gold'); s.add(glow(p, 'cyan', -5))
        s.add(blade((12, -10), 58, 21, 2), fist(11, -12, 'steel'), heater(-14, -18, 13, 17, 'steel', 'blue', cross))
    if f == 3:
        s.add(cape('red', -20, 14, hem='cream'))
        s.add(plume('red', [(6, -34), (7, -42), (2, -49), (-7, -52), (-17, -49), (-24, -41), (-26, -30), (-22, -20), (-18, -22), (-19, -31), (-14, -36), (-8, -34)], [(7, -42), (2, -49), (-7, -52), (-17, -49), (-23, -42), (-13, -45), (-4, -43), (4, -38)]))
        s.add(*legs('dark', 'gold', 1), torso('blue', w=1, trim='red'), ball(-14, -18, 'gold', 8), ball(7, -18, 'gold', 7)); s.add(glow(helm('steel', 'gold', 'gold'), 'cyan', -5))
        s.add(blade((14, -10), 62, 28, 3), fist(12, -12, 'gold')); q = P(); g, b = M['gold'], M['blue']
        q.poly([(-25, -23), (-8, -23), (-8, -5), (-16, 0), (-25, -5)], g[1]).rect(-15, -24, -8, 0, g[L], True).poly([(-23, -21), (-10, -21), (-10, -6), (-16, -2), (-23, -6)], b[1]).rect(-23, -21, -20, -4, b[D], True); crown(q, -16, -13); s.add(q)
    if f == 4:
        s.add(wing(12, -22, s=1.55), wing(12, -22, s=1.55).mirror(0))
        s.add(cape('white', -17, 13)); s.add(plume('cyan', [(5, -34), (5, -42), (0, -48), (-8, -50), (-16, -46), (-20, -38), (-19, -31), (-14, -37), (-7, -37), (-2, -34)], [(5, -42), (0, -48), (-8, -50), (-16, -46), (-8, -45), (2, -39)]))
        s.add(*legs('white', 'gold', 1), torso('white', w=1, trim='gold'), ball(-14, -18, 'gold', 8), ball(7, -18, 'gold', 7)); s.add(glow(helm('gold', 'white', 'white'), 'cyan', -5))
        s.add(blade((14, -10), 62, 32, 3, 'fire', 'white'), fist(12, -12, 'gold'), heater(-16, -21, 17, 21, 'gold', 'cyan', sun)); s.add(spark((-2, -56), (24, -48), (-30, -8), (27, -10)))
    return s

# ------------------------------------------------------------------ Brunn
def axe(x, y, n, size, mat='steel', twin=False, haft='brown', deg=84):
    p = P(); t = lambda q: p.turn(q, (x, y), deg); m, b = M[mat], M[haft]; z = size
    p.poly(t([(-6, -1), (n, -1), (n, 1), (-6, 1)]), b[1]); p.poly(t([(-6, 0), (n, 0), (n, 1), (-6, 1)]), b[L] if 0 else b[1])
    c = n - 5; e = [(c - 2, 1), (c - z * .7, z - 1), (c - z * .45, z + 2), (c, z + 3), (c + z * .45, z + 2), (c + z * .7, z - 1), (c + 2, 1)]
    lit = [(c - z * .7, z - 1), (c - z * .45, z + 2), (c, z + 3), (c + z * .45, z + 2), (c + z * .7, z - 1), (c, z)]
    q = P(); q.poly(t(e), m[1]); q.poly(t(lit), m[L])
    if twin: q.poly(t([(a, -b_) for a, b_ in e]), m[1]); q.poly(t([(a, -b_) for a, b_ in lit]), m[D])
    p.rect(0, 0, 0, 0, None)
    return p, q
def beard(p, mat, wide=0, low=-6):
    m = M[mat]; w = wide; q = P()
    q.ell(-12 - w, -25, 12 + w, low - 2, m[1]).poly([(-9 - w, -12), (9 + w, -12), (5, low - 1), (3, low - 3), (0, low + 1), (-3, low - 3), (-6, low)], m[1])
    q.ell(-12 - w, -25, 0, low, m[D], True).ell(-9 - w, -25, 13 + w, low - 2, m[1], True).ell(2, -20, 11 + w, low - 6, m[L], True).ell(0, -21, 8 + w, low - 8, m[1], True)
    q.poly([(-10 - w, -27), (10 + w, -27), (9 + w, -20), (6, -18), (-3, -18), (-8, -20)], None)
    q.poly([(-7, -15), (-3, -19), (8, -19), (12, -15), (8, -15), (3, -17), (-3, -14)], m[L], True).rect(0, -15, 5, -14, M['red'][D]); return q
def bface(x=-5): p = head('skin', -11, -31, 11, -13); return eyes(p, x, -25)
def nose(): return P(False).rect(1, -20, 4, -18, M['skin'][1]).rect(2, -20, 4, -19, M['skin'][L])
def horn(sg, mat='cream', big=1):
    m = M[mat]; b = big; q = lambda a: [(sg * x, y) for x, y in a]
    p = P().poly(q([(10, -28), (15, -29), (18 * b, -34), (17 * b, -42), (21 * b, -37), (21 * b, -29), (16, -24), (11, -24)]), m[1]); p.poly(q([(18 * b, -34), (17 * b, -42), (21 * b, -37), (20 * b, -32)]), m[L], True); p.poly(q([(10, -28), (13, -28), (13, -24), (10, -24)]), m[D], True); return p
def antler(sg):
    m = M['gold']; q = lambda a: [(sg * x, y) for x, y in a]; p = P()
    for a in ([(7, -32), (11, -40), (18, -45), (19, -53)], [(11, -40), (9, -48), (11, -54)], [(17, -44), (25, -46), (28, -51)], [(12, -40), (21, -39), (25, -42)]): p.seg(q(a), 3, m[1])
    for a in ([(18, -47), (19, -53)], [(9, -49), (11, -54)], [(25, -47), (28, -51)]): p.seg(q(a), 2, m[L], True)
    return p
def brunn(f):
    s = Sprite()
    if f == 1:
        g, w = M['green'], M['white']; s.add(*legs('dark', 'brown', 1), torso('red', None, 2), ball(-13, -16, 'red', 6), bface(), beard(None, 'orange'), nose())
        s.add(P().ell(-3, -44, 3, -38, w[1]).ell(-1, -44, 3, -41, w[L], True))
        s.add(P().poly([(-11, -28), (-9, -36), (-3, -40), (4, -40), (9, -36), (11, -28)], g[1]).poly([(-11, -28), (-9, -36), (-4, -40), (-5, -28)], g[D], True).poly([(3, -40), (9, -36), (10, -30), (4, -33)], g[L], True))
        c = M['cream']; p = P().rect(-13, -30, 13, -26, c[1]).rect(-1, -30, 12, -29, c[L], True).rect(-13, -30, -9, -26, c[D], True); s.add(p)
        s.add(*axe(14, -8, 17, 6), fist(12, -10), fist(-14, -9))
    if f == 2:
        s.add(cape('brown', -14, 12, bot=-3)); s.add(*legs('dark', 'brown', 1), torso('brown', 'gold', 2), ball(-15, -18, 'cream', 8), ball(8, -18, 'cream', 7), horn(1), horn(-1), bface(), beard(None, 'orange', 1, -5), nose())
        n, g = M['night'], M['gold']; p = P().ell(-12, -39, 12, -14, n[1]).rect(-13, -26, 13, -12, None).ell(-12, -39, 0, -14, n[D], True).ell(-8, -40, 16, -14, n[1], True).ell(4, -36, 10, -30, n[L], True); p.rect(0, -40, 3, -26, g[1], True).rect(-13, -29, 13, -26, g[1], True).rect(3, -29, 10, -28, g[L], True); s.add(p)
        s.add(*axe(15, -8, 23, 8), fist(13, -10), fist(-15, -10))
    if f == 3:
        n = M['brown']; s.add(cape('brown', -21, 19, -20, 0)); s.add(ball(12, -19, 'brown', 9), *legs('dark', 'brown', 2), torso('dark', 'gold', 3))
        s.add(P().ell(-17, -45, -8, -36, n[1]).ell(-15, -43, -10, -38, n[D], True), P().ell(6, -45, 15, -36, n[1]).ell(8, -43, 13, -38, n[D], True))
        p = P().ell(-16, -43, 16, -10, n[1]); p.ell(-16, -43, 0, -8, n[D], True).ell(-11, -45, 22, -8, n[1], True).ell(-3, -42, 12, -33, n[L], True); s.add(p)
        s.add(bface(), beard(None, 'orange', 2, -3), nose())
        c = M['cream']; p = P().ell(-9, -39, 13, -26, n[1]).ell(-2, -39, 13, -30, n[L], True).rect(-9, -29, 13, -26, None); p.rect(1, -35, 5, -33, K).rect(-6, -36, -4, -34, K).rect(9, -36, 11, -34, K); s.add(p)
        p = P()
        for x in (-9, 11): p.poly([(x, -28), (x + 3, -28), (x + 1, -23)], c[L])
        p.rect(-5, -28, -4, -27, c[L]).rect(1, -28, 2, -27, c[L]).rect(6, -28, 7, -27, c[L])
        s.add(p, ball(-19, -19, 'brown', 9), *axe(24, -7, 27, 8, twin=True), fist(22, -10), fist(-18, -9))
    if f == 4:
        s.add(cape('purple', -23, 19, -20, 0)); s.add(antler(1), antler(-1), *legs('dark', 'gold', 2), torso('dark', 'gold', 3), ball(-19, -21, 'dark', 10), ball(9, -21, 'dark', 10))
        s.add(P().poly([(-18, -18), (-10, -21), (-10, -18), (-18, -15)], M['gold'][1])); s.add(glow(head('dark', -11, -31, 11, -13), 'cyan', -5, -25), beard(None, 'fire', 2, -2))
        n, g = M['dark'], M['gold']; p = P().ell(-13, -40, 13, -14, n[1]).rect(-14, -27, 14, -12, None).ell(3, -38, 11, -31, n[L], True).rect(-14, -29, 14, -27, g[1], True).rect(3, -29, 11, -29, g[L], True); p.poly([(1, -39), (4, -35), (1, -30), (-2, -35)], M['orange'][1]).rect(1, -37, 2, -35, M['fire'][L]); s.add(p)
        s.add(*axe(25, -7, 29, 9, 'fire', True, 'gold'), fist(23, -10, 'dark'), fist(-19, -9, 'dark')); s.add(spark((-27, -26), (38, -44), (0, -50), (-13, -55)))
    return s

# ------------------------------------------------------------------ Nyx
def hood(mat, tail, face='skin', y1=-12):
    m = M[mat]; t = P().poly(tail, m[1]); t.poly([(x, y + 3) for x, y in tail], m[D], True)
    p = P().poly([(-13, -17), (-14, -26), (-10, -34), (-2, -38), (6, -36), (12, -30), (13, -20), (10, -13), (-9, -13)], m[1]); p.poly([(-13, -17), (-14, -26), (-10, -34), (-6, -36), (-9, -24), (-8, -13)], m[D], True); p.poly([(-1, -38), (6, -36), (12, -30), (12, -26), (6, -31), (-2, -33)], m[L], True)
    return t, p
def scarf(mat, pts):
    m = M[mat]; p = P().poly(pts, m[1]); p.poly([(x, y + 4) for x, y in pts], m[D], True); return p
def nyx(f):
    s = Sprite(); m = M['purple']
    if f in (1, 2):
        if f == 2: s.add(scarf('pink', [(-6, -14), (-15, -19), (-22, -18), (-29, -23), (-26, -16), (-31, -12), (-22, -12), (-15, -10), (-6, -10)]))
        t, p = hood('purple', [(-8, -35), (-15, -36), (-19, -31), (-13, -28)] if f == 1 else [(-4, -37), (-12, -43), (-21, -43), (-24, -38), (-17, -37), (-11, -28)])
        s.add(*legs('dark', 'brown' if f == 1 else 'dark'), torso('dark', 'gold'), ball(-11, -15, 'purple' if f == 1 else 'dark'), t, p)
        q = P().ell(-8, -31, 12, -14, M['skin'][1]).ell(-4, -30, 14, -17, M['skin'][L], True); q.poly([(-8, -31), (12, -31), (12, -26), (8, -24), (5, -27), (1, -24), (-3, -27), (-6, -20), (-9, -20)], M['dark'][D], True); eyes(q, -4, -25)
        if f == 2: k = M['pink']; q.rect(-9, -19, 13, -13, k[1], True).rect(4, -19, 12, -17, k[L], True).rect(-9, -19, -5, -13, k[D], True)
        s.add(q)
        if f == 1: s.add(P().poly([(-7, -15), (8, -15), (6, -11), (-5, -11)], M['pink'][1]).rect(2, -15, 7, -13, M['pink'][L], True))
        s.add(blade((11, -9), 40, 13 if f == 1 else 19), fist(10, -11, 'skin' if f == 1 else 'dark'))
        if f == 2: s.add(blade((-12, -9), 215, 15), fist(-14, -11, 'dark'))
    if f == 3:
        n, w, r = M['dark'], M['white'], M['pink']; s.add(scarf('pink', [(-6, -14), (-15, -17), (-23, -14), (-33, -18), (-29, -11), (-35, -5), (-25, -7), (-16, -6), (-6, -9)]))
        s.add(*legs('dark', 'dark'), torso('purple', 'gold'), ball(-11, -15, 'dark'))
        for sg in (1, -1): s.add(P().poly([(sg * 3, -34), (sg * 9, -48), (sg * 14, -44), (sg * 13, -28)], n[1]).poly([(sg * 7, -35), (sg * 10, -43), (sg * 12, -40), (sg * 11, -32)], r[1]))
        p = P().ell(-14, -38, 14, -12, n[1]).ell(-14, -38, 2, -10, n[D], True).ell(-10, -39, 18, -11, n[1], True).ell(0, -37, 10, -32, n[L], True); s.add(p)
        p = P().poly([(-9, -29), (-2, -31), (3, -29), (8, -31), (13, -28), (12, -20), (7, -14), (3, -12), (-3, -14), (-8, -20)], w[L]).poly([(-9, -29), (-5, -30), (-4, -19), (0, -13), (-8, -18)], w[D], True)
        p.map("kkk...\nrkkkk.\n.rrkkk\n...kk.".replace('r', 'k'), -5, -26).map("....kk\n..kkkk\nkkkkk.\n.kk...", 6, -26); p.map("ll\nmm", -4, -24, M['pink']).map("ll\nmm", 8, -24, M['pink']); p.poly([(1, -30), (4, -30), (3, -26), (2, -26)], r[1]).rect(2, -18, 4, -17, r[1]).rect(-7, -20, -4, -19, r[1]).rect(9, -20, 11, -19, r[1]); s.add(p)
        s.add(P().poly([(-8, -14), (9, -14), (7, -9), (-6, -9)], r[1]).rect(2, -14, 8, -12, r[L], True), blade((12, -9), 52, 28, 2, 'white', 'pink', 'dark'), fist(11, -11, 'dark'))
    if f == 4:
        s.add(scarf('pink', [(-6, -20), (-16, -24), (-24, -21), (-34, -26), (-30, -18), (-36, -11), (-26, -13), (-16, -11), (-6, -13)]))
        p = P(); m = M['purple']; p.poly([(-8, -22), (8, -22), (13, -8), (11, 0), (8, -5), (5, 1), (1, -5), (-3, 2), (-6, -4), (-11, 1), (-13, -8)], m[1]).poly([(-8, -22), (-3, -22), (-5, -2), (-14, 0), (-13, -8)], m[D], True).poly([(6, -22), (8, -22), (13, -8), (11, 0), (8, -8)], m[L], True).rect(-12, -14, 12, -12, M['gold'][1], True); s.add(p)
        for x, t in ((-9, -46), (9, -46), (0, -53)): s.add(P().poly([(x - 3, -38), (x - 3, t + 4), (x, t), (x + 3, t + 4), (x + 3, -38)], m[L]).poly([(x - 3, -38), (x - 3, t + 4), (x, t), (x, -38)], m[1]).rect(x + 1, t + 4, x + 1, t + 7, G['w'], True))
        p = P().poly([(-15, -22), (-16, -31), (-11, -40), (0, -43), (11, -40), (16, -31), (15, -22), (8, -16), (-8, -16)], m[1]).poly([(-15, -22), (-16, -31), (-11, -40), (-6, -42), (-10, -30), (-8, -16)], m[D], True).poly([(0, -43), (11, -40), (16, -31), (13, -31), (7, -37)], m[L], True); s.add(p)
        p = P(False).poly([(-11, -30), (-6, -36), (6, -37), (12, -30), (11, -23), (4, -18), (-4, -18), (-10, -23)], M['gold'][1]).poly([(-9, -30), (-5, -34), (5, -35), (10, -30), (9, -24), (3, -20), (-3, -20), (-8, -24)], K); s.add(glow(p, 'purple', -6, -30))
        s.add(ball(-14, -21, 'dark', 7)); p = P().poly([(16, 0), (18, 0), (20, -46), (18, -46)], M['brown'][1]); s.add(p)
        q = P().poly([(16, -46), (20, -51), (29, -52), (37, -46), (41, -36), (41, -30), (36, -38), (29, -43), (21, -42)], m[L]).poly([(19, -45), (28, -46), (36, -40), (41, -30), (35, -38), (29, -43), (21, -42)], m[1], True).seg([(21, -50), (29, -51), (36, -46), (40, -37)], 1, G['w'], True); s.add(q, P().rect(16, -47, 21, -43, M['gold'][1]), fist(15, -19, 'dark')); s.add(spark((-20, -44), (30, -20), (-22, -4), mat='purple'))
    return s

# ------------------------------------------------------------------ Fern
def bow(x, y, r, mat='brown', tip=None, w=3):
    m = M[mat]; p = P(); pts = [(x + r * .62 * math.cos(a), y + r * math.sin(a)) for a in [math.radians(d) for d in range(-90, 91, 15)]]
    p.seg(pts, w, m[1]); p.seg([(a + 1, b) for a, b in pts[4:9]], 1, m[L], True)
    if tip: p.map(tip, x - 2, y - r - 2) ; p.map(tip, x - 2, y + r - 2)
    q = P(False).seg([(x - 1, y - r + 1), (x - 1, y + r - 1)], 1, G['w']); return q, p
def arrow(x, y, n, mat='steel', fl='red'):
    p = P().seg([(x, y), (x + n, y)], 2, M['brown'][1]); p.poly([(x + n - 1, y - 3), (x + n + 4, y), (x + n - 1, y + 2)], M[mat][L]); p.rect(x - 1, y - 2, x + 2, y + 1, M[fl][1]); return p
def ear(x=-11, y=-24, sg=-1):
    k = M['skin']; return P().poly([(x, y), (x + sg * 9, y - 5), (x + sg * 5, y + 3), (x, y + 5)], k[1]).poly([(x, y), (x + sg * 8, y - 5), (x + sg * 3, y + 1)], k[L], True)
def fringe(p, mat, side=True):
    m = M[mat]; p.poly([(-12, -33), (12, -33), (12, -25), (9, -27), (6, -24), (2, -28), (-2, -24), (-6, -26), (-8, -17), (-12, -17)], m[1], True).poly([(2, -32), (10, -31), (11, -28), (6, -26), (3, -29)], m[L], True); return p
FL = "..m..\n.mlm.\nmlYlm\n.mlm.\n..m.."
def flower(x, y): return P().map(FL, x - 2, y - 2, M['pink'])
def fern(f):
    s = Sprite()
    if f == 1:
        o, g = M['orange'], M['green']; s.add(P().poly([(-8, -29), (-16, -31), (-21, -25), (-20, -16), (-14, -10), (-14, -18), (-8, -20)], o[1]).poly([(-20, -25), (-17, -26), (-16, -16), (-14, -10), (-20, -16)], o[D], True).poly([(-10, -29), (-16, -31), (-19, -27), (-12, -25)], o[L], True))
        s.add(plume('red', [(0, -36), (-2, -44), (-9, -50), (-11, -46), (-8, -39), (-5, -34)], [(-2, -44), (-9, -50), (-9, -47), (-3, -40)])); s.add(*legs('brown', 'brown'), torso('green', 'gold'), ball(-11, -15, 'green'))
        s.add(eyes(fringe(head(), 'orange'), -4, -24)); p = P().poly([(-15, -28), (-10, -37), (0, -40), (8, -37), (17, -28), (10, -29), (-8, -29)], g[1]).poly([(-15, -28), (-10, -37), (-5, -39), (-4, -29)], g[D], True).poly([(1, -40), (8, -37), (14, -31), (6, -33)], g[L], True); s.add(p)
        s.add(*bow(13, -12, 11, 'gold'), arrow(3, -12, 18), fist(14 + 3, -14), fist(3, -14))
    if f == 2:
        g = M['green']; s.add(cape('green', -20, 13, -17, 0, 'gold')); t, p = hood('green', [(-4, -37), (-13, -42), (-22, -40), (-25, -34), (-17, -34), (-11, -27)])
        s.add(P().poly([(-20, -26), (-13, -30), (-9, -14), (-16, -10)], M['brown'][1]).poly([(-20, -26), (-17, -28), (-13, -11), (-16, -10)], M['brown'][D], True), P().poly([(-22, -27), (-14, -31), (-13, -28), (-21, -24)], M['gold'][1]))
        s.add(*legs('brown', 'brown'), torso('brown', 'gold'), ball(-11, -15, 'green', 6), t, p); q = P().ell(-9, -32, 12, -14, M['gold'][1]).ell(-7, -30, 12, -15, M['skin'][1], True).ell(-3, -29, 14, -17, M['skin'][L], True); q.poly([(-7, -30), (11, -30), (11, -26), (7, -24), (3, -27), (-1, -24), (-5, -22)], M['orange'][1], True); s.add(eyes(q, -4, -24), ear(-10, -23))
        s.add(*bow(14, -14, 15, 'brown'), arrow(3, -14, 23, 'mint', 'green'), fist(20, -16), fist(3, -16))
    if f == 3:
        y, g = M['gold'], M['green']; s.add(P().poly([(-6, -34), (-17, -34), (-24, -26), (-25, -14), (-19, -3), (-17, -9), (-12, -4), (-10, -14), (-4, -18)], y[1]).poly([(-24, -26), (-20, -28), (-19, -14), (-17, -9), (-19, -3), (-25, -14)], y[D], True).poly([(-8, -34), (-17, -34), (-21, -30), (-12, -29)], y[L], True), ear(9, -23, 1))
        s.add(*legs('cream', 'gold'), torso('green', 'gold', 1, 'cream'), ball(-12, -16, 'gold', 6)); s.add(eyes(fringe(head(), 'gold'), -4, -24), ear(-9, -23))
        for x, a in ((-10, -8), (-5, -4), (0, 0), (5, 4), (10, 8)):
            t = -47 + abs(x) * .5; s.add(P().poly([(x - 3, -34), (x + a - 3, t + 5), (x + a, t), (x + a + 2, t + 5), (x + 3, -34)], g[1]).poly([(x, -34), (x + a, t), (x + a + 2, t + 5), (x + 3, -34)], g[L], True))
        s.add(P().poly([(-12, -33), (0, -36), (12, -33), (12, -31), (0, -34), (-12, -31)], y[1]), P().rect(0, -37, 2, -34, M['red'][1]).rect(1, -37, 2, -36, M['red'][L]))
        s.add(*bow(14, -17, 17, 'gold'), arrow(3, -13, 25, 'mint', 'green'), fist(22, -15), fist(3, -15))
        for v in (-34, -1): s.add(P().poly([(12, v), (17, v - 4), (19, v), (15, v + 2)], g[L]))
    if f == 4:
        j, k = M['mint'], M['pink']
        for sg in (1, -1):
            for pts in ([(6, -20), (13, -34), (24, -42), (35, -44), (36, -34), (28, -22), (14, -15)], [(6, -16), (18, -19), (30, -14), (29, -6), (20, -3), (10, -8)]):
                q = [(sg * a, b) for a, b in pts]; c = P().poly(q, M['green'][1]); c.poly([q[1], q[2], q[3], ((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2)], M['green'][L], True).seg([q[0], q[3]], 1, M['green'][D], True); s.add(c)
        s.add(P().poly([(-5, -36), (-16, -33), (-21, -22), (-24, -10), (-19, -2), (-16, -9), (-12, -1), (-8, -12)], j[1]).poly([(-21, -22), (-17, -24), (-16, -9), (-19, -2), (-24, -10)], j[D], True))
        for sg in (1, -1):
            c = P(); q = lambda a: [(sg * x, y) for x, y in a]
            for a in ([(6, -32), (9, -41), (17, -48)], [(9, -41), (5, -50)], [(12, -44), (20, -42)]): c.seg(q(a), 3, M['brown'][1])
            s.add(c, *[flower(sg * x, y) for x, y in ((18, -50), (5, -52), (21, -42))])
        s.add(P().poly([(-4, -6), (-2, -6), (-3, 0), (-6, 0)], M['skin'][1]), P().poly([(2, -6), (4, -6), (5, 0), (2, 0)], M['skin'][L]))
        s.add(P().poly([(-7, -14), (7, -14), (13, -5), (10, -2), (6, -4), (3, -1), (-1, -4), (-5, -1), (-8, -4), (-13, -3)], k[1]).poly([(-7, -14), (-3, -14), (-6, -2), (-13, -3)], k[D], True).poly([(4, -14), (7, -14), (13, -5), (9, -3)], k[L], True), P().poly([(-6, -18), (6, -18), (7, -12), (-7, -12)], M['green'][1]).rect(1, -17, 6, -14, M['green'][L], True).rect(-8, -13, 8, -12, M['gold'][1], True), ear(9, -23, 1))
        s.add(eyes(fringe(head(), 'mint'), -4, -24), ear(-9, -23), P().poly([(-12, -32), (0, -34), (12, -32), (12, -30), (0, -32), (-12, -30)], M['gold'][1]), flower(1, -33))
        s.add(*bow(16, -20, 20, 'gold'), arrow(3, -14, 29, 'fire', 'pink'), fist(25, -16), fist(3, -16), flower(16, -41), flower(16, -2)); s.add(spark((-30, -46), (34, -6), (0, -56), mat='green'))
    return s

# ------------------------------------------------------------------ Pip
def hat(mat, tip, brim, band='gold', top=-44, w=11, by=-29):
    m = M[mat]; p = P().poly([(-w, by), (-w + 2, by - 7)] + tip + [(w - 1, by - 7), (w, by)], m[1]); p.poly([(-w, by), (-w + 2, by - 7)] + tip[:len(tip) // 2] + [(-w + 6, by - 6), (-w + 5, by)], m[D], True); p.poly([(w, by), (w - 1, by - 7)] + tip[::-1][:max(2, len(tip) // 3)] + [(w - 6, by - 8), (w - 4, by)], m[L], True)
    p.rect(-w - 1, by - 3, w + 1, by, M[band][1], True).rect(2, by - 3, w - 2, by - 3, M[band][L], True)
    b = P().poly([(-brim, by + 2), (-brim + 4, by - 1), (brim - 4, by - 1), (brim, by + 2), (brim - 5, by + 3), (-brim + 5, by + 3)], m[1]).rect(-brim, by - 1, -5, by + 3, m[D], True).rect(3, by - 1, brim - 5, by, m[L], True); return p, b
def staff(x, y0, y1, mat='brown'): return P().rect(x, y0, x + 2, y1, M[mat][1]).rect(x + 1, y0, x + 2, y1, M[mat][L])
def orb(x, y, r, mat): m = M[mat]; return P().ell(x - r, y - r, x + r, y + r, m[1]).ell(x - r + 1, y - r, x + r, y + r - 3, m[L], True).rect(x, y - r + 2, x + 1, y - r + 3, G['w'])
def star(x, y, r, mat='gold'):
    m = M[mat]; k = r * .38; pts = []
    for i in range(10): a = math.radians(-90 + 36 * i); q = r if i % 2 == 0 else k + .6; pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    return P().poly(pts, m[1]).poly(pts[:3] + [(x, y)], m[L], True)
def robe(mat, w0, w1, trim, bot=0, under=None, belt=True):
    m = M[mat]; p = P().poly([(-w0, -16), (w0, -16), (w1, bot), (-w1, bot)], m[1]).poly([(-w0, -16), (-w0 + 4, -16), (-w1 + 5, bot), (-w1, bot)], m[D], True).poly([(w0 - 2, -16), (w0, -16), (w1, bot), (w1 - 3, bot)], m[L], True)
    if under: p.poly([(-2, -16), (3, -16), (5, bot), (-4, bot)], M[under][1], True)
    p.rect(-w1, bot - 1, w1, bot, M[trim][1], True).rect(-w1, -9, w1, -8, M[trim][1], True) if belt else None; return p
def pip(f):
    s = Sprite()
    if f in (1, 2):
        s.add(*legs('dark', 'brown'))
        if f == 1: s.add(torso('blue', 'gold'), ball(-11, -15, 'blue'), fist(-12, -10))
        else: s.add(robe('cyan', 7, 11, 'gold', -2, 'white'), ball(-13, -16, 'cyan', 6), fist(-14, -10))
        p = head(); n = M['brown']; p.poly([(-12, -30), (12, -30), (12, -24), (9, -26), (6, -24), (3, -26), (0, -23), (-4, -26), (-7, -16), (-12, -16)], n[1], True).rect(-12, -30, -10, -16, n[D], True); s.add(eyes(p, -4, -24))
        if f == 1: s.add(*hat('blue', [(-7, -42), (-13, -46), (-19, -42), (-16, -50), (-6, -51), (3, -45)], 17, w=10)); s.add(staff(13, -17, -3), orb(14, -20, 4, 'cyan'), fist(12, -11))
        else:
            s.add(*hat('blue', [(-6, -45), (-12, -52), (-20, -50), (-23, -44), (-22, -54), (-12, -59), (0, -56), (7, -46)], 19)); s.add(star(1, -40, 5), P().ell(-25, -46, -20, -41, M['gold'][1]).rect(-23, -45, -22, -44, M['gold'][L]))
            s.add(staff(15, -27, 0), P().poly([(12, -31), (15, -24), (18, -24), (21, -31), (22, -26), (19, -21), (14, -21), (11, -26)], M['brown'][1]), orb(16, -31, 5, 'cyan'), fist(14, -13))
    if f == 3:
        s.add(robe('purple', 8, 14, 'gold')); s.add(ball(-15, -17, 'purple', 7)); w = M['white']; s.add(eyes(head(), -4, -25))
        s.add(P().poly([(-12, -28), (-8, -26), (-7, -20), (-1, -18), (7, -18), (10, -21), (12, -28), (13, -16), (8, -8), (3, -2), (-3, -7), (-10, -12), (-13, -18)], w[1]).poly([(3, -17), (10, -20), (12, -24), (12, -16), (6, -9)], w[L], True).poly([(-13, -18), (-12, -28), (-9, -25), (-8, -14), (-3, -7), (-10, -12)], w[D], True), P(False).rect(-6, -27, -1, -26, w[L]).rect(6, -27, 11, -26, w[L]), nose())
        s.add(*hat('purple', [(-6, -48), (-10, -56), (-18, -57), (-25, -52), (-23, -61), (-12, -65), (0, -61), (7, -48)], 21, w=12, by=-31)); g = M['gold']
        c = P(False).ell(-4, -46, 5, -37, g[1]).ell(-1, -47, 8, -38, M['purple'][1]); s.add(c, P().ell(-28, -54, -23, -49, g[1]).rect(-26, -53, -25, -52, g[L]))
        s.add(staff(18, -31, 0, 'gold'), P().ell(12, -45, 26, -31, g[1]).ell(14, -45, 26, -36, g[L], True), orb(19, -38, 5, 'purple'), fist(17, -15))
        c = M['cream']; n = M['brown']; s.add(P().poly([(-27, -19), (-19, -16), (-11, -19), (-11, -9), (-19, -6), (-27, -9)], n[1]).poly([(-25, -20), (-19, -17), (-13, -20), (-13, -11), (-19, -8), (-25, -11)], c[L]).rect(-19, -17, -19, -8, c[D]).seg([(-24, -16), (-21, -15)], 1, c[D]).seg([(-17, -15), (-14, -16)], 1, c[D]), fist(-21, -7))
    if f == 4:
        n, c, g = M['night'], M['cyan'], M['gold']
        ring = [(26 * math.cos(math.radians(a)), -5 + 5 * math.sin(math.radians(a))) for a in range(0, 361, 15)]; s.add(P().seg(ring[12:], 2, g[1]))
        p = robe('night', 9, 16, 'gold', 5, belt=False); s.add(p, star(-8, 0, 3), star(9, 0, 3)); s.add(P().poly([(-13, -30), (-19, -22), (-23, -10), (-17, -14), (-14, -6), (-9, -14)], c[D]), ball(-17, -19, 'night', 8), ball(9, -19, 'night', 8)); s.add(eyes(head(), -4, -25))
        s.add(P().poly([(-13, -29), (-8, -26), (-7, -20), (-1, -18), (7, -18), (10, -21), (13, -29), (15, -16), (9, -9), (4, -5), (-3, -8), (-11, -11), (-15, -17)], c[1]).poly([(3, -17), (10, -20), (13, -26), (13, -16), (7, -9), (4, -6)], c[L], True).poly([(-15, -17), (-13, -29), (-9, -25), (-9, -14), (-3, -8), (-11, -11)], c[D], True), P(False).rect(-6, -27, -1, -26, c[L]).rect(6, -27, 11, -26, c[L]), nose())
        s.add(*hat('night', [(-7, -46), (-11, -54), (-18, -57), (-25, -54), (-29, -48), (-28, -59), (-19, -65), (-7, -65), (4, -59), (9, -47)], 24, w=14, by=-31)); s.add(star(1, -43, 6), star(-29, -46, 6))
        s.add(P().seg(ring[:13], 3, g[1]).seg(ring[1:6], 1, g[L], True), orb(-20, -2, 4, 'pink'), orb(6, 0, 3, 'cyan'))
        s.add(staff(25, -32, 4, 'gold')); q = P().ell(15, -52, 37, -30, g[1]).ell(19, -52, 37, -38, g[L], True).ell(18, -49, 34, -33, None); s.add(q); s.add(P().poly([(26, -48), (28, -43), (33, -41), (28, -39), (26, -34), (24, -39), (19, -41), (24, -43)], c[1]).ell(24, -43, 28, -39, G['w']), fist(24, -17)); s.add(spark((-26, -34), (38, -20), (14, -62), mat='cyan'))
    return s

HEROES = [('knight', rowan), ('axe', brunn), ('blade', nyx), ('bow', fern), ('mage', pip)]
FLOAT = {('blade', 4): 4, ('bow', 4): 0, ('mage', 4): 5}
