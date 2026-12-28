"""The backdrop of the home march: sky, valley and the fortress of the camp's boss in the distance. build_bg.py home saves it."""
from build_bg import *
import forts

# a fortress is drawn around (0, 0) = where the road meets the gate, about 250 high
P0 = Pose()
ROOF = dict(meadow="#d8433f", mire="#4a5ac0", desert="#2f86c8", redrock="#8f2c24", darkwood="#7a4bc2", hideout="#c7303c", fortress="#3f6fe0")
NIGHT = ("darkwood", "mire")
def sym(s): return s + g(s, flip=True)


# ------------------------------------------------------------------ sky, ground
def sky(k, sun=(430, 165), r=30, clouds=True, high=0):
    """high: rows of sky above row 0, seen on tall phones"""
    a, b, h1, h2 = SKY[k]; rn = random.Random(k + "v"); x, y = sun; up = math.ceil(high / 27)
    s = "".join(F(R(0, -i * 27, 540, 28, 0), dark(a, 1 - .022 * i, 0, 1)) for i in range(up, 0, -1)) + "".join(F(R(0, i * 27, 540, 28, 0), mix(a, b, i / 15)) for i in range(20))
    if high and k in NIGHT: q = random.Random(k + "high"); s += "".join(F(E(q.uniform(0, 540), q.uniform(-high, 78), q.uniform(1, 2.2)), "#fff", .8) for _ in range(high // 7))
    if k in NIGHT: s += "".join(F(E(rn.uniform(0, 540), rn.uniform(80, 300), rn.uniform(1, 2.2)), "#fff", .8) for _ in range(46)) + glow(x, y, r * 1.75, "#fff6d0") + S(E(x, y, r), "#fff6d0", "#e0d0a0", 2.4, (-r * .13, -r * .13)) + (F(E(x - r * .3, y - r * .2, r * .16), "#e6d9a8") + F(E(x + r * .25, y + r * .3, r * .22), "#e6d9a8") + F(E(x + r * .3, y - r * .4, r * .1), "#e6d9a8"))
    else: s += "".join(F(P((x, y), (x + 900 * math.cos(q), y + 900 * math.sin(q)), (x + 900 * math.cos(q + .16), y + 900 * math.sin(q + .16))), "#fff", .12) for q in [i * math.tau / 16 for i in range(16)]) + S(E(x, y, r), "#fff0a0", "#f0b840", 2.8, (-r * .13, -r * .13))
    if clouds: s += cloudp(70, 214, .9) + cloudp(470, 250, .8) + cloudp(300, 150, .74) + cloudp(14, 276, .6)
    return s
def backhills(k):
    a, b, h1, h2 = SKY[k]; return hills(mix(h1, b, .4), 330, k + "1", 74, 8) + hills(h1, 366, k + "2", 48, 7)


# ------------------------------------------------------------------ parts of a fortress
def arch(w, h): return f"M{-w},14 V{-h * .5:.1f} C{-w},{-h * 1.12:.1f} {w},{-h * 1.12:.1f} {w},{-h * .5:.1f} V14Z"
def gate(h=70, st="#2a1216", w=35, a="#3a1a30", b="#ff9b3d", c="#ffe173", sw=5): return S(arch(w, h), a, st, sw, (0, 0), inner=F(arch(w - 9, h - 15), b) + F(arch(w - 20, h - 31), c))
def tooth(x, y, w, h, up=False, rot=0, c=BONE, st=BONE_D): return g(S(f"M{-w},0 Q{-w * .6:.1f},{h * .6:.1f} 0,{h} Q{w * .6:.1f},{h * .6:.1f} {w},0 Q0,{-h * .22:.1f} {-w},0Z", c, st, 3.4, (-2, -1)), x, y, 1, rot, sy=-1 if up else 1)
def eye(a, b, y, slant, h, col, core, lid, brow, bst, bw=15):
    """a burning slit under a heavy brow"""
    d = f"M{a},{y} L{b},{y - slant} C{b + 7},{y - slant + h * .75:.1f} {(a + b) / 2 + 8:.1f},{y + h * .66:.1f} {a + 5},{y + h * .44:.1f}Z"
    s = f'<path d="{d}" fill="{lid}" stroke="{lid}" stroke-width="13" stroke-linejoin="round"/>' + F(d, col) + clip(d, F(E((a + b) / 2 + 1, y - slant * .42 + h * .2, (b - a) * .3, h * .3), core))
    return sym(s + S(P((a - 10, y + 7), (a - 8, y - bw * .8), (b, y - slant - bw), (b + 19, y - slant - bw * .5), (b + 7, y - slant + 2)), brow, bst, 4, (-2, -3)))
def crown(y, k=1, gem="#e2443f", c="#ffc933", sh="#ea9a22"):
    return g(S(P((-46, 0), (-58, -52), (-28, -30), (0, -66), (28, -30), (58, -52), (46, 0)), c, GOLD_D, 4.4, (-5, -3), sh) + S(R(-50, -10, 100, 14, 5), GOLD_L, GOLD_D, 4, (0, -3)) + S(E(0, -22, 7.5), gem, line(gem), 3.4, (-2, -2)) + "".join(S(E(x, y_, 5), GOLD_L, GOLD_D, 3.4, (-1, -1)) for x, y_ in ((-58, -53), (0, -68), (58, -53))), 0, y, k)
def spikes(c, st, y, r1, r0, n=21, a0=-200, a1=20, ky=1): return S(P(*[(math.cos(math.radians(a0 + i * (a1 - a0) / (n - 1))) * (r1 if i % 2 else r0), y + math.sin(math.radians(a0 + i * (a1 - a0) / (n - 1))) * (r1 if i % 2 else r0) * ky) for i in range(n)]), c, st, 4.6, (-6, -7))
def bricks(c, x0, x1, y0, y1, seed=1):
    r = random.Random(seed); return "".join(F(R(r.uniform(x0, x1 - 20), y0 + i * 15, r.uniform(16, 26), 6.5, 3), dark(c, .88)) for i in range(int((y1 - y0) / 15)))
def side(k, c=None, roof=None, wall=66, ban=True, top=None):
    """two towers and a stretch of wall on each side, the middle stays free"""
    c = c or T_[k]["wall"]; roof = roof or ROOF[k]; st = dark(c, .36); s = ""
    for q in (-1, 1): s += tower(q * 152, -10, 44, 92, dark(c, .92), roof) + tower(q * 106, -6, 50, 122, c, roof if k not in ("redrock", "desert") else None)
    s += S(R(-156, -wall - 8, 312, 90, 4), c, st, 3.8, (0, 0), inner=F(R(-156, -wall - 8, 312, 9, 0), lite(c, .35)) + bricks(c, -150, -70, -wall + 10, 0, 3) + bricks(c, 70, 150, -wall + 10, 0, 4))
    s += top if top is not None else "".join(S(R(-160 + i * 29.8, -wall - 24, 20, 18, 3), lite(c, .2), st, 3.2, (0, -3)) for i in range(11))
    if ban: s += sym(S(P((97, -84), (119, -84), (119, -40), (108, -30), (97, -40)), T_[k]["ban"], None, 3, (-3, 0)))
    return s
def torch(x, y, k=1): return g(glow(0, -20, 26, "#ffb02e", .22) + S(P((-6, -6), (6, -6), (3, 16), (-3, 16)), WOOD, WOOD_D, 3) + g(flame("#ff7a2b", "#fff3b0", "#7a1a0c", .62, P0), 0, -4), x, y, k)


# ------------------------------------------------------------------ the fortresses before 2026-12-29, not in the game any more (BOSS_FORT). The boss is the gate: burning eyes without pupils, the road runs into his mouth
def jaws(c, st, inner="#5a1424", teeth=(12, 18), lip=0):
    """behind the upper jaw: the open throat and the lower jaw that lies on the ground left and right of the road"""
    s = S(C((-96, -78), (0, -96), (96, -78), (106, -20), (100, 16), (-100, 16), (-106, -20), t=.7), inner, st, 4.6, (0, 0), inner=F(E(0, 6, 84, 74), mix(inner, "#ff7a2b", .35)) + F(arch(30, 66), "#ff9b3d") + F(arch(18, 48), "#ffe173"))
    return s
def lowjaw(c, st, n=3, w=8, h=20): return sym("".join(tooth(47 + i * 21, -10 - i * 5, w - i * .5, h, True, i * 5) for i in range(n)) + S(C((33, 16), (37, -8), (66, -15), (100, -26), (120, -14), (116, 16), t=.7), c, st, 4.6, (-3, -4)))
def a_meadow():
    c, st = foes.BR, foes.BI
    s = side("meadow") + spikes("#f0483f", "#4b0f1c", -112, 142, 104, 23)
    s += sym(S(C((64, -178), (104, -216), (126, -186), (114, -148), (80, -140)), c, st, 4.6, (-4, -5), inner=F(C((82, -178), (106, -200), (112, -176), (98, -156)), "#e58a78")))
    s += S(C((0, -204), (60, -194), (94, -150), (100, -92), (98, -36), (92, 16), (-92, 16), (-98, -36), (-100, -92), (-94, -150), (-60, -194)), c, st, 5, (-7, -8), inner=F(C((-36, -210), (-20, -168), (0, -146), (20, -168), (36, -210)), "#7a3f30") + sym(F(C((60, -96), (110, -110), (110, 20), (54, 20)), dark(c, .82))))
    s += eye(13, 68, -134, 25, 25, "#ffd23f", "#fff6c0", "#2a0f12", "#6a3224", st, 17)
    s += gate(62, st, 36, "#4a1220") + tooth(-14, -52, 6, 12) + tooth(14, -52, 6, 12)
    s += S(C((0, -120), (34, -114), (50, -90), (36, -66), (0, -58), (-36, -66), (-50, -90), (-34, -114)), "#f09a86", st, 5, (-5, -6), inner=sym(F(C((10, -90), (18, -102), (25, -90), (19, -76)), "#7c2f36")))
    t = S("M37,-34 C50,-12 84,-18 92,-66 C95,-88 90,-108 80,-122 C122,-98 134,-24 100,4 C78,20 48,16 35,2Z", "#fff2cc", "#5a3a22", 4.8, (-4, -4), "#e6c98c", inner=L("M96,-4 q14,4 20,-4 M108,-22 q10,2 16,-6", "#d8b878", 4))
    return s + sym(t) + crown(-188, .86)
def hatb(y, k, emblem, plume=True):
    h = S("M-150,0 C-130,-70 -60,-54 0,-104 C60,-54 130,-70 150,0 C90,32 -90,32 -150,0Z", "#2f56c4", "#101c4a", 11, (-10, -12)) + L("M-142,0 C-90,26 90,26 142,0", GOLD_D, 24) + L("M-142,0 C-90,26 90,26 142,0", GOLD, 12)
    return g((g(foes.mane("#e8343c", RED_D, 60, 34, 9, 0), 0, -92, 1.1) if plume else "") + h + emblem, 0, y, k)
def skullem(): return L("M-30,-46 L30,-16 M30,-46 L-30,-16", BONE_D, 16) + L("M-30,-46 L30,-16 M30,-46 L-30,-16", BONE, 7) + S(E(0, -36, 25, 22), BONE, BONE_D, 7) + sym(F(E(9, -36, 7), "#2a1216")) + S(R(-12, -20, 24, 13, 4), BONE, BONE_D, 6)
def a_mire():
    c, st = foes.GN, foes.GND
    s = side("mire") + sym(S(C((22, -170), (50, -204), (84, -186), (88, -146), (50, -136)), c, st, 5, (-4, -5)))
    s += jaws(c, st) + "".join(tooth(x, -66 - abs(x) * .06, 8.5, 22 if i % 2 else 28) for i, x in enumerate((-86, -64, -43, -22, 22, 43, 64, 86))) + tooth(0, -70, 7, 14)
    s += S(C((0, -186), (64, -182), (96, -152), (100, -122), (122, -96), (116, -66), (92, -58), (46, -66), (0, -70), (-46, -66), (-92, -58), (-116, -66), (-122, -96), (-100, -122), (-96, -152), (-64, -182)), c, st, 5, (-6, -7), inner="".join(F(E(x, y, a), "#358a46") for x, y, a in ((-84, -104, 6), (-98, -84, 4), (86, -106, 5), (100, -86, 6), (-72, -88, 4), (74, -84, 4))) + F(C((-58, -92), (0, -106), (58, -92), (74, -58), (-74, -58)), "#6fc46a"))
    s += L("M-22,-122 L-14,-104 M22,-122 L14,-104 M0,-124 V-108", dark(c, .62), 4.4) + sym(S(C((8, -94), (18, -106), (34, -100), (34, -86), (16, -82)), "#6fc46a", st, 4, (-2, -3), inner=F(E(22, -92, 6, 4.6), st)))
    s += eye(14, 72, -138, 24, 25, "#ffd23f", "#fff6c0", "#0a2416", "#2f7c42", st, 15)
    return s + lowjaw(c, st) + hatb(-176, .72, skullem(), False)
def a_desert():
    c, st = "#efb860", foes.TYD; blue = "#2f7fe0"
    s = g(S(star(18, 112, 88), GOLD, GOLD_D, 5, (-6, -7)) + S(E(0, 0, 80), "#ff9b3d", "#7c2d0c", 4, (-5, -6)), 0, -142) + side("desert", ban=False)
    s += S(C((0, -92), (84, -84), (112, -40), (118, 16), (-118, 16), (-112, -40), (-84, -84), t=.7), c, st, 5, (-6, -4), inner="".join(L(f"M-120,{y + 24} Q0,{y - 18} 120,{y + 24}", q, 9) for y, q in ((-70, blue), (-56, GOLD), (-42, "#e2574c"))))
    s += gate(56, st, 36, "#3a1a30")
    st2 = "".join(L(f"M-130,{y + 26} Q0,{y - 32} 130,{y + 26}", blue, 8) for y in range(-226, -20, 17))
    s += S(C((0, -226), (58, -218), (84, -176), (94, -120), (112, -66), (88, -48), (56, -56), (0, -96), (-56, -56), (-88, -48), (-112, -66), (-94, -120), (-84, -176), (-58, -218)), GOLD, GOLD_D, 5, (-6, -7), inner=st2)
    s += S(C((0, -204), (46, -198), (60, -160), (54, -118), (30, -84), (0, -72), (-30, -84), (-54, -118), (-60, -160), (-46, -198)), "#ffcf7a", st, 5, (-6, -4), inner=sym(F(P((62, -150), (36, -112), (24, -70), (70, -70)), "#e8a850")))
    s += sym(L("M50,-146 L66,-136 M46,-140 Q48,-126 40,-116", "#14406c", 5)) + eye(9, 45, -143, 13, 19, "#6ff0ff", "#ffffff", "#14406c", "#14406c", "#0b2747", 8)
    s += S(C((0, -146), (7, -120), (12, -108), (0, -103), (-12, -108), (-7, -120)), "#ffdc98", st, 3.6, (-2, -1)) + L("M-18,-90 Q0,-99 18,-90", st, 5) + L("M-7,-82 H7", "#d08a3c", 3.4)
    s += S(P((-10, -78), (10, -78), (14, -44), (0, -36), (-14, -44)), blue, BLUE_D, 4, inner=L("M-15,-66 H15 M-15,-54 H15", GOLD, 4.4))
    s += S(C((-62, -190), (0, -204), (62, -190), (62, -176), (0, -189), (-62, -176), t=.8), GOLD_L, GOLD_D, 4.4, (0, -3))
    s += S("M-9,-190 C-10,-204 -24,-212 -18,-228 C-12,-244 12,-244 18,-228 C24,-212 10,-204 9,-190Z", GOLD, GOLD_D, 4.4, (-3, -4), inner=F(C((-10, -226), (0, -234), (10, -226), (0, -206)), "#e2443f")) + S(E(0, -238, 8, 7), "#55d6ff", "#10527c", 3.6, (-2, -2))
    p = S(C((42, 18), (40, -20), (56, -36), (88, -36), (104, -20), (102, 18), t=.7), "#ffcf7a", st, 5, (-4, -5), inner=L("M62,-10 V10 M82,-10 V10", st, 4.4) + F(R(36, -34, 72, 9, 0), blue)) + "".join(S(P((x - 5, 4), (x + 5, 4), (x, 14)), GOLD_L, GOLD_D, 3, (0, 0)) for x in (52, 72, 92))
    return s + sym(p)
def dwing(c="#a8242c", st=foes.CJD): return S("M44,-70 C60,-150 90,-206 140,-240 C150,-214 160,-206 178,-198 C206,-160 214,-120 212,-84 C196,-104 180,-102 168,-78 C154,-98 134,-96 122,-70 C108,-88 90,-84 76,-56Z", c, st, 5, (-5, -6), inner=L("M140,-236 C150,-180 164,-120 168,-78 M140,-236 C130,-180 126,-120 122,-70", dark(c, .7), 5)) + S(P((132, -232), (142, -256), (150, -232)), BONE, BONE_D, 4, (-2, 0))
def dhorn(): return S("M52,-184 C78,-196 100,-206 106,-250 C132,-216 128,-168 84,-146Z", BONE, BONE_D, 5, (-4, -5), inner=L("M74,-196 L92,-160 M90,-208 L112,-176", "#d8c49a", 4))
def dcrest(y=0): return "".join(g(S(P((-14, 12), (0, -34), (14, 12)), "#ff9b3d", "#7a1a0c", 4.6, (-4, 0)), x, y - 196 + abs(x) * .24, 1, x * .5) for x in (-44, 44, -23, 23, 0))
def a_redrock():
    c, st = foes.CJ, foes.CJD
    s = sym(dwing()) + side("redrock", ban=False) + sym(dhorn()) + dcrest()
    s += jaws(c, st, "#6a1010") + "".join(tooth(x, -68 - abs(x) * .05, 9, 34 if abs(x) == 46 else 21) for x in (-88, -67, -46, -24, 24, 46, 67, 88)) + tooth(0, -72, 7, 13)
    s += sym(S(P((88, -128), (134, -138), (104, -104), (130, -100), (98, -74)), "#8f1c20", st, 4.6, (-3, -3)))
    s += S(C((0, -204), (52, -196), (92, -160), (94, -122), (118, -92), (108, -62), (74, -64), (46, -72), (0, -76), (-46, -72), (-74, -64), (-108, -62), (-118, -92), (-94, -122), (-92, -160), (-52, -196), t=.7), c, st, 5, (-6, -7), inner=F(P((-24, -214), (0, -128), (24, -214)), "#ff9b3d") + F(C((-66, -90), (0, -112), (66, -90), (86, -56), (-86, -56)), "#ea5a40"))
    s += L("M-30,-116 L-20,-100 M30,-116 L20,-100", dark(c, .55), 4.6) + sym(S(P((8, -92), (24, -110), (40, -98), (34, -84), (14, -80)), "#ea5a40", st, 4.2, (-2, -3), inner=F(E(25, -94, 7, 5), "#ffd23f") + F(E(25, -94, 7, 5), st, .75)))
    s += eye(14, 72, -138, 28, 25, "#ffe04a", "#ffffff", st, "#8f1c20", st, 18)
    return s + lowjaw(c, st) + sym(torch(134, -92, 1.1))
def a_darkwood():
    c, st = foes.MF, foes.MFD
    s = side("darkwood") + spikes("#8f86d8", "#3a2a70", -108, 148, 108, 25)
    s += sym(S(P((36, -186), (94, -252), (100, -148)), c, st, 5, (-4, -5), inner=F(P((56, -186), (86, -224), (90, -164)), "#ff9cc8")))
    s += S(P((0, -206), (54, -194), (90, -156), (110, -112), (94, -104), (112, -66), (94, -64), (106, -22), (92, -24), (94, 16), (-94, 16), (-92, -24), (-106, -22), (-94, -64), (-112, -66), (-94, -104), (-110, -112), (-90, -156), (-54, -194)), c, st, 5, (-7, -8), inner=F(C((-54, -214), (-34, -160), (0, -118), (34, -160), (54, -214)), "#a9a2e0"))
    s += eye(14, 70, -138, 30, 25, "#ff6ab0", "#ffe0f0", "#2a1a58", "#6a5cc0", "#2a1a58", 16)
    s += gate(66, st, 40, "#4a1434") + tooth(-24, -52, 9, 32) + tooth(24, -52, 9, 32) + tooth(-9, -58, 5, 11) + tooth(9, -58, 5, 11)
    s += sym(L("M22,-122 L34,-114 M24,-110 L38,-102", "#8f86c8", 4)) + S(C((0, -130), (24, -122), (44, -94), (56, -68), (40, -52), (16, -58), (0, -64), (-16, -58), (-40, -52), (-56, -68), (-44, -94), (-24, -122)), "#ffffff", st, 5, (-4, -6)) + S(C((-22, -122), (0, -127), (22, -122), (14, -102), (0, -94), (-14, -102)), "#3a2a50", st, 3.6, (-2, -4)) + F(E(-7, -116, 6, 3), "#fff", .5) + L("M0,-94 V-66", st, 4) + sym("".join(F(E(x, y, 2), "#8f86c8") for x, y in ((28, -80), (36, -72), (24, -70))))
    s += sym(tooth(48, -2, 9, 30, True, 6) + tooth(68, 0, 7, 20, True, 8) + S(C((37, 16), (42, -4), (70, -6), (96, -10), (100, 16), t=.7), c, st, 4.6, (-3, -4)))
    return s + g(S("M-44,-20 C-40,30 40,30 44,-20 C30,4 -30,4 -44,-20Z", GOLD, GOLD_D, 9, (-5, -6)), 0, -196, .62)
def feather(l, c, st=foes.RVD, w=13): return S(C((0, 0), (w, -l * .35), (w * .7, -l * .8), (0, -l), (-w * .7, -l * .8), (-w, -l * .35)), c, st, 4, (-3, -4), inner=L(f"M0,-4 V{-l * .8:.0f}", dark(c, .72), 3))
def rwings(k=1, y=-92): return sym("".join(g(feather(l, c, w=17), 54, y, k, a) for a, l, c in ((112, 128, "#5a3a9c"), (30, 134, "#5a3a9c"), (92, 152, "#6a45b4"), (48, 158, "#6a45b4"), (71, 168, "#7a55c8"))))
def a_hideout():
    c, st = foes.RV, foes.RVD
    s = side("hideout") + rwings()
    s += "".join(g(feather(66, "#7a55c8" if i % 2 else "#6a4bb0"), x, -164, 1, a) for i, (x, a) in enumerate(((-62, -58), (62, 58), (-48, -34), (48, 34))))
    s += S(C((0, -208), (58, -196), (86, -154), (84, -110), (100, -60), (108, 16), (-108, 16), (-100, -60), (-84, -110), (-86, -154), (-58, -196)), c, st, 5, (-7, -8), inner="".join(S(C((x - 14, y - 12), (x + 14, y - 12), (x + 10, y + 8), (x, y + 15), (x - 10, y + 8)), "#6a56a8", st, 3, (-2, -3)) for y, xs in ((-6, (-92, -64, 64, 92)), (-28, (-78, -50, 50, 78)), (-50, (-90, -64, 64, 90)), (-72, (-76, 76))) for x in xs))
    s += eye(15, 70, -140, 27, 24, "#ff5a9e", "#ffe0ee", st, "#2a1a52", st, 16) + gate(60, st, 37, "#3a1230")
    s += S("M0,-146 C30,-142 52,-120 52,-92 C52,-80 44,-74 34,-74 C24,-74 18,-62 8,-38 C4,-30 -4,-30 -8,-38 C-18,-62 -24,-74 -34,-74 C-44,-74 -52,-80 -52,-92 C-52,-120 -30,-142 0,-146Z", GOLD, GOLD_D, 5, (-5, -5), "#e2952a", inner=F("M-8,-142 C-14,-110 -10,-70 0,-40 C-2,-80 2,-110 6,-142Z", GOLD_L)) + sym(L("M17,-114 L27,-104", GOLD_D, 6))
    s += sym("".join(S(C((x - 8, 14), (x - 9, -6), (x, -16), (x + 9, -6), (x + 7, 14)), GOLD, GOLD_D, 4, (-2, -3)) + S(P((x - 6, 6), (x + 6, 6), (x - 1, 22)), "#3a2a3a", None, 3, (0, 0)) for x in (50, 68, 86)))
    return s + crown(-190, .84)
def icebeard(): return S(C((-96, -150), (-74, -112), (-34, -100), (0, -94), (34, -100), (74, -112), (96, -150), (114, -90), (112, -40), (124, 18), (84, 6), (70, 20), (-70, 20), (-84, 6), (-124, 18), (-112, -40), (-114, -90), t=.8), "#f4f7ff", "#5a6690", 5, (-6, -7), "#c9d6f2", inner=sym(L("M54,-90 q12,40 4,96 M78,-104 q16,50 8,104 M98,-110 q8,50 6,90", "#c0cdea", 5)))
def bighammer(k=1): return g(foes.hammer("#c3d2e4", STEEL_D, n=120), 0, 0, k)
def a_fortress():
    c, st = foes.KG, foes.KGD
    s = g(bighammer(1.2), 176, 10, 1, 9) + side("fortress")
    s += S(C((0, -204), (62, -194), (92, -154), (94, -100), (70, -60), (-70, -60), (-94, -100), (-92, -154), (-62, -194)), c, st, 5, (-6, -7), inner=sym(L("M60,-104 q10,-6 20,-4", dark(c, .75), 4)))
    s += icebeard() + gate(64, "#3a4a7c", 37, "#1f2a5a", "#4fb4f0", "#d8fbff") + "".join(tooth(x, -54 - (22 - abs(x)) * .3, 5, h, c="#d8f4ff", st="#4a7cb0") for x, h in ((-20, 16), (-7, 24), (7, 15), (20, 22)))
    s += eye(15, 68, -138, 24, 23, "#6fe8ff", "#ffffff", st, "#f4f7ff", "#5a6690", 19)
    s += S(C((0, -138), (20, -122), (26, -102), (0, -92), (-26, -102), (-20, -122)), "#8fcbe8", st, 4.6, (-4, -5))
    s += S(C((0, -92), (30, -106), (66, -98), (92, -72), (56, -66), (28, -62), (0, -76), (-28, -62), (-56, -66), (-92, -72), (-66, -98), (-30, -106)), "#ffffff", "#5a6690", 5, (-4, -5))
    return s + crown(-184, .94, "#55d6ff")

BOSS_FORT = dict(meadow=a_meadow, mire=a_mire, desert=a_desert, redrock=a_redrock, darkwood=a_darkwood, hideout=a_hideout, fortress=a_fortress)
FORT = {k: (lambda k=k: forts.small(k)) for k in forts.FORTS}      # in the game: buildings, no faces


def ridge(c, pts, st=None, sw=3.4, inner=""): return S(C((-30, 560), *pts, (570, 560), t=.8), c, st or dark(c, .7), sw, (0, 5), lite(c, .14), inner=inner)
# ------------------------------------------------------------------ the view: the fortress at the end of the road, in the mist
FAR, FY = .6, 344          # size of the fortress and the row it stands on
MIST = dict(meadow="#dff5ee", mire="#d9b4e6", desert="#fff0cc", redrock="#f6dcc4", darkwood="#93a2ea", hideout="#ffdcb8", fortress="#eef8ff")
def haze(s, c, t):
    """air between the eye and a thing: every colour moves towards c"""
    i = "z" + c[1:] + str(int(t * 100)); r, g_, b = hx(c); m = " ".join(f"{q}" for row in ((1 - t, 0, 0, 0, r * t), (0, 1 - t, 0, 0, g_ * t), (0, 0, 1 - t, 0, b * t), (0, 0, 0, 1, 0)) for q in row)
    return f'<filter id="{i}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="{m}"/></filter><g filter="url(#{i})">{s}</g>'
def fade(y0, y1, c, a, up=False):
    """mist that thickens from y0 to y1"""
    i = f"m{c[1:]}{int(y0)}{int(y1)}{int(a * 100)}{int(up)}"; o0, o1 = (a, 0) if up else (0, a)
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="{o0}"/><stop offset="1" stop-color="{c}" stop-opacity="{o1}"/></linearGradient><rect x="0" y="{y0}" width="540" height="{y1 - y0}" fill="url(#{i})"/>'
def puffs(c, y, seed, n=7, a=.5, k=1): r = random.Random(seed); return f'<g opacity="{a}">' + "".join(F(cloud(r.uniform(46, 74) * k, r.uniform(8, 13) * k, 9, i * 540 / (n - 1) + r.uniform(-20, 20), y + r.uniform(-4, 4)), c) for i in range(n)) + "</g>"
WAY = [(340, 270, 20), (352, 276, 20), (368, 312, 21), (384, 334, 24), (402, 306, 28), (420, 256, 33), (440, 232, 40), (460, 250, 50), (482, 270, 62), (545, 270, 92)]      # row, middle, half width
def way(y):
    for i in range(len(WAY) - 1):
        a, b = WAY[i], WAY[i + 1]
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0]); p0, p3 = WAY[max(0, i - 1)], WAY[min(len(WAY) - 1, i + 2)]; ma, mb = (b[1] - p0[1]) / (b[0] - p0[0]) * (b[0] - a[0]), (p3[1] - a[1]) / (p3[0] - a[0]) * (b[0] - a[0])
            return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * ma + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * mb, a[2] + (b[2] - a[2]) * t
    return WAY[-1][1:]
