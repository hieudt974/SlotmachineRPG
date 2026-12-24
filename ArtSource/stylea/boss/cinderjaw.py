"""Cinderjaw: lava drake on all fours, seen over its head; attack = rears back and draws breath, then opens its jaws and pours fire down the field"""
import math, random
from kit import L, Turned, cast, glow, merge, puff, star, ringfx, disc
from pal import rows
SK = 'RRrq'
HEAD = """
......RRRRRRRrr
....RRrrrrrrrrr
...Rrrrrrrrrqqq
..Rrrrrrrrrrqqr
..Rkkkkrrrrrrqr
.RrkkkkkkrrrrrR
.RrkyylkkkkrrrR
.RrkkyyylkkkrRr
.RrrkkyyyykkrRr
.RRrrkkkkkkrrRq
..RrrrrkkkrrRrq
..RRrrrrrrrrRqq
.oRRrrrrrrrrRqq
.RrRrrrqqqrrrqq
.RrrrrqkkkrrrqR
.RrrrrrkkrrrrrR
RRrrrrrrrrrrrrr
RRRrrrrrrrrrrrq
kwRRwRRRwRRRRRR
kwwkwwRwwwRwwwR
kwwkwwkwwwkwwwk
"""
GLOW = """
kkookOookOookOo
.koyyoyyyoyyyyy
.kwooywoowyoowy
.kwwkwwkwwkwwkw
"""
JAW = """
.RwwRRwwRRwwRRw
.RRwrrRwrrRwrrr
..RRrrrrrrrrrrr
...RRRrrrrrrrqq
.....RRRRrrrqqq
........RRRRRRR
"""
def horns(hx, y):
    h = L()
    for s in (-1, 1): h.limb((hx + s * 9, y + 4), (hx + s * 16, y - 2), 4, 3.3, 'LEEw').tuft((hx + s * 16, y - 2), (hx + s * 17, y - 15), 3.6, 'LEEw', s * -4)
    h.recol(lambda a, b, c: 'L' if (b + abs(a - hx)) % 5 == 0 and c == 'E' else None)
    e = L()
    for s in (-1, 1): e.tuft((hx + s * 12, y + 9), (hx + s * 21, y + 5), 3, SK, s).tuft((hx + s * 13, y + 13), (hx + s * 21, y + 13), 2.8, SK, s)
    return [h, e]
def head(hx, y, gape=0, hot=0):
    """gape: rows the lower jaw has dropped"""
    n = len(rows(HEAD)); p = []; m = L()
    if gape:
        m.ell(hx, y + n + gape / 2, 14, gape / 2 + 5, 'R'); m.update(L().ell(hx, y + n + gape / 2, 12, gape / 2 + 3, 'o')); m.update(L().ell(hx, y + n + gape / 2, 9, gape / 2 + 1, 'y')); m.update(L().ell(hx, y + n + gape / 2, 5.5, max(1, gape / 2 - 1), 'lw' if hot else 'l'))
        g = [L().sym(JAW, y + n + gape, hx), m]
    else: g = [L().sym(GLOW, y + n, hx), cast(L().sym(JAW, y + n + 4, hx), 0, 2)]
    h = L().sym(HEAD, y, hx); h.recol(lambda a, b, c: 'R' if c == 'r' and a - hx < -10 else 'q' if c == 'r' and a - hx > 10 and b < y + 12 else None); r = L().tuft((hx, y + 3), (hx, y - 7), 3.4, 'Ooi').tuft((hx, y + 8), (hx, y + 1), 2.6, 'Ooi')
    return horns(hx, y) + g + [h if not gape else cast(h, 0, 2), r]
