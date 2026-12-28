"""Drawing kit of the enemies since 2026-12-29: the concept drawings (Concept/Enemies_v01) that can be posed.

Points are concept pixels: body axis x = 0, ground y = 0, up is negative, about 700 for a plain monster.
A figure is drawn part by part in named layers (`with f.g("hand_R", at=...)`). In the game the same code runs once per frame with a
rig.Pose in CUR: the NAME of a layer decides how it moves (`_move`), arms bend after their hands (`limb`), eyes and mouths follow the pose.
A part = outline under the fill + base colour + one shadow colour along the lower edge. Hands are plain round mitts without fingers.
"""
import colorsys
import math
import re
import zlib
from contextlib import contextmanager

W, OX, OY = 1024, 512, 905
OL = 19          # visible outline
IN = 12          # visible outline of small face features
LW = 13          # inner lines
EYE = "#fff2b0"
CREAM = "#fff1d6"


# ------------------------------------------------------------------ paths
def _n(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


class D(str):
    """Path data that remembers the box of its points."""
    bb = (0, 0, 0, 0)


def _mk(s, xy):
    d = D(s)
    xs, ys = [p[0] for p in xy], [p[1] for p in xy]
    d.bb = (min(xs), min(ys), max(xs), max(ys))
    return d


def P(s):
    """'x,y x,y! x,y!30' -> [(x, y, corner radius or None)]"""
    out = []
    for t in s.split():
        m = re.fullmatch(r"(-?[\d.]+),(-?[\d.]+)(!([\d.]+)?)?", t)
        assert m, t
        r = None if not m[3] else float(m[4]) if m[4] else 14.0
        out.append((float(m[1]), float(m[2]), r))
    return out


def blob(pts, closed=True, k=.37):
    """Smooth curve through the points; '!' points are soft corners."""
    if isinstance(pts, str):
        pts = P(pts)
    n = len(pts)
    raw = pts
    nodes = []                       # x, y, in-dir, out-dir ; corner -> two nodes joined by Q
    for i, (x, y, r) in enumerate(pts):
        a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        la, lb = math.hypot(x - a[0], y - a[1]) or 1, math.hypot(b[0] - x, b[1] - y) or 1
        ua, ub = ((x - a[0]) / la, (y - a[1]) / la), ((b[0] - x) / lb, (b[1] - y) / lb)
        if not closed and i == 0:
            nodes.append((x, y, ub, ub, None)); continue
        if not closed and i == n - 1:
            nodes.append((x, y, ua, ua, None)); continue
        if r is None:
            tx, ty = ua[0] * lb + ub[0] * la, ua[1] * lb + ub[1] * la
            l = math.hypot(tx, ty) or 1
            t = (tx / l, ty / l)
            nodes.append((x, y, t, t, None))
        else:
            ra, rb = min(r, la * .45), min(r, lb * .45)
            nodes.append((x - ua[0] * ra, y - ua[1] * ra, ua, ua, (x, y)))
            nodes.append((x + ub[0] * rb, y + ub[1] * rb, ub, ub, "end"))
    m = len(nodes)
    s = [f"M{_n(nodes[0][0])} {_n(nodes[0][1])}"]
    for i in range(m if closed else m - 1):
        p, q = nodes[i], nodes[(i + 1) % m]
        if isinstance(p[4], tuple):
            s.append(f"Q{_n(p[4][0])} {_n(p[4][1])} {_n(q[0])} {_n(q[1])}")
        else:
            l = math.hypot(q[0] - p[0], q[1] - p[1]) * k
            s.append(f"C{_n(p[0] + p[3][0] * l)} {_n(p[1] + p[3][1] * l)} "
                     f"{_n(q[0] - q[2][0] * l)} {_n(q[1] - q[2][1] * l)} {_n(q[0])} {_n(q[1])}")
    return _mk("".join(s) + ("Z" if closed else ""), raw)


def mir(pts):
    if isinstance(pts, str):
        pts = P(pts)
    return [(-x, y, r) for x, y, r in reversed(pts)]


def sym(right):
    """Right half, top to bottom -> whole closed outline."""
    r = P(right) if isinstance(right, str) else list(right)
    return blob(r + [p for p in mir(r) if p[0] != 0])


def el(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return _mk(f"M{_n(cx - rx)} {_n(cy)}A{_n(rx)} {_n(ry)} 0 1 1 {_n(cx + rx)} {_n(cy)}"
               f"A{_n(rx)} {_n(ry)} 0 1 1 {_n(cx - rx)} {_n(cy)}Z", [(cx - rx, cy - ry), (cx + rx, cy + ry)])


def box(x0, y0, x1, y1, r=16):
    return blob([(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)])


def bar(x0, y0, x1, y1, w, w1=None):
    """Rounded stick between two points."""
    w1 = w if w1 is None else w1
    l = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / l / 2, (x1 - x0) / l / 2
    r = min(w, w1) * .42
    return blob([(x0 + nx * w, y0 + ny * w, r), (x1 + nx * w1, y1 + ny * w1, r),
                 (x1 - nx * w1, y1 - ny * w1, r), (x0 - nx * w, y0 - ny * w, r)])


class Cur:
    """What the frame that is being drawn needs to know; rest = the figure as in the concept."""
    p = None          # rig.Pose
    u = 1.0           # concept pixels per unit of the rig
    th = 1.0          # outline factor: small monsters get thicker lines, so all units share one line width on the screen
    at = {}           # places of the layers at rest
    cfg = {}          # the entry of the unit in roster.py
    bare = False      # only the body: what counts for the hit circle
    arm = None        # (dx, dy, turn, x, y) of the hand the arm in work leads to
CUR = Cur()


def limb(a, m, b, w0, w1, wm=None):
    """Soft tapered arm or leg along a bent line a-m-b. Inside an arm layer the end follows the hand."""
    if CUR.arm:
        dx, dy, tn, hx, hy = CUR.arm
        c, s = math.cos(math.radians(tn)), math.sin(math.radians(tn))
        x, y = b[0] - hx, b[1] - hy
        q = (hx + x * c - y * s + dx, hy + x * s + y * c + dy)
        m = (m[0] + (q[0] - b[0]) * .5, m[1] + (q[1] - b[1]) * .5)
        b = q
    wm = (w0 + w1) / 2 if wm is None else wm
    def q(t):
        c = (2 * m[0] - (a[0] + b[0]) / 2, 2 * m[1] - (a[1] + b[1]) / 2)
        x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0]
        y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]
        dx = 2 * (1 - t) * (c[0] - a[0]) + 2 * t * (b[0] - c[0])
        dy = 2 * (1 - t) * (c[1] - a[1]) + 2 * t * (b[1] - c[1])
        l = math.hypot(dx, dy) or 1
        return x, y, dx / l, dy / l
    L, R = [], []
    for t, w in ((0, w0), (.5, wm), (1, w1)):
        x, y, dx, dy = q(t)
        L.append((x - dy * w / 2, y + dx * w / 2, None))
        R.append((x + dy * w / 2, y - dx * w / 2, None))
    xa, ya, da, ea = q(0)
    xb, yb, db, eb = q(1)
    return blob(L + [(xb + db * w1 * .5, yb + eb * w1 * .5, None)] + R[::-1] + [(xa - da * w0 * .5, ya - ea * w0 * .5, None)])


