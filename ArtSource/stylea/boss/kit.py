"""Drawing kit of the front-view bosses. Same palette, pixel size and black line as ArtSource/stylea.
Origin: x = 0 is the middle column, y = 0 the ground line under the feet; the camera looks down on the boss, so what is nearer the player is lower."""
import math, os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from pal import C, OUT, rows
S, ORG = (170, 200), (85, 100)

def tone(v, cols):
    """v: -1 away from the light .. 1 towards it (light from the upper right, as in the rest of the cast)"""
    n = len(cols)
    if n == 1: return cols[0]
    if n == 2: return cols[v > -.25]
    if n == 3: return cols[0 if v < -.38 else 1 if v < .5 else 2]
    return cols[0 if v < -.45 else 1 if v < .1 else 2 if v < .68 else 3]
class L(dict):
    """One part: every part gets its own black line."""
    line = True; cast = None
    def ell(s, cx, cy, rx, ry, cols):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
                a, b = (x - cx) / rx, (y - cy) / ry
                if a * a + b * b <= 1.0: s[x, y] = tone(a * .5 - b * .87, cols)
        return s
    def limb(s, p, q, r0, r1, cols):
        dx, dy = q[0] - p[0], q[1] - p[1]; n = dx * dx + dy * dy or 1; R = max(r0, r1) + 1
        for y in range(math.floor(min(p[1], q[1]) - R), math.ceil(max(p[1], q[1]) + R) + 1):
            for x in range(math.floor(min(p[0], q[0]) - R), math.ceil(max(p[0], q[0]) + R) + 1):
                t = max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / n)); r = r0 + (r1 - r0) * t
                a, b = x - p[0] - dx * t, y - p[1] - dy * t
                if a * a + b * b <= r * r: s[x, y] = tone((a * .6 - b * .8) / r, cols)
        return s
    def tuft(s, p, q, w, cols, bend=0.):
        """A lock of hair, flame shaped: wide at p, pointed at q, bent sideways."""
        dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy) or 1; c = ((p[0] + q[0]) / 2 - dy / n * bend, (p[1] + q[1]) / 2 + dx / n * bend); P = []
        N = max(40, int(n * 3))
        for i in range(N + 1):
            t = i / N; P.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * c[1] + t * t * q[1], w * (1 - t ** 1.6) + .45))
        for y in range(math.floor(min(a[1] for a in P) - w), math.ceil(max(a[1] for a in P) + w) + 1):
            for x in range(math.floor(min(a[0] for a in P) - w), math.ceil(max(a[0] for a in P) + w) + 1):
                d, a, b, r = min((math.hypot(x - u, y - v) / r, x - u, y - v, r) for u, v, r in P)
                if d <= 1: s[x, y] = tone((a * .75 - b * .65) / r, cols)
        return s
    def poly(s, pts, c):
        for y in range(math.floor(min(p[1] for p in pts)), math.ceil(max(p[1] for p in pts)) + 1):
            for x in range(math.floor(min(p[0] for p in pts)), math.ceil(max(p[0] for p in pts)) + 1):
                k = False
                for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                    if (y0 > y + .01) != (y1 > y + .01) and x < (x1 - x0) * (y + .01 - y0) / (y1 - y0) + x0: k = not k
                if k: s[x, y] = c
        return s
    def map(s, t, x, y, tr=None, mir=False):
        R = rows(t); w = max(map(len, R))
        for j, r in enumerate(R):
            for i, c in enumerate(r):
                if c not in '. ': s[x + (w - 1 - i if mir else i), y + j] = (tr or {}).get(c, c)
        return s
    def sym(s, t, y, x=0, tr=None):
        """t is the left half, its last column the middle one."""
        R = rows(t); w = max(map(len, R)); s.map(t, x - w + 1, y); s.map(t, x, y, tr, True); return s
    def log(s, p, q, R, side, face, bands, near=.62):
        """A round timber from its far end p to its near end q, whose cut face looks at the player."""
        dx, dy = q[0] - p[0], q[1] - p[1]; n = math.hypot(dx, dy); u, v = dx / n, dy / n; m = R + 2
        for y in range(math.floor(min(p[1], q[1]) - m), math.ceil(max(p[1], q[1]) + m) + 1):
            for x in range(math.floor(min(p[0], q[0]) - m), math.ceil(max(p[0], q[0]) + m) + 1):
                t = (x - p[0]) * u + (y - p[1]) * v; w = (x - p[0]) * -v + (y - p[1]) * u
                if abs(w) > R: continue
                k = math.sqrt(max(0, 1 - (w / R) ** 2)) * R * near; lit = -w / R if u * .8 + v * .6 > 0 else w / R; e = tone(lit, side)
                if -k <= t <= n + k:
                    tt = t + k
                    for a, b, cols in bands:
                        if a <= tt < b: e = tone(lit, cols)
                    f = ((t - n) / (R * near)) ** 2 + (w / R) ** 2
                    if f <= 1: e = face[0] if f > .62 else face[1] if f > .34 else face[2] if f > .1 else face[1]
                    s[x, y] = e
        return s
    def marks(s, pts, c, shape=((0, 0), (1, 1), (2, 0))):
        """Small tufts and creases, only where the part already is"""
        for x, y in pts:
            for a, b in shape:
                if (round(x) + a, round(y) + b) in s: s[round(x) + a, round(y) + b] = c
        return s
    def recol(s, f):
        """f(x, y, colour) -> new colour or None"""
        for (x, y), c in list(s.items()):
            n = f(x, y, c)
            if n: s[x, y] = n
        return s
