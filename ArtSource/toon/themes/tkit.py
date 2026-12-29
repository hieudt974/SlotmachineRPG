"""Shared bits of the theme concepts (Concept/Themes_v01): shoes, round zombie eyes, half closed gangster eyes. Drafts only, nothing here goes into the game."""
from enemies.ekit import *
WHITE = "#fff8ea"


def shoes(f, x, w, h, c, sole=WHITE, y=0, leg=None, legc=None, lace=True):
    """Sneakers with a pale sole, toes to the viewer."""
    for side, flip in (("L", True), ("R", False)):
        yy = y - (14 if side == "R" else 0)
        with f.g(f"foot_{side}", flip=flip):
            if leg:
                f.p(limb((x - 6, yy - h - leg), (x, yy - h - leg * .4), (x, yy - h * .8), w * .5, w * .46), legc or c)
            d = blob([(x - w * .36, yy - h, None), (x + w * .24, yy - h, None), (x + w * .5, yy - h * .5, None), (x + w * .6, yy - h * .08, 22), (x, yy + 2, None), (x - w * .52, yy - h * .08, 22), (x - w * .48, yy - h * .5, None)])
            f.p(d, c, wrap(yy - h * .24, -4, 60, sole, f.ink, x, w) + (ln(f"M{x - w * .16} {yy - h * .66}H{x + w * .18}", sole, 11) if lace else ""), sh=None)


def ball_eye(f, x, y, r, px=0, py=0, pr=None, lid=0, fur="#888888", c=WHITE):
    """Round eye with a small pupil; lid 0..1 closes it from above."""
    pr = pr or r * .3
    s = fl(el(x + px, y + py, pr), f.ink)
    if lid:
        s += fl(box(x - r - 30, y - r - 30, x + r + 30, y - r + 2 * r * lid, 2), fur) + ln(f"M{x - r - 20} {y - r + 2 * r * lid}H{x + r + 20}", f.ink, 11)
    f.p(el(x, y, r), c, s, sh=None, w=IN)


def lazy(f, x, y, rx, ry, fur, iris="#ffd84a", lid=.42, tilt=16, look=(0, 6), lash=False):
    """Half closed eyes: a heavy lid that hangs lower at the nose."""
    for side, flip in (("L", True), ("R", False)):
        with f.g(f"eye_{side}", flip=flip):
            k = look[0] * (-1 if flip else 1); e = y - ry + 2 * ry * lid
            s = fl(el(x + k, y + look[1], rx * .27, ry * .52), f.ink)
            s += fl(blob([(x - rx - 40, y - ry - 60, 2), (x + rx + 40, y - ry - 60, 2), (x + rx + 40, e - tilt * 1.4, 2), (x - rx - 40, e + tilt * 1.4, 2)]), fur) + ln(f"M{x - rx - 40} {e + tilt * 1.4}L{x + rx + 40} {e - tilt * 1.4}", f.ink, 13)
            f.p(el(x, y, rx, ry), iris, s, sh=None, w=IN)
            if lash:
                f.line(f"M{x + rx * .8} {e - tilt}l34 -22M{x + rx * .95} {e + 12}l36 -6", w=12)


def puff(f, x, y, r, c="#fff3d2", core="#ffc93e"):
    """One popped corn."""
    f.p([el(x - r * .55, y + r * .1, r * .6), el(x + r * .55, y, r * .62), el(x, y - r * .5, r * .62), el(x + r * .05, y + r * .5, r * .55)], c, fl(el(x, y + r * .05, r * .22), core), sh=None, w=IN)


def svg(f):
    return "".join(f.o)
