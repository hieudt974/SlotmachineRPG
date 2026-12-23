"""Shared rig: poses of the three animations plus the body parts and weapons units are assembled from."""
import math

from forge import INK, RAMP, YEL, Forge, catmull, ramp

IDLE, WALK, ATTACK = 6, 6, 6


class Pose:
    """All moving values of one frame. Characters read what they need."""
    def __init__(self, anim, i):
        self.anim, self.i = anim, i
        self.x = self.y = 0.0          # whole body offset
        self.lean = 0.0                # whole body rotation (ccw)
        self.head = 0.0                # head offset (down +)
        self.sway = 0.0                # cloth / tail / hair, -1..1
        self.fl = self.fr = (0.0, 0.0) # feet offsets
        self.hand = (0.0, 0.0)         # weapon hand offset
        self.off = (0.0, 0.0)          # other hand offset
        self.wa = 0.0                  # weapon angle offset (ccw)
        self.sq = 0.0                  # squash, + = flatter
        self.k = -1                    # attack frame
        self.pull = 0.0                # bow string / charge 0..1
        self.smear = 0.0               # strength of the swing arc
        self.glow = 0.0
        self.t = 0.0                   # phase 0..1
        if anim == "idle":
            a = 2 * math.pi * i / IDLE
            self.t = i / IDLE
            s = math.sin(a)
            self.head = 1 if s < -0.3 else 0
            self.sq = 0.03 * -s
            self.sway = math.sin(a - 0.9)
            self.hand = (0, round(1.0 * math.sin(a - 0.7)))
            self.off = (0, round(1.0 * math.sin(a - 0.4)))
            self.glow = 0.5 + 0.5 * math.sin(a)
        elif anim == "walk":
            a = 2 * math.pi * i / WALK
            self.t = i / WALK
            s, c = math.sin(a), math.cos(a)
            self.y = -abs(round(2.4 * s))
            self.lean = -5 + 3 * c
            self.sway = -0.8 + 0.6 * math.sin(2 * a)
            self.fl = (4 * c, -3.5 * max(0, s))
            self.fr = (-4 * c, -3.5 * max(0, -s))
            self.hand = (2 * c, -1 * abs(s))
            self.off = (-2 * c, -1 * abs(s))
            self.wa = 6 * s
            self.head = 0 if abs(s) > 0.5 else 1
            self.glow = 0.5 + 0.5 * s
        else:
            self.k = i
            self.t = i / ATTACK

    def melee(self, wind=95, cut=-75, reach=9, up=-9):
        """Overhead / side swing: wind up, cut through, hold, recover."""
        if self.k < 0:
            return self
        #        x    lean  wa    hand              smear head
        table = [(-4, 9, wind, (-9, up), 0, 1),
                 (3, -6, wind * 0.25, (reach * 0.5, up * 0.8), 0.6, 0),
                 (8, -11, cut, (reach, 3), 1.0, 1),
                 (8, -10, cut - 8, (reach, 4), 0.35, 1),
                 (4, -4, cut * 0.5, (reach * 0.5, 2), 0, 0),
                 (1, 0, 0, (0, 0), 0, 0)]
        self.x, self.lean, self.wa, self.hand, self.smear, self.head = table[self.k]
        self.off = (-self.x * 0.5, 0)
        self.fl = (-self.x * 0.8, 0)
        self.fr = (self.x * 0.3, 0)
        self.sway = [-0.4, 0.6, 1.2, 0.8, 0.2, 0][self.k]
        return self

    def thrust(self, back=9, reach=15):
        if self.k < 0:
            return self
        table = [(-4, 6, (-back, 0), 0, 1), (4, -6, (reach * .7, 0), .7, 0), (9, -9, (reach, 0), 1, 0), (8, -8, (reach * .9, 0), .3, 0), (4, -3, (reach * .3, 0), 0, 0), (1, 0, (0, 0), 0, 0)]
        self.x, self.lean, self.hand, self.smear, self.head = table[self.k]
        self.fl = (-self.x * 0.8, 0)
        self.fr = (self.x * 0.3, 0)
        self.sway = [-0.4, 0.8, 1.2, 0.8, 0.2, 0][self.k]
        return self

    def shoot(self):
        """Bow: short draw, the arrow leaves on frame 3 (index 2), the contact frame of every attack (Unit.StrikeAt in the game)."""
        if self.k < 0:
            return self
        self.pull = [0.6, 1.0, 0.0, 0.0, 0.0, 0.2][self.k]
        self.x = [-1, -2, 1, 1, 0, 0][self.k]
        self.lean = [2, 4, -3, -2, -1, 0][self.k]
        self.wa = [0, 0, 6, 3, 0, 0][self.k]
        self.smear = [0, 0, 1, 0.4, 0, 0][self.k]
        self.sway = [0, -0.4, 0.8, 0.5, 0.2, 0][self.k]
        return self

    def cast(self, lift=8):
        """Staff: lift, flash, lower."""
        if self.k < 0:
            return self
        self.hand = [(-3, 1), (2, -lift * 0.7), (5, -lift), (5, -lift), (3, -lift * 0.5), (0, 0)][self.k]
        self.off = [(-1, 0), (2, -4), (5, -6), (5, -6), (2, -3), (0, 0)][self.k]
        self.wa = [14, -4, -16, -14, -6, 0][self.k]
        self.lean = [5, 0, -6, -5, -2, 0][self.k]
        self.x = [-2, 0, 3, 3, 1, 0][self.k]
        self.glow = [0.4, 1.0, 1.6, 1.2, 0.6, 0.2][self.k]
        self.smear = [0, 0.5, 1, 0.5, 0, 0][self.k]
        self.sway = [-0.5, 0.4, 1.1, 0.8, 0.2, 0][self.k]
        return self


