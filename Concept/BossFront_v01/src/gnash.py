"""Gnash the Maw, front view"""
from kit import L, soft
SK, CO, GO = 'Ddf', 'Bbbc', 'Yyyl'
HEAD = """
..DddddddD
.Ddddddddd
.kkkkddddD
.kkkkkkddd
.dkyykkkdd
.dkyyyykkD
.Ddkkyykkd
..Ddkkkkdf
..Dddddddf
...DdddFff
...Dddddff
...Dddddff
..DddddFff
..Ddddddff
..DdDkkdff
..Dddkkddd
..wDddwddw
..wwDwwwdw
...FwFFwFF
....FFFFFF
"""
HAT = """
........BBBBB
......BBBbbbb
.....BBbbbbbb
YY..BBbbbbbbb
YyyBBbbbbbbbb
ByyyBbbbbbbww
BBbyyybbbbwww
.BBbbyyybbwkw
..BBbbbyyywkw
...BBbbbbyyww
....BBBbbbyyw
.......BBbbyy
"""
EP = """
..yyyy..
.yyylll.
Yyyyylly
YyyyyyyY
YlYlYlYl
.yYyYyYy
"""
FIST = """
.dfff.
ddffff
dfdfdf
DdDdDd
.DDDD.
"""
def arm(sh, el, ha):
    a = L().limb(sh, el, 5, 5, CO); b = L().limb(el, ha, 4.8, 4.2, CO)
    c = lambda t: (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t); b.update(L().limb(c(.62), c(.95), 4.7, 4.7, GO)); return a, b
def fist(x, y): return L().map(FIST, round(x) - 3, round(y) - 2)
def boot(x, y, near=0): return L().ell(x, y - 2.2, 4.4 + near * .7, 3.4 + near * .7, 'Nnnm').ell(x, y - .3, 3.6 + near * .7, 1.2, 'N')
def tail(sw=0, b=0):
    P = [(-6, -10), (-18, -12), (-25, -22), (-23, -33), (-29, -40)]; P = [(x + sw * i / 4, y + b) for i, (x, y) in enumerate(P)]; t = L(); R = [6, 6, 5, 3.4, .7]
    for i in range(4): t.limb(P[i], P[i + 1], R[i], R[i + 1], SK)
    for i in (1, 2):                                                           # belly plates on the inner side of the curl
        for k in (0, .34, .67):
            x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k; r = R[i] + (R[i + 1] - R[i]) * k
            for d in range(round(r * .1), 9):
                for e in (0, 1):
                    p = (round(x) + d, round(y) - e)
                    if p in t: t[p] = 'Ff'[e]
    return t
def plume(hx, y, sw=0):
    p = L()
    for a, b, w, k in (((-3, 0), (-15, -4), 3.6, -3), ((-2, -2), (-13, -11), 4, -3), ((0, -1), (-5, -15), 4, -3)): p.tuft((hx + a[0], y + a[1]), (hx + b[0] + sw, y + b[1]), w, 'Rrrq', k)
    return p
def coat(b, fl, sw=0):
    c = L()
    for s in (-1, 1):
        c.poly([(s * 5, -20 + b), (s * 13, -19 + b), (s * (16 + fl) + sw, -5 + b - fl * .5), (s * (12 + fl * .6) + sw, -2 + b), (s * 6, -4 + b)], 'Bb'[s > 0])
    for p in list(c):
        if (p[0], p[1] + 1) not in c: c[p] = 'y'
    return c
def anchor(p, q, up=False):
    """Stock and ring at p, flukes at q"""
    dx, dy = q[0] - p[0], q[1] - p[1]; n = (dx * dx + dy * dy) ** .5; u, v = dx / n, dy / n; X = lambda t, w: (p[0] + u * t - v * w, p[1] + v * t + u * w); a = L()
    a.limb(X(0, 0), X(n, 0), 1.9, 2.2, 'Ggh')
    K = [(n - 9, 12.5), (n - 4, 9.6), (n - .5, 5), (n + .5, 0)]
    for s in (-1, 1):
        Q = [X(t, w * s) for t, w in K]; R = [1.1, 2.1, 2.7, 3]
        for i in range(3): a.limb(Q[i], Q[i + 1], R[i], R[i + 1], 'gghh')
        a.poly([X(n - 12, 13.4 * s), X(n - 4.5, 13.2 * s), X(n - 5.5, 6.6 * s)], 'h' if (X(0, s)[0] > X(0, 0)[0]) else 'g')
    e = X(n - 1, 0); a[round(e[0]), round(e[1])] = 'w'; return a
