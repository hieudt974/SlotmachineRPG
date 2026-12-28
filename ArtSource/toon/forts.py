"""The seven campaign fortresses of the Home screen, drawn in code as plain SVG (no image model). vista.py puts them into the backdrop.
Approved 2026-12-29 from ArtDirection/Drafts/HomeFortresses-v01.

Design space: x = 0 is the middle of the gate, y = 0 the threshold where the road arrives, up is negative.
A fortress stays inside x -470..470, y -640..45. 2 design units = 1 pixel of the 1080 wide backdrop.
Camera: straight in front, looking down about 22 degrees, so every round thing shows an ellipse of ratio K.
Light from the upper left: one base colour and one shadow tone per surface.
"""
import math

K = .37                      # sin(22 deg): how much depth is seen
OUT, IN = 16, 10              # outline of a mass, line inside a mass
GLOW, GLOW2, DARK = "#ff9a35", "#ffd95e", "#3a1a2c"
GOLD, GOLD_S = "#ffc531", "#ea9422"
IVORY, IVORY_S = "#fff0cc", "#e6c793"


# ---------------------------------------------------------------- paths
def n(v):
    s = f"{v:.1f}"; return s[:-2] if s.endswith(".0") else s
def rp(pts, r=16):
    """closed polygon with rounded corners; a point may carry its own radius"""
    pts = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts]; o = []
    for i, (x, y, q) in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]; la, lb = math.hypot(a[0] - x, a[1] - y), math.hypot(b[0] - x, b[1] - y); ca, cb = min(q, la * .49), min(q, lb * .49)
        o.append(f"{'M' if not i else 'L'}{n(x + (a[0] - x) / la * ca)} {n(y + (a[1] - y) / la * ca)}Q{n(x)} {n(y)} {n(x + (b[0] - x) / lb * cb)} {n(y + (b[1] - y) / lb * cb)}")
    return "".join(o) + "Z"
def mir(left): return list(left) + [(-p[0],) + tuple(p[1:]) for p in reversed(left) if p[0]]
def el(x, y, rx, ry=None):
    ry = rx if ry is None else ry; return f"M{n(x - rx)} {n(y)}A{n(rx)} {n(ry)} 0 1 1 {n(x + rx)} {n(y)}A{n(rx)} {n(ry)} 0 1 1 {n(x - rx)} {n(y)}Z"
def cyl(x, top, bot, w, tw=None):
    """round wall: straight sides, round lower edge as seen from above"""
    a, b = w / 2, (tw or w) / 2; return f"M{n(x - b)} {n(top)}L{n(x - a)} {n(bot)}A{n(a)} {n(a * K)} 0 0 0 {n(x + a)} {n(bot)}L{n(x + b)} {n(top)}Z"
def cone(x, y, w, h, lean=0, sag=.16, tip=11):
    """round roof with a soft tip; sag: how hollow the sides are"""
    a = w / 2; tx, ty = x + lean, y - h; mx = a * (.5 - sag)
    return (f"M{n(x - a)} {n(y)}A{n(a)} {n(a * K)} 0 0 0 {n(x + a)} {n(y)}Q{n(x + mx + lean * .35)} {n(y - h * .42)} {n(tx + tip)} {n(ty + tip)}"
            f"Q{n(tx)} {n(ty - tip * .7)} {n(tx - tip)} {n(ty + tip)}Q{n(x - mx + lean * .35)} {n(y - h * .42)} {n(x - a)} {n(y)}Z")
def arch(w, h, y=0, x=0, pointed=False, flat=False):
    """doorway; its lower edge follows the round wall it stands in, unless flat"""
    a = w / 2; u = 0 if flat else .0011 * a * a; e = y - u; low = f"V{n(e)}Q{n(x)} {n(y + u)} {n(x - a)} {n(e)}Z"
    if pointed: return f"M{n(x - a)} {n(e)}V{n(y - h * .5)}Q{n(x - a)} {n(y - h * .82)} {n(x)} {n(y - h)}Q{n(x + a)} {n(y - h * .82)} {n(x + a)} {n(y - h * .5)}{low}"
    return f"M{n(x - a)} {n(e)}V{n(y - h + a)}A{n(a)} {n(a)} 0 0 1 {n(x + a)} {n(y - h + a)}{low}"


