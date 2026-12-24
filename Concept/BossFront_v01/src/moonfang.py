"""Moonfang, front view"""
from kit import L, soft
FU, HA = 'Qvvw', 'KKQQ'
HEAD = """
....vvvvvvv
..vvvvvvwww
.vvvvvvvwww
QvvvvvvvwvQ
kkkkvvvvwvQ
kkkkkkvvvvQ
kxxkkkkvvvQ
.kxxxxkkvvv
.QkkxxxkQvv
.QQkkkkkQvw
.QQQvvvQvvw
..QQQvvQvww
...QQvvQvww
....QvvQwkk
....QQvQkkk
....QQvvvkk
.....QkvvvK
.....QkkkkK
.....QwkwkK
......wrrrr
......QQQQQ
"""
EAR = """
v.....
vv....
vQv...
vKQv..
vKKQv.
vKKKQv
.vKKQv
.vvKvv
..vvvv
"""
MOON = """
.yy.....
yyy.....
yyl.....
yyl.....
Yyyy....
YyyyylYy
.Yyyyyyl
..YYyyyy
....YYYY
"""
def claws(l, x, y, dx=0, ln=3, n=(-4, -1, 2, 5)):
    """Four curved nails in front of a paw"""
    out = L()
    for i, c in enumerate(n):
        for j in range(ln): out[round(x + c + dx * j / ln), y + j] = 'E' if j < ln - 1 else 'w'
        if ln > 3: out[round(x + c + dx / ln) - 1, y] = 'L'; out[round(x + c), y] = 'E'
    return out
def arm(sh, el, ha):
    a = L().ell(*sh, 7, 6.4, FU).limb(sh, el, 5.6, 4.6, FU); b = L()
    s = -1 if el[0] < 0 else 1
    b.tuft((el[0], el[1]), (el[0] + s * 6, el[1] - 4), 2.8, 'Qv').tuft((el[0], el[1] + 2), (el[0] + s * 6, el[1] + 2), 2.6, 'Qv')
    b.limb(el, ha, 4.4, 4.2, FU); return a, b
def paw(p, x, y, big=0):
    """grown onto the forearm p, so no line at the wrist"""
    p.ell(x, y, 5.6 + big, 4.4 + big * .6, FU)
    for d in (-3, 0, 3): p[round(x) + d, round(y + 2 + big)] = 'Q'; p[round(x) + d, round(y + 3 + big * .8)] = 'Q'
    return p
def foot(x, y, near=0):
    f = L().ell(x, y - 2.4, 5 + near * .8, 3 + near * .7, FU); c = claws(None, round(x), y - 1, 0, 2, (-4, -1, 1, 4)); return [f, c]
def mane(hx, y, sw=0, up=0):
    m = L()
    T = [(-8, 9, -19, 15, 5, 3), (8, 9, 19, 15, 5, -3), (-10, 5, -24, 8, 5.4, 3), (10, 5, 24, 8, 5.4, -3), (-10, 1, -26, -2, 5.6, 3), (10, 1, 26, -2, 5.6, -3), (-9, -3, -23, -12 - up, 6, 3), (9, -3, 23, -12 - up, 6, -3), (-6, -5, -16, -20 - up, 6, 3), (7, -5, 17, -20 - up, 6, -3), (-2, -6, -7, -25 - up, 5.8, 3), (4, -6, 8, -24 - up, 5.8, -3), (0, -6, 1, -19 - up, 5, 2)]
    for a, b, c, d, w, k in T: m.tuft((hx + a, y + b), (hx + c + sw, y + d), w, HA, k)
    for a, b, c, d, w, k in [(-7, 4, -17, 5, 3.6, 2), (7, 4, 17, 5, 3.6, -2), (-7, -1, -17, -6, 4, 2), (7, -1, 17, -6, 4, -2), (-4, -4, -11, -14, 4, 2), (5, -4, 12, -14, 4, -2), (0, -4, -2, -17, 4, 1)]: m.tuft((hx + a, y + b), (hx + c + sw * .5, y + d), w, 'KQQv', k)
    return m
