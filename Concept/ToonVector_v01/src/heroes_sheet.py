"""SlotBattler - the 10 heroes (form 1) in the flat toon vector style, code-drawn.
Run:  python heroes_sheet.py  -> ../heroes_toon_v01.png, ../heroes/*.png (transparent, 640x640)
"""
import math, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import battle_scene as B
from battle_scene import S, F, L, C, P, E, R, T, g, dark, mix, INK, EGG, star4, splat, tuft, flower

STEEL, STEEL_D, STEEL_L = "#c3d2e4", "#38445e", "#dfeaf5"
GOLD, GOLD_D = "#ffc23d", "#6b3a10"
WOOD, WOOD_D = "#a3633a", "#4a2415"
SKIN = "#ffcf9c"


# ---------- shared parts ----------
def feet(col="#3a3350", w=22):
    return "".join(S(f"M{s * w - 12},-26 L{s * w + 12},-26 L{s * w + 12},-4 Q{s * w + 13},4 {s * w + 5},4 L{s * w - 9},4 Q{s * w - 14},3 {s * w - 12},-6Z", col, INK, 6, (-4, -2)) for s in (-1, 1))
def egg(col, inner="", st=INK, boots="#3a3350"):
    return feet(boots) + F(EGG, INK).replace("/>", ' transform="translate(2 3) scale(1.04)"/>') + S(EGG, col, st, 8, inner=inner)
def cloth(y, col, belt=None, trim=None):
    s = F(R(-70, y, 140, 90, 0), col) + F(f"M22,{y} H70 V0 H0 Q26,-20 22,{y}Z", dark(col, .8))
    if trim: s += F(R(-70, y, 140, 9, 0), trim)
    if belt: s += F(R(-70, -36, 140, 11, 0), belt)
    return s
def eyes(y=-82, dx=4, slant=13, h=12, sock="#a85a3c", col="#fffdf2", glow=None, sc=1):
    o = ""
    for s in (-1, 1):
        d = f"M{s * 6},0 L{s * 34},{-slant} C{s * 40},{h * .1:.1f} {s * 32},{h} {s * 21},{h} C{s * 12},{h} {s * 6},{h * .6:.1f} {s * 6},0Z"
        if glow: o += f'<path d="{d}" fill="{glow}" opacity=".45" stroke="{glow}" stroke-width="15" stroke-linejoin="round"/>'
        if sock: o += f'<path d="{d}" fill="{sock}" stroke="{sock}" stroke-width="9" stroke-linejoin="round"/>'
        o += F(d, col)
    return g(o, dx, y, sc)
def brows(y, col, dx=4, slant=17, w=9):
    return g("".join(L(f"M{s * 6},0 L{s * 36},{-slant}", col, w) for s in (-1, 1)), dx, y)
def hand(x, y, col=SKIN, r=15): return S(E(x, y, r), col, dark(col, .36), 7, (-3, -4))
def shape(s, sx=1.0, sy=1.0): return f'<g transform="scale({sx} {sy})">{s}</g>'
def glow(x, y, r, col): return F(E(x, y, r), col, .22) + F(E(x, y, r * .7), col, .3)
def spark(x, y, r, col="#fff", st=None): return g(star4(r, col, st), x, y)


