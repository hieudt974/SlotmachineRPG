"""Moonfang: hunched werewolf; attack = howls at the moon, then two claw swipes that cross in front of it"""
from kit import L, cast, glow, merge, puff, star, ringfx, disc, FURDARK
DK = dict(FURDARK); FU, HA = 'Qvvw', 'PKKQ'
HEAD = """
....vvvvvvv
..vvvvvvwww
.vvvvvvvwww
Qvvvvvvvwvv
kkkkvvvvwvQ
kkkkkkvvvvQ
kxxkkkkvvvQ
.kxAxxkkvvv
.QkkxxxkQvv
.QQkkkkkQvw
vQQQvvvQvvw
.vQQQvvQvww
..QQQvvQvww
.v.QvvQvwkk
..vQQvQvkkk
...vQQvvvkk
....vQkvvvK
.....QkkkkK
....vQwkwkr
.....QkwrrA
......QkwAA
......QQkkk
.......QQvv
"""
UP = """
.......kkkk
......kkKkk
......QkkkK
.....QvQkwv
.....Qwkkkk
.....kwkRRR
.....kkrrrA
....QkrrAAA
....QwkAAAE
...QQvwkwkw
...QvvvvQvv
..KkkvvvQvv
.QvvKkkvvQv
.QvvvvvvvQv
.vQvvvvvvvw
..QQvvvvvvw
...vQQvvvvv
....vQQvvvv
......QQQvv
"""
EAR = """
v......
vv.....
vQv....
vKQv...
vKKQv..
vKKKQv.
.vKKKQv
.vvKKQv
..vvKvv
...vvvv
"""
MOON = """
..yy......
.yyy......
.yl.......
yyl.......
yyyl......
Yyyyl.....
YyyyyylyYy
.Yyyyyyyyl
..YYyyyyyy
....YYYyyy
......YYYY
"""
def claws(x, y, dx=0, ln=4, up=0):
    out = L()
    for c in (-5, -2, 1, 4):
        for j in range(ln):
            q = (round(x + c + dx * j / ln), round(y) + (-j if up else j)); out[q] = 'L' if j == 0 else 'E' if j < ln - 1 else 'w'
            if j < ln - 2: out[q[0] + 1, q[1]] = 'E'
    return out
def arm(sh, el, ha, big=0):
    """Shoulder, then forearm and paw in one piece"""
    s = -1 if el[0] < 0 else 1; a = L().ell(*sh, 7.4, 6.8, FU).limb(sh, el, 5.8, 4.8, FU)
    for d in (-3, 1, 4): a.tuft((sh[0] + d, sh[1] + 4), (sh[0] + d - 1.5, sh[1] + 8), 1.8, 'Qv')
    b = L()
    for k, (ex, ey) in enumerate(((7, -5), (8, 0), (6, 4))): b.tuft((el[0], el[1] + k), (el[0] + s * ex, el[1] + ey), 2.8, 'KQv')
    b.limb(el, ha, 4.8, 4.4, FU).ell(ha[0], ha[1], 6 + big, 4.8 + big * .7, FU)
    for d in (-3, 0, 3):
        for e in (2, 3): 
            if (round(ha[0]) + d, round(ha[1] + e + big * .6)) in b: b[round(ha[0]) + d, round(ha[1] + e + big * .6)] = 'Q'
    m = ((el[0] + ha[0]) / 2, (el[1] + ha[1]) / 2); b.marks([(m[0] - 3, m[1]), (m[0], m[1] - 2)], 'Q'); return cast(a), cast(b)
def leg(hip, x, y, near=0):
    l = L().limb(hip, (x, y - 4), 6, 4.2, FU); l.ell(x, y - 2.6, 5.4 + near * .9, 3.2 + near * .8, FU); c = L()
    for d in (-4, -1, 2): c[round(x) + d, round(y)] = 'E'; c[round(x) + d + 1, round(y)] = 'E'; c[round(x) + d, round(y) + 1] = 'w'
    return [l, c]
def mane(hx, y, sw=0, up=0, back=0):
    m = L()
    T = [(-8, 9, -19, 16, 5, 3), (8, 9, 19, 16, 5, -3), (-10, 5, -25, 9, 5.6, 4), (10, 5, 25, 9, 5.6, -4), (-10, 1, -28, -2, 5.8, 4), (10, 1, 28, -2, 5.8, -4), (-9, -3, -25, -12, 6, 4), (9, -3, 25, -12, 6, -4), (-6, -5, -18, -21, 6, 3), (7, -5, 18, -21, 6, -3), (-2, -6, -8, -27, 5.8, 3), (4, -6, 9, -26, 5.8, -3), (0, -6, 1, -30, 5, 2)]
    for a, b, c, d, w, k in T: m.tuft((hx + a, y + b), (hx + c + sw, y + d - (up if d < 0 else 0)), w, HA, k)
    for a, b, c, d, w, k in [(-7, 5, -18, 7, 4, 3), (7, 5, 18, 7, 4, -3), (-7, 0, -20, -3, 4.2, 3), (7, 0, 20, -3, 4.2, -3), (-6, -3, -16, -12, 4.4, 3), (6, -3, 16, -12, 4.4, -3), (-3, -4, -9, -18, 4.4, 2), (4, -4, 9, -18, 4.4, -2), (0, -4, 0, -21, 4, 1)]: m.tuft((hx + a, y + b), (hx + c + sw * .6, y + d - (up * .7 if d < 0 else 0)), w, 'KKQv', k)
    return m
