"""The packs of the Shop and the icon of its tab, take A of shop_lab.py. In the game: python build_ui.py shop,home"""
from kit import *
import icons as Q

# Second round, 2026-12-29: the first packs were too busy. One to four LARGE pieces, no facet lines, no loose pieces around; the same four containers for diamonds and gold.
# A pack stands on (0, 0) and stays inside x -120..120, y -208..16 (CELL).
CELL = (240, 224, 120, 208)      # width, height, the origin inside
def sh(w): return F(E(0, 2, w, w * .13), INK, .28)
def coin2(x, y, r=44): return S(E(x, y, r), GOLD, GOLD_D, 8, (-6, -7)) + F(star(5, r * .56, r * .29, cx=x, cy=y + r * .04), "#e8901c")
def gem2(x, y, z=1.0, a=0):
    return g(S(P((-30, -38), (30, -38), (50, -8), (0, 46), (-50, -8)), "#4ac4ff", "#0f3f7c", 8 / z, (0, 0), inner=F(P((-50, -8), (50, -8), (0, 46)), "#2ba4ee") + F(P((-20, -8), (20, -8), (0, 46)), "#4ac4ff") + F(P((-30, -38), (-20, -8), (-50, -8)), "#b5ecff")), x, y, z, a)
def pouch2(c, mark):
    body = C((-80, -4), (-112, -54), (-60, -122), (0, -130), (60, -122), (112, -54), (80, -4), (0, 3))
    return sh(106) + S(C((-34, -126), (-62, -178), (-26, -172), (0, -184), (26, -172), (62, -178), (34, -126), (0, -118)), c, None, 8, (-6, 0)) + S(body, c, None, 8, (-13, -13)) + S(R(-46, -140, 92, 24, 12), GOLD, GOLD_D, 7, (0, -6)) + mark
def pot2(c, inside):
    return sh(104) + inside + S(C((-60, -3), (-106, -58), (-84, -108), (0, -116), (84, -108), (106, -58), (60, -3), (0, 3)), c, None, 8, (-14, -13)) + S(R(-100, -126, 200, 32, 16), lite(c, .22), line(c), 8, (0, -8))
def chest2(c, band, inside, k=1.0):
    st = line(c); lid = S("M-98,-80 V-156 Q-98,-200 -54,-200 H54 Q98,-200 98,-156 V-80Z", c, st, 8, (0, 0)) + F("M-78,-80 V-152 Q-78,-180 -50,-180 H50 Q78,-180 78,-152 V-80Z", dark(c, .42))
    body = S(R(-106, -94, 212, 96, 16), c, st, 8, (0, -13), inner=F(R(-106, -96, 212, 24, 0), band))
    return g(sh(114) + lid + inside + body + S(R(-24, -106, 48, 54, 12), GOLD_L, GOLD_D, 8, (-4, -5)) + F(E(0, -80, 8), GOLD_D), 0, 0, k)
def three(f): return f(-50, -118) + f(50, -118) + f(0, -138)
PG2 = [lambda: sh(62) + coin2(0, -72, 70), lambda: sh(100) + coin2(-52, -56, 54) + coin2(54, -56, 54) + coin2(0, -126, 54), lambda: pouch2("#d9a35a", coin2(0, -58, 40)), lambda: pot2("#5b678f", three(lambda x, y: coin2(x, y - 14, 46))),
       lambda: chest2("#c8794a", STEEL, coin2(-38, -96, 38) + coin2(38, -96, 38) + coin2(0, -118, 40)), lambda: chest2("#e0444c", GOLD, coin2(-60, -112, 42) + coin2(60, -112, 42) + coin2(0, -142, 62)) ]
PD2 = [lambda: sh(54) + gem2(0, -78, 1.5), lambda: sh(100) + gem2(-56, -54, 1.1, -8) + gem2(56, -54, 1.1, 8) + gem2(0, -116, 1.25), lambda: pouch2("#4f7fe0", gem2(0, -58, .92)), lambda: pot2("#5b678f", three(lambda x, y: gem2(x, y - 18, 1, x * .24))),
       lambda: chest2("#c8794a", STEEL, gem2(-36, -98, .8, -10) + gem2(36, -98, .8, 10) + gem2(0, -122, .9)), lambda: chest2("#9a4ae0", GOLD, gem2(-60, -114, .94, -14) + gem2(60, -114, .94, 14) + gem2(0, -146, 1.36)) ]
def stall():      # icon of the tab, box of -50..50
    cs = ["#e8343c", "#fff0cf"]; s = S(R(-34, -6, 68, 46, 5), "#d98a50", WOOD_D, 8, (-6, -6), inner=F(R(-34, -6, 68, 12, 0), "#8a4b2a")) + S(R(-42, 16, 84, 26, 6), "#f0b060", WOOD_D, 8, (-5, -7))
    d = "M-36,-42 H36 L48,-12 V-6 A9.6,10 0 0 1 28.8,-6 A9.6,10 0 0 1 9.6,-6 A9.6,10 0 0 1 -9.6,-6 A9.6,10 0 0 1 -28.8,-6 A9.6,10 0 0 1 -48,-6 V-12Z"
    st = "".join(F(P((-36 + i * 14.4, -44), (-21.6 + i * 14.4, -44), (-28.8 + i * 19.2, -12), (-28.8 + i * 19.2, 8), (-48 + i * 19.2, 8), (-48 + i * 19.2, -12)), cs[i % 2]) for i in range(5))
    return s + clip(d, st + F(P((-48, -44), (48, -44), (48, -38), (-48, -38)), "#fff", .25)) + L(d, "#5e1016", 8)