# ---------- 10 heroes ----------
def rowan():
    sword = (S(P((-10, -20), (-10, -104), (0, -124), (10, -104), (10, -20)), STEEL_L, STEEL_D, 7, (-9, 0), "#a9bdd6")
             + S(R(-25, -24, 50, 13, 6), GOLD, GOLD_D, 6) + S(R(-6, -12, 12, 22, 5), "#8a4b2a", None, 6) + S(E(0, 14, 8), GOLD, GOLD_D, 5))
    b = S(C((-22, -150), (-40, -186), (-78, -204), (-96, -184), (-78, -178), (-84, -160), (-56, -156), (-36, -136)), "#ff8f2e", "#7c2d0c", 7, inner=L("M-32,-150 Q-54,-176 -84,-186", "#ffbf5c", 6))
    b += egg(SKIN, cloth(-56, "#3f7fe0", "#8a4b2a", GOLD))
    b += S(C((-55, -100), (-52, -66), (-40, -70), (-40, -100)), "#8a4b2a", None, 6) + S(C((55, -100), (52, -66), (44, -72), (42, -100)), "#8a4b2a", None, 6)
    b += eyes(-79, dx=8) + L("M-6,-58 Q4,-62 14,-58", "#8a4428", 5)
    b += S("M-57,-98 C-60,-150 -32,-172 0,-172 C32,-172 60,-150 57,-98Z", STEEL, STEEL_D, 8, inner=F("M-38,-114 C-38,-140 -26,-154 -12,-156 C-26,-140 -27,-126 -27,-114Z", "#f3f9ff"))
    b += S(R(-7, -174, 14, 74, 5), GOLD, GOLD_D, 6, (-4, 0)) + S(R(-70, -110, 140, 22, 10), "#9fb3cd", STEEL_D, 8, (0, -7))
    b += "".join(F(E(x, -99, 4), STEEL_D) for x in (-48, -24, 24, 48))
    sh = S(E(0, 0, 47), STEEL, STEEL_D, 8, (-5, -6)) + S(E(0, 0, 33), "#3f7fe0", "#1d3568", 6, (-6, -7)) + S(P((-7, -26), (7, -26), (7, -7), (26, -7), (26, 7), (7, 7), (7, 26), (-7, 26), (-7, 7), (-26, 7), (-26, -7), (-7, -7)), "#fff3d6", "#1d3568", 5, (-3, -3))
    return g(sword, 74, -56, 1.08, 20) + shape(b, 1.04, 1) + hand(74, -54) + g(sh, -66, -38, .88)

def brunn():
    axe = S(R(-8, -120, 16, 168, 6), WOOD, WOOD_D, 7, (-5, 0)) + "".join(F(R(-8, y, 16, 7, 0), "#ffe0a8") for y in (-4, 8))
    axe += S("M4,-122 C32,-142 62,-134 72,-116 C56,-98 56,-72 72,-52 C54,-38 24,-46 4,-66Z", "#cddbea", STEEL_D, 8, (-12, -3), "#8fa5c2") + S(R(-13, -118, 26, 50, 7), "#7f8fb0", STEEL_D, 7, (-5, 0))
    b = egg(SKIN, cloth(-50, "#d8433f", "#6b3a22"), boots="#5b3524")
    b += eyes(-86, slant=11)
    b += S(C((-54, -92), (-32, -72), (0, -72), (32, -72), (54, -92), (58, -52), (44, -38), (30, -18), (15, -26), (0, -6), (-15, -26), (-30, -18), (-44, -38), (-58, -52), t=.7), "#ff8a2b", "#7c2d0c", 8, inner=L("M-30,-52 q6,14 4,22 M30,-52 q-6,14 -4,22 M0,-44 V-22", "#dd6516", 6))
    b += S(C((0, -76), (22, -84), (46, -66), (26, -56), (0, -64), (-26, -56), (-46, -66), (-22, -84)), "#ffb055", "#7c2d0c", 7) + S(E(3, -80, 11, 9), "#f0a071", "#8a4428", 5)
    b += S("M-54,-118 C-56,-164 -28,-180 0,-180 C28,-180 56,-164 54,-118Z", "#2fa06a", "#0f3f33", 8, inner=L("M-24,-172 Q-34,-138 -31,-112 M0,-176 V-112 M24,-172 Q34,-138 31,-112", "#23855a", 7))
    b += S(R(-66, -131, 132, 28, 13), "#fff0cf", "#6e5236", 8, (0, -8), inner="".join(L(f"M{x},-127 V-107", "#e0c79a", 5) for x in range(-48, 60, 16))) + g(S(B.cloud(20, 18, 8), "#fff0cf", "#6e5236", 7, (-5, -6)), 0, -188)
    return shape(b, 1.16, .98) + g(axe, 78, -52, .96, 8) + hand(76, -56, r=17) + hand(-68, -48, r=17)

