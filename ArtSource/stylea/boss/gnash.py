"""Gnash the Maw: anchor held by its ring at his side; attack = winds up over one shoulder and sweeps it in a wide arc along the ground"""
from kit import L, cast, glow, merge, puff, star, ringfx, disc
SK, CO, GO = 'Ddf', 'Bbbc', 'Yyyl'
HEAD = """
...dddddddd
.Ddffdddddd
DdkkkkddddD
Dkkkkkkdddd
.kyykkkkddf
.kylyykkDdf
.DkkyyykDdf
..DkkkkdDff
..DDddddDff
...Ddddddff
..wDdddddff
...DdddddFf
..wDddddffF
..DdddddffF
..Ddfkkdffd
..Dddkkddfd
..Ddddddddf
..DwDDwDdwd
..kwkkwkkwk
..RrkrrkrrR
..kwFkwFkFF
...FFwFFwFF
....fFFFFFF
"""
HAT = """
..........BBBB
.......BBBbbbb
.....BBbbbbbbb
....Bbbbbbbbbb
yy.Bbbbbbbbbbb
yyyBbbbbbbbwww
ByyyBbbbbbwwww
BByyyBbbbbwkkw
.BBbyyyBbbwkkw
..BBbbyyyBbwwk
...BBbbbyyyBww
.....BBbbbyyyw
........BBBbyy
..........BBBb
"""
EP = """
...yyyy..
.yylllyy.
yyylllyyy
Yyyyyyyyy
YYyyyyyYY
yYyYyYyYy
yYyYyYyYy
.Y.Y.Y.Y.
"""
FIST = """
.dfff.
dffffd
fdfdfd
fdfdfd
DfDfDd
.D.D.D
"""
def arm(sh, el, ha):
    a = L().limb(sh, el, 5.4, 5, CO); a.marks([(sh[0] - 2, sh[1] + 4), (el[0] - 1, el[1] - 2)], 'B'); b = L().limb(el, ha, 5, 4.4, CO)
    P = lambda t: (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t); b.update(L().limb(P(.58), P(.92), 5.1, 5.1, GO)); q = P(.76)
    for d in (-1, 2):
        if (round(q[0]) + d, round(q[1])) in b: b[round(q[0]) + d, round(q[1])] = 'Y'
    return cast(a), cast(b)
def fist(x, y): return cast(L().map(FIST, round(x) - 3, round(y) - 3), 0, 1)
def boot(x, y, near=0):
    f = L().ell(x, y - 2.4, 4.6 + near * .8, 3.6 + near * .8, 'Nnnm').ell(x, y - .2, 4 + near * .8, 1.3, 'N'); f.marks([(x - 1, y - 4)], 'i', ((0, 0), (1, 0), (2, 0))); return f
def leg(hip, x, y, near=0): return [L().limb(hip, (x, y - 5), 4.6, 4.2, 'zZZ'), cast(L().limb((x - 3, y - 6), (x + 3, y - 6), 1.7, 1.7, 'nm'), 0, 1), boot(x, y, near)]
def tail(sw=0, b=0, lift=0):
    P = [(-5, -9), (-17, -9), (-26, -17), (-27, -29), (-20, -37), (-24, -45)]; P = [(x + sw * i / 4, y + b - lift * i / 5) for i, (x, y) in enumerate(P)]; t = L(); R = [6, 6.4, 6, 4.8, 3.4, .7]; belly = L()
    for i in range(5): t.limb(P[i], P[i + 1], R[i], R[i + 1], SK); belly.limb((P[i][0] + R[i] * .5, P[i][1] - R[i] * .2), (P[i + 1][0] + R[i + 1] * .5, P[i + 1][1] - R[i + 1] * .1), R[i] * .42, R[i + 1] * .42, 'F')
    for p in belly:
        if p in t and p[1] < -12 + b: t[p] = 'f' if p[1] % 3 == 0 else 'F'
    for i in range(1, 5):                                                       # back scutes
        for k in (.1, .55): x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k; r = R[i] + (R[i + 1] - R[i]) * k; t.tuft((x - r * .7, y + r * .3), (x - r - 2.6, y - .5), 1.8, 'Dd')
    return t
def plume(hx, y, sw=0):
    p = L()
    for a, b, w, k in (((-4, 1), (-20, -2), 3.8, -4), ((-3, -1), (-19, -10), 4.4, -4), ((-1, -2), (-12, -17), 4.6, -4), ((1, -1), (-3, -20), 4, -4)): p.tuft((hx + a[0], y + a[1]), (hx + b[0] + sw, y + b[1]), w, 'RRrq', k)
    return p
