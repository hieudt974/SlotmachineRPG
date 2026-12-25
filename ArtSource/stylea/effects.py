"""The battle effects of the style A set: python effects.py [--install]. The six field effects of the bosses are drawn in bosses.py,
the ones that cover a damage area and the marks of the conditions in areas.py.

Flat clusters of 3 or 4 tones with a white core and no outline. A drawn pixel is as large as a pixel of a unit: 2 texels at scale 0.6 for
effects that cover an area, 3 texels at scale 0.4 for the ones worn by a unit (ON_UNIT here, onUnit in Views.cs), which shrink and grow with the units.
Names, frame counts, rates and pivots stay as they are in vfx.json, so nothing in the battle code has to change its timing."""
import json, math, os, random, sys
import areas, bosses, skills
from PIL import Image
from pal import C
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art')
OUT = ART if '--install' in sys.argv else os.path.join(HERE, 'out'); tau = math.tau
ON_UNIT = set('''hit_spark hit_slash crit_hit smoke_poof merge_burst summon_beam heal shield_up stun_stars burn_status slow_status buff_up coin_burst devour_chomp dash_trail
 level_up claw_swipe mon_thorn_hit mon_mire_hit mon_sand_hit mon_rock_hit mon_howl_hit mon_band_hit mon_fort_hit'''.split())
OLD = {'hit_spark': .55, 'crit_hit': .7, 'smoke_poof': .9, 'merge_burst': .75, 'heal': .7, 'heal_ring': .8, 'shield_up': .7, 'sun_zone': 1, 'lightning_strike': .7, 'ice_burst': .65, 'magic_circle': 1.2, 'water_wave': .65,
       'ground_slam': .8, 'stun_stars': .7, 'buff_up': .8, 'coin_burst': .7, 'confetti': 1.2, 'star_fall': .8, 'boulder': 1.2, 'devour_chomp': .7, 'dash_trail': .7, 'level_up': .8, 'beam_arcane': 1,
       **{k: .6 for k in ('hit_slash', 'axe_whirl', 'explosion_small', 'explosion_big', 'summon_beam', 'ice_lance')}}     # BaseScale before this set
OLD_SIZE = json.load(open(os.path.join(HERE, 'vfx_sizes.json')))      # cell sizes of the set this one replaces

