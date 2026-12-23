"""Pixel pen: shapes are posed as geometry, then rasterised at native size with a hard edge.
Rotation and squash therefore never resample pixels, and every outline stays the same weight."""
from contextlib import contextmanager
from math import cos, sin, radians, hypot, atan2, degrees, sqrt
import numpy as np
from PIL import Image, ImageDraw

INK = '#191528'
SS = 4


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def shift(m, dx, dy):
    o = np.zeros_like(m)
    h, w = m.shape
    dx, dy = int(dx), int(dy)
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = m[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]
    return o


def grow(m, corners=True):
    o = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    if corners:
        o |= shift(m, 1, 1) | shift(m, -1, 1) | shift(m, 1, -1) | shift(m, -1, -1)
    return o


def smooth(pts, n=8):
    """Closed Catmull-Rom curve. A third value on a point makes it a hard corner."""
    k = len(pts)
    out = []
    for i in range(k):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        f1, f2 = (3 if len(p1) > 2 else 6), (3 if len(p2) > 2 else 6)
        a = p1 if len(p1) > 2 else p0
        b = p2 if len(p2) > 2 else p3
        c1 = p1[0] + (p2[0] - a[0]) / f1, p1[1] + (p2[1] - a[1]) / f1
        c2 = p2[0] - (b[0] - p1[0]) / f2, p2[1] - (b[1] - p1[1]) / f2
        for j in range(n):
            t = j / n
            s = 1 - t
            out.append(tuple(s**3 * p1[q] + 3 * s * s * t * c1[q] + 3 * s * t * t * c2[q] + t**3 * p2[q] for q in (0, 1)))
    return out


class Pen:
    def __init__(self, w, h, ox, oy):
        self.w, self.h, self.ox, self.oy = w, h, ox, oy
        self.px = np.zeros((h, w, 4), np.uint8)
        self.m = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
        self.keep = np.zeros((h, w), bool)      # deliberate single pixels
        self.last = np.zeros((h, w), bool)

    # --- posing
    @contextmanager
    def at(self, x=0, y=0, rot=0, sx=1, sy=1):
        old = self.m
        c, s = cos(radians(rot)), sin(radians(rot))
        self.m = old @ np.array([[c * sx, -s * sy, x], [s * sx, c * sy, y], [0, 0, 1]])
        yield self
        self.m = old

    def world(self, x, y):
        v = self.m @ (x, y, 1)
        return float(v[0]), float(v[1])

    # --- masks
    def mask(self, pts):
        im = Image.new('L', (self.w * SS, self.h * SS))
        q = [self.world(*p[:2]) for p in pts]
        ImageDraw.Draw(im).polygon([((x + self.ox) * SS, (y + self.oy) * SS) for x, y in q], fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.BOX)) > 127

    def put(self, m, color):
        self.px[m] = (*rgb(color), 255)

    def paint(self, m, ramp, sh=0, hi=0, edge=INK):
        """Outline, mid tone, then light from the top left in screen space: ramp = shadow, mid, light."""
        if edge:
            self.put(grow(m) & ~m, edge)
        self.put(m, ramp if isinstance(ramp, str) else ramp[1])
        if sh:
            self.put(m & ~shift(m, -sh, -round(sh * 1.3)), ramp[0])
        if hi:
            self.put(m & ~shift(m, hi, hi) & shift(m, -sh, -sh), ramp[2])
        self.last = m
        return m

    # --- shapes
    def blob(self, pts, ramp, sh=0, hi=0, edge=INK):
        return self.paint(self.mask(smooth(pts)), ramp, sh, hi, edge)

    def poly(self, pts, ramp, sh=0, hi=0, edge=INK):
        return self.paint(self.mask(pts), ramp, sh, hi, edge)

    def oval(self, x, y, rx, ry, ramp, sh=0, hi=0, edge=INK):
        pts = [(x + rx * cos(radians(a)), y + ry * sin(radians(a))) for a in range(0, 360, 10)]
        return self.paint(self.mask(pts), ramp, sh, hi, edge)

    def limb(self, a, ra, b, rb, ramp, sh=0, hi=0, edge=INK):
        """Tapered capsule between two points given in world space."""
        old, self.m = self.m, np.eye(3)
        t = atan2(b[1] - a[1], b[0] - a[0])
        q = [(a[0] + ra * cos(t + radians(d)), a[1] + ra * sin(t + radians(d))) for d in range(90, 271, 12)]
        q += [(b[0] + rb * cos(t + radians(d)), b[1] + rb * sin(t + radians(d))) for d in range(-90, 91, 12)]
        m = self.paint(self.mask(q), ramp, sh, hi, edge)
        self.m = old
        return m

    # --- detail, clipped to the shape it sits on
    def on(self, color, pts, m=None, curve=True):
        c = self.mask(smooth(pts) if curve else pts) & (self.last if m is None else m)
        self.put(c, color)
        return c

    def stroke(self, color, pts, w=1.2, m=None):
        for a, b in zip(pts, pts[1:]):
            L = hypot(b[0] - a[0], b[1] - a[1]) or 1
            nx, ny = -(b[1] - a[1]) / L * w / 2, (b[0] - a[0]) / L * w / 2
            c = self.mask([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)])
            if m is not False:
                c = c & (self.last if m is None else m)
            self.put(c, color)

    def dot(self, color, x, y, w=1, h=1):
        """Whole pixels, placed without rotation, so eyes and glints never smear."""
        x, y = self.world(x, y)
        x, y = round(x) + self.ox, round(y) + self.oy
        self.px[y:y + h, x:x + w] = (*rgb(color), 255)
        self.keep[y:y + h, x:x + w] = True

    # --- finish
    def rim(self, color=INK):
        a = self.px[..., 3] > 0
        self.put(grow(a, corners=False) & ~a, color)

    def tidy(self, passes=2):
        """Merge stray single pixels into the neighbouring cluster."""
        for _ in range(passes):
            v = (self.px[..., 0].astype(int) << 16) | (self.px[..., 1].astype(int) << 8) | self.px[..., 2]
            v = np.where(self.px[..., 3] > 0, v, -1)
            p = np.pad(v, 1, constant_values=-1)
            n = np.stack([np.roll(p, d, (0, 1))[1:-1, 1:-1] for d in
                          [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]])
            lone = (n != v).all(0) & (v >= 0) & ~self.keep
            for y, x in zip(*np.nonzero(lone)):
                q = [int(c) for c in n[:4, y, x]]
                b = max(set(q), key=q.count)
                self.px[y, x] = (0, 0, 0, 0) if b < 0 else (b >> 16, b >> 8 & 255, b & 255, 255)

    def image(self):
        return Image.fromarray(self.px, 'RGBA')


def ik(a, b, l1, l2, bend):
    """Joint between a and b. The limb stretches when the target is out of reach."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = hypot(dx, dy) or .01
    k = max(1, d / (l1 + l2) * 1.001)
    l1, l2 = l1 * k, l2 * k
    d2 = max(d, abs(l1 - l2) + .01)
    t = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = sqrt(max(0, l1 * l1 - t * t)) * bend
    ux, uy = dx / d, dy / d
    return a[0] + ux * t - uy * h, a[1] + uy * t + ux * h
