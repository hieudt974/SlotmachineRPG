"""Redthorn Boar: carries the mallet across the body in both hands; attack = drags it behind, paws the ground and charges down its lane"""
from kit import L, cast, glow, merge, puff, star, ringfx, disc
FUR, HI = 'Nnm', 'Nnmm'
HEAD = """
..nnn........
.nmmmn.......
nmSSmmnnnmmmm
nnSsSmnnmmmmm
NnnSSnnnnmmmN
.NNnnnnnnnmmN
..NkknnnnnnnN
..nkkkkknnnnn
.nnkyykkknnnN
.Nnkylyykknnn
nNnkkyyyykNnn
.wwnkkkkkkNnn
NwwvnnnnnnnSS
.wwwvNNnnSSss
nwwwwENNSSsss
.vwwwwENSskks
N.vwwwwESskks
...vvwwwSssss
..NNvvvvSSSSS
....NNNNNSSSS
.....NNNkkkkk
......NNmnnnn
.......NNNNNN
"""
CROWN = """
...Y....Y
y..YY..YY
yy.YYYYYY
yyyYYYYYY
yyyyY6666
lyyyyy666
lyyyyyyYY
yyyyyyyrq
.yyyyyyrr
..YYYyyyr
....YYYYY
"""
FIST = """
.nmmmm.
nmmmmmm
mnmnmnm
mnmnmnm
nNnNnNn
.N.N.N.
"""
def arm(sh, el, ha, k=1.):
    a = L().ell(*sh, 6.4 * k, 6 * k, HI).limb(sh, el, 5 * k, 4.4 * k, FUR); a.marks([(sh[0] - 3, sh[1] + 1), (sh[0] + 1, sh[1] + 3), (sh[0] - 1, sh[1] - 3)], 'n')
    b = L().limb(el, ha, 4.5 * k, 4.2 * k, FUR); P = lambda t: (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t)
    g = L().limb(P(.4), P(.74), 4.7 * k, 4.6 * k, 'zzZ'); b.update(g); q = P(.57); n = max(1, ((ha[0] - el[0]) ** 2 + (ha[1] - el[1]) ** 2) ** .5); u, v = (ha[0] - el[0]) / n, (ha[1] - el[1]) / n
    for d, c in ((-2.6, 'Y'), (0, 'y'), (2.6, 'l')):
        p = (round(q[0] - v * d), round(q[1] + u * d))
        if p in b: b[p] = c
    s = -1 if el[0] < 0 else 1; b.tuft((el[0], el[1]), (el[0] + s * 6, el[1] - 2), 2.4, 'Nn'); return cast(a), cast(b)
def fist(x, y): return cast(L().map(FIST, round(x) - 3, round(y) - 3), 0, 1)
def hoof(x, y, near=0):
    r = 4.4 + near * .9; f = L().ell(x, y - 2, r, 3.1 + near * .8, 'zZ5')
    for k in (-2, -1, 0, 1): 
        if (round(x), round(y) + k) in f: f[round(x), round(y) + k] = 'k'
    return f
def leg(hip, x, y, near=0):
    l = L().limb(hip, (x, y - 5), 5.4, 4.4, FUR); l.tuft((x - 3, y - 6), (x - 4, y - 2), 2, 'Nn').tuft((x + 2, y - 6), (x + 3, y - 2), 2.2, 'nm').tuft((x, y - 6), (x, y - 1.5), 2, 'n'); return [hoof(x, y, near), l]
def mane(cx, cy, sw=0, up=0, back=0):
    """back: the hair is blown up and away from the player while running"""
    m = L(); T = [(-10, 1, -23, 0, 5, 4), (10, 1, 23, 0, 5, -4), (-10, -3, -24, -9, 5.4, 4), (10, -3, 24, -9, 5.4, -4), (-7, -6, -19, -18, 5.6, 4), (8, -6, 19, -17, 5.6, -4), (-4, -8, -11, -25, 5.4, 3), (5, -7, 12, -24, 5.4, -3), (0, -8, -2, -29, 5.2, 3)]
    for a, b, c, d, w, k in T: m.tuft((cx + a, cy + b), (cx + c * (1 - .25 * back) + sw, cy + d - up * (abs(d) / 20) - back * 7), w, 'RRrr', k)
    for a, b, c, d, w, k in [(-9, 0, -18, -5, 3.6, 2), (9, 0, 18, -5, 3.6, -2), (-7, -4, -16, -13, 4, 3), (7, -4, 16, -13, 4, -3), (-4, -5, -8, -19, 4, 2), (4, -5, 9, -18, 4, -2), (0, -5, 1, -22, 4, 2)]: m.tuft((cx + a, cy + b), (cx + c * (1 - .2 * back) + sw * .7, cy + d - up * .6 - back * 5), w, 'Rrrq', k)
    return m