class V:
    def __init__(s, w, h, cx, cy): s.w, s.h, s.cx, s.cy = w, h, cx, cy; s.im = Image.new('RGBA', (w, h)); s.P = s.im.load()
    def p(s, x, y, c, a=255):
        x, y = math.floor(x + .5), math.floor(y + .5)
        if 0 < x < s.w - 1 and 0 < y < s.h - 1: s.P[x, y] = C[c][:3] + (a,)
    def wipe(s, x, y):
        x, y = round(x), round(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.P[x, y] = (0, 0, 0, 0)
    def el(s, x, y, rx, ry, c, a=255, keep=None):
        if rx <= 0 or ry <= 0: return
        for j in range(int(y - ry) - 1, int(y + ry) + 2):
            for i in range(int(x - rx) - 1, int(x + rx) + 2):
                if ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2 <= 1 and (not keep or keep(i, j)): s.p(i, j, c, a)
    def ring(s, x, y, rx, ry, t, c, a=255, keep=None):
        if rx <= 0 or ry <= 0: return
        for j in range(int(y - ry) - 1, int(y + ry) + 2):
            for i in range(int(x - rx) - 1, int(x + rx) + 2):
                if ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2 <= 1 < ((i - x) / max(.3, rx - t)) ** 2 + ((j - y) / max(.3, ry - min(t, ry * .45))) ** 2 and (not keep or keep(i, j)): s.p(i, j, c, a)
    def hole(s, x, y, rx, ry):
        for j in range(s.h):
            for i in range(s.w):
                if rx > 0 and ry > 0 and ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2 <= 1: s.wipe(i, j)
    def ray(s, x, y, a, r0, r1, c, w=0, sq=1):
        if r1 <= r0: return
        n = max(1, int((r1 - r0) * 2))
        for k in range(n + 1):
            r = r0 + (r1 - r0) * k / n; q = w * (1 - k / n)
            for t in range(-round(q), round(q) + 1): s.p(x + math.cos(a) * r - math.sin(a) * t, y + (math.sin(a) * r + math.cos(a) * t) * sq, c)
    def star(s, x, y, r, c):
        for k in range(int(r), -1, -1):
            q = c[-1] if k <= r * .4 else c[-2]
            for a, b in ((k, 0), (-k, 0), (0, k), (0, -k)): s.p(x + a, y + b, q)
    def map(s, m, x, y):
        for j, r in enumerate(m.strip('\n').split('\n')):
            for i, c in enumerate(r):
                if c not in '. ': s.p(x + i, y + j, c)
ease = lambda t: 1 - (1 - t) ** 3
cl = lambda v: max(0.0, min(1.0, v))
def rnd(k): return random.Random(k)

# every painter: (v, t in 0..1, frame, frames, colours dark..light, options)
def burst(v, t, i, n, c, r=None, rays=8, sq=1, **_):
    """impact star: full size on the first frame, then the spokes fly apart"""
    R = (r or min(v.w * .5, v.h * .5 / sq)) - 1; x, y = v.cx, v.cy; e = ease(cl(t * 1.1 + .35)); q = 1 - t
    for k in range(rays):
        a = tau * k / rays + .2; L = R * e * (1 if k % 2 == 0 else .68); s0 = L * cl(t * 1.5 - .2)
        for m, col in enumerate(c[:3]): v.ray(x, y, a, s0, s0 + (L - s0) * (1 - m * .22), col, max(0, (2.2 - m * .8) * q), sq)
    if t < .45: v.el(x, y, R * .36 * (1 - t), R * .36 * (1 - t) * sq, c[-2]); v.el(x, y, R * .24 * (1 - t), R * .24 * (1 - t) * sq, c[-1])
    for k in range(5): a = k * 2.4 + .7; d = R * (.4 + .6 * e); t < .9 and v.p(x + math.cos(a) * d, y + math.sin(a) * d * sq, c[-2])
def slash(v, t, i, n, c, a0=-2.3, a1=.9, r=None, sq=1, thick=.42, ox=0, oy=0, spark=True, **_):
    R = (r or min(v.w, v.h) * .5) - 1; x, y = v.cx + ox, v.cy + oy; head = cl(t * 2.6 + .3); tail = cl((t - .2) * 1.6)
    for m, col in enumerate(c[:3]):
        for j in range(160):
            u = tail + (head - tail) * j / 159
            if head <= tail: break
            a = a0 + (a1 - a0) * u; th = R * thick * (1 - t) ** .7 * math.sin(math.pi * min(1, .08 + (j / 159) * .84)) * (1 - m * .33)
            for q in range(int(th * 2) + 1): v.p(x + math.cos(a) * (R - q / 2), y + math.sin(a) * (R - q / 2) * sq, col)
    if spark and t < .75:
        a = a0 + (a1 - a0) * head
        for k in range(4): d = R * (.7 + k * .12) + t * 4; v.p(x + math.cos(a - k * .3) * d, y + math.sin(a - k * .3) * d * sq, c[-1 if k % 2 else -2])
def whirl(v, t, i, n, c, **_):
    R = min(v.cx, v.w - 1 - v.cx, v.cy / .6, (v.h - 1 - v.cy) / .6) - 1; f = 1 - cl((t - .65) / .35)      # room from the pivot to the nearest edge: the ring is never cut
    for k in range(2):
        a = t * tau * 1.6 + k * math.pi
        for m, col in enumerate(c[:3]):
            for j in range(90):
                u = j / 89; b = a - 2.3 * u * f; th = R * .34 * (1 - u) * (1 - m * .3) * f
                for q in range(int(th * 2) + 1): v.p(v.cx + math.cos(b) * (R - q / 2), v.cy + math.sin(b) * (R - q / 2) * .6, col)
def claw(v, t, i, n, c, k=3, **_):
    H = min(v.w, v.h) * .5 - 1; g = cl(t * 3 + .35); tl = cl((t - .3) * 1.5)
    for q in range(k):
        o = (q - (k - 1) / 2) * H * .5
        for j in range(60):
            u = tl + (g - tl) * j / 59
            if g <= tl: break
            x = v.cx - H * .55 + u * H * 1.1 + o * .55 + 2 * math.sin(math.pi * u); y = v.cy - H * .9 + u * H * 1.8 - o * .4; w = max(0, H * .16 * math.sin(math.pi * u) * (1 - t))
            for z in range(-round(w), round(w) + 1): v.p(x + z, y, c[0] if z < 0 else c[1])
            v.p(x, y, c[2])
def boom(v, t, i, n, c, seed=3, smoke='45', ground=True, **_):
    """fireball that swells, opens and turns to smoke, standing on the pivot"""
    R = min(v.w * .5, (v.w - v.cx) * 1.05, v.cy * .62) - 1; x = v.cx; y = v.cy - R * .75 if ground else v.cy; e = ease(cl(t * 2.4 + .25)); fade = cl((t - .4) / .6); r = rnd(seed)
    P = [(tau * k / 9 + r.random() * .5, r.uniform(.42, .62), r.uniform(.26, .4)) for k in range(9)]
    if i == 0:
        for k in range(8): v.ray(x, y, tau * k / 8 + .39, 0, R * (1 if k % 2 else .8), c[-2], R * .2)
        v.el(x, y, R * .62, R * .62, c[-1]); v.el(x, y, R * .4, R * .4, 'w'); return
    if fade < 1:
        cols = c if fade < .25 else (smoke[0], smoke[1], c[0], c[1]) if fade < .5 else (smoke[0], smoke[1])
        for m, col in enumerate(cols):
            f = 1 - m * .2 - (.22 * fade if m > 1 else 0)
            for a, d, q in P: v.el(x + math.cos(a) * d * R * e * (1 + fade * .25), y + math.sin(a) * d * R * e - fade * R * .35 - (m * .5), q * R * f * (1 - fade * .75), q * R * f * (1 - fade * .75), col)
            if fade < .35: v.el(x, y, R * .46 * f * e, R * .46 * f * e, col)
        if fade > .3: v.hole(x + 1, y - fade * R * .3 + 1, R * .55 * fade, R * .5 * fade)
    if ground and t < .7: v.ring(x, v.cy, min(v.w - v.cx, v.cx, v.w * .5) * ease(cl(t * 1.5)) - 1, max(1, v.cy and (v.h - v.cy) * .8 * ease(cl(t * 1.5))), 1.4, c[1])
    for k in range(9):
        a = -math.pi * (k + .5) / 9; d = R * (.5 + 1.0 * ease(t)); yy = y + math.sin(a) * d + 6 * t * t; t < .85 and v.p(x + math.cos(a) * d * 1.2, yy, c[2 if k % 2 else 1])
def poof(v, t, i, n, c, **_):
    e = ease(cl(t * 1.4 + .2)); q = 1 - t
    for m, col in enumerate(c[:3]):
        for k in range(7): a = tau * k / 7 + .3; d = v.w * (.33 if k % 2 else .22) * e; r = v.w * ((.2 if k % 3 else .26) - m * .05) * q + .4; v.el(v.cx + math.cos(a) * d + m * .6, v.cy + math.sin(a) * d * .7 - 3 * t - m * .7, r, r, col)
    if t > .35: v.hole(v.cx, v.cy - 3 * t, v.w * .3 * (t - .2), v.h * .25 * (t - .2))
def merge(v, t, i, n, c, **_):
    R = min(v.w, v.h) * .5 - 1
    if t < .3:
        u = t / .3
        for k in range(8): a = tau * k / 8 + u; d = R * (1 - u * .8); v.ray(v.cx, v.cy, a, d * .75, d, c[k % 3], 1 - u)
        v.el(v.cx, v.cy, 2 + R * .28 * u, 2 + R * .28 * u, c[-2]); v.el(v.cx, v.cy, 1 + R * .16 * u, 1 + R * .16 * u, c[-1])
    else: burst(v, (t - .3) / .7, i, n, c, rays=12); t < .85 and v.ring(v.cx, v.cy, R * ease((t - .3) / .7), R * ease((t - .3) / .7), 1.2, c[1])
def column(v, t, i, n, c, up=False, chev=False, **_):
    """beam of light that lands on a ring"""
    y = v.cy; W = v.w * .5 - 2; g = ease(cl(t * 4)); f = 1 - cl((t - .55) / .45)
    v.ring(v.cx, y, W * g, min(v.h - y - 1, W * .32) * g, 1.4, c[0]); f > .3 and v.ring(v.cx, y, W * .72 * g, min(v.h - y - 1, W * .32) * .7 * g, 1.1, c[1])
    for m, col in enumerate(c[:3]):
        w = W * (.62 - m * .2) * f * (.6 + .4 * g); top = (1 - g) * y if not up else y * (1 - g)
        for j in range(int(top), int(y) + 1):
            k = w * (1 + .35 * (j / y) ** 3) * (.75 if j < y * .12 else 1)
            for x in range(-round(k), round(k) + 1):
                if f > .75 or (x * 3 + j * 2 + i) % 7 or m: v.p(v.cx + x, j, col)
    if f > 0: v.el(v.cx, y, W * .55 * f, max(1, W * .14 * f), c[-1])
    for k in range(9): a = (t * 1.3 + k * .37) % 1; x = v.cx + math.sin(k * 2.4) * W * .9; yy = y - a * y * .95; (v.map(f'.{c[-1]}.\n{c[1]}.{c[1]}', x - 1, yy) if chev else v.p(x, yy, c[-1 if k % 2 else 1]))
def heal(v, t, i, n, c, **_):
    W = v.w * .5 - 1; f = 1 - cl((t - .6) / .4); g = ease(cl(t * 3)); v.ring(v.cx, v.cy, W * g, max(1.5, W * .36 * g), 1.5, c[0]); f > .5 and v.ring(v.cx, v.cy, W * .65 * g, W * .22 * g, 1, c[1])
    for k in range(4):
        a = t * 1.25 - k * .13
        if 0 < a < 1: x = v.cx + (-1, 1, -.2, .5)[k] * W * .62; y = v.cy - 1 - a * (v.cy - 4); col = c[1] if a < .75 else c[0]; v.map(f'.{col}.\n{col}w{col}\n.{col}.', x - 1, y - 1)
def aura(v, t, i, n, c, ry=None, marks='plus', fill=70, spin=True, **_):
    """looping ground ring"""
    W = v.w * .5 - 1.5; H = min(v.h - v.cy - 1.5, v.cy, W * .5); a = tau * i / n
    v.el(v.cx, v.cy, W, H, c[0], fill); v.ring(v.cx, v.cy, W, H, 1.5, c[0]); v.ring(v.cx, v.cy, W * (.78 + .05 * math.sin(a)), H * (.78 + .05 * math.sin(a)), 1.1, c[1], keep=lambda x, y: (math.atan2((y - v.cy) / H, (x - v.cx) / W) - a * .5 * spin) % (tau / 6) < .62)
    for k in range(6):
        u = (i / n + k / 6) % 1; b = k * 2.4; x = v.cx + math.cos(b) * W * .62; y = v.cy + math.sin(b) * H * .5 - u * min(v.cy - 3, v.h * .55); col = c[-1] if u < .6 else c[1]
        if marks == 'plus' and k % 2 == 0: v.map(f'.{col}.\n{col}w{col}\n.{col}.', x - 1, y - 1)
        else: v.p(x, y, col); u < .5 and v.p(x, y + 1, c[1])
def dome(v, t, i, n, c, **_):
    a = tau * i / n; rx = v.w * .5 - 1.5; ry = min(v.cy, v.h) * .5; y = v.cy - ry + 1
    v.el(v.cx, y, rx, ry, c[1], 60); v.ring(v.cx, y, rx, ry, 1.4, c[0]); v.ring(v.cx, y, rx - 1.2, ry - 1.2, 1.1, c[1]); sh = (i / n) * 2 - .5
    for j in range(int(y - ry) + 3, int(y + ry) - 2):
        x = v.cx - rx + (sh * 2 * rx) + (y - j) * .5
        for q in (0, 1, 3):
            if ((x + q - v.cx) / (rx - 2)) ** 2 + ((j - y) / (ry - 2)) ** 2 < 1: v.p(x + q, j, c[2])
    v.map(f'{c[-1]}{c[-1]}.\n{c[-1]}..', v.cx + rx * .35, y - ry * .62)
def sun(v, t, i, n, c, **_):
    aura(v, t, i, n, c, marks='dot', fill=100); a = tau * i / n; W = v.w * .5 - 2; H = min(v.h - v.cy - 1.5, W * .5)
    for k in range(8): b = tau * k / 8 + a / 8; v.p(v.cx + math.cos(b) * W * .5, v.cy + math.sin(b) * H * .5, c[-1]); v.p(v.cx + math.cos(b) * W * .4, v.cy + math.sin(b) * H * .4, c[1])
    for k in range(5):
        x = v.cx + (k - 2) * W * .36; h = v.cy * (.55 + .3 * math.sin(a + k * 1.7))
        for j in range(int(h)): (j + i) % 4 != 3 and v.p(x, v.cy - j - 2, c[1] if j < h * .6 else c[0], 150)
def zap(v, t, i, n, c, **_):
    y = v.cy; k = i // 2; r = rnd(k + 5); f = 1 - cl((t - .35) / .5)
    if t < .16: v.ring(v.cx, y, 3 + 8 * t / .16, 1 + 2.6 * t / .16, 1, c[0]); [v.p(v.cx + r.uniform(-1.5, 1.5), r.uniform(0, y), c[1]) for _ in range(6)]; return
    if f > .25:
        P = [(v.cx + 3, 0)] + [(v.cx + r.uniform(-1, 1) * v.w * .22, y * q) for q in (.22, .38, .55, .72, .86)] + [(v.cx, y)]
        for w, col in ((2 if f > .8 else 1, c[0]), (1 if f > .8 else 0, c[1]), (0, c[-1])):
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                for q in range(30): u = q / 29; [v.p(x0 + (x1 - x0) * u + z, y0 + (y1 - y0) * u, col) for z in range(-w, w + 1)]
        x0, y0 = P[3]
        for q in range(9): v.p(x0 + q * (1 if k % 2 else -1), y0 + q * .8 + (q // 3 % 2), c[1])
    e = ease(cl((t - .16) * 2)); W = v.w * .5 - 1
    for col, m in ((c[0], 1), (c[1], .66), (c[-1], .35)): f > .3 and v.el(v.cx, y, W * m * f, max(1, W * .22 * m * f), col)
    v.ring(v.cx, y, W * e, W * .26 * e, 1, c[0])
    for q in range(8): b = -math.pi * (q + .5) / 8; d = W * e * .9; t < .85 and v.p(v.cx + math.cos(b) * d, y + math.sin(b) * d * .7 + 5 * t * t, c[1 + q % 2])
def ice(v, t, i, n, c, seeds=5, **_):
    g = ease(cl(t * 4 + .15)); f = cl((t - .6) / .4); W = v.w * .5 - 3; r = rnd(4)
    v.el(v.cx, v.cy, W * g, max(1.2, W * .16), c[0]); v.el(v.cx, v.cy, W * .8 * g, max(1, W * .1), c[1])
    S = sorted([(((k + .5) / seeds * 2 - 1), r.uniform(.6, 1)) for k in range(seeds)], key=lambda q: -abs(q[0]))
    for u, q in S:
        h = (v.cy - 2) * (1 - abs(u) * .62) * q * g * (1 - f); w = max(1.6, W * .19 * (1 - abs(u) * .4)); x0 = v.cx + u * W * .85
        for j in range(int(h) + 1):
            z = 1 - j / max(1, h); k = round(w * min(1, z * 1.8))
            for x in range(-k, k + 1): v.p(x0 + x + u * 5 * j / max(1, v.cy), v.cy + 1 - j, c[0] if x < -k / 2 else c[1] if x < k * .4 else c[2])
            j > h * .6 and v.p(x0 + u * 5 * j / max(1, v.cy), v.cy + 1 - j, c[-1])
    if f > 0:
        for k in range(12): a = k * 2.4; d = W * (.3 + f * .8); v.p(v.cx + math.cos(a) * d, v.cy - v.cy * .35 + math.sin(a) * d * .5 + f * f * 6, c[1 + k % 3])
def lance(v, t, i, n, c, **_):
    L = v.w - v.cx - 2; g = ease(cl(t * 3 + .2)); f = cl((t - .45) / .55); H = v.h * .5 - 1
    for m, col in enumerate(c):
        h = H * (.55 - m * .13) * (1 - f)
        for x in range(int(L * f * .8), int(L * g) + 1):
            k = h * min(1, (L * g - x) / 6) * min(1, x / 4 + .3)
            for y in range(-round(k), round(k) + 1): v.p(v.cx + x, v.cy + y, col)
    for k in range(9): x = L * ((k + .5) / 9); y = math.sin(k * 2.7) * H * (.4 + .5 * t); x < L * g and v.map(f'.{c[1]}\n{c[2]}.', v.cx + x, v.cy + y)
def bolt(v, t, i, n, c, **_):
    x = v.cx; R = v.h * .32; a = tau * i / n
    for m, col in enumerate(c):
        for k in range(int(x) - 1):
            u = 1 - k / x; h = R * (1 - m * .25) * u * (.8 + .2 * math.sin(k * .8 + a * 2)); [v.p(x - k, v.cy + y, col) for y in range(-round(h), round(h) + 1) if u > .15 * m + .1]
        q = R * (1.15 - m * .25); [v.p(x + z, v.cy + y, col) for z in range(int(R * 2.4)) for y in range(-round(q * (1 - z / (R * 2.4))), round(q * (1 - z / (R * 2.4))) + 1)]
    for k in range(5): u = (i / n + k / 5) % 1; v.p(x * (1 - u), v.cy + math.sin(k * 2.2) * v.h * .4, c[1 + k % 2])
def beam(v, t, i, n, c, **_):
    H = v.h * .5 - 1; a = tau * i / n
    for m, col in enumerate(c):
        for x in range(int(v.cx) + 1, v.w - 1): h = H * (.62 - m * .16) * min(1, (x - v.cx + 2) / 5) * (1 + .16 * math.sin(x * .45 - a * (1 + m % 2))); [v.p(x, v.cy + y, col) for y in range(-round(h), round(h) + 1)]
    for k in range(8): x = v.cx + ((i / n + k / 8) % 1) * (v.w - v.cx); v.p(x, v.cy + math.sin(k * 1.9 + a) * H * .85, c[1 + k % 2])
    v.el(v.cx + 3, v.cy, 4, H * .8, c[1]); v.el(v.cx + 3, v.cy, 2.4, H * .5, c[-1])
def frost(v, t, i, n, c, **_):
    aura(v, t, i, n, c, marks='dot', fill=110, spin=False); W = v.w * .5 - 2; H = min(v.h - v.cy - 1, W * .5)
    for k in range(7): b = tau * k / 7; x = v.cx + math.cos(b) * W * .55; y = v.cy + math.sin(b) * H * .55; h = 3 + k % 3; [v.p(x, y - j, c[1] if j < h - 1 else c[-1]) for j in range(h)]; (i // 2 + k) % 6 == 0 and v.star(x, y - h, 2, c)
def rune(v, t, i, n, c, **_):
    g = ease(cl(t * 3 + .1)); f = 1 - cl((t - .7) / .3); W = (v.w * .5 - 1.5) * g; H = min(v.h * .5 - 1.5, W * .5) * g; a = t * 2.4
    v.el(v.cx, v.cy, W, H, c[0], int(100 * f)); v.ring(v.cx, v.cy, W, H, 1.4, c[1] if f > .4 else c[0]); f > .3 and v.ring(v.cx, v.cy, W * .72, H * .72, 1, c[0])
    if f > .3:
        for k in range(6):
            p, q = a + tau * k / 6, a + tau * (k + 2) / 6
            for z in range(24): u = z / 23; v.p(v.cx + (math.cos(p) * (1 - u) + math.cos(q) * u) * W * .7, v.cy + (math.sin(p) * (1 - u) + math.sin(q) * u) * H * .7, c[1])
            v.p(v.cx + math.cos(p) * W * .86, v.cy + math.sin(p) * H * .86, c[-1])
    for k in range(5): u = (t * 1.5 + k / 5) % 1; v.p(v.cx + math.cos(k * 2.4) * W * .8, v.cy - u * v.h * .4, c[-1])
def fog(v, t, i, n, c, **_):
    W = v.w * .5 - 2; a = tau * i / n; B = [(-.72, .1, .5), (-.36, -.5, .72), (.02, -.15, .85), (.38, -.55, .68), (.74, 0, .5), (-.1, .35, .6), (.5, .35, .55)]; R = v.h * .42; y = v.h * .56
    for m, col in enumerate(c[:3]):
        for k, (bx, by, r) in enumerate(B): q = R * r * (1 - m * .24) * (1 + .1 * math.sin(a + k * 1.3)); v.el(v.cx + bx * W * .82 + math.sin(a + k) + m * .5, y + by * R * .6 - m * .8, q * 1.15, q * .85, col, 235 if m else 215)
    for k in range(6): u = (i / n + k / 6) % 1; x = v.cx + math.sin(k * 2.4) * W * .7; (v.ring(x, y - u * y * .8, 1.6, 1.6, 1, c[-1]) if u < .7 and k % 2 else v.p(x, y - u * y * .8, c[-1]))
def wave(v, t, i, n, c, **_):
    rise = math.sin(math.pi * cl(t * 1.05 + .03)) ** .7; W = v.w - 2
    for x in range(1, v.w - 1):
        e = min(1, min(x, v.w - 1 - x) / 7); u = ((x / 13 - t * 3) % 1); h = (v.cy - 2) * rise * e * (.55 + .45 * math.sin(math.pi * u) ** 1.2)
        for j in range(int(h) + 1): v.p(x, v.cy + 1 - j, c[0] if j < h * .3 else c[1] if j < h * .72 else c[2])
        h > 1 and (v.p(x, v.cy + 1 - h, c[-1]), u > .5 and v.p(x, v.cy + 2 - h, c[-1])); h > 5 and (x + i * 2) % 9 < 3 and v.p(x, v.cy - h * .45, c[2])
    for k in range(10): x = W * (k + .5) / 10; v.p(x, v.cy - (v.cy - 2) * rise * (.8 + .25 * math.sin(k * 3 + i)), c[-1 if k % 2 else 2])
def twist(v, t, i, n, c, **_):
    a = tau * i / n; H = v.cy - 1
    for j in range(int(H)):
        u = j / H; w = 2 + (v.w * .5 - 4) * u ** 1.2; x = v.cx + 2 * math.sin(a + j * .22)
        for q in range(-round(w), round(w) + 1): z = (j * 1.0 + q * .35 - i * 7 / n * 2) % 7; v.p(x + q, v.cy - j, c[0] if z < 1.3 else c[1] if q < -w * .2 else c[2] if q < w * .6 else c[-1])
    for k in range(6): u = (i / n + k / 6) % 1; v.p(v.cx + math.cos(a + k) * (3 + v.w * .42 * u), v.cy - H * u, c[k % 3])
def slam(v, t, i, n, c, **_):
    W = v.w * .5 - 1.5; g = ease(cl(t * 1.5 + .22)); H = min(v.h - v.cy - 1, W * .32); up = math.sin(math.pi * cl(t * 1.6 + .25)); f = 1 - t
    t < .85 and v.ring(v.cx, v.cy, W * g, H * g, 2 * f + .6, c[1]); t < .5 and v.ring(v.cx, v.cy, W * .7 * g, H * .7 * g, 1.2, c[-1])
    for k in (0, 4, 1, 3, 2):
        u = (k - 2) / 2; h = (v.cy - 2) * (.95 - abs(u) * .4) * (.72 if k % 2 else 1) * max(0, up); x0 = v.cx + u * W * .62 * (.7 + .3 * g); w = max(1.6, W * .16)
        for j in range(int(h)):
            q = round(w * (1 - j / max(1, h))); [v.p(x0 + z + u * j * .3, v.cy + H * .3 * (1 - abs(u)) - j, c[0] if z < 0 else c[1] if z < q * .7 else c[2]) for z in range(-q, q + 1)]
    for k in range(8): a = math.pi * (k + .5) / 8; d = W * (.3 + .75 * ease(t)); y = v.cy - math.sin(a) * v.cy * .95 * math.sin(math.pi * cl(t + .15)); t < .9 and v.map(f'{c[1]}{c[2]}\n{c[0]}{c[1]}', v.cx + math.cos(a) * d, y)
def dizzy(v, t, i, n, c, **_):
    a = tau * i / n; W = v.w * .5 - 3; H = min(v.h * .28, 4); y = v.h * .5; S = f'..{c[1]}..\n{c[1]}{c[2]}w{c[2]}{c[1]}\n.{c[1]}{c[1]}{c[1]}.\n.{c[0]}.{c[0]}.'
    Q = sorted([(math.sin(a / 1 + tau * k / 3), k) for k in range(3)])
    v.ring(v.cx, y, W, H, 1, c[0], keep=lambda q, z: z < y)
    for z, k in Q: b = a + tau * k / 3; v.map(S, v.cx + math.cos(b) * W - 2, y + math.sin(b) * H - 2)
def flame(v, t, i, n, c, **_):
    a = tau * i / n; H = v.cy - 1; W = v.w * .5 - 1
    for m, col in enumerate(c):
        for k, (bx, h) in enumerate(((-.5, .62), (.48, .7), (0, 1))):
            hh = H * h * (1 - m * .23) * (.86 + .14 * math.sin(a * 2 + k * 2.1)); w = W * (.5 if k < 2 else .72) * (1 - m * .24)
            for j in range(int(hh)): u = j / hh; q = w * (1 - u) ** .7 * (.7 + .5 * math.sin(math.pi * min(1, u + .35))); x = v.cx + bx * W * .7 + 1.6 * u * math.sin(a + k * 2 + j * .4); [v.p(x + z, v.cy + 1 - j, col) for z in range(-round(q), round(q) + 1)]
    for k in range(4): u = (i / n + k / 4) % 1; v.p(v.cx + math.sin(k * 2.6 + u * 4) * W * .7, v.cy - H * (.4 + .6 * u), c[1 + k % 2])
def chill(v, t, i, n, c, **_):
    aura(v, t, i, n, c, marks='none', fill=70); f = f'{c[2]}.{c[2]}\n.w.\n{c[2]}.{c[2]}'
    for k in range(3): u = (i / n + k / 3) % 1; v.map(f, v.cx + (-1, 1, 0)[k] * v.w * .28 - 1, v.cy - (v.cy - 3) * (1 - u) - 1)
def arrows(v, t, i, n, c, **_):
    A = f'..{c[2]}..\n.{c[1]}{c[2]}{c[1]}.\n{c[1]}{c[1]}{c[2]}{c[1]}{c[1]}\n{c[0]}.{c[1]}.{c[0]}\n..{c[1]}..\n..{c[0]}..'; W = v.w * .5 - 3; v.ring(v.cx, v.cy, v.w * .5 - 1.5, max(1.5, v.w * .15), 1.2, c[0])
    for k in range(3): u = (i / n + k / 3) % 1; v.map(A, v.cx + (-1, 1, 0)[k] * W * .8 - 2, v.cy - 3 - u * (v.cy - 5))
def spill(v, t, i, n, c, coins=True, **_):
    r = rnd(8); R = v.w * .5 - 3
    for k in range(9 if coins else 44):
        vx, vy = ((k * 4 % 9) / 4 - 1) if coins else r.uniform(-1, 1), r.uniform(.6 if coins else .4, 1); d = r.uniform(0, .12); u = cl((t - d) / (1 - d)); x = v.cx + vx * R * (u ** .8); y = v.cy - (4 * u * (1 - u)) * (v.cy - 3) * vy - (0 if u < 1 else 0)
        if coins:
            q = (i + k) % 4; m = (".yy.\nylly\nyyYy\n.YY.", ".y.\nyly\nyyY\n.Y.", "y\nl\ny\nY", ".y.\nyly\nyyY\n.Y.")[q]; v.map(m, x - 2, y - 2)
        else:
            y = v.cy - (v.cy - 3) * vy * ease(cl(t * 2.4)) + max(0, t - .4) * v.h * .75; q = 'rybfux'[k % 6]; (i // 2 + k) % 3 and v.p(x + math.sin(t * 9 + k), y, q); v.p(x + math.sin(t * 9 + k) + 1, y, q)
    if coins:
        for k in range(4): v.star(v.cx + math.cos(k * 2) * R * t, v.cy - v.cy * (.3 + .4 * t) + k * 2, 2 * (1 - t), c)
        t < .2 and v.star(v.cx, v.cy - 3, 6, c)
def meteor(v, t, i, n, c, **_):
    """falls from the upper left, lands on frame 7"""
    land = 7 / n; W = v.w * .45
    if t < land:
        u = t / land; x = v.cx - W * .9 * (1 - u); y = -2 + (v.cy) * u
        for m, col in enumerate(c):
            for k in range(12): q = (4.6 - m * 1.1) * (1 - k / 13); v.el(x - k * 1.0 * (1 - m * .16), y - k * 1.5 * (1 - m * .16), q, q, col)
        v.ring(v.cx, v.cy, 4 + W * .35 * u, 1.5 + W * .1 * u, 1, c[0])
    else: boom(v, (t - land) / (1 - land), i, n, c, seed=6)
def roll(v, t, i, n, c, **_):
    R = min(v.h * .5 - 1, v.w * .22); a = -tau * i / n; x, y = v.cx, v.cy - R; v.el(x, y, R, R, c[0]); v.el(x + .4, y - .4, R - 1, R - 1, c[1]); v.el(x + R * .3, y - R * .35, R * .45, R * .4, c[2])
    for k in range(4): b = a + k * tau / 4; v.p(x + math.cos(b) * R * .55, y + math.sin(b) * R * .55, c[0]); v.p(x + math.cos(b) * R * .55 + 1, y + math.sin(b) * R * .55, c[0])
    for k in range(6): u = (i / n + k / 6) % 1; v.el(x - R - u * x * .7, v.cy - 1 - u * 3, 1.6 * (1 - u) + .4, 1.4 * (1 - u) + .4, c[2 if k % 2 else 1])
def chomp(v, t, i, n, c, **_):
    k = cl(1 - t * 3.2); op = v.h * .22 * (k if t < .31 else 0); W = v.w * .42; f = 1 - cl((t - .55) / .45)
    if f <= 0: f = .05
    for sd in (-1, 1):
        for x in range(-int(W), int(W) + 1):
            e = math.sqrt(max(0, 1 - (x / W) ** 2)); b = v.cy + sd * (op + 1); g = 4 if x % 6 in (2, 3) else 2 if x % 6 in (1, 4) else 0
            for j in range(int(v.h * .2 * e * f) + 1): v.p(v.cx + x, b + sd * (j + 2), c[0] if j > 3 else c[1])
            for j in range(int((g + 1) * e * f + .5)): v.p(v.cx + x, b + sd * (1 - j), c[-1])
    if t >= .31 and t < .7: burst(v, (t - .31) / .5, i, n, c, r=v.w * .46, rays=8)
def dash(v, t, i, n, c, **_):
    L = v.w - v.cx - 2; hd = ease(cl(t * 2 + .3)); tl = ease(cl(t * 1.4 - .15))
    for k in range(6):
        y = v.cy + (k - 2.5) * v.h * .15; s0 = L * tl * (.7 + .06 * k); s1 = L * hd * (.75 + .25 * math.sin(k * 2.2) ** 2)
        for x in range(int(s0), int(s1)): v.p(v.cx + x, y, c[0] if x < s0 + (s1 - s0) * .4 else c[1] if x < s1 - 3 else c[-1]); k in (2, 3) and x > s0 + 4 and v.p(v.cx + x, y + 1, c[1])
def gate(v, t, i, n, c, **_):
    a = tau * i / n; ry = v.cy * .5; y = v.cy - ry + 1; rx = min(v.w * .5 - 1.5, ry * .8)
    for m, (r, col) in enumerate(((1, c[0]), (.86, c[1]), (.7, c[2]), (.54, c[0]), (.4, 'z'))): v.el(v.cx, y, rx * r, ry * r, col)
    for k in range(3):
        for z in range(26): u = z / 25; b = a + k * tau / 3 + u * 2.6; r = .92 - u * .7; v.p(v.cx + math.cos(b) * rx * r, y + math.sin(b) * ry * r, c[-1])
    for k in range(6): u = 1 - (i / n + k / 6) % 1; b = k * 2.4; v.p(v.cx + math.cos(b) * rx * (.3 + .8 * u), y + math.sin(b) * ry * (.3 + .75 * u), c[-1])
def warn(v, t, i, n, c, **_):
    a = tau * i / n; W, H = v.w * .5 - 1.5, v.h * .5 - 1.5; v.el(v.cx, v.cy, W, H, c[0], 80 + int(40 * math.sin(a))); v.ring(v.cx, v.cy, W, H, 1.6, c[1]); s = .35 + .6 * (1 - i / n); v.ring(v.cx, v.cy, W * s, H * s, 1.1, c[2], keep=lambda x, y: (x + y) % 5 < 3)
def bolts(v, t, i, n, c, **_):
    """a volley of shards thrown forward"""
    for k in range(7):
        a = -.6 + k * .2; d = v.w * .5 * ease(cl(t * 1.4 + .25)) * (.75 + .25 * math.sin(k * 2)); x, y = v.cx + math.cos(k * tau / 7) * d, v.cy + math.sin(k * tau / 7) * d * .8; a = k * tau / 7; L = 6 * (1 - t) + 1
        v.ray(x, y, a, -L, L, c[0], 1.4 * (1 - t)); v.ray(x, y, a, -L, L * .6, c[1]); v.p(x + math.cos(a) * L, y + math.sin(a) * L, c[-1])
    if t < .35: v.el(v.cx, v.cy, 5 * (1 - 2 * t), 5 * (1 - 2 * t), c[-1])
def sting(v, t, i, n, c, **_):
    g = ease(cl(t * 3 + .25)); f = 1 - t
    for m, col in enumerate(c[:3]): v.ray(v.cx, v.cy, .55, -v.w * .42 * g, v.w * .3 * g, col, (3 - m) * f)
    burst(v, t, i, n, c, r=v.h * .42, rays=6)
def drill(v, t, i, n, c, **_):
    for k in range(3):
        r = min(v.w, v.h) * .5 * cl(t * 1.3 + .25 + k * .12) - 1; a = t * 9 + k * 2
        for m, col in enumerate(c[:3]):
            for z in range(50): b = a - z / 49 * (1.7 - m * .4); [v.p(v.cx + math.cos(b) * (r - q), v.cy + math.sin(b) * (r - q) * .85, col) for q in range(int(2.6 * (1 - t) * (1 - z / 49)) + 1) if t < .92]
    for k in range(8): a = k * tau / 8 + .2; d = v.w * .5 * ease(t); v.p(v.cx + math.cos(a) * d, v.cy + math.sin(a) * d * .8, c[1 + k % 2])
def echo(v, t, i, n, c, **_):
    R = min(v.w * .5, v.h * .5) - 1
    for k in range(3):
        u = t * 1.35 - k * .16
        if 0 <= u + .2 < 1: r = R * (u + .25) / 1.2; q = 1.9 * (1 - u) + .5; v.ring(v.cx, v.cy, r * v.w / v.h * .85, r, q, c[k % 3], keep=lambda x, y: (int(math.atan2(y - v.cy, x - v.cx) * 5) + k) % 5 != 0)
    if t < .3: v.el(v.cx, v.cy, 4, 3, c[1]); v.el(v.cx, v.cy, 2, 1.6, c[-1])
    for k in range(6): a = k * tau / 6 + t; d = R * (.4 + .6 * t); v.map(f'.{c[1]}\n{c[1]}.', v.cx + math.cos(a) * d * 1.1, v.cy + math.sin(a) * d)
def moon(v, t, i, n, c, **_):
    g = ease(cl(t * 2.2 + .2)); f = cl((t - .55) / .45); R = min(v.w, v.h) * .34 * g * (1 - f * .6)
    for m, col in enumerate(c[:3]): v.el(v.cx, v.cy, R * (1 - m * .1), R * (1 - m * .1), col)
    v.hole(v.cx - R * .55, v.cy - R * .2, R * .85, R * .85); echo(v, cl(t), i, n, c) if t > .25 else None
    for k in range(6): a = k * tau / 6 + t * 2; v.star(v.cx + math.cos(a) * R * 1.3, v.cy + math.sin(a) * R * 1.3, 2.4 * (1 - t), c)
def cross(v, t, i, n, c, **_):
    slash(v, t, i, n, c, a0=-2.6, a1=-.2, r=v.h * .62, oy=v.h * .2, thick=.3); t2 = t * 1.2 - .12
    if t2 > 0: slash(v, min(1, t2), i, n, c, a0=2.6, a1=.2, r=v.h * .62, oy=-v.h * .2, thick=.3)
def quills(v, t, i, n, c, **_):
    for k in range(8):
        a = k * tau / 8 + t * 1.4; d = min(v.w, v.h) * .44 * ease(cl(t * 1.4 + .2)); x, y = v.cx + math.cos(a) * d, v.cy + math.sin(a) * d; L = 4.5 * (1 - t * .7)
        v.ray(x, y, a + .5, -L, L, c[0], 1.6 * (1 - t)); v.ray(x, y, a + .5, -L, L, c[1]); v.p(x + math.cos(a + .5) * L, y + math.sin(a + .5) * L, c[-1])
    if t < .3: burst(v, t, i, n, c, r=v.w * .3)
def spores(v, t, i, n, c, **_):
    slam_c = 'dfF'; W = v.w * .5 - 2; g = ease(cl(t * 2)); f = 1 - cl((t - .55) / .45)
    v.ring(v.cx, v.cy, W * g, min(v.h - v.cy - 1, W * .36) * g, 1.6, c[0]); 
    for m, col in enumerate(c[:3]):
        for k in range(9): a = -math.pi * (k + .5) / 9; d = W * .75 * g; r = v.w * (.13 - m * .035) * f; v.el(v.cx + math.cos(a) * d, v.cy + math.sin(a) * d * .55 - 2 * t * 4, r, r, col)
    for k in range(10): u = cl(t * 1.2); a = -math.pi * (k + .5) / 10; v.p(v.cx + math.cos(a) * W * u, v.cy - (v.cy - 2) * abs(math.sin(a)) * u, c[-1])
def tide(v, t, i, n, c, **_):
    slash(v, t, i, n, c, a0=-2.9, a1=1.1, r=min(v.w * .5, v.h * .62), sq=.85, thick=.5)
    for k in range(9): a = -2.4 + k * .36; d = v.w * .46 * ease(cl(t * 1.6 + .2)); t < .9 and v.map(f'{c[1]}{c[-1]}\n{c[1]}{c[1]}' if k % 3 == 0 else c[-1], v.cx + math.cos(a) * d, v.cy + math.sin(a) * d * .75 + 7 * t * t)
def crystal(v, t, i, n, c, **_): ice(v, t, i, n, c, seeds=6)
def solar(v, t, i, n, c, **_):
    if t < .22: v.ring(v.cx, v.cy, v.w * .5 * (1 - t * 2.4), v.h * .2 * (1 - t * 2.4), 1.6, c[1]); v.star(v.cx, v.cy - 6, 3 + t * 20, c)
    else:
        column(v, (t - .22) / .78, i, n, c); u = (t - .22) / .78
        for k in range(10): a = tau * k / 10; v.ray(v.cx, v.cy, a, v.w * .2 * u, v.w * .5 * ease(cl(u * 1.6)), c[1 + k % 2], 1.2 * (1 - u), .32) if u < .8 else None
def charge(v, t, i, n, c, **_): slam(v, t, i, n, c); t < .5 and burst(v, t * 2, i, n, c, r=v.w * .42, rays=8, sq=.6)
def runes(v, t, i, n, c, **_): column(v, t, i, n, c, chev=True)
def venom(v, t, i, n, c, **_):
    burst(v, t, i, n, c, rays=9)
    for k in range(6): a = k * 2.4; d = v.w * .46 * ease(cl(t * 1.3 + .2)); q = 2.8 * (1 - t); t < .9 and (v.el(v.cx + math.cos(a) * d, v.cy + math.sin(a) * d + 4 * t * t, q, q, c[0]), v.el(v.cx + math.cos(a) * d, v.cy + math.sin(a) * d + 4 * t * t - .5, q - 1, q - 1, c[2]))

FX = {
 'hit_spark': (burst, 'oylw', dict(rays=8)), 'hit_slash': (slash, 'oyw', {}), 'crit_hit': (burst, 'royw', dict(rays=10)), 'axe_whirl': (whirl, 'gaw', {}), 'explosion_small': (boom, 'royl', {}), 'explosion_big': (boom, 'royl', dict(seed=5)),
 'smoke_poof': (poof, 'Vvw', {}), 'merge_burst': (merge, 'pUaw', {}), 'summon_beam': (column, 'taw', {}), 'heal': (heal, 'dF', {}), 'heal_ring': (aura, 'dfF', {}), 'shield_up': (dome, 'btaw', {}), 'sun_zone': (sun, 'Yyl', {}),
 'lightning_strike': (zap, 'btw', {}), 'ice_burst': (ice, 'Ttaw', {}), 'ice_lance': (lance, 'Ttaw', {}), 'ice_lance_proj': (bolt, 'Ttaw', {}), 'frost_ground': (frost, 'Ttw', {}), 'beam_arcane': (beam, 'puUw', {}), 'magic_circle': (rune, 'puU', {}),
 'poison_cloud': (fog, 'DdfF', {}), 'water_wave': (wave, 'Bbtw', {}), 'tornado': (twist, 'Vhvw', {}), 'ground_slam': (slam, 'nmil', {}), 'stun_stars': (dizzy, 'Yyl', {}), 'burn_status': (flame, 'royl', {}), 'slow_status': (chill, 'Tta', {}),
 'buff_up': (arrows, 'Rol', {}), 'coin_burst': (spill, 'Yylw', {}), 'confetti': (spill, 'Yylw', dict(coins=False)), 'star_fall': (meteor, 'poyl', {}), 'boulder': (roll, '45h', {}), 'devour_chomp': (chomp, 'puUw', {}), 'dash_trail': (dash, 'Vvw', {}),
 'portal': (gate, 'PpuU', {}), 'warning_circle': (warn, 'Rrq', {}), 'level_up': (column, 'ylw', dict(chev=True)), 'claw_swipe': (claw, 'Rqw', {}),
 'mon_thorn_hit': (burst, 'Rrql', dict(rays=6)), 'mon_mire_hit': (burst, 'JjHw', dict(rays=6)), 'mon_sand_hit': (burst, 'Yylw', dict(rays=6)), 'mon_rock_hit': (burst, 'Ooyl', dict(rays=6)), 'mon_howl_hit': (burst, 'puUw', dict(rays=6)),
 'mon_band_hit': (burst, 'XxAw', dict(rays=6)), 'mon_fort_hit': (burst, 'bcaw', dict(rays=6)),
 'mon_thorn_shroom': (spores, 'DdfF', {}), 'mon_thorn_boar': (charge, 'nmil', {}), 'mon_mire_hexer': (venom, 'DdfF', {}), 'mon_sand_golem': (slam, 'Ymil', {}), 'mon_sand_scorpion': (sting, 'Rrql', {}),
 'mon_rock_geode': (crystal, 'puUw', {}), 'mon_rock_foreman': (drill, 'ghw', {}), 'mon_howl_werewolf': (claw, 'hvw', dict(k=4)),
 'mon_band_duelist': (cross, 'xAw', {}), 'mon_fort_shaman': (runes, 'bcaw', {}), 
 
}
def main():
    os.makedirs(OUT + '/Vfx', exist_ok=True); man = json.load(open(ART + '/vfx.json')); man['items'] = [i for i in man['items'] if i['key'] not in bosses.KEYS and i['key'] not in areas.KEYS and i['key'] not in skills.EFFECTS]; assert {i['key'] for i in man['items']} == set(FX)
    for it in man['items']:
        k = it['key']; fn, c, o = FX[k]; K = 3 if k in ON_UNIT or k == 'confetti' else 2; ow, oh = OLD_SIZE[k]; f = OLD.get(k, .7) / .6 / K; w, h = max(9, round(ow * f)), max(9, round(oh * f)); n = it['frames']; cx, cy = w * it['pivotX'], h * (1 - it['pivotY'])
        cols = min(n, 2048 // (w * K)); rows = -(-n // cols); S = Image.new('RGBA', (cols * w, rows * h))
        for i in range(n):
            v = V(w, h, cx - .5, cy - .5); fn(v, i / n if it['loop'] else i / max(1, n - 1) * .93, i, n, c, **o)
            if not v.im.getbbox(): v.p(cx, cy, c[1])
            S.paste(v.im, (i % cols * w, i // cols * h))
        S.resize((S.width * K, S.height * K), 0).save(f"{OUT}/Vfx/{it['file']}.png"); it.update(cols=cols, rows=rows, fw=w * K, fh=h * K)
    man['items'] += [bosses.effect(k, OUT + '/Vfx') for k in bosses.KEYS]
    man['items'] += skills.build(V, OUT + '/Vfx')
    man['items'] += areas.build(V, OUT + '/Vfx')
    json.dump(man, open(OUT + '/vfx.json', 'w', newline='\n'), indent=1); print(len(man['items']), 'effects')
if __name__ == '__main__': main()
