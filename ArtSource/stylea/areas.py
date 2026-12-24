"""Effects that show exactly where a blow hurts, and the marks of the conditions. Used by effects.py.

AREAS: the pivot is the middle of the damage area and `radius` (vfx.json, world units) is how far the picture reaches from it. The battle code only
passes the radius of the damage (onAreaVfx, onConeVfx in BattleSim.cs), so the picture and the damage cannot drift apart. Draw every sheet close to the
radius it is used with: one drawn pixel is 0.075 units (UNIT), the pixel size of the units.
Cones point to the right and are turned in the game. STATUS: loops worn by a unit, the pivot is between its feet (or on top of its head)."""
import math, random
from PIL import Image
UNIT = .075; tau = math.tau
ease = lambda t: 1 - (1 - max(0., min(1., t))) ** 3
cl = lambda v: max(0., min(1., v))
px = lambda r: round(r / UNIT)

# ------------------------------------------------------------------ painters: (canvas, reach in pixels, t 0..1, frame, frames, colours dark..light)
def blast(v, R, t, i, n, c, smoke='45', seed=3, **_):
    """A ball of fire around the middle, made of lumps: flash, full size on the third frame, then every lump cools down to smoke on its own"""
    x, y = v.cx, v.cy; r = random.Random(seed); seq = tuple(smoke) + tuple(c) + ('w',)
    if i == 0:
        for k in range(9): a = tau * k / 9 + .2; v.ray(x, y, a, 0, R * (.97 if k % 2 else .66), c[-2], R * .15); v.ray(x, y, a, 0, R * (.7 if k % 2 else .5), c[-1], R * .09)
        v.el(x, y, R * .46, R * .46, c[-1]); v.el(x, y, R * .3, R * .3, 'w'); return
    e = ease(t * 2.4 + .34); m = 9; B = []                                     # lumps: angle, distance, size, how long it stays hot
    for k in range(m): q = r.uniform(.3, .47); B.append((tau * (k + r.uniform(-.25, .25)) / m, 1 - q, q, r.uniform(.75, 1.)))
    for k in range(5): B.append((tau * (k + r.random() * .6) / 5, .36, r.uniform(.36, .46), r.uniform(1.1, 1.35)))
    B.append((0, 0, .42, 1.5)); f = cl((t - .3) / .7)
    for a, d, q, hot in B:
        s = q * R * (1 - cl((f - .12) * 1.15) ** 1.3 * (.9 if d > .5 else 1.25)); d = d * R * e if f < .1 else R - s if d > .5 else d * R
        if s < .7: continue
        heat = cl(1 - t * 2.1 / hot) * (len(seq) - 3) if t > .1 else len(seq) - 3
        if d > .5 * R: heat -= .9
        h = max(0, min(len(seq) - 3, round(heat))); X, Y = x + math.cos(a) * d, y + math.sin(a) * d
        for k in range(3 if h else 2): w = s * (1 - k * .3); v.el(X + k * s * .13, Y - k * s * .16, w, w, seq[h + k])
    if .05 < t < .42: v.ring(x, y, R, R, 1.3, c[-2], keep=lambda p, q: math.sin(math.atan2(q - y, p - x) * 5 + seed) > -.55)
    for k in range(12):
        a = k * 2.4; d = R * min(.97, .4 + .6 * ease(t * 1.3))
        if t < .8: v.p(x + math.cos(a) * d, y + math.sin(a) * d, c[-1 if k % 2 else 1])