def cape(y, fl, sw=0, up=0):
    """Two wings of cloth with a gold hem; up lifts the ends"""
    c = L(); X = lambda s, x: s * x + sw * .5
    for s in (-1, 1):
        o = [(s * 6, y), (X(s, 17 + fl), y - 2 - fl * .8 - up), (X(s, 22 + fl), y + 5 - fl * .9 - up), (X(s, 19 + fl), y + 11 - fl * .7 - up * .8), (X(s, 21 + fl * .8), y + 17 - fl * .6 - up * .7), (X(s, 13 + fl * .5), y + 17 - fl * .4 - up * .3), (s * 6, y + 19)]
        c.poly(o, 'r')
    def shade(x, yy, k):
        f = abs(x) - (yy - y) * .25
        return 'R' if f < 13 + fl * .4 or int(f) % 7 == 0 and f < 21 + fl else 'q' if x > 0 and int(f) % 7 == 3 and yy < y + 12 else None
    c.recol(shade)
    for p in list(c):
        if (p[0] + (1 if p[0] > 0 else -1), p[1]) not in c or (p[0], p[1] + 1) not in c: c[p] = 'y' if p[0] > 0 else 'Y'
    return c
def torso(b, dx=0):
    t = L().ell(dx, -15 + b, 12.6, 9.2, HI); t.update({p: c for p, c in L().ell(dx, -12 + b, 7.4, 6, 'nmmi'[:3]).items() if p in t}); t.marks([(dx - 4, -13 + b), (dx + 2, -12 + b), (dx - 1, -16 + b)], 'n')
    for x in range(-14, 15):
        y = round(-9.5 + b + 2.2 * (1 - (x / 12) ** 2))
        for k, c in ((-1, 'k'), (0, '7'), (1, '7'), (2, 'N')):
            if (x + round(dx), y + k) in t: t[x + round(dx), y + k] = 'y' if k == 0 and x % 4 == 2 else c
    bk = L().ell(dx, -7 + b, 3.4, 3, 'Yyl'); bk[round(dx), round(-7 + b)] = 'r'; bk[round(dx) + 1, round(-8 + b)] = 'q'; return [t, cast(bk, 0, 1)]
def scarf(b, dx=0): return cast(L().tuft((dx - 11, -20 + b), (dx, -10 + b), 3.6, 'RRr').tuft((dx + 11, -20 + b), (dx, -10 + b), 3.6, 'Rrq'))
def head(hx, y, tusk=0):
    h = cast(L().sym(HEAD, y, hx), 0, 3); h.recol(lambda a, b, c: 'm' if c == 'n' and a - hx > 6 and b < y + 8 else 'N' if c == 'n' and a - hx < -9 else None)
    k = L().sym(CROWN, y - 6, hx); k.recol(lambda a, b, c: 'Y' if c in 'yl' and a - hx < -6 else 'y' if c == 'l' and a < hx else None)
    r = [h, cast(k, 0, 1)]
    if tusk: r += [star(hx - 12, y + 12, 4, 'yll'), star(hx + 12, y + 12, 4, 'yll')]
    return r
def mallet(butt, tip, half=7.5, R=7, flip=1):
    """The head sits across the end of the handle"""
    dx, dy = tip[0] - butt[0], tip[1] - butt[1]; n = (dx * dx + dy * dy) ** .5; u, v = dx / n, dy / n; a, b = -v * flip, u * flip
    if b < 0: a, b = -a, -b                                                    # the cut face that looks at the player is the lower one
    p, q = (tip[0] - a * half, tip[1] - b * half), (tip[0] + a * half, tip[1] + b * half)
    h = L().limb(butt, tip, 1.7, 1.7, 'mLE'); g = L().ell(butt[0], butt[1], 2.4, 2.4, 'Yyl')
    w = L().log(p, q, R, '7nm', 'mLE', [(1, 3.6, 'Ggh'), (2 * half - 4.4, 2 * half - 1.8, 'Ggh')], .55)
    return [cast(h), g, cast(w)]