# ---------------------------------------------------------------------- parts
def ground(c, rx, x=0, ry=None):
    """Contact shadow (drawn last with Forge.under so it never covers the unit)."""
    s = Forge(c.w, c.h, c.ox, c.oy)
    s.on(None, [s.ell(x, 0, rx, ry or max(2.5, rx * 0.24))], "#0d0f1c", a=95)
    c.under(s)


def feet(c, p, col="bark", gap=6, rx=4.2, ry=3.0, y=-2):
    for s, f in ((-1, p.fl), (1, p.fr)):
        c.el(s * gap + f[0] + p.x * 0.4, y + f[1], rx, ry, col, sh=1)


def hand(c, x, y, col="skin", r=3.7):
    return c.el(x, y, r, r, col, sh=1)


def eyes(c, x, y, gap=8, w=3, h=4, col=INK, glint=None, blink=False):
    for i in range(2):
        if blink:
            c.dot(x + i * gap, y + h // 2, w, 1, col)
        else:
            c.dot(x + i * gap, y, w, h, col)
            if glint:
                c.dot(x + i * gap + (w - 1), y, 1, 1, glint)


def vfoe(c, x, y, gap=8, w=3, h=4, col=YEL, mad=False):
    """Glowing eyes on a void face; mad = slanted lids."""
    eyes(c, x, y, gap, w, h, col)
    if mad:
        c.dot(x + w - 1, y, 1, 1, INK) if False else None
        c.dot(x, y, 1, 1, INK)
        c.dot(x + gap + w - 1, y, 1, 1, INK)


def arc_smear(c, x, y, r0, r1, a0, a1, col="#fff1cf", a=230, n=18):
    """Crescent left by a swing between two angles (ccw degrees)."""
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        an = math.radians(a0 + (a1 - a0) * t)
        th = (r1 - r0) * math.sin(math.pi * min(1, t * 0.5 + 0.02) ) * 1.0
        outer.append((x + r1 * math.cos(an), y - r1 * math.sin(an)))
        inner.append((x + (r1 - th) * math.cos(an), y - (r1 - th) * math.sin(an)))
    c.on(None, [outer + inner[::-1]], col, a=a)


# ---------------------------------------------------------------------- weapons: grip at (0,0), pointing along +x
def sword(c, L=22, w=5, blade="steel", hilt="gold", grip="brown", fancy=0):
    c.st([(-5, 0), (3, 0)], 2.4, 2.4, grip, ol=1, sh=0)
    if fancy >= 2:
        m = c.pg([(3, -w * .5), (L * .55, -w * .75), (L * .8, -w * .55), (L + 3, 0), (L * .8, w * .55), (L * .55, w * .75), (3, w * .5)], blade, sh=0)
    else:
        m = c.pg([(3, -w / 2), (L - 3, -w / 2), (L + 2, 0), (L - 3, w / 2), (3, w / 2)], blade, sh=0)
    c.dpg(m, [(2, 0.2), (L + 4, 0.2), (L, w), (2, w)], ramp(blade)[0])
    c.dst(m, [(4, -w * .32), (L - 3, -w * .32)], 1, 1, ramp(blade)[2])
    c.pg([(2, -w * .5 - 2.6), (4.4, -w * .5 - 2.6), (4.4, w * .5 + 2.6), (2, w * .5 + 2.6)], hilt, ol=1, sh=1)
    if fancy:
        c.el(3, 0, 2.2, 2.2, "sky" if fancy < 3 else "magma", ol=1, sh=0)
    return m


def dagger(c, L=13, w=4.4, blade="steel", hilt="gold", grip="brown"):
    c.st([(-4, 0), (2, 0)], 2.4, 2.4, grip, ol=1, sh=0)
    m = c.sp([(2, -w / 2, 1), (L * .6, -w * .62), (L + 2, w * .15, 1), (L * .6, w * .5), (2, w / 2, 1)], blade, sh=0)
    c.dpg(m, [(2, .3), (L + 4, .3), (L, w), (2, w)], ramp(blade)[0])
    c.pg([(1, -w * .5 - 1.4), (3, -w * .5 - 1.4), (3, w * .5 + 1.4), (1, w * .5 + 1.4)], hilt, ol=1, sh=0)
    return m


def axe(c, L=20, head="steel", haft="wood", size=1.0, double=False, glow=None):
    c.st([(-8, 0), (L, 0)], 2.8, 2.8, haft, sh=1)
    s = size
    def bit(f):
        m = c.sp([(L - 5 * s, f * 1.0, 1), (L - 6 * s, f * 5 * s), (L - 9 * s, f * 10.5 * s, 1), (L, f * 12.5 * s), (L + 8 * s, f * 9 * s, 1), (L + 4 * s, f * 5 * s), (L + 3 * s, f * 1.0, 1)], head, sh=0)
        c.dsp(m, [(L - 9 * s, f * 11 * s, 1), (L, f * 13 * s), (L + 8 * s, f * 9.4 * s, 1), (L, f * 9.4 * s)], ramp(glow or head)[2])
        c.dst(m, [(L - 4 * s, f * 3 * s), (L + 2 * s, f * 3 * s)], 1.6, 1.6, ramp(head)[0])
        return m
    bit(1 if not double else 1)
    if double:
        bit(-1)
    c.el(L - 1, 0, 2.6 * s, 2.6 * s, "gold" if size > 1 else "iron", ol=1, sh=1)


def spear(c, L=26, back=12, head="steel", haft="wood", hs=1.0, tassel=None):
    c.st([(-back, 0), (L, 0)], 2.6, 2.6, haft, sh=1)
    if tassel:
        c.sp([(L - 4, 0), (L - 6, 5), (L - 9, 8, 1), (L - 9, 3), (L - 10, 0)], tassel, ol=1, sh=1)
    m = c.pg([(L - 2, -3.2 * hs), (L + 4 * hs, -3.8 * hs), (L + 13 * hs, 0), (L + 4 * hs, 3.8 * hs), (L - 2, 3.2 * hs)], head, sh=0)
    c.dpg(m, [(L - 3, .3), (L + 15 * hs, .3), (L, 6 * hs)], ramp(head)[0])


def bow(c, H=15, pull=0.0, wood="wood", w=3.0, tip=None, string="#f1d198", arrow="cream", showarrow=True, curve=6, orn=None):
    """Bow held at the grip: limbs along y, shoots along +x."""
    flex = pull * 3
    pts = [(-3 - flex, -H + pull), (curve * .7, -H * .55), (curve * .2 + 1, 0), (curve * .7, H * .55), (-3 - flex, H - pull)]
    px = -3 - flex - pull * 7
    sm = c.raster(c.stroke_poly([(pts[0][0], pts[0][1]), (px, 0), (pts[-1][0], pts[-1][1])], 1.1, 1.1, smooth=False))
    c.put(sm, string)
    if showarrow:
        c.st([(px, 0), (curve + 8, 0)], 1.8, 1.8, "wood", ol=1, sh=0)
        c.pg([(curve + 7, -3), (curve + 13, 0), (curve + 7, 3)], arrow, ol=1, sh=0)
    c.st(pts, w * .75, w * .75, wood, sh=1)
    c.st([(curve * .3 + 1, -3), (curve * .2 + 1, 0), (curve * .3 + 1, 3)], w + 1, w + 1, tip or "red", ol=1, sh=0)
    if orn:
        for s in (-1, 1):
            c.sp([(curve * .5, s * H * .55), (curve + 3, s * H * .75), (curve + 1, s * H * 1.05, 1), (0, s * H * .85)], orn, ol=1, sh=1)


def staff(c, L=30, up=14, wood="wood", w=2.8):
    """Vertical staff: angle 90 = upright. Grip at origin."""
    c.st([(-L + up, 0), (up, 0)], w, w, wood, sh=1)


def cape(c, x, y, w, h, col, sway=0.0, tatter=False, trim=None):
    """Cape hanging from (x, y) towards the back (left)."""
    s = sway * 3.2
    pts = [(x + w * .32, y), (x - w * .25, y - 1), (x - w * .62 - s * .5, y + h * .5), (x - w * .78 - s, y + h, 1)]
    if tatter:
        pts += [(x - w * .5 - s, y + h - 4, 1), (x - w * .3 - s * .8, y + h + 1, 1), (x - w * .1 - s * .5, y + h - 3, 1)]
    pts += [(x + w * .25 - s * .3, y + h, 1)]
    m = c.sp(pts, col, sh=2)
    if trim:
        c.dst(m, [(x - w * .8 - s, y + h - 1), (x + w * .3, y + h - 1)], 3, 3, trim)
    c.dst(m, [(x - w * .15, y + 4), (x - w * .4 - s * .6, y + h * .85)], 1.6, 1, ramp(col)[0])
    return m
