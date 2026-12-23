"""Posable chibi skeleton for the JRPG16 style. The design parts come from ../../JRPG16_v01/src (unchanged).

A pose is a set of joints, so idle / attack frames only have to move numbers:
  pelvis, lean (torso, + = towards the enemy), hips / shoulders tilt, head offset + tilt, feet, hands, elbow bend.
The character faces right: far side = left arm + leading leg (shield side), near side = right arm + rear leg (weapon side).
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "..", "JRPG16_v01", "src"))
from body import *


def rot(v, a):
    r = math.radians(a); return (v[0] * math.cos(r) + v[1] * math.sin(r), -v[0] * math.sin(r) + v[1] * math.cos(r))


def add(a, b): return (a[0] + b[0], a[1] + b[1])


def ik(a, b, l1, l2, side):
    """Middle joint of a two bone limb from a to b; side picks the bend direction."""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(.01, min(math.hypot(dx, dy), l1 + l2 - .05)); q = math.hypot(dx, dy) or 1
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - k * k)) * side
    return (a[0] + dx / q * k - dy / q * h, a[1] + dy / q * k + dx / q * h)


class Rig:
    def __init__(s, pelvis=(-2, -16), lean=10, hips=4, shoulders=-8, head=(4, -13), tilt=-4, front=(13, -2), rear=(-13, 1),
                 near=(-15, -22), far=(18, -24), near_bend=1, far_bend=-1, torso=13, thigh=9.4, shin=9.4, upper=8.4, fore=8.4):
        s.P = pelvis; s.lean = lean; s.tilt = tilt
        s.C = add(pelvis, rot((0, -torso), -lean))                                    # middle of the shoulder line
        s.hipN, s.hipF = add(pelvis, rot((-4.4, 1), hips)), add(pelvis, rot((4.4, 0), hips))
        s.shN, s.shF = add(s.C, rot((-7.6, 1.4), shoulders)), add(s.C, rot((7.2, .4), shoulders))
        s.H = add(s.C, head); s.front, s.rear, s.near, s.far = front, rear, near, far
        s.kF = ik(s.hipF, add(front, (-1, -4)), thigh, shin, -1); s.kN = ik(s.hipN, add(rear, (0, -4)), thigh, shin, -1 if rear[0] > pelvis[0] else 1)
        s.eN = ik(s.shN, near, upper, fore, near_bend); s.eF = ik(s.shF, far, upper, fore, far_bend)

    # ---------------------------------------------------------------- limbs
    def leg(s, c, which, pants, boot, greave=None, knee=None, cuff=None, w=7.4):
        far = which == "front"; b = -.14 if far else .02
        hip, k, f = (s.hipF, s.kF, s.front) if far else (s.hipN, s.kN, s.rear)
        an = (f[0] - (1 if far else 0), f[1] - 4)
        c.st([hip, k], w + 1, w - .6, pants, bias=b)
        # shin / boot shaft along the lower leg, widest at the calf
        q = math.hypot(an[0] - k[0], an[1] - k[1]) or 1; n = (-(an[1] - k[1]) / q, (an[0] - k[0]) / q); m = ((k[0] + an[0]) / 2, (k[1] + an[1]) / 2)
        L = lambda p, r: (p[0] + n[0] * r, p[1] + n[1] * r)
        c.st([k, an], w - 1.2, w - 1.6, pants, bias=b)
        top = (k[0] + (an[0] - k[0]) * .22, k[1] + (an[1] - k[1]) * .22)
        # foot: leading foot in profile, rear foot turned out to the viewer
        x, y = f
        if far: c.sp([(x - 4.6, y - 4.6), (x + 1.6, y - 5.4), (x + 7.4, y - 2.8), (x + 8.2, y, 1), (x - 5, y, 1)], greave or boot, bias=b)
        else: c.sp([(x - 3.4, y - 5.4), (x + 3, y - 5.4), (x + 4.6, y - 2), (x + 3.6, y + .8), (x - 2, y + 1.6), (x - 7, y + .8), (x - 7.4, y - 1.8)], greave or boot, bias=b)
        c.sp([(*L(top, 3.9), 1), L(m, 4.1), (*L(an, 3.4), 1), (*L(an, -3.4), 1), L(m, -3.9), (*L(top, -3.9), 1)], greave or boot, bias=b)
        if far: c.on(None, [[(x - 4.8, y - 1.1), (x + 8, y - 1.1), (x + 8, y), (x - 4.8, y)]], tones(boot)[1])
        else: c.on(None, c.stroke_poly([(x - 6.6, y + .4), (x - 2, y + 1), (x + 3.6, y + .4)], 1.1, 1.1), tones(boot)[1])
        if cuff: c.st([L(top, 4), L(top, -4)], 3, 3, cuff, bias=b)
        if knee: c.el(k[0] + .6, k[1] + .6, 3.9, 3.7, knee, bias=b)

    def arm(s, c, which, sleeve, cuff=None, glove="skin", w=6, r=3.6, hand=True):
        far = which == "far"; b = -.12 if far else .02; a, e, h = (s.shF, s.eF, s.far) if far else (s.shN, s.eN, s.near)
        c.st([a, e], w + .4, w - .2, sleeve, bias=b); c.st([e, h], w - .2, w - .8, cuff or sleeve, bias=b)
        if hand: c.el(h[0], h[1], r, r, glove, bias=b)

    # ---------------------------------------------------------------- torso: a spline through the four corners, so it bends with the pose
    def torso(s, c, col, chest=1.0, r=8, waist=5.6):
        u = rot((0, -1), -s.lean); mid = add(s.P, (u[0] * 5.6, u[1] * 5.6)); n = rot((1, 0), -s.lean)
        p = lambda j, dx, dy: (j[0] + dx, j[1] + dy)
        return c.sp([p(s.shN, -.6 * chest, 1.4), p(s.shN, 3, -2.4), p(s.shF, -3, -2.4), p(s.shF, .8 * chest, 1.4),
                     (mid[0] + n[0] * waist * 1.12, mid[1] + n[1] * waist * 1.12), p(s.hipF, 2.4, -1), p(s.P, 0, 2.4), p(s.hipN, -2.2, -1),
                     (mid[0] - n[0] * waist, mid[1] - n[1] * waist)], col, r=r, grad=.2)

    def belt(s, c, col, buckle="gold", w=3.4, up=1.6):
        a, b = add(s.hipN, (-2.2, -up)), add(s.hipF, (2.6, -up)); m = ((a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2 + 1)
        c.st([a, m, b], w, w, col); c.pg([(m[0] - 1.6, m[1] - 2.4), (m[0] + 2.8, m[1] - 2.4), (m[0] + 2.8, m[1] + 2.2), (m[0] - 1.6, m[1] + 2.2)], buckle)

    def tabard(s, c, col, L=13, sway=-2, trim=None):
        """Front cloth hanging from the belt between the legs, swinging against the lunge."""
        x, y = s.P[0] + 1.6, s.P[1]
        m = c.sp([(x - 3.6, y, 1), (x + 3.8, y, 1), (x + 4 + sway * .5, y + L * .5), (x + 3 + sway, y + L - 2, 1), (x - .2 + sway, y + L + 1, 1), (x - 4 + sway, y + L - 2.4, 1), (x - 4 + sway * .4, y + L * .5)], col, grad=.3)
        if trim: c.on(m, c.stroke_poly([(x - 5 + sway, y + L - 3), (x - .2 + sway, y + L), (x + 4 + sway, y + L - 2.6)], 1.8, 1.8), tones(trim)[3])

    def tassets(s, c, col, trim=None, h=9):
        for j, k, sgn, b in ((s.hipF, s.kF, 1, -.1), (s.hipN, s.kN, -1, .04)):
            dx, dy = k[0] - j[0], k[1] - j[1]; q = math.hypot(dx, dy) or 1; x, y = j[0], j[1] - 1
            e = (x + dx / q * h, y + dy / q * h); n = (-dy / q, dx / q)
            m = c.sp([(x + n[0] * 4, y + n[1] * 4, 1), (x - n[0] * 4.4, y - n[1] * 4.4, 1), (e[0] - n[0] * 5.4, e[1] - n[1] * 5.4), (e[0] + dx / q * 2, e[1] + dy / q * 2), (e[0] + n[0] * 5, e[1] + n[1] * 5)], col, bias=b, grad=.25)
            if trim: c.on(m, c.stroke_poly([(e[0] - n[0] * 5.4, e[1] - n[1] * 5.4), (e[0] + dx / q * 1.6, e[1] + dy / q * 1.6), (e[0] + n[0] * 5, e[1] + n[1] * 5)], 1.6, 1.6), tones(trim)[3])

    # ---------------------------------------------------------------- frames
    def headframe(s, c):
        """Inside this frame the v01 head coordinates (face centre at 5, -43) are valid."""
        return _Frame(c, s.H, s.tilt, (-5, 43))

    def face(s, c, **k):
        """Face features keep whole pixel blocks: both eyes are moved with the tilt, never sheared."""
        with c.at(s.H[0], s.H[1], 0): face(c, x=0, y=0, **k)


class _Frame:
    def __init__(s, c, o, a, back): s.c, s.o, s.a, s.b = c, o, a, back

    def __enter__(s):
        s.x = s.c.at(s.o[0], s.o[1], s.a, snap=False); s.x.__enter__(); s.y = s.c.at(s.b[0], s.b[1], snap=False); s.y.__enter__()

    def __exit__(s, *e): s.y.__exit__(*e); s.x.__exit__(*e)


def flow(c, col, root, w0, tips, lining=None, folds=2):
    """Cape blown back from the shoulders. root = shoulder pair, tips = hem points from top to bottom."""
    (ax, ay), (bx, by) = root
    top, bot = tips[0], tips[-1]
    pts = [(bx, by), (ax, ay - 1), ((ax + top[0]) / 2 - 1, (ay + top[1]) / 2 - w0), (*top, 1)] + [(*t, 1) for t in tips[1:-1]] + [(*bot, 1), ((bx + bot[0]) / 2 + w0 * .5, (by + bot[1]) / 2 + w0 * .7)]
    m = c.sp(pts, col, grad=.32)
    for i in range(folds):
        u = (i + 1) / (folds + 1); e = (top[0] + (bot[0] - top[0]) * u, top[1] + (bot[1] - top[1]) * u)
        c.tone(m, c.stroke_poly([(ax + 2 + i * 2, ay + 4), ((ax + e[0]) / 2 + 1, (ay + e[1]) / 2 + 2), e], 1, 2), col, 1)
    if lining: c.on(m, c.stroke_poly(tips, 2.8, 2.8, smooth=False), tones(lining)[3])
    return m
