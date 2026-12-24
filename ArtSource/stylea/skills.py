"""The hero skills with poses of their own, forms 2 to 4 (concepts: Concept/ShieldBash_v01, Concept/PowerShot_v01).

CLIPS[uid] -> (name in units.json, painter); a painter returns the finished frames, drawn in the coordinates of the parts of that form.
Shield Bash: coil, launch, slam. Power Shot: draw, full charge, release. The times are in Unit.cs (Pose). Everything that points along the blow in any
direction (shock wave, aim line, muzzle ring) is an effect of its own: EFFECTS, turned in the game; the poses only look left or right."""
import math
from PIL import Image
from rig import cells, box, move, turn, bend, draw
from heroes1 import rowan2, rowan3, rowan4, fern2, fern3, fern4
tau = math.tau

def limb(a, b, cols):
    o = {}
    for k in range(41):
        x, y = a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40
        for j, c in enumerate(cols): o[round(x), round(y) + j - 1] = c
    return o
def tint(im, dx, rgb, a):
    m = Image.new('L', im.size); m.paste(im.getchannel('A').point(lambda v: a if v > 200 else 0), (dx, 0)); o = Image.new('RGBA', im.size, rgb + (0,)); o.putalpha(m); return o
def stack(size, *l): o = Image.new('RGBA', size); [o.alpha_composite(i) for i in l]; return o

# ------------------------------------------------------------------ Rowan
# parts of a form: plume, body, sword, its grip, sleeve, big shield (rim dark..light, field dark..light, emblem), cape, wings
def spec(plume, body, sword, grip, sleeve, rim, field, sign, shape, cape=None, wings=()):
    return dict(plume=cells(plume), body=cells(body), sword=cells(sword), grip=grip, sleeve=sleeve, rim=rim, field=field, sign=sign, shape=shape, cape=cape and cells(cape), wings=[cells(w) for w in wings])
ROWAN = {'hero_knight_f2': spec(rowan2[0], rowan2[1], rowan2[3], (13, 10), 'hgG', 'ghw', 'Bbc', 'aw', 'heater'),
         'hero_knight_f3': spec(rowan3[1], rowan3[2], rowan3[4], (14, 11), 'lyY', 'Yyl', 'Bbc', 'yl', 'tower', cape=rowan3[0]),
         'hero_knight_f4': spec(rowan4[2], rowan4[3], rowan4[5], (15, 11), 'lyY', 'Yyl', 'Tta', 'lw', 'star', wings=rowan4[:2])}
def shield(s, w, h):
    """The shield of the form drawn large, lit from the upper right"""
    o = {}; m = (w - 1) / 2; rim = 1.6 if w < 12 else 2.3; R, F, E = s['rim'], s['field'], s['sign']; cut, pw = (.72, 1.6) if s['shape'] == 'tower' else (.5, 2.1)
    half = lambda y: w / 2 * (1 if y < h * cut else max(0., 1 - ((y - h * cut) / (h * (1.02 - cut))) ** pw))
    for y in range(h):
        for x in range(w):
            if abs(x - m) > half(y) - .1: continue
            d = min(half(y) - abs(x - m), y + .9, (h - y) * .9); u, v = abs(x - m), abs(y - h * .36)
            c = (R[2] if x > m and y < h * .3 else R[1] if x > m or y < 2 else R[0]) if d < rim else F[2] if x > m + w * .12 and y < h * .5 else F[0] if x < m - w * .22 or y > h * .72 else F[1]
            cross = u < max(1, w * .1) and h * .16 < y < h * .74 or v < max(1, h * .06) and u < w * .3
            star = (u / (w * .3)) ** .75 + (abs(y - h * .4) / (h * .27)) ** .75 < 1
            if d >= rim and (star if s['shape'] == 'star' else cross): c = E[1] if x >= m - .5 else E[0]
            o[x, y] = c
    return o