# ---------------------------------------------------------------- drawing
class Fig:
    def __init__(self, key, ink): self.key, self.ink, self.o, self.c, self.names = key, ink, [], 0, []
    def part(self, name): self.names.append(name); self.o.append(f'<g id="{name}">'); return self
    def __enter__(self): return self
    def __exit__(self, *a): self.o.append("</g>")
    def fill(self, d, c): self.o.append(f'<path d="{d}" fill="{c}"/>')
    def line(self, d, c=None, w=IN): self.o.append(f'<path d="{d}" fill="none" stroke="{c or self.ink}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"/>')
    def mass(self, d, c, s=None, off=(-20, -6), w=OUT, inner=None):
        """base colour, one shadow tone left over on the lower right, outline. inner(): details cut off at the edge"""
        self.c += 1; i = f"{self.key}-c{self.c}"
        self.o.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">'); self.fill(d, s or c)
        if s: self.o.append(f'<path d="{d}" fill="{c}" transform="translate({off[0]} {off[1]})"/>')
        if inner: inner()
        self.o.append("</g>"); self.line(d, w=w)
    def gate(self, f, w, h, frame=None, frame_s=None, t=26):
        """f(w, h) -> path. The same warm light in every fortress, so the entrance is found at once"""
        if frame: self.mass(f(w + 2 * t, h + t), frame, frame_s, (-9, -5))
        self.mass(f(w, h), DARK, None, inner=lambda: (self.fill(f(w * .74, h * .78), GLOW), self.fill(f(w * .42, h * .54), GLOW2)))
    def flag(self, x, y, c, h=64, d=1):
        self.line(f"M{n(x)} {n(y)}V{n(y - h)}", w=IN + 3); self.mass(rp([(x, y - h - 4), (x + d * 62, y - h + 17), (x, y - h + 38)], 7), c, None, w=IN + 1)


# ---------------------------------------------------------------- 1 Redthorn Glade: a log keep under a roof of red thorns, tusks beside the gate
def meadow():
    f = Fig("meadow", "#3b1a18"); W, WS, R, RS = "#b8703f", "#935029", "#ea4038", "#b92832"
    def thorns(x, y, k):      # they grow out behind the roof, three on each side
        for q in (-1, 1):
            for bx, by, a, l in ((176, -66, 66, 168), (112, -200, 34, 172)):
                f.o.append(f'<g transform="translate({n(x + q * bx * k)} {n(y + by * k)}) rotate({q * a})">'); f.mass(f"M{n(-60 * k)} {n(40 * k)}Q{n(-40 * k)} {n(-l * .5 * k)} {n(q * 14 * k - 5)} {n(-l * k)}Q{n(q * 14 * k)} {n(-l * k - 9)} {n(q * 14 * k + 5)} {n(-l * k)}Q{n(44 * k)} {n(-l * .5 * k)} {n(60 * k)} {n(40 * k)}Z", RS, None); f.o.append("</g>")
    def hood(x, y, k):        # a plump cone with a toothed edge
        pt = lambda a, b: f"{n(x + a * k)} {n(y + b * k)}"; e = [(236, -4), (178, 72), (120, 34), (60, 104), (0, 54)]; e += [(-a, b) for a, b in reversed(e[:-1])]
        return f"M{pt(-236, -4)}C{pt(-206, -120)} {pt(-88, -196)} {pt(-15, -342)}Q{pt(0, -368)} {pt(15, -342)}C{pt(88, -196)} {pt(206, -120)} {pt(236, -4)}" + "".join(f"L{pt(*q)}" for q in e[1:]) + "Z"
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("palisade-" + name):
            for x in (182, 236, 290): f.mass(rp([(q * x - 31, 14, 12), (q * x - 31, -150, 12), (q * x, -196, 14), (q * x + 31, -150, 12), (q * x + 31, 14, 12)]), W, WS, (-14, 0))
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("turret-" + name):
            f.mass(cyl(q * 362, -190, 6, 146, 138), W, WS, (-34, 0), inner=lambda: [f.line(f"M{q * 362 + a} -150V40", WS) for a in (-32, 8)])
            f.mass(hood(q * 362, -178, .5), R, RS, (-22, -8))
    with f.part("keep"):
        f.mass(cyl(0, -330, 8, 356, 330), W, WS, (-62, 0), inner=lambda: [f.line(f"M{a} -300V{b}", WS) for a, b in ((-118, -40), (-58, -190), (62, -190))])
    with f.part("roof"): thorns(0, -268, .96); f.mass(hood(0, -268, .96), R, RS, (-50, -14))
    with f.part("gate"): f.gate(lambda w, h: arch(w, h, 66), 150, 196, "#7d4527", "#5f3019", 36)
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("tusk-" + name):
            f.mass("M" + " ".join(f"{q * a} {b}" if i == 0 else f"{t}{q * a} {b} {q * c} {d}" for i, (t, a, b, c, d) in enumerate((("", 98, 52, 0, 0), ("Q", 206, 56, 214, -56), ("Q", 218, -132, 168, -176), ("Q", 154, -184, 150, -164), ("Q", 158, -66, 100, -22), ("Q", 78, 18, 98, 52)))) + "Z", IVORY, IVORY_S, (-12, -10))
    return f