def back(b, sw=0, up=0, hot=0):
    """Haunches, spine and burning tail, all further up the screen"""
    t = L(); P = [(6, -24), (18, -18), (29, -20), (36, -29), (33, -39), (25, -45)]; n = len(P) - 1; P = [(x + sw * i * .5, y + b - up * i / 3) for i, (x, y) in enumerate(P)]; R = [9, 8, 7, 5.8, 4.6, 3.2]
    for i in range(n): t.limb(P[i], P[i + 1], R[i], R[i + 1], SK)
    for i, dx, dy in ((2, 5, 5), (3, 7, 0), (4, 6, -4)): t.tuft((P[i][0] + dx * .5, P[i][1] + dy * .5), (P[i][0] + dx * 1.7, P[i][1] + dy * 1.7 - 1), 2.6, 'Ooi', -1)
    t.marks([(P[2][0] - 3, P[2][1] - 2), (P[3][0] - 3, P[3][1])], 'R', ((0, 0), (1, 1), (2, 2)))
    x, y = P[-1]; q = L()
    for a, e, d, w, k in ((-2, -10, -7, 4.4, 'Oo'), (3, 8, -11, 4.4, 'Ooi'), (0, -1, -20, 6, 'Ooi')): q.tuft((x + a, y + 1), (x + e + sw, y + d), w, k, 2)
    q.ell(x, y + 1, 5.6, 4.4, 'Ooi'); q.tuft((x, y + 1), (x + sw * .6, y - 12), 3.8, 'yyl').tuft((x, y + 2), (x + sw * .3, y - 6), 2.3, 'lw')
    h = L().ell(0, -24 + b, 17, 13, 'RRr'); [h.ell(s * 13, -14 + b, 7, 7, 'RRr') for s in (-1, 1)]
    for x0, y0 in ((-10, -30), (9, -29), (-13, -20), (14, -20)):
        for p, c in L().ell(x0, y0 + b, 2.6, 2, 'Oi' if not hot else 'yl').items():
            if p in h: h[p] = c
    s = L()
    for x0, w, l in ((-11, 3.4, 8), (11, 3.4, 8), (-6, 3.8, 11), (6, 3.8, 11), (0, 4.4, 14)): s.tuft((x0, -31 + b + abs(x0) * .35), (x0 * 1.35 + sw * .5, -33 + b - l + abs(x0) * .3), w, 'Ooi' if not hot else 'oyl')
    return [t, q, s, h]
def leg(s, y, n=0, b=0):
    x = s * (17 + n); l = L().limb((s * 13, -18 + b), (x, -7 + y), 6.6, 5.4, SK); l.ell(x, y - 3, 6.6 + n, 4 + n * .6, SK); c = L()
    for x0, y0 in ((x - s, -10 + y),): l.update({p: k for p, k in L().ell(x0, y0, 2, 1.6, 'Oi').items() if p in l})
    for d in (-5, -1, 3):
        for e in (0, 1): c[round(x) + d + e, round(y)] = 'E'; c[round(x) + d + e, round(y) - 1] = 'L'
        c[round(x) + d, round(y) + 1] = 'w'
    return [cast(l), c]
def chest(b, hot=0): 
    c = L().ell(0, -12 + b, 11, 9, 'Ooi' if not hot else 'oyl')
    c.recol(lambda x, y, k: 'O' if (y - round(b)) % 4 == 0 else None); return c
def pose(k, b, sw):
    return back(b, sw) + [chest(b)] + leg(-1, 2 * k + 1, max(0, k), b) + leg(1, -2 * k + 1, max(0, -k), b) + head(-k * 2, -29 + b)
def walk(i): k = (1, 0, -1, 0)[i]; return pose(k, (0, -1, 0, -1)[i], -2 * k)
def idle(i): return pose(0, (0, 0, 1, 1, 1, 0)[i], (0, 1, 2, 1, 0, -1)[i])
SH = (0, 0, 25, 5)
def basic(F):
    """Snaps its jaws"""
    def bite(b, y, gape, k): return back(b, k, 0, 1) + [chest(b)] + leg(-1, 2, .6, b) + leg(1, 2, .6, b) + head(0, y, gape)
    return [(F[1]['parts'], []), (bite(1, -31, 8, 1), []), (bite(3, -25, 0, -1), [glow(L().limb((s * 20, 5), (s * 27, 8), 1, .4, 'w').limb((s * 21, -1), (s * 29, 0), 1, .4, 'l')) for s in (-1, 1)] + [puff([(-16, 6, 2.4), (16, 6, 2.4)])]), (bite(3, -26, 0, 1), []), (bite(2, -28, 0, 0), []), (pose(0, 0, 1), [])]
