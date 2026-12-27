"""What happens in the 30 evolution cut-ins. Pure data: build_cutins.py writes it to Art/cutins.json, CutIn.cs (game) and cutin_view.html (preview) play it.

All times are seconds from the BEAT (the blow, the poof, the flash): negative = before it. Before the beat the old form is seen, after it the new one.
A cut has four lists, drawn in this order: back (behind the hero), fig (the hero, moved by `body`), inner (seen in the dark, see `dark`), front (over the hero).
Positions are the units of cutin_art.py, y down.

Key (property, t0, t1, from, to, ease, s): x, y, r (degrees) add up; sx, sy, s, a multiply. Before t0 it holds `from`, after t1 `to`.
  eases: lin, out, in, in3, back (s = overshoot)      and, added on top of the rest:
  spring  to * exp(-s d) cos(from d) from t0 on       hop  to * sin(pi k) between t0 and t1      wave  to * sin(from t + s)      shake  grows to `to` between t0 and t1
"""
from cutin_art import FORMS

def K(p, t0, t1, a, b, e="back", s=1.9): return dict(p=p, t0=round(t0, 3), t1=round(t1, 3), a=a, b=b, e=e, s=s)
def SP(p, amp, f=30, d=10, t0=0): return K(p, t0, t0, f, amp, "spring", d)
def HOP(p, t0, t1, amp): return K(p, t0, t1, 0, amp, "hop")
def WAVE(p, f, amp, ph=0): return K(p, 0, 0, f, amp, "wave", ph)
def POP(t0=0, d=.22, s=2.6, a=0): return K("s", t0, t0 + d, a, 1, "back", s)
def DROP(t0=-.17, t1=0, h=330): return K("y", t0, t1, -h, 0, "in")
SQUASH = [SP("sx", .13), SP("sy", -.17)]

# what a layer turns around, and how it sways: degrees, speed, phase, breathing
PIV = dict(cape=(-20, 60), tail=(-50, 60), tie=(-54, -20), wR=(124, 128), wL=(-116, 104), hat=(0, -30), under=(0, -30), ridge=(0, -30), lit=(0, -30), beard=(0, 62), stache=(3, 66), mouthL=(4, 92), mouthO=(4, 92), brows=(0, 0), wingL=(-44, 34), wingR=(50, 34), hornL=(-52, -40), hornM=(8, -44), hornR=(56, -40), earL=(-60, -20), earR=(56, -26),
           scarf=(0, 60), mask=(0, 60), halo=(0, -4), gear=(-96, 0), hairB=(0, 0), hair=(0, -20), skull=(4, 100), grille=(0, 110), shellL=(0, 110), shellR=(0, 110), tentL=(-60, 100), tentR=(64, 100), back=(0, 60), eyes=(0, 24), wow=(0, 24))
SWAY = dict(cape=(2.5, 19, 0, 0), tail=(5, 17, 0, .03), tie=(6, 17, 1, 0), wR=(.9, 15, 0, 0), wL=(1.2, 13, 1, 0), beard=(1.6, 15, 0, .025), stache=(2.2, 15, .6, 0), wingL=(3, 12, 0, 0), wingR=(-3, 12, 0, 0), tentL=(4, 13, 0, 0), tentR=(-4, 13, .4, 0), halo=(4, 7, 0, 0), hornL=(0, 0, 0, 0), scarf=(0, 17, 0, .03), hairB=(1.2, 17, 0, 0), earL=(1.5, 21, 0, 0), earR=(-1.5, 21, 0, 0), back=(1, 15, 0, 0))
ENTER = dict(cape=[K("sx", .02, .2, 0, 1)], wR=[K("y", .1, .28, 270, 0, "back", 2.4), K("r", .1, .3, -50, 0)], wL=[K("x", .06, .22, -260, 0, "back", 2.2), K("r", .06, .24, -30, 0)], beard=[POP(0, .24, 3.2)], stache=[POP(.02, .22, 3)], mouthL=[POP(.02, .18)], mouthO=[POP(.02, .18)], hat=[POP(0, .24, 3)], under=[POP(0, .24, 3)],
             wingL=[K("s", .04, .32, .05, 1, "back", 2.4), K("r", .04, .34, 60, 0)], wingR=[K("s", .04, .32, .05, 1, "back", 2.4), K("r", .04, .34, -60, 0)], hornL=[POP(.14, .18, 3.4)], hornM=[POP(.2, .18, 3.4)], hornR=[POP(.26, .18, 3.4)], earL=[POP(.12, .18, 3.6)], earR=[POP(.2, .18, 3.6)], gear=[POP(.05), K("r", 0, 3, 0, 320, "lin")], skull=[], tentL=[POP(.05, .3)], tentR=[POP(.05, .3)])

def lay(sheet, name, keys=(), t0=-9, t1=9, x=0, y=0, piv=None, sway=None, a=1):
    p = piv or (PIV.get(name, (0, 40)) if sheet != "fx" else (0, 0)); w = sway or (SWAY.get(name, (0, 0, 0, 0)) if sheet != "fx" else (0, 0, 0, 0)); return dict(k="lay", s=sheet, n=name, x=x, y=y, px=p[0], py=p[1], t0=t0, t1=t1, sw=list(w), keys=list(keys), al=a)
def fx(name, x, y, t0, t1, keys=(), sway=None): return lay("fx", name, keys, t0, t1, x, y, None, sway)
def group(h, n, names, t0, t1, enter, **ov):
    o = []
    for q in names:
        c = ov.get(q); keys = ENTER.get(q, []) if enter else []; a, b = t0, t1; more = {}
        if isinstance(c, dict): keys = c.get("keys", keys); a, b = c.get("t0", t0), c.get("t1", t1); more = {k: v for k, v in c.items() if k in ("piv", "sway", "x", "y")}
        elif c is not None: keys = c
        o.append(lay(f"{h}_f{n}", q, keys, a, b, **more))
    return o
def bef(h, n, names, **ov): return group(h, n, names.split(), -9, ov.pop("t1", 0), False, **ov)
def aft(h, n, names, **ov): return group(h, n, names.split(), ov.pop("t0", 0), 9, True, **ov)

def burst(names, n=12, t0=0, dur=.45, x=0, y=20, r0=40, r1=300, a0=0, a1=360, size=1, flat=.85, grav=0, spin=120, kind="out", seed=1):
    """things that fly: out from a point, in to a point, rain down or rise over the width r1"""
    if names == "spark": size *= .62
    return dict(k="burst", n=names, num=n, t0=t0, dur=dur, x=x, y=y, r0=r0, r1=r1, a0=a0, a1=a1, size=size, flat=flat, grav=grav, spin=spin, kind=kind, seed=seed)
