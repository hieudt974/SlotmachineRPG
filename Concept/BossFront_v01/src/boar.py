"""Redthorn Boar, front view"""
from kit import L, soft
FUR, HI = 'Nnm', 'Nnmm'
HEAD = """
.nnn........
nmmmn.nnnmmm
nSSmnnnnmmmm
NnSSnnnnmmmm
.NnnnnnnmmmN
..kkknnnnnnN
..kkkkknnnnn
..nkyykkknnN
..nkyyyykknN
.w.kkyyyyknN
ww.nkkkkknnn
www.NnnnnSSS
wvww.NnnSsss
.wvwwwNSssss
.vwvwwNSskks
..vvwwNSskks
...vvNNSssss
.....NNSSSSS
......NNkkkk
.......NNNNN
"""
CROWN = """
..Y....Y
y.YY..YY
yyYYYYYY
yyyYYYYY
yyy66666
lyyyy666
lyyyyyyr
.yyyyyrq
..yyyyyr
...YYYYY
"""
FIST = """
.nmmmm.
nmmmmmm
nmnmnmm
NnNnNnm
.NNNNN.
"""
def arm(sh, el, ha, big=1.):
    """Upper arm, forearm with the studded bracer, fist"""
    a = L().ell(*sh, 6 * big, 5.6 * big, HI).limb(sh, el, 4.8 * big, 4.2 * big, FUR); b = L().limb(el, ha, 4.2 * big, 4 * big, FUR)
    t = .45; c = (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t); e = (el[0] + (ha[0] - el[0]) * .78, el[1] + (ha[1] - el[1]) * .78)
    g = {k: v for k, v in L().limb(c, e, 4.3 * big, 4.3 * big, 'zZZ').items()}; b.update({k: v for k, v in g.items()})
    m = ((c[0] + e[0]) / 2, (c[1] + e[1]) / 2)
    for d in (-2, 1): b[round(m[0] + d), round(m[1] + (d > 0) * 0)] = 'y'
    return a, b
def fist(x, y): return L().map(FIST, round(x) - 3, round(y) - 2)
def hoof(x, y, near=0):
    """near: 1 = the foot stepping at the player, seen from the front and larger"""
    r = 4.4 + near * .8; f = L().ell(x, y - 2, r, 3 + near * .7, 'zZZ'); [f.__setitem__((round(x), round(y) + k), 'k') for k in (-1 , 0)]; return f
def mane(cx, cy, sw=0, up=0):
    m = L(); T = [(-10, 0, -22, -5, 5, 3), (10, 0, 22, -5, 5, -3), (-9, -4, -20, -13 - up, 5.4, 3), (9, -4, 20, -13 - up, 5.4, -3), (-6, -6, -14, -21 - up, 5.6, 3), (7, -6, 15, -20 - up, 5.6, -3), (-2, -8, -6, -27 - up, 5.4, 3), (4, -7, 7, -25 - up, 5.4, -3), (1, -7, 1, -20 - up, 4.6, 2)]
    for a, b, c, d, w, k in T: m.tuft((cx + a, cy + b), (cx + c + sw, cy + d), w, 'Rrrq', k)
    return m
def cape(y, fl, sw=0):
    """fl: how far it flies out on both sides"""
    c = L()
    for s in (-1, 1):
        X = lambda x: s * x + sw * .5
        o = [(s * 6, y), (X(17 + fl), y - 2 - fl * .8), (X(21 + fl), y + 4 - fl * .9), (X(20 + fl), y + 13 - fl * .7), (X(14 + fl * .5), y + 18 - fl * .5), (s * 6, y + 18)]
        c.poly(o, 'r')
        for x, yy in list(c):
            if s * x > 0 and (yy - y) * .5 + abs(x) * .9 < 17 + fl * .45: c[x, yy] = 'R'
    for p in list(c):
        if (p[0] + (1 if p[0] > 0 else -1), p[1]) not in c or (p[0], p[1] + 1) not in c: c[p] = 'y'
    return c
