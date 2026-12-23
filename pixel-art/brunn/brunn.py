"""Brunn the Axe, Raider form. One poseable drawing; every frame is redrawn from a Pose."""
from dataclasses import dataclass, replace
from math import cos, sin, radians
import numpy as np
from ink import Pen, INK, ik

# Ramps are shadow, mid, light. Shadows lean plum, lights lean yellow.
STEEL = '#505579', '#8498ba', '#c8e0ea'
IRON = '#2f2d4d', '#505579', '#8498ba'
WHITE = '#fff9e7'
HAIR = '#a32a2c', '#ee5f24', '#ffa136'
WINE = '#651c38'
SKIN = '#c75743', '#f79a62', '#ffd094'
HIDE = '#4a2338', '#8a4038', '#c0703f'
GOLD = '#b0522a', '#ffb636', '#ffeb86'
TEAL = '#17475a', '#1c8280', '#46c39a'
BONE = '#b98a78', '#f0d5a8', '#fff9e7'
W, H, OX, OY = 320, 204, 144, 184


@dataclass
class Pose:
    x: float = 0            # hips
    y: float = -28
    lean: float = 8
    sx: float = 1           # torso squash
    sy: float = 1
    hx: float = 0           # head offset and tilt
    hy: float = 0
    tilt: float = 0
    near: tuple = (-33, -37)    # axe hand
    far: tuple = (46, -45)      # free hand
    two: float = 0              # >0 puts the free hand on the haft at this distance
    axe: float = -38
    nf: tuple = (-25, 0, 0)     # near foot x, y, rotation
    ff: tuple = (18, -4, 0)
    beard: float = 0            # secondary motion, pixels of drag
    lift: float = 0             # beard and kilt thrown upward
    kilt: float = 0
    fist: float = -25
    face: str = 'grin'
    fx: tuple = ()
    over: bool = False          # head in front of the arms, for two-handed swings
    pop: float = 0              # helmet hops off the brow on impact


def boot(p, foot, far):
    x, y, r = foot
    c = (WINE, HIDE[0], HIDE[1]) if far else HIDE
    with p.at(x, y, r):
        m = p.blob([(-10, 0, 1), (-11, -6), (-9, -15), (6, -15), (8, -10), (16, -9), (20, -4), (20, 0, 1)], c, sh=3)
        p.on(c[2], [(8, -9), (14, -9), (17, -6), (10, -5)])
        p.on(WINE if far else '#2f1a30', [(-13, -2, 1), (22, -2, 1), (22, 2, 1), (-13, 2, 1)], m)
        f = (HIDE[1], BONE[0], BONE[1]) if far else BONE
        p.blob([(-12, -13, 1), (-13, -21), (0, -22), (10, -20), (11, -14, 1), (6, -15), (4, -11, 1), (-1, -14), (-5, -10, 1), (-8, -14)], f, sh=3)


def leg(p, hip, foot, far):
    a = radians(foot[2])
    ankle = foot[0] + 17 * sin(a) - 1, foot[1] - 17 * cos(a)
    k = ik(hip, ankle, 9, 9, -1)
    c = (INK, IRON[0], IRON[1]) if far else IRON
    p.limb(k, 9, ankle, 7, c, sh=3)
    p.limb(hip, 10, k, 9, c, sh=3)
    boot(p, foot, far)


def fist(p, pos, ang, far=False):
    """Back of the hand plus four fat fingers curling over the grip."""
    with p.at(*pos, ang):
        tips = [(4, -7.5, 5.5, 3), (6, -2.6, 6, 3), (6, 2.4, 6, 3), (4, 7, 5, 2.8)]
        for f in tips:
            p.oval(*f, SKIN)
        m = p.blob([(-10, -5), (-4, -10), (3, -10), (4, 0), (3, 10), (-4, 10), (-10, 5)], SKIN, sh=3)
        p.on(SKIN[2], [(-9, -5), (-4, -9), (2, -9), (1, -4), (-5, -1), (-9, 1)], m)
        for i, f in enumerate(tips):
            p.oval(*f, (SKIN[0], SKIN[2] if i < 2 else SKIN[1], SKIN[2]), sh=2, edge=SKIN[0])


