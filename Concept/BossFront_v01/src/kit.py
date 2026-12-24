"""Drawing kit of the front-view bosses. Same palette, pixel size and black line as ArtSource/stylea.
Origin: x = 0 is the middle column, y = 0 the ground line under the feet; the camera looks down on the boss, so what is nearer the player is lower."""
import math, os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../ArtSource/stylea'))
from pal import C, OUT, rows
S, ORG = (110, 126), (55, 82)

def tone(v, cols):
    """v: -1 away from the light .. 1 towards it (light from the upper right, as in the rest of the cast)"""
    n = len(cols)
    if n == 1: return cols[0]
    if n == 2: return cols[v > -.25]
    if n == 3: return cols[0 if v < -.38 else 1 if v < .5 else 2]
    return cols[0 if v < -.45 else 1 if v < .1 else 2 if v < .68 else 3]
class L(dict):
    """One part: every part gets its own black line."""
    line = True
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
        for i in range(41):
            t = i / 40; P.append(((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * c[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * c[1] + t * t * q[1], w * (1 - t ** 1.6) + .45))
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
def soft(l): l.line = False; return l
def draw(parts, shadow=None):
    """parts from back to front -> image with ORG at the origin"""
    im = Image.new('RGBA', S); px = {}
    for l in parts:
        if not l: continue
        if l.line:
            for x, y in l:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + a, y + b) not in l: px[x + a, y + b] = OUT
        for p, c in l.items(): px[p] = C[c]
    if shadow:
        cx, cy, rx, ry = shadow
        for y in range(S[1]):
            for x in range(S[0]):
                if ((x - ORG[0] - cx) / (rx + .4)) ** 2 + ((y - ORG[1] - cy) / (ry + .4)) ** 2 <= 1: im.putpixel((x, y), (24, 16, 34, 90))
    for (x, y), c in px.items():
        if 0 <= x + ORG[0] < S[0] and 0 <= y + ORG[1] < S[1]: im.putpixel((x + ORG[0], y + ORG[1]), c)
    return im