def shock(v, R, t, i, n, c, stones=9, cracks=7, ice=False, seed=2, **_):
    """The ground gives way: cracks, a wall of dust that runs out to the reach, stones (or ice teeth)"""
    x, y = v.cx, v.cy; r = random.Random(seed); g = ease(t * 2.1 + .34); f = cl((t - .4) / .6)
    for k in range(cracks):
        a = tau * k / cracks + r.uniform(-.2, .2); u, w = x, y; L = R * .86 * g
        for j in range(int(L)):
            u += math.cos(a) + r.uniform(-.55, .55); w += math.sin(a) + r.uniform(-.55, .55)
            if f < .75 or j % 3: v.p(u, w, c[0]); j < L * .5 and f < .5 and v.p(u + 1, w, c[0])
    W = max(1.3, R * .2 * (1 - f)); v.ring(x, y, R * g, R * g, W, c[1]) if f < .85 else None
    if f < .6: v.ring(x, y, R * g, R * g, W * .5, c[2]); v.ring(x, y, R * g, R * g, 1.1, c[-1])
    if i < 2: v.el(x, y, R * .42, R * .42, c[-2]); v.star(x, y, R * .62, c)
    for k in range(stones):
        a = tau * k / stones + .3; d = R * (.3 + .5 * ease(t * 1.4)); h = R * .3 * math.sin(math.pi * cl(t * 1.25 + .1)); s = max(1., R * .085 * (1.2 if k % 2 else .8)) * (1 - .5 * f); xx, yy = x + math.cos(a) * d, y + math.sin(a) * d
        if t > .93: continue
        if ice:
            for j in range(int(h * 1.1) + 2): w = s * 1.5 * (1 - j / (h * 1.1 + 2)); [v.p(xx + z, yy - j, c[1] if z < -w * .2 else c[2] if z < w * .5 else c[-1]) for z in range(-round(w), round(w) + 1)]
        else: yy = max(yy - h, y - R * .95); v.el(xx, yy, s + .6, s + .6, c[0]); v.el(xx + .4, yy - .4, s, s, c[2])
def crest(v, x, y, r, W, c, wob, phase=0.):
    """One round wave: dark behind, light in front, foam on the lip that never leaves the radius"""
    for j in range(-math.ceil(r), math.ceil(r) + 1):
        for i in range(-math.ceil(r), math.ceil(r) + 1):
            d = math.hypot(i, j)
            if d > r + .2 or d < r - W - 3: continue
            a = math.atan2(j, i); w = W * (.78 + .22 * math.sin(a * 9 + wob)); q = r - d
            if q > w: continue
            u = q / w; v.p(x + i, y + j, 'w' if u < .13 + .1 * math.sin(a * 17 + phase) else c[3] if u < .26 else c[2] if u < .5 else c[1] if u < .8 else c[0], 255 if u < .8 else 190)
def tide(v, R, t, i, n, c, reach=9, **_):
    """A ring of water rolls out from the hero: at the reach on frame `reach`"""
    x, y = v.cx, v.cy; k = min(1, (i + 1) / reach); r = R * k; f = cl((i + 1 - reach) / (n - reach))
    if i < n - 2: v.el(x, y, r - 2, r - 2, c[1], int(105 * (1 - f)))
    if f < .34: crest(v, x, y, r, 5 + R * .17 * math.sin(math.pi * min(1, .25 + k * .6)), c, i * .7, i * 1.3)
    else: v.ring(x, y, R, R, 3.4 * (1 - f) + .8, c[3], keep=lambda a, b: math.sin(math.atan2(b - y, a - x) * 13 + i) > f * 1.5 - .8); v.ring(x, y, R * .86, R * .86, 1.4, c[2], keep=lambda a, b: math.sin(math.atan2(b - y, a - x) * 9 - i) > f - .3)
    for q in range(26):
        a = q * 2.4; d = min(R - 1, r * (.62 + .38 * ((q * 7 % 10) / 10))); h = 5 * math.sin(math.pi * ((i * .13 + q * .37) % 1))
        if f < .8: v.p(x + math.cos(a) * d, max(y - R + 1, y + math.sin(a) * d - h), 'w' if q % 3 else c[3])