def body(b=0, hx=0, hy=0, sw=0, up=0, fl=0, back=0, feet=((-8, 0, 0), (8, 0, 0)), cup=0): 
    P = [cape(-24 + b, fl, sw, cup), mane(hx, -24 + b + hy, sw, up, back)]
    for s, (x, y, n) in zip((-1, 1), feet): P += leg((s * 6, -10 + b), x, y, n)
    return P + torso(b)
def pose(k, b, sw):
    m = lambda x, y: (x, y + b)
    A, B = arm(m(-14, -21), m(-19, -11), m(-6, -6)), arm(m(14, -21), m(20, -12), m(10, -15))
    P = body(b, -k, -3, sw, 0, 2 + abs(k), 0, ((-8, 2 * k, max(0, k)), (8, -2 * k, max(0, -k))))
    H = mallet(m(-10, -3), m(26, -26))
    return P + [A[0], B[0], scarf(b)] + head(-k, -34 + b) + [B[1], A[1]] + H + [fist(*m(-5, -6)), fist(*m(10, -16))]
def walk(i): k = (1, 0, -1, 0)[i]; return pose(k, (1, -1, 1, -1)[i], -2 * k)
def idle(i): return pose(0, (0, 0, 1, 1, 1, 0)[i], (0, 1, 1, 0, -1, -1)[i])
SH = (0, 0, 21, 4)
def basic(F):
    """Heaves the mallet over its head and slams it into the ground (the shock wave is an effect on the field: quake_dust)"""
    def lift(k):                                                               # 0: off the shoulder, 1: right above the crown
        b = -k; H = [mallet((11, -32), (27, -56)), mallet((1, -46), (5, -72))][k]
        A = [arm((-13, -21 + b), (-19, -30), (8, -32)), arm((-14, -23 + b), (-23, -34), (-2, -49))][k]; B = [arm((14, -21 + b), (24, -26), (17, -41)), arm((14, -23 + b), (24, -35), (5, -53))][k]
        P = body(b, k, -1, 2 + k, 1 + k, 3 + k, 0, ((-9, 0, 0), (9, 0, 0))) + [scarf(b)] + head(0, -34 + b) + [A[0], B[0], A[1], B[1]]
        return P + H + ([fist(8, -32), fist(17, -41)] if k == 0 else [fist(-1, -48), fist(5, -54)])
    def slam(b):
        A, B = arm((-14, -19 + b), (-23, -11 + b), (-4, -6 + b)), arm((14, -19 + b), (23, -11 + b), (4, -2 + b)); H = mallet((-1, -9 + b), (2, 14), 9, 8)
        P = body(b, 0, 5, 0, 4, 6, 0, ((-11, -1, 0), (11, -1, 0)), 4)
        return P + [A[0], B[0], scarf(b)] + head(0, -28 + b) + [A[1], B[1]] + H + [fist(-2, -6 + b), fist(2, -1 + b)]
    return [(lift(0), []), (lift(1), [star(12, -76, 5, 'yll')]), (slam(2), [star(2, 20, 12), puff([(-15, 15, 3.4), (19, 15, 3.4), (-22, 10, 2.2), (26, 10, 2.2)])]),
            (slam(2), [puff([(-20, 14, 2.6), (24, 14, 2.6), (-27, 8, 1.6), (31, 8, 1.6)])]), (slam(0), []), (pose(0, 0, 1), [])]
