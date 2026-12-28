"""The toon rig: egg bodies with tiny feet. A unit is a dict of drawings, a Pose moves them, the clips are made for comedy:
waddling walk, big squash before a blow, stretch and a shouting face on the hit.

Local units: feet at (0, 0), y up is negative, a plain hero is about 175 tall. Everybody looks to the right.
"""
import math
from dataclasses import dataclass, field, replace
from kit import *

EGG = "M0,-140 C36,-140 55,-100 55,-66 C55,-30 32,-12 0,-12 C-32,-12 -55,-30 -55,-66 C-55,-100 -36,-140 0,-140Z"


@dataclass
class Pose:
    x: float = 0; y: float = 0            # whole body
    lean: float = 0; sx: float = 1; sy: float = 1
    R: tuple = (0, 0, 0); L: tuple = (0, 0, 0)          # hands: dx, dy, turn
    fL: tuple = (0, 0, 0); fR: tuple = (0, 0, 0)        # feet: dx, dy, turn
    lag: float = 0                        # hats, capes, tails: degrees
    eye: str = "n"                        # n, blink, mad, wow, joy
    mouth: float = 0                      # 0 as drawn, 1 wide open
    smear: float = 0                      # strength of the trail of the weapon
    wing: float = 0                       # -1..1
    t: float = 0                          # 0..1 in the clip
    clip: str = "idle"
    back: bool = False                    # seen from behind
    big: float = 1                        # size of what the left hand holds
    ex: dict = None                       # more keys of units that draw themselves (bosses.py)


# ------------------------------------------------------------------ parts
def foot(col="#3a3350", w=24): return S(f"M{-w / 2},-26 L{w / 2},-26 L{w / 2},-4 Q{w / 2 + 1},4 {w / 2 - 6},4 L{-w / 2 + 3},4 Q{-w / 2 - 2},3 {-w / 2},-6Z", col, INK, 6, (-4, -2))
def egg(col, inner="", st=INK, d=EGG): return F(d, INK).replace("/>", ' transform="translate(2 3) scale(1.04)"/>') + S(d, col, st, 8, inner=inner)
def cloth(y, col, belt=None, trim=None):
    s = F(R(-90, y, 180, 110, 0), col) + F(f"M22,{y} H90 V10 H0 Q26,-20 22,{y}Z", dark(col, .8))
    if trim: s += F(R(-90, y, 180, 9, 0), trim)
    if belt: s += F(R(-90, -36, 180, 11, 0), belt)
    return s
def hand(col=SKIN, r=15): return S(E(0, 0, r), col, dark(col, .36), 7, (-3, -4))
def face(p, y=-80, dx=4, slant=13, h=12, sock=SOCK, col="#fffdf2", glow=None, sc=1, mouth=None, mcol="#7c2f36", gap=6, w=34, brow=None):
    """angry eyes without pupils; the pose picks the expression. mouth = (x, y, width) shows only while it is open"""
    if p.back: return ""
    o = ""
    sl, hh, wy = slant, h, 0
    if p.eye == "mad": sl, hh = slant + 6, h - 2
    elif p.eye == "wow": sl, hh = -2, h + 6
    for s in (-1, 1):
        if p.eye == "blink": d, ln = "", L(f"M{s * (gap + 2)},{4} Q{s * (gap + w) / 2:.0f},{10} {s * w},{-slant / 3:.0f}", sock or col, 7)
        elif p.eye == "joy": d, ln = "", L(f"M{s * (gap + 2)},{4} Q{s * (gap + w) / 2:.0f},{-14} {s * w},{4}", sock or col, 7)
        else: d, ln = f"M{s * gap},0 L{s * w},{-sl} C{s * (w + 6)},{hh * .1:.1f} {s * (w - 2)},{hh} {s * (gap + w) * .52:.1f},{hh} C{s * (gap + 6)},{hh} {s * gap},{hh * .6:.1f} {s * gap},0Z", ""
        if d:
            if glow: o += f'<path d="{d}" fill="{glow}" opacity=".45" stroke="{glow}" stroke-width="15" stroke-linejoin="round"/>'
            if sock: o += f'<path d="{d}" fill="{sock}" stroke="{sock}" stroke-width="9" stroke-linejoin="round"/>'
            o += F(d, col)
        o += ln
        if brow: o += L(f"M{s * gap},{-9} L{s * (w + 2)},{-sl - 12}", brow, 9)
    r = g(o, dx, y, sc)
    if mouth and p.mouth > 0:
        mx, my, mw = mouth; mh = 6 + 13 * p.mouth
        r += S(E(mx, my + mh * .3, mw * .55, mh), mcol, dark(mcol, .45), 5, (0, 0), inner=F(E(mx, my + mh * 1.1, mw * .4, mh * .6), "#ff7d86") + F(R(mx - mw, my - mh, mw * 2, 6, 0), "#fff"))
    return r