def rain(names, n=16, t0=0, dur=1.2, size=1, seed=2): return burst(names, n, t0, dur, 0, -260, 440, 190, size=size, kind="rain", seed=seed)
def rise(names, n=16, t0=-.35, dur=.6, size=1, seed=2, h=420): return burst(names, n, t0, dur, 0, 170, h, 190, size=size, kind="rise", seed=seed)
def slash(ang, t0, t1, w=46, x=0, y=24, c="#ff3f8f"): return dict(k="slash", r=ang, x=x, y=y, t0=t0, t1=t1, w=w, c=c)
def veil(c, keys, t0=-9, t1=9): return dict(k="veil", c=c, keys=list(keys), t0=t0, t1=t1)
def beam(c, x, w, keys, t0, t1, r=0): return dict(k="beam", c=c, x=x, w=w, r=r, keys=list(keys), t0=t0, t1=t1)
HITS = dict(k="hit", t0=0, t1=.6)
def dust(s=1): return [burst("puff", 7, 0, .5, 0, 90, 110, 330, 150, 215, .95 * s, 1, 0, 60, seed=3), burst("puff", 7, 0, .5, 0, 90, 110, 330, -35, 30, .95 * s, 1, 0, 60, seed=4)]
def crown_stars(n=8): return burst("star", n, 0, .55, 0, 0, 110, 250, 195, 345, .8, 1, 0, 200, seed=6)
def glint(x, y, t0): return fx("spark", x, y, t0, t0 + .28, [HOP("s", t0, t0 + .28, 1.5), K("s", 0, 0, 0, 0, "lin"), K("r", t0, t0 + .28, 0, 90, "lin")])
def X_(cx=0, cy=24, a=-35, b=29):
    """a dark picture cut twice: four wedges fly apart. planes: nx, ny, d of every piece (three each), then where it goes"""
    import math
    def side(ang, s): n = (-math.sin(math.radians(ang)) * s, math.cos(math.radians(ang)) * s); return [round(n[0], 3), round(n[1], 3), round(n[0] * cx + n[1] * cy, 2)]
    P, M = [], []
    for sa in (1, -1):
        for sb in (1, -1): A, B = side(a, sa), side(b, sb); m = (A[0] + B[0], A[1] + B[1]); l = math.hypot(*m); P += A + B + [0, 0, -9999]; M += [m[0] / l * 460, m[1] / l * 460]
    return dict(planes=P, move=[round(v, 1) for v in M])
def strips(ang, ds):
    """parallel cuts: the strips slide along the cuts, every other one the other way"""
    import math
    n = (-math.sin(math.radians(ang)), math.cos(math.radians(ang))); e = [-9999] + list(ds) + [9999]; P, M = [], []
    for i in range(len(e) - 1): q = 1 if i % 2 else -1; u = (math.cos(math.radians(ang)) * q, math.sin(math.radians(ang)) * q); P += [n[0], n[1], e[i], -n[0], -n[1], -e[i + 1], *u, u[1] * 24 - 420]; M += [round(u[0] * 840, 1), round(u[1] * 840, 1)]      # the third plane is the end of the strip
    return dict(planes=[round(v, 3) for v in P], move=M)
def dark(cut=None, col="#120a24", t0=.03, t1=.3): return dict(on=True, col=col, t0=t0, t1=t1, **(cut or dict(planes=[], move=[])))

CUTS = []
LIFT = dict(mage=12, axe=8, hook=10, tink=4)          # their mouth is low: a bit higher, or the name covers it
SIZE = {"axe": (.8, 6), ("axe", 4): (.74, 6), ("knight", 4): (.86, 4), "blade": (.94, 8), "bow": (.86, 4), ("bow", 4): (.76, 8), "mage": (.86, 10), "hook": (.86, 2), ("hook", 4): (.8, 6), "necro": (.88, 4), ("necro", 4): (.84, 6), "tink": (.88, 2), ("tink", 3): (.82, 4), "heal": (.88, 4), ("heal", 2): (.8, 6), ("heal", 4): (.82, 6), "luck": (.86, 2), ("luck", 4): (.78, 6)}
def cut(h, n, bg, fig, front=(), back=(), body=None, inner=(), dk=None, beat=.5, hold=1.0, place=None, snd=(), trim=None, flash=.4, shake=26):
    z, dx = SIZE.get((h, n), SIZE.get(h, (.9, 0))); place = place or (dx, 126 * (1 - z) - LIFT.get(h, 0), z)          # small ones still stand on the edge of the band
    CUTS.append(dict(id=f"{h}_f{n}", beat=beat, len=round(beat + hold, 2), h=640 + 36 * (n - 2), bg=list(bg), trim=trim or {2: "#fff6e0", 3: "#ffd23f", 4: "#ffe173"}[n], place=list(place), flash=flash, shake=shake, body=SQUASH if body is None else body, back=list(back) or [HITS], fig=fig, inner=list(inner), front=list(front),
                     dark=dk or dict(on=False, col="", t0=0, t1=0, planes=[], move=[]), snd=[dict(t=t, n=q, v=v) for t, q, v in snd]))
GOLDB, SKY, CRIM, NIGHT, TEAL, LIME, ROSE, INDIGO, PLUM = ("#ffb02e", "#ffd05a", "#f08a1c"), ("#4a9af5", "#7cbcff", "#2f74cc"), ("#d8433f", "#f0685a", "#a82a34"), ("#3f2a96", "#5d43c4", "#2a1a6c"), ("#2fb8d0", "#62d8e6", "#1c8fae"), ("#a8d84a", "#c8ee74", "#7cb02e"), ("#ff8fb8", "#ffb8d4", "#e0608f"), ("#3a4ac8", "#5a70ea", "#26329a"), ("#8a3fc4", "#aa62e4", "#662a9c")
UP = lambda t0, t1, h=400, s=1.7: K("y", t0, t1, h, 0, "back", s)
DOWN = lambda t0, t1, h=420: K("y", t0, t1, 0, h, "in")

# ================================================================== ROWAN: something always falls on his head
h = "knight"
cut(h, 2, GOLDB, bef(h, 1, "body hair calm wow", calm=dict(t1=-.2), wow=dict(t0=-.2, t1=0)) + [lay("knight_f2", q, [DROP(), K("r", -.17, 0, -9, 0, "lin")], -.17, 0) for q in ("hat", "ridge")]
    + aft(h, 2, "cape wR body hat lit ridge wL", hat=[SP("r", 5, 34, 11), HOP("y", .02, .12, -16)], ridge=[SP("r", 5, 34, 11), HOP("y", .02, .12, -16)], lit=dict(t0=.12, keys=[K("a", .12, .2, .3, 1, "lin")])),
    dust() + [crown_stars(), glint(120, -30, .2)], snd=((-.2, "skill_cast", .3), (0, "hit_heavy", 1), (.02, "shield", .7), (.14, "level_up", .6)))
off = [K("y", -.3, -.1, 0, -460, "in"), K("r", -.3, -.1, 0, -50, "in")]
cut(h, 3, SKY, bef(h, 2, "cape wR body hair calm wow hat lit ridge wL", calm=dict(t1=-9), wow=dict(t0=-.32), hat=dict(keys=off, t1=-.08), lit=dict(keys=off, t1=-.08), ridge=dict(keys=off, t1=-.08)) + [lay("knight_f3", q, [DROP(-.13, 0, 420), K("r", -.13, 0, 12, 0, "lin")], -.13, 0) for q in ("hat", "ridge")]
    + aft(h, 3, "cape wR body hat lit ridge wL", hat=[SP("r", 6, 32, 9), HOP("y", .02, .13, -20)], ridge=[SP("r", 6, 32, 9), HOP("y", .02, .13, -20)], lit=dict(t0=.14, keys=[K("a", .14, .22, .2, 1, "lin")])),
    [burst("puff", 7, -.3, .3, 0, -40, 40, 170, 200, 340, .7), burst("sweat", 4, -.26, .3, 0, 0, 80, 170, 190, 350, .8)] + dust(1.15) + [crown_stars(10), glint(120, -34, .24), glint(-112, 60, .4)], hold=1.1, body=[SP("sx", .18, 28, 9), SP("sy", -.22, 28, 9)], snd=((-.3, "spin_start", .5), (0, "hit_heavy", 1), (.02, "shield", .9), (.16, "level_up", .7)))
