"""Raven Queen: hovering bandit queen; attack = climbs, wraps herself in her wings, then bursts open and throws a fan of five blade feathers"""
import math
from kit import L, cast, glow, merge, puff, star, ringfx, disc
HEAD = """
....zzzzzzz
..zzzzzzzZZ
.zzzzzzzZZZ
zzzzzzzzZZZ
zkkkzzzzzZZ
zkkkkkkzzzz
zkxxxkkkzzz
zkxAAxxkkzY
zkkxxAxxkYy
.zkkkxxkkYy
.zzkkkkkYyl
.zzzzzzzYyl
..zzzzzzYyl
..zzzzzzYyl
...zzzzYyyl
....zzzYyyl
.....zzYyyl
......zNYyy
.......NYyl
........NYy
........NYy
.........NY
..........N
"""
CROWN = """
...Y....Y
y..YY..YY
yy.YY.YYY
yyyYYYYYY
yyyyYPPPP
lyyyyyPPP
lyyyyyyTt
.yyyyyyta
.YYyyyyTt
...YYYYYY
"""
def wing(s, y, lift, spread=1., b=0):
    """lift: -1 pressed down .. 1 raised; three rows of feathers, longest behind"""
    w, w2, w3 = L(), L(), L(); ox = s * 9; a0 = -20 - 48 * lift; n = 7
    for i in range(n):
        t = i / (n - 1); a = math.radians(a0 + t * (78 + 14 * (1 - abs(lift)))); r = (38 - 15 * t ** 1.3) * spread
        w.tuft((ox + s * math.cos(a) * 7, y + math.sin(a) * 7), (ox + s * math.cos(a) * r, y + math.sin(a) * r), 4.2, 'PPpu', s * 3)
    for i in range(6):
        t = i / 5; a = math.radians(a0 + 5 + t * 76); r = (26 - 9 * t) * spread; w2.tuft((ox + s * math.cos(a) * 5, y + math.sin(a) * 5), (ox + s * math.cos(a) * r, y + math.sin(a) * r), 4, 'Ppuu' if s > 0 else 'PPpp', s * 2)
    for i in range(5):
        t = i / 4; a = math.radians(a0 + 8 + t * 74); r = (17 - 4 * t) * spread; w3.tuft((ox + s * math.cos(a) * 2, y + math.sin(a) * 2), (ox + s * math.cos(a) * r, y + math.sin(a) * r), 3.8, 'zzZ', s)
    w3.ell(ox + s * 2, y, 5.4, 5, 'zzZ'); return [w, cast(w2, 0, 1), cast(w3, 0, 1)]
def tailf(b, sw=0):
    t = L()
    for x, h in ((-8, -2), (8, -2), (-4, 2), (4, 2), (0, 4)): t.tuft((x * .5, -12 + b), (x * 1.3 + sw, h + b), 3.4, 'PPpu')
    return t
def body(b):
    t = L().ell(0, -17 + b, 10, 10.5, 'zzzZ')
    for y0, n in ((-18, 3), (-14, 4), (-10, 3)):
        for i in range(n): t.marks([((i - (n - 1) / 2) * 5 - 1, y0 + b)], 'p' if (i + y0) % 2 else 'Z')
    return cast(t)
def talons(b, hang=0):
    out = []
    for s in (-1, 1):
        x, y = s * 6, b + hang; out.append(L().limb((s * 5, -9 + b), (x, -4 + y), 2, 1.5, 'Yyl'))
        for d in (-3, 3, 0): out.append(L().tuft((x + d * .3, -4 + y), (x + d * 1.35, 2 + y - abs(d) * .4), 1.3, 'Yyl', d * .4))
    return out
def neck(b, hx=0):
    r = L()
    for x, tx, h in ((-8, -15, -20), (8, 15, -20), (-6, -11, -15), (6, 11, -15), (-3, -5, -12), (3, 5, -12)): r.tuft((hx + x, -27 + b), (hx * .5 + tx, h + b), 3.8, 'Ppu' if x > 0 else 'PPp')
    g = L()
    for i in range(-7, 8): 
        y = -19 + 3.6 * (1 - (i / 7) ** 2); g[i, round(y + b)] = 'y' if i % 2 else 'l'; g[i, round(y + b) + 1] = 'Y'
    j = L().ell(0, -13 + b, 3.2, 3.8, 'Rrq'); j[1, round(-15 + b)] = 'w'; e = L().ell(0, -13 + b, 4.6, 5.2, 'Yyl'); return [cast(r, 0, 2), cast(g, 0, 1), cast(e, 0, 1), glow(j)]
def head(hx, y):
    h = cast(L().sym(HEAD, y, hx), 0, 3); h.recol(lambda a, b, c: 'Z' if c == 'z' and a - hx > (-1 if b < y + 6 else 3) else 'P' if c == 'z' and a - hx < -7 and b > y + 9 else None)
    t = L()
    for s in (-1, 1): t.tuft((hx + s * 8, y + 8), (hx + s * 16, y + 3), 3, 'zzZ', -s).tuft((hx + s * 8, y + 12), (hx + s * 15, y + 11), 2.8, 'zzZ', -s)
    c = L().sym(CROWN, y - 7, hx); c.recol(lambda a, b, k: 'Y' if k in 'yl' and a - hx < -6 else None); return [t, h, cast(c, 0, 1)]