# ---------------------------------------------------------------- 2 Glowmire: mushrooms grown into towers, a pirate's anchor at the door
def mire():
    f = Fig("mire", "#1b2148"); ST, STS, C1, C1S, C2, C2S, G = "#f3e6d8", "#c9b0cf", "#22b59a", "#15877f", "#f0609e", "#bf3f86", "#e6ff8f"
    def shroom(name, x, bot, w, tw, neck, cw, ch, c, cs, spots, win=None):
        with f.part(name + "-stem"):
            a, b = w / 2, tw / 2; d = f"M{x - b} {neck}Q{x - b - 4} {n((neck + bot) / 2)} {x - a} {bot}A{a} {n(a * K)} 0 0 0 {x + a} {bot}Q{x + b + 4} {n((neck + bot) / 2)} {x + b} {neck}Z"
            f.mass(d, ST, STS, (-w * .2, 0))
            if win: f.mass(el(x + win[0], win[1], win[2]), GOLD, None, w=IN + 2); f.fill(el(x + win[0], win[1], win[2] * .52), G)
        with f.part(name + "-cap"):
            a = cw / 2; lip = a * K * .92; y = neck
            d = f"M{x - a} {y - 12}C{x - a} {n(y - ch * .62)} {n(x - a * .56)} {y - ch} {x} {y - ch}C{n(x + a * .56)} {y - ch} {x + a} {n(y - ch * .62)} {x + a} {y - 12}C{x + a} {n(y + lip * .5)} {n(x + a * .5)} {n(y + lip)} {x} {n(y + lip)}C{n(x - a * .5)} {n(y + lip)} {x - a} {n(y + lip * .5)} {x - a} {y - 12}Z"
            f.mass(d, c, cs, (-cw * .045, -ch * .12), inner=lambda: [f.fill(el(x + u * a, y - ch * v, r, r * q), G) for u, v, r, q in spots])
    shroom("left", -318, 0, 132, 92, -214, 270, 166, C2, C2S, ((-.36, .3, 26, .8), (.3, .56, 21, .72)), (0, -92, 34))
    shroom("right", 330, 4, 122, 86, -158, 240, 146, C2, C2S, ((-.3, .5, 21, .74), (.4, .24, 23, .84)))
    shroom("main", 0, 12, 340, 236, -300, 600, 320, C1, C1S, ((-.6, .3, 40, .9), (-.12, .66, 50, .68), (.52, .5, 38, .8), (.08, .08, 32, .6)))
    with f.part("gate"): f.gate(lambda w, h: arch(w, h, 68), 148, 200, "#b06a45", "#8a4f38", 34)
    with f.part("anchor"):
        SV, SVS = "#c9d6ea", "#93a5c6"; x, y = 232, 66
        f.line(f"M{x} {y - 138}V{y - 12}", w=44); f.line(f"M{x - 70} {y - 62}Q{x - 62} {y - 8} {x} {y - 8}Q{x + 62} {y - 8} {x + 70} {y - 62}", w=44); f.line(f"M{x - 38} {y - 118}H{x + 38}", w=40); f.line(el(x, y - 172, 28), w=34)
        f.line(f"M{x - 70} {y - 62}Q{x - 62} {y - 8} {x} {y - 8}Q{x + 62} {y - 8} {x + 70} {y - 62}", SV, 19); f.line(f"M{x} {y - 138}V{y - 12}", SV, 19); f.line(f"M{x - 38} {y - 118}H{x + 38}", GOLD, 15); f.line(el(x, y - 172, 28), SV, 13)
    return f