def arm(p, sh, hand, bend, far):
    e = ik(sh, hand, 15, 16, bend)
    s = (WINE, SKIN[0], SKIN[1]) if far else SKIN
    p.limb(sh, 8.5, e, 8, s, sh=4, hi=0 if far else 2)
    w = e[0] + (hand[0] - e[0]) * .72, e[1] + (hand[1] - e[1]) * .72
    c = (WINE, HIDE[0], HIDE[1]) if far else HIDE
    p.limb(e, 8, w, 10, c, sh=4, hi=2)
    # Gold cuff across the wide end of the bracer
    dx, dy = hand[0] - e[0], hand[1] - e[1]
    L = max(1, (dx * dx + dy * dy)**.5)
    ux, uy = dx / L, dy / L
    m = p.last
    q = [(w[0] + ux * a - uy * b, w[1] + uy * a + ux * b) for a, b in ((-1, -14), (4, -14), (4, 14), (-1, 14))]
    p.on(GOLD[1], [(*v, 1) for v in q], m)
    p.on(GOLD[0], [(*v, 1) for v in [(w[0] + ux * a - uy * b, w[1] + uy * a + ux * b) for a, b in ((-2, -14), (-1, -14), (-1, 14), (-2, 14))]], m)


def axe(p, pos, ang):
    with p.at(*pos, ang):
        # haft
        m = p.poly([(-3, 20), (-3, -58), (3, -58), (3, 20)], HIDE, sh=2)
        p.oval(0, 21, 4.5, 4.5, GOLD, sh=3)
        for y in (-19, 10):
            p.poly([(-3.6, y), (3.6, y - 1), (3.6, y + 3), (-3.6, y + 4)], GOLD, sh=2)
        with p.at(0, -46):
            # back bit, short and hooked
            m = p.blob([(-3, -9, 1), (-12, -10), (-21, -17, 1), (-25, -7), (-25, 5), (-19, 15, 1), (-12, 8), (-3, 8, 1)], STEEL, sh=4)
            p.on(STEEL[2], [(-20, -19, 1), (-17, -11), (-20, 0), (-17, 10), (-19, 18, 1), (-30, 10, 1), (-30, -12, 1)], m)
            # great bit
            m = p.blob([(3, -10, 1), (13, -13), (23, -27, 1), (33, -15), (35, 1), (32, 16), (20, 29, 1), (13, 13), (3, 9, 1)], STEEL, sh=5)
            p.on(STEEL[2], [(22, -30, 1), (24, -16), (27, 1), (24, 16), (18, 30, 1), (40, 26, 1), (42, -24, 1)], m)
            p.on(WHITE, [(22, -30, 1), (29, -16), (31, 1), (28, 16), (20, 32, 1), (42, 26, 1), (42, -24, 1)], m)
            p.stroke(STEEL[0], [(8, -9), (17, -13)], 1.6, m)
            p.stroke(STEEL[0], [(8, 6), (16, 11)], 1.6, m)
            # socket
            p.blob([(-7, -13), (0, -16), (7, -13), (8, 0), (7, 12), (0, 14), (-7, 12), (-8, 0)], GOLD, sh=4, hi=2)
            p.oval(0, -1, 4, 5, ('#a32a2c', '#ee3f3c', '#ffa136'), sh=2)
            p.dot(WHITE, -2, -4, 2, 2)


def torso(p, q):
    s = q.kilt
    u = -q.lift * .5
    # kilt, three heavy flaps
    for a, b, c in ((-16, -5, TEAL), (6, 17, TEAL), (-7, 9, TEAL)):
        d = 1 if c is TEAL and a == -7 else 0
        m = p.blob([(a, -5, 1), (b, -5, 1), (b + 3 - s, 9 + d * 3 + u, 1), ((a + b) / 2 - s, 12 + d * 3 + u), (a - 3 - s, 9 + d * 3 + u, 1)], c, sh=3)
        p.stroke(GOLD[1], [(a - 5 - s, 7.5 + d * 3 + u), ((a + b) / 2 - s, 10.5 + d * 3 + u), (b + 5 - s, 7.5 + d * 3 + u)], 2, m)
    m = p.blob([(-17, 0), (-21, -14), (-22, -29), (-12, -37), (6, -38), (20, -33), (22, -18), (18, 0), (0, 3)], TEAL, sh=5)
    p.on(TEAL[0], [(-24, -40, 1), (26, -40, 1), (26, 0, 1), (12, -4), (4, -14), (-10, -17), (-24, -17, 1)], m)
    p.on(TEAL[2], [(-19, -15), (-10, -14), (-9, -9), (-18, -8)], m)
    # belt
    m = p.blob([(-20, -6, 1), (0, -3), (20, -6, 1), (19, 2, 1), (0, 5), (-18, 2, 1)], HIDE, sh=3)
    p.on(HIDE[2], [(-20, -6, 1), (-4, -3, 1), (-4, -1, 1), (-20, -3, 1)], m)
    p.oval(3, 0, 7, 6.5, GOLD, sh=3, hi=2)
    p.oval(3, 0, 3, 2.6, HIDE[0], edge=None)