def cog(cx, cy, tips, r_in, r_tip=26, r_val=12, ky=1.0):
    """Big blunt burst (manes, thorns, sun rays): tips = [(angle deg, radius)], closed through the centre side."""
    out = []
    for i, (a, rad) in enumerate(tips):
        t = math.radians(a)
        out.append((cx + rad * math.cos(t), cy - rad * math.sin(t) * ky, r_tip))
        if i + 1 < len(tips):
            m = math.radians((a + tips[i + 1][0]) / 2)
            out.append((cx + r_in * math.cos(m), cy - r_in * math.sin(m) * ky, r_val))
    return out


def lobes(cx, cy, tips, r_in, wide=.30, r_val=10, ky=1.0):
    """Fat rounded petals (manes, plumes, thorn balls), the big sister of cog(): tips = [(angle, radius)]."""
    out = []
    for i, (a, rad) in enumerate(tips):
        gap = min(abs(a - tips[j][0]) for j in (i - 1, i + 1) if 0 <= j < len(tips))
        for da, f in ((-gap * wide, .915), (0, 1.0), (gap * wide, .915)):
            t = math.radians(a + (da if tips[0][0] < tips[-1][0] else -da))
            out.append((cx + rad * f * math.cos(t), cy - rad * f * math.sin(t) * ky, None))
        if i + 1 < len(tips):
            m = math.radians((a + tips[i + 1][0]) / 2)
            out.append((cx + r_in * math.cos(m), cy - r_in * math.sin(m) * ky, r_val))
    return out


