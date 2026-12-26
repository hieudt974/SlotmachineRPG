"""Things to hold. Drawn at the hand (0, 0), pointing up."""
from kit import *


def sword(n=104, w=10, blade=STEEL_L, edge="#a9bdd6", st=STEEL_D, guard=GOLD, gst=GOLD_D, grip="#8a4b2a", gw=25, glowc=None):
    s = F(P((-w - 9, -20), (-w - 9, -n), (0, -n - 34), (w + 9, -n), (w + 9, -20)), glowc, .35) if glowc else ""
    return (s + S(P((-w, -20), (-w, -n), (0, -n - 20), (w, -n), (w, -20)), blade, st, 7, (-w * .9, 0), edge) + S(R(-gw, -24, gw * 2, 13, 6), guard, gst, 6) + S(R(-6, -12, 12, 22, 5), grip, None, 6) + S(E(0, 14, 8), guard, gst, 5))
def dagger(n=60, guard="#ff4f86", gst="#6b1436", blade="#e7eef8", grip="#4a3560"):
    return S(P((-8, -12), (-9, -n), (2, -n - 22), (10, -n), (8, -12)), blade, STEEL_D, 7, (-8, 0), "#a9b8d6") + S(R(-18, -16, 36, 11, 5), guard, gst, 6) + S(R(-6, -7, 12, 22, 5), grip, None, 6)
def axe(head="#cddbea", hs="#8fa5c2", st=STEEL_D, wood=WOOD, double=False, n=120, sc=1, collar="#7f8fb0", fire=False):
    s = S(R(-8, -n, 16, n + 48, 6), wood, WOOD_D, 7, (-5, 0)) + "".join(F(R(-8, y, 16, 7, 0), "#ffe0a8") for y in (-4, 8))
    bit = S("M4,-122 C32,-142 62,-134 72,-116 C56,-98 56,-72 72,-52 C54,-38 24,-46 4,-66Z", head, st, 8, (-12, -3), hs)
    top = g(bit, flip=True) if double else ""
    fl = F(C((0, -150), (40, -190), (52, -160), (96, -150), (84, -110), (104, -80), (76, -60), (60, -30), (20, -50), (0, -60)), "#ffb02e", .55) if fire else ""
    return s + g(fl + top + bit + S(R(-13, -118, 26, 50, 7), collar, st, 7, (-5, 0)), 0, 120 - n, sc)
def bow(p, wood="#d9893f", st=WOOD_D, tip="#e7eef8", shaft="#f0c890", h=78, orn="", grip="#8a4b2a", arrow=True, string="#fff7e0"):
    pull = {0: 40, 1: 46}.get(int(p.t * 6 + .01), 4) if p.clip == "attack" else (38 + 14 * p.t if p.t < .8 else 2) if p.clip == "power" else 14
    has = arrow and (p.clip not in ("attack", "power") or pull > 10)
    s = L(f"M2,{-h} L{-pull},0 L2,{h}", string, 4) + S(f"M-2,{-h - 6} C52,{-h * .8} 52,{h * .8} -2,{h + 6} C2,{h * .92} 26,{h * .56} 26,0 C26,{-h * .56} 2,{-h * .92} -2,{-h - 6}Z", wood, st, 7, (-4, 0)) + orn + S(R(27, -14, 17, 28, 6), grip, st, 5, (-3, 0))
    if has: s += L(f"M{-pull},0 L{62 - (pull - 14) * .5},0", WOOD_D, 11) + L(f"M{-pull},0 L{62 - (pull - 14) * .5},0", shaft, 5) + g(S(P((58, -13), (88, 0), (58, 13)), tip, STEEL_D, 6, (0, -4)), -(pull - 14) * .5)
    if p.clip == "power" and p.t < .8: s += glow(74 - pull * .5, 0, 20 + 22 * p.t, "#ffe173", .4)
    return s
def staff(head, n=116, wood=WOOD, st=WOOD_D, foot=46, straight=False):
    d = R(-7, -n, 14, n + foot, 6) if straight else f"M-7,{foot} C-12,{-n * .1:.0f} 2,{-n * .45:.0f} -7,{-n} L8,{-n} C16,{-n * .45:.0f} 4,{-n * .1:.0f} 8,{foot}Z"
    return S(d, wood, st, 7, (-5, 0)) + g(head, 0, -n - 36)