def whirl(v, R, t, i, n, c, arms=3, **_):
    """Loop: the maw of the Kraken"""
    x, y = v.cx, v.cy; turn = tau / arms * i / n
    for j in range(-R, R + 1):
        for k in range(-R, R + 1):
            d = math.hypot(k, j)
            if d > R: continue
            a = math.atan2(j, k); u = d / R; s = ((a - turn + 2.6 * math.log(max(d, 1.) / R + .12)) * arms / tau) % 1
            if u > .95: v.p(x + k, y + j, 'w' if s < .55 else c[3])
            elif u < .16: v.p(x + k, y + j, 'z', 230)
            elif s < .13: v.p(x + k, y + j, c[3] if u > .5 else c[2])
            elif s < .3: v.p(x + k, y + j, c[2], 235)
            else: v.p(x + k, y + j, c[1] if u > .42 else c[0], 175 if u > .42 else 215)
def spin(v, R, t, i, n, c, **_):
    """A blow all the way round: the head runs a full turn, the trail closes the circle"""
    x, y = v.cx, v.cy; head = min(1., (i + 1.6) / 5); f = cl((i - 4) / (n - 4)); a0 = -.6; hi = a0 + tau * head; lo = a0 + tau * max(0, head - .72) * (1 if f == 0 else 0)
    if f > 0: lo = hi - tau
    for j in range(int(R * 9)):
        q = j / (R * 9); a = lo + (hi - lo) * q; w = R * .3 * (.25 + .75 * q) * (1 - f) ** 1.2 + .8
        if f > .5 and math.sin(a * 11) < f - .4: continue
        for z in range(int(w * 2) + 1): u = z / 2 / w; v.p(x + math.cos(a) * (R - z / 2), y + math.sin(a) * (R - z / 2), 'w' if u < .2 and f < .6 else c[3] if u < .4 else c[2] if u < .7 else c[1], 255 if u < .7 else 200)
    for k in range(14): a = k * tau / 14 + .2; d = R * (.72 + .24 * math.sin(k * 2 + i)); 0 < i < n - 1 and v.map(f'.{c[3]}\n{c[2]}.', x + math.cos(a) * d - 1, y + math.sin(a) * d - 1)
def wail(v, R, t, i, n, c, **_):
    """Broken rings of sound, the first one at the reach after a third of a second"""
    x, y = v.cx, v.cy
    for k in range(3):
        r = R * min(1, (i + 2 - k * 2.2) / 8); f = cl((i - 6 - k) / (n - 6))
        if r < 3 or f >= 1: continue
        v.ring(x, y, r, r, 3.2 * (1 - f) - k * .5 + .6, c[(1, 0, 2)[k]], keep=lambda a, b: math.sin(math.atan2(b - y, a - x) * 8 + k * 2 + i * .3) > -.75 + f)
        if k == 0: v.ring(x, y, r, r, 1.2, c[3] if f < .5 else c[2], keep=lambda a, b: math.sin(math.atan2(b - y, a - x) * 8 + i * .3) > -.6 + f)
    if t < .35: v.el(x, y, R * .16, R * .13, c[1]); v.el(x, y, R * .09, R * .07, 'w')
    for k in range(9): a = k * tau / 9 + .3; d = R * min(.93, .2 + t * 1.3); t < .85 and v.map(f'.{c[2]}\n{c[3]}.\n.{c[2]}', x + math.cos(a) * d - 1, y + math.sin(a) * d - 1)
def light(v, R, t, i, n, c, **_):
    """A burst of holy light: a flash, rays that run to the reach and a double ring. The middle clears at once, somebody stands there"""
    x, y = v.cx, v.cy; g = ease(t * 2.4 + .3); f = cl((t - .35) / .65)
    if i < 3: v.el(x, y, R * g, R * g, c[1], (150, 105, 60)[i])
    for k in range(16):
        a = tau * k / 16 + .1; r1 = R * .95 * g * (1 if k % 2 == 0 else .8); r0 = R * (.3 + .55 * ease(cl(t * 1.5 - .15)))
        for w, col in ((1.8, c[1]), (.9, c[2]), (.3, c[3])): r1 > r0 and f < .8 and v.ray(x, y, a, r0, r1, col, w * (1 - f))
    if f < .95:
        v.ring(x, y, R * g, R * g, 2.6 * (1 - f) + .5, c[1]); v.ring(x, y, R * g, R * g, 1.4 * (1 - f) + .3, c[3] if f < .5 else c[2])
        v.ring(x, y, R * g * .72, R * g * .72, 1.1, c[2] if f < .4 else c[1])
    for k in range(12):
        a = k * 2.4; d = R * (.35 + .5 * (k * .37 % 1)); h = 9 * t
        if t < .92 and (i + k) % 4: v.star(x + math.cos(a) * d, y + math.sin(a) * d - h, 2 if k % 3 == 0 and t < .6 else 1, c)