cut(h, 4, INDIGO, bef(h, 3, "cape wR body hat lit ridge wL") + aft(h, 4, "wingL wingR wR body hat lit ridge wL", hat=[SP("r", 3, 24, 8)], ridge=[SP("r", 3, 24, 8)], lit=[K("a", .06, .2, .2, 1, "lin")]),
    [burst("feather", 16, 0, .9, 0, 10, 60, 340, 0, 360, .9, .8, 90, 200), burst("spark", 10, 0, .5, 0, 0, 90, 320, size=1.3), glint(130, -70, .3), glint(-40, -110, .46)],
    [beam("#fff6c8", 0, 150, [K("s", -.42, -.1, 0, 1, "out"), K("a", -.42, -.1, 0, .85, "out"), K("s", 0, .16, 1, 2.6, "out"), K("a", .1, .9, 1, .35, "lin")], -.42, 9), HITS], body=[K("y", -.36, 0, 0, -26, "out"), K("y", 0, .3, 0, 20, "back"), SP("sx", .1), SP("sy", -.1), WAVE("y", 6, 5)], hold=1.35, flash=.55, snd=((-.4, "heal", .7), (0, "explosion", .5), (.05, "victory", .5), (.1, "level_up", .8)))

# ================================================================== BRUNN: does everything with his head
h = "axe"
butt = [K("y", -.32, -.1, 0, -44, "out"), K("y", -.1, 0, 0, 104, "in"), K("y", .02, .2, 0, -60, "back"), K("r", -.32, -.1, 0, -10, "out"), K("r", -.1, 0, 0, 22, "in"), K("r", .02, .22, 0, -12, "back")]
cut(h, 2, TEAL, bef(h, 1, "wR body face joy beard mouthL stache hat", face=dict(t1=-.3), joy=dict(t0=-.3)) + aft(h, 2, "wR body face joy beard mouthL stache hornL hornR hat", joy=dict(t0=0, t1=.34), face=dict(t0=.34), beard=[SP("sy", -.2, 24, 8)], stache=[SP("sx", .15, 24, 8)], mouthL=[SP("s", .2, 20, 7, .3)]),
    dust(1.2) + [burst("dirt", 12, 0, .6, 0, 130, 130, 360, 190, 350, .75, .8, 260, 300), burst("star", 3, .14, .3, -90, -70, 10, 70, size=.6), burst("star", 3, .26, .3, 100, -76, 10, 70, size=.6)], body=butt + SQUASH, shake=40, snd=((-.3, "skill_cast", .3), (0, "explosion", .8), (.16, "nudge", .9), (.28, "nudge", .9), (.36, "level_up", .6)))
low = [K("y", .3, .46, 54, 0, "back", 3), SP("r", 5, 26, 9)]
cut(h, 3, LIME, bef(h, 2, "wR body face wow beard mouthL mouthO stache hornL hornR hat", face=dict(t1=-.2), wow=dict(t0=-.2), mouthL=dict(t1=-.2), mouthO=dict(t0=-.2)) + [lay("axe_f3", "hat", [K("y", -.2, 0, -420, 54, "in")], -.2, 0)]
    + aft(h, 3, "cape wR body face beard mouthO mouthL stache hat", face=dict(t0=.28), beard=[SP("sy", -.22, 24, 8)], stache=[SP("sx", .18, 24, 8)], mouthO=dict(t0=0, t1=.34, keys=[]), mouthL=dict(t0=.34, keys=[SP("s", .3, 22, 7, .34)]), hat=low, wR=[K("y", .4, .58, 270, 0, "back", 2.4), K("r", .4, .6, -50, 0)]),
    dust(1.2) + [burst("leaf", 14, 0, .7, 0, 40, 60, 330, size=.9, spin=300), crown_stars(6), glint(-30, -90, .46)], hold=1.15, body=[SP("sx", .2, 26, 8), SP("sy", -.24, 26, 8), HOP("y", .3, .5, -20)], shake=36, snd=((-.2, "skill_cast", .4), (0, "hit_heavy", 1), (.32, "unlock", .6), (.42, "level_up", .7)))
cut(h, 4, NIGHT, bef(h, 3, "cape wR body face wow beard mouthL mouthO stache hat", face=dict(t1=-.24), wow=dict(t0=-.24), mouthL=dict(t1=-.24), mouthO=dict(t0=-.24)) + aft(h, 4, "cape wR body face beard mouthL stache hornL hornR hat", hat=[SP("s", .12, 26, 8)], beard=[SP("s", .16, 24, 8)], stache=[SP("sx", .15, 24, 8)], hornL=[K("s", .06, .34, 0, 1, "back", 3)], hornR=[K("s", .1, .38, 0, 1, "back", 3)], mouthL=[SP("s", .3, 20, 6, .1)]),
    [fx("bolt", -170, 10, -.36, -.27), fx("bolt", 190, -10, -.22, -.13, [K("sx", 0, 0, -1, -1, "lin")]), fx("bolt", 0, -60, -.05, .1, [K("s", -.05, 0, 1.3, 1.5, "lin")]), burst("spark", 16, 0, .55, 0, -20, 80, 340, size=1.6), burst("flameO", 9, .28, .7, 150, 10, 10, 90, 200, 340, .8, 1, -60, 20), burst("dirt", 8, 0, .6, 0, 120, 60, 320, 190, 350, .8, 1, 260, 300)],
    [veil("#0a0c2a", [K("a", -.44, -.3, 0, .75, "lin"), K("a", 0, .5, 1, 0, "lin")]), HITS], hold=1.35, flash=.6, shake=44, body=[K("x", -.3, 0, 0, 0, "lin"), K("x", -.3, 0, 0, 5, "shake"), SP("sx", .16), SP("sy", .16)], snd=((-.36, "lightning", .5), (-.2, "lightning", .6), (0, "lightning", 1), (.02, "explosion", .7), (.3, "level_up", .8)))

# ================================================================== NYX: you only see her eyes, then it is too late
h = "blade"
def eyes_in(n, t0=-.33, mid=True): return [lay(f"blade_f{n}", "shut", (), -.42, t0)] + ([lay(f"blade_f{n}", "narrow", (), t0, t0 + .07)] if mid else []) + [lay(f"blade_f{n}", "eyes", [SP("sy", .35, 26, 14, t0 + .07)], t0 + (.07 if mid else 0), 9), glint(86, 14, -.18)]
cut(h, 2, NIGHT, aft(h, 2, "tail wR body face scarf", wR=[K("r", 0, .2, 95, 0, "back", 2.2), K("y", 0, .12, 120, 0, "out")], face=[]),
    [slash(-35, -.09, .12), slash(29, -.03, .2), burst("spark", 10, 0, .4, 0, 20, 50, 300, size=1.3)], inner=eyes_in(2), dk=dark(X_()), hold=.98, flash=.5, snd=((-.34, "skill_cast", .3), (-.08, "hit_melee", .9), (0, "hit_melee", 1), (.1, "level_up", .6)))
CL = (-46, 24, 94)
cut(h, 3, PLUM, aft(h, 3, "tail wR body face scarf", wR=[K("r", 0, .2, 95, 0, "back", 2.2), K("y", 0, .12, 120, 0, "out")], face=[]),
    [slash(-48, -.1 + i * .035, .1 + i * .035, 34, -d * .74, 24 + d * .67 - 16, "#ffe173") for i, d in enumerate((-70, 0, 70))] + [burst("spark", 12, 0, .45, 0, 20, 50, 320, size=1.4)], inner=[lay("blade_f3", "shut", (), -.42, -.3), lay("blade_f3", "eyes", [SP("sy", .5, 26, 12, -.3)], -.3, 9), glint(86, 12, -.16)],
    dk=dark(strips(-48, (-54, 16, 86)), t0=0, t1=.22), hold=1.08, flash=.5, body=[SP("sx", -.12, 26, 8), SP("sy", .14, 26, 8), HOP("r", .3, .5, -5)], snd=((-.3, "skill_cast", .3), (-.1, "hit_melee", .8), (-.05, "hit_melee", .9), (.02, "hit_heavy", .7), (.12, "level_up", .7)))