def mantle(p):
    m = p.blob([(-26, -25, 1), (-26, -36), (-12, -44), (8, -44), (24, -37), (28, -20, 1), (21, -23), (17, -13, 1), (10, -20),
                (3, -11, 1), (-3, -19), (-10, -11, 1), (-14, -20), (-21, -13, 1), (-23, -22)], BONE, sh=4)
    p.on(BONE[2], [(-24, -35), (-12, -42), (-6, -38), (-16, -32), (-23, -30)], m)


def pauldron(p, pos, rot):
    with p.at(*pos, rot):
        m = p.blob([(-14, 5, 1), (-14, -5), (-6, -13), (5, -12), (12, -4), (13, 6, 1), (0, 9)], STEEL, sh=4)
        p.on(STEEL[2], [(-12, -4), (-5, -11), (3, -10), (-2, -5), (-9, 1)], m)
        p.on(WHITE, [(-9, -5), (-4, -9), (0, -9), (-6, -3)], m)
        m = p.blob([(-15, 3, 1), (0, 6), (14, 3, 1), (14, 8, 1), (0, 12), (-15, 8, 1)], GOLD, sh=2)
        p.on(GOLD[2], [(-15, 3, 1), (-2, 6, 1), (-2, 8, 1), (-15, 6, 1)], m)


def horn(p, x, y, k, broken=False):
    with p.at(x, y, 0, k, 1):
        if broken:
            m = p.blob([(-2, 5, 1), (-3, -6, 1), (7, -7), (13, -13), (15, -17, 1), (18, -15, 1), (20, -19, 1), (23, -15, 1), (20, -4), (11, 4)], BONE, sh=3)
        else:
            m = p.blob([(-2, 6, 1), (-3, -7, 1), (8, -8), (15, -15), (14, -29, 1), (24, -20), (24, -6), (13, 5)], BONE, sh=4)
        p.on(HIDE[1], [(-5, -10, 1), (1, -10, 1), (3, 0), (1, 8, 1), (-5, 8, 1)], m)
        p.stroke(BONE[0], [(9, -9), (13, 5)], 1.4, m)


