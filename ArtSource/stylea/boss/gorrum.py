"""King Gorrum: ogre king who walks with his great hammer as a cane; attack = one overhead blow that sends three rows of ice up the field"""
import math, random
from kit import L, cast, glow, merge, puff, star, ringfx, disc
SK = '1223'
HEAD = """
...1122222222
..11222222223
.112222222333
.112222222223
1122222222222
12vvvvv222222
1vvwwwwwv2221
12kkkvwwwv221
12kkkkkkvvk22
12kkyylkkkk23
.12kkyyylkk23
.122kkkkkk123
.112222222123
..11222221223
..v1122221233
.vvv112212333
.Vvvv11112222
..Vvvvvv11222
...VvvvwwvN11
"""
EAR = """
.11...
1322..
.1332.
..1222
...122
"""
CROWN = """
...y.....Y
..yyy...YY
..yly..YYy
Y.yyyy.YYy
yy.YYYYYYY
yyyYYYYYYY
yyyyYBBBBB
lyyyyyBBBB
lyyyyyyyTt
yyyyyyyTta
yYyyyyyyTt
.YYYyyyyyy
...YYYYYYY
"""
FIST = """
..2333.
.222333
2222233
2321323
2321321
1212121
.1.1.1.
"""
def arm(sh, el, ha):
    a = L().limb(sh, el, 6.2, 5.6, SK); b = L().limb(el, ha, 5.6, 5, SK); P = lambda t: (el[0] + (ha[0] - el[0]) * t, el[1] + (ha[1] - el[1]) * t)
    b.update(L().limb(P(.42), P(.76), 5.7, 5.6, 'Yyyl')); q = P(.59); b.update(L().ell(q[0], q[1], 2, 1.7, 'Bta'.replace('t', 'T'))); b[round(q[0]), round(q[1]) - 1] = 'a'; return cast(a), cast(b)
def pauldron(s, x, y):
    p = L()
    for a, r in ((200, 9), (235, 10), (270, 10), (305, 10), (340, 9), (165, 8), (15, 8), (130, 8), (50, 8)):
        a = math.radians(a); p.tuft((x + math.cos(a) * 3, y + math.sin(a) * 3), (x + math.cos(a) * (r + 1.5), y + math.sin(a) * r * .9), 3.6, 'Vvvw')
    p.ell(x, y, 6.4, 5.4, 'Vvww'); g = L().ell(x + s * 1, y + 3, 3.4, 3.2, 'Yyl'); g.update(L().ell(x + s * 1, y + 3, 1.7, 1.6, 'Tta')); return [cast(p, -1, 3), g]
def fist(x, y): return cast(L().map(FIST, round(x) - 3, round(y) - 3), 0, 1)
def boot(x, y, near=0):
    f = L().ell(x, y - 2.6, 5.6 + near * .8, 3.8 + near * .7, 'Nnnm').ell(x, y - .2, 5 + near * .8, 1.3, 'N'); f.marks([(x - 1, y - 4.6)], 'i', ((0, 0), (1, 0), (2, 0))); return f