def orb(col, st, r=23, halo=None):
    return glow(0, 0, r * 2.1, halo or col) + S(E(0, 0, r), col, st, 7, (-6, -7)) + F(E(-r * .35, -r * .35, r * .27), "#fff")
def claw(col=WOOD, st=WOOD_D): return S(C((-8, 46), (-30, 26), (-30, -10), (-18, 4), (-14, 24), (14, 24), (18, 4), (30, -10), (30, 26), (8, 46), t=.7), col, st, 7)
def sun(r=42, n=8, col="#ffd23f", st="#7a4712", core="#fffbe0"): return S(star(n, r, r * .62), col, st, 7, (-5, -6)) + S(E(0, 0, r * .4), core, "#c98a1c", 5, (-3, -4))
def shovel():
    return S(R(-7, -60, 14, 128, 5), WOOD, WOOD_D, 7, (-4, 0)) + S("M-24,-66 H24 C32,-104 22,-132 0,-150 C-22,-132 -32,-104 -24,-66Z", STEEL, STEEL_D, 8, (-9, -3), "#8fa5c2", inner=L("M0,-72 V-112", "#8fa5c2", 6)) + S(R(-18, 60, 36, 13, 6), WOOD, WOOD_D, 6)
def scythe(blade="#e7eef8", edge="#a9b8d6", st=STEEL_D, wood="#5b4a7a", wst="#241038", n=150, glowc=None):
    b = "M-6,-150 C30,-186 92,-184 128,-140 C96,-152 52,-146 8,-122Z"
    return S(R(-7, -n, 14, n + 62, 6), wood, wst, 7, (-4, 0)) + g((g(F(b, glowc, .4), 0, 0, 1.12) if glowc else "") + S(b, blade, st, 8, (-3, -8), edge) + S(R(-13, -158, 26, 34, 8), GOLD, GOLD_D, 6), 0, 150 - n)
def harpoon():
    return S(R(-6, -110, 12, 172, 5), WOOD, WOOD_D, 7, (-4, 0)) + S(P((0, -178), (20, -132), (32, -112), (10, -122), (8, -104), (-8, -104), (-10, -122), (-32, -112), (-20, -132)), STEEL_L, STEEL_D, 7, (-7, 0), "#a3b2c8") + S(R(-11, -108, 22, 18, 5), "#e0c48a", "#6e5236", 6)
def anchor(col="#9fb3cd", st=STEEL_D, sc=1):
    s = S(R(-8, -120, 16, 150, 6), WOOD, WOOD_D, 7, (-4, 0)) + L("M-34,-104 H34", st, 20) + L("M-34,-104 H34", col, 9)
    return g(s + S("M-10,-96 H10 V-172 C34,-166 50,-182 54,-206 L74,-190 C66,-150 36,-128 0,-128 C-36,-128 -66,-150 -74,-190 L-54,-206 C-50,-182 -34,-166 -10,-172Z", col, st, 8, (-7, -6)), 0, 0, sc)
def trident(col=GOLD, st=GOLD_D, wood="#2f8f95", wst="#0f3f48", gem="#6fe0ff"):
    return S(R(-7, -110, 14, 170, 6), wood, wst, 7, (-4, 0)) + S("M-9,-104 L-9,-122 C-40,-122 -46,-146 -42,-184 L-26,-160 C-26,-146 -20,-140 -9,-140 L-9,-172 L0,-200 L9,-172 L9,-140 C20,-140 26,-146 26,-160 L42,-184 C46,-146 40,-122 9,-122 L9,-104Z", col, st, 7, (-5, -5)) + S(E(0, -112, 11), gem, "#1d5a78", 5, (-3, -4))
def wrench(handle="#e8343c", hst="#5e1016", col=STEEL, sc=1):
    return g(S(R(-9, -84, 18, 112, 7), STEEL_S, STEEL_D, 7, (-6, 0)) + S(P((-14, -78), (-34, -100), (-32, -136), (-14, -146), (-14, -118), (0, -108), (14, -118), (14, -146), (32, -136), (34, -100), (14, -78)), col, STEEL_D, 8, (-8, -4), "#8fa5c2") + S(R(-11, -14, 22, 42, 7), handle, hst, 7), 0, 0, sc)