def nyx():
    dg = S(P((-8, -12), (-9, -60), (2, -82), (10, -60), (8, -12)), "#e7eef8", STEEL_D, 7, (-8, 0), "#a9b8d6") + S(R(-18, -16, 36, 11, 5), "#ff4f86", "#6b1436", 6) + S(R(-6, -7, 12, 22, 5), "#4a3560", "#1c0d2c", 6)
    b = S(C((-30, -60), (-70, -62), (-112, -92), (-104, -66), (-128, -50), (-82, -38), (-34, -42)), "#ff4f86", "#6b1436", 8, inner=L("M-40,-50 Q-76,-50 -108,-70", "#d42e68", 6))
    b += egg("#7a4bc2", F(R(-70, -40, 140, 60, 0), "#4d2f86") + F(R(-70, -26, 140, 9, 0), "#ff4f86"), "#241038", "#2a1b44")
    b += S(C((2, -114), (36, -104), (46, -80), (34, -58), (2, -54), (-30, -58), (-42, -80), (-32, -104)), "#2b1740", "#241038", 7, (0, 0)) + eyes(-80, slant=17, h=9, sock=None, col="#fff", glow="#c77bff")
    b += S(C((-52, -66), (0, -58), (54, -66), (56, -44), (0, -32), (-54, -44)), "#ff4f86", "#6b1436", 8, (0, -9), inner=L("M-30,-46 Q0,-36 34,-46", "#d42e68", 5))
    b += S(C((-20, -132), (-34, -160), (-62, -172), (-46, -178), (-14, -168), (8, -138)), "#7a4bc2", "#241038", 8)
    return g(dg, -56, -34, 1.08, -58) + shape(b, .98, .96) + g(dg, 66, -52, 1.12, 34) + hand(64, -48, "#4d2f86", 14) + hand(-54, -32, "#4d2f86", 14)

def fern():
    q = S(R(-15, -44, 30, 74, 8), "#8a4b2a", WOOD_D, 7, (-6, 0), inner=F(R(-20, -34, 40, 8, 0), GOLD))
    ar = "".join(L(f"M{x},-40 V-64", WOOD_D, 7) + S(P((x - 8, -60), (x, -82), (x + 8, -60)), c, None, 5, (-3, 0)) for x, c in ((-9, "#fff0cf"), (6, "#ee4a4a")))
    b = g(ar + q, -52, -72, 1.05, -28) + egg(SKIN, cloth(-56, "#5cb544", "#8a4b2a"), boots="#6b4028") + L("M-46,-54 L40,-22", "#6b3a22", 9)
    b += S(C((-56, -62), (-58, -104), (0, -122), (58, -104), (58, -62), (48, -88), (34, -98), (20, -88), (4, -102), (-16, -92), (-38, -98), (-46, -84), t=.6), "#f0692b", "#6e2408", 7) + eyes(-78) + "".join(F(E(x, -60, 2.8), "#c9764a") for x in (-22, -30, 32, 40))
    b += S(C((-26, -146), (-56, -180), (-60, -214), (-36, -208), (-14, -184), (-4, -158)), "#ee4a4a", None, 7, inner=L("M-18,-152 L-50,-204", "#ff8f80", 6))
    b += S("M-74,-100 C-48,-116 -44,-158 4,-176 C30,-164 46,-130 86,-106 C48,-92 -34,-90 -74,-100Z", "#4aa63c", "#14432b", 8, inner=L("M-52,-112 Q4,-126 62,-114", "#2f7a30", 8))
    bow = L("M2,-78 L-40,0 L2,78", "#fff7e0", 4) + S("M-2,-84 C52,-62 52,62 -2,84 C2,72 26,44 26,0 C26,-44 2,-72 -2,-84Z", "#d9893f", WOOD_D, 7, (-4, 0)) + S(R(27, -14, 17, 28, 6), "#8a4b2a", WOOD_D, 5, (-3, 0))
    bow += L("M-40,0 L62,0", WOOD_D, 11) + L("M-40,0 L62,0", "#f0c890", 5) + S(P((58, -13), (88, 0), (58, 13)), "#e7eef8", STEEL_D, 6, (0, -4))
    return shape(b, .96, 1) + g(bow + hand(36, 0) + hand(-40, 0), 78, -52, .88, -12)

