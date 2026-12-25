"""SlotBattler - battle scene study in a flat toon vector style (code-drawn SVG).
Run:  python battle_scene.py   -> ../battle_toon_v01.svg and .png (1080x1920)
"""
import math, random, subprocess, pathlib, colorsys, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
W, H = 1080, 1920
INK = "#1b1420"
_id = [0]
defs = []


# ---------- helpers ----------
def hx(c):
    if len(c) == 4: c = "#" + "".join(q * 2 for q in c[1:])
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
def dark(c, k=.72, hue=0.0, sat=1.08):
    h, s, v = colorsys.rgb_to_hsv(*hx(c))
    r = colorsys.hsv_to_rgb((h + hue) % 1, min(1, s * sat), min(1, v * k))
    return "#%02x%02x%02x" % tuple(int(round(x * 255)) for x in r)
def mix(a, b, t):
    A, B = hx(a), hx(b)
    return "#%02x%02x%02x" % tuple(int(round((A[i] * (1 - t) + B[i] * t) * 255)) for i in range(3))
def g(s, x=0, y=0, sc=1, rot=0, flip=False, op=None):
    sx = -sc if flip else sc
    o = f' opacity="{op}"' if op is not None else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({sx:.3f} {sc:.3f})"{o}>{s}</g>'