def head(p, q):
    b, up = q.beard, q.lift
    horn(p, 13, -15 - q.pop, 1, broken=True)
    # sideburn and back of the hair
    p.blob([(-15, -12), (-18, 2), (-15, 12), (-6, 14), (0, 0), (-4, -10)], HAIR, sh=3)
    # face
    m = p.blob([(-9, -13), (14, -13), (17, -5), (16, 6), (10, 12), (-4, 12), (-10, 4)], SKIN, sh=2)
    p.on(SKIN[0], [(-12, -16, 1), (20, -16, 1), (20, -9, 1), (-12, -9, 1)], m)
    # beard: jutting wedge with two ringed braids
    for x, y, d in ((12, 21, 1.2), (-1, 24, 1.0)):
        bx, by = x - b * d, y - up
        p.blob([(bx - 4, by + 2), (bx + 4, by + 2), (bx + 4 - b * .5, by + 8), (bx - b, by + 13 - up * .6, 1), (bx - 4 - b * .5, by + 8)], HAIR, sh=2)
        p.oval(bx, by + 2, 4.6, 2.6, GOLD, sh=1)
    m = p.blob([(-15, -4, 1), (-15, 8), (-11 - b * .4, 18 - up * .5), (-6 - b * .8, 22 - up, 1), (-1 - b * .8, 25 - up), (5 - b * .8, 22 - up, 1),
                (12 - b, 23 - up), (17 - b * .6, 16 - up * .5), (19, 7), (15, 3), (4, 7), (-6, 4), (-9, -4, 1)], HAIR, sh=4)
    p.on(HAIR[2], [(-13, 2), (-9, 4), (-3, 9), (-7 - b * .4, 14 - up * .4), (-12, 9)], m)
    p.stroke(HAIR[0], [(-4, 14), (-3 - b * .7, 22 - up)], 1.5, m)
    p.stroke(HAIR[0], [(9, 16), (8 - b * .7, 22 - up)], 1.5, m)
    mouth(p, q)
    # moustache
    for pts in ([(8, 3), (13, 3), (19, 6), (23, 3, 1), (22, 10), (15, 11), (9, 8)],
                [(8, 3), (2, 2), (-5, 6), (-12, 4, 1), (-9, 11), (-1, 12), (7, 8)]):
        m = p.blob(pts, HAIR, sh=2)
        cx = pts[2][0]
        p.on(HAIR[2], [(cx - 4, 5), (cx, 4), (cx + 3, 6), (cx, 8)], m)
    eyes(p, q)
    m = p.oval(10, 3, 5, 4.2, ('#c75743', '#ee7a56', '#ffd094'), sh=2)
    p.dot(SKIN[2], 8, 0, 3, 2)
    # helmet
    p.m = p.m @ np.array([[1, 0, 0], [0, 1, -4 - q.pop], [0, 0, 1]], float)
    m = p.blob([(-17, -6, 1), (-16, -17), (-6, -25), (5, -25), (15, -18), (18, -7, 1), (0, -10)], STEEL, sh=5)
    p.on(STEEL[2], [(-14, -15), (-6, -23), (1, -23), (-3, -16), (-10, -11)], m)
    p.on(WHITE, [(-11, -16), (-5, -21), (-2, -21), (-8, -13)], m)
    m = p.blob([(1, -27, 1), (7, -27, 1), (13, -18), (13, -8, 1), (7, -8, 1), (7, -18)], GOLD, sh=2)
    p.on(GOLD[2], [(1, -27, 1), (4, -27, 1), (9, -17), (9, -8, 1), (7, -8, 1), (7, -17)], m)
    m = p.blob([(-19, -9, 1), (0, -14), (20, -10, 1), (19, -4, 1), (0, -8), (-18, -3, 1)], GOLD, sh=2)
    p.on(GOLD[2], [(-19, -9, 1), (-4, -13, 1), (-4, -11, 1), (-19, -6, 1)], m)
    horn(p, -13, -11, -1)


def eyes(p, q):
    if q.face in ('blink', 'ouch'):
        for x in (0, 11):
            if q.face == 'ouch':
                k = 1 if x == 0 else -1
                p.stroke(INK, [(x + 2 - 3 * k, -6), (x + 2 + 2 * k, -3), (x + 2 - 3 * k, 0)], 1.8, False)
            else:
                p.stroke(INK, [(x - 1, -2), (x + 5, -2)], 2, False)
    else:
        big = 1 if q.face == 'roar' else 0
        for x, w in ((-2, 7), (13, 4)):
            p.dot(WHITE, x, -5 - big, w, 6 + big)
            p.dot(INK, x + w - 3, -4 - big, 3 if w > 4 else 2, 4 + big)
    # brows: one angry slab each, the near one cocked
    p.poly([(-6, -11), (6, -7), (7, -3), (-6, -7)], HAIR[1], edge=INK)
    p.poly([(12, -7), (18, -10), (18, -6), (12, -3)], HAIR[1], edge=INK)


def mouth(p, q):
    if q.face in ('grin', 'blink'):
        m = p.blob([(1, 9, 1), (16, 9, 1), (14, 15), (8, 17), (3, 14)], WINE)
        p.on(WHITE, [(0, 8, 1), (17, 8, 1), (16, 13, 1), (2, 13, 1)], m)
    elif q.face == 'grit':
        m = p.blob([(0, 9, 1), (17, 9, 1), (16, 16), (1, 16)], WHITE)
        p.stroke(WINE, [(-1, 13), (18, 13)], 1.2, m)
        for x in (5, 9, 13):
            p.stroke(WINE, [(x, 8), (x, 18)], 1.2, m)
    else:
        m = p.blob([(0, 8, 1), (17, 8, 1), (17, 17), (9, 22), (1, 17)], WINE)
        p.on(WHITE, [(0, 6, 1), (18, 6, 1), (16, 13, 1), (2, 13, 1)], m)
        p.on('#ee3f3c', [(3, 20), (9, 16), (16, 20), (9, 25)], m)