def pip():
    st = S("M-7,46 C-12,-10 2,-50 -7,-116 L8,-116 C16,-50 4,-10 8,46Z", WOOD, WOOD_D, 7, (-5, 0)) + S(C((-8, -108), (-30, -128), (-30, -164), (-18, -150), (-14, -130), (14, -130), (18, -150), (30, -164), (30, -128), (8, -108), t=.7), WOOD, WOOD_D, 7)
    st += glow(0, -154, 48, "#8fe9ff") + S(E(0, -154, 23), "#55d6ff", "#10527c", 7, (-6, -7)) + F(E(-8, -162, 6), "#fff") + spark(34, -186, 13) + spark(-36, -180, 9)
    b = egg(SKIN, cloth(-56, "#3b66d9", GOLD), boots="#5b3524") + S(R(-10, -39, 22, 17, 4), "#ffe173", GOLD_D, 5, (-2, -2))
    b += S(C((-57, -50), (-58, -104), (0, -118), (58, -104), (58, -50), (46, -82), (34, -96), (16, -86), (4, -100), (-14, -88), (-34, -96), (-44, -82), t=.6), "#8a4b2a", None, 7) + eyes(-78, slant=11, h=14)
    b += S("M-54,-110 C-42,-152 -52,-196 -104,-196 C-92,-226 -34,-232 0,-196 C26,-170 44,-140 56,-110Z", "#3b66d9", "#14204f", 8, inner=L("M-30,-206 Q-14,-196 -10,-180", "#2c4cad", 7)) + S(E(-104, -190, 12), GOLD, GOLD_D, 6)
    b += S("M-57,-112 C-52,-122 -49,-132 -47,-142 C-16,-130 22,-130 47,-140 C52,-130 56,-120 59,-110Z", GOLD, GOLD_D, 7, (-6, -5))
    b += S(C((-90, -100), (-46, -118), (0, -121), (46, -118), (90, -100), (46, -90), (0, -88), (-46, -90)), "#4c7bf0", "#14204f", 8, (0, -7))
    star = P(*[(math.cos(-math.pi / 2 + i * math.pi / 5) * (19 if i % 2 == 0 else 9) + 8, math.sin(-math.pi / 2 + i * math.pi / 5) * (19 if i % 2 == 0 else 9) - 168) for i in range(10)])
    return shape(b + S(star, "#ffe173", GOLD_D, 6, (-3, -3)), 1, .95) + g(st, 78, -40, 1, 8) + hand(76, -44) + hand(-58, -40)

def bo():
    SK = "#d9945c"
    hp = S(R(-6, -110, 12, 172, 5), WOOD, WOOD_D, 7, (-4, 0)) + S(P((0, -178), (20, -132), (32, -112), (10, -122), (8, -104), (-8, -104), (-10, -122), (-32, -112), (-20, -132)), STEEL_L, STEEL_D, 7, (-7, 0), "#a3b2c8") + S(R(-11, -108, 22, 18, 5), "#e0c48a", "#6e5236", 6)
    rope = "M66,2 C44,34 -10,30 -38,14 C-66,-2 -70,-24 -64,-40"
    b = S(C((-46, -128), (-80, -150), (-112, -142), (-94, -124), (-110, -102), (-78, -106), (-48, -110)), "#e8343c", "#5e1016", 8)
    b += egg(SK, F(R(-70, -56, 140, 90, 0), "#fff6e6") + "".join(F(R(-70, y, 140, 9, 0), "#3b66d9") for y in (-50, -33, -16)) + F("M26,-56 H70 V0 H4 Q30,-20 26,-56Z", "#1b1b50", .18), boots="#5b3524")
    b += eyes(-88, sock="#8a4428") + brows(-97, "#3a2018", w=10)
    b += S(C((-24, -66), (4, -62), (36, -68), (28, -48), (6, -42), (-16, -48), t=.6), "#fffbe8", "#5a2413", 6, (0, 0), inner=L("M-10,-66 V-40 M6,-66 V-40 M22,-66 V-40", "#d9b79a", 4) + F(R(7, -70, 14, 34, 0), GOLD))
    b += S("M-57,-102 C-62,-150 -34,-172 0,-172 C34,-172 62,-150 57,-102 C20,-116 -20,-116 -57,-102Z", "#e8343c", "#5e1016", 8, inner="".join(F(E(x, y, r), "#fff3e0") for x, y, r in ((-32, -128, 7), (-8, -148, 8), (20, -130, 7), (38, -150, 7), (-30, -158, 5))))
    b += L("M-54,-104 Q0,-120 54,-104", "#a81e2c", 7)
    return shape(b, 1.12, 1) + g(hp, 80, -62, 1.02, 14) + L(rope, "#6e5236", 14) + L(rope, "#f0d8a0", 7) + hand(80, -58, SK, 17) + hand(-68, -46, SK, 17)