cut(h, 4, ("#6a2fb8", "#8c50dc", "#42187c"), aft(h, 4, "tail wR body face hat scarf", wR=[K("r", -.02, .26, 170, 0, "back", 1.6)], hat=[DROP(.2, .36, 260), HOP("y", .36, .46, -14), SP("r", 8, 26, 8, .36)], face=[]),
    [slash(-8, -.1, .22, 92, 0, 24, "#d08aff"), burst("smoke", 16, 0, .6, 0, 40, 60, 330, size=1.2), burst("spark", 14, 0, .55, 0, 10, 60, 340, size=1.6), glint(6, -84, .38)], inner=[lay("blade_f4", "shut", (), -.44, -.24), lay("blade_f4", "eyes", [K("s", -.24, -.1, .3, 1.15, "back", 3)], -.24, 9)], dk=dark(strips(-8, (24,)), "#0d0518", .02, .27), hold=1.35, beat=.55, flash=.6, shake=36,
    body=[SP("sx", .14, 24, 8), SP("sy", -.12, 24, 8)], snd=((-.26, "skill_cast", .5), (-.06, "hit_melee", 1), (0, "explosion", .7), (.36, "shield", .5), (.1, "level_up", .8)))

# ================================================================== FERN: aim, and the wind does the rest
h = "bow"
cut(h, 2, GOLDB, bef(h, 1, "body face aim hair wR", face=dict(t1=-.3), aim=dict(t0=-.3)) + [lay("bow_f1", "hat", [K("x", 0, .4, 0, 620, "in"), K("y", 0, .4, 0, -150, "out"), K("r", 0, .4, 0, 230, "lin")], -9, .4)]
    + aft(h, 2, "cape body wow face hair hat mask wR", wow=dict(t0=0, t1=.2), face=dict(t0=.2), hair=[SP("r", 6, 24, 8)], hat=dict(t0=.12, keys=[K("s", .12, .32, 0, 1, "back", 3)]), mask=dict(t0=.26, keys=[K("y", .26, .38, 70, 0, "back", 2.6)]), wR=[K("x", .1, .28, 300, 0, "back", 2.2), K("r", .1, .3, 40, 0)]),
    [fx("arrow", 0, 34, -.13, .12, [K("x", -.13, .12, -760, 860, "lin"), K("s", 0, 0, 1.25, 1.25, "lin")]), burst("leaf", 14, 0, .6, -40, 20, 40, 380, -40, 40, .9, 1, 0, 400), burst("puff", 8, 0, .4, -120, 40, 20, 300, -25, 25, .8)], body=[K("r", 0, .05, 0, 12, "out"), K("r", .06, .3, 0, -12, "back", 3), SP("sx", .08)], snd=((-.12, "hit_arrow", 1), (0, "spin_start", .7), (.14, "level_up", .6)))
cut(h, 3, SKY, bef(h, 2, "cape body face wow hair hat mask wR", face=dict(t1=-.26), wow=dict(t0=-.26)) + aft(h, 3, "cape earL earR body wow face hair hat wR", cape=[SP("s", .14, 22, 7)], wow=dict(t0=0, t1=.16), face=dict(t0=.16), hair=[SP("s", .14, 24, 8)], hat=[POP(.06, .26, 3.6)], wR=[K("y", .12, .3, 280, 0, "back", 2.2)]),
    [burst("leaf", 26, -.42, .44, 0, 20, 70, 330, size=1.3, spin=500, kind="in"), burst("leaf", 26, 0, .8, 0, 10, 60, 380, size=1.25, spin=400, grav=60), burst("spark", 10, .04, .5, 0, 0, 60, 280, size=1.4), glint(-70, 10, .24), glint(76, 6, .32)], hold=1.1, body=[K("r", -.36, 0, 0, 5, "shake"), SP("sx", .12), SP("sy", -.14)], snd=((-.4, "skill_cast", .6), (0, "hero_spawn", .8), (.1, "level_up", .7)))
cut(h, 4, ROSE, bef(h, 3, "cape earL earR body face wow hair hat wR", face=dict(t1=-.3), wow=dict(t0=-.3)) + [fx("sprout", 6, -92, -.34, 0, [K("s", -.34, -.18, 0, 1.3, "back", 3.6), WAVE("r", 34, 8)])]
    + aft(h, 4, "wingL wingR earL earR body wow face hair hornL hornR wR", wow=dict(t0=0, t1=.22), face=dict(t0=.22), hair=[SP("s", .14, 24, 8)], hornL=[K("s", 0, .3, .1, 1, "back", 3.6)], hornR=[K("s", .05, .35, .1, 1, "back", 3.6)], wR=[K("y", .16, .34, 280, 0, "back", 2.2)]),
    [burst("petal", 30, 0, 1.0, 0, 0, 60, 380, size=1.2, spin=300, grav=70), burst("leaf", 10, 0, .7, 0, 20, 60, 340, size=1), burst("spark", 10, .05, .5, 0, -20, 60, 300, size=1.4), rain("petal", 16, .2, 1.3, 1)], hold=1.35, body=[SP("sx", -.1, 24, 7), SP("sy", .16, 24, 7), WAVE("y", 6, 4)], snd=((-.34, "nudge", .8), (0, "hero_spawn", 1), (.04, "heal", .7), (.12, "level_up", .8)))

# ================================================================== PIP: no spell does what he expects
h = "mage"
hop = [SP("r", 6, 22, 7), HOP("y", 0, .3, -40)]
jump = [HOP("y", 0, .34, -70), HOP("r", 0, .34, -16), SP("r", 4, 30, 10, .34)]
flat = [K("sy", 0, .3, .35, 1, "back", 3.4), K("sx", 0, .3, 1.25, 1, "back", 3)]      # `under` is the far brim of the hat: always the same keys as `hat`
suck = burst("spark", 16, -.42, .42, 149, -27, 16, 200, size=1.1, kind="in", flat=1)
cut(h, 2, TEAL, bef(h, 1, "under body cast hair hat wR", wR=[K("r", -.35, 0, 0, 5, "shake"), K("s", -.35, 0, 1, 1.06, "lin")]) + aft(h, 2, "cape under body wow face beard mouthO mouthL stache brows hat wR", wow=dict(t0=0, t1=.5, keys=[K("y", 0, 0, -7, -7, "lin"), K("s", 0, .16, 0, 1, "back", 3)]), face=dict(t0=.5), brows=[K("y", 0, .16, 0, -22, "back"), K("y", .5, .56, 0, 22, "back")], mouthO=dict(t0=0, t1=.5, keys=[K("y", 0, 0, 8, 8, "lin"), POP(.02, .18)]), mouthL=dict(t0=.5, keys=[SP("s", .3, 28, 9, .5)]), hat=jump, under=jump, wR=[K("r", 0, .22, -20, 0)]),
    [suck, glint(149, -27, -.2), burst("puff", 20, 0, .4, 0, 20, 90, 380, size=1.7), burst("star", 6, 0, .5, 0, 20, 90, 360, size=.9)], hold=1.26, body=[K("x", -.35, 0, 0, 5, "shake"), SP("sx", .1, 26, 8), SP("sy", -.12, 26, 8), SP("sx", -.05, 30, 10, .5), SP("sy", .06, 30, 10, .5)], snd=((-.42, "skill_cast", .7), (0, "explosion", .9), (.5, "unlock", .5), (.52, "level_up", .5)))
