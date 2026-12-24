"""Sun Tyrant: floating golden pharaoh; attack = the sun disc flares, gathers over the staff and pours down as a beam that burns a circle in the ground"""
import math
from kit import L, cast, glow, merge, puff, star, ringfx, disc
HEAD = """
......BBBBBBBB
....BBYyyyyyyy
...Bbyyyyyylll
..BbYyyyyylllY
..YYBBBBBBBBBB
.BBbbbbbbbbbcc
.YyyNYyyyyyyyy
BBbbNYyyyyyyll
YyyyNkkkkyyyyY
BBbbNkttkkkyYl
YyyyNktaatkkYl
BBbbNkkkkkkyYl
YyyyNYyyyyyyYl
BBbbkNYyyyyYyl
YyyykNYyyyyYYy
BBbbbkNYykkkkk
YyyyykkNYyyyyy
BBbbbbkkNYYYYY
YyyyyyYkkNNNNN
BBbbbbbk......
YyyyyyY.......
.Bbbbb........
"""
COBRA = """
.yly.
yytyy
ytaty
yytyy
.Yyy.
.Yyy.
"""
BEARD = """
Ttttta
TTTTTT
Tttaaa
Ttttaa
TTTTTT
.Tttaa
.Tttta
.TTTTT
..Ttt.
..yyl.
...y..
"""
HAND = """
.yyyl.
yyyyll
Yylyly
YyYyYy
.Y.Y.Y
"""
def sun(b, r=1., rot=0, hot=0):
    s = L(); cy = -30 + b
    for i in range(16):
        a = math.radians(i * 22.5 + rot); q = (25 if i % 2 else 30) * r; s.tuft((math.cos(a) * 15, cy + math.sin(a) * 15), (math.cos(a) * q, cy + math.sin(a) * q), 4.4, 'Yyyl' if not hot else 'oyll', 1.5)
    s.ell(0, cy, 20, 20, 'Yyyl' if not hot else 'yyll')
    i = L().ell(0, cy, 16.6, 16.6, 'O' if not hot else 'o'); i.update(L().ell(0, cy, 14.6, 14.6, 'o' if not hot else 'i')); return [s, glow(i)]
def cloth(b, sw=0):
    """Linen tails that trail below him instead of legs"""
    c = L()
    for x, tx, h, w, k in ((-8, -13, -3, 3.8, 'VVv'), (8, 12, -4, 3.8, 'Vvw'), (-4, -7, 1, 4, 'Vvv'), (5, 6, 0, 4, 'Vvw')): c.tuft((x, -15 + b), (tx + sw, h + b), w, k, -sw * .4)
    p = L().tuft((0, -16 + b), (sw * 1.3, 4 + b), 4.4, 'BBbc', -sw * .4)
    for q in list(p):
        if (q[0] - 1, q[1]) not in p or (q[0] + 1, q[1]) not in p: p[q] = 'y' if q[0] > 0 else 'Y'
        elif (q[1] - round(b)) % 5 == 0: p[q] = 'y'
    return [c, cast(p)]
def torso(b):
    t = L().ell(0, -19 + b, 11, 7.6, 'VvvW'.replace('W', 'w')); t.marks([(-6, -16 + b), (-3, -14 + b), (4, -15 + b)], 'V', ((0, 0), (0, 1), (1, 2)))
    s = L()
    for x in range(-9, 10):
        for y, c in ((-14, 'Y'), (-13, 'y'), (-12, 'Y')): s[x, y + round(b)] = 'l' if c == 'y' and x % 4 == 0 else c
    j = L().ell(0, -13 + b, 2.8, 2.8, 'Tta'); return [t, cast(s, 0, 1), j]
def collar(b):
    c = L()
    for r, k in ((12, 'YyyL'.replace('L', 'l')), (9.6, 'Bbbc'), (7.4, 'Yyyl')): c.ell(0, -23 + b, r, r * .66, k)
    return cast(c)
def arm(sh, el, ha):
    s = -1 if sh[0] < 0 else 1; a = L().limb(sh, el, 4.6, 4, 'YYyl'); p = L().ell(sh[0] + s, sh[1] - 1, 6.6, 5.6, 'Yyyl'); p.update({q: c for q, c in L().ell(sh[0] + s, sh[1], 4, 3, 'Bbc').items()})
    b = L().limb(el, ha, 3.9, 3.6, 'YYyl'); P = lambda t: (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t); b.update(L().limb(P(.35), P(.7), 4.2, 4.2, 'Bbbc')); return cast(a), cast(b), cast(p)
def hand(x, y): return cast(L().map(HAND, round(x) - 3, round(y) - 2), 0, 1)
def staff(p, q, hot=0):
    """Rod from p up to q, crowned with a crescent that holds the gem"""
    dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy); u, v = dx / n, dy / n; r = L().limb(p, q, 1.5, 1.5, 'Yyl'); r.ell(p[0], p[1], 2.4, 2.4, 'Yyl')
    for t in (.3, .75): r.limb((p[0] + dx * t - v, p[1] + dy * t + u), (p[0] + dx * t + v, p[1] + dy * t - u), 1.6, 1.6, 'Bbc')
    c = (q[0] + u * 5, q[1] + v * 5); m = L().ell(*c, 7, 7, 'Yyyl'); [m.pop(k, 0) for k in L().ell(c[0] + u * 3, c[1] + v * 3, 5, 5, 'y')]
    g = L().ell(c[0] + u * 1.5, c[1] + v * 1.5, 3.2, 3.2, 'Tta' if not hot else 'yll'); g[round(c[0] + u * 1.5) + 1, round(c[1] + v * 1.5) - 1] = 'w'; return [cast(r), cast(m), g]