def morrow():
    sh = S(R(-7, -60, 14, 128, 5), WOOD, WOOD_D, 7, (-4, 0)) + S("M-24,-66 H24 C32,-104 22,-132 0,-150 C-22,-132 -32,-104 -24,-66Z", STEEL, STEEL_D, 8, (-9, -3), "#8fa5c2", inner=L("M0,-72 V-112", "#8fa5c2", 6)) + S(R(-18, 60, 36, 13, 6), WOOD, WOOD_D, 6)
    ln = L("M0,-52 C-16,-52 -16,-34 0,-34 C16,-34 16,-52 0,-52", STEEL_D, 6) + glow(0, 0, 54, "#6dffb0") + S(R(-20, -24, 40, 48, 8), "#2b5b52", "#152036", 7, (0, 0), inner=F(R(-13, -20, 26, 40, 6), "#c9ffdd") + F("M0,-18 C14,-2 12,16 0,16 C-12,16 -14,-2 0,-18Z", "#3ddc8a"))
    ln += S(R(-25, -35, 50, 14, 5), "#6a6f96", "#152036", 6, (0, -4)) + S(R(-25, 20, 50, 12, 5), "#6a6f96", "#152036", 6, (0, -4))
    b = egg("#4a4a70", F(R(-70, -26, 140, 9, 0), "#3ddc8a") + F("M20,-140 H70 V0 H0 Q34,-50 20,-140Z", "#37365a"), "#12101f", "#2a2438")
    b += S("M-54,-60 C-66,-120 -48,-158 -10,-172 C-2,-198 -26,-212 -54,-210 C-22,-238 26,-222 36,-176 C60,-150 66,-110 56,-60 C40,-44 -36,-44 -54,-60Z", "#4a4a70", "#12101f", 8)
    b += S(C((4, -138), (38, -120), (46, -88), (34, -62), (4, -54), (-26, -62), (-38, -88), (-30, -120)), "#171326", "#2aa869", 8, (0, 0)) + eyes(-90, slant=12, h=13, sock=None, col="#c9ffdd", glow="#3ddc8a")
    b += S(C((-13, -54), (-14, -40), (-8, -32), (-7, -24), (9, -24), (10, -32), (16, -40), (15, -54), (1, -62)), "#fff6e0", "#12101f", 6, (-2, -3)) + F(E(-5, -44, 4, 5), "#12101f") + F(E(7, -44, 4, 5), "#12101f")
    return shape(b, .96, 1.04) + g(sh, 78, -52, 1, 8) + g(ln, -80, -40, .92) + hand(80, -48, "#e6e0f0", 14) + hand(-80, -86, "#e6e0f0", 14)