def tail(b, sw=0):
    """Swings out behind the hip and curls up beside the mane, white at the tip"""
    P = [(6, -10), (21, -12), (31, -22), (30, -34), (36, -44)]; P = [(x + sw * i * .7, y + b) for i, (x, y) in enumerate(P)]; t = L(); R = [4, 6, 6.4, 5, .6]
    t.tuft(P[2], (P[2][0] - 9, P[2][1] - 9), 3.4, 'KQv', 2)
    for i, c in enumerate(('KQQv', 'KQvv', 'Qvvw', 'Qvww')): t.limb(P[i], P[i + 1], R[i], R[i + 1], c)
    t.tuft((P[2][0] + 3, P[2][1]), (P[2][0] + 9, P[2][1] - 7), 3, 'Qvw', -2); return t
def kilt(b, fl=0):
    k = L()
    for x, h in ((-9, -3), (9, -3), (-5, -1), (5, -1), (0, 1)): k.tuft((x, -9 + b), (x * 1.2, h + b), 3.2, 'Yyyl')
    for x in range(-11, 12):
        for y, c in ((-11, 'Y'), (-10, 'y'), (-9, 'y')): k[x, y + round(b)] = 'l' if y == -10 and x % 4 == 0 else c
    return k
def moon(ly=0, ry=0, bob=0, hx=0, hy=0, sw=0, up=0, L_=None, R_=None, wide=0, near=(0, 0)):
    b = bob; parts = [tail(b, sw), mane(hx, -24 + b + hy, sw, up)]
    for s, f, n in ((-1, ly, near[0]), (1, ry, near[1])):
        x = s * (8 + wide); parts += [L().limb((s * 6, -9 + b), (x, -5 + f), 5.2, 4, FU)] + foot(x, f, n)
    t = L().ell(0, -16 + b, 11.5, 8.6, FU); parts += [t, kilt(b)]
    A = [arm((s * 15, -21 + b), *h) for s, h in ((-1, L_), (1, R_))]
    for a in A: parts.append(a[0])
    ruff = L()
    for a, c, d in ((-8, -13, -15), (8, 13, -15), (-5, -7, -11), (5, 7, -11), (0, 0, -9)): ruff.tuft((hx + a, -21 + b + hy), (hx + c, d + b + hy), 3.8, 'KQQv')
    parts.append(ruff); H = L().sym(HEAD, -35 + b + hy, hx); M = L().sym(MOON, -42 + b + hy, hx); E = [L().map(EAR, hx - 13, -42 + b + hy), L().map(EAR, hx + 8, -42 + b + hy, None, True)]
    return dict(parts=parts, arms=A, head=E + [H, M])
def walk(i):
    k = (1, 0, -1, 0)[i]; bob = (1, -1, 1, -1)[i]
    a, c = (-15 + k, -7 + bob - 2 * k), (15 + k, -7 + bob + 2 * k)
    d = moon(ly=2 * k, ry=-2 * k, near=(max(0, k), max(0, -k)), bob=bob, hx=-k, sw=-k * 2, L_=((-21, -13 + bob), a), R_=((21, -13 + bob), c))
    return d['parts'] + d['head'] + [paw(d['arms'][0][1], *a), claws(None, a[0], a[1] + 3), paw(d['arms'][1][1], *c), claws(None, c[0] - 1, c[1] + 3)]
def windup():
    a, c = (-24, -38), (24, -38); d = moon(bob=-2, hy=1, up=3, wide=2, sw=1, L_=((-25, -25), a), R_=((25, -25), c)); q = []
    for p, f in ((a, d['arms'][0][1]), (c, d['arms'][1][1])): q += [claws(None, p[0], p[1] - 9, 0, 5), paw(f, *p, .6)]
    return d['parts'] + q + d['head']
def strike():
    a, c = (-13, 3), (13, 3); d = moon(bob=4, hy=3, up=2, wide=4, sw=-1, L_=((-22, -9), a), R_=((22, -9), c)); q = []
    for p, dx, f in ((a, 2, d['arms'][0][1]), (c, -2, d['arms'][1][1])): q += [paw(f, *p, 1), claws(None, p[0] - (p[0] > 0), p[1] + 3, dx, 5)]
    return d['parts'] + d['head'] + q