def soft(l): l.line = False; return l
def glow(l): l.line = False; l.cast = None; return l
def merge(*ls):
    o = L(); [o.update(l) for l in ls]; return o
# one step darker, for the shadow a part throws on what lies behind it
DARK = dict(m='n', n='N', q='r', r='R', R='6', i='o', o='O', O='6', c='b', b='B', l='y', y='Y', Y='N', t='T', a='t', T='B', F='f', f='d', d='D', h='g', g='G', G='z', v='V', w='v', V='G', E='L', L='m', s='S', S='M', M='N', x='X', A='x', U='u', u='p', p='P', Q='K', K='P', Z='z', z='e')
DARK.update({'3': '2', '2': '1', '8': '7', '7': 'N', '9': '0', '5': '4'})
FURDARK = dict(DARK, v='Q', w='v')                                              # white fur shades to violet
def disc(cx, cy, rx, ry, a0, a1, w0, w1, cols, tip=True):
    """A swung blow: flattened ring from angle a0 to a1 (degrees, 90 = towards the player), widest in the last third"""
    l = L(); n = 220
    for i in range(n + 1):
        t = i / n; a = math.radians(a0 + (a1 - a0) * t); w = w0 + (w1 - w0) * t
        if tip: w *= min(1, (1 - t) * 7)
        for j in range(int(w * 2) + 1):
            r = 1 - j / 2 / max(rx, 1); x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r; f = j / 2 / max(w, .5)
            l[round(x), round(y)] = cols[min(len(cols) - 1, int((1 - f) * len(cols) * (.55 + .5 * t)))]
    return glow(l)
def ringfx(cx, cy, r, w, cols, sq=.45, gaps=0):
    l = L()
    for y in range(math.floor(cy - r * sq), math.ceil(cy + r * sq) + 1):
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            d = math.hypot(x - cx, (y - cy) / sq)
            if r - w <= d <= r and (not gaps or int(math.degrees(math.atan2((y - cy) / sq, x - cx)) + 360) // 15 % gaps): l[x, y] = cols[min(len(cols) - 1, int((d - r + w) / w * len(cols)))]
    return glow(l)
def puff(pts, cols='LEw'):
    """Dust and smoke balls: (x, y, r)"""
    l = L()
    for x, y, r in pts: l.ell(x, y, r, r * .85, cols)
    return l
class Turned(L):
    """Points turn around (cx, cy) by deg before they are drawn, so an effect can be drawn cleanly in any direction (0 = towards the player, 90 = to the right)"""
    def __init__(s, deg, cx=0, cy=0): s.t = (math.cos(math.radians(-deg)), math.sin(math.radians(-deg)), cx, cy)
    def at(s, x, y): c, n, a, b = s.t; x -= a; y -= b; return a + x * c - y * n, b + x * n + y * c
    def ell(s, cx, cy, rx, ry, cols): return L.ell(s, *s.at(cx, cy), rx, ry, cols)
    def limb(s, p, q, r0, r1, cols): return L.limb(s, s.at(*p), s.at(*q), r0, r1, cols)
    def tuft(s, p, q, w, cols, bend=0.): return L.tuft(s, s.at(*p), s.at(*q), w, cols, bend)
def star(cx, cy, r, cols='oyw'):
    l = L()
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            d = min(abs(x), abs(y)) * 2.6 + max(abs(x), abs(y)); e = (abs(abs(x) - abs(y)) * 2.2 + (abs(x) + abs(y)) * .8)
            d = min(d, e * 1.35)
            if d <= r: l[round(cx) + x, round(cy) + y] = cols[2 if d < r * .4 else 1 if d < r * .72 else 0]
    return glow(l)
def draw(parts, shadow=None, dark=DARK):
    """parts from back to front -> image with ORG at the origin; a part with cast = (dx, dy) throws a shadow on the parts under it"""
    im = Image.new('RGBA', S); px = {}; done = set()
    for l in parts:
        if not l: continue
        done = set(); c = getattr(l, 'cast', None)
        if c:
            for x, y in l:
                p = (x + c[0], y + c[1])
                if p not in l and px.get(p, 'k') != 'k' and p not in done: px[p] = dark.get(px[p], px[p]); done.add(p)
        if l.line:
            for x, y in l:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + a, y + b) not in l: px[x + a, y + b] = 'k'
        px.update(l)
    if shadow:
        cx, cy, rx, ry = shadow
        for y in range(S[1]):
            for x in range(S[0]):
                if ((x - ORG[0] - cx) / (rx + .4)) ** 2 + ((y - ORG[1] - cy) / (ry + .4)) ** 2 <= 1: im.putpixel((x, y), (24, 16, 34, 90))
    for (x, y), c in px.items():
        if 0 <= x + ORG[0] < S[0] and 0 <= y + ORG[1] < S[1]: im.putpixel((x + ORG[0], y + ORG[1]), C[c])
    return im
def cast(l, dx=-1, dy=2): l.cast = (dx, dy); return l