def banner(v, R, t, i, n, c, **_):
    """A thin gold ring that marks who stands under the banner"""
    x, y = v.cx, v.cy; g = ease(t * 2.4 + .2); f = cl((t - .55) / .45); r = R * g
    v.el(x, y, r, r, c[1], int(46 * (1 - f))); v.ring(x, y, r, r, 2.4 * (1 - f) + .8, c[0]); v.ring(x, y, r - .8, r - .8, 1.2, c[2] if f < .6 else c[1])
    for k in range(8): a = k * tau / 8 + t * .5; d = r * .9; u = 3 * (1 - f); f < .9 and v.map(f'.{c[1]}.\n{c[1]}{c[2]}{c[1]}\n.{c[1]}.', x + math.cos(a) * d - 1, y + math.sin(a) * d - 1 - u)
def cut(v, R, t, i, n, c, arc=150, lines=1, teeth=False, **_):
    """A cone, pointing right: the blade runs from one edge to the other along the reach. lines: claws, one behind the other"""
    x, y = v.cx, v.cy; A = math.radians(arc / 2); head = cl((i + 1.4) / 3); tail = cl((i - 2.4) / (n - 3)); f = cl((i - 2) / (n - 2))
    if i < 4:                                                                  # the whole cone lights up faintly, its edges show where it ends
        for j in range(-R, R + 1):
            for k in range(-R, R + 1):
                d = math.hypot(j, k); a = math.atan2(j, k)
                if 5 < d <= R and abs(a) <= A and a <= -A + 2 * A * head + .02: v.p(x + k, y + j, c[1], 74 - i * 14)
    for q in range(lines):
        r = R - q * R * .22; th = R * (.36 if lines == 1 else .13) * (1 - f) ** .8 + .7
        for j in range(int(R * 5)):
            u = j / (R * 5 - 1); g = tail + (head - tail) * u; a = -A + 2 * A * g; w = th * math.sin(math.pi * min(1, .12 + .8 * u)) if head > tail else 0
            if w <= 0 or teeth and f > .3 and j % 9 < 3: continue
            for z in range(int(w * 2) + 1): p = z / 2 / w; v.p(x + math.cos(a) * (r - z / 2), y + math.sin(a) * (r - z / 2), 'w' if p < .22 and f < .7 else c[3] if p < .42 else c[2] if p < .72 else c[1])
    for k in range(9):
        a = -A * .92 + 2 * A * .92 * k / 8; d = R * (.58 + .36 * ease(t * 1.4)) - (k % 3) * 2
        if a <= -A + 2 * A * head and t < .9: v.p(x + math.cos(a) * d, y + math.sin(a) * d, c[3]); v.p(x + math.cos(a) * (d - 1), y + math.sin(a) * (d - 1), c[2])