# ---------------------------------------------------------------- 3 Sunken Sands: a step pyramid half in the sand, the sun disc on top
def desert():
    f = Fig("desert", "#4c2713"); S1, SS, TOP, B, BS = "#f2bd5c", "#d18f3d", "#ffdf95", "#2f7fe0", "#2059b0"
    def tier(name, w, top, bot, slope=26, depth=40):
        a = w / 2
        with f.part(name):
            f.mass(rp([(-a + 14, top - depth, 14), (a - 14, top - depth, 14), (a + slope, bot, 18), (-a - slope, bot, 18)]), S1, SS, (-w * .1, 0), inner=lambda: f.fill(f"M{-a - 60} {top - depth - 20}H{a + 60}V{top}H{-a - 60}Z", TOP))
    def obelisk(name, x, h, y, rot):
        with f.part(name):
            f.o.append(f'<g transform="rotate({rot} {x} {y})">'); f.mass(rp([(x - 38, y - h, 6), (x + 38, y - h, 6), (x + 50, y + 20, 10), (x - 50, y + 20, 10)]), S1, SS, (-30, 0)); f.mass(rp([(x - 40, y - h, 8), (x, y - h - 74, 10), (x + 40, y - h, 8)]), B, BS, (-22, 0)); f.o.append("</g>")
    with f.part("sun"):
        f.mass(rp([(math.cos(math.radians(a)) * r, -462 + math.sin(math.radians(a)) * r, q) for i in range(9) for a, r, q in ((-202 + i * 28 - 14, 124, 6), (-202 + i * 28, 182, 14))] + [(110, -380), (-110, -380)], 8), "#ff9a35", None)
        f.mass(el(0, -462, 116), GOLD, GOLD_S, (-16, -14)); f.mass(el(0, -486, 40), "#3fd0f2", "#2496cc", (-9, -8), w=IN + 2)
    tier("tier-3", 230, -388, -290); tier("tier-2", 440, -258, -150); tier("tier-1", 660, -128, 10, 30)
    obelisk("obelisk-left", -412, 250, 0, -7); obelisk("obelisk-right", 412, 206, 0, 5)
    with f.part("gatehouse"):
        f.mass(rp([(-150, -236, 8), (150, -236, 8), (182, 34, 12), (-182, 34, 12)]), S1, SS, (-40, 0))
        f.mass(rp([(-176, -304, 14), (176, -304, 14), (158, -224, 10), (-158, -224, 10)]), B, BS, (-34, -8), inner=lambda: [f.fill(rp([(x - 15, -330, 1), (x + 15, -330, 1), (x + 13, -200, 1), (x - 13, -200, 1)]), GOLD) for x in (-112, -56, 0, 56, 112)])
    with f.part("gate"): f.gate(lambda w, h: rp([(-w * .4, 40 - h, 12), (w * .4, 40 - h, 12), (w * .5, 44, 4), (-w * .5, 44, 4)]), 152, 186, TOP, SS, 34)
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("sand-" + name): f.mass(f"M{q * 472} 44C{q * 482} -34 {q * 356} -54 {q * 272} -8C{q * 224} 18 {q * 172} 30 {q * 128} 44Z", "#ffe09a", "#eebb68", (-10, 12))
    return f