def ring(p):
    r = L().ell(p[0], p[1], 3, 3, 'ggh'); [r.pop((round(p[0]) + i, round(p[1]) + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1)]; return r
def gnash(ly=0, ry=0, bob=0, hx=0, hy=0, sw=0, fl=0, L_=None, R_=None, wide=0, near=(0, 0)):
    b = bob; parts = [tail(sw, b), coat(b, fl, sw)]
    for s, f, n in ((-1, ly, near[0]), (1, ry, near[1])):
        x = s * (7 + wide); parts += [L().limb((s * 5, -9 + b), (x, -5 + f), 4.4, 3.8, 'zZZ'), boot(x, f, n)]
    t = L().ell(0, -14 + b, 11.5, 9, CO)
    for y in range(-24, -3):                                                    # shirt, sash
        w = 5 - (y + 24) * .1
        for x in range(-12, 13):
            if (x, y + b) not in t: continue
            if abs(x) <= w: t[x, y + b] = 'V' if x < -2 else 'v'
            elif abs(x) <= w + 1.2: t[x, y + b] = 'y'
            if -11 <= y - (1 - abs(x) / 9) <= -7: t[x, y + b] = 'Rrrq'[0 if x < -6 else 1 if x < 5 else 3]
    bk = L().ell(0, -8 + b, 3.4, 2.9, 'Yyl'); [bk.__setitem__((x, y + round(b)), 'R') for x in (-1, 0, 1) for y in (-8,)]
    parts += [t, bk]; A = [arm((s * 14, -20 + b), *h) for s, h in ((-1, L_), (1, R_))]
    for a in A: parts.append(a[0])
    ep = [L().map(EP, -20 + 1, -26 + b), L().map(EP, 12, -26 + b, None, True)]
    H = L().sym(HEAD, -29 + b + hy, hx); T = L().sym(HAT, -38 + b + hy, hx)
    return dict(parts=parts, arms=A, ep=ep, head=[H, plume(hx - 1, -36 + b + hy, sw), T])
def walk(i):
    k = (1, 0, -1, 0)[i]; bob = (1, -1, 1, -1)[i]; h = (18, -11 + bob - k)
    d = gnash(ly=2 * k, ry=-2 * k, near=(max(0, k), max(0, -k)), bob=bob, hx=-k, sw=-2 * k, fl=abs(k) * 2, L_=((-19, -13 + bob), (-16 + k, -6 + bob + k)), R_=((20, -16 + bob), h))
    return d['parts'] + d['ep'] + [d['arms'][0][1], fist(-16 + k, -4 + bob + k)] + d['head'] + [ring((17, -16 + bob - k)), anchor((18, -13 + bob - k), (25, 3 - k)), d['arms'][1][1], fist(*h)]
def windup():
    d = gnash(bob=-3, hy=1, fl=4, wide=2, sw=1, L_=((-18, -30), (-5, -42)), R_=((18, -30), (5, -42)))
    return d['parts'] + d['ep'] + d['head'][:2] + [a[1] for a in d['arms']] + [anchor((0, -40), (0, -65))] + d['head'][2:] + [fist(-4, -42), fist(4, -44)]
def strike():
    d = gnash(bob=4, hy=2, fl=8, wide=4, sw=-1, L_=((-19, -9), (-5, -3)), R_=((19, -9), (5, -3)))
    return d['parts'] + d['ep'] + d['head'] + [a[1] for a in d['arms']] + [anchor((0, -4), (0, 15)), fist(-4, -3), fist(4, -3)]
