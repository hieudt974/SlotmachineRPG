"""Forge: the drawing engine behind every unit, icon and backdrop of the "Redthorn" art style.

Shapes are described as geometry (splines, ellipses, strokes) under a transform stack, then rasterised to hard
pixels one part at a time. Because a frame is rasterised after posing, a rotated weapon or a leaning body keeps
clean pixel edges - nothing is ever a rotated bitmap.

Style rules (taken from Concept/Campaign01_Redthorn_v01.png):
  * 2 px ink outline around every part, so overlaps read as bold inner lines
  * flat colour + one shadow step + hand placed creases and glints, light from the top left
  * big head / hat, ball hands, tiny body; monsters have a void face with glowing yellow eyes, heroes a real face

Coordinates: x right, y down, (0, 0) = the ground point between the feet. Angles are counter-clockwise degrees.
"""
import math
from contextlib import contextmanager

import numpy as np
from PIL import Image, ImageDraw

INK = "#141728"
SS = 4   # supersampling of the rasteriser

# name: (shadow, base, light)
RAMP = {
    "red": ("#8c2f3d", "#ba4848", "#e0705c"), "rose": ("#a83a52", "#dd6170", "#f79a94"),
    "brown": ("#5c3d3a", "#835a4c", "#a87658"), "wood": ("#7a4f3f", "#a87658", "#cf9f70"), "bark": ("#46302f", "#664540", "#835a4c"),
    "ochre": ("#a3702f", "#d49a45", "#f1c86b"), "gold": ("#c07a2c", "#f0b541", "#ffe48a"), "cream": ("#c9a273", "#f1d198", "#fff1cf"),
    "bone": ("#a99a86", "#ddd0b4", "#f8f1dd"), "sage": ("#5f7350", "#8fa06b", "#bcc98a"), "moss": ("#3f5a45", "#5f7f4f", "#8fa85f"),
    "leaf": ("#2f6b4a", "#4d9a55", "#8fcb62"), "teal": ("#2b4f5a", "#3f7a78", "#68a895"), "mint": ("#3d8a7a", "#6cc4a1", "#b4ecc4"),
    "steel": ("#5a6b86", "#93a6bd", "#dbe6ee"), "iron": ("#3b4560", "#5e6d8a", "#8fa2b9"), "white": ("#a9b7cc", "#e8edf0", "#ffffff"),
    "blue": ("#2c4a8c", "#3f74c9", "#74aef0"), "navy": ("#232c55", "#33457f", "#4f6bb0"), "sky": ("#3c8fc4", "#63c5e8", "#c4f2f7"),
    "violet": ("#48326f", "#6f4aa3", "#a173d1"), "plum": ("#37264f", "#523a70", "#75549a"), "pink": ("#a3478c", "#db72b4", "#ffb0d2"),
    "orange": ("#b3522c", "#e07f38", "#ffb557"), "skin": ("#cf8f6a", "#f2c094", "#ffe0bd"), "tan": ("#a8704f", "#d19b6d", "#edc598"),
    "sand": ("#b08a55", "#dcb877", "#f6dfa4"), "clay": ("#93503d", "#c47550", "#e8a070"), "turq": ("#1f7a80", "#34b3a8", "#8ae8cf"),
    "lime": ("#6b9a32", "#a5cf45", "#e2f57d"), "void": ("#0d0f1c", "#141728", "#262c4a"), "coal": ("#22273f", "#343c58", "#525d7d"),
    "magma": ("#d1442e", "#ff8a3c", "#ffe27a"), "arc": ("#5a4fd0", "#8f8cff", "#dcd6ff"), "ghost": ("#5fa9b8", "#a5e6e0", "#f0fffa"),
    "mud": ("#443c44", "#665a58", "#8d7f6d"), "croc": ("#33573f", "#54854c", "#92b45c"),
}
YEL = "#ffd166"      # monster eyes


def rgb(c):
    if isinstance(c, (tuple, list)):
        return tuple(c[:3])
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def ramp(r):
    if isinstance(r, str):
        r = RAMP[r] if r in RAMP else (r, r, r)
    return tuple(rgb(x) for x in r)