HEART = F("M0,13 C-20,-2 -13,-15 -5,-13 C-1,-12 0,-8 0,-6 C0,-8 1,-12 5,-13 C13,-15 20,-2 0,13Z", "#e8343c"); DIA = F(P((0, -14), (10, 0), (0, 14), (-10, 0)), "#e8343c"); SPADE = F("M0,-14 C22,2 12,14 2,7 L6,15 H-6 L-2,7 C-12,14 -22,2 0,-14Z", "#2d2440")
def card(pip, face="#fffaf0", st="#2d3050"): return S(R(-19, -56, 38, 56, 6), face, st, 6, (-3, -3), "#d8d4e6") + g(pip, -1, -34, .9)
def fan(n=3, spread=36, face="#fffaf0", st="#2d3050"):
    pips = [SPADE, HEART, DIA, SPADE, HEART]; return "".join(g(card(pips[i], face, st), 0, 6, 1.02, (i - (n - 1) / 2) * spread) for i in range(n))
def coin(r=21): return S(E(0, 0, r), GOLD, GOLD_D, 7, (-4, -5)) + S(E(0, 0, r * .48), GOLD_L, "#d98a1c", 4, (0, 0))
def die(sc=1, col="#e8343c", st="#5e1016"): return g(S(R(-24, -24, 48, 48, 11), col, st, 7, (-6, -7), inner="".join(F(E(x, y, 5.5), "#fff") for x, y in ((-12, -12), (12, 12), (0, 0), (12, -12), (-12, 12)))), 0, 0, sc, 12)
def lantern(col="#3ddc8a", lite_="#c9ffdd", frame="#6a6f96", st="#152036", halo="#6dffb0"):
    return (L("M0,-52 C-16,-52 -16,-34 0,-34 C16,-34 16,-52 0,-52", st, 6) + glow(0, 0, 54, halo) + S(R(-20, -24, 40, 48, 8), "#2b5b52", st, 7, (0, 0), inner=F(R(-13, -20, 26, 40, 6), lite_) + F("M0,-18 C14,-2 12,16 0,16 C-12,16 -14,-2 0,-18Z", col))
            + S(R(-25, -35, 50, 14, 5), frame, st, 6, (0, -4)) + S(R(-25, 20, 50, 12, 5), frame, st, 6, (0, -4)))
def planks(): return L("M-20,-60 V70 M0,-60 V70 M20,-60 V70", dark(WOOD, .74), 4)
def straps():
    """inside of a shield: two leather straps with rivets, the hand goes through them"""
    return "".join(S(R(-27, y - 6, 54, 12, 4), "#6b3a22", "#2e1810", 5, (0, -3)) + "".join(F(E(x, y, 3), GOLD) for x in (-21, 21)) for y in (-15, 15))
def round_shield(col=BLUE, st=BLUE_D, rim=STEEL, rst=STEEL_D, r=47, emblem="cross", ec="#fff3d6", back=False):
    q = r / 47
    if back: return S(E(0, 0, r), rim, rst, 8, (-5, -6)) + S(E(0, 0, r * .76), WOOD, WOOD_D, 6, (-5, -6), inner=planks()) + g(straps(), 0, 0, q)
    e = {"cross": S(P((-7, -26), (7, -26), (7, -7), (26, -7), (26, 7), (7, 7), (7, 26), (-7, 26), (-7, 7), (-26, 7), (-26, -7), (-7, -7)), ec, st, 5, (-3, -3)), "star": S(star(5, 25, 11), ec, st, 5, (-3, -3)), "": ""}[emblem]
    return S(E(0, 0, r), rim, rst, 8, (-5, -6)) + S(E(0, 0, r * .7), col, st, 6, (-6, -7)) + g(e, 0, 0, q)
def kite(col=BLUE, st=BLUE_D, rim=GOLD, rst=GOLD_D, ec="#fff3d6", sc=1, back=False):
    d = "M-42,-56 Q0,-72 42,-56 C48,-6 34,34 0,62 C-34,34 -48,-6 -42,-56Z"
    if back: return g(S(d, rim, rst, 8, (-5, -6)) + g(S(d, WOOD, WOOD_D, 7, (-6, -7), inner=planks()), 0, 0, .78) + g(straps(), 0, -8), 0, 0, sc)
    return g(S(d, rim, rst, 8, (-5, -6)) + g(S(d, col, st, 6, (-8, -8)), 0, 0, .74) + S(P((-7, -36), (7, -36), (7, -14), (22, -14), (22, 0), (7, 0), (7, 28), (-7, 28), (-7, 0), (-22, 0), (-22, -14), (-7, -14)), ec, st, 5, (-3, -3)), 0, 0, sc)