def tail(b, sw=0, lift=0):
    P = [(6, -10), (20, -11), (31, -20), (32, -32), (26, -40), (33, -49)]; P = [(x + sw * i * .7, y + b - lift * i / 5) for i, (x, y) in enumerate(P)]; t = L(); R = [4, 6, 7, 7, 5.4, .6]
    for i, c in enumerate(('KQQv', 'KQQv', 'KQvv', 'Qvvw', 'Qvww')): t.limb(P[i], P[i + 1], R[i], R[i + 1], c)
    for i, dx, dy, c in ((1, 6, 6, 'KQ'), (2, 9, 4, 'KQv'), (3, 9, 1, 'Qvw'), (2, -8, -6, 'KQ'), (3, -8, -7, 'Qv')): t.tuft((P[i][0] + dx * .3, P[i][1] + dy * .3), (P[i][0] + dx * 1.2, P[i][1] + dy * 1.2 - 4), 3.4, c, 1)
    t.marks([(P[2][0] - 2, P[2][1]), (P[3][0] - 1, P[3][1] + 3), (P[3][0], P[3][1] - 3)], 'Q'); return t
def kilt(b, sw=0):
    k = L()
    for x, h in ((-10, -2), (10, -2), (-6, 0), (6, 0), (-2, 2), (3, 1)): k.tuft((x, -9 + b), (x * 1.15 + sw, h + b), 3.2, 'YYyy' if x < 0 else 'Yyyl')
    t = L()
    for x in range(-11, 12):
        for y, c in ((-12, 'n'), (-11, 'm'), (-10, 'n')): t[x, y + round(b)] = c
    j = L().ell(0, -11 + b, 2.6, 2.6, 'Xxx'); j[0, round(-12 + b)] = 'A'; return [k, cast(t, 0, 1), j]
def torso(b):
    t = L().ell(0, -16 + b, 11.8, 8.8, FU); t.marks([(-5, -13 + b), (2, -13 + b), (-2, -15 + b), (5, -16 + b)], 'Q'); return t
def ruff(hx, b, hy=0):
    r = L()
    for a, c, d in ((-9, -15, -14), (9, 15, -14), (-6, -9, -10), (6, 9, -10), (-3, -4, -8), (3, 4, -8), (0, 0, -7)): r.tuft((hx + a, -21 + b + hy), (hx + c, d + b + hy), 3.8, 'KQQv')
    return cast(r, 0, 2)
def head(hx, y, up=False):
    if up:
        h = cast(L().sym(UP, y - 4, hx), 0, 3); M = []; e = [L().map(EAR, hx - 16, y - 3), L().map(EAR, hx + 10, y - 3, None, True)]
    else: h = cast(L().sym(HEAD, y, hx), 0, 3); e = [L().map(EAR, hx - 14, y - 8), L().map(EAR, hx + 8, y - 8, None, True)]
    h.recol(lambda a, b, c: 'Q' if c == 'v' and a - hx < -8 else None)
    if not up: M = [cast(L().sym(MOON, y - 8, hx).recol(lambda a, b, c: 'Y' if c in 'yl' and a - hx < -6 else None), 0, 1)]
    return e + [h] + M
def body(b=0, hx=0, hy=0, sw=0, up=0, lift=0, feet=((-8, 0, 0), (8, 0, 0))):
    P = [tail(b, sw, lift), mane(hx, -24 + b + hy, sw, up)]
    for s, (x, y, n) in zip((-1, 1), feet): P += leg((s * 6, -9 + b), x, y, n)
    return P + [torso(b)] + kilt(b, sw)
def pose(k, b, sw):
    a, c = (-21 + k, -9 + b - 2 * k), (21 + k, -9 + b + 2 * k)
    A, B = arm((-15, -21 + b), (-24, -16 + b), a), arm((15, -21 + b), (24, -16 + b), c)
    return body(b, -k, 0, sw, 0, 0, ((-8, 2 * k, max(0, k)), (8, -2 * k, max(0, -k)))) + [A[0], B[0], ruff(-k, b)] + head(-k, -35 + b) + [claws(a[0], a[1] + 4), A[1], claws(c[0], c[1] + 4), B[1]]