# key: painter, colours, radius it is drawn for, frames, rate, options (cone = opens to the right, loop)
AREAS = {
 'blast_s': (blast, 'royl', 1.3, 12, 20, {}), 'blast_m': (blast, 'royl', 1.75, 13, 20, dict(seed=5)), 'blast_l': (blast, 'royl', 2.35, 14, 20, dict(seed=8)),
 'blast_arcane_s': (blast, 'puUw', 1.1, 9, 24, dict(smoke='Pp')), 'blast_arcane': (blast, 'puUw', 1.4, 12, 20, dict(smoke='Pp', seed=6)),
 'blast_bone': (blast, 'dfFH', 1.8, 13, 20, dict(smoke='DJ', seed=9)), 'blast_holy': (light, 'Yylw', 2.4, 14, 20, {}),
 'tide_ring': (tide, 'Bbta', 4.5, 14, 20, {}), 'whirlpool': (whirl, 'Bbta', 2.6, 12, 14, dict(loop=True)), 'banner_ring': (banner, 'Yyl', 4., 14, 16, {}),
 'quake_dust': (shock, 'NmLE', 1.6, 12, 20, {}), 'quake_ice': (shock, 'TtaW', 1.8, 13, 20, dict(ice=True, stones=8)), 'anchor_spin': (spin, 'BTta', 3.6, 10, 18, {}),
 'mon_rock_blaster': (blast, 'royl', 1.2, 12, 22, dict(seed=21)), 'mon_band_powder': (blast, 'Rroyl'[1:], 1.4, 13, 20, dict(seed=12, smoke='zZ')), 'mon_fort_sapper': (blast, 'royl', 1.6, 13, 20, dict(seed=17)),
 'mon_fort_thrower': (shock, '45hw', 1.1, 11, 22, dict(stones=8, cracks=5)), 'mon_howl_banshee': (wail, 'puUw', 3., 14, 20, {}),
 'cut_steel': (cut, 'Gghw', 2.25, 8, 22, dict(cone=1)), 'cut_bone': (cut, 'JjHw', 2.6, 8, 20, dict(cone=1)), 'cut_brass': (cut, 'Yylw', 2.6, 8, 20, dict(cone=1)),
 'cut_anchor': (cut, 'BTta', 3.5, 9, 20, dict(cone=1, arc=130)), 'cut_fire': (cut, 'Rroy', 3.3, 9, 20, dict(cone=1, arc=100, teeth=True)), 'cut_moon': (cut, 'Ppuu', 3., 8, 20, dict(cone=1, arc=120, lines=3)),
}

# ------------------------------------------------------------------ conditions: loops of 12 frames, (canvas, frame, frames)
def poison(v, i, n):
    a = i / n; x, y = v.cx, v.cy
    v.el(x, y - 1, 8, 2.6, 'd', 150); v.el(x + 1, y - 1, 5, 1.6, 'f', 190)
    for k in range(7):                                                         # bubbles that rise and burst
        u = (a + k * .37) % 1; bx = x + math.sin(k * 2.4) * 7.5 + math.sin(u * 7 + k); by = y - 2 - u * (v.cy - 5); r = (1.5, 2.3, 1.2)[k % 3] * (.6 + .5 * u)
        if u > .9: [v.p(bx + p, by + q, 'F') for p, q in ((-2, -1), (2, -1), (0, -2), (-1, 1), (1, 1))]
        else: v.el(bx, by, r + .5, r + .5, 'd'); v.el(bx, by, r, r, 'f'); v.p(bx - .6, by - r * .5, 'F'); r > 1.4 and v.p(bx + .4, by - r * .5, 'w')
def bleed(v, i, n):
    a = i / n; x, y = v.cx, v.cy; v.el(x, y - 1, 6, 1.8, 'R', 170)
    for k in range(5):
        u = (a + k * .41) % 1; bx = x + (-5, 4, -1, 6, -3)[k]; by = y - 13 + 13 * u * u
        if u > .93: v.p(bx - 1, y - 2, 'q'); v.p(bx + 1, y - 2, 'q')
        else: v.map('.r.\nrqr\nrrr\n.R.' if k % 2 else 'r\nq\nR', bx - 1, by - 3)
def curse(v, i, n):
    a = tau * i / n; x, y = v.cx, v.cy - 8 + round(math.sin(a) * .9)
    for k in range(5): u = (i / n + k / 5) % 1; s = 3 * (1 - u); v.el(x + math.sin(k * 2.4 + u * 4) * 5, y + 1 - u * 6, s, s, 'p' if k % 2 else 'P', 210)
    v.map('.uUUUu.\nuUUUUUu\nuUkUkUu\nuUkUkUu\n.uUUUu.\n..UkU..', x - 3, y - 3)