def coat(b, fl, sw=0):
    c = L()
    for s in (-1, 1):
        c.poly([(s * 5, -20 + b), (s * 13, -19 + b), (s * (17 + fl) + sw, -6 + b - fl * .5), (s * (18 + fl) + sw, -1 + b - fl * .5), (s * (12 + fl * .6) + sw, -1 + b), (s * 6, -4 + b)], 'Bb'[s > 0])
    c.recol(lambda x, y, k: 'B' if int(abs(x - sw * .5) - (y - b) * .3) % 6 == 0 else None)
    for p in list(c):
        if (p[0], p[1] + 1) not in c: c[p] = 'y'; 
        elif (p[0], p[1] + 2) not in c: c[p] = 'Y'
    return c
def torso(b, dx=0):
    t = L().ell(dx, -14 + b, 11.8, 9.2, CO)
    for y in range(-24, -3):
        w = 5.4 - (y + 24) * .12
        for x in range(-12, 13):
            p = (x + round(dx), y + round(b))
            if p not in t: continue
            if abs(x) <= w: t[p] = 'V' if x < -2 or (x == 0) else 'v'
            elif abs(x) <= w + 1.3: t[p] = 'Yy'[x > 0]
            elif abs(x) > w + 2.5 and abs(x) < w + 4 and y in (-17, -13): t[p] = 'l'
            if -11 <= y - (1 - abs(x) / 9) <= -7: t[p] = 'Rrrq'[0 if x < -6 else 1 if x < 5 else 3]
    k = L()
    for x in range(-4, 5):
        for y in range(-11, -5):
            if x in (-4, 4) or y in (-11, -6): k[x + round(dx), y + round(b)] = 'l' if x > 2 or y == -11 else 'y'
            else: k[x + round(dx), y + round(b)] = 'r'
    s = L().tuft((dx + 7, -7 + b), (dx + 9, 0 + b), 2.2, 'Rrq'); return [cast(s), t, cast(k, 0, 1)]