def head(hx, y):
    h = cast(L().sym(HEAD, y, hx), 0, 2); h.recol(lambda a, b, c: 'Y' if c in 'yl' and a - hx < -9 else 'B' if c == 'b' and a - hx < -9 else 'l' if c == 'y' and a - hx > 9 else 'c' if c == 'b' and a - hx > 9 else 'Y' if c == 'y' and -8 > a - hx else None)
    return [cast(L().map(BEARD, hx - 2, y + 18), 0, 1), h, cast(L().map(COBRA, hx - 2, y - 3), 0, 1)]
def base(b, sw=0, r=1., rot=0, hot=0): return sun(b, r, rot, hot) + cloth(b, sw) + torso(b)
def pose(b, w, rot):
    m = lambda x, y: (x, y + b)
    A, B = arm(m(-15, -22), m(-22, -15), m(-20, -7)), arm(m(15, -22), m(23, -16), m(22, -9))
    return base(b, w, 1, rot) + [A[0], B[0], collar(b), A[2], B[2]] + head(0, -42 + b) + staff(m(23, 6), m(23, -34)) + [A[1], hand(-20, -6 + b), B[1], hand(22, -9 + b)]
def walk(i): return pose(-6 + (0, 1, 2, 1)[i], (0, 1, 0, -1)[i] * 2, i * 11.25)
def idle(i): return pose(-6 + (0, 1, 2, 2, 1, 0)[i], (0, 1, 1, 0, -1, -1)[i], i * 7.5)
SH = (0, 1, 14, 3)
def basic(F):
    """Raises the staff and sends a small sun from the chest stone"""
    return [(F[0]['parts'], []), (F[2]['parts'], F[2]['fx'][:1]), (F[4]['parts'], [star(0, -14, 13, 'oyw')]), (F[6]['parts'], [star(0, -14, 8, 'oyw')]), (F[7]['parts'], []), (pose(-5, 1, 6), [])]
def zone(r, k=0):
    """Burning circle on the ground"""
    l = L(); l.ell(0, 25, r, r * .4, 'o' if k < 2 else 'O'); l.ell(0, 25, r * .84, r * .33, 'y' if k < 2 else 'o'); l.ell(0, 25, r * .6, r * .22, 'l' if k < 2 else 'y')
    for i in range(14):
        a = math.radians(i * 360 / 14 + k * 9); l.tuft((math.cos(a) * r * .9, 25 + math.sin(a) * r * .36), (math.cos(a) * r * 1.3, 25 + math.sin(a) * r * .52), 1.8, 'oy' if k < 2 else 'Oo')
    l.low = True; return glow(l)
def beam(w, k=0):
    l = L()
    for y in range(-19, 27):
        t = (y + 19) / 45; q = w * (.45 + .75 * t) + (.7 if (y + k * 3) % 8 < 3 else 0)
        for x in range(-12, 13):
            if abs(x) <= q: l[x, y] = 'w' if abs(x) < q * .4 else 'l' if abs(x) < q * .7 else 'y' if abs(x) < q * .9 else 'o'
    return glow(l)
def attack():
    F = []
    def f(P, fx, ms, hit=0, name=''): F.append(dict(parts=P, fx=fx, ms=ms, dy=0, hit=hit, shadow=SH, name=name))
    def up(k):                                                                 # staff to the sky, the disc flares
        b = -8 - k; A, B = arm((-15, -22 + b), (-24, -19 + b), (-27, -28 + b)), arm((15, -22 + b), (24, -20 + b), (25, -31 + b))
        return base(b, 0, 1 + .1 * k, 11 * k, k > 0) + [A[0], B[0], collar(b), A[2], B[2]] + head(0, -42 + b) + staff((25, -20 + b), (25, -46 + b), k > 0) + [A[1], hand(-27, -29 + b), B[1], hand(25, -31 + b)]
    f(up(0), [], 170, 0, 'Giơ trượng gọi nắng')
    f(up(1), [star(26, -62, 7, 'oyl')], 130, 0); f(up(2), [star(26, -63, 11, 'oyw')] + [glow(L().ell(x, y, 1, 1, 'l')) for x, y in ((-36, -52), (36, -36), (-32, -20), (12, -74), (-14, -72))], 200, 0, 'Đĩa mặt trời bừng sáng')
    def pour(k):                                                               # both hands at the chest stone
        b = -5; A, B = arm((-15, -22 + b), (-23, -13 + b), (-8, -11 + b)), arm((15, -22 + b), (23, -13 + b), (8, -11 + b))
        return [q for q in staff((27, 0), (30, -42), 1)] + base(b, (0, 2, -2, 0)[k], (1.22, 1.14, 1.2, 1.05)[k], 11 * k + 5, k < 3) + [A[0], B[0], collar(b), A[2], B[2]] + head(0, -43 + b) + [A[1], B[1], hand(-8, -10 + b), hand(7, -10 + b)]
    f(pour(0), [beam(3), star(0, 24, 9, 'oyw')], 70, 0)
    f(pour(1), [zone(24), beam(8, 1)], 90, 1, 'Dội cột nắng xuống đất'); f(pour(2), [zone(33, 1), beam(9.5, 2)], 90, 1); f(pour(1), [zone(36, 0), beam(8, 0)], 90, 1)
    f(pour(3), [zone(34, 2), beam(2.5, 1), puff([(-24, 12, 2), (22, 8, 2.4), (-12, 2, 1.5), (30, 16, 1.6)], 'oyl')], 110); f(pour(3), [ringfx(0, 25, 40, 2.2, 'Oo', .4, 2), puff([(-26, 6, 1.4), (24, 1, 1.6), (12, 10, 1)], 'oy')], 160); return F