def freeze(v, i, n):
    """The block of ice around a frozen unit: see-through, so the unit stays readable inside"""
    x, y = v.cx, v.cy; H = v.cy - 3; W = v.w * .5 - 3
    P = [(-W, 0), (-W - 1, -H * .34), (-W * .82, -H * .72), (-W * .38, -H * .95), (W * .1, -H), (W * .6, -H * .86), (W * .95, -H * .55), (W + 1, -H * .2), (W * .9, 0)]
    def inside(px_, py):
        k = False
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if (y0 > py) != (y1 > py) and px_ < (x1 - x0) * (py - y0) / (y1 - y0) + x0: k = not k
        return k
    IN = {(p, q) for p in range(-v.w, v.w) for q in range(-v.h, 1) if inside(p, q - .5)}; sh = i / n * (W * 2 + H + 30) - W - 6
    for p, q in IN:
        rim = any((p + s, q + z) not in IN for s, z in ((1, 0), (-1, 0), (0, 1), (0, -1))); s = p - q * .5
        if rim: v.p(x + p, y + q, 'w' if p > -W * .3 and q < -H * .3 else 't')
        elif abs(s - sh) < 1.6 or abs(s - sh - 5) < .8: v.p(x + p, y + q, 'w', 190)
        elif p < -W * .42 - q * .12 - 3: v.p(x + p, y + q, 'T', 120)
        else: v.p(x + p, y + q, 'a' if (p - q) % 11 < 2 else 't', 96)
    for bx, h, w in ((-W + 1, 6, 2), (-W * .45, 4, 2), (W * .35, 5, 2), (W - 1, 8, 2.4)):
        for j in range(h + 1): z = w * (1 - j / (h + 1)); [v.p(x + bx + q, y - j, 't' if q < 0 else 'a' if q < z * .6 else 'w') for q in range(-round(z), round(z) + 1)]
STATUS = {'poison_status': (poison, 22, 27, 25), 'bleed_status': (bleed, 20, 20, 18), 'curse_status': (curse, 17, 19, 18), 'freeze_status': (freeze, 25, 29, 27)}      # painter, cell in pixels, row of the pivot
ON_UNIT = set(STATUS); KEYS = set(AREAS) | set(STATUS)

def sheet(V, key, frames, w, h, cx, cy, paint, K, out):
    cols = min(frames, 2048 // (w * K)); rows = -(-frames // cols); S = Image.new('RGBA', (cols * w, rows * h))
    for i in range(frames):
        v = V(w, h, cx, cy); paint(v, i)
        if not v.im.getbbox(): v.p(cx, cy, 'w', 60)
        S.paste(v.im, (i % cols * w, i // cols * h))
    S.resize((S.width * K, S.height * K), 0).save(f'{out}/{key}.png')
    return dict(key=key, file=key, cols=cols, rows=rows, frames=frames, fw=w * K, fh=h * K)
def build(V, out):
    """V: the canvas of effects.py -> entries of vfx.json"""
    items = []
    for key, (fn, c, r, n, fps, o) in AREAS.items():
        R = px(r); cone = o.get('cone'); w = R + 8 if cone else 2 * R + 5; h = 2 * R + 5; cx = 4 if cone else R + 2
        it = sheet(V, key, n, w, h, cx, R + 2, lambda v, i: fn(v, R, i / max(1, n - 1), i, n, c, **o), 2, out)
        items.append(dict(it, fps=fps, loop=bool(o.get('loop')), pivotX=round((cx + .5) / w, 4), pivotY=round((h - R - 2.5) / h, 4), radius=r))
    for key, (fn, w, h, foot) in STATUS.items():
        it = sheet(V, key, 12, w, h, w // 2, foot, lambda v, i: fn(v, i, 12), 3, out)
        items.append(dict(it, fps=10, loop=True, pivotX=round((w // 2 + .5) / w, 4), pivotY=round((h - foot) / h, 4)))
    return items