def catmull(pts, closed=True, n=8):
    """Smooth curve through the points. A point given as (x, y, 1) is a sharp corner."""
    P = [(p[0], p[1]) for p in pts]
    K = [len(p) > 2 and p[2] for p in pts]
    N = len(P)
    out = []
    rng = range(N if closed else N - 1)
    for i in rng:
        p1, p2 = P[i], P[(i + 1) % N]
        p0 = P[(i - 1) % N] if closed or i > 0 else p1
        p3 = P[(i + 2) % N] if closed or i + 2 < N else p2
        if K[i]:
            p0 = p1
        if K[(i + 1) % N]:
            p3 = p2
        for s in range(n):
            t = s / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t3) for a in (0, 1)))
    if not closed:
        out.append(P[-1])
    return out


def shifted(m, dx, dy):
    """m moved by (dx, dy); empty pixels enter."""
    h, w = m.shape
    r = np.zeros_like(m)
    r[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return r


DISK = {
    0: [(0, 0)],
    1: [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)],
    2: [(x, y) for x in (-2, -1, 0, 1, 2) for y in (-2, -1, 0, 1, 2) if x * x + y * y <= 4],
    3: [(x, y) for x in range(-3, 4) for y in range(-3, 4) if x * x + y * y <= 10],
}


def dilate(m, r):
    o = np.zeros_like(m)
    for dx, dy in DISK[r]:
        o |= shifted(m, dx, dy)
    return o


