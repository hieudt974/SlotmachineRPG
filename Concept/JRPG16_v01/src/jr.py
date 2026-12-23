"""JRPG16: drawing engine of the "16-bit JRPG" concept style (option D).

Geometry and transforms come from the Redthorn Forge (read only); everything visible is different:
  * every part is lit as a round volume from the top left and cut into 5 hue shifted tones (warm light, plum shadow)
  * 1 px outlines: dark tone of the material inside the figure, near black on the silhouette
  * big anime eyes, hair built from single locks, short body with real arms, legs and boots
(0, 0) = ground between the feet, y down, the character looks right.
"""
import os, sys, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "ArtSource", "redthorn"))
sys.dont_write_bytecode = True
import forge
from forge import Forge, catmull, shifted, dilate, rgb

INK = (24, 14, 22)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# name: line, deep, shade, base, light, glint
T = {
    "skin": "#5a2a2a #b8695a #e09a78 #f7c9a0 #ffe2c0 #fff3dc", "tan": "#4a241f #9a5a42 #c4835c #e0a878 #f4c99a #ffe6c2",
    "umber": "#2c1518 #5e3230 #84493c #a9654c #c98764 #e6b08a", "pale": "#3f4252 #7f8a92 #a8b8b0 #ccd9c6 #e6efd9 #fbfff0",
    "blond": "#4f2618 #9a5a2a #c98a38 #ecb950 #ffdc7c #fff5bd", "ginger": "#4a1a16 #97371f #cf5a26 #f08436 #ffb35a #ffdd96",
    "brown": "#2b1618 #55302a #7d4a36 #a56a48 #c98f62 #e8bd8c", "bark": "#1e1216 #3b2426 #583631 #7a4d3e #9c6b51 #c3966f",
    "leather": "#2e1614 #64352a #935232 #bd7640 #dea05c #f6cb8a", "raven": "#120f20 #25203c #3a3458 #544d78 #7c78a4 #b4b4d6",
    "silver": "#2c2c44 #6a6c8a #9a9fb8 #c8cedd #e8ecf3 #ffffff", "white": "#3b3550 #8583a4 #b9b9cf #e2e2ea #f7f6f4 #ffffff",
    "gold": "#4a2314 #9c5a20 #d08c2c #f4bf42 #ffe276 #fffbcc", "steel": "#1f2438 #46526e #6f7f9c #9fb0c6 #cddae6 #ffffff",
    "iron": "#171a2a #30384e #4a566f #6c7b95 #97a7bb #cfdbe6", "red": "#3c0f1c #7c1f2c #b23333 #dc5240 #f7805a #ffbd90",
    "crimson": "#2e0c1c #611830 #8f2538 #ba3a44 #dd6358 #f8a084", "leaf": "#12301f #23603a #3b8b40 #63b548 #9adb5c #d8f58e",
    "moss": "#1b2a1c #37502c #557338 #7b9a48 #a9c263 #dbe497", "sage": "#24301f #4c6638 #70904a #98b75e #c3da80 #ebf4b4",
    "teal": "#0f2830 #1d5058 #2f7c7a #4ea89a #86d2b8 #ccf4dc", "mint": "#134040 #2b7f74 #4db596 #80debc #b8f6d6 #effff4",
    "blue": "#141c48 #263a80 #355cb8 #4a86e0 #7db8f8 #c6e8ff", "navy": "#10122e #1f2750 #31407a #4a60a4 #7390ca #b0cbee",
    "sky": "#173a5c #2f7aa8 #4aaed4 #80d8ee #bcf2fa #f4ffff", "violet": "#1f1240 #40256e #64409e #8c64c8 #b794e8 #e4ccff",
    "plum": "#180d28 #331c48 #502d66 #714588 #9a6aac #cba0d2", "pink": "#4a1438 #98306a #cc5490 #f084b0 #ffb4cc #ffe2e8",
    "orange": "#481a14 #96401e #cc6826 #f09438 #ffc25e #ffeaa0", "cream": "#4c3028 #a5805c #d0ac7c #f0d6a4 #fdeecb #fffbee",
    "bone": "#382c30 #7c6c60 #aa9a80 #d6c9a6 #f2ead0 #ffffff", "sand": "#40261e #8d6238 #b98d4c #dfb86c #f6da98 #fff4cc",
    "clay": "#35151a #703028 #a24e34 #cb7548 #eaa06c #ffd0a0", "turq": "#0c2c38 #14606a #1e9490 #3cc4ae #84ead0 #d8fff0",
    "lime": "#233010 #4e701c #7ba628 #aed43e #dcf46c #fbffb8", "coal": "#0e0c18 #1d1c30 #2e2f48 #454866 #686e8e #a0a8c0",
    "magma": "#5a1010 #b02a14 #ea5a1c #ff962c #ffd052 #fffac0", "arc": "#20185c #4038a4 #6a62dc #9a98ff #ccccff #ffffff",
    "ghost": "#1c4a5c #3f94a2 #6cc8c8 #a6ecdf #dafcf0 #ffffff", "frost": "#1c3058 #3c66a0 #64a0d4 #98d0f2 #d0f0ff #ffffff",
    "rust": "#2c1016 #5e2424 #8a3a2a #b45a38 #d88654 #f6bc88", "troll": "#142634 #2c4e60 #447486 #689ca8 #98c6c6 #d4eee4",
    "rock": "#231820 #48353a #6b5350 #907468 #b79a86 #e0c8b0", "croc": "#12281e #265038 #3e7a40 #66a34a #9cca60 #d8ee98",
    "wood": "#2c1614 #613626 #8f5634 #ba7e4a #dca86c #f6d6a0", "rose": "#401024 #8c2c48 #c04a60 #e67880 #fcaaa0 #ffdccc",
    "boar": "#24121a #4a2a2c #6e4238 #945f48 #ba8660 #dfb488", "fog": "#15182c #2f3452 #4b5378 #6c769e #98a3c6 #d2dbee",
}
T = {k: tuple(rgb(x) for x in v.split()) for k, v in T.items()}