def crescent(p, x, y, R, w, a0, a1):
    """Swing smear: three flat tones, fat at the leading edge and gone at the tail."""
    def arc(outer, inner, start):
        n = 24
        ang = [radians(start + (a1 - start) * i / n) for i in range(n + 1)]
        o = [(x + outer * sin(t), y - outer * cos(t)) for t in ang]
        i = [(x + (outer - inner * (k / n)**.8) * sin(t), y - (outer - inner * (k / n)**.8) * cos(t)) for k, t in enumerate(ang)]
        return o + i[::-1]
    p.poly(arc(R, w, a0), STEEL[1], edge=None)
    p.poly(arc(R, w * .68, a0 + (a1 - a0) * .15), STEEL[2], edge=None)
    p.poly(arc(R, w * .34, a0 + (a1 - a0) * .3), WHITE, edge=None)


def star(p, x, y, r, n=9, rot=0, squash=.8):
    for k, c in ((1, HAIR[1]), (.74, GOLD[1]), (.48, WHITE)):
        q = []
        for i in range(n * 2):
            a = radians(rot + i * 180 / n)
            d = r * k * ((1 if i % 4 == 0 else .78) if i % 2 == 0 else .5)
            q.append((x + d * sin(a), min(3, y - d * cos(a) * squash)))
        p.poly(q, c, edge=INK if k == 1 else None)


def puff(p, x, y, r):
    p.oval(x, y, r, r * .85, BONE, sh=max(1, round(r / 3)), hi=1 if r > 4 else 0)


def rock(p, x, y, r, rot):
    with p.at(x, y, rot):
        p.poly([(-r, r * .5), (-r * .5, -r * .8), (r * .6, -r), (r, r * .3), (r * .1, r)], HIDE, sh=max(1, round(r / 3)))


FX = {'smear': crescent, 'star': star, 'puff': puff, 'rock': rock}


def draw(q):
    back, p, front = (Pen(W, H, OX, OY) for _ in range(3))
    for name, *v in q.fx:
        FX[name](back if name == 'smear' else front, *v)
    body(p, q)
    for layer in (p, front):
        m = layer.px[..., 3] > 0
        back.px[m] = layer.px[m]
        back.keep = back.keep & ~m | layer.keep
    back.tidy(4)
    return back.image()


def body(p, q):
    a = radians(q.axe)
    far = q.far
    if q.two:
        far = q.near[0] + sin(a) * q.two, q.near[1] - cos(a) * q.two
    with p.at(q.x, q.y, q.lean, q.sx, q.sy):
        nh, fh = p.world(-9, 0), p.world(9, 0)
        ns, fs = p.world(-19, -30), p.world(20, -30)
        hd = p.world(9, -45)
    if not q.two:
        arm(p, fs, far, -1, True)
        fist(p, far, q.fist, True)
    leg(p, fh, q.ff, True)
    leg(p, nh, q.nf, False)
    with p.at(q.x, q.y, q.lean, q.sx, q.sy):
        torso(p, q)
        mantle(p)
    def face():
        with p.at(hd[0] + q.hx, hd[1] + q.hy, q.tilt):
            head(p, q)
    if not q.over:
        face()
    if q.two:
        arm(p, fs, far, -1, True)
    arm(p, ns, q.near, 1, False)
    axe(p, q.near, q.axe)
    p.px[OY + 3:] = 0           # a buried blade stops at the ground
    if q.two:
        fist(p, far, q.axe + 90 if q.axe < 40 else q.axe - 90, True)
    if q.over:
        fist(p, q.near, q.axe + (90 if q.axe < 0 else -90))
        pauldron(p, (ns[0], ns[1] - 1), q.lean - 14)
        face()
    else:
        pauldron(p, (ns[0], ns[1] - 1), q.lean - 14)
        fist(p, q.near, q.axe + (90 if q.axe < 0 else -90))
    p.tidy()
    p.rim()