class Forge:
    def __init__(self, w, h, ox=None, oy=None):
        self.w, self.h = w, h
        self.ox = w // 2 if ox is None else ox
        self.oy = h - 4 if oy is None else oy
        self.px = np.zeros((h, w, 4), np.uint8)
        self.M = [(1.0, 0.0, 0.0, 1.0, float(self.ox), float(self.oy))]
        self.alpha = 255

    # ------------------------------------------------------------------ transforms
    @contextmanager
    def at(self, x=0, y=0, rot=0, sx=1, sy=None, snap=True):
        """Everything inside is drawn relative to (x, y), rotated and scaled."""
        sy = sx if sy is None else sy
        a, b, c, d, e, f = self.M[-1]
        tx, ty = a * x + c * y + e, b * x + d * y + f
        if snap and not rot and sx == 1 and sy == 1 and b == 0:
            tx, ty = round(tx), round(ty)
        r = math.radians(rot)
        co, si = math.cos(r), math.sin(r)
        m = (co * sx, -si * sx, si * sy, co * sy)
        self.M.append((a * m[0] + c * m[1], b * m[0] + d * m[1], a * m[2] + c * m[3], b * m[2] + d * m[3], tx, ty))
        try:
            yield self
        finally:
            self.M.pop()

    def tp(self, p):
        a, b, c, d, e, f = self.M[-1]
        return (a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f)

    # ------------------------------------------------------------------ rasterising
    def raster(self, polys):
        """Union of polygons given in local coordinates."""
        im = Image.new("L", (self.w * SS, self.h * SS), 0)
        d = ImageDraw.Draw(im)
        for poly in polys:
            q = [self.tp(p) for p in poly]
            d.polygon([(x * SS, y * SS) for x, y in q], fill=255)
        a = np.asarray(im, np.uint16).reshape(self.h, SS, self.w, SS).sum((1, 3))
        return a >= 255 * SS * SS * 0.5

    @staticmethod
    def ell(x, y, rx, ry=None, rot=0, a0=0, a1=360):
        ry = rx if ry is None else ry
        r = math.radians(rot)
        n = 40
        res = []
        for i in range(n + (0 if a1 - a0 >= 360 else 1)):
            t = math.radians(a0 + (a1 - a0) * i / n)
            u, v = rx * math.cos(t), -ry * math.sin(t)
            res.append((x + u * math.cos(r) + v * math.sin(r), y - u * math.sin(r) + v * math.cos(r)))
        return res

    @staticmethod
    def stroke_poly(pts, w0, w1=None, smooth=True, cap=True):
        """Polygons of a (tapering) thick curve."""
        w1 = w0 if w1 is None else w1
        P = catmull(pts, False, 8) if smooth and len(pts) > 2 else [(p[0], p[1]) for p in pts]
        N = len(P)
        polys = []
        for i in range(N - 1):
            (xa, ya), (xb, yb) = P[i], P[i + 1]
            wa, wb = w0 + (w1 - w0) * i / (N - 1), w0 + (w1 - w0) * (i + 1) / (N - 1)
            L = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = -(yb - ya) / L / 2, (xb - xa) / L / 2
            polys.append([(xa + nx * wa, ya + ny * wa), (xb + nx * wb, yb + ny * wb), (xb - nx * wb, yb - ny * wb), (xa - nx * wa, ya - ny * wa)])
            if cap or i:
                polys.append(Forge.ell(xa, ya, wa / 2))
        if cap:
            polys.append(Forge.ell(P[-1][0], P[-1][1], w1 / 2))
        return polys

    # ------------------------------------------------------------------ painting
    def put(self, m, col, a=None):
        a = self.alpha if a is None else a
        c = rgb(col)
        if a >= 255:
            self.px[m] = (*c, 255)
        else:
            old = self.px[m].astype(np.float32)
            k = a / 255.0
            oa = old[:, 3:4] / 255.0
            na = k + oa * (1 - k)
            res = (np.array(c, np.float32) * k + old[:, :3] * oa * (1 - k)) / np.maximum(na, 1e-6)
            self.px[m] = np.concatenate([res, na * 255], 1).round().astype(np.uint8)

    def part(self, polys, col, ol=2, sh=2, hi=0, ink=INK):
        """One body part: ink ring, base colour, shadow towards the bottom right, optional rim light."""
        m = self.raster(polys)
        d, b, l = ramp(col)
        if ol:
            self.put(dilate(m, ol) & ~m, ink)
        self.put(m, b)
        if sh:
            sx, sy = (1, 1) if sh == 1 else (1, 2) if sh == 2 else (2, 3) if sh == 3 else (sh // 2 + 1, sh)
            self.put(m & ~shifted(m, -sx, -sy), d)
        if hi:
            hx, hy = (1, 1) if hi == 1 else (1, 2) if hi == 2 else (2, hi)
            self.put(m & ~shifted(m, hx, hy) & shifted(m, -2, -2), l)
        return m

    # shorthands: smooth shape, polygon, ellipse, stroke
    def sp(self, pts, col, **k):
        return self.part([catmull(pts)], col, **k)

    def pg(self, pts, col, **k):
        return self.part([pts], col, **k)

    def el(self, x, y, rx, ry, col, rot=0, **k):
        return self.part([self.ell(x, y, rx, ry, rot)], col, **k)

    def st(self, pts, w0, w1, col, **k):
        return self.part(self.stroke_poly(pts, w0, w1), col, **k)

    # details painted inside an existing part
    def on(self, m, polys, col, a=None):
        r = self.raster(polys)
        if m is not None:
            r &= m
        self.put(r, col if not (isinstance(col, str) and col in RAMP) else RAMP[col][1], a)
        return r

    def dsp(self, m, pts, col, **k): return self.on(m, [catmull(pts)], col, **k)
    def dpg(self, m, pts, col, **k): return self.on(m, [pts], col, **k)
    def del_(self, m, x, y, rx, ry, col, rot=0, **k): return self.on(m, [self.ell(x, y, rx, ry, rot)], col, **k)
    def dst(self, m, pts, w0, w1, col, **k): return self.on(m, self.stroke_poly(pts, w0, w1), col, **k)

    def dot(self, x, y, w, h, col, a=None):
        """Axis aligned pixel block whose top left corner is (x, y) after the transform: eyes, glints, rivets."""
        X, Y = self.tp((x, y))
        X, Y = int(round(X)), int(round(Y))
        m = np.zeros((self.h, self.w), bool)
        m[max(0, Y):max(0, Y + h), max(0, X):max(0, X + w)] = True
        self.put(m, col, a)

    def aura(self, col, r=1, a=255):
        """Coloured rim around everything drawn so far (highest forms, bosses)."""
        m = self.px[..., 3] > 200
        o = dilate(m, r) & ~m
        keep = self.px[..., 3] == 0
        self.put(o & keep, col, a)

    def under(self, other):
        """Composite `other` below what is drawn here."""
        top = self.px[..., 3:4].astype(np.float32) / 255
        ba = other.px[..., 3:4].astype(np.float32) / 255
        na = top + ba * (1 - top)
        c = (self.px[..., :3] * top + other.px[..., :3] * ba * (1 - top)) / np.maximum(na, 1e-6)
        self.px = np.concatenate([c, na * 255], 2).round().astype(np.uint8)

    def image(self):
        return Image.fromarray(self.px, "RGBA")