# ---------------------------------------------------------------- 4 Red Rock Hills: a volcano turned into a furnace, horns on its shoulders, a mine for a gate
def redrock():
    f = Fig("redrock", "#40141a"); C1, CS, L1, L2, D, DS = "#d9503a", "#a8313a", "#ff9a35", "#ffd95e", "#7a3a44", "#592634"
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("horn-" + name):
            f.mass(f"M{q * 118} -372Q{q * 226} -420 {q * 222} -590Q{q * 226} -616 {q * 244} -598Q{q * 338} -430 {q * 196} -262Z", IVORY, IVORY_S, (-14, -12))
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("chimney-" + name):
            x = q * 364; f.mass(cyl(x, -236, 4, 172, 128), D, DS, (-38, 0)); f.mass(cyl(x, -262, -222, 156), "#9aa7c0", "#707c9c", (-34, 0)); f.mass(el(x, -262, 78, 78 * K), L1, None, inner=lambda: f.fill(el(x, -256, 48, 48 * K), L2))
    with f.part("volcano"):
        f.mass(rp([(-128, -470, 26), (128, -470, 26), (168, -330, 40), (236, -260, 40), (262, -120, 40), (318, -40, 36), (326, 14, 40), (170, 56, 120), (-170, 56, 120), (-326, 14, 40), (-318, -40, 36), (-262, -120, 40), (-236, -260, 40), (-168, -330, 40)]), C1, CS, (-52, 0))
    with f.part("lava"):
        f.mass(f"M-146 -472A146 56 0 0 1 146 -472Q150 -440 128 -424Q104 -412 98 -436Q92 -452 74 -440Q66 -432 66 -396V-330Q64 -296 34 -296Q6 -296 6 -330V-384Q4 -414 -22 -416Q-46 -416 -50 -392Q-56 -362 -82 -366Q-104 -370 -102 -404Q-104 -430 -124 -436Q-148 -444 -146 -472Z", L1, None, inner=lambda: f.fill(el(0, -472, 104, 30), L2))
    with f.part("gate"):
        f.gate(lambda w, h: rp([(-w * .5, 40 - h, 34), (w * .5, 40 - h, 34), (w * .5, 54, 4), (-w * .5, 54, 4)]), 160, 188)
        W, WS = "#c98246", "#9a5630"
        for q in (-1, 1): f.mass(rp([(q * 76, -160, 8), (q * 124, -160, 8), (q * 138, 60, 10), (q * 84, 60, 10)]), W, WS, (-16, 0))
        f.mass(rp([(-158, -196, 14), (158, -196, 14), (158, -138, 14), (-158, -138, 14)]), W, WS, (-10, -16))
    return f


# ---------------------------------------------------------------- 5 Howling Woods: crooked spires at night, the crescent moon on the tallest
def darkwood():
    f = Fig("darkwood", "#20184a"); ST, STS, R, RS, P = "#d9d4f6", "#a79fdc", "#7b4fd6", "#5733a6", "#ff7ac0"
    def spire(name, x, bot, w, top, rw, rh, lean, win=True):
        with f.part(name):
            f.mass(cyl(x, top, bot, w + 16, w), ST, STS, (-w * .24, 0))
            if win: f.mass(arch(w * .32, w * .56, top + w * .92, x, True), P, None, w=IN + 2)
            f.mass(cone(x, top, rw, rh, lean), R, RS, (-rw * .13, -8))
    with f.part("wall"): f.mass(rp([(-330, -150, 12), (330, -150, 12), (338, 14, 14), (-338, 14, 14)]), ST, STS, (0, -26))
    spire("spire-left", -318, 4, 134, -216, 216, 236, -44); spire("spire-right", 318, 4, 134, -176, 216, 214, 44)
    with f.part("main-tower"): f.mass(cyl(0, -300, 12, 316, 268), ST, STS, (-60, 0))
    with f.part("main-roof"): f.mass(cone(0, -280, 412, 342, 44, .17, 13), R, RS, (-54, -10))
    with f.part("moon"): f.mass("M-128 -506Q-140 -520 -148 -502A148 148 0 0 0 148 -502Q140 -520 128 -506A132 96 0 0 1 -128 -506Z", GOLD, GOLD_S, (-10, -16))
    with f.part("gate"): f.gate(lambda w, h: arch(w, h, 64, 0, True), 156, 222, "#a79fe6", "#8077c4", 34)
    return f