def leg(hip, x, y, near=0): return [L().limb(hip, (x, y - 5), 5.6, 5.2, '112'), boot(x, y, near), cast(L().limb((x - 4, y - 6), (x + 4, y - 6), 2.2, 2.2, 'Vvw'), 0, 1)]
def cape(b, fl=0, sw=0):
    c = L(); X = lambda s, x: s * x + sw * .5
    for s in (-1, 1): c.poly([(s * 6, -26 + b), (X(s, 18 + fl), -24 + b - fl * .6), (X(s, 23 + fl), -8 + b - fl * .6), (X(s, 22 + fl), 0 + b - fl * .5), (s * 6, 0 + b)], 'Bb'[s > 0])
    c.recol(lambda x, y, k: 'B' if int(abs(x) - (y - b) * .2) % 7 == 0 else None); low = L()
    for x in range(-60, 61):
        ys = [y for (a, y) in c if a == x]
        if ys and abs(x) > 5: low.ell(x, max(ys), 1.6, 2.2, 'Vvw' if (x // 2) % 2 else 'vww')
    return [c, low]
def robe(b):
    t = L().ell(0, -16 + b, 14, 11.5, 'Bbbc'); t.ell(0, -8 + b, 13.4, 5, 'Bbbc'); t.marks([(-8, -8 + b), (5, -8 + b)], 'B', ((0, 0), (0, 1), (1, 2), (1, 3)))
    for y in range(-28, -2):
        for x in (-2, -1, 0, 1, 2):
            if (x, y + round(b)) in t: t[x, y + round(b)] = 'v' if abs(x) < 2 else 'V'
    h = L(); 
    for i in range(-6, 7): h.ell(i * 2.1, -3.4 + b + (1 - (i / 6) ** 2) * 1.8, 2, 2.2, 'Vvw')
    g = L()
    for x in range(-13, 14):
        y = -11 + 2.4 * (1 - (x / 13) ** 2)
        for k, c in ((0, 'l' if x % 4 == 0 else 'y'), (1, 'y'), (2, 'Y')): g[x, round(y + b) + k] = c
    j = L().ell(0, -7.5 + b, 3.8, 3.4, 'Yyl'); j.update(L().ell(0, -7.5 + b, 2.2, 2, 'Tta')); return [cast(h, 0, 1), t, cast(g, 0, 1), cast(j, 0, 1)]
def beard(hx, y, sw=0):
    d = L()
    for x, tx, h, w, k in ((-10, -12, 8, 3.6, 'Vvv'), (10, 12, 8, 3.6, 'vvw'), (-7, -8, 13, 4, 'Vvv'), (7, 9, 13, 4, 'Vvw'), (-4, -4, 17, 4, 'Vvv'), (4, 5, 17, 4, 'Vvw'), (0, 0, 20, 4.4, 'Vvw')): d.tuft((hx + x, y - 2), (hx + tx + sw, y + h), w, k)
    for i in range(3): d[hx - 1 + i, y + 13] = 'y'; d[hx - 1 + i, y + 14] = 'Y'
    m = L().tuft((hx, y - 1), (hx - 11, y + 4), 3.2, 'vww', 3).tuft((hx, y - 1), (hx + 11, y + 4), 3.2, 'vww', -3); k = L()
    for i in range(-3, 4): k[hx + i, y + 4] = 'k'
    return [cast(d, 0, 2), glow(k), cast(m, 0, 1)]
def head(hx, y, sw=0):
    h = cast(L().sym(HEAD, y, hx), 0, 2); h.recol(lambda a, b, c: '1' if c == '2' and a - hx < -9 else '3' if c == '2' and a - hx > 9 else None); n = L().ell(hx, y + 14, 3.2, 2.8, '233')
    e = [L().map(EAR, hx - 16, y + 7), L().map(EAR, hx + 11, y + 7, None, True)]
    c = L().sym(CROWN, y - 9, hx); c.recol(lambda a, b, k: 'Y' if k in 'yl' and a - hx < -7 else None); return e + [h] + beard(hx, y + 18, sw) + [cast(n, 0, 1), cast(c, 0, 1)]
def block(cx, cy, w=25, h=13, d=5, hot=0):
    """Hammer head lying across its handle: top face, front face, gold bands, rune stone. cx, cy: middle of the front face"""
    o = L(); x0, y0 = round(cx - w / 2), round(cy - h / 2)
    for y in range(-d, h):
        for x in range(w):
            if (x in (0, w - 1)) and (y in (-d, h - 1)): continue
            t = x / w; band = x in (3, 4, 5, w - 6, w - 5, w - 4)
            if y < 0: c = ('y' if x < w / 2 else 'l') if band else ('g' if t < .25 else 'h' if t < .8 else 'w')
            else:
                c = ('Y' if x < w / 2 or y > h - 3 else 'y') if band else ('G' if t < .16 or y > h - 3 else 'g' if t < .62 or y > h - 5 else 'h')
                if y == 0 and not band: c = 'h' if t < .5 else 'w'
            o[x0 + x, y0 + y] = c
    g = L().ell(cx, cy, 4, 3.8, 'Yyl'); g.update(L().ell(cx, cy, 2.6, 2.5, 'Tta' if not hot else 'taw')); return [cast(o), g]
def shaft(p, q): 
    s = L().limb(p, q, 1.9, 1.9, 'Nnm'); n = max(1, math.hypot(q[0] - p[0], q[1] - p[1]))
    for t in range(3, int(n), 4): s.update({k: v for k, v in L().limb((p[0] + (q[0] - p[0]) * t / n - 2, p[1] + (q[1] - p[1]) * t / n), (p[0] + (q[0] - p[0]) * t / n + 2, p[1] + (q[1] - p[1]) * t / n - 1), .6, .6, 'Y').items() if k in s})
    return cast(s)
def body(b=0, fl=0, sw=0, feet=((-8, 0, 0), (8, 0, 0))):
    P = cape(b, fl, sw)
    for s, (x, y, n) in zip((-1, 1), feet): P += leg((s * 6, -9 + b), x, y, n)
    return P + robe(b)
def pose(k, b, lift, X=27, hot=0, sw=None):
    sw = k if sw is None else sw
    m = lambda x, y: (x, y + b); hy = 4 - lift                 # the cane is lifted on the pass
    A, B = arm(m(-16, -22), m(-23, -14), m(-21 + k, -6 + k)), arm(m(16, -22), (28, -16 + b * .5), (X, -25 - lift))
    P = body(b, abs(k), -2 * sw, ((-8, 2 * k, max(0, k)), (8, -2 * k, max(0, -k)))) + [A[0], B[0], A[1], fist(-21 + k, -5 + b + k)]
    H = [shaft((X, -32 - lift), (X, hy - 6)), L().ell(X, -33 - lift, 3, 2.6, 'Yyl')] + block(X, hy, 21, 11, 4, hot)
    return P + pauldron(-1, -17, -26 + b) + pauldron(1, 17, -26 + b) + head(-k, -41 + b, sw) + [B[1]] + H + [fist(X, -25 - lift)]
def walk(i): return pose((1, 0, -1, 0)[i], (-2, -4, -2, -4)[i], (0, 3, 0, 0)[i])
def idle(i): return pose(0, -4 + (0, 0, 1, 1, 1, 0)[i], 0, sw=(0, 1, 1, 0, -1, -1)[i])
SH = (0, 0, 24, 5)
def basic(F):
    """Lifts the hammer like a cane and drops it on whoever is in front"""
    return [(pose(0, -4, 8, 26), []), (pose(0, -5, 17, 23, 1), []), (pose(1, -1, -7, 20, 1), [star(20, 13, 10, 'taw'), puff([(7, 14, 2.6), (34, 13, 2.6)], 'Vvw')]), (pose(1, -1, -6, 20), [ringfx(20, 15, 19, 2, 'Tta', .4, 2), puff([(2, 14, 2), (39, 13, 2)], 'Vvw')]), (pose(0, -2, -2, 23), []), (pose(0, -3, 1, 26), [])]
def ice(y, w, h, n, seed=0, k=0):
    """A row of ice teeth growing towards the player; k: 0 bursting, 1 full, 2 breaking"""
    r = random.Random(seed); out = []
    for i in sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2)):
        x = (i - (n - 1) / 2) * w / n; e = h * (1 - .5 * abs(i - (n - 1) / 2) / (n / 2)) * r.uniform(.85, 1.1) * (.55, 1, .7)[k]; dx = x * .22 + r.uniform(-1, 1); l = L(); q = w / n * .62
        l.poly([(x - q, y), (x + dx - .5, y - e), (x + dx + 1, y - e), (x + q, y), (x, y + 2)], 't'); l.recol(lambda a, b, c, x=x, dx=dx, e=e: 'T' if a - x - dx * (y - b) / max(e, 1) < -q * .25 * (1 - (y - b) / max(e, 1)) else 'a' if a - x - dx * (y - b) / max(e, 1) < q * .3 else 'w' if b < y - e * .4 else 'a')
        out.append(l)
    if k == 2: out.append(puff([(x, y - r.uniform(2, h), r.uniform(1, 1.8)) for x in range(-int(w / 2), int(w / 2), 7)], 'taw'))
    return out
