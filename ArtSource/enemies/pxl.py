"""Tiny code-drawn pixel art toolkit (layers of palette keys -> RGBA strips).

Code-drawn art, no image model.  Palette = ENDESGA-32 only.
"""
import math
from PIL import Image

PAL = {
    'o': '181425',                                   # outline
    'G': '63c74d', 'g': '3e8948', 'd': '265c42', 'D': '193c3e',   # greens
    'y': 'fee761', 'Y': 'feae34', 'O': 'f77622',     # yellows / orange
    'r': 'e43b44', 'R': 'a22633', 'X': 'ff0044',     # reds
    'w': 'ffffff', 'c': 'c0cbdc', 's': '8b9bb4', 'S': '5a6988',   # metal
    'n': '3a4466', 'N': '262b44',
    'e': 'ead4aa', 'a': 'e4a672', 't': 'd77643', 'T': 'be4a2f',   # tans
    'b': 'b86f50', 'B': '733e39', 'k': '3e2731',     # browns
    'p': 'e8b796', 'q': 'c28569',
    'P': '68386c', 'M': 'b55088', 'F': 'f6757a',     # purples / pink
    'u': '124e89', 'U': '0099db', 'C': '2ce8f5',     # blues
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in PAL.items()}
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
CLIPS = []          # pixel counts that fell outside a cell (build.py reports them)


def rnd(v):
    return int(math.floor(v + 0.5))


def ray(x, y, d, a, b):
    """Pixels along direction d=(dx,dy) from euclidean distance a to b (inclusive)."""
    dx, dy = d
    n = math.hypot(dx, dy)
    m = max(abs(dx), abs(dy))
    i0, i1 = rnd(a * m / n), rnd(b * m / n)
    return [(x + rnd(i * dx / m), y + rnd(i * dy / m)) for i in range(i0, i1 + 1)]


def perp(d):
    """Unit pixel offset used to thicken a line of direction d (always 'down'/'right' side)."""
    return (0, 1) if abs(d[0]) >= abs(d[1]) else (1, 0)


class L:
    """A layer: dict (x,y) -> palette key."""

    def __init__(self):
        self.p = {}

    def px(self, x, y, c):
        if c and c != '.':
            self.p[(x, y)] = c
        return self

    def pts(self, points, c):
        for (x, y) in points:
            self.px(x, y, c)
        return self

    def rect(self, x0, y0, x1, y1, c):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, c)
        return self

    def stamp(self, rows, x, y, sub=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch not in '. ':
                    self.px(x + i, y + j, (sub or {}).get(ch, ch))
        return self

    def line(self, x0, y0, x1, y1, c, c2=None, w=1):
        """Bresenham line of thickness w; the down/right edge uses colour c2 (shadow side)."""
        dx, dy = x1 - x0, y1 - y0
        m = max(abs(dx), abs(dy))
        ox, oy = perp((dx, dy)) if m else (0, 1)
        offs = range(-((w - 1) // 2), w // 2 + 1)
        dark = w // 2 - (1 if w >= 4 else 0)
        for i in range(m + 1):
            x = x0 + rnd(i * dx / m) if m else x0
            y = y0 + rnd(i * dy / m) if m else y0
            for o in offs:
                self.px(x + ox * o, y + oy * o, (c2 or c) if (w >= 2 and o >= max(1, dark)) else c)
        return self

    def blob(self, cx, cy, rx, ry, cols, lx=-0.55, ly=-0.75, hi=0.38, lo=-0.30):
        """Shaded ellipse. cols=(light, mid, dark); light from top-left."""
        li, mi, da = cols
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                u, v = (x - cx) / rx, (y - cy) / ry
                if u * u + v * v <= 1.0:
                    t = u * lx + v * ly
                    self.px(x, y, li if t > hi else (da if t < lo else mi))
        return self

    def recolor(self, sub):
        for k, c in list(self.p.items()):
            self.p[k] = sub.get(c, c)
        return self

    def merge(self, other):
        self.p.update(other.p)
        return self


class Sprite:
    """Composites layers back-to-front.  `inner` = colour of the separating line drawn
    where a new layer overlaps what is already there (None = no line)."""

    def __init__(self, size):
        self.size = size
        self.p = {}

    def add(self, layer, inner='o'):
        if inner:
            for (x, y) in layer.p:
                for dx, dy in N4:
                    q = (x + dx, y + dy)
                    if q not in layer.p and q in self.p:
                        self.p[q] = inner
        self.p.update(layer.p)
        return self

    def image(self, outline='o'):
        s = self.size
        ground = s - 3                       # feet fill row; nothing may hang below it
        self.p = {k: v for k, v in self.p.items() if k[1] <= ground}
        im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
        out = dict(self.p)
        if outline:
            for (x, y) in self.p:
                for dx, dy in N4:
                    q = (x + dx, y + dy)
                    if q not in self.p:
                        out[q] = outline
        self.clipped = 0
        for (x, y), c in out.items():
            if 0 <= x < s and 0 <= y < s:
                im.putpixel((x, y), RGB[c])
            else:
                self.clipped += 1
        CLIPS.append(self.clipped)
        return im


def strip(frames):
    s = frames[0].size[0]
    im = Image.new('RGBA', (s * len(frames), s), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.paste(f, (i * s, 0))
    return im