def otto():
    def gear(r, n=8): return P(*[(math.cos((i + o) * 2 * math.pi / n) * q, math.sin((i + o) * 2 * math.pi / n) * q) for i in range(n) for o, q in ((-.3, r * .74), (-.2, r), (.2, r), (.3, r * .74))])
    wr = S(R(-9, -84, 18, 112, 7), "#9fb3cd", STEEL_D, 7, (-6, 0)) + S(P((-14, -78), (-34, -100), (-32, -136), (-14, -146), (-14, -118), (0, -108), (14, -118), (14, -146), (32, -136), (34, -100), (14, -78)), STEEL, STEEL_D, 8, (-8, -4), "#8fa5c2") + S(R(-11, -14, 22, 42, 7), "#e8343c", "#5e1016", 7)
    b = g(S(gear(44), "#d9893f", WOOD_D, 8, (-6, -7)), -48, -92, 1, 10) + egg(SKIN, cloth(-56, "#4aa65a"), boots="#6b4028")
    b += S(R(-30, -46, 64, 36, 11), "#a3633a", WOOD_D, 7, (-6, -6), inner=F(R(-20, -30, 44, 5, 0), "#ffe0a8")) + L("M-30,-42 L-46,-56 M34,-42 L48,-56", WOOD_D, 10)
    b += eyes(-82, slant=9, h=13) + S(C((-10, -64), (4, -61), (20, -66), (14, -52), (0, -52)), "#7c2f36", "#5a2413", 5, (0, 0), inner=F(R(-12, -68, 36, 8, 0), "#fff"))
    spikes = P((-58, -84), (-84, -118), (-58, -122), (-72, -164), (-38, -152), (-30, -198), (-2, -164), (24, -204), (34, -158), (72, -174), (60, -128), (88, -120), (60, -84), (50, -104), (-46, -104))
    b += S(spikes, "#ff8a1f", "#7c2d0c", 8, (-8, -10), inner=L("M-28,-168 L-20,-134 M24,-172 L18,-138 M58,-150 L42,-130", "#ffc05a", 7))
    b += S(R(-60, -118, 120, 17, 7), "#6b4028", "#2e1710", 7, (0, -5))
    for x in (-22, 26): b += S(E(x, -112, 21), "#d9a441", "#5a3410", 7, (-3, -4)) + S(E(x, -112, 12), "#6fe0ff", "#1d5a78", 5, (-3, -4)) + F(E(x - 4, -117, 3.5), "#fff")
    gr = S(gear(27), GOLD, GOLD_D, 7, (-5, -5)) + S(E(0, 0, 9), "#7a4712", GOLD_D, 5, (0, 0))
    return shape(b, 1.0, .92) + g(wr, 74, -50, 1, 14) + hand(74, -48) + g(gr, -74, -70, 1, 12) + hand(-64, -44)

def mira():
    BL = "#3f7fe0"
    rays = P(*[(math.cos(i * math.pi / 8) * (42 if i % 2 == 0 else 26), math.sin(i * math.pi / 8) * (42 if i % 2 == 0 else 26)) for i in range(16)])
    st = S(R(-7, -110, 14, 158, 6), GOLD, GOLD_D, 7, (-4, 0)) + g(glow(0, 0, 62, "#fff3a8") + S(rays, "#ffd23f", "#7a4712", 7, (-5, -6)) + S(E(0, 0, 17), "#fffbe0", "#c98a1c", 5, (-3, -4)), 0, -140)
    b = egg("#f6f8ff", F("M20,-140 H70 V0 H0 Q34,-50 20,-140Z", "#cfd8f0") + F(R(-70, -30, 140, 12, 0), BL), "#2d3050", "#6b4a8a")
    b += S("M-60,-52 C-72,-120 -44,-172 2,-174 C50,-172 76,-120 62,-52 C40,-36 -38,-36 -60,-52Z", "#f6f8ff", "#2d3050", 8, shade="#cfd8f0")
    b += S(C((2, -132), (38, -118), (48, -86), (34, -58), (2, -48), (-30, -58), (-44, -86), (-34, -118)), SKIN, BL, 9, (-3, -4))
    b += S("M-38,-84 C-44,-118 -16,-130 2,-130 C24,-130 50,-116 42,-84 C34,-100 22,-108 8,-110 C-8,-100 -28,-100 -38,-84Z", "#ffd55c", "#8a4b12", 6)
    b += eyes(-82, slant=5, h=15, sock="#b86a45", sc=.92) + "".join(F(E(x, -62, 7, 4.5), "#ff9a8a", .8) for x in (-22, 30)) + L("M-3,-61 Q4,-55 11,-61", "#8a4428", 5)
    b += S(P((2, -46), (14, -32), (2, -16), (-10, -32)), GOLD, GOLD_D, 6, (-3, -3))
    pl = S(P((-8, -24), (8, -24), (8, -8), (24, -8), (24, 8), (8, 8), (8, 24), (-8, 24), (-8, 8), (-24, 8), (-24, -8), (-8, -8)), "#8dff7a", "#1e6b35", 7, (-3, -4))
    return shape(b, 1.02, .98) + g(st, 80, -44, 1, 8) + hand(80, -48) + glow(-84, -96, 44, "#b8ffa0") + g(pl, -84, -96, .9, -8) + hand(-70, -52)