def pose(lift, b, sw):
    return wing(-1, -25 + b, lift) + wing(1, -25 + b, lift) + [tailf(b, sw)] + talons(b, 1) + [body(b)] + neck(b) + head(0, -42 + b)
def walk(i): return pose((.75, .1, -.45, .2)[i], -8 + (1, -1, -2, 0)[i], (0, 1, 0, -1)[i])
def idle(i): return pose((.6, .35, 0, -.3, -.1, .3)[i], -8 + (1, 0, -1, -2, -1, 0)[i], (0, 1, 1, 0, -1, -1)[i])
def basic(F):
    """Flicks her wings shut and open again: the dagger feather leaves on the third frame"""
    return [(F[0]['parts'], []), (F[2]['parts'], []), (F[4]['parts'], [ringfx(0, -16, 20, 2, 'puU', .7)]), (F[5]['parts'], []), (F[6]['parts'], []), (F[7]['parts'], [])]
SH = (0, 1, 16, 3)
FAN = (-52, -26, 0, 26, 52)
def blade(a, r, ln=15, trail=0):
    """One feather knife flying at angle a (0 = straight at the player), its point at distance r"""
    a = math.radians(90 - a); u, v = math.cos(a), math.sin(a); o = (0, -14); P = lambda t: (o[0] + u * t, o[1] + v * t); f = L().tuft(P(r - ln * .45), P(r), 3, 'Ppuw').tuft(P(r - ln * .5), P(r - ln), 2.4, 'zPp'); out = []
    for t in range(int(ln * .8)): q = P(r - 3 - t); f[round(q[0]), round(q[1])] = 'w' if t < 6 else 'U'
    if trail: out.append(glow(L().tuft(P(r - ln), P(r - ln - trail), 1.5, 'uU')))
    return out + [f]
def cocoon(b, k=0):
    """Both wings folded over the body, tips crossed"""
    out = []
    for s in (-1, 1):
        w = L()
        for x, y0, tx, ty in ((17, -32, 10, -2), (14, -32, 5, 1), (11, -32, 1, 3), (8, -30, -3, 4)): w.tuft((s * x, y0 + b), (s * tx, ty + b), 5.4, 'PPp' if s > 0 else 'PPP', s * -5)
        c = L()
        for x, y0, tx, ty in ((17, -33, 13, -15), (13, -33, 8, -13), (9, -32, 3, -12)): c.tuft((s * x, y0 + b), (s * tx, ty + b), 5, 'zzZ', s * -4)
        c.ell(s * 14, -33 + b, 5, 4.6, 'zzZ'); out += [cast(w), cast(c, 0, 1)]
    return out
def attack():
    F = []
    def f(P, fx, ms, hit=0, name='', sh=SH): F.append(dict(parts=P, fx=fx, ms=ms, dy=0, hit=hit, shadow=sh, name=name))
    base = lambda b, l, h=1: wing(-1, -25 + b, l) + wing(1, -25 + b, l) + [tailf(b)] + talons(b, h) + [body(b)] + neck(b) + head(0, -42 + b)
    f(base(-12, 1), [], 130, 0, 'Vỗ cánh bay lên', (0, 1, 14, 3)); f(base(-18, -.5, 2), [puff([(-14, 1, 2.4), (14, 1, 2.4), (-20, -1, 1.6), (20, -1, 1.6)], 'Vvw')], 130, 0, '', (0, 1, 12, 2))
    for k in range(2):
        b = -18 + k; f([tailf(b)] + talons(b, 1) + [body(b)] + cocoon(b) + head(0, -42 + b), [disc(0, -18 + b, 26 - 3 * k, 12, 20 + 180 * k, 170 + 180 * k, 1, 3, 'puU'), disc(0, -28 + b, 24, 10, 200 + 180 * k, 350 + 180 * k, 1, 3, 'puU')] + ([star(0, -23 + b, 7, 'uUw')] if k else []), 170 if not k else 210, 0, 'Khép cánh, xoáy lông vũ' if k else '', (0, 1, 11, 2))
    for k, r in enumerate((26, 40, 53, 60)):
        b = (-12, -10, -9, -8)[k]; P = base(b, (.15, .3, .1, -.2)[k])
        X = [q for a in FAN for q in blade(a, r, 15, (5, 14, 14, 0)[k])] if k < 3 else [star(math.sin(math.radians(a)) * 53, -14 + math.cos(math.radians(a)) * 53, 7, 'puw') for a in FAN]
        f(P, ([ringfx(0, -16, 24, 3, 'puU', .7)] if k == 0 else []) + X, (70, 70, 80, 110)[k], k >= 2, 'Tung cánh, phóng 5 lông vũ' if k == 1 else '')
    f(base(-8, .2), [], 240); return F