cut(h, 3, ("#f0a030", "#ffc45c", "#d07c1a"), bef(h, 2, "cape under body face shut beard mouthL stache brows hat wR", face=dict(t1=-.3), shut=dict(t0=-.3)) + aft(h, 3, "cape under body wow face beard mouthO mouthL stache brows hat wL wR", wow=dict(t0=0, t1=.42, keys=[K("y", 0, 0, -7, -7, "lin")]), face=dict(t0=.42), brows=[K("y", 0, .1, 0, -20, "back"), K("y", .42, .48, 0, 20, "back")], beard=[SP("sy", -.2, 26, 8)], stache=[SP("sx", .2, 26, 8)], mouthO=dict(t0=0, t1=.42, keys=[K("y", 0, 0, 8, 8, "lin")]), mouthL=dict(t0=.42, keys=[SP("s", .3, 28, 9, .42)]), hat=flat, under=flat, wL=dict(t0=.4, keys=[POP(.4, .22, 3), WAVE("y", 7, 5)])),
    [fx("book", 4, -118, -.24, .42, [K("y", -.24, 0, -420, 0, "in"), K("r", -.24, 0, -80, 8, "lin"), K("x", 0, .42, 0, 420, "lin"), HOP("y", 0, .42, -170), K("r", 0, .42, 0, 400, "lin"), K("s", 0, 0, 1.35, 1.35, "lin")]), crown_stars(9), burst("star", 6, .1, .6, 0, -60, 40, 160, 180, 360, .7), burst("spark", 12, .4, .5, 0, 0, 60, 300, size=1.3)], hold=1.25, body=[SP("sx", .2, 26, 8), SP("sy", -.26, 26, 8), HOP("y", .4, .56, -14)], shake=32, snd=((-.24, "skill_cast", .4), (0, "hit_heavy", 1), (.42, "unlock", .6), (.44, "level_up", .7)))
cut(h, 4, ("#1b1f6a", "#343cab", "#10133f"), bef(h, 3, "cape under body face wow beard mouthL mouthO stache brows hat wL wR", face=dict(t1=-.3), wow=dict(t0=-.3), mouthL=dict(t1=-.3), mouthO=dict(t0=-.3), t1=-.03) + aft(h, 4, "cape under body face beard mouthL stache brows hat wR", hat=hop, under=hop, beard=[SP("s", .2, 22, 7)], stache=[SP("sx", .2, 22, 7)], mouthL=[SP("s", .3, 22, 7, .1)]),
    [burst("spark", 30, -.45, .43, 133, -33, 10, 360, size=1.5, kind="in", flat=1), fx("spark", 133, -33, -.12, .02, [K("s", -.12, 0, 0, 6, "in"), K("r", -.12, .02, 0, 120, "lin")]), burst("star", 14, 0, .8, 0, 10, 60, 390, size=1.1), burst("spark", 24, 0, .8, 0, 10, 60, 420, size=1.7), rain("snow", 14, .2, 1.6, .5)],
    [veil("#04051c", [K("a", -.4, -.05, 0, .9, "in"), K("a", 0, .2, 1, 0, "out")]), HITS], hold=1.4, beat=.55, flash=.6, body=[K("s", -.26, -.03, 1, .04, "in3"), K("x", -.26, -.03, 0, 133, "in3"), K("y", -.26, -.03, 0, -33, "in3"), K("s", -.001, .26, 1, 25, "back", 2.4), K("x", -.001, .1, 0, -133, "out"), K("y", -.001, .1, 0, 33, "out"), WAVE("y", 5, 4)], snd=((-.44, "skill_cast", .8), (-.2, "spin_start", .7), (0, "explosion", 1), (.1, "victory", .5), (.2, "level_up", .8)))

# ================================================================== BO: the sea gives, the sea falls on you
h = "hook"
cut(h, 2, ("#ff9a4a", "#ffbe7a", "#e0742c"), bef(h, 1, "tail body face wow hat wR", face=dict(t1=-.3), wow=dict(t0=-.3), t1=.03) + aft(h, 2, "body wow face beard mouthO mouthL stache hat wR", t0=.03, wow=dict(t0=.03, t1=.56), face=dict(t0=.56), beard=[], stache=[], hat=[SP("sy", .2, 22, 7, .12)], mouthO=dict(t0=0, t1=.56, keys=[]), mouthL=dict(t0=.56, keys=[SP("s", .3, 26, 8, .56)]), wR=[K("y", .3, .48, 270, 0, "back", 2.4), K("r", .3, .5, -50, 0)]),
    [fx("wave", -20, 0, -.4, .4, [K("y", -.4, -.04, 330, -70, "out"), K("y", .08, .38, 0, 440, "in"), K("x", -.4, .4, 80, -80, "lin"), K("s", 0, 0, 1.15, 1.15, "lin")]), burst("drop", 20, .06, .6, 0, 0, 70, 330, 190, 350, .9, 1, 320, 40), fx("fish", 10, -112, .16, .9, [WAVE("r", 32, 24), K("y", .16, .28, -160, 0, "in"), HOP("y", .3, .46, -30), HOP("y", .46, .62, -24), HOP("y", .66, .9, -120), K("x", .66, .9, 0, 330, "lin"), K("s", 0, 0, 1.1, 1.1, "lin")]), burst("drop", 5, .5, .4, 30, 96, 10, 220, -30, 0, .7, 1, 200, 0)], body=[HOP("y", -.3, .1, -14), SP("sx", .1, 24, 8, .1), SP("sy", -.12, 24, 8, .1)], hold=1.3, flash=0, shake=16, snd=((-.4, "wall_hit", .5), (-.05, "enemy_die", .4), (.28, "nudge", .7), (.56, "unlock", .5), (.4, "level_up", .6)))
cut(h, 3, CRIM, bef(h, 2, "body face wow beard mouthL mouthO stache hat wR", face=dict(t1=-.2), wow=dict(t0=-.2), mouthL=dict(t1=-.2), mouthO=dict(t0=-.2)) + aft(h, 3, "cape body wow face beard mouthO mouthL stache hat wR", wow=dict(t0=0, t1=.4), face=dict(t0=.4), beard=[SP("sy", -.24, 24, 8)], stache=[SP("sx", .24, 24, 8)], mouthO=dict(t0=0, t1=.4, keys=[]), mouthL=dict(t0=.4, keys=[SP("s", .3, 26, 8, .4)]), hat=[POP(.2, .24, 3.6)], wR=[K("y", .38, .56, 300, 0, "back", 2.4), K("r", .38, .58, -40, 0)]),
    [fx("anchor", 0, -250, -.2, .4, [K("y", -.2, 0, -460, 0, "in"), K("x", .03, .4, 0, 460, "in"), HOP("y", .03, .4, -110), K("r", .03, .4, 0, 130, "lin")])] + dust(1.2) + [crown_stars(9), burst("star", 6, .12, .5, 0, -70, 30, 150, 180, 360, .6), glint(10, -86, .44)], hold=1.2, body=[SP("sx", .26, 24, 8), SP("sy", -.34, 24, 8)], shake=44, snd=((-.2, "skill_cast", .4), (0, "hit_heavy", 1), (.02, "wall_hit", .8), (.24, "unlock", .5), (.42, "level_up", .7)))
