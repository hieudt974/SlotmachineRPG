"""The seven bosses, seen from the front, after the user's attack sheets in Concept/Boss_v02.

The points are pixels of the first pose of each sheet, cut out and enlarged 3 times; at() turns them into drawing units, feet at (0, 0).
Every boss has key poses of its own (KEYS): a weapon held with two hands moves as ONE piece with both fists on its handle, so no hand can slip off.
"""
from rig import *
from thorn import at, xy, sym

STEP = 2.7                                                          # the poses of rig.py are made for small units
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def stage(p, body, shw, back="", lean=.7):
    """shadow, what stays on the ground, and the body with its lean and squash"""
    k = 1 - min(.35, -p.y * STEP / 400) if p.y < 0 else 1
    return (f'<ellipse cx="0" cy="0" rx="{shw * k:.0f}" ry="{shw * .19 * k:.0f}" fill="#1d2a38" opacity=".28"/>' + back
            + f'<g transform="translate({p.x * STEP:.1f} {p.y * STEP:.1f}) rotate({p.lean * lean:.1f}) scale({1 + (p.sx - 1) * .7:.3f} {1 + (p.sy - 1) * .7:.3f})">{body}</g>')
def ex(p, k, d=0): return (p.ex or {}).get(k, d)

# ------------------------------------------------------------------ shapes
def half(m, cx, *q, t=.5): return C(*m(*q, *[(2 * cx - x, y) for x, y in reversed(q[1:-1])], *([(2 * cx - q[-1][0], q[-1][1])] if abs(q[-1][0] - cx) > 1 else [])), t=t)
def spiky(m, q, left=99, lo=-.07, up=.15, cx=None):
    """fur, manes, feathers: q goes clockwise valley, tip, valley, tip ... valley. The upper edge of a spike bulges, the lower one is hollow, so
    all of them sweep upwards. left: how many spikes stand on the left side; cx: only the left half is given, the right one mirrors it.
    Returns the outline and the darker lower facet of each spike"""
    e = [(lo, up)[i % 2] if i // 2 < left else (up, lo)[i % 2] for i in range(len(q) - 1)]; tips = [(q[i], q[i - 1] if i // 2 < left else q[i + 1], q[i + 1] if i // 2 < left else q[i - 1]) for i in range(1, len(q), 2)]
    if cx is not None: q = list(q) + [(2 * cx - x, y) for x, y in reversed(q)]; e = e + [0] + e[::-1]; tips = tips + [tuple((2 * cx - x, y) for x, y in t) for t in tips]
    u = m(*q); d = "M%.1f,%.1f" % u[0]
    for a, b, k in zip(u, u[1:], e): d += f" Q{(a[0] + b[0]) / 2 + (b[1] - a[1]) * k:.1f},{(a[1] + b[1]) / 2 - (b[0] - a[0]) * k:.1f} {b[0]:.1f},{b[1]:.1f}"
    f = [m(t, a, lerp(a, b, .62)) for t, a, b in tips]; return d + "Z", "".join(F(f"M{t[0]:.1f},{t[1]:.1f} L{a[0]:.1f},{a[1]:.1f} L{c[0]:.1f},{c[1]:.1f}Z", "@") for t, a, c in f)
def fur(m, q, col, st, sh, sw=11, inner="", **k): d, f = spiky(m, q, **k); return S(d, col, st, sw, (0, 0), col, f.replace("@", sh) + inner)
def eyes(p, inn, out, h, col, hi, rim, sw=13, brow=0):
    """angry glowing eyes without pupils, the light sits near the nose"""
    op = {"mad": .84, "wow": 1.18, "blink": 0}.get(p.eye, 1); (a, b), (c, d) = inn, out; mx, n = (a + c) / 2, h * op
    if not op: return sym(L(f"M{a},{b + h * .35:.1f} Q{mx},{b + h * .7:.1f} {c},{d + h * .55:.1f}", rim, sw * .8))
    e = f"M{a},{b} L{c},{d} C{c + (c - a) * .1:.1f},{d + n * .55:.1f} {c - (c - a) * .18:.1f},{b + n * .8:.1f} {mx},{b + n * .8:.1f} C{a + (c - a) * .18:.1f},{b + n * .8:.1f} {a},{b + n * .5:.1f} {a},{b}Z"
    return sym(L(e, rim, sw) + F(e, col) + clip(e, around(F(e, hi), a + (c - a) * .4, b + n * .3, 0, .74, .62)) + (L(f"M{a - 3},{b - brow * .55:.1f} L{c + 5},{d - brow * .55:.1f}", rim, brow) if brow else ""))
def limb(x0, y0, cx, cy, x1, y1, col, st, w, sh=None, cuff=None, at_=.7):
    """sleeve from the shoulder over the elbow to the hand; cuff: list of (colour, outline, width) bands from the elbow to the hand"""
    d = f"M{x0:.1f},{y0:.1f} Q{cx:.1f},{cy:.1f} {x1:.1f},{y1:.1f}"; s = L(d, st, w + 19) + L(d, sh or dark(col, .78), w) + g(L(d, col, w * .74), -w * .09, -w * .1)
    for i, (c, cs, cw) in enumerate(cuff or ()):
        t = at_ + i * .13; x, y = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1; dx, dy = (1 - t) * (cx - x0) + t * (x1 - cx), (1 - t) * (cy - y0) + t * (y1 - cy)
        s += g(S(f"M{-w * .5 - 10},{-cw / 2} Q0,{-cw / 2 + 11} {w * .5 + 10},{-cw / 2} L{w * .5 + 10},{cw / 2} Q0,{cw / 2 + 11} {-w * .5 - 10},{cw / 2}Z", c, cs, 8, (-6, -4)), x, y, 1, math.degrees(math.atan2(dy, dx)) - 90)
    return s
def grip(c, st, back=None, r=1):
    """a fist around a handle that runs up and down: the back of the hand on the left, four fingers one above the other come around it"""
    s = S(C((-31, -18), (-16, -31), (14, -31), (31, -20), (33, 2), (30, 21), (14, 32), (-14, 32), (-31, 19), (-34, 0)), c, st, 9, (-4, -5), inner=F(R(-60, -50, 56, 100, 0), back) if back else "")
    return g(s + L("M2,-15 H27 M4,1 H29 M2,17 H26", st, 5.5), 0, 0, r)
def fist(c, st, r=1, back=None):
    """a closed hand that hangs, seen from the front"""
    s = S(C((-33, -14), (-16, -31), (16, -31), (34, -12), (34, 14), (18, 31), (-18, 31), (-35, 14)), c, st, 9, (-5, -6), inner=F(R(-60, -60, 120, 58, 0), back) if back else "")
    return g(s + L("M-12,29 V8 M9,30 V8", st, 5.5), 0, 0, r)
def kcrown(w, h, gem, st="#5a3208"):
    """a crown seen a little from above: far points behind, the band in front; (0, 0) = middle of its lower edge"""
    far = S(P((-w * .86, -h * .55), (-w * .8, -h * .93), (-w * .42, -h * .72), (0, -h * 1.12), (w * .42, -h * .72), (w * .8, -h * .93), (w * .86, -h * .55), (w * .7, -h * .3), (-w * .7, -h * .3)), "#d9861c", st, 9, (0, 0), "#d9861c")
    d = f"M{-w},{-h * .96:.1f} L{-w * .5:.1f},{-h * .52:.1f} L0,{-h * .84:.1f} L{w * .5:.1f},{-h * .52:.1f} L{w},{-h * .96:.1f} L{w * .9:.1f},{-h * .1:.1f} Q0,{h * .16:.1f} {-w * .9:.1f},{-h * .1:.1f}Z"
    q = h * .24; return far + S(d, "#ffc42e", st, 10, (0, 0), "#ffc42e", F(P((w * .42, -h * 1.2), (w * 1.2, -h * 1.2), (w * 1.2, h * .3), (w * .52, h * .3)), "#ec9d20") + F(P((-w * .86, -h), (-w * .66, -h), (-w * .6, h * .2), (-w * .78, h * .2)), "#ffe58a")) + g(diamond(q, gem), 0, -h * .38)
def diamond(q, c, st=None): return S(P((0, -q * 1.12), (q, 0), (0, q * 1.12), (-q, 0)), c, st or line(c), 6, (0, 0), c, F(P((0, -q * 1.12), (-q, 0), (0, 0)), lite(c, .55)) + F(P((q, 0), (0, q * 1.12), (0, 0)), dark(c, .75)))
def alert(x, y, k=1): return "".join(g(S("M-7,-30 L-12,-74 Q0,-82 12,-74 L7,-30 Q0,-25 -7,-30Z", "#ffc42e", "#6b3a10", 7, (-3, 0)), x, y, k * s_, a) for a, s_ in ((8, 1), (42, .95), (74, .8)))
def splash(c, st, w=190, h=110, k=1.0, op=None):
    """what a blow on the ground throws up, both sides of the weapon"""
    q = [(0, -.02), (.3, -.05), (.44, -.36), (.52, -.2), (.76, -1), (.74, -.42), (1.08, -.74), (.92, -.24), (1.2, -.14), (.94, .08), (0, .17)]; r = [(x * w * k, y * h * k) for x, y in q]; d = P(*r, *[(-x, y) for x, y in reversed(r[1:-1])]); i = P(*[(x * .82, y * .72 + 3) for x, y in r], *[(-x * .82, y * .72 + 3) for x, y in reversed(r[1:-1])])
    return g(S(d, c, st, 8, (0, 0), c, F(i, "#ffffff")), 0, 0, op=op)
def arc(r, a0, a1, w, col, li="#ffffff", op=1):
    """trail of a swing, thick where it ends; degrees, 0 = up, clockwise"""
    return g(smear(r - w, r, a0, a1, col, 1) + smear(r - w * .62, r - w * .2, a0 + (a1 - a0) * .25, a1 - (a1 - a0) * .03, li, .9), op=op)
def stones(c, st, k, out=1): return "".join(g(S(P((-13, 6), (-8, -10), (6, -12), (14, 2), (6, 10)), c, st, 6, (-3, -4)), x * out * (1 + .16 * k), y - 34 * math.sin(math.pi * min(1, .25 + .3 * k)), s_, 40 * k + x) for x, y, s_ in ((-168, -28, 1), (-120, -4, .8), (128, -8, 1), (186, -34, .8)))
def puffs(k): return "".join(g(S(cloud(26, 20, 7), "#e9dcc2", "#8d7a5e", 6, (-4, -5)), x * (1 + .12 * k), y, s_ * (1 - .1 * k), op=max(0, 1 - .25 * k)) for x, y, s_ in ((-150, -14, 1), (152, -12, 1.1), (-196, -34, .7), (200, -36, .7)))

# ------------------------------------------------------------------ clips
def clips(keys, attack, skill, hit, ms):
    """keys: name -> fields of the pose. attack, skill: names of the frames; a number after the name (hit2) is the age of the blow, `~` shakes"""
    def make(names, clip):
        o = []
        for i, n in enumerate(names):
            shake = n.endswith("~"); n = n.rstrip("~"); k = n.rstrip("0123456789"); age = int(n[len(k):] or 0); f = dict(keys[k]); e = dict(f.pop("ex", {}), age=age, key=k)
            if shake: f["x"] = f.get("x", 0) + (1.3 if i % 2 else -1.3)
            f.setdefault("eye", "mad"); o.append(Pose(clip=clip, t=i / len(names), ex=e, **f))
        return o
    return dict(atk=lambda: make(attack, "attack"), skill=(lambda: make(skill, "skill"), len(skill), hit, ms))


# ================================================================== King Gorrum: two hands on a frost hammer
k_ = at(490, 1235, .56)
KI = "#15142c"
def frost_hammer(hl, pommel=128, down=False):
    lo, hi = "#7f86a6", "#f2f3fb"; lo, hi = (hi, lo) if down else (lo, hi)
    s = S(R(-10, -hl + 30, 20, hl + pommel - 40, 6), "#b5662c", "#3d1c0c", 8, (-5, 0)) + S(R(-17, -hl + 48, 34, 44, 8), "#ffc42e", "#5a3208", 8, (-7, 0)) + S(E(0, pommel, 21), "#ffc42e", "#5a3208", 8, (-4, -5))
    box = S(P((-98, -32), (-78, -58), (78, -58), (98, -32), (98, 32), (78, 58), (-78, 58), (-98, 32)), "#c9cde0", KI, 11, (0, 0), "#c9cde0", F(R(-110, -70, 220, 34, 0), hi) + F(R(-110, 32, 220, 40, 0), lo))
    band = lambda x: S(P((x - 17, -40), (x - 13, -64), (x + 13, -64), (x + 17, -40), (x + 17, 40), (x + 13, 64), (x - 13, 64), (x - 17, 40)), "#ffc42e", "#5a3208", 8, (0, 0), "#ffc42e", F(R(x - 30, 34, 60, 40, 0), "#ec9d20" if not down else "#ffe58a") + F(R(x - 30, -70, 60, 32, 0), "#ffe58a" if not down else "#ec9d20"))
    return s + g(box + band(-58) + band(58) + g(diamond(24, "#2f8dff", "#123a86"), 0, 0), 0, -hl)
KING = dict(mid=(-14, -160), rot=67, sep=74, hl=190, pom=52)
def king_legs(p):
    o = ""
    for f, q in ((p.fL, False), (p.fR, True)):
        o += g(g(S("M" + xy((222, 1050), m=k_) + " L" + xy((425, 1050), (400, 1175), (225, 1175), m=k_) + "Z", "#2b3a74", KI, 10, (-6, 0))
                 + S("M" + xy((188, 1222), m=k_) + " C" + xy((178, 1150), (230, 1125), (288, 1125), m=k_) + " C" + xy((352, 1125), (392, 1165), (384, 1222), m=k_) + " Q" + xy((288, 1246), (188, 1222), m=k_) + "Z", "#9a5230", KI, 10, (-7, -8)), flip=q), f[0] * 2.4, f[1] * 2.2)
    return o
def king_head(p):
    m = k_; X = lambda x, y: m((x, y))[0]
    s = S(half(m, 490, (490, 500), (360, 520), (328, 610), (345, 700), (420, 750), (490, 760)), "#26305e", KI, 10, (0, 0)) + sym(S(E(*X(334, 632), 13, 19), "#b06a3e", KI, 8, (-3, -4)))
    s += clip(half(m, 490, (490, 540), (385, 560), (362, 640), (400, 730), (490, 740)), F(R(-90, -420, 180, 200, 0), "#b06a3e") + sym(F("M0,-350 L-80,-390 V-318 L-14,-322Z", "#1b1d3c")))
    s += eyes(p, (15, -329), (60, -343), 25, "#35c8ff", "#eafdff", "#1b1d3c", 9)
    y = {"wow": -8, "mad": 3}.get(p.eye, 0); br = "M" + xy((470, 624), m=m) + " Q" + xy((432, 586), (366, 576), m=m); s += g(sym(L(br, KI, 33) + L(br, "#ffffff", 19)), 0, y)
    o = 13 * p.mouth
    beard = "M" + xy((352, 690), m=m) + " C" + xy((330, 780), (352, 850), (412, 892), m=m) + " L" + xy((420, 862), m=m) + " Q" + xy((448, 915), (490, 945), m=m) + " Q" + xy((532, 915), (560, 862), m=m) + " L" + xy((568, 892), m=m) + " C" + xy((628, 850), (650, 780), (628, 690), m=m) + "Z"
    s += g(S(beard, "#ffffff", KI, 10, (-7, -9), "#c9cde8", L("M" + xy((445, 800), m=m) + " Q" + xy((448, 840), (462, 868), m=m) + " M" + xy((530, 790), m=m) + " Q" + xy((534, 830), (524, 858), m=m), "#c9cde8", 7)), 0, o)
    ms = C(*m((490, 690), (455, 660), (405, 656), (352, 680), (318, 728), (362, 740), (420, 738), (468, 722)), t=.6); ms2 = C(*[(-x, y_) for x, y_ in m((490, 690), (455, 660), (405, 656), (352, 680), (318, 728), (362, 740), (420, 738), (468, 722))], t=.6)
    s += g(union([ms, ms2], "#ffffff", KI, 7.5, (-3, -7), "#c9cde8"), 0, -o * .35)
    return s + S(E(*X(490, 655), 19, 17), "#cf8450", KI, 7, (-4, -5)) + g(kcrown(84, 108, "#2f8dff"), *X(490, 580))
def king_body(p):
    m = k_
    s = S(half(m, 490, (490, 730), (300, 735), (190, 800), (168, 900), (196, 1010), (212, 1070), (490, 1085), t=.42), "#35509e", KI, 11, (-12, -12), "#26305e")
    s += S("M" + xy((198, 1035), m=m) + " L" + xy((782, 1035), (796, 1092), (590, 1098), (490, 1156), (390, 1098), (184, 1092), m=m) + "Z", "#ffffff", KI, 10, (-5, -8), "#c9cde8")
    s += S("M" + xy((196, 975), m=m) + " Q" + xy((490, 1030), (784, 975), m=m) + " L" + xy((790, 1030), m=m) + " Q" + xy((490, 1088), (190, 1030), m=m) + "Z", "#ffc42e", "#5a3208", 9, (0, -8), "#e2951d")
    x, y = m((490, 1030))[0]; return s + g(S(P((-37, -24), (0, -37), (37, -24), (33, 12), (0, 40), (-33, 12)), "#ffc42e", "#5a3208", 9, (-4, -6), "#e2951d") + diamond(18, "#38b6ff", "#123a86"), x, y)
def king(p):
    m = k_; cape = S("M" + xy((215, 770), m=m) + " C" + xy((130, 880), (85, 960), (52, 1040), m=m) + " Q" + xy((62, 1100), (98, 1122), m=m) + " Q" + xy((112, 1070), (150, 1066), m=m) + " Q" + xy((195, 1072), (218, 1110), m=m) + " L" + xy((330, 1100), (330, 770), m=m) + "Z", "#1c2358", KI, 11, (0, 0), "#1c2358",
                     F("M" + xy((215, 760), m=m) + " C" + xy((110, 880), (60, 960), (30, 1040), m=m) + " L" + xy((98, 1140), m=m) + " C" + xy((110, 1010), (160, 900), (260, 830), m=m) + "Z", "#4257dc"))
    x0, y0 = m((250, 800))[0]; b = around(cape, x0, y0, p.lag * .5) + around(g(cape, flip=True), -x0, y0, p.lag * .5)
    b += fur(m, [(250, 850), (108, 800), (140, 722), (72, 696), (165, 618), (118, 560), (250, 552), (222, 482), (350, 520)], "#ffffff", KI, "#c9cde8", cx=490)
    b += king_body(p)
    k = dict(KING, **{a: v for a, v in (p.ex or {}).items() if a in KING}); mx, my = k["mid"]; rot = k["rot"] + p.R[2] * .35; mx += p.R[0] * 1.6; my += p.R[1] * 1.6; a = math.radians(rot)
    # the two fists on the handle: (0, +sep) and (0, -sep) of the turned hammer. The one nearer to each side belongs to that arm
    hands = [(mx - math.sin(a) * q * k["sep"], my + math.cos(a) * q * k["sep"]) for q in (1, -1)]
    head = around(king_head(p), 0, -260, p.lag * .3); arms = ""
    for (hx_, hy_), q in zip(hands, (-1, 1)):
        x0, y0 = q * 122, -238; up = max(0, min(1, (-hy_ - 230) / 120)); cx, cy = q * (182 + 62 * up) + (hx_ - q * 60) * .12 * (1 - up), (y0 + hy_) / 2 + 26 - 60 * up
        if ex(p, "key") == "hit": cx, cy = q * 116, hy_ - 12
        arms += limb(x0, y0, cx, cy, hx_, hy_, "#35509e", KI, 52, "#26305e", [("#ffc42e", "#5a3208", 32)], .6) + S(E(x0 - q * 2, y0 - 12, 39), "#ffffff", KI, 9, (-4, -5), "#c9cde8") + S(E(x0 - q * 2, y0 - 12, 27), "#ffc42e", "#5a3208", 7, (-6, -7), "#e2951d", F(E(x0 - q * 2 - 10, y0 - 22, 8, 6), "#fff3b8"))
    ham = g(frost_hammer(k["hl"], k["sep"] + k["pom"], abs((rot + 180) % 360) < 60), mx, my, 1, rot) + "".join(g(grip("#4a93ea", KI), hx_, hy_, 1, rot, q) for (hx_, hy_), q in zip(hands, (False, True)))
    key, age = ex(p, "key", ""), ex(p, "age"); fx = ""
    if key == "top": b = g(arc(330, -104, 66, 74, "#2fa8ff"), 10, -300, op=.95) + b
    if key == "hit" and age < 3: fx = splash("#4fc3ff", "#1762c4", 218, 120, (1, 1.1, .8)[age], (1, .95, .6)[age])
    b += head + arms + ham
    return stage(p, b + (alert(120, -470) if key == "coil" and p.clip == "skill" else ""), 190, king_legs(p)) + (g(fx, p.x * STEP, 6) if fx else "")
KING_KEYS = dict(coil=dict(sx=1.08, sy=.9, lean=-3, lag=5, ex=dict(mid=(-20, -150), rot=58)),
                 lift=dict(y=-2, sx=.98, sy=1.03, lean=-4, lag=8, mouth=.4, ex=dict(mid=(-2, -250), rot=40, sep=60)),
                 top=dict(y=-7, sx=.93, sy=1.1, lean=-3, lag=9, eye="wow", mouth=1, ex=dict(mid=(8, -462), rot=14, sep=33, hl=150, pom=30)),
                 hit=dict(sx=1.14, sy=.88, lag=-14, mouth=.8, ex=dict(mid=(0, -146), rot=180, sep=27, hl=98, pom=6)),
                 back=dict(sx=1.03, sy=.97, lean=-1, lag=6, eye="n", ex=dict(mid=(-8, -160), rot=104, sep=64, hl=180)),
                 end=dict(lag=3, eye="n", ex=dict(mid=(-13, -160), rot=74)))


# ================================================================== Redthorn Boar: small, all mane and mallet
b_ = at(400, 1110, .69)
BI, HIDE, HIDES, FACE_ = "#260d16", "#43303f", "#2d1f2e", "#f6c9a0"
def barrel(hl, pommel=112, down=False):
    s = S(R(-11, -hl + 40, 22, hl + pommel - 46, 7), "#d99b45", "#4a220c", 8, (-6, 0), "#a8682a") + S(E(0, pommel, 20), "#ffc42e", "#5a3208", 8, (-4, -5), "#e2951d")
    d = "M-88,-60 Q0,-76 88,-60 Q98,0 88,60 Q0,76 -88,60 Q-98,0 -88,-60Z"; hoop = lambda x: S(f"M{x - 15},-74 Q{x - 15 + (6 if x > 0 else -6)},0 {x - 15},74 H{x + 15} Q{x + 15 + (6 if x > 0 else -6)},0 {x + 15},-74Z", "#dfe5ee", BI, 6, (0, 0), "#dfe5ee", F(R(x - 40, 26 if not down else -90, 80, 64, 0), "#97a3ba"))
    return s + g(S(d, "#bd6f2c", BI, 11, (0, 0), "#bd6f2c", F(R(-120, 30 if not down else -90, 240, 60, 0), "#8f4c1e") + L("M-44,-30 H36 M-30,10 H40", "#9a5522", 5) + hoop(-60) + hoop(60)) + S(E(0, -8 if not down else 8, 14), "#ffc42e", "#5a3208", 6, (-3, -4), "#e2951d"), 0, -hl)
BOAR = dict(mid=(15, -106), rot=64, sep=62, hl=176, pom=48)
def boar_legs(p):
    o = ""
    for f, q in ((p.fL, False), (p.fR, True)):
        o += g(g(S("M" + xy((228, 1000), m=b_) + " L" + xy((388, 1000), (384, 1100), m=b_) + " Q" + xy((306, 1124), (232, 1100), m=b_) + "Z", HIDE, BI, 10, (0, 0), HIDE, F(R(-140, -34, 140, 60, 0), "#6b3a30") + F(R(-140, -34, 140, 9, 0), "#8a4e3c")), flip=q), f[0] * 2.4, f[1] * 2.2)
    return o
def boar_head(p):
    m = b_; X = lambda x, y: m((x, y))[0]
    s = sym(S(C(*m((168, 724), (225, 738), (275, 770), (275, 825), (240, 828), (200, 790))), "#6b3a30", BI, 10, (0, 0), "#6b3a30", F(C(*m((195, 748), (240, 768), (262, 800), (235, 808))), "#a85a4c")))
    d = half(m, 400, (400, 670), (300, 685), (262, 760), (270, 830), (325, 886), (400, 900))
    s += S(d, FACE_, BI, 10, (0, 0), "#e0a27c", F(d, FACE_) + F("M" + xy((270, 905), m=m) + " Q" + xy((400, 880), (545, 800), m=m) + " V0 H-120Z", "#e6ac86")
           + F("M" + xy((240, 660), m=m) + " H110 V%.1f" % X(0, 790)[1] + " Q" + xy((470, 830), (400, 800), m=m) + " Q" + xy((330, 830), (240, 790), m=m) + "Z", "#3a1a1c") + F("M" + xy((290, 700), m=m) + " L" + xy((400, 772), (510, 700), (400, 660), m=m) + "Z", "#7d3a2c"))
    s += eyes(p, (17, X(0, 768)[1]), (72, X(0, 732)[1]), 40, "#ffc93a", "#fffbe2", "#3a1a1c", 8, 13)
    if p.mouth > .3:                                                # one small open mouth below the snout, no teeth to go wrong
        h = 5 + 8 * p.mouth; s += S(E(0, X(0, 884)[1] + 3, 19, h), "#7c2030", BI, 6, (0, 0), "#7c2030", F(E(0, X(0, 884)[1] + 3 + h * .7, 13, h * .55), "#ff7d86"))
    s += g(S(E(0, 0, 43, 31), "#ffd9b5", BI, 7, (0, -6), "#eab08a") + sym(F(E(-15, 0, 6.5, 10), "#8a2f2a")), *X(400, 838 - 6 * p.mouth))
    band = S("M" + xy((250, 672), m=m) + " Q" + xy((400, 742), (550, 672), m=m) + " L" + xy((546, 712), m=m) + " Q" + xy((400, 782), (254, 712), m=m) + "Z", "#ffc42e", BI, 9, (0, -8), "#e2951d")
    cr = "M" + xy((282, 690), m=m) + " L" + xy((290, 548), m=m) + " Q" + xy((332, 632), (378, 634), m=m) + " L" + xy((400, 606), (422, 634), m=m) + " Q" + xy((468, 632), (510, 548), m=m) + " L" + xy((518, 690), m=m) + " Q" + xy((400, 738), (282, 690), m=m) + "Z"
    return s + band + S(cr, "#ffc42e", BI, 10, (0, 0), "#ffc42e", F(P(*m((470, 500), (560, 500), (560, 740), (462, 740))), "#ec9d20") + F(P(*m((296, 560), (322, 600), (328, 740), (304, 740))), "#ffe58a")) + g(diamond(14, "#e8343c", "#6b0f1d"), *X(400, 682))
def boar(p):
    m = b_; cape = fur(m, [(262, 850), (48, 985), (118, 990), (142, 1062), (250, 1040)], "#b3263a", BI, "#8a1a34", lo=.04, up=.02, cx=400)
    b = around(cape, 0, -160, p.lag * .35)
    k_m = 1 + abs(p.lag) * .003 + .05 * p.mouth; mane = [(240, 930), (104, 892), (168, 812), (54, 818), (148, 712), (28, 694), (166, 604), (74, 536), (228, 530), (158, 420), (322, 490), (282, 350), (446, 478), (486, 384), (530, 520), (622, 490), (592, 610), (704, 628), (628, 706), (716, 772), (620, 806), (668, 890), (560, 930)]
    mane = [q if i % 2 == 0 else (400 + (q[0] - 400) * k_m, 700 + (q[1] - 700) * k_m) for i, q in enumerate(mane)]
    b += around(fur(m, mane, "#e23440", BI, "#ad1f33", left=6), 0, -230, p.lag * .3)
    b += S(half(m, 400, (400, 850), (290, 862), (238, 940), (246, 1035), (400, 1060)), HIDE, BI, 10, (-8, -6), HIDES)
    b += S("M" + xy((236, 968), m=m) + " L" + xy((326, 996), m=m) + " Q" + xy((400, 948), (474, 996), m=m) + " L" + xy((564, 968), (566, 1016), (474, 1050), m=m) + " Q" + xy((400, 998), (326, 1050), m=m) + " L" + xy((234, 1016), m=m) + "Z", "#ffc42e", BI, 9, (0, -8), "#e2951d")
    b += S("M" + xy((290, 870), m=m) + " Q" + xy((400, 930), (510, 870), m=m) + " Q" + xy((480, 960), (400, 962), m=m) + " Q" + xy((320, 960), (290, 870), m=m) + "Z", "#c3262f", BI, 8, (-4, -6), "#8a1a34")
    k = dict(BOAR, **{a: v for a, v in (p.ex or {}).items() if a in BOAR}); mx, my = k["mid"]; rot = k["rot"] + p.R[2] * .35; mx += p.R[0] * 1.6; my += p.R[1] * 1.6; a = math.radians(rot)
    hands = [(mx - math.sin(a) * q * k["sep"], my + math.cos(a) * q * k["sep"]) for q in (1, -1)]; arms = ""
    for (hx_, hy_), q in zip(hands, (-1, 1)):
        x0, y0 = q * 98, -142; up = max(0, min(1, (-hy_ - 180) / 160)); cx, cy = q * (138 + 72 * up), (y0 + hy_) / 2 + 18 - 40 * up
        if ex(p, "key") == "hit": cx, cy = q * 104, hy_ + 2
        arms += limb(x0, y0, cx, cy, hx_, hy_, HIDE, BI, 42, HIDES, [("#ffc42e", BI, 24)], .56) + g(S("M-36,16 C-40,-14 -20,-34 4,-32 C28,-30 38,-8 34,16 Q0,4 -36,16Z", "#ffc42e", BI, 9, (-5, -6), "#e2951d"), x0, y0 - 2, 1, q * 14)
    mal = g(barrel(k["hl"], k["sep"] + k["pom"], abs((rot + 180) % 360) < 60), mx, my, 1, rot) + "".join(g(grip(FACE_, BI, "#6b3a30", .9), hx_, hy_, 1, rot, q) for (hx_, hy_), q in zip(hands, (False, True)))
    key, age = ex(p, "key", ""), ex(p, "age"); fx = ""
    if key == "top" and age < 2: b = g(arc(338, -70, 84, 66, "#ffc94a"), 0, -230, op=.95) + b
    b += around(boar_head(p), 0, -170, p.lag * .3) + arms + mal
    if key == "hit" and age < 3: fx = splash("#ffb52e", "#c4640c", 205, 120, (1, 1.1, .8)[age], (1, .95, .6)[age])
    if key == "hit" and age > 0: fx += puffs(age - 1) + stones("#6d5344", BI, age)
    return stage(p, b + (alert(108, -430) if key == "coil" and p.clip == "skill" else ""), 172, boar_legs(p)) + (g(fx, p.x * STEP, 6) if fx else "")
BOAR_KEYS = dict(coil=dict(sx=1.1, sy=.88, lean=-4, lag=6, ex=dict(mid=(8, -100), rot=54)),
                 lift=dict(y=-4, sx=.97, sy=1.05, lean=-5, lag=9, mouth=.5, ex=dict(mid=(0, -338), rot=-6, sep=34, hl=150, pom=26)),
                 top=dict(y=-15, sx=.93, sy=1.1, lean=-3, lag=11, eye="wow", mouth=1, fL=(-4, -7, 0), fR=(4, -9, 0), ex=dict(mid=(0, -398), rot=-12, sep=29, hl=146, pom=26)),
                 hit=dict(sx=1.16, sy=.86, lag=-15, mouth=.4, ex=dict(mid=(0, -112), rot=180, sep=23, hl=66, pom=6)),
                 back=dict(sx=1.03, sy=.97, lag=6, eye="n", ex=dict(mid=(6, -112), rot=100, sep=54, hl=166)),
                 end=dict(lag=3, eye="n", ex=dict(mid=(14, -106), rot=71)))


# ================================================================== Gnash the Maw: crocodile captain with an anchor on a chain
g_ = at(480, 1115, .56)
GI, GR, GRS, GRL = "#101a1c", "#34a344", "#1f7a37", "#5cc353"
CO, COS = "#3466d8", "#2346a4"
def ship_anchor():
    """hangs from the fist at (0, 0), points up like every weapon"""
    link = lambda y: L(f"M0,{y} v-13", GI, 25) + L(f"M0,{y} v-13", "#aab1c8", 13) + L(f"M0,{y - 2} v-9", GI, 3.5)
    fl = "M-13,-88 L-13,-160 C-46,-154 -62,-134 -66,-104 L-88,-98 C-96,-150 -64,-206 0,-222 C64,-206 96,-150 88,-98 L66,-104 C62,-134 46,-154 13,-160 L13,-88Z"
    return link(28) + link(-26) + link(-46) + S(fl, "#b9bfd6", GI, 11, (-9, -6), "#868da8", F("M-88,-98 C-96,-150 -64,-206 0,-222 L0,-204 C-52,-190 -76,-148 -72,-100Z", "#e3e6f2")) + S(R(-37, -88, 74, 24, 11), "#b9bfd6", GI, 9, (-4, -6), "#868da8")
def gnash_legs(p):
    o = ""
    for f, q in ((p.fL, False), (p.fR, True)):
        o += g(g(S("M" + xy((236, 975), m=g_) + " L" + xy((440, 975), (428, 1095), m=g_) + " Q" + xy((325, 1124), (226, 1095), m=g_) + "Z", "#75493a", GI, 11, (-8, -10), "#51302a", L("M" + xy((240, 1050), m=g_) + " Q" + xy((300, 1062), (350, 1048), m=g_), "#51302a", 7)), flip=q), f[0] * 2.4, f[1] * 2.2)
    return o
def gnash_hat():
    m = g_; d = "M" + xy((480, 448), m=m) + " C" + xy((405, 448), (355, 488), (340, 535), m=m) + " L" + xy((312, 492), (222, 552), m=m) + " C" + xy((262, 618), (380, 652), (480, 662), m=m) + " C" + xy((580, 652), (698, 618), (738, 552), m=m) + " L" + xy((648, 492), (620, 535), m=m) + " C" + xy((605, 488), (555, 448), (480, 448), m=m) + "Z"
    t = "M" + xy((240, 560), m=m) + " L" + xy((312, 512), m=m) + " C" + xy((345, 580), (415, 618), (480, 636), m=m) + " C" + xy((545, 618), (615, 580), (648, 512), m=m) + " L" + xy((720, 560), m=m)
    x, y = m((480, 550))[0]; sk = S(C((0, -25), (22, -20), (30, 0), (19, 14), (17, 26), (-17, 26), (-19, 14), (-30, 0), (-22, -20)), "#ffffff", GI, 6, (-2, -3), "#cfd6e8") + sym(F(E(11, 0, 7.5, 8), "#1c2a5c")) + F(P((0, 8), (4, 14), (-4, 14)), "#1c2a5c") + L("M-6,20 V26 M6,20 V26", "#1c2a5c", 3)
    return S(d, CO, GI, 11, (-8, -8), COS, F(t.replace("M", "M", 1) + " L200,-200 L-200,-200Z", COS)) + clip(d, L(t, "#6b3a10", 25) + L(t, "#ffc42e", 14)) + L(d, GI, 11) + g(sk, x, y)
def gnash_head(p):
    m = g_; X = lambda x, y: m((x, y))[0]; o = 52 * p.mouth
    s = S(half(m, 480, (480, 590), (368, 610), (334, 700), (340, 800), (392, 862), (480, 872)), GR, GI, 11, (-8, -8), GRS)
    if o > 3: s += S(P(*m((362, 800), (598, 800)), (62, -122 + o), (-62, -122 + o)), "#7a1b2c", GI, 8, (0, 0), "#7a1b2c", F(E(0, -126 + o, 38, 20), "#ff7d86"))
    jaw = "M" + xy((344, 776), m=m) + " Q" + xy((346, 912), (420, 916), m=m) + " L" + xy((540, 916), m=m) + " Q" + xy((614, 912), (616, 776), m=m) + " Q" + xy((590, 836), (480, 836), m=m) + " Q" + xy((370, 836), (344, 776), m=m) + "Z"
    low = S(jaw, "#ffc04a", GI, 10, (0, -9), "#d98f2a")
    s += g(low + (sym(S(P((30, -158), (46, -158), (38, -180)), "#ffffff", GI, 5, (0, 0), "#ffffff")) if o > 20 else ""), 0, o)
    s += "".join(S(P((x - w, y), (x + w, y), (x, y + h)), "#ffffff", GI, 5, (0, 0), "#ffffff") for x, w, y, h in ((-53, 13, -176, 42), (53, 13, -176, 42), (-19, 12, -166, 29), (19, 12, -166, 29)))      # four clear teeth, no more
    s += S(half(m, 480, (480, 706), (415, 718), (370, 762), (368, 806), (420, 822), (480, 826)), GRL, GI, 9, (-6, -8), GR, sym(F(E(27, -194, 7, 9), GI)))
    s += eyes(p, (15, X(0, 700)[1]), (68, X(0, 652)[1]), 35, "#ffd23f", "#fffbe2", GI, 11)
    return s
def gnash_mohawk(p): return fur(g_, [(260, 560), (182, 362), (322, 432), (298, 272), (412, 372), (468, 196), (532, 386), (590, 322), (610, 540)], "#e8394a", GI, "#a81f35", left=3)
def gnash(p):
    m = g_; back = fur(m, [(300, 1040), (150, 1010), (178, 918), (62, 884), (128, 786), (34, 706), (156, 654), (92, 536), (300, 520)], GR, GI, GRS, cx=480)
    b = around(back, 0, -120, p.lag * .3)
    b += S(half(m, 480, (480, 660), (310, 672), (222, 770), (222, 930), (282, 1025), (480, 1045)), CO, GI, 11, (-10, -10), COS,
           F(P(*m((392, 800), (568, 800), (590, 1080), (370, 1080))), "#75493a") + F(P(*m((380, 925), (580, 925), (584, 985), (376, 985))), "#b02a3c") + F(P(*m((200, 960), (384, 960), (384, 992), (200, 992))) + P(*m((576, 960), (760, 960), (760, 992), (576, 992))), "#ffc42e")
           + L("M" + xy((392, 820), m=m) + " L" + xy((372, 1060), m=m) + " M" + xy((568, 820), m=m) + " L" + xy((588, 1060), m=m), GI, 8))
    b += "".join(S(E(*m((x, y))[0], 12), "#ffc42e", "#5a3208", 6, (-3, -4), "#e2951d") for x, y in ((346, 925), (614, 925))) + S(E(*m((480, 955))[0], 21), "#ffc42e", "#5a3208", 8, (-4, -5), "#e2951d", F(E(*m((480, 955))[0], 8), "#7a1b2c"))
    lx, ly = -140 + p.L[0] * STEP, -108 + p.L[1] * STEP; rx, ry = ex(p, "hand", (178, -132)); rx += p.R[0] * STEP; ry += p.R[1] * STEP; rot = ex(p, "rot", 150) + p.R[2] * .5
    def arm(q, hx_, hy_):
        x0, y0 = q * 128, -222; up = max(0, min(1, (-hy_ - 180) / 160)); cx, cy = (x0 + hx_) / 2 + q * (62 - 24 * up), (y0 + hy_) / 2 + 26 * up
        ep = S(R(-46, -4, 20, 34, 8) + R(-22, 0, 20, 36, 8) + R(2, 0, 20, 36, 8) + R(26, -4, 20, 34, 8), "#ffc42e", "#5a3208", 7, (-4, -4), "#e2951d") + S(C((-50, 2), (-34, -26), (0, -34), (34, -26), (50, 2), (0, 12)), "#ffc42e", "#5a3208", 8, (-5, -7), "#e2951d", F(E(-14, -18, 13, 6), "#fff3b8"))
        return limb(x0, y0, cx, cy, hx_, hy_, CO, GI, 66, COS, [("#ffffff", GI, 18), ("#ffc42e", "#5a3208", 24)], .55), g(ep, x0 - q * 2, y0 - 20, .92, q * 9)
    (al, el), (ar, er) = arm(-1, lx, ly), arm(1, rx, ry); key, age = ex(p, "key", ""), ex(p, "age"); raised = ry < -230
    head = around(gnash_mohawk(p) + gnash_head(p) + gnash_hat(), 0, -120, p.lag * .3, 1.12, 1.08)
    fx = g(arc(330, -52, rot - 6, 84, "#7fb6ea"), 60, -150, op=(.95, .6)[age]) if key == "hit" and age < 2 else ""
    weapon = g(ship_anchor(), rx, ry, 1, rot) + g(grip("#6cc52f", GI), rx, ry, 1.02, rot, True)
    b = fx + b + (ar + er + al + el + head + g(fist("#6cc52f", GI, 1.06), lx, ly, 1, p.L[2] * .4) if raised else al + ar + el + er + head + g(fist("#6cc52f", GI, 1.06), lx, ly, 1, p.L[2] * .4)) + weapon
    return stage(p, b + (alert(120, -470) if key == "coil" and p.clip == "skill" else ""), 180, gnash_legs(p))
GNASH_KEYS = dict(coil=dict(x=-4, sx=1.08, sy=.9, lean=-5, lag=6, L=(6, -2, 0), ex=dict(hand=(196, -150), rot=118)),
                  top=dict(x=-6, y=-3, sx=.95, sy=1.07, lean=-9, lag=12, eye="wow", mouth=.5, L=(4, 4, 0), ex=dict(hand=(176, -340), rot=-14)),
                  hit=dict(x=6, sx=1.14, sy=.9, lean=9, lag=-16, mouth=1, L=(-10, -8, 0), fR=(6, 0, 0), ex=dict(hand=(196, -146), rot=112)),
                  back=dict(x=3, sx=1.02, sy=.98, lean=4, lag=6, mouth=.2, eye="n", ex=dict(hand=(188, -138), rot=140)),
                  end=dict(lag=3, eye="n", ex=dict(hand=(180, -134), rot=150)))


# ================================================================== Cinderjaw: magma dragon on four paws
c_ = at(403, 1045, .64)
CI, CR, CRS, CRL, HO, HOS = "#26080c", "#e03a36", "#a8222f", "#f4694c", "#ff9a2e", "#dd6a1c"
def bflame(p):
    w = 6 * math.sin(p.t * 2 * math.pi); a = lambda k, dx: f"M{-46 * k:.0f},{-34 * k:.0f} C{-62 * k:.0f},{-70 * k:.0f} {-40 * k:.0f},{-92 * k:.0f} {-30 * k + dx * .3:.0f},{-108 * k:.0f} C{-24 * k:.0f},{-92 * k:.0f} {-18 * k:.0f},{-90 * k:.0f} {-14 * k:.0f},{-98 * k:.0f} C{-4 * k:.0f},{-120 * k:.0f} {-22 * k + dx:.0f},{-150 * k:.0f} {-20 * k + dx:.0f},{-170 * k:.0f} C{22 * k:.0f},{-152 * k:.0f} {36 * k:.0f},{-120 * k:.0f} {32 * k:.0f},{-100 * k:.0f} C{38 * k:.0f},{-104 * k:.0f} {40 * k:.0f},{-112 * k:.0f} {40 * k + dx * .4:.0f},{-122 * k:.0f} C{66 * k:.0f},{-92 * k:.0f} {66 * k:.0f},{-50 * k:.0f} {46 * k:.0f},{-26 * k:.0f} C{24 * k:.0f},{2 * k:.0f} {-26 * k:.0f},{2 * k:.0f} {-46 * k:.0f},{-34 * k:.0f}Z"
    return S(a(1, w), "#ff5a1f", "#8f1c0c", 8, (0, 0), "#ff5a1f") + g(F(a(.74, w), "#ff9a2e"), 1, -4) + g(F(a(.44, w * .6), "#ffe98a"), 2, -8)
def horny(m, tip, a, b, k=1): return S(P(*m(tip, a, b)), HO, CI, 10, (0, 0), HO, F(P(*m(tip, b, lerp(a, b, .45))), HOS))
def cinder_paw(dx=0, dy=0, rot=0):
    """a front leg with three claws; (0, 0) = under the paw"""
    d = C((-60, -20), (-68, -70), (-50, -128), (0, -150), (48, -130), (68, -72), (62, -20), (0, -8)); s = S(d, CR, CI, 11, (-10, -12), CRS, F(E(-22, -108, 24, 14), CRL))
    toes = "".join(S(C((x - 22, -26), (x - 14, -52), (x + 14, -52), (x + 22, -26), (x + 12, -4), (x - 12, -4)), CR, CI, 9, (-4, -5), CRS) + S(f"M{x - 12},-36 Q{x},-48 {x + 12},-36 Q{x + 10},-10 {x},4 Q{x - 10},-10 {x - 12},-36Z", "#fff3d8", CI, 6, (-3, -2), "#d9c39c") for x in (-42, 42, 0)); return s + toes
def cinder_head(p):
    m = c_; X = lambda x, y: m((x, y))[0]; o = 50 * p.mouth; up = -26 * p.mouth
    hn = S(C(*m((132, 384), (188, 402), (226, 460), (238, 525), (292, 572), (215, 668), (132, 632), (104, 552), (142, 470)), t=.55), "#fff0cc", CI, 11, (-8, -8), "#d9bd8c")
    top = sym(hn) + S(half(m, 403, (403, 566), (290, 578), (226, 625), (206, 710), (212, 806), (250, 842), (403, 846), t=.45), CR, CI, 11, (-9, -10), CRS, sym(F(E(*X(300, 628), 26, 11), CRL)))
    top += eyes(p, (28, X(0, 706)[1]), (92, X(0, 662)[1]), 40, "#ffb52e", "#fff6a8", CI, 12, 15) + sym(L("M" + xy((345, 782), m=m) + " Q" + xy((328, 762), (314, 776), m=m), CI, 8))
    hr = "M" + xy((403, 452), m=m) + " C" + xy((440, 510), (456, 590), (446, 650), m=m) + " Q" + xy((432, 705), (403, 742), m=m) + " Q" + xy((374, 705), (360, 650), m=m) + " C" + xy((350, 590), (366, 510), (403, 452), m=m) + "Z"; top += S(hr, HO, CI, 10, (0, 0), HO, F("M" + xy((403, 440), m=m) + " L" + xy((403, 760), (480, 700), (480, 460), m=m) + "Z", HOS))
    jaw = "M" + xy((196, 786), m=m) + " L" + xy((240, 806), (256, 838), (550, 838), (566, 806), (610, 786), m=m) + " Q" + xy((608, 908), (556, 910), m=m) + " L" + xy((250, 910), m=m) + " Q" + xy((198, 908), (196, 786), m=m) + "Z"
    s = fire = ""
    if o > 3:                                                       # the furnace: dark rim, orange, yellow in the middle
        w = X(560, 0)[0]; y0, y1 = X(0, 820)[1] + up, X(0, 850)[1] + o; fire = S(R(-w, y0, 2 * w, y1 - y0, 16), "#7a1410", CI, 9, (0, 0), "#7a1410", F(E(0, y1 - 4, w * .86, (y1 - y0) * .72), "#ff6a1f") + F(E(0, y1, w * .62, (y1 - y0) * .5), "#ffd23f") + F(E(0, y1 + 2, w * .36, (y1 - y0) * .28), "#fff6cf"))
    tooth_ = lambda x, y, w, h: S(P((x - w, y), (x + w, y), (x, y + h)), "#ffffff", CI, 6, (0, 0), "#ffffff")
    s += g(S(jaw, "#fff0cc", CI, 10, (0, -9), "#d9bd8c") + "".join(tooth_(x, X(0, 842)[1], 10, -h) for x, h in ((-74, 24), (74, 24), (-27, 17), (27, 17))), 0, o)
    fang = "".join(tooth_(x, X(0, 838)[1], 12, 34) for x in (-52, 52)) if o > 26 else ""
    return fire + (s + g(fang + top, 0, up) if o > 14 else g(top, 0, up) + s)
def cinderjaw(p):
    m = c_; a = 5 * p.wing + p.lag * .6
    tail = S(C(*m((600, 860), (700, 830), (800, 800), (872, 690), (868, 590), (822, 500), (762, 468), (742, 530), (752, 610), (690, 690), (580, 740))), CRS, CI, 11, (-8, -6), dark(CRS, .76)); sp = "".join(horny(m, *q) for q in (((908, 592), (836, 540), (866, 632)), ((880, 760), (862, 676), (806, 768)))); fx_, fy = m((752, 482))[0]
    b = around(sp + tail + g(bflame(p), fx_, fy, 1.02, -a), *m((620, 800))[0], a)
    hump = "".join(horny(m, *q) for q in (((262, 470), (232, 560), (320, 520)), ((544, 470), (486, 520), (574, 560)), ((288, 392), (268, 510), (372, 480)), ((518, 392), (434, 480), (538, 510)), ((403, 318), (330, 480), (476, 480))))
    b += around(hump + S(half(m, 403, (403, 466), (290, 490), (215, 560), (170, 700), (180, 860), (260, 960), (403, 980)), CRS, CI, 11, (-8, -8), dark(CRS, .76), F(half(m, 403, (403, 880), (310, 890), (296, 930), (340, 968), (403, 975)), "#e8a765") + L("M" + xy((310, 935), m=m) + " Q" + xy((403, 958), (496, 935), m=m), "#b9753f", 6)), 0, -100, p.lag * .15)
    b += sym("".join(S(C(*m(*q), t=.3), CR, CI, 10, (-4, -6), CRS, F(P(*m(q[0], lerp(q[0], q[1], .62), lerp(q[0], q[-1], .62))), HO)) for q in (((52, 792), (120, 742), (215, 748), (225, 830), (140, 836)), ((36, 662), (120, 636), (215, 660), (235, 750), (140, 742)))))
    key, age = ex(p, "key", ""), ex(p, "age"); walk = p.clip == "walk"; W = lambda f, side: (f[0] * 1.2 + (0 if walk else side[0] * STEP), f[1] * 2.6 + (0 if walk or not p.ex else side[1] * STEP), side[2] if p.ex else 0)
    (lx, ly, lr), (rx, ry, rr) = W(p.fL, p.L), W(p.fR, p.R)
    hind = sym(g(S(C((-34, -4), (-36, -34), (0, -50), (36, -34), (34, -4), (0, 2)), CRS, CI, 9, (-4, -5), dark(CRS, .76)), m((285, 0))[0][0], -10))
    pl, pr = g(cinder_paw(), -166 + lx, ly, 1, lr), g(g(cinder_paw(), flip=True), 166 + rx, ry, 1, rr); up = ly < -60
    fx = ""
    if key == "hit" and age < 3 and p.clip == "attack": fx = splash("#ff8a2b", "#c4320c", 268, 200, (1, 1.1, .8)[age], (1, .95, .6)[age]).replace("#ffffff", "#ffe98a")
    b = b + ("" if up else pl) + pr + around(cinder_head(p), 0, -130, p.lag * .3) + (g(arc(270, -112, -40, 80, "#ff7a1f", "#ffe98a"), -20, -120, op=.95) if key == "top" else "") + (pl if up else "")
    return stage(p, b + (alert(104, -430) if key == "coil" and p.clip == "skill" else ""), 236, (g(fx, p.x * STEP, 4) if fx else "") + hind, .35) + (g(stones("#6d4a44", CI, age, 1.9), p.x * STEP, 6) if fx else "")
CINDER_KEYS = dict(coil=dict(sx=1.08, sy=.9, lag=6, L=(0, 0, 0)),
                   top=dict(y=-3, sx=.96, sy=1.07, lean=5, lag=10, eye="mad", mouth=1, L=(-14, -44, 20)),
                   hit=dict(sx=1.12, sy=.9, lag=-12, mouth=.35),
                   draw=dict(x=-2, sx=1.09, sy=.9, lean=-5, lag=12, mouth=.12),
                   fire=dict(y=1, sx=1.06, sy=.98, lag=-9, mouth=1),
                   back=dict(sx=.99, sy=1.02, lag=5, mouth=.1, eye="n"), end=dict(lag=2, eye="n"))


# ================================================================== Moonfang: the white wolf, low on his front paws
m_ = at(463, 1095, .57)
MI, WH, WHS, PU, PUS = "#1d0e2c", "#fbf8ff", "#cbbdec", "#7347bd", "#52309a"
def moon_paw():
    """forearm and paw with three toes; (0, 0) = under the paw"""
    m = at(195, 1100, .57)
    arm = "M" + xy((112, 1030), m=m) + " L" + xy((70, 980), (96, 950), (38, 906), (72, 876), (20, 822), m=m) + " C" + xy((130, 780), (225, 790), (290, 870), m=m) + " Q" + xy((338, 950), (318, 1040), m=m) + "Z"
    s = S(arm, WH, MI, 11, (0, 0), WH, F("M" + xy((60, 1000), m=m) + " L" + xy((110, 940), (140, 985), (190, 960), (240, 1000), (290, 940), (330, 860), (360, 1060), (60, 1060), m=m) + "Z", WHS))
    toe = lambda x, k=1: S(C((x - 25 * k, -20), (x - 20 * k, -56), (x, -66), (x + 20 * k, -56), (x + 25 * k, -20), (x, -4)), WH, MI, 9.5, (-4, -5), WHS) + S(f"M{x - 9},-28 Q{x},-38 {x + 9},-28 Q{x + 8},-8 {x},6 Q{x - 8},-8 {x - 9},-28Z", "#efe4c4", MI, 5.5, (-2, -2), "#bfae88")
    return s + toe(-44) + toe(46) + toe(1, 1.06)
def moon_head(p):
    m = m_; X = lambda x, y: m((x, y))[0]; o = 40 * p.mouth
    ch, _ = spiky(m, [(330, 640), (268, 770), (298, 790), (262, 868), (318, 872), (338, 934), (388, 902), (428, 950), (463, 915)], lo=0, up=0, cx=463)
    s = S(ch, "#8a68cc", MI, 10, (0, 0), "#8a68cc", F(P(*m((262, 868), (463, 830), (664, 868), (600, 990), (330, 990))), PU))
    if o > 4:                                                       # one clean mouth: dark, a tongue, two fangs. The chin goes down with it
        s += S(C((-42, -150), (0, -158), (42, -150), (38, -124 + o), (0, -112 + o), (-38, -124 + o)), WH, MI, 10, (0, 0), WHS) + S(C((-31, -150), (0, -154), (31, -150), (26, -132 + o), (0, -123 + o), (-26, -132 + o)), "#7a1b3c", MI, 7, (0, 0), "#7a1b3c", F(E(0, -124 + o, 19, 13), "#ff8fa8"))
    s += S(half(m, 463, (463, 610), (350, 620), (306, 660), (312, 720), (346, 780), (378, 838), (418, 880), (463, 890)) if o <= 4 else half(m, 463, (463, 610), (350, 620), (306, 660), (312, 720), (346, 780), (376, 826), (420, 850), (463, 838)), WH, MI, 10, (-5, -8), WHS)
    if o > 4: s += sym(S(P((14, -148), (29, -150), (21, -124)), "#ffffff", MI, 5.5, (0, 0), "#ffffff"))
    s += eyes(p, (25, X(0, 728)[1]), (84, X(0, 684)[1]), 23, "#f01cc0", "#ff8fe6", MI, 15)
    s += F(C(*m((416, 782), (463, 770), (510, 782), (486, 812), (463, 826), (440, 812))), MI) + F(E(*X(450, 787), 7, 3), "#8a7aa8")
    if o <= 4: s += L("M" + xy((463, 822), m=m) + " V%.1f" % X(0, 846)[1] + " M" + xy((408, 850), m=m) + " Q" + xy((436, 872), (463, 846), m=m) + " Q" + xy((490, 872), (518, 850), m=m), MI, 6)
    cr = "M" + xy((372, 468), m=m) + " C" + xy((282, 490), (276, 610), (362, 646), m=m) + " Q" + xy((463, 680), (564, 646), m=m) + " C" + xy((650, 610), (644, 490), (554, 468), m=m) + " C" + xy((600, 530), (540, 584), (463, 584), m=m) + " C" + xy((386, 584), (326, 530), (372, 468), m=m) + "Z"
    return s + S(cr, "#ffc42e", MI, 10, (-4, -8), "#e2951d", F(E(*X(345, 560), 9, 19), "#ffe58a"))
def moonfang(p):
    m = m_; X = lambda x, y: m((x, y))[0]
    td = "M" + xy((716, 384), m=m) + " C" + xy((862, 402), (960, 540), (938, 690), m=m) + " C" + xy((925, 780), (870, 840), (790, 880), m=m) + " L" + xy((660, 780), m=m) + " C" + xy((770, 660), (800, 500), (716, 384), m=m) + "Z"
    b = around(S(td, WH, MI, 11, (0, 0), WH, F("M" + xy((640, 560), m=m) + " L" + xy((760, 640), (800, 600), (836, 680), (872, 610), (905, 670), (980, 560), (980, 900), (640, 900), m=m) + "Z", WHS) + F("M" + xy((640, 640), m=m) + " L" + xy((770, 700), (806, 672), (840, 740), (880, 690), (980, 700), (980, 900), (640, 900), m=m) + "Z", PU)), *X(740, 850), 5 * p.wing + p.lag * .5)
    k = 1 + abs(p.lag) * .003 + .05 * p.mouth; mane = [(110, 800), (26, 700), (156, 660), (62, 548), (240, 560), (164, 424), (318, 472), (262, 314), (430, 420), (426, 226), (574, 432), (650, 322), (664, 492), (752, 440), (716, 566), (838, 566), (764, 650), (856, 700), (780, 800)]
    mane = [q if i % 2 == 0 else (463 + (q[0] - 463) * k, 700 + (q[1] - 700) * k) for i, q in enumerate(mane)]; head = around(moon_head(p), 0, -190, p.lag * .3)
    b += around(fur(m, mane, PU, MI, PUS, left=5), 0, -190, p.lag * .3)
    sh = [(340, 1036), (238, 1080), (186, 1010), (134, 985), (168, 945), (112, 890), (142, 850), (84, 800), (128, 770), (92, 716), (190, 690), (270, 676)]; b += fur(m, sh + [(330, 700)], WH, MI, WHS, lo=0, up=.05, cx=463, inner=F(P(*m((60, 1100), (150, 820), (300, 760), (463, 760), (626, 760), (776, 820), (866, 1100))), WHS))
    b += S(P(*m((312, 850), (322, 985), (352, 968), (392, 1044), (426, 996), (463, 1070), (500, 996), (534, 1044), (574, 968), (604, 985), (614, 850))), "#ffc42e", MI, 10, (0, 0), "#ffc42e", F(P(*m((300, 940), (330, 910), (365, 950), (400, 905), (440, 960), (463, 920), (486, 960), (526, 905), (561, 950), (596, 910), (630, 940), (630, 800), (300, 800))), "#e2951d"))
    key, age = ex(p, "key", ""), ex(p, "age"); walk = p.clip == "walk"; W = lambda f, side: (f[0] * 1.2 + (0 if walk else side[0] * STEP), f[1] * 2.6 + (0 if walk or not p.ex else side[1] * STEP), side[2] if p.ex else 0)
    (lx, ly, lr), (rx, ry, rr) = W(p.fL, p.L), W(p.fR, p.R); pl, pr = g(moon_paw(), -154 + lx, ly, 1, lr), g(g(moon_paw(), flip=True), 154 + rx, ry, 1, rr); fx = ""
    b += ("" if ly < -60 else pl) + ("" if ry < -60 else pr) + head
    if key == "raise": b = g(arc(262, -112, -40, 78, "#8f3fe0", "#f3d9ff"), -30, -120, op=.95) + b
    b += (pl if ly < -60 else "") + (pr if ry < -60 else "")
    if key in ("hit", "right", "left") and age < 3: fx = splash("#d264f0", "#7a1fa8", 268, 190, (1, 1.08, .8)[age], (1, .95, .6)[age])
    return stage(p, b + (alert(112, -440) if key == "coil" and p.clip == "skill" else ""), 236, g(fx, p.x * STEP, 4) if fx else "", .35)
MOON_KEYS = dict(coil=dict(sx=1.08, sy=.9, lag=6), raise_=dict(y=-3, sx=.96, sy=1.07, lean=6, lag=10, eye="wow", mouth=.5, L=(-10, -50, 20)),
                 hit=dict(x=2, sx=1.12, sy=.89, lag=-14, mouth=1),
                 left=dict(x=-3, sx=1.12, sy=.9, lean=-4, lag=-12, mouth=1, R=(0, -46, -14)), right=dict(x=3, sx=1.12, sy=.9, lean=4, lag=12, mouth=1, L=(0, -46, 14)),
                 back=dict(sx=1.02, sy=.99, lag=5, mouth=0, eye="n"), end=dict(lag=2, eye="n"))
MOON_KEYS["raise"] = MOON_KEYS.pop("raise_")


# ================================================================== Raven Queen: wings of three rows of feathers around one shoulder
r_ = at(517, 1062, .66)
RI, RB, RBS, RP, RPS, RPL = "#160d28", "#38305a", "#272040", "#8646cf", "#5c2ba0", "#a86be6"
UP = [(60, 292), (39, 270), (19, 254), (-2, 236), (-23, 216), (-45, 196), (-68, 170)]           # angle above the horizon and length of each long feather, wings spread
DN = [(-16, 170), (-32, 204), (-45, 230), (-56, 240), (-66, 228), (-76, 204), (-87, 172)]         # folded
def plume(l, w):
    """one feather that grows to the right, its tip bent up"""
    return f"M0,{-w * .34:.1f} C{l * .3:.1f},{-w * .62:.1f} {l * .72:.1f},{-w * .62:.1f} {l:.1f},{-w * .42:.1f} C{l * .9:.1f},{w * .22:.1f} {l * .55:.1f},{w * .55:.1f} 0,{w * .42:.1f}Z"
def raven_wing(o, lit=0):
    """right wing; o: 1 spread, 0 folded. Three rows, the lowest feather in front of none: drawn from the bottom up"""
    ang = [(a * o + c * (1 - o), b * o + d * (1 - o)) for (a, b), (c, d) in zip(UP, DN)]; s = ""
    for a, l in reversed(ang): d = plume(l, 66); s += g(S(d, mix(RP, "#ffffff", .25 * lit), RI, 10, (0, -11), RPS), 0, 0, 1, -a)
    for (a, l), (c, _) in reversed(list(zip(ang, ang[1:]))): s += g(S(plume(l * .66, 58), mix(RPL, "#ffffff", .5 * lit), RI, 6, (0, -10), RP), 0, 0, 1, -(a + c) / 2)
    for a, l in reversed(ang[:]): s += g(S(plume(l * .43, 50), RB, RI, 7, (0, -9), RBS), 0, 0, 1, -a)
    return s
def raven_foot():
    return "".join(S(f"M{x - 13},-58 Q{x},-70 {x + 13},-58 C{x + 18},-34 {x + 9},-14 {x + (2 if x else 0)},4 C{x - 9},-14 {x - 18},-34 {x - 13},-58Z", "#ffb52e", RI, 8, (-4, -3), "#d97f1a") for x in (-24, 24, 0))
def raven_head(p):
    m = r_; X = lambda x, y: m((x, y))[0]; o = 15 * p.mouth
    hd, _ = spiky(m, [(440, 742), (372, 668), (392, 628), (350, 598), (388, 566), (350, 492), (450, 530)], lo=0, up=.06, cx=517)
    s = S("M" + xy((440, 742), m=m) + " Q" + xy((517, 790), (594, 742), m=m) + " L" + xy((560, 600), (470, 600), m=m) + "Z", RB, RI, 10, (0, 0), RBS) + S(hd, RB, RI, 10, (-7, -8), RBS) + F("M" + xy((440, 738), m=m) + " Q" + xy((517, 780), (594, 738), m=m) + " L" + xy((560, 640), (474, 640), m=m) + "Z", RB)
    s += eyes(p, (24, X(0, 634)[1]), (72, X(0, 596)[1]), 36, "#ff5fae", "#fff0f8", RI, 12, 14)
    if o > 3: s += S(P((-22, -246), (22, -246), (0, -206 + o)), "#d97f1a", RI, 8, (0, 0), "#d97f1a")
    bk = "M" + xy((517, 602), m=m) + " Q" + xy((562, 618), (580, 658), m=m) + " Q" + xy((560, 720), (517, 768), m=m) + " Q" + xy((474, 720), (454, 658), m=m) + " Q" + xy((472, 618), (517, 602), m=m) + "Z"
    return s + g(S(bk, "#ffc42e", RI, 10, (0, 0), "#ffc42e", F("M" + xy((517, 590), m=m) + " L" + xy((526, 780), (610, 700), (600, 590), m=m) + "Z", "#e8921f")), 0, -o * .5) + g(kcrown(76, 100, "#2f7dff"), *X(517, 548))
def raven(p):
    m = r_; X = lambda x, y: m((x, y))[0]; key, age = ex(p, "key", ""), ex(p, "age"); o = ex(p, "open", None); lit = ex(p, "lit")
    if o is None: o = .9 + .1 * p.wing if p.clip == "idle" else .62 + .38 * p.wing
    b = ""
    if key == "hit" and age < 3:                                    # a ring and loose feathers fly off with the blow
        r = 238 + 34 * age; b += g(L(E(0, 0, r), "#c79af0", 11 - 3 * age), 0, -250, op=.8 - .25 * age)
        s_ = "".join(g(S("M-26,8 Q-12,-18 28,-14 Q14,16 -26,8Z", RP, RI, 6, (-2, -4), RPS), math.cos(math.radians(a)) * (r + 14), -250 + math.sin(math.radians(a)) * (r + 14), 1.15, a + 40) for a in (-122, -62, 34, 146)); b += s_
    b += S(half(m, 517, (517, 800), (400, 850), (338, 1008), (420, 990), (517, 1030), t=.3), RBS, RI, 10, (0, 0), RBS)
    x, y = X(398, 700); wing_ = raven_wing(max(0, min(1.08, o)), lit); b += g(wing_, -x, y) + g(wing_, x, y, 1, 0, True)
    b += S(half(m, 517, (517, 660), (420, 690), (378, 780), (392, 880), (450, 958), (517, 972)), RB, RI, 11, (-9, -9), RBS, F(half(m, 517, (517, 730), (430, 740), (402, 810), (430, 880), (470, 868), (517, 900)), RP))
    b += sym(S(E(*X(440, 925), 34, 31), RB, RI, 9, (-6, -7), RBS)) + "".join(g(raven_foot(), q * 50 + f[0] * 1.6, f[1] * 1.6) for q, f in ((-1, p.fL), (1, p.fR)))
    ax, ay = X(517, 846); hrt = "M0,24 C-34,2 -30,-24 -14,-25 C-6,-25 0,-19 0,-13 C0,-19 6,-25 14,-25 C30,-24 34,2 0,24Z"
    b += sym(L("M" + xy((425, 735), m=m) + " L" + xy((462, 800), m=m), RI, 13) + L("M" + xy((425, 735), m=m) + " L" + xy((462, 800), m=m), "#ffc42e", 5)) + g(S(P((-46, -28), (-20, -42), (0, -30), (20, -42), (46, -28), (40, 18), (0, 48), (-40, 18)), "#ffc42e", RI, 9, (-4, -5), "#e2951d") + S(hrt, "#e8343c", "#6b0f1d", 6, (-3, -4), "#b01c30", F(E(-10, -13, 6, 4.5), "#ffb0b0")), ax, ay)
    b += around(raven_head(p), 0, -230, p.lag * .35)
    if key == "sweep": b += "".join(g(arc(286, 150, 72, 66, "#9a4be6", "#f0d9ff"), 0, -226, flip=q) for q in (False, True))
    return stage(p, b + (alert(112, -440) if key == "coil" and p.clip == "skill" else ""), 130)
RAVEN_KEYS = dict(coil=dict(sx=1.03, sy=.96, lag=4, ex=dict(open=.62)), fold=dict(y=1, sx=1.06, sy=.92, lag=7, ex=dict(open=.02)), sweep=dict(y=-6, sx=.98, sy=1.04, lag=9, mouth=.4, ex=dict(open=.22)),
                  hit=dict(y=-9, sx=1.03, sy=1.04, lag=-8, eye="wow", mouth=1, ex=dict(open=1.08, lit=.6)), back=dict(y=-3, lag=4, eye="n", ex=dict(open=.7)), end=dict(lag=2, eye="n", ex=dict(open=.9)))


# ================================================================== Sun Tyrant: a floating pharaoh, his staff carries the moon's horns
t_ = at(297, 742, .96)                                              # pixels of the first pose, cut out and enlarged 1.95 times
TI, AU, AUS, AUL, NB, NBS = "#23130c", "#ffc23a", "#ea9320", "#ffe58a", "#3558d6", "#223a9c"
TW, TWS, TF, TFS = "#ffffff", "#cdc4ec", "#ffc95a", "#e89a34"       # robe, skin
def tyrant_staff(lit, spin=0):
    bnd = lambda y, h, c=NB: S(R(-15, y, 30, h, 6), c, TI, 7, (-6, 0))
    s = S(R(-13, -132, 26, 250, 7), AU, TI, 9, (-7, 0), AUS) + bnd(-128, 30, AU) + bnd(-92, 22) + S(E(0, 126, 25), AU, TI, 9, (-5, -6), AUS)
    if lit: s += g(glow(0, 0, 96, "#8fe9ff", .3 * lit) + L(E(0, 0, 88), "#8feaff", 7, .9 * lit) + g("".join(g(F(P((-6, -74), (6, -74), (0, -128)), "#c8f7ff", lit), 0, 0, 1, a) for a in range(0, 360, 45)), 0, 0, 1, spin), 0, -208)
    s += S("M-66,-236 C-72,-160 -30,-126 0,-126 C30,-126 72,-160 66,-236 C52,-196 30,-178 0,-178 C-30,-178 -52,-196 -66,-236Z", AU, TI, 10, (-5, -7), AUS)
    return s + S(E(0, -208, 34), mix("#36b6ff", "#ffffff", .3 * lit), TI, 10, (-5, -6), "#1f7fe0", F(E(-11, -220, 10, 8), "#eafcff"))
def tyrant_rays(p):
    """nine points around the head: full at the foot and round at the tip, so the sun looks soft and not cut out of tin"""
    k = 1 + .025 * p.wing + .05 * p.mouth; cx, cy = 0, -280; pt = lambda a, r: (cx + math.sin(math.radians(a)) * r, cy - math.cos(math.radians(a)) * r); c = lambda *q: " ".join(f"{x:.1f},{y:.1f}" for x, y in q)
    tips = [(0, 254), (33, 246), (62, 250), (92, 256), (121, 236)]; tips = [(-a, r) for a, r in tips[:0:-1]] + tips; val = [-139] + [(a + b) / 2 for (a, _), (b, _) in zip(tips, tips[1:])] + [139]; d = f = ""
    for i, (a, r) in enumerate(tips):
        v0, v1, t = pt(val[i], 164), pt(val[i + 1], 164), pt(a, r * k); l, q, c0, c1 = pt(a - 2.4, r * k - 10), pt(a + 2.4, r * k - 10), pt(a - 9.5, 204), pt(a + 9.5, 204)
        d += ("M" if not d else "L") + f"{c(v0)} Q{c(c0, l)} Q{c(t, q)} Q{c(c1, v1)} "; f += F(f"M{c(t)} Q{c(c1, v1)} L{c(pt(a, 120))}Z", AUS)
    return S(d + f"L0,{cy + 60}Z", AU, TI, 11, (0, 0), AU, f + F(E(cx, cy, 154), AUL, .55))
def tyrant_head(p):
    m = t_; X = lambda x, y: m((x, y))[0]; band = lambda *q: "M" + xy(q[0], m=m) + " Q" + xy(*q[1:], m=m)
    dome = half(m, 297, (297, 304), (222, 322), (176, 392), (163, 480), (160, 540), (222, 566), (297, 596), t=.42)
    s = S(dome, NB, TI, 11, (-9, -5), NBS, sym("".join(L(band((236, y), (190, y + 7), (140, y - 5)), AU, 9.5) for y in (398, 426, 454, 482, 510, 537)) + "".join(L(band((297 - q * 20, 400), (297 - q * 27, 350), (297 - q * 38, 296)), AU, 9.5) for q in (1.5, 2.9))) + F("M" + xy((372, 300), m=m) + " Q" + xy((408, 430), (392, 600), m=m) + " L" + xy((460, 600), (460, 300), m=m) + "Z", TI, .16))
    s += S("M" + xy((214, 402), m=m) + " L" + xy((380, 402), m=m) + " L" + xy((374, 462), m=m) + " Q" + xy((366, 496), (330, 516), m=m) + " L" + xy((264, 516), m=m) + " Q" + xy((228, 496), (220, 462), m=m) + "Z", TF, TI, 9, (-6, -6), TFS)
    s += S("M" + xy((202, 392), m=m) + " Q" + xy((250, 372), (297, 388), m=m) + " Q" + xy((344, 372), (392, 392), m=m) + " L" + xy((388, 416), m=m) + " Q" + xy((344, 398), (297, 414), m=m) + " Q" + xy((250, 398), (206, 416), m=m) + "Z", AU, TI, 8, (0, -5), AUS)
    y = lambda v: X(0, v)[1]; s += sym(L("M58," + "%.1f" % y(441) + " L80," + "%.1f" % y(434), TI, 9)) + eyes(p, (12, y(449)), (60, y(434)), 19, "#a8f4e6", "#ffffff", TI, 12, 10) + L("M" + xy((299, 462), m=m) + " L" + xy((294, 479), (307, 481), m=m), "#c97a22", 5)
    if p.mouth > .3: h = 3 + 6 * p.mouth; s += S(E(0, y(498), 14, h), "#7c2f36", TI, 6, (0, 0), "#7c2f36")
    else: s += L("M-15,%.1f H15" % y(497), TI, 6.5)
    s += g(S("M" + xy((272, 519), m=m) + " Q" + xy((297, 511), (322, 519), m=m) + " Q" + xy((325, 560), (297, 596), m=m) + " Q" + xy((269, 560), (272, 519), m=m) + "Z", "#41c6ff", TI, 9, (-6, -3), "#1f86d8", F(E(-8, y(538), 7, 10), "#c8f7ff")), 0, 5 * p.mouth)
    return s + S(E(*X(297, 343), 34), AU, TI, 9, (-5, -6), AUS) + S(E(*X(297, 343), 19), "#36b6ff", TI, 6, (-3, -4), "#1f7fe0", F(E(-7, y(336), 6, 5), "#eafcff"))
def tyrant_robe(o):
    """left half of the skirt: three folds that swing out with o"""
    m = t_; d = "M" + xy((300, 590), m=m) + " L" + xy((214, 572), m=m) + " Q" + xy((196 - o * .3, 628), (164 - o, 692 - o * .55), m=m) + " Q" + xy((196 - o * .6, 690 - o * .2), (216 - o * .5, 672 - o * .1), m=m) + " Q" + xy((218 - o * .4, 704), (236 - o * .5, 726 - o * .3), m=m) + " Q" + xy((254 - o * .2, 706), (258 - o * .2, 676), m=m) + " Q" + xy((264, 700), (282, 712), m=m) + " L" + xy((300, 700), m=m) + "Z"
    fold = "".join(F("M" + xy(a, m=m) + " Q" + xy(b, c, m=m) + " Q" + xy(e, a, m=m) + "Z", TWS) for a, b, c, e in (((240, 590), (222 - o * .3, 640), (216 - o * .5, 690), (240 - o * .2, 650)), ((270, 600), (256, 640), (257 - o * .2, 700), (274, 650))))
    return S(d, TW, TI, 10, (0, -7), TWS, fold)
def tyrant_sleeve(x0, y0, x1, y1, q):
    """a sleeve that gets wider towards the hand and ends in a gold cuff, one shape from the shoulder on; the hand starts where the cuff ends.
    Returns it and the direction of the forearm"""
    cx, cy = (x0 + x1) / 2 + q * 10, (y0 + y1) / 2 + 14; pt = lambda t: ((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1); size = math.hypot(x1 - x0, y1 - y0) + 8
    def side(t, w): (a, b), (c, d) = pt(t - .02), pt(t + .02); l = math.hypot(c - a, d - b) or 1; x, y = pt(t); return x - (d - b) / l * w, y + (c - a) / l * w
    end = max(.45, 1 - 32 / size); cuff = 20 / size; W = lambda t: 22 + 13 * t / end; T_ = [i / 6 * end for i in range(7)]; tube = P(*[side(t, W(t)) for t in T_], *[side(t, -W(t)) for t in reversed(T_)]); T_ = (end - cuff, end - cuff / 2, end)
    (a, b), (c, d) = pt(end), pt(1); return S(tube, NB, TI, 11, (-6, -5), NBS) + S(P(*[side(t, W(t) + 6) for t in T_], *[side(t, -W(t) - 6) for t in reversed(T_)]), AU, TI, 9, (-4, -4), AUS), math.degrees(math.atan2(d - b, c - a)) - 90
def tyrant_mitten():
    """a closed hand without fingers, as the heroes have them, only the thumb sticks out. It hangs down, the wrist at the top"""
    return union([C((-22, -20), (0, -27), (21, -20), (27, 6), (17, 28), (-3, 33), (-22, 26), (-29, 4)), C((12, -20), (28, -22), (39, -8), (37, 8), (26, 12), (14, 6))], TF, TI, 9, (-6, -6), TFS, L("M27,11 Q17,8 14,-3", TI, 6))
def tyrant_fist():
    """the same hand closed around the staff (runs up and down), the thumb lies on top"""
    return union([C((-28, -8), (-18, -24), (12, -25), (29, -13), (31, 10), (19, 29), (-14, 30), (-30, 15)), C((-24, -10), (-20, -30), (0, -36), (16, -28), (14, -12), (-6, -4))], TF, TI, 9, (-6, -6), TFS, L("M17,-22 Q14,-8 -8,-6", TI, 6))
def tyrant(p):
    m = t_; y = lambda v: m((0, v))[0][1]; fl = ex(p, "flare") + abs(p.lag) * .02
    b = around(tyrant_rays(p), 0, -270, p.lag * .25)
    b += sym(tyrant_robe(fl * 30))
    lx, ly = ex(p, "left", (-168, -84)); lx += p.L[0] * 1.6; ly += p.L[1] * 1.6; rx, ry = ex(p, "hand", (182, -152)); rx += p.R[0] * 1.6; ry += p.R[1] * 1.6; rot = ex(p, "rot", 2) + p.R[2] * .35
    (sl, la), (sr, _) = tyrant_sleeve(-94, -176, lx, ly, -1), tyrant_sleeve(94, -176, rx, ry, 1); b += sl + sr
    b += S("M" + xy((196, 548), m=m) + " Q" + xy((297, 606), (398, 548), m=m) + " L" + xy((414, 578), m=m) + " Q" + xy((350, 622), (297, 626), m=m) + " Q" + xy((244, 622), (180, 578), m=m) + "Z", AU, TI, 10, (0, -6), AUS, "".join(L(f"M{x * .82:.1f},{y(570 + (1 - (x / 100) ** 2) * 22):.1f} L{x:.1f},{y(596 + (1 - (x / 100) ** 2) * 26):.1f}", NB, 13) for x in (-98, -64, 64, 98)))
    b += S("M" + xy((266, 622), m=m) + " L" + xy((328, 622), (324, 694), m=m) + " Q" + xy((316, 722), (297, 744), m=m) + " Q" + xy((278, 722), (270, 694), m=m) + "Z", AU, TI, 10, (-5, 0), AUS, "".join(F(R(-15, y(v), 30, 17, 3), NB) for v in (640, 667)) + F(P((-8, y(694)), (8, y(694)), (0, y(714))), NB))
    b += S(C(*m((224, 604), (297, 612), (370, 604), (378, 620), (366, 636), (297, 640), (228, 636), (216, 620)), t=.4), AU, TI, 9, (0, -5), AUS) + g(S("M0,22 C-32,0 -28,-24 -13,-24 C-5,-24 0,-18 0,-13 C0,-18 5,-24 13,-24 C28,-24 32,0 0,22Z", "#41c6ff", TI, 7, (-3, -4), "#1f86d8", F(E(-11, -12, 5, 4), "#c8f7ff")), 0, y(622))
    b += around(tyrant_head(p), 0, -190, p.lag * .3)
    b += g(tyrant_mitten(), lx, ly, 1, la, ly < -150) + g(tyrant_staff(ex(p, "lit"), 30 * p.t), rx, ry, 1, rot) + g(tyrant_fist(), rx, ry, 1, rot)
    key = ex(p, "key", ""); q = Pose(**{**p.__dict__, "y": p.y - 4}); return stage(q, b + (g(alert(0, 0), -150, -420, flip=True) if key == "coil" and p.clip == "skill" else ""), 164)
TYRANT_KEYS = dict(coil=dict(sx=1.04, sy=.95, lag=5, ex=dict(left=(-150, -112))), lift=dict(y=-3, sx=.98, sy=1.03, lag=7, mouth=.2, ex=dict(left=(-184, -190), hand=(172, -200), lit=.4, flare=.5)),
                   top=dict(y=-7, sx=.96, sy=1.06, lag=8, eye="wow", mouth=.6, ex=dict(left=(-188, -222), hand=(166, -250), rot=4, lit=.8, flare=1)),
                   hit=dict(x=2, y=-4, sx=1.05, sy=.97, lean=4, lag=-9, mouth=1, ex=dict(left=(-196, -186), hand=(182, -216), rot=11, lit=1, flare=1.1)),
                   back=dict(y=-2, lag=4, eye="n", ex=dict(left=(-176, -112), hand=(182, -172), rot=5, lit=.3, flare=.4)), end=dict(lag=2, eye="n"))


# ------------------------------------------------------------------ units: the skills keep the frames, the hit and the times the game was tuned with
def unit(full, keys, attack, skill, hit, ms, scale=1): return dict(full=full, front=True, big=True, boss=True, pv=.36, scale=scale, heavy=1, **clips(keys, attack.split(), skill.split(), hit, ms))
BOSSES = dict(
    thorn_boar=unit(boar, BOAR_KEYS, "coil top hit hit1 back end", "coil~ coil~ lift top~ hit hit1~ hit2~ hit3~ hit4 back end", 4, [170, 170, 170, 170, 70, 70, 70, 70, 80, 110, 180], 1.04),
    mire_gnash=unit(gnash, GNASH_KEYS, "coil top hit hit1 back end", "coil~ top~ hit hit1~ hit2~ back end", 2, [200, 300, 60, 70, 90, 130, 220]),
    sand_tyrant=unit(tyrant, TYRANT_KEYS, "lift top hit hit1 back end", "coil~ lift~ top~ top~ hit hit1~ hit2~ back end", 4, [170, 130, 200, 60, 110, 110, 110, 110, 160], 1.05),
    rock_cinderjaw=unit(cinderjaw, CINDER_KEYS, "coil top hit hit1 back end", "coil~ draw~ draw~ fire~ fire~ fire~ fire~ back end", 3, [200, 180, 220, 100, 100, 100, 100, 100, 120]),
    howl_moonfang=unit(moonfang, MOON_KEYS, "coil raise hit hit1 back end", "coil~ coil~ raise left right1 left1 end", 3, [200, 170, 120, 160, 160, 160, 120], 1.1),
    band_raven=unit(raven, RAVEN_KEYS, "coil fold hit hit1 back end", "coil~ fold~ fold~ sweep~ hit hit1~ hit2~ back end", 4, [130, 130, 170, 210, 70, 80, 100, 120, 160], 1.08),
    fort_king=unit(king, KING_KEYS, "coil top hit hit1 back end", "coil~ top~ hit hit1~ hit2~ back end", 2, [190, 330, 70, 110, 130, 200, 120], 1.08))