def smear(r0, r1, a0, a1, col="#fff", op=.9):
    """crescent trail around the hand; degrees, 0 = up, clockwise"""
    def pt(r, a): return math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r
    n = 14; out = [pt(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]; inn = [pt(r1 - (r1 - r0) * math.sin(math.pi * .5 * i / n), a0 + (a1 - a0) * i / n) for i in range(n, -1, -1)]
    return F(P(*(out + inn)), col, op)


# ------------------------------------------------------------------ assembling
def draw(u, p):
    """One frame. Keys of u (drawings may be strings or functions of the pose):
    under: behind the feet too (a cape seen from the front), turns around the neck with the lag
    behind, body, front: move with the body; hat: on top, turns around hatAt with the lag; tail: behind, turns around tailAt
    R, L: what the hands hold, drawn at the hand; Rat, Lat: hand places; Ratback, Latback: the same seen from behind; Rrot, Lrot: rest turn; Rback/Lback: behind the body
    feet: colour or None; hc: hand colour; hr: hand radius; size: (sx, sy) of the body; fly: height above the ground"""
    call = lambda v: v(p) if callable(v) else (v or "")
    if "full" in u: return u["full"](p, u) if "cfg" in u else u["full"](p)      # cfg: enemies/roster.py
    if p.clip == "whirl": return whirling(u, p, call)
    sx, sy = u.get("size", (1, 1)); fly = u.get("fly", 0); fw = u.get("footw", 22)
    s = "" if u.get("noshadow") else f'<ellipse cx="3" cy="0" rx="{u.get("shw", 54 * sx) * (1 - min(.35, -p.y / 160) if p.y < 0 else 1):.1f}" ry="14" fill="#1d2a38" opacity=".26"/>'
    m = f"translate({p.x:.1f} {p.y - fly:.1f}) rotate({p.lean:.1f}) scale({p.sx:.3f} {p.sy:.3f})"
    if u.get("under") and not p.back: s += f'<g transform="{m}"><g transform="scale({sx:.3f} {sy:.3f})">{around(call(u["under"]), 0, -100, p.lag * .5)}</g></g>'
    if u.get("feet"):
        for side, f in ((-1, p.fL), (1, p.fR)): s += g(foot(u["feet"]), side * fw * sx + f[0] + p.x, f[1] + min(0, p.y * .55), 1, f[2])
    def at(key, off, rest):
        x, y = u.get(key + "at", (62, -46) if key == "R" else (-60, -44))
        if p.back: x, y = u.get(key + "atback", (x, y))
        return x * sx + off[0], y * sy + off[1], u.get(key + "rot", rest) + off[2]
    def arm(key, off, rest):
        if key not in u and not u.get("hc"): return ""
        x, y, rot = at(key, off, rest); w = u.get(key)
        o = ""
        if p.smear and p.clip != "bash" and key == u.get("swing", "R") and u.get("trail"):
            r0, r1, col = u["trail"]; o += g(smear(r0, r1, rot - 105, rot - 6, col, p.smear), x, y)
        if w: o += g(call(w), x, y, u.get(key + "sc", 1) * (p.big if key == "L" else 1), rot)
        if u.get("hc") and not u.get(key + "nohand"): o += g(hand(u["hc"], u.get("hr", 15)), x, y)
        return o
    r, l = arm("R", p.R, 14), arm("L", p.L, 0)
    b = ""
    if u.get("tail"): b += around(call(u["tail"]), *u.get("tailAt", (0, -40)), p.lag * u.get("taillag", 2))
    b += call(u.get("behind"))
    if p.back:
        bk = u.get("backview"); b += call(bk) if bk else call(u["body"])
    else: b += call(u["body"])
    hat = u.get("backhat") if p.back and "backhat" in u else u.get("hat")
    if hat: b += around(call(hat), *u.get("hatAt", (0, -104)), p.lag)
    if not p.back: b += call(u.get("front"))
    elif u.get("cape"): b += call(u["cape"])
    b = f'<g transform="scale({sx:.3f} {sy:.3f})">{b}</g>'
    if p.clip == "bash" and p.smear: s += "".join(F(f"M{20 + p.x - 30 * (i % 2):.0f},{y - 7} Q-60,{y - 5} {-150 + 34 * (i % 2):.0f},{y} Q-60,{y + 5} {20 + p.x - 30 * (i % 2):.0f},{y + 7}Z", u["trail"][2], .9 * p.smear) for i, y in enumerate((-148, -112, -76, -40)))      # he shoots forward
    pre = (r if u.get("Rback") or p.back else "") + (l if u.get("Lback") or p.back else ""); post = ("" if u.get("Lback") or p.back else l) + ("" if u.get("Rback") or p.back else r)
    if p.clip == "bash": pre, post = r, l          # the shield leads, the sword stays behind him
    if p.back: pre, post = (l + r, "") if u.get("Rbehind") else (l if u.get("Lfrontback") is None else "", r)      # Rbehind: seen from behind, the body covers the right hand too
    s += f'<g transform="{m}">{pre}{b}{post}</g>'
    over = u.get("over")
    return s + (call(over) if over else "")


def whirling(u, p, call):
    """Whirlwind: he turns on the spot with the axe at arm's length. p.t is the turn (0 = axe to the right, .25 = towards the player), so the axe and its
    trail pass in front of him and behind him, and every other moment he shows his back"""
    a = p.t * 2 * math.pi; sx, sy = u.get("size", (1, 1)); fw = u.get("footw", 22); reach = 58 * sx; x0, y0 = p.x, -56 * sy; R1 = u["trail"][1] + 34
    def spot(b, r, q=.3): return x0 + math.cos(b) * r, y0 + math.sin(b) * r * q
    def trail(front):      # one ribbon that gets thinner behind the axe, cut in two: what is behind him and what is in front
        n = 40; s = ""
        for w, k, op in ((66, 3.7, .5), (44, 3.3, .85)):
            b = [a - k * i / n for i in range(n + 1)]; s += F(P(*[spot(q, R1) for q in b], *[spot(b[i], R1 - w * (1 - i / n) ** .8) for i in range(n, -1, -1)]), u["trail"][2], op)
        return clip(R(x0 - 400, y0 if front else y0 - 200, 800, 200, 0), s)
    def axe_():
        dx, dy = math.cos(a), math.sin(a) * .42; x, y = spot(a, reach); return g(call(u["R"]), x, y, u.get("Rsc", 1), math.degrees(math.atan2(dx, -dy)), sy=u.get("Rsc", 1) * max(.5, math.hypot(dx, dy))) + g(hand(u["hc"], u.get("hr", 15)), x, y)
    def fist(): return g(hand(u["hc"], u.get("hr", 15)), *spot(a + math.pi, 50 * sx))
    near = math.sin(a) > -.05; q = replace(p, clip="attack", back=math.cos(a) < -.1)
    s = f'<ellipse cx="3" cy="0" rx="{54 * sx:.1f}" ry="14" fill="#1d2a38" opacity=".26"/>' + trail(False) + ("" if near else axe_()) + (fist() if near else "")
    for k in (-1, 1): s += g(foot(u["feet"]), k * fw * sx * (.55 + .45 * abs(math.cos(a))) + p.x, 5 * k * math.sin(a) - 3, 1, 10 * k * math.cos(a))
    b = "" if q.back else call_with(u.get("behind"), q)
    b += call_with(u.get("backview") if q.back else u["body"], q) + around(call_with(u.get("hat"), q), *u.get("hatAt", (0, -104)), p.lag) + (call_with(u.get("cape"), q) if q.back else "")
    return s + f'<g transform="translate({p.x:.1f} {p.y:.1f}) rotate({p.lean:.1f}) scale({p.sx * sx * (.86 + .14 * abs(math.cos(a))):.3f} {p.sy * sy:.3f})">{b}</g>' + ("" if near else fist()) + trail(True) + (axe_() if near else "")
def call_with(v, p): return v(p) if callable(v) else (v or "")


# ------------------------------------------------------------------ clips
def idle(u, n=6):
    out = []; big = u.get("heavy", 0)
    for i in range(n):
        t = i / n; w = math.sin(t * 2 * math.pi); c = math.cos(t * 2 * math.pi)
        q = .035 + .01 * big
        out.append(Pose(sx=1 - q * w, sy=1 + q * w, lean=1.2 * c, R=(1.5 * c, -4 * w, 3 * c), L=(-1.5 * c, -3.5 * w, -2.5 * c), lag=3.2 * c, eye="blink" if i == n - 1 else "n", t=t, wing=c, y=-6 * w if u.get("fly") else 0))
    return out
def walk(u, n=8):
    out = []; kind = u.get("gait", "waddle")
    for i in range(n):
        t = i / n; a = t * 2 * math.pi; s, c = math.sin(a), math.cos(a); hop = abs(s)
        if kind == "waddle":      # steps from side to side, one foot in the air
            out.append(Pose(y=-9 * hop, lean=7 * s, sx=1 + .05 * (1 - hop) , sy=1 - .06 * (1 - hop), R=(-5 * c, -4 * hop, 9 * s), L=(5 * c, -4 * hop, 9 * s), lag=-8 * s,
                            fL=(9 * c, -15 * max(0, s), 14 * max(0, s)), fR=(-9 * c, -15 * max(0, -s), 14 * max(0, -s)), t=t, clip="walk", wing=c))
        elif kind == "hop":       # squash, jump, land
            k = math.sin(math.pi * min(1, t / .7)) if t < .7 else 0; q = 0 if t < .7 else math.sin(math.pi * (t - .7) / .3)
            out.append(Pose(y=-34 * k, sx=1 - .1 * k + .16 * q, sy=1 + .12 * k - .18 * q, lean=6 * k - 3, lag=-12 * k + 8 * q, R=(0, -6 * k, -12 * k), L=(0, -6 * k, 12 * k), fL=(-3 * k, -30 * k, 25 * k), fR=(3 * k, -30 * k, 25 * k), t=t, clip="walk", wing=c, eye="wow" if k > .8 else "n"))
        elif kind == "fly": out.append(Pose(y=-9 * s, lean=8 + 2 * c, lag=6 * c, R=(2 * c, -4 * s, 5 * c), L=(-2 * c, -4 * s, -5 * c), t=t, clip="walk", wing=math.sin(a * 2)))
        elif kind == "slide": out.append(Pose(x=3 * c, sx=1 + .09 * s, sy=1 - .08 * s, lean=3 * c, lag=9 * c, R=(4 * s, -2 * c, 6 * c), L=(-3 * s, -2 * c, 5 * c), t=t, clip="walk", wing=c))
        elif kind == "run":       # four legs: the body rocks, the unit draws its legs from t
            out.append(Pose(y=-8 * hop, lean=5 * c, sx=1 + .05 * c, sy=1 - .04 * c, lag=9 * s, t=t, clip="walk", wing=c))
        elif kind == "scurry":    # short legs in a trot: the body bobs with every step and rocks only a little
            out.append(Pose(y=-5 * hop, lean=2.2 * c, sx=1 + .035 * (1 - 2 * hop), sy=1 - .04 * (1 - 2 * hop), lag=8 * s, t=t, clip="walk", wing=c))
    return out
def attack(u):
    """6 frames, the blow lands on the third (Unit.StrikeAt)"""
    k = u.get("atk", "slash"); f = u.get("force", 1)
    if callable(k): return k()            # a clip of its own (bosses.py)
    def mk(rows): return [Pose(clip="attack", t=i / 6, **r) for i, r in enumerate(rows)]
    if k in ("slash", "chop"):
        A = 78 if k == "slash" else 70
        return mk([dict(x=-7 * f, sx=1.1, sy=.88, lean=-9, R=(-22, -16, -70), L=(8, -2, 0), lag=8, eye="mad"),
                   dict(x=-9 * f, y=-7, sx=.92, sy=1.12, lean=-14, R=(-30, -46, -92), L=(12, -8, 0), lag=14, eye="mad", mouth=.5),
                   dict(x=20 * f, sx=1.13, sy=.9, lean=15, R=(24, 10, A), L=(-10, -6, 0), lag=-18, eye="mad", mouth=1, smear=.95, fR=(12, 0, 0)),
                   dict(x=22 * f, sx=1.1, sy=.92, lean=13, R=(20, 16, A + 16), L=(-10, -4, 0), lag=-10, eye="mad", mouth=1, smear=.5, fR=(12, 0, 0)),
                   dict(x=11 * f, sx=1.02, sy=.98, lean=6, R=(10, 8, 62), L=(-4, -2, 0), lag=6, fR=(6, 0, 0)),
                   dict(x=2 * f, sx=.98, sy=1.02, lean=-1, R=(2, 0, 16), lag=5)])
    if k == "thrust":
        return mk([dict(x=-10 * f, sx=1.08, sy=.9, lean=-6, R=(-26, 4, 62), L=(6, 0, 0), lag=7, eye="mad"),
                   dict(x=-14 * f, sx=1.12, sy=.88, lean=-9, R=(-38, 6, 76), L=(8, 0, 0), lag=10, eye="mad", mouth=.4),
                   dict(x=26 * f, sx=1.12, sy=.92, lean=12, R=(34, 0, 68), L=(-12, -4, 0), lag=-18, eye="mad", mouth=1, smear=.9, fR=(14, 0, 0), fL=(-4, 0, 0)),
                   dict(x=25 * f, sx=1.08, sy=.94, lean=10, R=(30, 0, 68), L=(-10, -4, 0), lag=-8, eye="mad", mouth=1, smear=.4, fR=(14, 0, 0)),
                   dict(x=10 * f, lean=4, R=(10, 2, 48), L=(-4, 0, 0), lag=5, fR=(6, 0, 0)), dict(x=2, R=(2, 0, 12), lag=3)])
    if k == "shoot":
        return mk([dict(sx=1.04, sy=.96, lean=-4, R=(4, -4, 0), L=(0, -4, 0), lag=4, eye="mad"), dict(x=-4, sx=1.07, sy=.94, lean=-8, R=(8, -6, 0), L=(0, -6, 0), lag=8, eye="mad", mouth=.3),
                   dict(x=-9, y=-3, sx=.94, sy=1.08, lean=-13, R=(4, -8, -7), L=(-4, -6, 0), lag=-12, eye="wow", mouth=1, smear=1), dict(x=-7, sx=.97, sy=1.04, lean=-9, R=(2, -6, -4), L=(-2, -4, 0), lag=-8, eye="wow", mouth=.6, smear=.5),
                   dict(x=-3, sx=1.03, sy=.97, lean=-3, R=(2, -2, 0), lag=5), dict(lag=2)])
    if k == "cast":
        return mk([dict(sx=1.1, sy=.87, lean=-5, R=(-8, 8, -16), L=(6, 6, 0), lag=6, eye="mad"), dict(y=-6, sx=.92, sy=1.13, lean=-8, R=(-6, -30, -24), L=(-4, -26, 0), lag=12, eye="wow", mouth=.4, smear=.4),
                   dict(x=9, y=-3, sx=1.05, sy=.98, lean=10, R=(24, -16, 42), L=(10, -30, 0), lag=-16, eye="mad", mouth=1, smear=1), dict(x=9, sx=1.05, sy=.96, lean=8, R=(22, -10, 38), L=(8, -20, 0), lag=-8, eye="mad", mouth=.8, smear=.6),
                   dict(x=4, lean=3, R=(8, -4, 16), L=(2, -6, 0), lag=5), dict(lag=3, R=(2, 0, 4))])
    if k == "throw":
        return mk([dict(x=-6, sx=1.08, sy=.9, lean=-10, R=(-26, -14, -50), L=(10, -6, 0), lag=8, eye="mad"), dict(x=-9, y=-6, sx=.93, sy=1.1, lean=-16, R=(-40, -40, -80), L=(14, -10, 0), lag=14, eye="mad", mouth=.5),
                   dict(x=15, sx=1.1, sy=.93, lean=17, R=(30, -14, 75), L=(-10, 0, 0), lag=-18, eye="wow", mouth=1, smear=1, fR=(10, 0, 0)), dict(x=15, sx=1.07, sy=.94, lean=14, R=(24, 4, 95), L=(-8, 0, 0), lag=-8, eye="wow", mouth=.8, smear=.4, fR=(10, 0, 0)),
                   dict(x=7, lean=5, R=(8, 4, 40), lag=5, fR=(5, 0, 0)), dict(lag=3, R=(0, 0, 8))])
    if k == "punch":
        return mk([dict(x=-9, sx=1.1, sy=.9, lean=-9, R=(-32, 2, 0), L=(14, -10, 0), lag=8, eye="mad"), dict(x=-13, sx=1.14, sy=.86, lean=-13, R=(-46, 0, 0), L=(18, -12, 0), lag=12, eye="mad", mouth=.4),
                   dict(x=22, sx=1.14, sy=.92, lean=13, R=(46, -12, 10), L=(-12, 2, 0), lag=-18, eye="mad", mouth=1, smear=.9, fR=(12, 0, 0)), dict(x=22, sx=1.1, sy=.94, lean=11, R=(42, -10, 10), L=(-10, 2, 0), lag=-8, eye="mad", mouth=1, smear=.4, fR=(12, 0, 0)),
                   dict(x=9, lean=4, R=(12, -2, 0), lag=5, fR=(5, 0, 0)), dict(lag=3)])
    if k == "slam":               # both arms up, then down
        return mk([dict(sx=1.12, sy=.86, lean=-3, R=(-8, -10, -30), L=(8, -10, 30), lag=6, eye="mad"), dict(y=-16, sx=.9, sy=1.16, lean=-7, R=(-22, -70, -55), L=(20, -70, 40), lag=12, eye="mad", mouth=.6),
                   dict(x=10, sx=1.22, sy=.8, lean=9, R=(16, 16, 70), L=(-4, 16, -20), lag=-16, eye="mad", mouth=1, smear=.95), dict(x=10, sx=1.16, sy=.86, lean=7, R=(14, 14, 66), L=(-4, 14, -20), lag=-8, eye="mad", mouth=1, smear=.4),
                   dict(x=5, sx=.97, sy=1.04, lean=3, R=(6, 2, 30), lag=5), dict(lag=3, R=(0, 0, 6))])
    if k == "bite":               # the whole body lunges
        return mk([dict(x=-10, sx=1.12, sy=.86, lean=-6, lag=8, eye="mad"), dict(x=-16, sx=1.18, sy=.8, lean=-10, lag=14, eye="mad", mouth=.7),
                   dict(x=34, y=-13, sx=1.15, sy=.95, lean=12, lag=-20, eye="mad", mouth=1, smear=.8), dict(x=32, y=-4, sx=1.04, sy=1, lean=8, lag=-8, eye="mad", mouth=.2),
                   dict(x=14, sx=1.06, sy=.94, lean=2, lag=6), dict(x=3, sx=.98, sy=1.02, lag=3)])
    raise KeyError(k)
def bash():
    """Shield Bash, 6 frames (Unit.Bash has their times): duck behind the shield, coil, fly, SLAM, press, stand up again. The view moves the body"""
    k = [dict(x=-6, sx=1.08, sy=.9, lean=-8, R=(-30, 2, -50), L=(34, 2, -6), lag=8, eye="mad"),
         dict(x=-18, sx=1.2, sy=.76, lean=-20, R=(-60, 4, -80), L=(20, 14, -14), big=1.05, lag=20, eye="mad", fL=(-10, 0, 0), fR=(12, 0, 0)),
         dict(x=10, y=-20, sx=1.18, sy=.88, lean=27, R=(-98, 2, -118), L=(140, -30, -20), big=1.18, lag=-30, eye="mad", mouth=1, smear=1, fL=(-44, -16, 55), fR=(-30, -4, 40)),
         dict(x=24, sx=1.12, sy=.9, lean=17, R=(-100, -8, -110), L=(146, -30, -12), big=1.62, lag=-36, eye="mad", mouth=1, fL=(-20, 0, 0), fR=(22, 0, 0)),
         dict(x=20, sx=1.08, sy=.94, lean=12, R=(-84, -6, -90), L=(132, -20, -9), big=1.42, lag=14, eye="mad", mouth=.7, fL=(-16, 0, 0), fR=(18, 0, 0)),
         dict(x=8, sx=.98, sy=1.03, lean=3, R=(-30, -4, -40), L=(56, -4, 0), big=1.1, lag=-6)]
    return [Pose(clip="bash", t=i / 6, **q) for i, q in enumerate(k)]
def power():
    """Power Shot: draw, charge, release"""
    return [Pose(x=-4, sx=1.06, sy=.94, lean=-6, R=(8, -6, 0), lag=6, eye="mad", clip="power"), Pose(x=-8, sx=1.12, sy=.88, lean=-11, R=(12, -8, 0), lag=10, eye="mad", mouth=.5, clip="power", t=.5, wing=1),
            Pose(x=-16, y=-6, sx=.9, sy=1.12, lean=-20, R=(2, -12, -10), lag=-20, eye="wow", mouth=1, smear=1, clip="power", t=.9)]
def whirl(n=6):
    """one turn of Whirlwind (Unit.Whirl plays it three times): leaning against the pull of the axe, shouting all the way round"""
    return [Pose(clip="whirl", t=i / n, x=-7 * math.cos(i / n * 2 * math.pi), y=-7, lean=-9 * math.cos(i / n * 2 * math.pi), sx=1.04, sy=.97, lag=12 * math.cos(i / n * 2 * math.pi), eye="mad", mouth=1) for i in range(n)]
def sun_call():
    """Sunfall, 6 frames (Unit.SunCall): he gathers himself, thrusts the sword up into the sky, holds it there while the light comes, brings it down"""
    k = [dict(sx=1.12, sy=.85, lean=-5, R=(-16, 14, -4), L=(4, 8, 0), lag=8, eye="blink"),
         dict(y=-12, sx=.9, sy=1.15, lean=-3, R=(-12, -72, -14), L=(-8, -26, 0), lag=-14, eye="mad", mouth=.6, fL=(-6, 0, 0), fR=(6, 0, 0)),
         dict(y=-8, sx=.93, sy=1.1, lean=-6, R=(-10, -84, -10), L=(-14, -30, 0), lag=10, eye="mad", mouth=1, fL=(-10, 0, 0), fR=(10, 0, 0), smear=.01),
         dict(y=-10, sx=.92, sy=1.12, lean=-7, R=(-11, -88, -9), L=(-15, -34, 0), lag=14, eye="mad", mouth=1, fL=(-10, 0, 0), fR=(10, 0, 0), smear=.02),
         dict(x=14, sx=1.14, sy=.88, lean=13, R=(20, 8, 78), L=(-10, -4, 0), lag=-18, eye="mad", mouth=1, smear=.9, fR=(12, 0, 0)),
         dict(x=6, lean=3, R=(10, 6, 44), L=(-4, 0, 0), lag=5, fR=(5, 0, 0))]
    return [Pose(clip="sun", t=i / 6, **q) for i, q in enumerate(k)]
def sky_shot():
    """Arrow Rain, 3 frames for each arrow (Unit.SkyShot plays them four times): the bow points at the sky; nock, draw, let go"""
    a = dict(clip="attack", fL=(-6, 0, 0), fR=(6, 0, 0))
    return [Pose(t=0, sx=1.05, sy=.95, lean=-8, R=(4, -74, -54), L=(106, -46, 0), lag=4, eye="mad", **a), Pose(t=1 / 6, sx=1.09, sy=.92, lean=-12, R=(4, -76, -54), L=(99, -34, 0), lag=9, eye="mad", mouth=.4, **a),
            Pose(t=2 / 6, y=-5, sx=.93, sy=1.1, lean=-9, R=(8, -92, -60), L=(-12, -34, 0), lag=-10, eye="wow", mouth=1, smear=1, **a)]
def shadow_dance(u, n=8):
    """Phantom Legion, a loop: she floats on the spot and whirls the scythe above her head while her shadows fight"""
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi; out.append(Pose(clip="dance", t=i / n, y=-15 - 4 * math.sin(a), sx=1 - .025 * math.sin(a), sy=1 + .025 * math.sin(a), lean=3.5 * math.cos(a), R=(*u.get("danceR", (-46, -132)), 0), L=(-12 - 3 * math.cos(a), -34 + 4 * math.sin(a), 0), lag=10 + 6 * math.sin(a), eye="mad", mouth=1, wing=math.sin(a), fL=(-3, 3, 14), fR=(3, 3, -14)))
    return out
def cast_loop(u, n=8):
    """Pip keeps a spell going (Meteor Storm, Chain Spark, Astral Beam), a loop: staff held up and forward, book hand raised, robe and hat in the wind.
    The end of the staff stays on one point: what comes out of it starts there (tip_of, hitboxes.csv)"""
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi; s, c = math.sin(a), math.cos(a)
        out.append(Pose(clip="cast", t=i / n, y=-7 - 6 * s, sx=1.01 - .045 * s, sy=1 + .05 * s, lean=-4 + 4 * c, R=(16, -34, 17 + 3 * s), L=(-4 + 4 * c, -36 - 13 * s, 9 * c), lag=9 + 13 * c, eye="mad", mouth=.55 + .3 * s, smear=1, wing=c, fL=(-4, 0, 0), fR=(4, 0, 0)))
    x, y = (sum(q) / n for q in zip(*[tip_of(u, p) for p in out]))
    for p in out:
        for _ in range(3): a, b = tip_of(u, p); p.R = (p.R[0] + x - a, p.R[1] + y - b, p.R[2])
    return out
def tip_of(u, p):
    """where the end of the staff is (u["tip"]: its height in the drawing of the right hand), in units of the rig"""
    sx, sy = u.get("size", (1, 1)); x, y = u.get("Rat", (62, -46)); (px_, py_), = turned([(0, u["tip"] * u.get("Rsc", 1))], 0, 0, u.get("Rrot", 14) + p.R[2])
    (a, b), = turned([((x * sx + p.R[0] + px_) * p.sx, (y * sy + p.R[1] + py_) * p.sy)], 0, 0, p.lean); return a + p.x, b + p.y - u.get("fly", 0)