def torso(s, sq, spread, foot=0):
    """Feet apart, the rest pressed down: rows of the skirt go, the soles stay on the ground. -> upper part, legs"""
    B = s['body']; x0, _, x1, y1 = box(B); g = y1 - 1; f = 14 + g - 14; mid = (x0 + x1) / 2; legs = {}
    for (x, y), c in B.items():
        if y >= f: legs[x + (spread + foot if x >= mid else -spread), y] = c
    lo = [x for x, _ in legs]; [legs.setdefault((x, f - 1), s['sleeve'][2] if x < mid else s['sleeve'][1]) for x in range(min(lo) + 1, max(lo))]
    return {(x, y + sq): c for (x, y), c in B.items() if y < f - 1 - sq}, legs
def bash_pose(s, i):
    """-> parts back to front, coordinates of the form"""
    k = box(s['body'])[3] - 15; cx = (box(s['body'])[0] + box(s['body'])[2]) / 2 - 6.5; P = []; pl = s['plume']; A = s['sleeve']
    at = lambda px, deg, hand: move(turn(px, deg, *s['grip']), round(hand[0] + cx - s['grip'][0]), hand[1] + k - s['grip'][1])
    r = lambda p, d, c: turn(p, d, c[0] + cx, c[1] + k); L = lambda a, b: limb((a[0] + cx, a[1] + k), (b[0] + cx, b[1] + k), A)
    sh = lambda w, h, deg, x, y: move(turn(shield(s, w, h), deg, w // 2, h // 2), round(x + cx), y + k)
    def back(a, c, dx, dy, flap, sway):
        for n, w in enumerate(s['wings']):      # in the leap and the slam the far wing is behind him
            if i == 0 or n == 0: P.append((move(r(bend(w, flap, 1 if n else -1), a if i != 1 else -14, c), dx - 4 * (i == 1), dy), True))
        if s['cape']: P.append((move(r(bend(s['cape'], sway, -1, True), a, c), dx, dy), True))
    if i == 0:      # coil: low, leaning away, the shield pulled back behind the hip
        up, legs = torso(s, 2, 2); a, c = -14, (7, 15); back(a, c, 0, 0, 2, 1)
        return P + [(move(r(bend(pl, 3, -1), a, c), 0, 3), True), (at(s['sword'], 62, (15, 13)), True), (L((9, 11), (14, 13)), True), (r(up, a, c) | legs, True), (L((5, 11), (-3, 12)), True), (sh(11, 14, -24, -14, 4), True)]
    if i == 1:      # launch: the whole body is an arrow behind the shield
        a, c = 38, (7, 9); f = box(s['body'])[3] - 1; body = {q: v for q, v in s['body'].items() if q[1] < f}; back(a, c, 0, -5, -2, -4)
        def leg(p, q): o = L(p, q); x, y = round(q[0] + cx), q[1] + k; o.update({(x - 1 + m, y - 2 + n): v for m, col in enumerate((A, A[0] + A[1] * 2 + A[2], A[1] + A[0] + A[1] + A[2])) for n, v in enumerate(col)}); return o
        return P + [(move(r(bend(pl, -4, -1), a - 14, c), 0, -5), True), (at(s['sword'], -112, (-4, 5)), True), (L((3, 5), (-2, 5)), True), (leg((2, 8), (-7, 11)), True), (leg((5, 10), (-2, 15)), True), (move(r(body, a, c), 0, -5), True), (L((13, 6), (20, 6)), True), (sh(12, 17, 9, 18, -4), True)]
    up, legs = torso(s, 2, 2, 3); a, c = 20, (7, 13); back(a, c, 0, 1, 2, -3)      # slam: weight on the front foot, the shield fills the picture
    return P + [(move(r(bend(pl, -3, -1), a - 10, (7, 14)), 0, 2), True), (at(s['sword'], -105, (-1, 12)), True), (r(up, a, c) | legs, True), (L((12, 9), (15, 8)), True), (sh(18, 25, 6, 12, -8), True)]      # his shield ends inside the shock wave
def bash(uid, V, S, ORG):
    s = ROWAN[uid]; out = []; bb = box(s['body']); gy = ORG[1] + bb[3] + 1; x = ORG[0] + round((bb[0] + bb[2]) / 2 + .5)
    for i in range(3):
        b, f = V(S, S, x, gy), V(S, S, x, gy); u = draw((bash_pose(s, i), {}), (S, S), ORG); g = []
        if i == 0:      # force is drawn into the shield
            for k in range(7): a = -2.7 + k * .52; r0 = 13 + k % 3 * 3; f.ray(x - 15, gy - 6, a, r0, r0 + 5 + k % 2 * 3, 'ta'[k % 2])
            b.ring(x, gy, 19, 5, 2, 'c'); b.ring(x, gy, 19, 5, 1, 'a'); f.star(x - 10, gy - 17, 5, 'taw')
            for dx, r in ((14, 3), (18, 2), (-12, 2)): b.el(x + dx, gy - 1, r, r * .8, 'L'); b.el(x + dx + .5, gy - 1.6, r * .6, r * .5, 'E')
        if i == 1:
            for y, l, c in ((-21, 26, 't'), (-17, 40, 'a'), (-13, 34, 'w'), (-9, 46, 't'), (-5, 30, 'a'), (-1, 38, 'c')):
                for k in range(l): (k > 5 or k % 2) and b.p(x - 12 - k - abs(y + 11) * .5, gy + y, c)
            for r, c in ((14, 'c'), (13, 't'), (12, 'a'), (11, 'w')):      # the bow wave in front of the shield
                for a in range(-62, 63): q = math.radians(a); f.p(x + 13 + math.cos(q) * r, gy - 10 + math.sin(q) * r * 1.15, c)
            for dx, r in ((-28, 4), (-34, 3), (-22, 2.4), (-40, 2)): b.el(x + dx, gy - 2, r, r * .8, 'L'); b.el(x + dx + 1, gy - 3, r * .6, r * .5, 'E')
            g = [tint(u, -22, (28, 116, 180), 70), tint(u, -12, (85, 204, 242), 110)]
        if i == 2:      # the flash of the contact bursts out from behind the shield
            hx, hy = x + 15, gy - 12
            for k in range(16):
                for w, c, m in ((3, 'Y', 1), (2.3, 'y', .92), (1.5, 'l', .82), (.8, 'w', .7)): b.ray(hx, hy, tau * k / 16 + .1, 5, (26 if k % 2 == 0 else 19) * m, c, w, .9)
            b.el(hx, hy, 14, 14, 'l'); b.el(hx, hy, 12, 12, 'w')
        out.append(stack((S, S), b.im, *g, u, f.im))
    return out

# ------------------------------------------------------------------ Fern
FERN = {'hero_bow_f2': dict(back=[(cells(fern2[0]), 'T'), (cells(fern2[1]), 'C')], body=cells(fern2[3]), over=[], arm='dfD', wood='nmi', tip='dfF', wings=[]),
        'hero_bow_f3': dict(back=[(cells(fern3[0]), 'C')], body=cells(fern3[2]), over=[cells(fern3[1])], arm='lyY', wood='Yyl', tip='dfF', wings=[]),
        'hero_bow_f4': dict(back=[(cells(fern4[2]), 'C'), (cells(fern4[3]), 'T'), (cells(fern4[4]), 'T')], body=cells(fern4[5]), over=[], arm='AxX', wood='Yyl', tip='XxA', wings=[cells(w) for w in fern4[:2]])}
HAND = 9      # height of the arrow over the ground
def bow(r, pull, wood, tip):
    """A bow of radius r with its grip at (0, 0), the string drawn back by `pull` pixels -> bow, string"""
    b, s = {}, {}
    for k in range(-80, 81):
        a = k / 80; y = a * r; x = -a * a * r * .42
        for j, c in enumerate(wood if abs(a) < .72 else tip): b[round(x) - 1 + j, round(y)] = c
    for t in (-1, 1): b[round(-r * .42) - 1, t * round(r)] = tip[2]; b[round(-r * .42) - 2, t * (round(r) + 1)] = tip[1]
    for k in range(41):
        for t in (-1, 1): s[round(-r * .42 - pull * (1 - k / 40)), round(t * r * k / 40)] = 'w'
    return b, s
def shot_pose(s, i):
    """-> parts back to front, the grip and the hand on the string"""
    lean, sq, back, r, pull = ((-6, 1, 0, 9, 6), (-12, 2, -2, 11, 9), (-20, 1, -7, 9, -1))[i]; B = s['body']; x0, _, x1, y1 = box(B); mid = (x0 + x1) / 2; f = y1 - 1; up, feet, P = {}, {}, []
    for (x, y), c in B.items():
        if y >= f: feet[x + (-2 if x < mid else 2) + (0 if i < 2 else back + (3 if x < mid else 0)), y] = c
        elif y < f - sq: up[x, y + sq] = c
    T = lambda p: move(turn(p, lean, round(mid), f), back, 0); A = s['arm']; g = (round(mid) + 12 + back + (i > 0), y1 + 1 - HAND); b, st = bow(r, pull, s['wood'], s['tip']); h = (round(g[0] - r * .42 - pull), g[1]); sy = f - 5 + sq
    for n, w in enumerate(s['wings']): P.append((T(move(bend(w, (-2, -4, 6)[i], 1 if n else -1), 0, sq)), True))
    for px, role in s['back']: P.append((T(move(bend(px, (1, 2, -4)[i], -1) if role == 'C' else px, 0, sq)), True))
    P += [(feet, True), (T(up), True)] + [(T(move(o, 0, sq)), True) for o in s['over']]; e = round(mid)
    P += [(limb((e + 3 + back, sy), (g[0] - 1, g[1]), A), True), (move(b, *g), True), (move(st, *g), False)]
    if i < 2: P += [(limb((e - 1 + back, sy), h, A[:2]), True), ({(h[0] + a, h[1] + b): 's' for a in (0, 1) for b in (0, 1)}, True)]
    else: P += [(limb((e - 2 + back, sy - 1), (e - 11 + back, sy - 4), A), True), ({(e - 12 + back + a, sy - 5 + b): 's' for a in (0, 1) for b in (0, 1)}, True)]
    return P, g, h
def shot(uid, V, S, ORG):
    s = FERN[uid]; out = []; bb = box(s['body']); gy = ORG[1] + bb[3] + 1; x = ORG[0] + round((bb[0] + bb[2]) / 2)
    for i in range(3):
        P, g, h = shot_pose(s, i); b, f = V(S, S, x, gy), V(S, S, x, gy); y = ORG[1] + g[1]
        if i < 2:
            hx = ORG[0] + h[0]; tip = ORG[0] + g[0] + (7, 9)[i]
            for q in range(hx, tip): f.p(q, y, 'mw'[i]); i and [f.p(q, y + j, 'l' if abs(j) == 1 else 'F', 255 if abs(j) == 1 else 150) for j in (-2, -1, 1, 2)]
            for d in range((4, 7)[i]): [f.p(tip + 1 - d, y + j, 'hw'[i] if j < 1 else 'gl'[i]) for j in range(-(d + 1) // 2, (d + 1) // 2 + 1)]
        if i == 1:
            for q in range(3): R = 7 + q * 5; [f.p(tip + math.cos(a / 30) * R * .45, y + math.sin(a / 30) * R, 'lFf'[q]) for a in range(0, 189) if (a // 9 + q) % 4]      # rings that close on the arrow head
            for k in range(12):      # leaves drawn in
                a = k * 2.4; d = 13 + k % 4 * 4; px, py = tip + 2 + math.cos(a) * d, y + math.sin(a) * d * .8; f.p(px, py, 'F'); f.p(px + 1, py, 'f'); f.p(px, py + 1, 'd')
            b.ring(x, gy, 17, 5, 2, 'f'); b.ring(x, gy, 17, 5, 1, 'F'); f.star(tip, y, 6, 'Flw')
        if i == 2:
            for dx, r in ((-14, 3.4), (-20, 2.6), (-9, 2.2), (-26, 1.8)): b.el(x + dx, gy - 1, r, r * .8, 'L'); b.el(x + dx + 1, gy - 2, r * .6, r * .5, 'E')
        out.append(stack((S, S), b.im, draw((P, {}), (S, S), ORG), f.im))
    return out
CLIPS = {**{u: ('shieldBash', bash) for u in ROWAN}, **{u: ('powerShot', shot) for u in FERN}}

LANE = 9      # height of the damage lane of Power Shot in drawn pixels (half width 0.35 units, BattleSkills.cs)
def lance(V, L):
    """The arrow of Power Shot with a trail of L pixels: a head as tall as the lane, a core of light, two ribbons around it"""
    v = V(L + 13, LANE + 4, 0, 0); x, y = L + 10, (LANE + 3) // 2
    for d in range(L):
        t = d / L; w = 2.6 * (1 - t) ** .7
        for j in range(-4, 5):
            if abs(j) <= w: v.p(x - 9 - d, y + j, 'w' if abs(j) <= w * .35 else 'l' if abs(j) <= w * .7 else 'F', round(255 * (1 - t * .75)))
        for q, c in ((0, 'f'), (math.pi, 'y')):
            u = math.sin(d * .32 + q) * (LANE / 2 - .5) * min(1, d / 6 + .2)
            if t < .6 or d % 3: v.p(x - 9 - d, y + u, c); v.p(x - 9 - d, y + u + 1, 'd' if c == 'f' else 'Y')
    for d in range(12):
        w = d * .42 if d < 9 else 4.2 - (d - 8) * 1.3
        for j in range(-6, 7):
            if abs(j) <= w + 1: v.p(x - d, y + j, 'k' if abs(j) > w else 'w' if j <= 0 and abs(j) < w * .55 else 'l' if j <= 0 else 'y')
    return v.im
PROPS = {'arrow_power': 10, 'arrow_power_mid': 26, 'arrow_power_long': 48}      # the trail grows while it flies

# ------------------------------------------------------------------ effects, all turned towards the target
ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
REACH = 29      # drawn pixels from Rowan's feet to the edge of the blow (BashRadius, 120 degrees)
def f_bash(v, i, n):
    x, y = v.cx, v.cy; t = i / (n - 1); g = ease(t * 2.2 + .45); f = max(0., (t - .35) / .65); hx = x + 19; inside = lambda a, b: math.hypot(a - x, b - y) <= REACH * g and abs(math.degrees(math.atan2(b - y, a - x))) <= 60
    q = lambda a, b, c, al=255: inside(a, b) and v.p(a, b, c, al)
    for k in range(9):      # the broken ground
        a = math.radians(-54 + k * 13.5); u, w = x + math.cos(a) * 7, y + math.sin(a) * 7
        for j in range(int(21 * g)): u += math.cos(a); w += math.sin(a) + (-.45, .45)[(j // 3 + k) % 2]; (f < .6 or j % 3) and (q(u, w + 1, 'N'), q(u, w, 'k'))
    if i < 6:
        for k in range(16):
            a = tau * k / 16 + .1; R = (13 if k % 2 else 21) * min(1, .75 + i * .15); r0 = 0 if i < 3 else R * (i - 2) / 4.5
            for w, c, m in ((2.4, 'Y', 1), (1.7, 'y', .9), (1, 'l', .78), (.4, 'w', .65)):
                for e in range(int(r0 * 2), int(R * m * 2)):
                    r = e / 2; z = w * (1 - r / R) * (1 - i / 7)
                    for j in range(-round(z), round(z) + 1): q(hx + math.cos(a) * r - math.sin(a) * j, y + math.sin(a) * r + math.cos(a) * j, c)
    if i < 3:
        for R, c in (((11, 9, 5)[i], 'l'), ((9, 6, 2)[i], 'w')): [q(hx + a, y + b, c) for a in range(-R, R + 1) for b in range(-R, R + 1) if a * a + b * b <= R * R]
    for a in range(-590, 591):      # the shock wave, thickest in the middle, it ends on the edge of the area
        d = a / 10; W = (4.6 - 3.4 * f) * (1 - .7 * (d / 60) ** 2)
        if f > .4 and (a // 40) % 3 == 0: continue
        for j in range(math.ceil(W)): r = REACH * g - .5 - j; m = math.radians(d); q(x + math.cos(m) * r, y + math.sin(m) * r, 'watT'[min(3, int(j * 4 / max(1, W)))])
    for k in range(8):      # stones
        a = math.radians(-50 + k * 14.3); d = 10 + (13 + k % 3 * 2) * ease(t * 1.3); s = (1.7 if k % 2 else 1.1) * (1 - t * .5); u, w = x + math.cos(a) * d, y + math.sin(a) * d
        if 0 < t < .92: v.el(u, w, s + 1, s + 1, 'k'); v.el(u, w, s, s, '4'); v.p(u + .5, w - .5, 'h')
def f_aim(v, i, n):
    for d in range(12, v.w - 3):      # dashes that run to where the arrow will fly
        if (d - i * 2) % 8 < 4 and d < (i + 2) / n * v.w * 1.7: a = round(225 * (1 - d / v.w) ** .6); v.p(d, v.cy, 'w' if i >= n - 2 else 'l', a); i >= n - 3 and v.p(d, v.cy + 1, 'F', a)
def f_muzzle(v, i, n):
    x, y = v.cx, v.cy; t = i / (n - 1); R = 8 + 8 * ease(t * 1.6 + .2); f = 1 - t
    for k, a in enumerate((-.75, -.4, .4, .75, -1.15, 1.15)): L = (22 - k * 1.6) * min(1, .7 + t); r0 = 6 + 16 * t; v.ray(x + 2, y, a, r0, L, 'l', 1.2 * f); v.ray(x + 2, y, a, r0, L * .75, 'w')
    for d, c in ((0, 'f'), (1, 'F'), (2, 'l'), (3, 'w')):
        if d < 4 * f + .5: [v.p(x + 3 + 5 * t + math.cos(a / 40) * (R - d) * .38, y + math.sin(a / 40) * (R - d), c) for a in range(252) if t < .6 or a // 14 % 3]
    if i < 2: v.el(x + 3, y, 4 - i, 6 - i * 2, 'w')
def f_hit(v, i, n):
    x, y = v.cx, v.cy; t = i / (n - 1); e = ease(t * 1.7 + .35)
    for k in range(8):
        a = tau * k / 8 + .2; L = 13 * e * (1 if k % 2 else .65); r0 = L * max(0., t * 1.3 - .15)
        if r0 < L: v.ray(x, y, a, r0, L, 'Y', 1.6 * (1 - t)); v.ray(x, y, a, r0, L * .9, 'y', 1 * (1 - t)); v.ray(x, y, a, r0, L * .7, 'w')
    if t < .75: v.ring(x, y, 3 + 5 * e, 6 + 7 * e, 1.5 * (1 - t) + .3, 'w' if t < .4 else 'F')
    if i < 2: v.el(x, y, 4 - i, 4 - i, 'w')
    for k in range(6): a = -2.6 + k * .42; d = 7 + 7 * e; u, w = x + math.cos(a) * d, y + math.sin(a) * d + 5 * t * t; v.p(u, w, 'F'); v.p(u + 1, w, 'f')
# key: painter, cell w, h, pivot x, y in drawn pixels, frames, rate, texels per pixel (2: turned on the field, 3: worn by a unit, see ON_UNIT)
EFFECTS = {'shield_bash': (f_bash, 34, 57, 2, 28, 8, 24, 2), 'power_aim': (f_aim, 122, 5, 2, 2, 7, 20, 2), 'power_muzzle': (f_muzzle, 32, 41, 4, 20, 6, 24, 2), 'power_hit': (f_hit, 33, 33, 16, 16, 7, 24, 3)}
def build(V, out):
    items = []
    for key, (fn, w, h, cx, cy, n, fps, K) in EFFECTS.items():
        cols = min(n, 2048 // (w * K)); rows = -(-n // cols); S = Image.new('RGBA', (cols * w, rows * h))
        for i in range(n): v = V(w, h, cx, cy); fn(v, i, n); S.paste(v.im, (i % cols * w, i // cols * h))
        S.resize((S.width * K, S.height * K), 0).save(f'{out}/{key}.png')
        items.append(dict(key=key, file=key, cols=cols, rows=rows, frames=n, fw=w * K, fh=h * K, fps=fps, loop=False, pivotX=(cx + .5) / w, pivotY=1 - (cy + .5) / h))
    return items