cut(h, 4, ("#5a3fd0", "#7a62f0", "#3c2898"), bef(h, 3, "cape body face wow beard mouthL mouthO stache hat wR", face=dict(t1=-.32), wow=dict(t0=-.32), mouthL=dict(t1=-.32), mouthO=dict(t0=-.32), t1=-.01) + aft(h, 4, "tentL tentR body face beard hornL hornM hornR hat wR", face=dict(t0=0), beard=[SP("sy", .3, 20, 6, .1)], hat=[], hornL=[POP(.16, .2, 3.6)], hornM=[POP(.23, .2, 3.6)], hornR=[POP(.3, .2, 3.6)], wR=[K("y", .24, .42, 300, 0, "back", 2.4), K("r", .24, .44, -40, 0)]),
    [fx("tentacle", -120, -20, -.44, .02, [K("y", -.44, -.2, 420, 0, "back", 1.4), K("y", -.18, 0, 0, 460, "in"), WAVE("r", 18, 5), K("sx", 0, 0, 1.1, 1.1, "lin")]), fx("tentacle", 130, 0, -.38, .02, [K("y", -.38, -.17, 420, 0, "back", 1.4), K("y", -.17, 0, 0, 460, "in"), WAVE("r", 18, 5, 1), K("sx", 0, 0, -1.1, -1.1, "lin")]), rise("bubble", 16, -.3, .8, .9), burst("drop", 24, 0, .7, 0, 110, 50, 400, 205, 335, 1.1, 1, 360, 40), burst("bubble", 12, .05, .8, 0, 60, 60, 330, 190, 350, .9, 1, -60, 0), burst("smoke", 10, 0, .6, 0, 110, 80, 330, 180, 360, 1.1)],
    body=[DOWN(-.17, -.01), K("y", 0, .24, 0, -420, "back", 1.8), K("r", -.17, -.01, 0, 8, "in"), K("r", 0, .2, 0, -8, "back"), SP("sx", -.1, 22, 7, .1), SP("sy", .14, 22, 7, .1), WAVE("y", 5, 4)], hold=1.4, beat=.55, shake=30, snd=((-.42, "enemy_die", .5), (-.16, "wall_hit", .7), (0, "explosion", .8), (.24, "level_up", .8)))

# ================================================================== MORROW: enjoys being dead
h = "necro"
LOL = [HOP("y", .5 + i * .11, .61 + i * .11, -9) for i in range(4)]
cut(h, 2, ("#3a9a72", "#5cc094", "#266e50"), aft(h, 2, "body eyes joy grin hornL hornR skull wL wR", eyes=dict(t0=0, t1=.46), joy=dict(t0=.46), skull=LOL, wL=[], grin=[SP("s", .3, 24, 7)], wR=[K("y", .3, .5, 300, 0, "back", 2.6), K("r", .3, .52, -40, 0)]),
    [burst("bone", 10, 0, .7, 0, 60, 60, 330, 190, 350, .9, 1, 240, 400), burst("flameG", 8, 0, .5, 0, 60, 60, 280, 180, 360, .8, 1, -60, 20), glint(134, -80, .5)], inner=[lay("necro_f1", "wL", [WAVE("r", 9, 9), K("a", -.46, -.36, 0, 1, "lin")], -.46, 9, piv=(-124, 0)), lay("necro_f1", "shut", (), -.34, -.22), lay("necro_f1", "eyes", [SP("sy", .5, 26, 12, -.22)], -.22, 9), lay("necro_f1", "grin", [K("s", -.12, -.02, 0, 1, "back", 3)], -.12, 9, piv=(4, 70))],
    dk=dark(None, "#0b1420", 0, .1), hold=1.15, flash=.3, body=[SP("sx", .1, 26, 8), SP("sy", -.12, 26, 8)] + [HOP("y", .5 + i * .11, .61 + i * .11, -5) for i in range(4)], snd=((-.24, "skill_cast", .4), (0, "hero_spawn", .8), (.16, "nudge", .8), (.28, "nudge", .8), (.4, "level_up", .6)))
cut(h, 3, ("#3a4a9c", "#5468c4", "#283470"), bef(h, 2, "body eyes shut grin hornL hornR skull wL wR", eyes=dict(t1=-.3), shut=dict(t0=-.3), t1=-.03) + aft(h, 3, "cape body eyes grin skull hat wL wR", t0=0, hat=[DROP(.26, .42, 300), K("r", .42, .44, 20, 20, "lin"), K("r", .62, .74, 0, -20, "back", 3), SP("r", 12, 26, 7, .42)], grin=dict(t0=.7, keys=[POP(.7, .16)]), wL=[POP(.12, .24, 3), WAVE("y", 7, 5)], skull=[], wR=[K("y", .16, .36, 300, 0, "back", 2.4)]),
    [burst("dirt", 18, -.32, .5, 0, 126, 30, 260, 200, 340, 1, 1, 260, 300), burst("dirt", 16, 0, .6, 0, 126, 40, 330, 200, 340, 1.1, 1, 300, 300, seed=8), burst("flameG", 14, 0, .6, 0, 110, 50, 300, 190, 350, 1.2, 1, -80, 20), burst("bone", 6, 0, .7, 0, 110, 50, 330, 200, 340, .9, 1, 260, 400), glint(16, -70, .74)], hold=1.3,
    body=[DOWN(-.3, -.04), K("y", 0, .22, 0, -420, "back", 1.8), K("r", -.3, -.04, 0, -6, "in"), K("r", 0, .2, 0, 6, "back"), SP("sx", -.1, 22, 8, .1), SP("sy", .12, 22, 8, .1)], snd=((-.3, "wall_hit", .5), (0, "explosion", .8), (.42, "shield", .5), (.7, "coin", .5), (.3, "level_up", .7)))
cut(h, 4, ("#6a1230", "#94224a", "#420a1e"), bef(h, 3, "cape body eyes grin skull hat wL wR") + aft(h, 4, "cape wR body eyes grin hornL hornR skull hat wL", hornL=[K("s", .02, .28, 0, 1, "back", 3.2)], hornR=[K("s", .06, .32, 0, 1, "back", 3.2)], hat=[SP("s", .2, 24, 8)], grin=[SP("s", .4, 22, 6)], wL=[POP(.1, .24, 3), WAVE("y", 7, 5)], skull=[HOP("y", .5 + i * .1, .6 + i * .1, -9) for i in range(5)], wR=[K("r", 0, .28, 180, 0, "back", 1.7)]),
    [rise("flameG", 26, -.42, .7, 1.9), burst("flameG", 16, 0, .7, 0, 60, 60, 360, size=1.4, grav=-90, spin=20), slash(-14, .02, .3, 74, 0, 24, "#5affa8"), burst("bone", 12, 0, .8, 0, 60, 60, 380, size=1, grav=200, spin=400), glint(10, -84, .5)],
    [veil("#10040c", [K("a", -.4, -.1, 0, .6, "lin"), K("a", 0, .6, 1, 0, "lin")]), HITS], hold=1.4, beat=.55, shake=40, flash=.55, body=[K("x", -.36, 0, 0, 5, "shake"), SP("sx", .16, 24, 7), SP("sy", .1, 24, 7), WAVE("y", 5, 3)], snd=((-.42, "skill_cast", .8), (0, "explosion", 1), (.04, "hit_melee", .9), (.2, "level_up", .8)))

# ================================================================== OTTO: it was supposed to do that
h = "tink"
cut(h, 2, SKY, bef(h, 1, "gear hairB body face joy hat wR", face=dict(t1=-.3), joy=dict(t0=-.3), gear=[K("r", -.5, 0, 0, 500, "in")], wR=[K("r", -.3, -.16, 0, -26, "out"), K("r", -.12, 0, 0, 60, "in")])
    + [lay("tink_f1", "hairB", [K("s", 0, .08, 1, 1.18, "back", 3), SP("r", 6, 40, 7)], 0, .48), lay("tink_f1", "soot", (), 0, .22), lay("tink_f1", "sootBlink", (), .22, .28), lay("tink_f1", "soot", (), .28, .36), lay("tink_f1", "sootBlink", (), .36, .42), lay("tink_f1", "soot", (), .42, .48)]
    + aft(h, 2, "gear hairB body face hat wR", t0=.48, gear=[POP(.48), K("r", 0, 3, 0, 320, "lin")], hairB=[], hat=[K("y", .48, .62, -120, 0, "in"), SP("sy", -.2, 26, 9, .62)], wR=[K("y", .52, .7, 270, 0, "back", 2.4), K("r", .52, .72, -50, 0)]),
    [burst("bolts,gear", 6, -.3, .3, 0, 0, 80, 200, 180, 360, .7, 1, 60, 500), burst("smoke", 18, 0, .5, 0, 20, 60, 380, size=1.8), burst("flameO", 10, 0, .35, 0, 20, 40, 260, size=1.3, spin=0), burst("bolts,gear,star", 14, 0, .7, 0, 10, 60, 390, size=.9, grav=200, spin=600), burst("smoke", 5, .12, .6, 0, -60, 20, 120, 230, 310, .7, 1, -90), burst("puff", 10, .48, .35, 0, 20, 80, 260, size=1)], hold=1.4,
    body=[K("x", -.3, 0, 0, 6, "shake"), SP("sx", .14, 26, 8), SP("sy", -.14, 26, 8), SP("sx", -.12, 26, 8, .48), SP("sy", .14, 26, 8, .48)], shake=46, flash=.5, snd=((-.3, "reel_tick", .8), (-.15, "reel_tick", .8), (0, "explosion", 1), (.5, "unlock", .6), (.52, "level_up", .6)))