# ------------------------------------------------------------------ colour
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def dark(c, k=.80):
    """The one shadow colour of a surface: darker, a touch towards wine."""
    r, g, b = rgb(c)
    mixv = [v * k * .92 + t * .08 for v, t in zip((r, g, b), (96, 24, 72))]
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in mixv)


def fl(d, c):
    return f'<path d="{d}" fill="{c}"/>'


def ln(d, c, w=LW):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{_n(w)}" stroke-linecap="round" stroke-linejoin="round"/>'


def wrap(y, dip, h, c, ink, cx=0, hw=420, tilt=0):
    """Band that goes round a form (belt, cuff, hat band): used inside a part, so it ends at its contour."""
    def d(e):
        return (f"M{_n(cx - hw)} {_n(y - dip - tilt - e)}Q{_n(cx)} {_n(y + dip - e)} {_n(cx + hw)} {_n(y - dip + tilt - e)}"
                f"V{_n(y - dip + tilt + h + e)}Q{_n(cx)} {_n(y + dip + h + e)} {_n(cx - hw)} {_n(y - dip - tilt + h + e)}Z")
    return fl(d(IN), ink) + fl(d(0), c)


# ------------------------------------------------------------------ figure


class Fig:
    def __init__(self, id, name, ink, note="", scale=1.0, dx=0):
        self.id, self.name, self.ink, self.note, self.scale, self.dx = id, name, ink, note, scale, dx
        self.o, self.k, self.parts, self.stack = [], 0, [], []

    @contextmanager
    def g(self, name, pivot=None, at=None, rot=0, s=1.0, flip=False):
        """Named layer. pivot = joint for a later rig, in the space the layer is placed in."""
        tf = ""
        if at or rot or s != 1 or flip:
            x, y = at or (0, 0)
            tf = f"translate({_n(x)} {_n(y)})" + (f" rotate({_n(rot)})" if rot else "")
            if s != 1 or flip:
                tf += f" scale({_n(-s) if flip else round(s, 3)} {round(s, 3)})"
        pv = pivot or at or (0, 0)
        self.parts.append({"name": name, "at": pv, "rot": rot})
        mv, keep = self._move(name, pv, rot, flip) if CUR.p else ("", True)
        old = CUR.arm
        if CUR.p and name.startswith("arm_"):
            CUR.arm = self._hand(name[-1], flip)
        self.stack.append(name)
        n = len(self.o)
        self.o.append(f'<g transform="{mv} {tf}">' if (mv + tf) else "<g>")
        yield self
        self.o.append("</g>")
        self.stack.pop()
        CUR.arm = old
        if not keep:
            del self.o[n:]

    # ---------------------------------------------------------- posing
    def _hand(self, side, flip=False):
        """Move of a hand in concept pixels and its place at rest; mirrored inside a mirrored layer."""
        p, u = CUR.p, CUR.u
        q = p.R if side == "R" else p.L
        x, y = next((CUR.at[n] for n in (f"{h}_{side}" for h in ("hand", "claw", "glove", "fist", "paw", "jar_fist")) if n in CUR.at),
                    CUR.at.get(CUR.cfg.get("hold", ""), (0, 0)))
        k = -1 if flip else 1
        return q[0] * u * k, q[1] * u, q[2] * k, x * k, y

    def _move(self, name, pv, rot, flip):
        p, u, cfg = CUR.p, CUR.u, CUR.cfg
        root = not self.stack
        x, y = pv
        side = name[-1] if name[-2:] in ("_L", "_R") else ""
        turn = lambda a, px=x, py=y: f"rotate({_n(a)} {_n(px)} {_n(py)})" if abs(a) > .05 else ""
        is_r = name.startswith("weapon") or name in ("hand_R", "claw_R", "glove_R", "fist_R", "paw_R", "jar_fist_R", "bomb_R")
        is_l = name in ("hand_L", "claw_L", "glove_L", "fist_L", "paw_L", "jar_fist_L", "bomb_L", "arrow", "shield")
        keep = not (CUR.bare and (is_r or is_l or name.startswith(("arm", "tail", "sack", "bandage_tail", "bandana_ends"))))
        if name in cfg.get("shot", ()) and p.clip == "attack" and .3 < p.t < .8:
            keep = False                                   # it is in the air
        t = ""
        if name.startswith("foot_") and root:
            f = p.fL if side == "L" else p.fR
            return f"translate({_n((p.x + f[0]) * u)} {_n((f[1] + min(0, p.y * .55)) * u)}) " + turn(f[2], x, 0), keep
        leg = next((q for q in ("leg_", "hind_leg", "fore_leg", "front_leg", "back_leg", "front_paw") if name.startswith(q)), None)
        if leg or name.startswith("legs_"):
            if leg and p.clip == "walk":
                front = any(q in name for q in ("fore", "front", "mid"))
                me = name if side else (self.stack[0] if self.stack else name)
                a = p.t * 2 * math.pi + (math.pi if (me.endswith("R")) != front else 0)
                t = f"translate({_n(5 * u * math.cos(a) * .6)} {_n(-9 * u * max(0, math.sin(a)))}) "
            return (f"translate({_n(p.x * u)} {_n(min(0, p.y * .5) * u)}) " if root else "") + t, keep
        if root:
            t = f"translate({_n(p.x * u)} {_n(p.y * u)}) rotate({_n(p.lean * cfg.get('lean', .85))}) scale({p.sx:.3f} {p.sy:.3f}) "
        if is_r or is_l:
            dx, dy, tn, hx, hy = self._hand("L" if is_l else "R")
            if cfg.get("trail") and p.smear and name.startswith("weapon") and root and p.clip == "attack":
                import rig
                r0, r1, col = cfg["trail"]
                w = rig.smear(r0, r1, rot + tn - 105, rot + tn - 6, col, p.smear)
                self.o.append(f'<g transform="{t}translate({_n(hx + dx)} {_n(hy + dy)})">{w}</g>')
            return t + f"translate({_n(dx)} {_n(dy)}) " + turn(tn, hx, hy), keep
        lag, w = p.lag, p.wing
        mir = -1 if self.stack and self.stack[0].endswith("_L") else 1       # inside a mirrored layer
        has = lambda *q: name.startswith(q)
        if root and has("wing"):
            t += turn(-cfg.get("flap", 20) * w * (-1 if flip else 1))
        elif has("tail", "sack"):
            t += turn((lag * cfg.get("taillag", .9) + 4 * w) * mir)
        elif has("cape", "veil_back", "bandage_tail", "bandana_ends", "chest_tuft"):
            t += turn((lag * .8 + 3 * w) * mir)
        elif has("stem", "leaf", "shoot", "twig", "lotus", "flower", "feather", "pompom", "crest", "antenna", "crystal_", "siren"):
            t += turn((lag * .8) * mir * (.4 if has("crystal", "crest", "siren") else 1))
        elif has("cap", "hat", "helmet", "hood", "crown", "fur_hat", "lily_hat", "headband", "antler", "horn", "eye_stalk", "eyeball", "eye_", "ear", "hair", "veil_front", "frill", "cheek_fin", "beard", "brow", "face", "head", "backpack", "back_thorns", "flame"):
            hx, hy = CUR.at.get("head", CUR.at.get("face", (0, -200)))
            own = {"cap": .55, "hat": .6, "helmet": .45, "crown": .5, "fur_hat": .5, "lily_hat": .8, "back_thorns": .5, "flame": .4}.get(name, 0)
            if root and self.stack == [] and not has("back"):
                t += turn(lag * .28 * mir, hx * mir, hy)
            t += turn(lag * own * .7)
        return t, keep

    def maw(self, x, y, w, teeth=True, h=1.0):
        """The mouth of a blow, wide open. False while the mouth stays as drawn: `if not f.maw(...): <the closed mouth>`."""
        m = CUR.p.mouth if CUR.p else 0
        if m < .3:
            return False
        hh = w * (.30 + .42 * m) * h
        d = blob([(x - w, y - hh * .5, 20), (x, y - hh * .72, None), (x + w, y - hh * .5, 20), (x + w * .72, y + hh * .7, None), (x, y + hh, None), (x - w * .72, y + hh * .7, None)])
        self.p(d, "#6e2030", fl(el(x, y + hh * .95, w * .55, hh * .5), "#f27a82"), sh=None, w=IN)
        if teeth:
            for s in (-1, 1):
                self.tooth(x + s * w * .52, y - hh * .62, w * .38, hh * .62)
        return True

    def _clip(self, ds, body):
        self.k += 1
        i = "e%08x" % (zlib.crc32("".join(ds).encode()) & 0xffffffff)      # many frames share one page
        self.o.append(f'<clipPath id="{i}">' + "".join(f'<path d="{d}"/>' for d in ds)
                      + f'</clipPath><g clip-path="url(#{i})">{body}</g>')

    def p(self, d, c, inner="", sh="auto", w=OL, ink=None, sc=None):
        """One part. d may be a list: several shapes under one common outline."""
        ds = [d] if isinstance(d, str) else list(d)
        ink = ink or self.ink
        w = w * CUR.th
        for x in ds:
            self.o.append(f'<path d="{x}" fill="{ink}" stroke="{ink}" stroke-width="{_n(w * 2)}" stroke-linejoin="round"/>')
        if sh == "auto":
            h = max(x.bb[3] for x in ds) - min(x.bb[1] for x in ds)
            sh = (0, -min(24, h * .15))
        if sh:
            self.o += [fl(x, sc or dark(c)) for x in ds]
            up = f'<g transform="translate({_n(sh[0])} {_n(sh[1])})">' + "".join(fl(x, c) for x in ds) + "</g>"
            self._clip(ds, up + inner)
        else:
            self.o += [fl(x, c) for x in ds]
            if inner:
                self._clip(ds, inner)

    def flat(self, d, c):
        self.o.append(fl(d, c))

    def line(self, d, c=None, w=LW):
        self.o.append(ln(d, c or self.ink, w * CUR.th))

    # ---------------------------------------------------------- body bits
    def pair(self, name, fn, pivot=None):
        """Same layer on both sides: drawn on the right (+x), mirrored for the left."""
        for side, flip in (("L", True), ("R", False)):
            pv = None if pivot is None else (-pivot[0] if flip else pivot[0], pivot[1])
            with self.g(f"{name}_{side}", pivot=pv, flip=flip):
                fn()

    def feet(self, x, w, h, c, leg=None, legc=None, y=0, claws=None, back="R", step=16):
        """Stubby boots, toes to the viewer and a little out. The back foot stands a little higher on the canvas."""
        for side, flip in (("L", True), ("R", False)):
            yy = y - (step if side == back else 0)
            with self.g(f"foot_{side}", pivot=((-x if flip else x), yy - h), flip=flip):
                if leg:
                    self.p(limb((x - 4, yy - h - leg), (x, yy - h - leg * .4), (x, yy - h * .85), w * .72, w * .66), legc or c)
                self.p(blob([(x - w * .34, yy - h, None), (x + w * .26, yy - h, None), (x + w * .47, yy - h * .5, None),
                             (x + w * .56, yy - h * .1, 22), (x + w * .03, yy + 1, None), (x - w * .5, yy - h * .1, 22),
                             (x - w * .46, yy - h * .5, None)]), c)
                for t in claws or ():
                    self.p(blob([(x + t - 13, yy - h * .34, None), (x + t + 13, yy - h * .34, None), (x + t, yy + 6, 8)]), CREAM, w=IN, sh=None)

    def fist(self, c):
        """Closed hand: a plain round mitt, no finger lines (user feedback of 2026-12-28)."""
        self.p(blob("0,-53 44,-38 60,2 44,40 0,53 -44,40 -60,2 -44,-38"), c)

    def grip(self, c, side=1):
        """The same mitt closed round an upright shaft through (0, 0); the shaft passes behind it."""
        self.p(blob("0,-50 42,-38 55,0 42,38 0,50 -42,38 -55,0 -42,-38"), c)

    def eyes(self, x, y, w, h, tilt=.42, c=EYE, edge=IN):
        """Two plain eyes without pupils, cut by an angry lid. The pose picks the look."""
        for side, flip in (("L", True), ("R", False)):
            self.eye(f"eye_{side}", x, y, w, h, tilt, flip, c, edge)

    def eye(self, name, x, y, w, h, tilt=.42, flip=False, c=EYE, edge=IN):
        mood = CUR.p.eye if CUR.p else "n"
        with self.g(name, pivot=(-x if flip else x, y), flip=flip):
            if mood in ("blink", "joy"):
                self.line(f"M{_n(x - w * .46)} {_n(y + h * .14)}Q{_n(x)} {_n(y + h * .42)} {_n(x + w * .46)} {_n(y - h * .02)}", w=17)
                return
            if mood == "mad":
                tilt, h = tilt + .1, h * .92
            elif mood == "wow":
                tilt, h = tilt * .75, h * 1.14
            self.p(blob([(x - w * .5, y - h * .5 + h * tilt, 9), (x + w * .5, y - h * .5, 9), (x + w * .5, y + h * .1, None),
                         (x + w * .12, y + h * .5, None), (x - w * .38, y + h * .36, None)]), c, w=edge, sh=None)

    def tooth(self, x, y, w, h, c=CREAM, edge=IN):
        """One blunt tooth: base at y, tip at y + h (negative h points up)."""
        self.p(blob([(x - w / 2, y, 6), (x + w / 2, y, 6), (x + w * .16, y + h, 9), (x - w * .16, y + h, 9)]), c, w=edge, sh=None)

    def leaf(self, c, l=120, w=64, vein=True):
        """Leaf from (0, 0) upwards."""
        self.p(blob([(0, 0, 8), (w * .55, -l * .42, None), (0, -l, 10), (-w * .55, -l * .42, None)]), c,
               ln(f"M0 -10V{_n(-l * .66)}", dark(c), 10) if vein else "", sh=None)

    def crown(self, w, h, c="#ffc23a", gem="#e8344a", dip=.24, back=True):
        """Three-point crown seen a little from above: the far wall shows its inside. Bottom centre at (0, 0)."""
        hw = w / 2
        if back:
            self.p(blob([(-hw * .86, -h * .30, 6), (-hw * .60, -h * 1.02, 16), (0, -h * .74, 10), (hw * .60, -h * 1.02, 16), (hw * .86, -h * .30, 6)]),
                   dark(c, .72), sh=None)
        self.p(blob([(-hw * 1.10, -h * .92, 16), (-hw * .52, -h * .50, 12), (0, -h * .98, 16), (hw * .52, -h * .50, 12), (hw * 1.10, -h * .92, 16),
                     (hw * .92, -h * dip * .6, 12), (0, h * .06, None), (-hw * .92, -h * dip * .6, 12)]), c)
        if gem:
            self.p(el(0, -h * .32, h * .13, h * .15), gem, w=IN, sh=None)

    def body(self):
        return "".join(self.o)