def fire(k, turn=0, grow=0, wide=.5):
    """Cone of flame, 60 degrees wide, turned by `turn` degrees around the mouth; k steps through roll-out, full, flicker and burn-out"""
    r = random.Random(k * 7 + 3); L0, L1 = ((0, 18), (0, 32), (0, 42), (0, 44), (14, 46), (30, 48))[k]; L1 += round(grow * L1 / 44); A, B, C_, D = [glow(Turned(turn, 0, -6)) for _ in range(4)]
    for j in range(L0, L1, 3):
        w = 6 + j * wide; y = 4 + j; n = 1 + j // 12
        for q in range(n + 1):
            x = (q / max(1, n) - .5) * 2 * w * .72 + r.uniform(-2, 2); e = r.uniform(4, 6.5) + j * .05; e *= 1 if k < 4 else .75
            A.ell(x, y, e + 1.6, e + .6, 'R'); B.ell(x, y - .5, e, e - .5, 'o')
            if k < 5: C_.ell(x * .8, y - 1.5, e * .66, e * .6, 'y')
            if k < 4 and j < 34: D.ell(x * .55, y - 2, e * .42, e * .42, 'l' if j > 14 else 'w')
    if k < 4: C_.limb((0, 3), (0, L1 * .8), 3, 7 + L1 * .1, 'y'); D.limb((0, 3), (0, min(L1 * .7, 34)), 2.4, 5, 'w'); D.limb((0, L1 * .55), (0, L1 * .72), 6, 6, 'l')
    for q in range(8):                                                         # tongues at the front
        x = (q - 3.5) * (6 + L1 * wide) / 4.4; y = 3 + L1 - abs(q - 3.5) * 1.6
        if k < 5: A.tuft((x, y), (x * 1.18 + r.uniform(-2, 2), y + r.uniform(5, 10)), 3.4, 'R'); B.tuft((x, y), (x * 1.12, y + r.uniform(3, 6)), 2.4, 'o')
    return [A, B, C_, D]
def embers(k, turn=0, spread=1.):
    """What the breath leaves on the ground: separate tongues of fire, dying down"""
    out = []
    for x, y, h in ((-9, 24, 9), (11, 25, 8), (0, 30, 12), (-20, 36, 10), (20, 37, 11), (-8, 42, 13), (9, 44, 12), (-24, 50, 9), (25, 51, 9), (0, 54, 11)):
        if k and h < 10: continue
        x, y = Turned(turn, 0, -6).at(x * spread, y * spread)
        h *= (1, .6)[k]; l = L().ell(x, y - 1, 4 - k, 2, 'Oo'); l.tuft((x, y), (x - 2, y - h), 3.6 - k, 'Ooi', 1).tuft((x + 2, y), (x + 4, y - h * .6), 2.4, 'Ooi', -1); l.tuft((x, y), (x - 1, y - h * .55), 2, 'yyl'); out.append(l)
    return out
def attack():
    F = []
    def f(P, fx, ms, hit=0, name=''): F.append(dict(parts=P, fx=fx, ms=ms, dy=0, hit=hit, shadow=SH, name=name))
    def inhale(k):
        b = -1 - k; P = back(b - 1, 1, 2 + 2 * k, k > 0) + [chest(b, k > 0)] + leg(-1, 1, .4, b) + leg(1, 1, .4, b) + head(0, -33 - 2 * k + b)
        g = [glow(L().ell(x * (1.25 - .3 * k), 6 + (y - 6) * (1.2 - .3 * k), 1.2, 1.2, 'oy')) for x, y in ((-26, 12), (24, 16), (-14, 26), (12, 28), (-32, 2), (32, 4), (0, 34))]
        return P, g
    f(*inhale(0), 200, 0, 'Ngửa đầu hít hơi'); f(*inhale(1), 180); P, g = inhale(2); f(P, g + [puff([(-20, -27, 2.4), (20, -27, 2.4), (-25, -31, 1.8), (25, -31, 1.8)], 'Vvw')], 220, 0, 'Ngực rực lửa')
    for k in range(5):
        b = 2; P = back(b, (-1) ** k, 0, 1) + [chest(b, 1)] + leg(-1, 2, .6, b) + leg(1, 2, .6, b) + head((0, 0, -1, 1, 0)[k], -28, (7, 9, 10, 9, 6)[k], 1)
        f(P, fire(k) if k < 4 else embers(0), (70, 90, 110, 110, 100)[k], 1 <= k <= 3, 'Phun nón lửa' if k == 2 else '')
    P = back(1, 0) + [chest(1)] + leg(-1, 1, 0, 1) + leg(1, 1, 0, 1) + head(0, -29); f(P, embers(1) + [puff([(-20, -15, 2.6), (20, -15, 2.6)], 'Vvw')], 120); f(P, [puff([(-23, -19, 2.4), (23, -20, 2.4), (-26, -26, 1.6), (27, -27, 1.6)], 'Vvw')], 220); return F