hop3 = lambda p, amp: [HOP(p, .0, .28, amp), HOP(p, .28, .46, amp * .42), HOP(p, .46, .58, amp * .16)]
cut(h, 3, LIME, bef(h, 2, "gear hairB body face wow hat wR", face=dict(t1=-.26), wow=dict(t0=-.26), hat=[K("y", -.26, -.02, 0, -8, "shake"), HOP("y", -.26, 0, -10)]) + aft(h, 3, "gear hairB body wow face mouthL stache", wow=dict(t0=0, t1=.3), face=dict(t0=.3), mouthL=dict(t0=.3, keys=[POP(.3)]), stache=[K("sx", .06, .3, 0, 1, "back", 4), SP("sx", .2, 24, 7, .3)], hairB=[SP("s", .14, 26, 8)])
    + [fx("spring", 4, -56, 0, .58, [K("sy", 0, 0, 0, 0, "lin"), *hop3("sy", -.95), K("sx", 0, 0, .9, .9, "lin")])] + aft(h, 3, "hat wR", hat=[*hop3("y", -190), SP("r", 9, 22, 5), SP("sy", -.2, 26, 9, .58)], wR=[K("y", .3, .48, 270, 0, "back", 2.4), K("r", .3, .5, -50, 0)]),
    [burst("puff", 8, -.26, .5, -80, 0, 10, 220, 150, 210, .8), burst("puff", 8, -.26, .5, 80, 0, 10, 220, -30, 30, .8, seed=5), burst("gear,bolts", 14, 0, .8, 0, 0, 60, 380, size=1, grav=180, spin=500), burst("puff", 8, 0, .4, 0, -40, 40, 200, 190, 350, 1), glint(30, -100, .62)], hold=1.25, body=[K("x", -.26, 0, 0, 5, "shake"), SP("sx", .14, 26, 8), SP("sy", -.18, 26, 8)], snd=((-.26, "reel_tick", .8), (-.13, "reel_tick", .8), (0, "nudge", 1), (.28, "nudge", .7), (.58, "shield", .5), (.2, "level_up", .7)))
clamp_ = lambda sd: [K("x", -.2, 0, sd * 420, 0, "in"), SP("x", sd * 14, 40, 12)]
toast = lambda *more: [K("y", .16, .36, 230, 0, "back", 2.6), *more]
cut(h, 4, ("#c7303c", "#e85a5a", "#96202e"), bef(h, 3, "gear hairB body face wow mouthL stache hat wR", face=dict(t1=-.22), wow=dict(t0=-.22), mouthL=dict(t1=-.22), t1=0) + [lay("tink_f4", "shellL", clamp_(-1), -.2, 0), lay("tink_f4", "shellR", clamp_(1), -.2, 0)]
    + aft(h, 4, "gear hairB body joy face hat shellL shellR grille wR", gear=[POP(.4, .2, 3), K("r", 0, 3, 0, 320, "lin")], hairB=toast(), body=toast(), joy=dict(t0=.16, t1=.62, keys=toast()), face=dict(t0=.62), hat=[*toast(), DROP(.36, .54, 260), K("a", .36, .37, 0, 1, "lin"), SP("sy", -.25, 26, 8, .54)], shellL=[SP("x", -14, 40, 12), HOP("y", .16, .28, 12)], shellR=[SP("x", 14, 40, 12), HOP("y", .16, .28, 12)], grille=[POP(.04, .16, 3), K("a", .1, .3, .4, 1, "lin")], wR=[K("y", .34, .52, 270, 0, "back", 2.4), K("r", .34, .54, -50, 0)]),
    [burst("spark", 14, 0, .4, 0, 70, 30, 320, size=1.5), burst("bolts,gear", 16, 0, .8, 0, 60, 60, 390, size=1.1, grav=200, spin=600), burst("puff", 7, .16, .5, -90, 60, 20, 220, 160, 230, 1), burst("puff", 7, .16, .5, 90, 60, 20, 220, -50, 20, 1, seed=5), burst("star", 6, .54, .4, 6, -90, 20, 120, 180, 360, .7), glint(6, -104, .6)], hold=1.45, shake=44, flash=.45, body=[SP("sx", -.1, 30, 9), SP("sy", .08, 30, 9), HOP("y", .16, .4, -12)], snd=((-.2, "spin_start", .7), (0, "hit_heavy", 1), (.02, "shield", .9), (.18, "nudge", 1), (.54, "coin", .8), (.4, "level_up", .8)))

# ================================================================== MIRA: blessed, a little too much
h = "heal"
cut(h, 2, ROSE, bef(h, 1, "back body face pray hair wL wR", face=dict(t1=-.34), pray=dict(t0=-.34)) + aft(h, 2, "cape back body wow joy hair hat wL wR", wow=dict(t0=0, t1=.36), joy=dict(t0=.36), back=[SP("s", .1)], hat=[K("s", 0, .2, .1, 1.7, "out"), K("s", .24, .38, 1, .588, "back", 3.6), WAVE("r", 26, 2)], wL=[POP(.3, .22, 3), WAVE("y", 7, 5)]),
    [burst("spark", 16, -.4, .4, 0, 0, 30, 260, size=1.2, kind="in"), burst("plus,star", 14, 0, .7, 0, 0, 60, 350, size=.9, grav=-40, spin=60), burst("puff", 8, .24, .35, 0, -90, 40, 170, 180, 360, .8), glint(10, -140, .42)], hold=1.15, body=[SP("sx", .1), SP("sy", -.12), SP("sy", -.1, 28, 9, .36)], snd=((-.4, "heal", .7), (0, "hero_spawn", .7), (.24, "nudge", .9), (.36, "level_up", .6)))
cut(h, 3, SKY, bef(h, 2, "cape back body face wow hair hat wL wR", face=dict(t1=-.2), wow=dict(t0=-.2)) + aft(h, 3, "halo back body wow joy hair hat", halo=[K("y", -.36, .06, 400, 0, "back", 1.4), K("r", -.36, 2.4, -40, 90, "lin"), SP("s", .16, 24, 8)], wow=dict(t0=0, t1=.32), joy=dict(t0=.32), back=[SP("s", .1)], hat=[POP(.04, .24, 3.4)])
    + [fx("shades", 6, 25, .18, 9, [DROP(.18, .32, 320), SP("r", 9, 26, 7, .32), HOP("y", .33, .43, -10), K("r", 0, 0, -4, -4, "lin")])] + aft(h, 3, "wL wR", wL=[POP(.3, .22, 3), WAVE("y", 7, 5)]),
    [burst("spark", 14, 0, .6, 0, 0, 110, 370, size=1.6), burst("star", 8, 0, .6, 0, 0, 110, 340, size=.9), glint(-34, 14, .42), glint(44, 8, .54)], [lay("heal_f3", "halo", [K("y", -.36, .06, 400, 0, "back", 1.4), K("r", -.36, 2.4, -40, 90, "lin")], -.36, 0), HITS], hold=1.25, body=[SP("sx", .1), SP("sy", -.12), HOP("r", .5, .7, 5)], snd=((-.36, "skill_cast", .5), (0, "heal", 1), (.32, "shield", .6), (.44, "coin", .6), (.36, "level_up", .7)))