def cracks(k):
    l = L()
    for a in (15, 50, 90, 130, 165):
        q = math.radians(a); x, y = 0, 16
        for j in range(6 + 3 * k): x += math.cos(q) * 3 + (-1) ** j * 1.2; y += math.sin(q) * 1.6 + .2; l[round(x), round(y)] = 'k'; l[round(x) + 1, round(y)] = 'T'
    l.low = True; return glow(l)
def attack():
    F = []
    def f(P, fx, ms, dy=0, hit=0, name=''): F.append(dict(parts=P, fx=fx, ms=ms, dy=dy, hit=hit, shadow=SH, name=name))
    def lift(k):
        b = -4 - k; A, B = arm((-15, -24 + b), (-23, -34 + b), (-8, -51 + b)), arm((15, -24 + b), (23, -34 + b), (8, -50 + b)); P = body(b, 3, 0, ((-10, 0, 0), (10, 0, 0))) + [A[0], B[0]] + pauldron(-1, -18, -28 + b) + pauldron(1, 18, -28 + b)
        return P + head(0, -39 + b) + [A[1], B[1], shaft((-12, -51 + b), (12, -51 + b))][:2] + [shaft((0, -48 + b), (0, -60 + b))] + block(0, -65 + b, 27, 14, 5, k) + [fist(-5, -52 + b), fist(4, -51 + b)]
    f(lift(0), [], 190, 0, 0, 'Nâng búa bằng hai tay'); f(lift(1), [star(0, -70, 11, 'taw')] + [glow(L().ell(x, y, 1, 1, 'a')) for x, y in ((-22, -58), (24, -70), (-17, -80), (18, -54))], 330)
    def down(b):
        A, B = arm((-15, -20 + b), (-25, -12 + b), (-6, -9 + b)), arm((15, -20 + b), (25, -12 + b), (6, -8 + b)); P = body(b, 7, 0, ((-12, 0, 0), (12, 0, 0))) + [A[0], B[0]] + pauldron(-1, -18, -23 + b) + pauldron(1, 18, -23 + b)
        return P + head(0, -36 + b) + [A[1], B[1], shaft((0, -14 + b), (0, 8))] + block(0, 14, 27, 14, 6, 1) + [fist(-1, -10 + b), fist(1, -5 + b)]
    f(down(1), [star(0, 20, 14, 'taw'), ringfx(0, 19, 26, 4, 'Tta', .42)], 70, 0, 0, 'Nện xuống nền'); f(down(1), [cracks(0), ringfx(0, 19, 38, 3, 'Tta', .42)] + ice(33, 34, 17, 5, 1, 0), 80, 0, 1)
    f(down(1), [cracks(1)] + ice(33, 36, 19, 5, 1, 1) + ice(43, 46, 20, 6, 2, 0), 80, 0, 1); f(down(1), [cracks(1)] + ice(33, 36, 19, 5, 1, 1) + ice(43, 48, 22, 6, 2, 1) + ice(53, 56, 21, 7, 3, 0), 90, 0, 1, 'Ba hàng băng trồi lên')
    f(down(0), [cracks(1)] + ice(33, 36, 14, 5, 1, 2) + ice(43, 48, 22, 6, 2, 1) + ice(53, 58, 24, 7, 3, 1), 200, 0, 0); f(down(0), ice(43, 48, 18, 6, 2, 2) + ice(53, 58, 20, 7, 3, 2), 120); f(down(-1), [], 240); return F