def jinx():
    def card(col, pip): return S(R(-19, -56, 38, 56, 6), "#fffaf0", "#2d3050", 6, (-3, -3), "#d8d4e6") + g(pip, -1, -36, .82)
    heart = F("M0,13 C-20,-2 -13,-15 -5,-13 C-1,-12 0,-8 0,-6 C0,-8 1,-12 5,-13 C13,-15 20,-2 0,13Z", "#e8343c"); dia = F(P((0, -14), (10, 0), (0, 14), (-10, 0)), "#e8343c"); spade = F("M0,-14 C22,2 12,14 2,7 L6,15 H-6 L-2,7 C-12,14 -22,2 0,-14Z", "#2d2440")
    fan = "".join(g(card(0, p), 0, 6, 1.06, a) for p, a in ((spade, -46), (heart, -10), (dia, 26)))
    b = egg(SKIN, cloth(-56, "#fff6e6") + F(P((-70, -60), (-14, -60), (2, -26), (20, -60), (70, -60), (70, 10), (-70, 10)), "#2f9a4a") + F("M34,-60 H70 V0 H10 Q38,-24 34,-60Z", "#23783c"), boots="#5b3524")
    b += S(P((-14, -58), (3, -49), (20, -58), (20, -40), (3, -47), (-14, -40)), "#e8343c", None, 6, (0, -3)) + F(E(3, -26, 4.5), GOLD)
    b += S(C((-57, -54), (-66, -90), (-54, -118), (0, -124), (56, -118), (68, -90), (58, -54), (50, -78), (42, -98), (26, -88), (12, -100), (-8, -90), (-26, -100), (-44, -80), t=.7), "#8b52d6", "#2a1048", 7)
    b += eyes(-78, dx=0, slant=11, h=12) + L("M-6,-60 Q10,-54 24,-66", "#7c3020", 6)
    b += S("M-64,-108 C-70,-158 -30,-180 6,-176 C46,-172 66,-146 62,-108 C24,-122 -30,-122 -64,-108Z", "#35ad55", "#0f4028", 8, inner=L("M4,-176 Q-24,-148 -26,-112 M4,-176 Q30,-150 30,-112", "#23833f", 6))
    b += S("M-20,-124 C10,-134 62,-132 90,-114 C70,-102 10,-102 -20,-108Z", "#23833f", "#0f4028", 8, (0, -6)) + S(E(4, -178, 9, 6), GOLD, GOLD_D, 5)
    clv = "".join(S(E(x, y, 9), "#9dff6a", "#1e6b35", 5, (-2, -2)) for x, y in ((-8, 0), (8, 0), (0, -10)))
    coin = S(E(0, 0, 21), GOLD, GOLD_D, 7, (-4, -5)) + S(E(0, 0, 10), "#ffe173", "#d98a1c", 4, (0, 0))
    return shape(b + g(clv, -34, -136), .97, 1) + g(fan, 86, -40, 1.02, 14) + hand(84, -36) + hand(-62, -50) + g(coin, -84, -112, 1) + L("M-104,-96 q-6,-14 0,-28 M-64,-96 q6,-14 0,-28", "#fff", 5)


HEROES = [("knight", "ROWAN", "TANKER", rowan, "#6f9fe0"), ("axe", "BRUNN", "ATTACKER", brunn, "#d9705a"), ("blade", "NYX", "ATTACKER", nyx, "#a884dc"), ("bow", "FERN", "ATTACKER", fern, "#86bd6a"), ("mage", "PIP", "SUPPORT", pip, "#6fb4dc"),
          ("hook", "BO", "ATTACKER", bo, "#5fb0b0"), ("necro", "MORROW", "SUPPORT", morrow, "#6a9a8c"), ("tink", "OTTO", "SUPPORT", otto, "#e0a35a"), ("heal", "MIRA", "SUPPORT", mira, "#e6c56a"), ("luck", "JINX", "ATTACKER", jinx, "#c886b8")]