cut(h, 4, ("#6aa8ff", "#9cc8ff", "#4a82dc"), bef(h, 3, "halo back body face wow hair hat wL wR", face=dict(t1=-.24), wow=dict(t0=-.24)) + [lay("heal_f4", "hat", [DROP(-.3, 0, 420), WAVE("sy", 40, .8), WAVE("r", 20, 16)], -.3, 0, piv=(6, -112))] + aft(h, 4, "wingL wingR back body wow wink hair hat wL wR", wow=dict(t0=0, t1=.3), wink=dict(t0=.3), back=[SP("s", .1)], hat=dict(piv=(6, -112), keys=[SP("r", 20, 24, 6), HOP("y", 0, .14, 34), WAVE("y", 6, 4)]), wL=[POP(.3, .22, 3), WAVE("y", 7, 5)]),
    [burst("feather", 24, 0, 1.0, 0, 10, 60, 390, size=1, grav=90, spin=200), burst("spark", 14, 0, .6, 0, -10, 70, 360, size=1.6), burst("plus", 7, .1, .8, 0, 20, 60, 320, size=.8, grav=-60, spin=40), rain("feather", 9, .3, 1.6, .8), glint(54, 12, .36)],
    [beam("#fffbe0", 0, 170, [K("s", -.44, -.1, 0, 1, "out"), K("a", -.44, -.1, 0, .85, "out"), K("s", 0, .2, 1, 3, "out"), K("a", .1, 1, 1, .4, "lin")], -.44, 9), HITS], hold=1.4, flash=.5, body=[K("y", -.3, 0, 0, -10, "out"), SP("sx", .1), SP("sy", -.12), WAVE("y", 6, 6)], snd=((-.44, "heal", .8), (0, "shield", .7), (.02, "victory", .5), (.1, "level_up", .8)))

# ================================================================== JINX: never the same trick twice
h = "luck"
spin_ = [K("sx", 0, 0, 0, 0, "lin"), WAVE("sx", 30, 1, 1.57)]
cut(h, 2, ("#2f9a5a", "#50c07c", "#1e7040"), bef(h, 1, "back body face wow hair hat wL wR", face=dict(t1=-.3), wow=dict(t0=-.3)) + aft(h, 2, "back body wink face hair hat wL wR", wink=dict(t0=0, t1=.62), face=dict(t0=.62), back=[SP("s", .1)], hat=[HOP("y", .1, .4, -80), HOP("r", .1, .4, 30), SP("sy", -.2, 26, 9, .4)], wL=[POP(.16, .22, 3), HOP("y", .3, .6, -60)]),
    [fx("cardback", 0, 10, -.36, .3, [K("sx", 0, 0, 0, 0, "lin"), WAVE("sx", 21, 1, 1.57), K("s", -.36, -.1, .2, 1.75, "back", 2), K("y", .06, .3, 0, 460, "in"), K("r", .06, .3, 0, 40, "in"), K("y", -.36, -.1, -260, 0, "out")]), burst("card,cardS", 16, 0, .75, 0, 10, 60, 380, size=.9, grav=120, spin=500), burst("star", 6, 0, .5, 0, 0, 60, 320, size=.8), glint(56, 10, .36)], hold=1.15, body=[K("sx", -.05, 0, 1, .1, "lin"), K("sx", 0, .16, 1, 10, "back", 2.4), SP("sy", .1)], snd=((-.36, "card_show", .8), (-.18, "card_show", .8), (0, "card_pick", 1), (.42, "coin", .6), (.12, "level_up", .6)))
cut(h, 3, ("#e8a02c", "#ffc658", "#c47c14"), bef(h, 2, "back body face wow hair hat wL wR", face=dict(t1=-.3), wow=dict(t0=-.3)) + aft(h, 3, "cape back body wow joy hair hat wL wR", wow=dict(t0=0, t1=.3), joy=dict(t0=.3), back=[SP("s", .1)], hat=[POP(.14, .24, 3.6)], wL=[POP(.3, .22, 3), HOP("y", .45, .75, -60)]),
    [fx("die", 0, 20, -.36, .36, [K("x", -.36, 0, -520, 0, "out"), K("r", -.36, 0, -540, 0, "out"), HOP("y", -.36, -.18, -90), HOP("y", -.18, 0, -40), K("s", 0, 0, 1.25, 1.25, "lin"), SP("s", .2, 26, 12), K("x", .1, .36, 0, 520, "in"), HOP("y", .1, .36, -120), K("r", .1, .36, 0, 360, "in")]), burst("coin", 16, .02, .8, 0, 20, 60, 370, size=.9, grav=220, spin=400), rain("coin", 7, .1, 1.3, .8), burst("star", 8, 0, .5, 0, 0, 80, 330, size=.9)], [HITS, rain("coin", 26, .1, 1.3, .9)], hold=1.25, body=[SP("sx", .14, 26, 8), SP("sy", -.16, 26, 8), HOP("y", .3, .48, -16), HOP("y", .5, .66, -12)], snd=((-.36, "reel_tick", .9), (-.18, "reel_tick", .9), (0, "hit_heavy", .8), (.06, "coin", 1), (.3, "jackpot", .6), (.2, "level_up", .6)))
cut(h, 4, ("#7a3fc4", "#9a62e4", "#58289a"), bef(h, 3, "cape back body face joy hair hat wL wR", face=dict(t1=-.44), joy=dict(t0=-.44), t1=-.14) + [fx("spring", 0, 128, 0, 9, [K("sy", 0, 0, 0, 0, "lin"), SP("sy", .9, 15, 3.4), K("sx", 0, 0, 1.7, 1.7, "lin")])]
    + aft(h, 4, "back body joy wink hair hat wL wR", joy=dict(t0=0, t1=.8), wink=dict(t0=.8), back=[SP("s", .1)], hat=[SP("r", -16, 15, 3.2), SP("sy", .16, 15, 3.4)], wL=[POP(.3, .22, 3), WAVE("r", 9, 14)]),
    [fx("note", -120, 20, -.36, -.06, [POP(-.36, .12), K("y", -.36, -.06, 0, -50, "lin")]), fx("note", 110, -10, -.24, 0, [POP(-.24, .12), K("y", -.24, 0, 0, -50, "lin")]), burst("puff", 10, 0, .4, 0, 110, 60, 330, 190, 350, 1.1), burst("confA,confB,confC", 40, 0, 1.0, 0, 90, 50, 420, 205, 335, 1, 1, 300, 700), rain("confA,confB,confC", 34, .15, 1.5, 1), burst("card,cardS,star", 9, 0, .8, 0, 60, 60, 380, 200, 340, .8, 1, 200, 400)], hold=1.5, beat=.58,
    body=[DOWN(-.36, -.16), K("y", 0, .1, 0, -420, "out"), SP("y", -96, 15, 3.4, .06), SP("r", 6, 11, 2.6, .06), SP("sx", -.08, 15, 3.4), SP("sy", .1, 15, 3.4)], shake=24, snd=((-.4, "reel_tick", .7), (-.28, "reel_tick", .7), (-.16, "reel_tick", .7), (0, "nudge", 1), (.02, "jackpot", .7), (.3, "level_up", .8)))

assert len(CUTS) == 30 and {c["id"] for c in CUTS} == {f"{h}_f{n}" for h in FORMS for n in (2, 3, 4)}