def P(*pts): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
def C(*pts, t=.5):
    """closed smooth curve through the points"""
    n = len(pts); d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        k = t / 3 * 2
        d += (f" C{p1[0] + (p2[0] - p0[0]) * k / 2:.1f},{p1[1] + (p2[1] - p0[1]) * k / 2:.1f}"
              f" {p2[0] - (p3[0] - p1[0]) * k / 2:.1f},{p2[1] - (p3[1] - p1[1]) * k / 2:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return d + "Z"
def E(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return f"M{cx - rx},{cy} A{rx},{ry} 0 1 1 {cx + rx},{cy} A{rx},{ry} 0 1 1 {cx - rx},{cy}Z"
def R(x, y, w, h, r=6):
    r = min(r, w / 2, h / 2)
    return (f"M{x + r},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} V{y + h - r} Q{x + w},{y + h} {x + w - r},{y + h}"
            f" H{x + r} Q{x},{y + h} {x},{y + h - r} V{y + r} Q{x},{y} {x + r},{y}Z")
def F(d, fill, op=None): return f'<path d="{d}" fill="{fill}"' + (f' opacity="{op}"' if op else "") + "/>"
def L(d, col=INK, sw=6): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def S(d, fill, st=None, sw=7, off=(-8, -9), shade=None, inner="", k=.8):
    """one flat colour, one shade crescent, tinted outline; inner is clipped to the shape"""
    _id[0] += 1; i = f"c{_id[0]}"
    defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    st = st or dark(fill, .33, 0, 1.15)
    sh = shade or dark(fill, k, -.012)
    return (f'<g clip-path="url(#{i})"><path d="{d}" fill="{sh}"/><path d="{d}" fill="{fill}" transform="translate({off[0]} {off[1]})"/>{inner}</g>'
            f'<path d="{d}" fill="none" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
def T(x, y, s, size, fill="#fff", rot=0, st=INK, sw=None, anchor="middle", drop=True, skew=0, sp=0):
    sw = sw or size * .24
    a = (f'text-anchor="{anchor}" font-family="Segoe UI Black, Arial Black, sans-serif" font-weight="900" font-size="{size}"'
         f' letter-spacing="{sp}" stroke-linejoin="round"')
    out = f'<text {a} y="{size * .09:.1f}" fill="{st}" stroke="{st}" stroke-width="{sw}">{s}</text>' if drop else ""
    out += f'<text {a} fill="{fill}" stroke="{st}" stroke-width="{sw}" paint-order="stroke">{s}</text>'
    return f'<g transform="translate({x} {y}) rotate({rot}) skewX({skew})">{out}</g>'


# ---------- unit parts ----------
EGG = "M0,-140 C36,-140 55,-100 55,-66 C55,-30 32,-12 0,-12 C-32,-12 -55,-30 -55,-66 C-55,-100 -36,-140 0,-140Z"
def shadow(rx=54, ry=15, op=.26): return f'<ellipse cx="4" cy="-2" rx="{rx}" ry="{ry}" fill="#1d3a2c" opacity="{op}"/>'
def legs(col=INK, w=20):
    return "".join(F(f"M{s * w - 9},-22 L{s * w + 9},-22 L{s * w + 3},1 Q{s * w},5 {s * w - 3},1Z", col) for s in (-1, 1))
def body(col, inner="", st=INK):
    return legs() + F(EGG, INK).replace("/>", ' transform="translate(2 3) scale(1.035)"/>') + S(EGG, col, st, 8, inner=inner)
def eyes(y=-80, col="#fffdf2", socket=None, dx=0, sc=1.0, brow=None):
    o = ""
    for s in (-1, 1):
        d = f"M{s * 7},{0} L{s * 34},{-13} C{s * 39},{1} {s * 32},{12} {s * 21},{12} C{s * 12},{12} {s * 7},{7} {s * 7},0Z"
        if socket: o += f'<path d="{d}" fill="{socket}" stroke="{socket}" stroke-width="13" stroke-linejoin="round"/>'
        o += F(d, col)
        if brow: o += L(f"M{s * 4},-1 L{s * 37},{-16}", brow, 7)
    return g(o, dx, y, sc)
def hand(x, y, col, r=13): return S(E(x, y, r), col, dark(col, .36), 6, (-3, -4))
SKIN, SOCK = "#ffcf9c", "#a85a3c"


# ---------- heroes ----------
def rowan():
    sword = (S(P((-8, -20), (-8, -88), (0, -104), (8, -88), (8, -20)), "#dfeaf5", "#3b4a66", 6, (-7, 0), "#a9bdd6")
             + S(R(-20, -22, 40, 11, 5), "#ffc23d", "#6b3a10", 5) + S(R(-5, -12, 10, 20, 4), "#8a4b2a", None, 5))
    s = shadow() + g(sword, 60, -44, 1, 24)
    s += body(SKIN, F(R(-70, -58, 140, 70, 0), "#3f7fe0") + F(R(20, -58, 60, 70, 0), "#2f62bd") + F(R(-70, -58, 140, 9, 0), "#ffc23d"))
    s += eyes(-78, socket=SOCK)
    s += S(C((-6, -158), (6, -186), (36, -196), (58, -178), (44, -174), (52, -158), (28, -160), (10, -150)), "#ee4a4a", None, 6)
    s += S("M-56,-98 C-58,-146 -30,-166 0,-166 C30,-166 58,-146 56,-98Z", "#c3d2e4", "#38445e", 7,
           inner=F("M-38,-112 C-38,-136 -26,-148 -14,-150 C-26,-136 -28,-124 -28,-112Z", "#f3f9ff"))
    s += S(R(-67, -108, 134, 19, 9), "#9fb3cd", "#38445e", 7, (0, -6))
    s += "".join(F(E(x, -99, 3.4), "#38445e") for x in (-44, -15, 15, 44))
    s += hand(56, -46, SKIN)
    sh = S(E(0, 0, 38), "#c3d2e4", "#38445e", 7, (-4, -5)) + S(E(0, 0, 26), "#3f7fe0", "#1d3568", 4, (-5, -6)) + S(P((0, -17), (12, 0), (0, 17), (-12, 0)), "#ffc23d", "#7a4712", 4, (-3, -3))
    return s + g(sh, -42, -44)

def brunn():
    axe = (S(R(-6, -92, 12, 110, 5), "#a3633a", "#4a2415", 6, (-4, 0))
           + S("M2,-94 C24,-110 44,-104 50,-92 C40,-78 40,-60 50,-46 C36,-36 16,-42 2,-56Z", "#cddbea", "#38445e", 7, (-9, -3), "#8fa5c2"))
    s = shadow() + g(axe, 58, -36, 1, 14)
    s += body(SKIN, F(R(-70, -48, 140, 70, 0), "#d8433f") + F(R(-6, -48, 12, 40, 0), "#9c2a30"))
    s += eyes(-86, socket=SOCK)
    s += S(C((-50, -82), (-26, -68), (0, -74), (26, -68), (50, -82), (52, -48), (36, -34), (24, -20), (12, -26), (0, -10), (-12, -26), (-24, -20), (-36, -34), (-52, -48), t=.7), "#ff8a2b", "#7c2d0c", 7)
    s += S(C((0, -70), (18, -76), (34, -64), (20, -54), (0, -60), (-20, -54), (-34, -64), (-18, -76)), "#ffac4d", "#7c2d0c", 5)
    s += S("M-52,-104 C-54,-150 -28,-166 0,-166 C28,-166 54,-150 52,-104Z", "#2fa06a", "#0f3f33", 7,
           inner=L("M-22,-160 Q-30,-130 -28,-104 M0,-166 V-104 M22,-160 Q30,-130 28,-104", "#23855a", 6))
    s += S(R(-62, -116, 124, 25, 12), "#fff0cf", "#6e5236", 7, (0, -7)) + S(E(0, -172, 16), "#fff0cf", "#6e5236", 6, (-4, -5))
    return s + hand(56, -42, SKIN) + hand(-54, -44, SKIN)

def nyx():
    dg = (S(P((-6, -10), (-7, -46), (1, -62), (8, -46), (6, -10)), "#e7eef8", "#3b4a66", 6, (-6, 0), "#a9b8d6") + S(R(-14, -14, 28, 9, 4), "#ff5d8f", "#6b1436", 5) + S(R(-5, -7, 10, 18, 4), "#4a3560", None, 5))
    s = shadow() + S(C((-30, -62), (-64, -66), (-92, -86), (-88, -62), (-102, -48), (-66, -42), (-30, -46)), "#ff4f86", "#6b1436", 7)
    s += g(dg, 58, -48, 1.05, 48) + body("#7a4bc2", F(R(-70, -36, 140, 40, 0), "#4d2f86"), "#241038")
    s += S(C((0, -112), (32, -104), (42, -80), (30, -60), (0, -56), (-30, -60), (-42, -80), (-32, -104)), "#2b1740", "#241038", 6, (0, 0)) + eyes(-82)
    s += S(C((-50, -66), (0, -56), (50, -66), (52, -46), (0, -34), (-52, -46)), "#ff4f86", "#6b1436", 7, (0, -8))
    s += S(C((-6, -136), (4, -160), (24, -164), (16, -148), (24, -132)), "#7a4bc2", "#241038", 7)
    return s + hand(54, -44, "#4d2f86", 12) + g(dg, -40, -34, 1.05, -62) + hand(-38, -32, "#4d2f86", 12)

def fern():
    bow = (L("M-6,-52 L-6,52", "#fff7e0", 3) + S("M-8,-56 C34,-40 34,40 -8,56 C-4,48 16,28 16,0 C16,-28 -4,-48 -8,-56Z", "#b86a35", "#4a2415", 6, (-3, 0))
           + L("M-26,0 L36,0", "#4a2415", 8) + L("M-26,0 L36,0", "#f0c890", 3) + S(P((32, -9), (52, 0), (32, 9)), "#e7eef8", "#38445e", 5))
    s = shadow() + body(SKIN, F(R(-70, -56, 140, 70, 0), "#5cb544") + F(R(-70, -36, 140, 9, 0), "#8a4b2a") + F(R(24, -56, 60, 70, 0), "#48953a"))
    s += eyes(-78, socket=SOCK)
    s += S(C((-54, -72), (-52, -106), (0, -118), (52, -106), (54, -72), (42, -92), (26, -96), (14, -90), (0, -100), (-20, -92), (-42, -94), t=.6), "#ffb340", "#7c3a0c", 6)
    s += S(C((14, -150), (20, -186), (46, -202), (48, -176), (30, -146)), "#ee4a4a", None, 6)
    s += S("M-68,-102 C-40,-116 -34,-150 4,-170 C20,-160 38,-128 64,-108 C40,-96 -30,-94 -68,-102Z", "#4aa63c", "#14432b", 7)
    s += L("M-46,-108 Q4,-122 48,-112", "#14432b", 5)
    return s + g(bow, 34, -46, 1, -78) + hand(34, -44, SKIN) + hand(-40, -40, SKIN)

def pip():
    st = S(R(-6, -108, 12, 124, 5), "#a3633a", "#4a2415", 6, (-4, 0)) + S(C((-12, -112), (-20, -128), (-10, -128), (0, -118), (10, -128), (20, -128), (12, -112), (0, -104)), "#ffc23d", "#6b3a10", 6)
    st += F(E(0, -138, 34), "#8fe9ff", .35) + S(E(0, -138, 19), "#55d6ff", "#10527c", 6, (-5, -6)) + F(E(-6, -145, 5), "#ffffff")
    s = shadow() + g(st, 62, -30, 1, 10)
    s += body(SKIN, F(R(-70, -56, 140, 70, 0), "#3b66d9") + F(R(-70, -34, 140, 9, 0), "#ffc23d") + F(R(24, -56, 60, 22, 0), "#2c4cad") + F(R(24, -25, 60, 22, 0), "#2c4cad"))
    s += eyes(-78, socket=SOCK)
    s += S(C((-55, -58), (-54, -104), (0, -116), (54, -104), (55, -58), (42, -84), (30, -96), (12, -90), (0, -98), (-16, -90), (-32, -96), (-42, -84), t=.6), "#8a4b2a", None, 6)
    s += S("M-50,-108 C-36,-140 -40,-190 -78,-198 C-40,-226 14,-206 50,-108Z", "#3b66d9", "#14204f", 7)
    s += S("M-52,-110 C-46,-118 -44,-126 -41,-136 C-14,-126 20,-126 42,-134 C46,-126 50,-116 52,-108Z", "#ffc23d", "#6b3a10", 5)
    s += S(C((-76, -100), (-40, -114), (0, -116), (40, -114), (76, -100), (40, -92), (0, -90), (-40, -92)), "#4c7bf0", "#14204f", 7, (0, -6))
    star = [(math.cos(-math.pi / 2 + i * math.pi / 5) * (15 if i % 2 == 0 else 7) + 4, math.sin(-math.pi / 2 + i * math.pi / 5) * (15 if i % 2 == 0 else 7) - 160) for i in range(10)]
    return s + S(P(*star), "#ffe173", "#6b3a10", 4, (-2, -2)) + hand(58, -40, SKIN) + hand(-52, -40, SKIN)

def mira():
    st = S(R(-6, -100, 12, 118, 5), "#ffc23d", "#6b3a10", 6, (-4, 0)) + F(E(0, -122, 38), "#fff3a8", .4)
    rays = [(math.cos(i * math.pi / 8) * (30 if i % 2 == 0 else 18), -122 + math.sin(i * math.pi / 8) * (30 if i % 2 == 0 else 18)) for i in range(16)]
    st += S(P(*rays), "#ffdf5a", "#7a4712", 6, (-4, -5)) + F(E(0, -122, 10), "#fffbe0")
    s = shadow() + g(st, 62, -30, 1, 10) + body("#fff6e6", F(R(-70, -40, 140, 60, 0), "#ffe2b0") + F(R(-7, -52, 14, 60, 0), "#ff9b3d") + F(R(-70, -30, 140, 11, 0), "#ff9b3d"), "#3a2430")
    s += S(C((0, -116), (32, -106), (40, -80), (28, -60), (0, -54), (-28, -60), (-40, -80), (-32, -106)), SKIN, "#7c3a0c", 6, (-3, -4)) + eyes(-80, socket=SOCK, sc=.92)
    s += S(C((-34, -100), (0, -118), (34, -100), (16, -100), (4, -94), (-14, -102)), "#ffc23d", "#7c3a0c", 5)
    return s + hand(58, -40, SKIN) + hand(-52, -40, SKIN)


# ---------- monsters ----------
YEL = "#ffd83d"
def goblin():
    cl = S("M-8,-18 L-10,-66 C6,-76 26,-68 26,-52 L24,-18Z", "#dfe7f0", "#38445e", 6, (-6, -2), "#a3b2c8") + S(R(-4, -18, 12, 26, 4), "#8a4b2a", None, 5)
    ears = S(C((-40, -92), (-74, -122), (-106, -124), (-94, -96), (-70, -74), (-42, -72)), "#8fc24a", "#28451b", 7, inner=F(C((-52, -90), (-76, -110), (-94, -114), (-84, -96), (-60, -80)), "#d98f5e"))
    s = shadow() + g(cl, -62, -38, 1, -22) + ears + g(ears, flip=True) + body("#8fc24a", F(R(-70, -34, 140, 40, 0), "#9a5a34"))
    s += S(C((-50, -84), (0, -100), (50, -84), (46, -62), (0, -60), (-46, -62)), "#26202e", INK, 4, (0, 0)) + eyes(-79, YEL, sc=.95)
    s += F(P((-20, -50), (-12, -50), (-16, -38)), "#fff") + F(P((20, -50), (12, -50), (16, -38)), "#fff") + L("M-24,-51 H24", "#28451b", 5)
    s += S(C((20, -146), (34, -182), (62, -184), (58, -160), (36, -138)), "#6fae3f", "#28451b", 6)
    s += S("M-54,-94 C-58,-140 -28,-160 4,-158 C36,-156 58,-132 54,-94 C20,-108 -20,-108 -54,-94Z", "#e2443f", None, 7)
    return s + hand(-56, -38, "#8fc24a") + hand(54, -42, "#8fc24a")

def acorn_cap():
    s = S(C((-2, -158), (-8, -182), (8, -196), (20, -188), (10, -176), (14, -156)), "#8a5a33", "#3a1e10", 6)
    tex = "".join(L(f"M{x},{y} q7,8 14,0", "#875026", 5) for x, y in ((-46, -112), (-20, -118), (8, -118), (32, -112), (-32, -134), (-6, -140), (20, -134)))
    return s + S("M-64,-96 C-66,-140 -34,-162 0,-162 C34,-162 66,-140 64,-96 C40,-86 -40,-86 -64,-96Z", "#b87338", "#3a1e10", 7, inner=tex)

def sentry():
    sp = S(R(-5, -100, 10, 130, 4), "#a3633a", "#4a2415", 6, (-3, 0)) + S(P((0, -144), (15, -112), (0, -98), (-15, -112)), "#e7eef8", "#38445e", 6, (-5, 0), "#a3b2c8") + S(R(-10, -100, 20, 10, 4), "#e2443f", None, 5)
    s = shadow() + g(sp, 62, -42, 1, 8) + body("#c98a4c", F(R(-70, -38, 140, 50, 0), "#6e9440"))
    s += S(C((-46, -92), (0, -98), (46, -92), (44, -66), (0, -58), (-44, -66)), "#26202e", INK, 4, (0, 0)) + eyes(-78, YEL, sc=.95) + acorn_cap()
    sh = S(E(0, 0, 40), "#d99a55", "#4a2415", 7, (-5, -6), inner=L("M-40,-12 H40 M-40,12 H40", "#b87338", 5)) + S(P((-22, -13), (0, -4), (22, -13), (22, 13), (0, 4), (-22, 13)), "#e2443f", None, 5, (-3, -3))
    return s + g(sh, -40, -42) + hand(58, -42, "#8fc24a")

def archer():
    s = shadow() + body("#e2443f", F(R(-70, -34, 140, 50, 0), "#a82c34"))
    s += S(C((0, -104), (36, -96), (42, -76), (28, -58), (0, -54), (-28, -58), (-42, -76), (-36, -96)), "#26202e", "#4b0f1c", 5, (0, 0)) + eyes(-77, YEL, sc=.95) + acorn_cap()
    bow = L("M-6,-46 L-22,0 L-6,46", "#fff7e0", 3) + S("M-8,-50 C30,-36 30,36 -8,50 C-4,42 13,26 13,0 C13,-26 -4,-42 -8,-50Z", "#8a5a33", "#3a1e10", 6, (-3, 0)) + L("M-22,0 L34,0", "#3a1e10", 8) + L("M-22,0 L34,0", "#f0c890", 3) + S(P((30, -9), (50, 0), (30, 9)), "#fff0cf", "#6e5236", 5)
    return s + g(bow, -34, -40, 1, 105) + hand(-34, -42, "#8fc24a") + hand(48, -42, "#8fc24a")

def briar():
    n = 22; sp = []
    for i in range(n):
        a = -math.pi + i * 2 * math.pi / n; r = 72 if i % 2 == 0 else 57
        sp.append((math.cos(a) * r, -62 + math.sin(a) * r * .86))
    s = shadow(62) + legs(w=26)
    for x, y, r in ((-46, -106, -36), (0, -124, 0), (46, -106, 36)): s += g(S(P((-17, 14), (0, -36), (17, 14)), "#ff5548", "#5e1016", 6, (-6, 0)), x, y, 1, r)
    s += S(P(*sp), "#96592f", "#331a10", 8, inner=F(C((-50, -34), (0, -44), (50, -34), (40, 0), (-40, 0)), "#e0a55c"))
    s += S(C((-44, -78), (0, -84), (44, -78), (40, -48), (0, -42), (-40, -48)), "#26202e", INK, 4, (0, 0)) + eyes(-64, YEL, sc=.95)
    return s + "".join(S(P((x - 9, -42), (x + 9, -42), (x, -20)), "#fffbe8", "#331a10", 5, (0, 0)) for x in (-20, 20))

def shroom():
    st = S("M-6,20 C-14,-20 4,-50 -6,-100 L8,-100 C16,-50 0,-20 8,20Z", "#8a5a33", "#3a1e10", 6, (-4, 0)) + S(C((0, -100), (-20, -122), (-10, -138), (0, -128), (10, -142), (22, -122)), "#ffc23d", "#6b3a10", 6)
    s = shadow(66, 17) + g(st, -80, -44, 1.05, -6) + body("#f7e2bd", F(R(-70, -52, 140, 70, 0), "#2f9b8c") + F(R(18, -52, 60, 70, 0), "#237a72"))
    s += S(C((-44, -92), (0, -96), (44, -92), (42, -64), (0, -56), (-42, -64)), "#26202e", INK, 4, (0, 0)) + eyes(-77, YEL)
    s += S(C((-14, -52), (0, -60), (14, -52), (8, -36), (-8, -36)), "#ffc23d", "#6b3a10", 5)
    s += S("M-92,-92 C-40,-112 40,-112 92,-92 C60,-74 -60,-74 -92,-92Z", "#f1d3a4", "#6e3f28", 6, (0, -4), inner="".join(L(f"M{x * .6},-104 L{x},-74", "#cf9f70", 4) for x in range(-80, 90, 20)))
    dots = F(E(-40, -136, 17, 14), "#fff3d6") + F(E(8, -166, 21, 16), "#fff3d6") + F(E(52, -128, 14, 13), "#fff3d6") + F(E(2, -116, 11, 8), "#fff3d6")
    s += S("M-98,-92 C-100,-138 -50,-204 4,-204 C58,-204 100,-138 98,-92 C50,-112 -50,-112 -98,-92Z", "#e8423f", "#5e1016", 8, (-12, -12), inner=dots)
    return s + hand(-78, -48, "#8fc24a") + hand(56, -44, "#8fc24a")

def boar():
    IN = "#2a1216"; BR = "#9a5638"
    s = f'<ellipse cx="0" cy="0" rx="190" ry="42" fill="#1d3a2c" opacity=".3"/>'
    # cape and mane
    s += S("M-150,-250 C-210,-150 -200,-70 -176,-26 L-128,-52 L-86,-18 L-30,-44 L30,-44 L86,-18 L128,-52 L176,-26 C200,-70 210,-150 150,-250Z", "#c72f3e", "#4b0f1c", 9, (-10, -12))
    mane = []
    for i in range(23):
        a = math.radians(-200 + i * 220 / 22); r = 268 if i % 2 == 1 else 196
        mane.append((math.cos(a) * r * .98, -292 + math.sin(a) * r * .92))
    s += S(P(*mane), "#f0483f", "#4b0f1c", 10, (-12, -14))
    # legs, body
    for x in (-78, 78): s += S(f"M{x - 46},-86 L{x + 46},-86 L{x + 36},-8 Q{x},12 {x - 36},-8Z", "#5d3230", IN, 9, (-8, 0), inner=F(R(x - 60, -26, 120, 40, 0), "#2f2230"))
    s += S(C((0, -300), (128, -268), (168, -170), (130, -72), (0, -44), (-130, -72), (-168, -170), (-128, -268)), BR, IN, 11, (-16, -18),
           inner=F(E(-6, -118, 92, 76), "#cf8a58") + L("M-46,-108 q40,18 80,0 M-34,-84 q28,14 56,0", "#a9643f", 7))
    s += S(R(-172, -86, 344, 32, 12), "#4a2f3a", IN, 8, (0, -8)) + S(E(0, -70, 27), "#ffc23d", "#6b3a10", 8, (-5, -6), inner=F(P((0, -84), (11, -70), (0, -56), (-11, -70)), "#e2443f"))
    # right arm with fist
    s += S(C((118, -250), (186, -236), (232, -170), (222, -122), (176, -120), (128, -170)), BR, IN, 10)
    s += S(C((168, -146), (206, -158), (242, -136), (244, -96), (212, -74), (174, -86)), "#b06a45", IN, 10, inner=L("M196,-78 L200,-102 M218,-78 L220,-102", IN, 7))
    s += S(P((150, -190), (222, -206), (234, -170), (164, -146)), "#6a5a78", "#231a30", 8) + "".join(S(P((x - 12, y), (x + 4, y - 34), (x + 14, y - 2)), "#e7eef8", "#38445e", 6, (-4, 0)) for x, y in ((172, -190), (206, -200)))
    # head
    for f in (False, True): s += g(S(C((-92, -396), (-150, -440), (-168, -396), (-146, -346), (-104, -340)), BR, IN, 10, inner=F(C((-112, -388), (-144, -414), (-148, -384), (-126, -358)), "#e58a78")), flip=f)
    s += S(C((0, -432), (92, -412), (136, -336), (124, -256), (62, -212), (0, -204), (-62, -212), (-124, -256), (-136, -336), (-92, -412)), BR, IN, 11, (-14, -16),
           inner=F(C((-70, -440), (-40, -380), (0, -350), (40, -380), (70, -440)), "#7a3f30"))
    # eyes
    for sg in (-1, 1):
        d = f"M{sg * 22},-318 L{sg * 100},-356 C{sg * 108},-320 {sg * 84},-296 {sg * 58},-296 C{sg * 36},-296 {sg * 24},-304 {sg * 22},-318Z"
        s += f'<path d="{d}" fill="#3a1a1e" stroke="#3a1a1e" stroke-width="22" stroke-linejoin="round"/>' + F(d, "#ffcf33") + F(E(sg * 56, -315, 9, 11), "#c7302f")
        s += L(f"M{sg * 16},-332 L{sg * 108},-374", IN, 20)
    # snout and tusks
    s += S(C((0, -296), (52, -284), (66, -248), (44, -216), (0, -208), (-44, -216), (-66, -248), (-52, -284)), "#ef9a86", IN, 9, (-8, -10), inner=F(E(-20, -254, 11, 16), "#7c2f36") + F(E(20, -254, 11, 16), "#7c2f36"))
    tusks = ""
    for f in (False, True): tusks += g(S("M50,-226 C80,-200 128,-222 130,-318 C166,-262 158,-164 92,-160 C60,-160 38,-190 50,-226Z", "#fff2cc", "#5a3a22", 9, (-8, -8), "#e6c98c"), flip=f)
    # crown
    s += S(P((-66, -416), (-78, -492), (-38, -462), (0, -512), (38, -462), (78, -492), (66, -416)), "#ffc933", "#6b3a10", 10, (-12, -6), "#ea9a22") + S(E(0, -440, 13), "#e2443f", "#5e1016", 6, (-3, -4)) + F(E(-38, -436, 7), "#fff1a8") + F(E(38, -436, 7), "#c97b18")
    # raised arm with the barrel mallet
    ml = S(R(-13, -150, 26, 250, 9), "#8a4b2a", "#3a1a10", 9, (-7, 0))
    ml += S("M-92,-236 Q0,-262 92,-236 Q104,-186 92,-136 Q0,-112 -92,-136 Q-104,-186 -92,-236Z", "#d08a48", "#3a1a10", 11, (-6, -16), inner=L("M-100,-206 H100 M-100,-170 H100", "#a9662f", 6))
    for x in (-60, 60): ml += S(R(x - 14, -250, 28, 128, 6), "#8d9bb8", "#2c3550", 8, (-6, 0))
    s += S(C((-118, -236), (-200, -250), (-262, -212), (-262, -154), (-212, -140), (-128, -160)), BR, IN, 10)
    s += g(ml, -246, -178, 1, -20)
    return s + tusks + g(S(C((-262, -168), (-230, -204), (-190, -186), (-180, -146), (-210, -120), (-250, -130)), "#b06a45", IN, 10, inner=L("M-256,-158 L-230,-152 M-252,-138 L-228,-134", IN, 7)), -24)


# ---------- environment ----------
random.seed(11)
def blob(cx, cy, rx, ry, n=9, j=.12): return C(*[(cx + math.cos(i * 2 * math.pi / n) * rx * random.uniform(1 - j, 1 + j), cy + math.sin(i * 2 * math.pi / n) * ry * random.uniform(1 - j, 1 + j)) for i in range(n)], t=1)
def cloud(rx, ry, n, bump=.17):
    pts, d = [(math.cos(i * 2 * math.pi / n) * rx, math.sin(i * 2 * math.pi / n) * ry) for i in range(n)], ""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        q = pts[(i + 1) % n]; r = math.dist(pts[i], q) * .6
        d += f" A{r:.1f},{r:.1f} 0 0 1 {q[0]:.1f},{q[1]:.1f}"
    return d + "Z"
def tree(col, r=130, fruit=None, thorns=False):
    st = dark(col, .36)
    s = f'<ellipse cx="14" cy="96" rx="{r * .95}" ry="{r * .32}" fill="#2f5f3c" opacity=".45"/>' + S(f"M-26,30 L26,30 C24,66 34,86 52,102 L10,96 L-10,104 L-50,98 C-32,84 -24,66 -26,30Z", "#94593a", "#3f2219", 8)
    if thorns:
        for a in range(-170, 0, 34): s += g(S(P((-18, 16), (0, -44), (18, 16)), "#8c4436", "#3f1a18", 7, (-6, 0)), math.cos(math.radians(a)) * r * .96, -60 + math.sin(math.radians(a)) * r * .82, 1, a + 90)
    inner = "".join(g(L("M-24,0 q12,16 24,0 q12,16 24,0", dark(col, .8), 7), x, y) for x, y in ((-50, -70), (30, -34), (10, -110), (-26, 8), (62, -88)))
    hi = F(cloud(r * .42, r * .26, 7), mix(col, "#fff6b0", .32)).replace("/>", f' transform="translate({-r * .34} {-r * .5})"/>')
    s += g(S(cloud(r, r * .86, 11), col, st, 9, (-16, -20), inner=hi + g(inner, 0, 50)), 0, -60)
    for x, y in ((-60, -40), (44, -98), (66, -14), (-8, -8), (-34, -122)) if fruit else (): s += S(E(x, y, 14), fruit, None, 6, (-4, -4)) + F(E(x - 5, y - 6, 3.5), "#fff")
    return s
def rock(c="#9fb0c4"): return f'<ellipse cx="6" cy="4" rx="72" ry="18" fill="#2f5f3c" opacity=".4"/>' + S(P((-66, 0), (-58, -40), (-20, -66), (28, -58), (62, -26), (66, 2), (0, 12)), c, "#3c4a60", 8, (-12, -14), inner=F(P((-40, -34), (-16, -54), (14, -50), (-14, -34)), "#d2deea"))
def stump():
    return ('<ellipse cx="6" cy="6" rx="86" ry="22" fill="#2f5f3c" opacity=".4"/>' + S("M-58,-64 L58,-64 C56,-30 66,-8 86,8 L40,4 L20,16 L-16,6 L-46,14 L-84,6 C-62,-10 -56,-34 -58,-64Z", "#a8693f", "#432318", 8, inner=L("M-30,-34 V-8 M6,-30 V0 M34,-36 V-14", "#7f4a2c", 6))
            + S(E(0, -66, 60, 25), "#ecc58b", "#432318", 8, (0, 0)) + L(E(0, -66, 38, 15), "#c4915a", 5) + L(E(0, -66, 17, 6), "#c4915a", 5))
def barrel(c="#c8794a"):
    return ('<ellipse cx="6" cy="2" rx="60" ry="17" fill="#2f5f3c" opacity=".4"/>' + S("M-46,-112 C-60,-76 -60,-36 -46,-2 Q0,14 46,-2 C60,-36 60,-76 46,-112Z", c, "#432318", 8, (-14, 0), inner=L("M-18,-112 V10 M18,-112 V10", dark(c, .78), 5))
            + L("M-54,-84 Q0,-70 54,-84 M-54,-30 Q0,-16 54,-30", "#432318", 18) + L("M-52,-84 Q0,-70 52,-84 M-52,-30 Q0,-16 52,-30", "#8d9bb8", 9) + S(E(0, -112, 46, 17), mix(c, "#ffe0a8", .4), "#432318", 8, (0, 0)))
def mush(c="#e8574a", s_=1):
    return g('<ellipse cx="4" cy="2" rx="46" ry="12" fill="#2f5f3c" opacity=".4"/>' + S("M-18,-50 C-16,-24 -26,-8 -20,2 Q0,10 20,2 C26,-8 16,-24 18,-50Z", "#fbe6c2", "#6e4a30", 7) + S("M-60,-44 C-60,-90 -28,-108 0,-108 C28,-108 60,-90 60,-44 C30,-32 -30,-32 -60,-44Z", c, None, 8, inner=F(E(-22, -76, 12, 10), "#fff3d6") + F(E(14, -90, 9, 7), "#fff3d6") + F(E(30, -60, 10, 8), "#fff3d6")), sc=s_)
def crate():
    return '<ellipse cx="8" cy="2" rx="76" ry="18" fill="#2f5f3c" opacity=".4"/>' + S(R(-64, -70, 128, 72, 8), "#c98a4c", "#432318", 8, (-8, 0), inner=L("M-64,-34 H64", "#99602f", 6)) + S(P((-64, -68), (-52, -108), (52, -108), (64, -68)), "#e5b06c", "#432318", 8, (0, 0), inner=L("M-20,-108 L-24,-68 M20,-108 L24,-68", "#c08748", 6))
def tuft(c="#5f9a43"): return L("M-12,0 q-2,-12 -9,-18 M0,0 V-24 M12,0 q2,-12 9,-18", c, 6)
def flower(c): return "".join(F(E(math.cos(a) * 7, math.sin(a) * 6, 5.5), c) for a in [i * 2 * math.pi / 5 for i in range(5)]) + F(E(0, 0, 4), "#ffd34d")
def splat(col, r, op=1, seed=1):
    rn = random.Random(seed); pts = []
    for i in range(28):
        a = i * 2 * math.pi / 28; k = r * (rn.uniform(.95, 1.4) if i % 2 else rn.uniform(.55, .72)); pts.append((math.cos(a) * k, math.sin(a) * k * .62))
    s = F(C(*pts, t=1), col)
    for _ in range(9):
        a = rn.uniform(0, 6.28); k = r * rn.uniform(1.4, 1.95); q = r * rn.uniform(.05, .15); s += F(E(round(math.cos(a) * k, 1), round(math.sin(a) * k * .62, 1), round(q * 1.4, 1), round(q, 1)), col)
    return f'<g opacity="{op}">{s}</g>'

def ground():
    s = f'<rect width="{W}" height="{H}" fill="#93c561"/>'
    for cx, cy, rx, ry, c in ((210, 330, 200, 90, "#88ba58"), (850, 260, 190, 110, "#88ba58"), (180, 760, 170, 130, "#9dce69"), (900, 820, 190, 120, "#88ba58"), (240, 1230, 210, 110, "#88ba58"), (860, 1300, 200, 130, "#9dce69"), (300, 1010, 120, 60, "#9dce69"), (760, 1080, 120, 56, "#88ba58")): s += F(blob(cx, cy, rx, ry), c)
    pth = "M430,-10 C420,160 370,260 380,430 C388,600 330,700 352,880 C372,1050 420,1120 404,1290 C396,1400 420,1500 424,1660 L664,1660 C672,1480 700,1400 688,1270 C676,1110 740,1020 722,850 C704,680 744,570 716,420 C694,270 660,170 668,-10Z"
    s += f'<path d="{pth}" fill="#7da94e" transform="translate(10 14)"/>' + S(pth, "#e6c388", "#b48a55", 9, (-20, 0), "#d9b377")
    for x, y, rx, ry in ((520, 250, 74, 30), (600, 690, 90, 34), (470, 900, 80, 30), (590, 1180, 86, 32), (500, 1420, 78, 28)): s += F(blob(x, y, rx, ry), "#dab478")
    for x, y, k in ((450, 760, 1), (650, 960, .8), (470, 1130, .9), (640, 1420, 1), (560, 1520, .7), (470, 330, .8)): s += g(S(C((-26, 0), (-16, -16), (12, -18), (28, -4), (16, 10), (-14, 11)), "#c9a77a", "#a37c4e", 5), x, y, k)
    # stone slabs, like floor plates
    for x, y, r in ((250, 1090, -6), (845, 985, 5)):
        s += g(S(R(-74, -52, 148, 104, 20), "#84ae72", "#5f8c55", 7, (0, -8), inner="".join(F(R(-46, q, 92, 13, 6), "#6f9b62") for q in (-32, -8, 16))), x, y, 1, r)
    for x, y in ((250, 470), (300, 640), (800, 420), (770, 660), (230, 900), (840, 1110), (300, 1330), (770, 1420), (250, 1500), (860, 1530), (780, 230), (300, 220)): s += g(tuft(), x, y)
    for x, y, c in ((270, 560, "#fff"), (820, 560, "#ff8f8f"), (212, 1010, "#ff8f8f"), (800, 1230, "#fff"), (330, 1430, "#fff"), (740, 1500, "#ff8f8f"), (250, 260, "#fff"), (890, 700, "#fff")): s += g(flower(c), x, y, 1.15)
    return s

def props():
    items = [(-6, 330, tree("#e4564c", 142, None, True), 1), (1070, 310, tree("#57ad55", 146), 1), (44, 600, tree("#57ad55", 128, "#ffb340"), 1), (1046, 590, tree("#e4564c", 138, None, True), 1),
             (108, 742, mush(), .95), (30, 800, mush("#ffa63f"), 1.15), (985, 760, barrel("#c8794a"), 1), (1064, 800, barrel("#b5655a"), 1.06), (1000, 850, barrel("#d99550"), 1.02),
             (0, 1010, tree("#6fc05b", 132), 1), (1078, 1090, tree("#e4564c", 142, None, True), 1), (100, 1196, stump(), 1), (22, 1330, tree("#e4564c", 122, None, True), 1),
             (978, 1262, rock(), 1.05), (1050, 1390, tree("#57ad55", 128, "#ffb340"), 1), (118, 1500, crate(), .95), (24, 1540, barrel(), 1), (972, 1540, mush(), 1), (1052, 1556, mush("#ffa63f"), 1.1)]
    return "".join(g(s, x, y, k) for x, y, s, k in sorted(items, key=lambda i: i[1]))

def wall():
    st, c = "#333b58", "#a9b9d4"
    s = '<rect y="1604" width="1080" height="24" fill="#3a6a3c" opacity=".35"/>'
    for x in (124, 196, 268, 340, 686, 758, 830, 902):
        s += S(R(x, 1590, 54, 48, 10), "#bccae0", st, 8, (0, -10))
    br = "".join(F(R(x, y, w, 22, 7), "#93a5c4") for x, y, w in ((140, 1672, 70), (222, 1672, 40), (330, 1660, 56), (170, 1712, 60), (322, 1716, 72), (706, 1664, 60), (780, 1700, 74), (870, 1664, 66), (700, 1726, 50), (890, 1716, 46)))
    s += S(R(-20, 1626, 1120, 190, 4), c, st, 9, (0, 0), inner=F(R(-20, 1626, 1120, 18, 0), "#d3deee") + br)
    for x in (-34, 976):
        s += S(R(x, 1568, 138, 240, 12), c, st, 9, (-16, 0), inner=F(R(x, 1568, 138, 20, 0), "#d3deee")) + "".join(S(R(x - 6 + i * 50, 1544, 44, 46, 9), "#bccae0", st, 8, (0, -10)) for i in range(3)) + F(R(x + 56, 1644, 24, 58, 12), st)
    for x in (250, 830): s += S(P((x - 40, 1624), (x + 40, 1624), (x + 40, 1712), (x, 1742), (x - 40, 1712)), "#e2443f", "#5e1016", 8, (-12, 0)) + S(R(x - 50, 1614, 100, 18, 8), "#ffc23d", "#6b3a10", 7, (0, -5)) + S(P((x, 1652), (x + 17, 1676), (x, 1700), (x - 17, 1676)), "#ffc23d", "#6b3a10", 6, (-4, -4))
    s += S("M420,1812 V1590 Q540,1530 660,1590 V1812Z", "#bccae0", st, 10, (-14, 0))
    s += S("M456,1812 V1668 Q456,1604 540,1604 Q624,1604 624,1668 V1812Z", "#c07a45", "#432318", 10, (-8, 0), inner=L("M498,1600 V1820 M540,1600 V1820 M582,1600 V1820", "#8f5530", 6) + L("M440,1676 H640", "#432318", 26) + L("M440,1676 H640", "#7f8fb0", 14))
    return s + S(E(524, 1716, 9), "#ffc23d", "#6b3a10", 5) + S(E(556, 1716, 9), "#ffc23d", "#6b3a10", 5)


# ---------- effects ----------
def tracer(x1, y1, x2, y2, w=9, col="#fff", op=.85):
    a = math.atan2(y2 - y1, x2 - x1) + math.pi / 2; dx, dy = math.cos(a) * w / 2, math.sin(a) * w / 2
    return F(P((x1, y1), (x2 + dx, y2 + dy), (x2 - dx, y2 - dy)), col, op)
def arrow(x, y, ang, sc=1):
    return g(F(P((-150, 0), (-20, -5), (-20, 5)), "#fff", .75) + L("M-34,0 L20,0", "#4a2415", 10) + L("M-34,0 L20,0", "#f0c890", 4) + S(P((14, -11), (40, 0), (14, 11)), "#eef4fb", "#38445e", 5, (0, -3)) + S(P((-44, -10), (-26, 0), (-44, 10), (-34, 0)), "#ee4a4a", None, 5), x, y, sc, ang)
def star4(r, col, st=None):
    p = P(*[(math.cos(i * math.pi / 4) * (r if i % 2 == 0 else r * .34), math.sin(i * math.pi / 4) * (r if i % 2 == 0 else r * .34)) for i in range(8)])
    return S(p, col, st, 5, (0, 0)) if st else F(p, col)
def burst(r, seed=3):
    rn = random.Random(seed); s = ""
    for k, c in ((1, "#ff7a2b"), (.76, "#ffc23d"), (.48, "#fff6cf")):
        n = 20; p = [(math.cos(i * 2 * math.pi / n) * r * k * (rn.uniform(1, 1.22) if i % 2 else .7), math.sin(i * 2 * math.pi / n) * r * k * (rn.uniform(1, 1.22) if i % 2 else .7)) for i in range(n)]
        s += S(P(*p), c, "#8a2410", 8, (0, 0)) if k == 1 else F(P(*p), c)
    return s
def puff(r, col="#fff4e0"): return S(cloud(r, r * .8, 8), col, dark(col, .5), 6, (-7, -8))
def fireball():
    return (F("M-190,0 C-120,-26 -60,-50 0,-46 C40,-42 48,42 0,46 C-60,50 -120,26 -190,0Z", "#ff9a3d", .45) + S("M-128,4 C-92,-16 -84,-6 -62,-34 C-40,-50 0,-50 22,-36 C48,-14 44,24 18,38 C-10,50 -44,46 -60,30 C-80,22 -96,20 -128,4Z", "#ff6a2b", "#7a1a0c", 8, (0, 0), inner=F("M-74,4 C-52,-8 -44,-22 -22,-28 C10,-34 32,-14 26,8 C18,32 -20,34 -38,20 C-52,12 -60,10 -74,4Z", "#ffc23d") + F(E(2, 0, 17, 15), "#fff6cf")))
def slash(r, col="#ffffff", w=26): return F(f"M{-r},0 A{r},{r} 0 0 1 {r},0 A{r * 1.02},{r - w} 0 0 0 {-r},0Z", col)
def hp(x, y, w, k, col="#69d84f"): return F(R(x - w / 2 - 5, y - 5, w + 10, 19, 9), INK) + F(R(x - w / 2, y, w, 9, 4), "#4b3a4a") + F(R(x - w / 2, y, max(8, w * k), 9, 4), col) + F(R(x - w / 2 + 3, y + 1, max(3, w * k - 6), 3, 1), "#fff", .45)

BX, BY = 548, 652
def telegraph():
    s = ""
    for a, l, h, o in ((0, 575, 34, .36), (-10, 500, 28, .20), (11, 515, 28, .20)):
        t = [(BX, BY - 150)] + [(BX + math.sin(math.radians(a + d)) * l, BY - 150 + math.cos(math.radians(a + d)) * l) for d in range(-h, h + 1, 4)]
        s += F(P(*t), "#ff2f45", o)
    t = [(BX + math.sin(math.radians(d)) * 520, BY - 150 + math.cos(math.radians(d)) * 575) for d in range(-34, 35, 2)]
    return s + L("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in t), "#ff5a68", 7)

def hud():
    s = S(R(24, 24, 104, 104, 26), "#3f8cf2", "#14204f", 9, (0, -12), "#2a5fc4", inner=F(R(40, 34, 72, 14, 7), "#86bbff"))
    s += S(R(52, 50, 17, 46, 7), "#fff", "#14204f", 6, (0, 0)) + S(R(83, 50, 17, 46, 7), "#fff", "#14204f", 6, (0, 0))
    s += T(470, 66, "CAMP 1 - WAVE 10/10", 38, "#fff", skew=-6)
    s += F(R(206, 92, 528, 40, 20), INK) + F(R(214, 100, 512, 24, 12), "#5a2033") + F(R(214, 100, 338, 24, 12), "#f0413f") + F(R(220, 103, 324, 7, 3), "#ff8f80")
    s += T(470, 123, "13 260", 25, "#fff", sw=7, drop=False)
    s += g(S(E(0, 0, 33), "#9a5638", INK, 8) + F(P((-22, -8), (-4, 1), (-20, 6)), YEL) + F(P((22, -8), (4, 1), (20, 6)), YEL) + S(E(0, 14, 13, 9), "#ef9a86", "#2a1216", 4, (0, 0)) + S(P((-22, -24), (-27, -52), (-11, -40), (0, -58), (11, -40), (27, -52), (22, -24)), "#ffc933", "#6b3a10", 6), 208, 114, .92)
    # castle health and gold
    s += F(R(806, 28, 252, 50, 25), INK) + F(R(816, 38, 232, 30, 15), "#2c4a3a") + F(R(816, 38, 178, 30, 15), "#5fd04c") + F(R(824, 42, 162, 8, 4), "#b2f28f")
    s += T(944, 63, "760/1000", 25, "#fff", sw=7, drop=False)
    s += g(S("M-30,28 V-24 H-16 V-12 H-7 V-24 H7 V-12 H16 V-24 H30 V28Z", "#bccae0", "#28304a", 7, (-7, 0)) + S("M-10,28 V10 Q0,-4 10,10 V28Z", "#8a4b2a", "#28304a", 5, (0, 0)), 806, 54, 1)
    s += S(E(880, 112, 23), "#ffc933", "#6b3a10", 7, (-3, -4)) + S(E(880, 112, 11), "#ffe173", "#d98a1c", 4, (0, 0)) + T(912, 126, "270", 40, "#ffe173", anchor="start")
    # bottom bar
    s += S(R(-20, 1776, 1120, 180, 34), "#39406b", INK, 10, (0, 0), inner=F(R(-20, 1776, 1120, 16, 0), "#525b91"))
    s += g(S(C((0, -34), (30, -26), (34, 0), (20, 14), (18, 30), (-18, 30), (-20, 14), (-34, 0), (-30, -26)), "#f4f0e6", INK, 7, (-5, -5)) + F(E(-13, -2, 9), INK) + F(E(13, -2, 9), INK) + L("M-6,20 V28 M6,20 V28", INK, 5), 80, 1854, 1.1)
    s += T(136, 1870, "x 8", 50, "#fff", anchor="start") + F(R(270, 1816, 5, 76, 2), "#525b91") + T(310, 1870, "0:26", 50, "#ffe173", anchor="start")
    s += S(R(780, 1802, 272, 102, 28), "#ffb52e", "#6b3a10", 10, (0, -14), "#e2851a", inner=F(R(800, 1812, 232, 12, 6), "#ffe08a"))
    return s + T(896, 1870, "x1", 54, "#fff") + S(P((950, 1828), (986, 1849), (950, 1870)), "#fff", INK, 8, (0, 0))


# ---------- scene ----------
def scene():
    s = ground()
    s += g(splat("#3b3a3a", 62, .55, 4), 232, 560) + g(splat("#a8323a", 74, .75, 8), 790, 640) + g(splat("#6da33a", 60, .9, 5), 300, 800) + g(splat("#3b3a3a", 50, .45, 9), 812, 880)
    s += props() + telegraph() + g(splat("#e23a44", 72, .8, 2), 396, 812) + g(splat("#e23a44", 58, .8, 7), 690, 872)
    # units, sorted by depth
    U = [(BX, BY, boar(), .9, False), (222, 588, goblin(), .8, False), (866, 520, archer(), .8, False), (880, 742, shroom(), .88, False), (232, 772, briar(), .8, False),
         (386, 798, sentry(), .82, False), (520, 776, goblin(), .82, True), (650, 806, sentry(), .82, False),
         (318, 1022, brunn(), .88, False), (462, 1060, rowan(), .9, False), (612, 1060, rowan(), .9, False), (756, 1022, brunn(), .88, False), (886, 1094, nyx(), .86, True), (188, 1094, nyx(), .86, False),
         (396, 1290, pip(), .9, False), (688, 1290, pip(), .9, False), (268, 1358, fern(), .88, False), (540, 1352, mira(), .9, False), (816, 1360, fern(), .88, False)]
    for x, y, d, k, f in sorted(U, key=lambda u: u[1]): s += g(d, x, y, k, 0, f)
    # shots
    s += tracer(278, 1300, 440, 700, 9) + tracer(806, 1300, 640, 880, 9, op=.7) + arrow(444, 688, -75) + arrow(636, 870, -112, .9) + arrow(806, 610, -68, .85)
    s += g(fireball(), 762, 676, .72, -118)
    s += g(burst(62), 742, 470) + "".join(g(star4(r, "#fff3b0"), x, y) for x, y, r in ((812, 420, 18), (690, 408, 13), (818, 506, 12)))
    s += g(slash(66, "#fff", 26), 330, 850, 1, -24, op=.95) + g(slash(60, "#ffd1e2", 24), 846, 918, 1, 24, op=.95) + g(slash(60, "#ffd1e2", 24), 214, 918, 1, -20, op=.95)
    s += g(puff(24), 150, 764) + g(puff(17), 122, 740) + g(puff(18), 304, 776) + g(burst(32, 5), 548, 858) + g(burst(27, 6), 716, 846)
    for x, y, k in ((400, 930, .9), (538, 960, 1), (690, 942, .8), (548, 1168, .9), (330, 1150, .7), (770, 1160, .7)): s += g(S(P((-6, -18), (6, -18), (6, -6), (18, -6), (18, 6), (6, 6), (6, 18), (-6, 18), (-6, 6), (-18, 6), (-18, -6), (-6, -6)), "#8dff7a", "#1e6b35", 6, (0, 0)), x, y, k * .9)
    # stun ring on the goblin
    s += L(E(222, 440, 50, 14), "#7a4712", 11) + L(E(222, 440, 50, 14), "#ffe173", 5) + "".join(g(star4(15, "#ffe173", "#7a4712"), x, y) for x, y in ((174, 436), (246, 454), (266, 432)))
    for x, y, w, k, c in ((318, 1036, 70, .7, "#69d84f"), (462, 1074, 70, .45, "#ffc23d"), (612, 1074, 70, .8, "#69d84f"), (756, 1036, 70, .55, "#69d84f")): s += hp(x, y, w, k, c)
    s += T(818, 316, "2462", 76, "#ffd84a", -7, skew=-8) + T(212, 226, "282", 54, "#fff", -5, skew=-8) + T(150, 678, "94", 42, "#fff", 4, skew=-8) + T(934, 556, "102", 42, "#fff", 5, skew=-8) + T(336, 652, "63", 36, "#fff", -4, skew=-8)
    return s + wall() + hud()


if __name__ == "__main__":
    content = scene()
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{"".join(defs)}</defs>{content}</svg>'
    name = OUT / "battle_toon_v01"
    name.with_suffix(".svg").write_text(svg, encoding="utf8")
    html = HERE / "_render.html"
    html.write_text(f'<!doctype html><meta charset="utf8"><style>*{{margin:0}}svg{{display:block}}</style>{svg}', encoding="utf8")
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={W},{H}", f"--screenshot={name.with_suffix('.png')}", html.as_uri()], check=True, capture_output=True, timeout=60)
    html.unlink()
    print("ok", name.with_suffix(".png"))