def tones(c):
    """6 tones of a material: a name, one colour, or a ready list."""
    if isinstance(c, str) and c in T:
        return T[c]
    if isinstance(c, (list, tuple)) and len(c) == 6:
        return tuple(rgb(x) for x in c)
    b = rgb(c)
    return (mix(b, "#180c20", .8), mix(b, "#3a1840", .55), mix(b, "#5a2848", .28), b, mix(b, "#fff0b0", .35), mix(b, "#fffff0", .75))


def edt(m):
    """Distance of every mask pixel to the outside."""
    d = np.zeros(m.shape, np.float32)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return d
    e = dilate(m, 1) & ~m
    ey, ex = np.nonzero(np.pad(e, 0))
    if not len(ey):
        return m.astype(np.float32) * 9
    for s in range(0, len(ys), 2048):
        yy, xx = ys[s:s + 2048, None], xs[s:s + 2048, None]
        d[ys[s:s + 2048], xs[s:s + 2048]] = np.sqrt(((yy - ey[None]) ** 2 + (xx - ex[None]) ** 2).min(1))
    return d


def blur(z, n=1):
    for _ in range(n):
        p = np.pad(z, 1, mode="edge")
        z = sum(p[1 + a:p.shape[0] - 1 + a, 1 + b:p.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
    return z


class J(Forge):
    LIGHT = np.array([-.52, -.66, .54])

    def shade(self, m, r=None, grad=.22, bias=0.0):
        """0..4 tone index of every pixel of a volume with mask m."""
        d = edt(m)
        mx = d.max()
        R = min(mx, r or 11) + .01
        t = np.clip(d / R, 0, 1)
        z = blur(np.where(m, R * np.sqrt(1 - (1 - t) ** 2), 0), 2)
        gy, gx = np.gradient(z)
        n = np.stack([-gx, -gy, np.ones_like(z)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        v = n @ self.LIGHT
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        pos = ((Y - y0) / max(1, y1 - y0) * .65 + (X - x0) / max(1, x1 - x0) * .35)
        v = v + (0.5 - pos) * 2 * grad + bias
        k = np.digitize(v, (.10, .38, .70, .93))
        # majority filter: clusters instead of single pixels
        if m.sum() > 60:
            cnt = np.stack([sum(shifted((k == i) & m, a, b).astype(np.int8) for a in (-1, 0, 1) for b in (-1, 0, 1)) for i in range(5)], -1)
            own = np.take_along_axis(cnt, k[..., None], -1)[..., 0]
            k = np.where(own <= 3, cnt.argmax(-1), k)
        return k

    def part(self, polys, col, ol=1, r=None, grad=.22, bias=0.0, line=None, flat=False, lim=4, **_):
        m = self.raster(polys)
        if not m.any():
            return m
        t = tones(col)
        if ol:
            self.put(dilate(m, 1) & ~m, line if line is not None else mix(t[0], INK, .35))
        if flat:
            self.put(m, t[3])
            return m
        k = np.minimum(self.shade(m, r, grad, bias), lim)
        for i in range(5):
            q = m & (k == i)
            if q.any():
                self.put(q, t[i + 1])
        return m

    def on(self, m, polys, col, a=None):
        q = self.raster(polys)
        if m is not None:
            q &= m
        self.put(q, tones(col)[3] if isinstance(col, str) and col in T else col, a)
        return q

    def tone(self, m, polys, col, i):
        return self.on(m, polys, tones(col)[i])

    # lock of hair / feather / leaf blade: root, bend, tip
    def lock(self, pts, w, col, tip=.6, ol=1, soft=True, **k):
        P = catmull(pts, False, 8)
        N = len(P)
        L, R = [], []
        for i, (x, y) in enumerate(P):
            x0, y0 = P[max(0, i - 1)]; x1, y1 = P[min(N - 1, i + 1)]
            q = math.hypot(x1 - x0, y1 - y0) or 1
            u = i / (N - 1)
            ww = w / 2 * (min(1, .72 + u * 1.2) if u < .3 else min(1, max(0, (1 - u) / .55)) ** .8) + (tip / 2) * u
            L.append((x - (y1 - y0) / q * ww, y + (x1 - x0) / q * ww)); R.append((x + (y1 - y0) / q * ww, y - (x1 - x0) / q * ww))
        return self.part([L + R[::-1]], col, ol=ol, line=tones(col)[1] if soft else None, **k)

    def leaf(self, x, y, L, rot, col="leaf", w=.3):
        with self.at(x, y, rot):
            m = self.sp([(0, 0, 1), (L * .4, -L * w), (L, 0, 1), (L * .4, L * w)], col, grad=.3)
            self.dst(m, [(1, 0), (L * .85, 0)], 1, 1, tones(col)[1])
            for u in (.3, .55):
                self.dst(m, [(L * u, 0), (L * (u + .16), -L * w * .7)], .9, .9, tones(col)[2])
        return m

    def px_(self, x, y, w, h, col, a=None):
        """Pixel block; w and h are real pixels."""
        Forge.dot(self, x, y, w, h, col, a)

    def finish(self):
        op = self.px[..., 3] > 200
        clear = self.px[..., 3] == 0
        edge = op & dilate(clear, 1)
        # selective outline: the silhouette ring goes near black, lit edges keep a little colour
        c = self.px[..., :3].astype(np.float32)
        lum = c.mean(-1)
        q = edge & (lum < 120)
        self.px[q, :3] = (c[q] * .3 + np.array(INK) * .7).astype(np.uint8)
        o = dilate(op & ~q, 1) & clear
        self.put(o, INK)
        return self

    def halo(self, col, r=1, a=255):
        op = self.px[..., 3] > 200
        self.put(dilate(op, r) & (self.px[..., 3] == 0), tones(col)[4] if isinstance(col, str) and col in T else col, a)


def new(w=170, h=150, ox=80, oy=138):
    return J(w, h, ox, oy)