def anchor(p, q, K=1.):
    """Ring at p, flukes at q"""
    dx, dy = q[0] - p[0], q[1] - p[1]; n = (dx * dx + dy * dy) ** .5; u, v = dx / n, dy / n; X = lambda t, w: (p[0] + u * t - v * w, p[1] + v * t + u * w); a = L()
    a.limb(X(0, 0), X(n, 0), 1.8, 2.4, 'Ggh'); a.limb(X(4, -6), X(4, 6), 1.5, 1.5, 'mLE' if 0 else 'Ggh')
    Q = [(n - 9 * K, 12.5 * K), (n - 4 * K, 9.8 * K), (n - .5, 5.4 * K), (n + .8, 0)]; R = [1.1, 2.2, 2.9, 3.4]
    for s in (-1, 1):
        for i in range(3): a.limb(X(Q[i][0], Q[i][1] * s), X(Q[i + 1][0], Q[i + 1][1] * s), R[i], R[i + 1], 'Gggh')
        a.poly([X(n - 13 * K, 13.4 * K * s), X(n - 5 * K, 14.6 * K * s), X(n - 7.5 * K, 8.4 * K * s)], 'h' if X(0, s)[0] > X(0, 0)[0] else 'g')
    for t, w in ((n - 1, 0), (n - 2, 1), (n - 8, 0)): e = X(t, w); a[round(e[0]), round(e[1])] = 'w'
    r = L().ell(*X(-2.5, 0), 3.4, 3.4, 'Ggh'); c = X(-2.5, 0); [r.pop((round(c[0]) + i, round(c[1]) + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1)]; return [r, cast(a)]
def head(hx, y, sw=0):
    h = cast(L().sym(HEAD, y, hx), 0, 3); h.recol(lambda a, b, c: 'D' if c == 'd' and a - hx < -7 else 'f' if c == 'd' and a - hx > 6 and b < y + 14 else None)
    t = L().sym(HAT, y - 10, hx); t.recol(lambda a, b, c: 'c' if c == 'b' and a - hx > 1 and b < y - 5 and (a - hx) + (b - y + 10) * 1.2 < 13 and b > y - 9 else 'Y' if c == 'y' and a - hx < -9 else 'l' if c == 'y' and a - hx > 9 else None)
    return [h, plume(hx - 2, y - 7, sw), cast(t, 0, 1)]
def body(b=0, sw=0, fl=0, lift=0, feet=((-7, 0, 0), (7, 0, 0)), dx=0):
    P = [tail(sw, b, lift), coat(b, fl, sw)]
    for s, (x, y, n) in zip((-1, 1), feet): P += leg((s * 5, -9 + b), x, y, n)
    return P + torso(b, dx)
def ep(b, dl=(0, 0), dr=(0, 0)): return [cast(L().map(EP, -21 + dl[0], round(-27 + b) + dl[1]), 0, 2), cast(L().map(EP, 13 + dr[0], round(-27 + b) + dr[1], None, True), 0, 2)]
def pose(k, b, sw):
    m = lambda x, y: (x, y + b)
    A, B = arm(m(-14, -20), m(-20, -13), m(-16 + k, -5 + k)), arm(m(14, -20), m(22, -17), m(20, -10 - k))
    P = body(b, sw, abs(k) * 2, 0, ((-7, 2 * k, max(0, k)), (7, -2 * k, max(0, -k))))
    return P + [A[0], B[0]] + ep(b) + [A[1], fist(-16 + k, -4 + b + k)] + head(-k, -29 + b, sw) + anchor(m(21, -9 - k), (31, 8 - k), .92) + [B[1], fist(20, -10 + b - k)]
def walk(i): k = (1, 0, -1, 0)[i]; return pose(k, (1, -1, 1, -1)[i], -2 * k)
def idle(i): return pose(0, (0, 0, 1, 1, 1, 0)[i], (0, 1, 1, 0, -1, -1)[i])
SH = (0, 0, 21, 4)
def basic(F):
    """A short swing of the anchor in front of him"""
    return [(F[0]['parts'], []), (F[2]['parts'], []), (F[3]['parts'], [disc(0, -10, 38, 30, 0, 100, 2, 8, WA)]), (F[4]['parts'], [disc(0, -8, 40, 32, 30, 175, 1, 6, WA)]), (F[5]['parts'], []), (pose(0, 1, 1), [])]
WA = 'TTtaw'
def attack():
    F = []
    def f(P, fx, ms, dy=0, hit=0, name=''): F.append(dict(parts=P, fx=fx, ms=ms, dy=dy, hit=hit, shadow=SH, name=name))
    def wind(k):                                                               # over the right shoulder, the free hand out in front
        b = 1; A, B = arm((-13, -20), (-20, -14), (-13, -4)), arm((15, -21), (25, -18), (21, -28 - k)); P = body(b, 3, 3, 2, ((-9, 2, .6), (9, -2, 0)), 1)
        return anchor((20, -27 - k), (39 + k, -45 - k), .95) + P + [B[0], A[0]] + ep(b) + head(3, -29 + b, 3) + [B[1], A[1], fist(21, -29 - k), fist(-13, -3)]
    f(wind(0), [], 200, 0, 0, 'Vác neo qua vai'); f(wind(1), [star(40, -47, 6, 'taw')], 300)
    b = 3; A, B = arm((-14, -19), (-22, -14), (-20, -5)), arm((15, -20), (24, -16), (26, -7))                              # right
    P = body(b, -3, 5, 0, ((-9, 1, .3), (9, 0, 0)), 1) + [B[0], A[0]] + ep(b) + head(2, -29 + b, -3) + [A[1], fist(-20, -4)] + anchor((26, -6), (45, 5), .95) + [B[1], fist(26, -7)]
    f(P, [disc(8, -14, 42, 26, -40, 24, 2, 9, WA)], 60, 1, 0, 'Quét ngang sát đất')
    A, B = arm((-13, -18), (-17, -8), (-3, -2)), arm((13, -18), (18, -8), (4, -2))                                         # front
    P = body(4, -2, 8, 0, ((-11, 0, 0), (11, 0, 0))) + [A[0], B[0]] + ep(4) + head(0, -25 + 4, -2) + [A[1], B[1]] + anchor((1, 0), (3, 21), 1) + [fist(-3, -2), fist(4, -2)]
    f(P, [disc(0, -10, 45, 33, 0, 100, 3, 12, WA)], 70, 3, 1)
    A, B = arm((-15, -20), (-24, -16), (-26, -7)), arm((14, -19), (22, -14), (20, -5))                                     # left
    P = body(b, 4, 5, 0, ((-9, 0, 0), (9, 1, .3)), -1) + [A[0], B[0]] + ep(b) + head(-2, -29 + b, 4) + [B[1], fist(20, -4)] + anchor((-26, -6), (-45, 4), .95) + [A[1], fist(-26, -7)]
    f(P, [disc(0, -8, 48, 36, 10, 178, 3, 12, WA), puff([(0, 30, 2), (14, 28, 1.5), (-16, 28, 2.4), (26, 21, 1.4)], 'taw')], 80, 3, 1)
    b = 1; A, B = arm((-15, -21), (-25, -18), (-21, -28)), arm((13, -20), (20, -14), (14, -4))                             # carried through over the left shoulder
    P = anchor((-20, -27), (-39, -44), .95) + body(b, 3, 3, 0, ((-9, -2, 0), (9, 2, .6)), -1) + [A[0], B[0]] + ep(b) + head(-3, -29 + b, 3) + [A[1], B[1], fist(-21, -29), fist(14, -3)]
    f(P, [ringfx(0, -6, 52, 4, 'Tta', .74, 2) and glow(L({p: c for p, c in disc(0, -6, 52, 40, 25, 165, 3, 5, 'Tta').items() if (p[0] // 5 + p[1] // 4) % 3})), puff([(-30, 24, 2), (-10, 33, 1.6), (22, 28, 2)], 'taw')], 110, 3, 0, 'Sóng nước văng ra')
    f(P, [], 260, 2); return F