# ---------------------------------------------------------------- 6 Bandit Hideout: the big tent of the gang, a crow's nest to keep watch
def hideout():
    f = Fig("hideout", "#2d1638"); T, TS, T2, C, CS, W, WS = "#8a4fd0", "#6433a4", "#5b2f96", "#e23f4c", "#b0283f", "#bb7540", "#8f5029"
    def tent(name, x, bot, w, eave, h, c, cs, c2, over=30, lean=0):
        a = w / 2; b = a + over
        with f.part(name + "-wall"): f.mass(cyl(x, eave, bot, w + 24, w), c, cs, (-w * .15, 0))
        with f.part(name + "-roof"):
            def stripes():
                for u, v in ((-.62, -.24), (.24, .62)): f.fill(f"M{n(x + lean)} {eave - h}Q{n(x + u * b * .42)} {n(eave - h * .42)} {n(x + u * b * 1.02)} {eave + 90}H{n(x + v * b * 1.02)}Q{n(x + v * b * .42)} {n(eave - h * .42)} {n(x + lean)} {eave - h}Z", c2)
            f.mass(cone(x, eave, 2 * b, h, lean, .15, 12), c, cs, (-b * .09, 0), inner=stripes)
            m = 7 if w > 300 else 5; e = lambda i: (x - b + 2 * b * i / m, eave + math.sqrt(max(0, 1 - (2 * i / m - 1) ** 2)) * b * K)      # gold edge in scallops
            d = f"M{n(e(0)[0])} {n(e(0)[1] - 4)}A{n(b)} {n(b * K)} 0 0 0 {n(e(m)[0])} {n(e(m)[1] - 4)}" + "".join(f"Q{n((e(i)[0] + e(i - 1)[0]) / 2)} {n((e(i)[1] + e(i - 1)[1]) / 2 + 62 * w / 380)} {n(e(i - 1)[0])} {n(e(i - 1)[1] + 16)}" for i in range(m, 0, -1)) + "Z"
            f.mass(d, GOLD, None, w=IN + 2)
    with f.part("lookout-legs"):
        for x0, x1 in ((-398, -424), (-282, -262)): f.line(f"M{x0} -330L{x1} 12", w=48)
        f.line("M-404 -60L-282 -236M-280 -60L-402 -236", w=38)
        f.line("M-404 -60L-282 -236M-280 -60L-402 -236", WS, 13)
        for x0, x1 in ((-398, -424), (-282, -262)): f.line(f"M{x0} -330L{x1} 12", W, 22)
    with f.part("eggs"):
        for x, y, a, c, d in ((-376, -414, -10, "#cdb8f2", "#a48bd6"), (-306, -424, 9, GOLD, GOLD_S)): f.o.append(f'<g transform="rotate({a} {x} {y})">'); f.mass(f"M{x - 46} {y + 14}C{x - 46} {y - 40} {x - 22} {y - 68} {x} {y - 68}C{x + 22} {y - 68} {x + 46} {y - 40} {x + 46} {y + 14}C{x + 46} {y + 70} {x - 46} {y + 70} {x - 46} {y + 14}Z", c, d, (-14, -8)); f.o.append("</g>")
    with f.part("nest"):
        f.mass(rp([(-466, -418, 10), (-432, -392, 6), (-340, -376, 60), (-248, -392, 6), (-214, -418, 10), (-226, -372, 6), (-206, -352, 10), (-240, -334, 8), (-262, -286, 26), (-418, -286, 26), (-440, -334, 8), (-474, -352, 10), (-454, -372, 6)]), "#f0b04a", "#c67c2e", (-22, -16), inner=lambda: f.line("M-420 -342L-368 -322M-262 -346L-316 -326", "#c67c2e"))
    tent("small-tent", 322, 2, 212, -112, 196, C, CS, "#fff0d2", 24, 0)
    tent("tent", 0, -4, 404, -196, 330, T, TS, T2, 36, 0)
    with f.part("pennant"): f.line("M0 -518V-602", w=IN + 6); f.mass(rp([(0, -612, 6), (104, -578, 8), (0, -540, 6)]), C, None, w=IN + 2)
    with f.part("gate"):
        f.mass("M0 -150Q-104 -70 -114 66H114Q104 -70 0 -150Z", DARK, None, inner=lambda: (f.fill("M0 -106Q-76 -40 -84 80H84Q76 -40 0 -106Z", GLOW), f.fill("M0 -44Q-42 -4 -48 80H48Q42 -4 0 -44Z", GLOW2)))
        for q in (-1, 1): f.mass(f"M{q * 0} -162Q{q * 26} -76 {q * 84} -44Q{q * 122} -18 {q * 112} 66L{q * 158} 47Q{q * 172} -92 {q * 0} -162Z", "#fff0d2", "#e0c4a8", (-10, 0))
    return f


