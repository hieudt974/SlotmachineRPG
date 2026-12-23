"""Key poses. Each entry is (Pose, milliseconds)."""
from dataclasses import replace
from math import sin, cos, pi
from brunn import Pose

READY = Pose()


def P(**k):
    return replace(READY, **k)


def idle():
    # Breath drops through the hips first. Head, beard and axe arrive a frame later.
    dip = [0, 1, 2, 2, 1, 0]
    out = []
    for i in range(6):
        a, b, c = dip[i], dip[i - 1], dip[i - 2]
        out.append((P(y=-28 + a, sx=1 + .015 * a, sy=1 - .02 * a, hy=(b - a) * .8, tilt=(b - 1) * 1.5,
                      near=(-33 - b * .5, -37 + b), axe=-38 - c * 1.5, far=(46 + (1 - b), -45 - 2 + b * 2),
                      fist=-25 + b * 4, beard=(b - c) * 1.5, lift=(c - a) * .7, kilt=b - c,
                      face='blink' if i == 4 else 'grin'), 140))
    return out


def walk():
    out = []
    for i in range(6):
        t = 2 * pi * i / 6
        def foot(cx, cy, f):
            up = max(0, -sin(f))
            r = 26 * up if cos(f) < .2 else -16 * up
            return cx + 20 * cos(f) + 5 * up, cy - 6 * up, r
        bob = -2.5 * cos(2 * t - .9)
        lag = -2.5 * cos(2 * t - 1.9)
        out.append((P(x=0, y=-28 - bob, lean=11, sy=1 + bob * .012, sx=1 - bob * .01,
                      nf=foot(-11, 0, t), ff=foot(7, -4, t + pi), hy=(bob - lag) * .5, tilt=lag * 1.2,
                      near=(-31 - 3 * cos(t), -39 - bob), axe=-40 + lag * 2.4, far=(42 + 6 * cos(t), -43 - 3 * sin(t)),
                      beard=2 + lag * .5, lift=-lag * .7, kilt=2 * cos(t)), 90))
    return out


def attack():
    return [
        # anticipation: sink away from the target
        (P(x=-4, y=-25, lean=0, sx=1.06, sy=.94, near=(-40, -33), axe=-60, far=(44, -52), beard=-2, hy=1, nf=(-27, 0, 0)), 80),
        (P(x=-11, y=-21, lean=-12, sx=1.15, sy=.85, near=(-50, -30), axe=-94, far=(34, -60), fist=-60, hx=5, hy=5, tilt=10,
           beard=-3, face='grit', nf=(-29, 0, 0), kilt=-2), 110),
        (P(x=-13, y=-20, lean=-14, sx=1.17, sy=.83, near=(-52, -29), axe=-101, far=(33, -62), fist=-64, hx=5, hy=6, tilt=13,
           beard=-3, face='grit', nf=(-29, 0, 0), kilt=-2), 130),
        # launch: stretched, both hands on the haft
        (P(x=4, y=-46, lean=2, sx=.9, sy=1.14, near=(-20, -108), axe=-48, two=-15, over=True, tilt=-10, face='roar', beard=4, lift=-3,
           nf=(-20, -8, 38), ff=(19, -20, 12), kilt=4), 60),
        # smear
        (P(x=20, y=-46, lean=20, sx=.94, sy=1.08, near=(52, -88), axe=46, two=-16, over=True, tilt=4, hx=1, face='roar', beard=5, lift=5,
           nf=(-10, -20, 48), ff=(33, -16, -14), kilt=5, pop=2, fx=(('smear', 18, -64, 104, 46, -52, 48),)), 40),
        # impact: everything flattens
        (P(x=16, y=-23, lean=30, sx=1.2, sy=.8, near=(66, -30), axe=96, two=-17, over=True, hx=-1, hy=4, tilt=14, face='grit', beard=2, lift=-2,
           nf=(-10, 0, 0), ff=(44, -4, 0), kilt=-3, fx=(('smear', 26, -50, 100, 40, 20, 88), ('star', 116, -4, 42, 9, 8))), 60),
        (P(x=16, y=-21, lean=32, sx=1.24, sy=.76, near=(66, -28), axe=99, two=-17, over=True, hx=-1, hy=4, tilt=16, face='grit', beard=-3, lift=8,
           nf=(-11, 0, 0), ff=(45, -4, 0), kilt=2, pop=7,
           fx=(('puff', 88, -5, 9), ('puff', 134, -5, 10), ('puff', 146, -3, 6), ('puff', 78, -2, 5), ('rock', 94, -34, 5, 20),
               ('rock', 128, -38, 6, 60), ('rock', 145, -24, 4, 10))), 130),
        # follow-through
        (P(x=15, y=-25, lean=26, sx=1.08, sy=.93, near=(63, -34), axe=92, two=-17, over=True, hy=1, tilt=6, face='grin', beard=1, lift=3,
           nf=(-13, 0, 0), ff=(42, -4, 0), pop=1,
           fx=(('puff', 84, -10, 7), ('puff', 138, -11, 8), ('puff', 150, -6, 4), ('rock', 90, -22, 4, 80), ('rock', 136, -26, 5, 130),
               ('rock', 151, -10, 3, 60))), 90),
        (P(x=10, y=-29, lean=8, near=(44, -54), axe=36, two=-15, over=True, beard=-5, lift=-2, tilt=-3, nf=(-19, -3, 14), ff=(26, -4, 0), kilt=-3,
           fx=(('puff', 82, -14, 4), ('puff', 142, -15, 5))), 70),
        # overshoot past the ready pose, then settle into idle
        (P(x=-5, y=-31, lean=-3, sx=.95, sy=1.06, near=(-38, -46), axe=-62, far=(41, -58), fist=-45, beard=5, lift=1, tilt=-7,
           nf=(-25, 0, 0), ff=(19, -7, -14), kilt=4), 90),
        (P(x=1, y=-26, lean=10, sx=1.04, sy=.96, near=(-32, -34), axe=-32, far=(47, -42), beard=-2, hy=1, tilt=2, kilt=-1), 80),
    ]


def hurt():
    return [
        (P(x=-8, y=-31, lean=-18, sx=.92, sy=1.08, near=(-46, -50), axe=-72, far=(34, -70), fist=-70, hx=-3, tilt=-18, face='ouch',
           beard=-7, lift=4, nf=(-26, 0, 0), ff=(18, -13, -24), kilt=-5, pop=6), 70),
        (P(x=-14, y=-23, lean=-12, sx=1.1, sy=.9, near=(-50, -36), axe=-84, far=(32, -52), fist=-50, hx=2, hy=2, tilt=-8, face='ouch',
           beard=4, nf=(-32, 0, 0), ff=(12, -4, 0), kilt=3, pop=2), 110),
        (P(x=-4, y=-26, lean=14, sx=1.05, sy=.96, near=(-36, -34), axe=-46, far=(46, -40), hy=2, tilt=7, face='grit', beard=-3,
           nf=(-28, 0, 0), kilt=-2), 90),
        (P(x=0, y=-29, lean=6, near=(-34, -38), axe=-34, beard=1, tilt=-1), 90),
    ]


MOVES = {'idle': idle, 'walk': walk, 'attack': attack, 'hurt': hurt}