def attack():
    """-> frames: parts, ms, dy (rows the boss has moved down), shadow, fx, hit"""
    def paw(k):                                                                # drags the mallet behind, one hoof scrapes the ground
        b = 2; A, B = arm((-14, -19), (-20, -10), (-15, -3)), arm((14, -20), (21, -16), (18, -9)); H = mallet((15, -4), (27, -36))
        P = [*H, B[0]] + body(b, 1, 2, 2, 1, 4, 0, ((-9, 1, .4), (9, -3 - k * 2, 0)))
        return P + [A[0], scarf(b)] + head(1, -27 + b + 2) + [A[1], fist(-15, -2), B[1], fist(18, -9)], [puff([(15 + 4 * k, -1 - 2 * k, 3), (20 + 3 * k, -4 - 3 * k, 2.2), (23 + 2 * k, 0, 1.6)])]
    def run(k):
        s = 1 if k % 2 else -1; b = -1 + (k % 2); A, B = arm((-15, -24 + b), (-23, -19), (-20, -11 + 3 * s)), arm((15, -24 + b), (23, -20), (21, -13 - 2 * s)); H = mallet((17, -8), (33, -38))
        P = [*H] + body(b, 0, 8, 0, 3, 7, 1, ((-7, 3 if s < 0 else -5, .8 if s < 0 else 0), (7, 3 if s > 0 else -5, .8 if s > 0 else 0)), 5)
        f = [glow(L().limb((x, y0 - k * 5 % 14), (x, y0 - n - k * 5 % 14), .6, .4, c)) for x, y0, n, c in ((-30, -10, 22, 'w'), (-25, -34, 16, 'E'), (31, -8, 14, 'w'), (0, -58, 12, 'E'), (-14, -56, 8, 'w'), (14, -58, 14, 'w'))]
        d = puff([(-17 - k % 2 * 2, -2, 3.6 - k % 2 * .6), (17 + k % 2 * 3, -2 - k % 2, 3.4), (-23 - k, -8 - k, 2.6), (24 + k, -8 - k, 2.8 - k * .3), (-21 - k * 2, -15 - k, 1.6), (22 + k * 2, -16 - k, 1.6)])
        return [d] + P + [A[0], B[0], A[1], B[1], fist(-20, -10 + 3 * s), fist(21, -13 - 2 * s), scarf(b)] + head(0, -17 + b, 1), f
    def ram(k):
        A, B = arm((-15, -22), (-23, -15), (-19, -6)), arm((15, -22), (23, -16), (20, -8)); H = mallet((17, -4), (32, -35))
        P = [*H] + body(1, 0, 11, 0, 5, 9, 1, ((-10, -2, 0), (10, -2, 0)), 7) + [A[0], B[0], A[1], B[1], fist(-19, -5), fist(20, -8), scarf(1)] + head(0, -13)
        return P, [ringfx(0, 12, 20 + 9 * k, 4 - k, 'oyl' if k == 0 else 'oy', .42)] + ([star(0, 14, 13)] if k == 0 else []) + [puff([(-22 - 5 * k, 6, 4 - k), (22 + 5 * k, 6, 4 - k), (-28 - 4 * k, 0, 2.6 - k * .6), (28 + 4 * k, 0, 2.6 - k * .6)])]
    def snort():
        b = -1; A, B = arm((-14, -21 + b), (-21, -14), (-19, -5)), arm((14, -21 + b), (21, -16), (18, -9)); H = mallet((15, -4), (28, -36))
        return [*H] + body(b, 0, -4, 0, 2, 3) + [A[0], B[0], scarf(b)] + head(0, -35 + b) + [A[1], B[1], fist(-19, -4), fist(18, -9)], [puff([(-7, -14, 2.4), (-12, -12, 1.8), (7, -14, 2.4), (12, -12, 1.8)], 'Vvw')]
    F = []; add = lambda r, ms, dy=0, hit=0, name='': F.append(dict(parts=r[0], fx=r[1], ms=ms, dy=dy, hit=hit, shadow=SH, name=name))
    add(paw(0), 170, 0, 0, 'Kéo búa ra sau, cào đất'); add(paw(1), 170); add(paw(0), 170); add(paw(1), 170)
    for i, d in enumerate((4, 12, 20, 28)): add(run(i), 55, d, 0, 'Cúi đầu lao thẳng xuống' if i == 1 else '')
    add(ram(0), 70, 33, 1, 'Húc bằng ngà'); add(ram(1), 110, 34, 1); add(snort(), 420, 34, 0, 'Ngẩng đầu, phì hơi'); return F