# ---------------------------------------------------------------- 7 Giant's Fortress: a heavy stone keep that wears the king's crown, snow on everything
def fortress():
    f = Fig("fortress", "#1f2b58"); ST, STS, B, BS, SN, SNS = "#9fb8e0", "#7490c6", "#3767d6", "#264aa6", "#ffffff", "#cfdef6"
    def snow(x, y, w, drops):      # a cap of snow on a round tower: the top ellipse and thick drops over the front
        a = w / 2; d = f"M{x - a} {y}C{x - a} {n(y - a * .86)} {x + a} {n(y - a * .86)} {x + a} {y}"; m = len(drops); st = w / m
        for i, h in enumerate(drops): x1 = x + a - i * st; yy = lambda t: math.sqrt(max(0, 1 - ((t - x) / a) ** 2)) * a * K * .8; d += f"C{n(x1)} {n(y + yy(x1 - st / 2) + h * 1.3)} {n(x1 - st)} {n(y + yy(x1 - st / 2) + h * 1.3)} {n(x1 - st)} {n(y + yy(x1 - st))}"
        return d + "Z"
    with f.part("crown"):
        f.mass(rp([(-150, -390, 10), (-196, -556, 20), (-98, -486, 12), (0, -624, 22), (98, -486, 12), (196, -556, 20), (150, -390, 10)]), GOLD, GOLD_S, (-26, -10))
        f.mass(rp([(0, -540, 8), (34, -494, 8), (0, -444, 8), (-34, -494, 8)]), "#3fd0f2", "#2496cc", (-9, -7), w=IN + 2)
    with f.part("keep"): f.mass(rp([(-186, -400, 14), (186, -400, 14), (206, 24, 14), (-206, 24, 14)]), ST, STS, (-48, 0))
    with f.part("battlement"):
        f.mass(rp([(-222, -432, 12), (-126, -432, 12), (-126, -396, 6), (-50, -396, 6), (-50, -432, 12), (50, -432, 12), (50, -396, 6), (126, -396, 6), (126, -432, 12), (222, -432, 12), (222, -322, 16), (-222, -322, 16)]), "#bfd2f0", ST, (-10, -22))
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("tower-" + name):
            f.mass(cyl(q * 318, -250, 6, 232, 212), ST, STS, (-54, 0)); f.mass(arch(40, 74, -76, q * 318), B, None, w=IN + 2); f.mass(snow(q * 318, -262, 262, (34, 58, 30) if q < 0 else (40, 30, 60)), SN, SNS, (0, -18))
    with f.part("gate"):
        g_ = lambda w, h: arch(w, h, 42, 0, False, True); f.mass(g_(280, 298), "#dfe9fa", ST, (-12, -8))
        f.mass(g_(222, 262), B, BS, (-26, 0), inner=lambda: (f.line("M0 -240V60"), f.fill("M-130 -108H130V-72H-130Z", "#c9d6ea"), f.fill("M-130 -4H130V32H-130Z", "#c9d6ea")))
        for q in (-1, 1): f.mass(el(q * 34, -46, 15), GOLD, None, w=IN)
    for q, name in ((-1, "left"), (1, "right")):
        with f.part("snowdrift-" + name): f.mass(f"M{q * 456} 46C{q * 478} -56 {q * 334} -80 {q * 262} -26C{q * 220} 6 {q * 184} 16 {q * 156} 46Z", SN, SNS, (-10, -14))
    return f


FORTS = dict(meadow=meadow, mire=mire, desert=desert, redrock=redrock, darkwood=darkwood, hideout=hideout, fortress=fortress)
NAMES = dict(meadow="Redthorn Glade", mire="Glowmire", desert="Sunken Sands", redrock="Red Rock Hills", darkwood="Howling Woods", hideout="Bandit Hideout", fortress="Giant's Fortress")
def art(key):
    f = FORTS[key](); assert len(set(f.names)) == len(f.names), f.names; return "".join(f.o)
BASE = dict(desert=-34, redrock=-44, fortress=-36)      # lifts the front edge of every fortress onto the same ground line
UNIT = .35833      # design units -> units of vista.py, the footprint of the fortresses before them
def small(key): return f'<g transform="translate(0 {n(BASE.get(key, -64) * UNIT)}) scale({UNIT})">{art(key)}</g>'      # around (0, 0) = where the road meets the gate
def svg(key, w, h, x, y, k):
    y += BASE.get(key, -64) * k; return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>Slot Battler Home fortress: {NAMES[key]}</title><g id="fortress-{key}" transform="translate({n(x)} {n(y)}) scale({k:.4f})">{art(key)}</g></svg>\n'