def farthings(k):
    """what stands along the far road, besides the plants of the camp"""
    return dict(meadow=lambda: [tree("#57ad55", 90), stump()], mire=lambda: [mush("#ff8ac0", 1.1), reeds()], desert=lambda: [palm(1, 12), pillar(), pillar("#e0a85a", "#e2574c")], redrock=lambda: [crystal("#ff9b3d"), crystal("#a56be0"), lamp()], darkwood=lambda: [lamp(), crystal("#a8b8ff"), deadtree("#403c80")], hideout=lambda: [tent(), lamp(), barrel()], fortress=lambda: [crystal("#8fe0ff"), igloo(), lamp("#8fe9ff")])[k]()
HIGH = 220                # rows of sky above the square
def vista(k, n=30):
    """540 x 540 square behind the home march, with HIGH rows of sky above it for tall phones: his fortress far away and the road that leads there. The crest of the marching road starts near row 480."""
    a, b, h1, h2 = SKY[k]; m = MIST[k]; gr, rd = h2, ROAD[k][1]; r = random.Random(k + "far")
    s = sky(k, high=HIGH) + g(haze(backhills(k), m, .3), 0, -26) + fade(250, 350, m, .55) + puffs(m, 338, k + "p", 7, .55)
    s += haze(g(FORT[k](), 270, FY, FAR), m, .16)
    s += fade(286, 352, m, .3) + puffs("#ffffff" if k not in NIGHT else m, FY + 4, k + "q", 8, .5, .8)
    # the valley: lighter far away, darker near the crest
    s += ridge(mix(gr, m, .34), ((-30, 346), (90, 350), (200, 345), (340, 345), (450, 351), (570, 345)), sw=2.4) + F(C((-30, 380), (120, 372), (300, 384), (570, 374), (570, 560), (-30, 560), t=.6), mix(gr, m, .2)) + F(C((-30, 414), (150, 422), (330, 410), (570, 420), (570, 560), (-30, 560), t=.6), mix(gr, m, .09)) + F(C((-30, 452), (150, 446), (330, 456), (570, 448), (570, 560), (-30, 560), t=.6), gr)
    ys = range(FY - 3, 546, 3); L_, R_ = [(way(y)[0] - way(y)[1], y) for y in ys], [(way(y)[0] + way(y)[1], y) for y in ys]; d = P(*(L_ + R_[::-1])); line_ = lambda q: "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in q)
    s += F(d, rd) + clip(d, "".join(F(E(way(y)[0] + way(y)[1] * r.uniform(-.6, .6), y, way(y)[1] * r.uniform(.12, .26), 1.6 + (y - 340) * .012), dark(rd, .9)) for y in range(356, 480, 7))) + L(line_(L_), dark(rd, .68), 3) + L(line_(R_), dark(rd, .68), 3) + fade(316, 350, m, .5) + fade(350, 446, m, .5, True)
    # plants in three depths, the far ones pale and small; none on the road or in front of the gate
    more = farthings(k); items = []
    for i in range(n):
        y = 352 + 122 * (i / (n - 1)) ** 1.15 + r.uniform(-2, 2); x = r.uniform(4, 536); cx, w = way(y); z = .15 + (y - 350) * .00145; q = r.random()
        if abs(x - cx) < w + 190 * z or (y < 372 and abs(x - 270) < 70) or any(abs(x - x2) < 150 * z and abs(y - y2) < 9 for y2, x2, _, _ in items): continue
        items.append((y, x, z, tall(k) if q < .56 else low(k) if q < .8 else r.choice(more)))
    for lo, hi, t in ((0, 385, .34), (385, 425, .18), (425, 999, 0)):
        q = "".join(g(o, x, y, z) for y, x, z, o in items if lo <= y < hi); s += haze(q, m, t) if t else q
        if t: s += puffs(m, hi - 2, k + str(hi), 6, .3 if hi > 400 else .42, 1.0)
    return s