def walk(i): k = (1, 0, -1, 0)[i]; return pose(k, (1, -1, 1, -1)[i], -2 * k)
def idle(i): return pose(0, (0, 0, 1, 1, 1, 0)[i], (0, 1, 1, 0, -1, -1)[i])
def basic(F):
    """One claw, then the other"""
    return [(F[4]['parts'], []), (body(2, -1, 2, -1, 1, 3, ((-10, 0, 0), (10, 0, 0))) + F[4]['parts'][-(len(F[4]['parts']) - len(body())):], []), (F[5]['parts'], F[5]['fx']), (F[6]['parts'], F[6]['fx']), (F[7]['parts'], F[7]['fx'][3:]), (F[8]['parts'], [])]
SH = (0, 0, 21, 4); CL = 'puUw'
def swipe(s, i, fade=0):
    """Three parallel cuts from one shoulder down to the other side"""
    out = []
    for k in (-1, 0, 1):
        l = L(); x0, y0, x1, y1 = -s * (27 + k * 5), -7 + k * 7, s * (22 - k * 6), 32 + k * 6; q = ((x0 + 2 * x1) / 3 , (y0 + 2 * y1) / 3 + 3); w = (3, 1.7)[fade] * (1.2 if k == 0 else 1)
        c = CL if not fade else 'pu'; l.tuft(q, (x0, y0), w, c, 4 * s).tuft(q, (x1, y1), w, c, -1.5 * s); out.append(glow(l))
    return out
def attack():
    F = []
    def f(P, fx, ms, dy=0, hit=0, name=''): F.append(dict(parts=P, fx=fx, ms=ms, dy=dy, hit=hit, shadow=SH, name=name))
    a, c = (-15, -4), (15, -4); A, B = arm((-15, -18), (-22, -11), a), arm((15, -18), (22, -11), c)                      # gathers
    f(body(3, 0, 3, 1, 0, 2, ((-10, 0, 0), (10, 0, 0))) + [A[0], B[0], ruff(0, 3, 2)] + head(0, -29) + [claws(a[0], 0), A[1], claws(c[0], 0), B[1]], [], 200, 0, 0, 'Thu mình')
    for k in (0, 1, 2):                                                        # howls
        a, c = (-25, -9 - k % 2), (25, -9 - k % 2); A, B = arm((-15, -23), (-24, -19), a), arm((15, -23), (24, -19), c)
        P = body(-2, 0, -2, 0, 3, 5, ((-9, 0, 0), (9, 0, 0))) + [A[0], B[0], ruff(0, -3)] + head(0, -40, True) + [claws(a[0], a[1] + 4), A[1], claws(c[0], c[1] + 4), B[1]]
        r = [disc(0, -48, 26 + 9 * j + 2 * k, 22 + 8 * j + 2 * k, 215, 325, 2, 2, 'pU', False) for j in range(k + 1)]; m = L().ell(0, -65, 7, 7, 'Yyl'); [m.pop(p, 0) for p in L().ell(2, -68, 6, 6, 'y')]
        f(P, r + [glow(m)] if k else r, 170, 0, 0, 'Hú gọi trăng' if k == 1 else '')
    for s, nm in ((1, 'Cào chéo trái'), (-1, 'Cào chéo phải')):
        hi, lo = (s * 24, -39), (-s * 18, -5); H, O = arm((s * 15, -22), (s * 25, -28), hi, .5), arm((-s * 15, -19), (-s * 22, -12), lo)   # raised
        f(body(0, -s, 1, -s * 2, 1, 2, ((-9, 0, 0), (9, 0, 0))) + [O[0], H[0], ruff(-s, 0, 1)] + head(-s, -34) + [claws(lo[0], lo[1] + 4), O[1], claws(hi[0], hi[1] - 5, 0, 5, 1), H[1]], [] if s > 0 else swipe(1, 0, 1), 110 if s > 0 else 80, 2)
        lo = (-s * 9, 3); H, O = arm((s * 14, -18), (s * 17, -7), lo, 1.2), arm((-s * 15, -19), (-s * 24, -14), (-s * 23, -6))            # across
        f(body(3, -s * 2, 3, s * 3, 1, 3, ((-11, 0, .4 * (s > 0)), (11, 0, .4 * (s < 0)))) + [O[0], H[0], claws(-s * 23, -2), O[1], ruff(-s * 2, 3, 2)] + head(-s * 2, -30) + [claws(lo[0], lo[1] + 5, -s * 2, 5), H[1]], (swipe(-1, 0, 0) if s > 0 else swipe(1, 0, 1)[:0] + swipe(-1, 0, 1) + swipe(1, 0, 0)), 110, 5, 1, nm)
    a, c = (-19, -5), (19, -5); A, B = arm((-15, -19), (-23, -12), a), arm((15, -19), (23, -12), c)
    f(body(2, 0, 1, 0, 0, 0, ((-9, 0, 0), (9, 0, 0))) + [A[0], B[0], ruff(0, 2)] + head(0, -33) + [claws(a[0], a[1] + 4), A[1], claws(c[0], c[1] + 4), B[1]], swipe(-1, 0, 1) + swipe(1, 0, 1), 120, 5)
    F.append(dict(F[-1], fx=[], ms=240)); return F