def boar(ly=0, ry=0, bob=0, hx=0, hy=0, sw=0, up=0, fl=0, L_=None, R_=None, back=(), front=(), wide=0, near=(0, 0)):
    """ly ry: how far each foot is towards the player (+) or away (-); L_ R_: (elbow, hand) of the arms, screen left and right"""
    b = bob; parts = [cape(-24 + b, fl, sw), mane(hx, -21 + b + hy, sw, up)] + list(back)
    for s, f, n in ((-1, ly, near[0]), (1, ry, near[1])):
        x = s * (8 + wide); parts += [L().limb((s * 6, -10 + b), (x, -5 + f), 5, 4.2, FUR), hoof(x, f, n)]
    t = L().ell(0, -15 + b, 12.4, 9, HI); t.ell(0, -13 + b, 7, 6, 'nmm')
    for x in range(-14, 15):
        y = round(-9.5 + b + 2.2 * (1 - (x / 12) ** 2)) 
        for k, c in ((0, 'N'), (1, '7'), (2, 'N')):
            if (x, y + k) in t: t[x, y + k] = c
    parts.append(t); parts.append(L().ell(0, -6 + b, 3, 2.6, 'Yyl'))
    A = [arm((s * 14, -21 + b), *h) for s, h in ((-1, L_), (1, R_))]
    for a in A: parts.append(a[0])
    fl_ = L().tuft((-9, -17 + b), (0, -11 + b), 3, 'Rr'), L().tuft((9, -17 + b), (0, -11 + b), 3, 'rrq')
    parts += [L({**fl_[0], **fl_[1]})]
    H = L().sym(HEAD, -31 + b + hy, hx); K = L().sym(CROWN, -37 + b + hy, hx)
    return dict(parts=parts, arms=A, head=[H, K])
def shaft(p, q): return L().limb(p, q, 1.5, 1.5, 'nmi')
WOOD = ('7nm', 'mLE'); BANDS = lambda a, b: [(a, a + 2.6, 'Ggh'), (b, b + 2.6, 'Ggh')]
def log(p, q, R=7): return L().log(p, q, R, '7nm', 'mLE', BANDS(.8, ((q[0]-p[0])**2 + (q[1]-p[1])**2) ** .5 - 3.6))
def walk(i):
    """0 1 2 3: screen-left foot forward, pass, screen-right foot forward, pass"""
    st = (1, 0, -1, 0)[i]; bob = (1, -1, 1, -1)[i]; k = st
    d = boar(ly=2 * k, ry=-2 * k, near=(max(0, k), max(0, -k)), bob=bob, hx=-k, sw=-k * 2, fl=abs(k), L_=((-19, -14 + bob), (-14 + k, -7 + bob + k)), R_=((19, -15 + bob), (15, -10 + bob - k)))
    h = (15, -10 + bob - k); w = [shaft((9, -5 + bob), (25, -23 + bob)), log((20, -33 + bob), (29, -24 + bob), 6.6)]
    return d['parts'] + [d['arms'][0][1], fist(-14 + k, -6 + bob + k)] + d['head'] + w + [d['arms'][1][1], fist(*h)]
def windup():
    d = boar(bob=-3, hy=1, up=-1, fl=4, wide=2, L_=((-17, -31), (-7, -43)), R_=((17, -31), (7, -43)))
    w = [shaft((0, -38), (0, -50)), log((0, -62), (0, -51), 9)]
    return d['parts'] + d['head'][:1] + [a[1] for a in d['arms']] + w + [d['head'][1], fist(-6, -43), fist(6, -43)]
def strike():
    d = boar(bob=4, hy=2, up=3, fl=8, wide=4, L_=((-19, -9), (-6, -4)), R_=((19, -9), (6, -4)))
    w = [log((0, -1), (0, 10), 9)]
    return d['parts'] + d['head'] + [a[1] for a in d['arms']] + w + [fist(-6, -3), fist(6, -3)]