def sheet():
    CW, CH, M = 400, 470, 30; w = CW * 5 + M * 6; h = 130 + (CH + M) * 2 + 300
    s = F(R(0, 0, w, h, 0), "#2b3050") + T(w / 2, 92, "SLOTBATTLER HEROES", 68, "#ffe173", skew=-6)
    for i, (_, name, role, fn, col) in enumerate(HEROES):
        x, y = M + (i % 5) * (CW + M), 130 + (i // 5) * (CH + M)
        burst = "".join(F(P((0, 0), (math.cos(a) * 520, math.sin(a) * 520), (math.cos(a + .2) * 520, math.sin(a + .2) * 520)), "#fff", .09) for a in [k * math.pi / 8 for k in range(16)])
        s += S(R(x, y, CW, CH, 34), col, INK, 10, (0, 0), inner=g(burst, x + CW / 2, y + 220) + f'<ellipse cx="{x + CW / 2}" cy="{y + 356}" rx="122" ry="25" fill="#1b1420" opacity=".28"/>' + F(R(x, y + 388, CW, 90, 0), dark(col, .55)))
        s += g(fn(), x + CW / 2 - 2, y + 350, 1.22) + T(x + CW / 2, y + 434, name, 44, "#fff", skew=-6) + T(x + CW / 2, y + 460, role, 19, mix(col, "#ffffff", .6), sw=5, drop=False, sp=2)
    # size check: the units at the size they have on the 1080 px battle screen
    y = 130 + (CH + M) * 2
    s += S(R(M, y, w - 2 * M, 270, 34), "#93c561", INK, 10, (0, 0), inner=F(B.blob(500, y + 60, 300, 70), "#88ba58") + F(B.blob(1500, y + 190, 360, 70), "#9dce69") + F(R(M, y + 130, w, 92, 0), "#e6c388"))
    s += T(M + 30, y + 40, "IN-GAME SIZE", 24, "#fff", anchor="start", sw=7)
    for i, (_, _, _, fn, _) in enumerate(HEROES): s += g('<ellipse cx="4" cy="0" rx="58" ry="14" fill="#1d3a2c" opacity=".28"/>' + fn(), 160 + i * 206, y + 236, .8)
    return w, h, s

def render(name, w, h, body, out):
    html = B.HERE / f"_{name}.html"
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{"".join(B.defs)}</defs>{body}</svg>'
    html.write_text(f'<!doctype html><meta charset="utf8"><style>*{{margin:0;background:transparent}}svg{{display:block}}</style>{svg}', encoding="utf8")
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={B.HERE / ('_prof_' + name)}",
                    f"--window-size={w},{h}", f"--screenshot={out}", html.as_uri()], check=True, capture_output=True, timeout=50)
    html.unlink(); return svg

if __name__ == "__main__":
    import shutil
    w, h, s = sheet()
    cut = "".join(g(fn(), 320 + (i % 5) * 640, 545 + (i // 5) * 640, 1.8) for i, (_, _, _, fn, _) in enumerate(HEROES))
    d = B.OUT / "heroes"; d.mkdir(exist_ok=True); tmp = B.HERE / "_cut.png"
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(render, "sheet", w, h, s, B.OUT / "heroes_toon_v01.png"); b = ex.submit(render, "cut", 3200, 1280, cut, tmp)
        (B.OUT / "heroes_toon_v01.svg").write_text(a.result(), encoding="utf8"); b.result()
    im = Image.open(tmp).convert("RGBA")
    for i, (key, *_r) in enumerate(HEROES):
        c = im.crop(((i % 5) * 640, (i // 5) * 640, (i % 5 + 1) * 640, (i // 5 + 1) * 640)); c.save(d / f"hero_{key}_f1.png")
        x0, y0, x1, y1 = c.getbbox()
        print(key, c.getbbox(), "TOUCHES EDGE" if x0 == 0 or y0 == 0 or x1 == 640 or y1 == 640 else "ok")
    im.close(); tmp.unlink()
    for n in ("sheet", "cut"): shutil.rmtree(B.HERE / f"_prof_{n}", ignore_errors=True)
