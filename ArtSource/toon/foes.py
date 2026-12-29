"""Monsters of the 7 camps, their elites and bosses, and what heroes summon. Same unit dicts as heroes.py.

`scale` is the size in the game (elites are drawn at hero size and enlarged). Bosses are drawn at their own size in boss7.py (the Sun Tyrant in bosses.py).
`skill` of a boss: (clip, frames, hit frame, ms per frame) - the counts the game was tuned with.
"""
from rig import *
from weapons import *
import thorn, mire_sand, bosses, boss7
from heroes import cape, horns, antlers, crown, beard, stache, wings, scarf, flame, bk, bicorne, tophat, cog, PURPLE_D

H = {}
YEL, INKF = "#ffd83d", "#26202e"
def foe(name, **k):
    k.setdefault("feet", "#3a3040"); H[name] = k
def mask(p, pts=None, y=-79, col=YEL, dx=0, sc=.95, **k):
    """black face with glowing eyes: the mark of every enemy"""
    pts = pts or [(-46, -92), (0, -99), (46, -92), (45, -66), (0, -58), (-45, -66)]
    return "" if p.back else S(C(*pts), INKF, INK, 5, (0, 0)) + face(p, y, dx, sock=None, col=col, sc=sc, **k)
def fangs(xs, y, h=14, w=7, col="#fffbe8", st=INK, up=False):
    h, w = h * 1.15, w * 1.15
    return "".join(S(P((x - w, y), (x + w, y), (x, y - h if up else y + h)), col, st, 5 if w > 8 else 3.6, (0, 0)) for x in xs)
def maw(p, x, y, w, h0=8, h1=30, teeth=5, col="#7c2030"):
    """a mouth that opens with the pose, with teeth"""
    h = h0 + (h1 - h0) * p.mouth; d = C((x - w, y - h * .3), (x, y - h * .55), (x + w, y - h * .3), (x + w * .8, y + h * .5), (x, y + h * .8), (x - w * .8, y + h * .5)); t = 2 * w / teeth
    up = "".join(F(P((x - w + i * t, y - h * .9), (x - w + (i + 1) * t, y - h * .9), (x - w + (i + .5) * t, y - h * .3 + 8)), "#fffbe8") for i in range(teeth)); dn = "".join(F(P((x - w + i * t, y + h * 1.1), (x - w + (i + 1) * t, y + h * 1.1), (x - w + (i + .5) * t, y + h * .35 - 3)), "#fffbe8") for i in range(teeth))
    return S(d, col, INK, 6, (0, 0), inner=(F(E(x, y + h * .7, w * .5, h * .4), "#ff7d86") if p.mouth > .4 else "") + up + (dn if h > 14 else ""))
def legs4(p, xs, col, st=INK, h=26, w=17, amp=12):
    """walking legs of beasts, two pairs in opposite phase"""
    o = ""
    for i, x in enumerate(xs):
        a = p.t * 2 * math.pi + (math.pi if i % 2 else 0); k = 1 if p.clip == "walk" else 0
        o += g(S(R(-w / 2, -h, w, h + 3, 6), col, st, 6, (-4, -2)), x + amp * math.cos(a) * k, -8 * max(0, math.sin(a)) * k, 1, 14 * math.cos(a) * k)
    return o
GC = "#8fc24a"

# ================================================================== camp 1: Redthorn
def gears(col, st): return S(C((-40, -92), (-74, -122), (-106, -124), (-94, -96), (-70, -74), (-42, -72)), col, st, 7, inner=F(C((-52, -90), (-76, -110), (-94, -114), (-84, -96), (-60, -80)), "#d98f5e"))
def earz(col, st): return gears(col, st) + g(gears(col, st), flip=True)
def redcap(p): return S(C((20, -146), (34, -182), (62, -184), (58, -160), (36, -138)), "#6fae3f", "#28451b", 6) + S("M-54,-94 C-58,-140 -28,-160 4,-158 C36,-156 58,-132 54,-94 C20,-108 -20,-108 -54,-94Z", "#e2443f", None, 7)
cleaver = S("M-8,-18 L-10,-66 C6,-76 26,-68 26,-52 L24,-18Z", "#dfe7f0", STEEL_D, 6, (-6, -2), "#a3b2c8") + S(R(-4, -18, 12, 26, 4), "#8a4b2a", None, 5)
foe("thorn_goblin", hc=GC, hr=13, body=lambda p: earz(GC, "#28451b") + egg(GC, F(R(-70, -34, 140, 40, 0), "#9a5a34")) + mask(p) + (fangs((-14, 14), -52, 11, 5) if not p.mouth else maw(p, 0, -48, 24)), hat=redcap, R=cleaver, Rrot=18, Rat=(60, -40), Rsc=1.1, Lat=(-56, -38), trail=(34, 84, "#fff"))
def acorncap(p):
    tex = "".join(L(f"M{x},{y} q7,8 14,0", "#875026", 5) for x, y in ((-46, -112), (-20, -118), (8, -118), (32, -112), (-32, -134), (-6, -140), (20, -134)))
    return S(C((-2, -158), (-8, -182), (8, -196), (20, -188), (10, -176), (14, -156)), "#8a5a33", "#3a1e10", 6) + S("M-64,-96 C-66,-140 -34,-162 0,-162 C34,-162 66,-140 64,-96 C40,-86 -40,-86 -64,-96Z", "#b87338", "#3a1e10", 7, inner=tex)
foe("thorn_archer", hc=GC, hr=13, atk="shoot", body=lambda p: egg("#e2443f", F(R(-70, -34, 140, 50, 0), "#a82c34")) + mask(p, [(0, -104), (36, -96), (42, -76), (28, -58), (0, -54), (-28, -58), (-42, -76), (-36, -96)], -77, mouth=(0, -58, 16)), hat=acorncap, R=lambda p: bow(p, "#c7303c", "#4b0f1c", "#d8ff9a", h=66), Rat=(68, -50), Rrot=-8, Rsc=.86, Lat=(-54, -40))
def spear(tip="#e7eef8", ts="#a3b2c8", band=RED, wood=WOOD, st=WOOD_D, w=15): return S(R(-5, -100, 10, 140, 4), wood, st, 6, (-3, 0)) + S(P((0, -148), (w, -112), (0, -98), (-w, -112)), tip, STEEL_D, 6, (-5, 0), ts) + S(R(-10, -100, 20, 10, 4), band, None, 5)
def bowshield(): return S(E(0, 0, 40), "#d99a55", WOOD_D, 7, (-5, -6), inner=L("M-40,-12 H40 M-40,12 H40", "#b87338", 5)) + S(P((-22, -13), (0, -4), (22, -13), (22, 13), (0, 4), (-22, 13)), "#e2443f", None, 5, (-3, -3))
foe("thorn_sentry", size=(1.1, 1), hc=GC, hr=14, atk="thrust", body=lambda p: egg("#c98a4c", F(R(-70, -38, 140, 50, 0), "#6e9440")) + mask(p, mouth=(0, -58, 18)), hat=acorncap, R=spear(), Rrot=14, Rat=(62, -44), L=bowshield(), Lat=(-46, -42), Lnohand=True)
foe("thorn_briar", feet=None, gait="scurry", atk="bite", body=thorn.briar, shw=78)
foe("thorn_shroom", scale=1.35, big=True, feet="#3b2f45", hc="#93c83e", hr=14, atk="cast", body=thorn.shroom, R=thorn.staff, Rrot=0, Rat=(82, -48), Lnohand=True, shw=66)

# ================================================================== camp 2: Mire
MI, MID, MIL = "#5cc8b0", "#0f4a48", "#c9f7dc"
def lily(p): return S(C((-52, -112), (-30, -140), (0, -146), (34, -140), (54, -114), (0, -104)), "#6fbf4a", GREEN_D, 7) + g("".join(g(S(C((0, 0), (-9, -14), (0, -30), (9, -14)), "#ff9cc0", "#7a2a50", 5, (-2, -3)), 0, 0, 1, a) for a in (-55, -20, 20, 55)) + S(E(0, -4, 7), GOLD, GOLD_D, 4), 4, -138)
foe("mire_tadling", gait="hop", atk="bite", feet="#2f8a80", footw=26, body=lambda p: egg(MI, F(E(0, -22, 40, 26), MIL), MID) + mask(p, None, -82), hat=lily)
foe("mire_shellback", feet=None, gait="slide", atk="slash", hr=0, body=mire_sand.snail, R=mire_sand.club, Rrot=mire_sand.CLUB_A, Rat=mire_sand.CLUB_AT, shw=80)
foe("mire_dartfly", feet=None, gait="fly", fly=36, atk="shoot", body=mire_sand.dartfly, shw=36)
def eel(p):
    w = 6 * p.wing; s = S(C((-10, -20), (-44, -18), (-70, -40), (-104, -46), (-92, -26), (-104, -4), (-66, -8), (-30, 8), (24, 6), (34, -14)), "#4fb8a8", MID, 8)
    s += S(C((-30, -4), (-44 + w, -60), (-46, -110), (0, -144), (46, -112), (42, -60), (34, -2)), MI, MID, 8, inner=F(C((-16, 6), (-20, -50), (10, -56), (30, -40), (28, 6)), MIL))
    return s + S(P((-22, -134), (-28, -164), (-8, -148), (2, -176), (14, -148), (32, -162), (26, -132)), "#6fd0f5", "#14406c", 7) + mask(p, [(-40, -104), (4, -112), (50, -104), (48, -78), (4, -70), (-38, -78)], -90, dx=4) + (fangs((-18, 4, 26), -68, 11, 6) if p.mouth < .3 else maw(p, 6, -58, 32))
foe("mire_eel", feet=None, gait="slide", atk="thrust", hc=MI, hr=13, body=eel, R=trident(wood=WOOD, wst=WOOD_D), Rrot=14, Rsc=.84, Rat=(62, -46), Lat=(-52, -48), shw=62)
def hexhat(p): return S("M-54,-108 C-42,-150 -52,-194 -100,-190 C-88,-224 -34,-230 0,-194 C26,-168 44,-140 56,-108Z", PURPLE, PURPLE_D, 8) + S("M-57,-110 C-52,-122 -49,-130 -47,-140 C-16,-128 22,-128 47,-138 C52,-128 56,-118 59,-108Z", "#6fbf4a", GREEN_D, 6) + S(C((-88, -98), (-46, -116), (0, -119), (46, -116), (88, -98), (46, -88), (0, -86), (-46, -88)), "#8f5fd8", PURPLE_D, 8, (0, -7)) + S(R(-12, -130, 24, 18, 4), GOLD, GOLD_D, 5)
foe("mire_hexer", scale=1.35, big=True, hc="#4aa65a", hr=14, atk="cast", body=lambda p: egg("#4aa65a", F(R(-70, -46, 140, 60, 0), "#5a3a94") + F(E(4, -20, 30, 26), MIL)) + mask(p, None, -82) + (fangs((-28, -10, 8, 26), -60, 13, 7) if p.mouth < .3 else maw(p, 0, -50, 36, teeth=6)), hat=hexhat, R=lambda p: S("M-7,46 C-14,-20 4,-60 -7,-120 C-10,-160 44,-164 46,-124 L34,-122 C32,-142 6,-142 8,-118 C14,-60 2,-20 8,46Z", WOOD, WOOD_D, 7, (-4, -3)) + g(lantern("#9ad64a", "#f0ffc0", halo="#c8ff6a"), 40, -72, .62), Rrot=4, Rat=(72, -44), Lat=(-60, -42), behind=cape("#5a3a94", PURPLE_D), cape=cape("#5a3a94", PURPLE_D))

# ================================================================== camp 3: Desert
def scarab(p):
    s = legs4(p, (-44, -14, 20, 48), "#474b70", amp=9)
    s += S(C((-74, -30), (-62, -84), (-14, -108), (26, -88), (32, -40), (10, -20), (-50, -18)), "#4a9ff0", "#14406c", 8, (-9, -10), inner=L("M-22,-108 Q-6,-60 -20,-16", "#2f6fc4", 8) + F(R(-90, -38, 140, 12, 0), GOLD)) + S(C((14, -30), (10, -78), (44, -96), (78, -76), (82, -38), (52, -20)), GOLD, GOLD_D, 8)
    return s + "".join(g(S("M-7,0 C-16,-18 -6,-34 10,-38 C2,-24 6,-12 8,0Z", GOLD_L, GOLD_D, 6, (-3, -2)), x, y, 1, r) for x, y, r in ((30, -88, -12), (62, -86, 18))) + S(E(46, -92, 13, 10), RED, RED_D, 6) + g(S(C((-26, -14), (0, -18), (27, -14), (25, 10), (0, 14), (-24, 10)), INKF, INK, 5, (0, 0)) + face(p, -3, 0, sock=None, col=YEL, sc=.68), 52, -60) + (fangs((40, 62), -40, 12, 6) if p.mouth < .3 else maw(p, 52, -36, 22, h1=22, teeth=4))
foe("sand_scarab", feet=None, gait="run", atk="bite", body=scarab, shw=76)
def flower6(c, st): return "".join(g(S(C((0, 0), (-10, -14), (0, -28), (10, -14)), c, st, 5, (-2, -3)), 0, 0, 1, a) for a in (-70, -35, 0, 35, 70)) + S(E(0, -3, 8), GOLD, GOLD_D, 5)
glove = lambda c=RED, st=RED_D: S(C((-24, 4), (-22, -20), (0, -30), (24, -20), (26, 6), (10, 22), (-12, 20)), c, st, 8, (-6, -7), inner=L("M4,-28 Q14,-14 6,0", dark(c, .78), 5)) + S(R(-16, 14, 32, 14, 5), CREAM, CREAM_D, 6)
foe("sand_cactling", size=(1, 1.02), feet="#8a5a33", atk="punch", hc=None, body=lambda p: egg("#4aa65a", "".join(L(f"M{x},-150 Q{x * 1.5:.0f},-70 {x},0", "#358a46", 7) for x in (-28, 0, 28))) + "".join(L(d, "#fffbe8", 5) for d in ("M-60,-86 l-12,-5", "M-62,-56 l-13,2", "M60,-86 l12,-5", "M62,-56 l13,2", "M-40,-124 l-8,-10", "M40,-124 l8,-10")) + mask(p, mouth=(0, -58, 18)), hat=lambda p: g(flower6("#ff8fc0", "#7a2a50"), 0, -138, 1.1), hatAt=(0, -136), R=glove(), Rat=(72, -44), L=glove(), Lat=(-72, -44))
H["sand_cactling"].pop("hc", None)
def jackalhead(p):
    ear = S(P((-14, 16), (-12, -52), (18, 8)), "#3f4266", "#12131f", 8, (-5, -3), inner=F(P((-6, 8), (-6, -28), (8, 6)), GOLD)); return g(ear, -28, -134, 1, -6) + g(ear, 28, -134, 1, 6, True)
def sash(col, trim): return F(R(-70, -48, 140, 60, 0), col) + F(R(-70, -48, 140, 10, 0), trim)
foe("sand_jackal", size=(.98, 1.1), hc="#3f4266", hr=13, atk="thrust", body=lambda p: jackalhead(p) + egg("#3f4266", sash("#fff6e6", GOLD) + F(R(-9, -38, 20, 50, 0), "#55b8f0"), "#12131f") + mask(p, None, -84) + (S(C((-4, -70), (16, -74), (34, -66), (20, -54), (2, -56)), "#33365a", "#12131f", 6) + S(E(32, -68, 6), "#12131f", None, 2, (0, 0)) if p.mouth < .3 else maw(p, 8, -58, 26, teeth=4)), R=spear("#ffd34d", "#e2952a", "#55b8f0"), Rrot=12, Rsc=1.1, Rat=(62, -48), Lat=(-56, -44))
def wraps(p):
    s = egg("#f3e4c0", "".join(L(f"M-60,{y} Q0,{y + 12} 60,{y - 6}", "#d3bd8c", 6) for y in (-118, -96, -44, -22)), "#4a3a26")
    return S(C((-40, -110), (-78, -128), (-104, -118), (-86, -106), (-100, -90), (-70, -94), (-40, -96)), "#f3e4c0", "#4a3a26", 7) + s + S(R(-54, -112, 108, 14, 6), GOLD, GOLD_D, 6, (0, -4)) + S(E(0, -105, 8), "#55b8f0", "#14406c", 5, (-2, -2)) + mask(p, [(-44, -90), (0, -94), (46, -88), (44, -66), (0, -60), (-44, -68)], -77, mouth=(0, -56, 18))
def pot(sn=True): return S(C((-18, -40), (-28, -18), (-22, 8), (0, 16), (22, 8), (28, -18), (18, -40)), "#e07a35", "#6e2408", 7, (-6, -7), inner=F(R(-40, -20, 80, 10, 0), "#55d6ff")) + S(R(-20, -48, 40, 12, 5), "#ffb057", "#6e2408", 6, (0, -4)) + (S(C((-4, -46), (-10, -62), (4, -74), (16, -66), (6, -60), (8, -46)), "#8fdc5a", GREEN_D, 6) if sn else "")
foe("sand_mummy", hc="#f3e4c0", hr=14, atk="throw", body=wraps, R=g(pot(), 0, -10), Rrot=8, Rat=(68, -46), Lat=(-58, -44))
foe("sand_golem", scale=1.4, big=True, heavy=1, feet="#c98a3c", footw=29, hr=0, atk="slam", body=mire_sand.golem, R=mire_sand.golem_hand(True), Rat=(91, -56), Rrot=mire_sand.REST_R, L=mire_sand.golem_hand(False), Lat=(-92.5, -58), shw=104)
def scorp(p):
    s = legs4(p, (-66, -36, -6, 24), "#c7303c", RED_D, 24, 14, 8); c = "#e8433f"; sw = 5 * p.wing + (26 if p.mouth > .8 else 0)
    t = [(-70, -34), (-112, -52), (-126, -96), (-100 + sw * .5, -134), (-60 + sw, -146)]
    for (x, y), r in zip(t, (25, 23, 21, 19, 17)): s += S(E(x, y, r), c, RED_D, 8, (-5, -6))
    s += g(S("M-6,12 C-20,-6 -6,-34 30,-26 C14,-16 14,0 10,14Z", GOLD, GOLD_D, 7, (-3, -4)), -44 + sw, -150, 1, 20 + sw)
    s += S(C((-76, -22), (-66, -56), (-10, -64), (40, -54), (56, -24), (20, -8), (-50, -8)), c, RED_D, 8, inner="".join(L(f"M{x},-64 Q{x + 8},-36 {x},-6", "#b8283a", 7) for x in (-46, -20, 6)))
    return s + g(S(E(0, 0, 38, 36), "#474b70", "#12131f", 8) + mask(p, [(-28, -12), (0, -16), (30, -12), (28, 12), (0, 16), (-28, 12)], 0, sc=.74, mouth=(0, 14, 14)) + crown(w=28, h=30, y=-28), 40, -76)
def pincer(p): return S(C((-20, 8), (-16, -20), (10, -34), (52, -26), (34, -12), (56, 2), (24, 20), (-6, 20)), "#e8433f", RED_D, 8, (-5, -7))
foe("sand_scorpion", scale=1.3, big=True, feet=None, gait="run", atk="bite", body=scorp, R=pincer, Rrot=0, Rat=(84, -34), shw=100, tail=None)

# ================================================================== camp 4: Red Rock
KO, KOD = "#f0813c", "#6e2408"
def kobtail(c, st): return S(C((-36, -30), (-70, -26), (-96, -50), (-104, -84), (-84, -72), (-70, -52), (-40, -52)), c, st, 7)
def snout(c, st, p): return S(C((-6, -74), (24, -80), (56, -68), (50, -50), (18, -46), (-8, -54)), c, st, 6, (-3, -4)) + F(E(46, -68, 3.5), st) + (fangs((14, 32), -50, 11, 5) if p.mouth < .3 else maw(p, 22, -46, 24, h1=26, teeth=4))
def minerhat(p): return S("M-56,-104 C-58,-150 -28,-166 0,-166 C28,-166 56,-150 56,-104Z", GOLD, GOLD_D, 8) + S(R(-64, -114, 134, 16, 8), "#eba32e", GOLD_D, 7, (0, -5)) + S(E(20, -132, 19), STEEL, STEEL_D, 7, (-3, -4)) + S(E(22, -132, 11), "#fff6c0", "#c98a1c", 4, (-2, -2))
def pick(): return S(R(-7, -110, 14, 150, 5), WOOD, WOOD_D, 7, (-4, 0)) + S("M-66,-92 C-40,-130 40,-130 66,-92 C40,-106 20,-108 12,-108 L-12,-108 C-20,-108 -40,-106 -66,-92Z", STEEL, STEEL_D, 7, (-3, -6))
foe("rock_miner", hc=KO, hr=13, feet="#8a3a1c", atk="chop", tail=kobtail(KO, KOD), body=lambda p: egg(KO, cloth(-46, "#4a7be0", None, "#2f56b0")) + mask(p, None, -86) + snout(KO, KOD, p), hat=minerhat, hatAt=(0, -108), R=pick(), Rrot=16, Rat=(64, -46), Lat=(-56, -42), trail=(50, 124, "#fff"))
def tnt(p, w=1): return "".join(S(R(x, -52, 20, 56, 6), RED, RED_D, 6, (-4, 0)) for x in (-32, -12, 8)) + S(R(-36, -34, 68, 14, 4), CREAM, CREAM_D, 6, (0, -4)) + L("M0,-52 Q6,-70 20,-72", CREAM_D, 7) + g(F(star(8, 20, 9), "#ff7a2b") + F(star(8, 12, 5), "#fff3b0"), 24, -74, 1 + .15 * p.wing, 40 * p.t)
def mohawk(p): return S(P((-46, -112), (-54, -146), (-30, -134), (-22, -168), (-2, -140), (16, -170), (26, -138), (50, -150), (46, -110)), "#3a3550", "#14101f", 8)
foe("rock_blaster", hc="#e2443f", hr=14, feet="#8a3a1c", atk="throw", tail=kobtail("#e2443f", RED_D), body=lambda p: egg("#e2443f", cloth(-46, "#a3633a", GOLD)) + mask(p, None, -86) + snout("#e2443f", RED_D, p), hat=mohawk, hatAt=(0, -116), R=lambda p: g(tnt(p), 0, 0) if not (p.clip == "attack" and .3 < p.t < .8) else "", Rrot=10, Rat=(70, -50), Lat=(-58, -42))
def boulderback(p):
    s = legs4(p, (-46, -14, 22, 50), "#e2a23c", GOLD_D, 24, 20, 8)
    s += "".join(g(S("M-16,12 C-10,-10 -8,-24 2,-42 C8,-24 14,-8 18,12Z", "#ff8a2b", "#7a1a0c", 6, (-4, -2)), x, y, 1 + .06 * p.wing, r) for x, y, r in ((-50, -92, -28), (-12, -110, -4), (26, -96, 22)))
    s += S(C((-80, -28), (-72, -76), (-30, -104), (18, -100), (46, -64), (48, -28), (0, -16)), "#94593a", "#3a1a10", 9, (-9, -10), inner="".join(F(blob_, "#7a4630") for blob_ in (E(-44, -66, 15, 12), E(-6, -80, 17, 13), E(22, -52, 13, 10), E(-24, -42, 13, 9)))) + S(R(-80, -34, 128, 14, 6), BONE, BONE_D, 6, (0, -4))
    return s + S(C((34, -26), (30, -62), (56, -80), (92, -66), (98, -36), (70, -18)), GOLD, GOLD_D, 8) + g(S(C((-24, -13), (0, -16), (26, -13), (24, 8), (0, 12), (-24, 8)), INKF, INK, 5, (0, 0)) + face(p, -3, 0, sock=None, col=YEL, sc=.62), 66, -54) + ("" if p.mouth < .3 else maw(p, 72, -30, 20, h1=22, teeth=4))
foe("rock_boulderback", feet=None, gait="run", atk="bite", body=boulderback, shw=86)
def batwing(c, st, sh): return S("M0,0 C20,-40 60,-52 98,-34 C90,-20 92,-4 98,12 C82,4 74,8 66,22 C56,8 44,8 34,22 C26,10 12,12 2,18Z", c, st, 7, (-4, -8), sh)
def bat(p):
    s = "".join(g(g(batwing("#8a4bd0", PURPLE_D, "#5f2f9c"), 0, 0, .96, -30 * p.wing), x, -84, 1, 0, f) for x, f in ((-34, True), (34, False)))
    ear = S(P((-15, 14), (-10, -28), (16, 6)), "#474a72", "#15172b", 7, (-4, -3)); s += g(ear, -24, -112, 1, -8) + g(ear, 24, -112, 1, 8, True) + S(E(0, -78, 44, 40), "#474a72", "#15172b", 8, (-7, -8))
    return s + mask(p, [(-34, -90), (0, -96), (36, -90), (34, -66), (0, -60), (-34, -66)], -78, sc=.84) + (fangs((-12, 12), -60, 15, 7) if p.mouth < .3 else maw(p, 0, -56, 24, h1=26, teeth=4)) + "".join(S(R(x - 6, -46, 12, 14, 4), "#5a3d8c", PURPLE_D, 5, (0, 0)) for x in (-14, 14))
foe("rock_bat", feet=None, gait="fly", fly=34, atk="bite", body=bat, shw=40)
def crystals(c, st, pts): return "".join(g(S(P((-13, 14), (-15, -20), (0, -42), (15, -20), (13, 14)), c, st, 7, (-5, -4)), x, y, k, r) for x, y, r, k in pts)
fistrock = lambda c="#94593a", st="#3a1a10": S(C((-32, 10), (-34, -20), (-10, -36), (22, -34), (36, -8), (28, 24), (-10, 28)), c, st, 9, (-7, -8), inner=L("M-6,-10 V10 M12,-12 V8", dark(c, .75), 6))
foe("rock_geode", scale=1.45, big=True, heavy=1, size=(1.2, 1), feet="#7a4630", footw=26, atk="slam", body=lambda p: egg("#94593a", "", "#3a1a10") + S(C((-34, -52), (0, -58), (36, -52), (34, -18), (0, -10), (-32, -18)), BONE, BONE_D, 7, (0, -3)) + S(C((-24, -46), (0, -50), (26, -46), (24, -22), (0, -16), (-24, -22)), "#b06ae8", "#3a1868", 5, (-4, -5), inner=F(P((-6, -44), (8, -34), (-2, -20), (-14, -32)), "#ecc8ff")) + mask(p, [(-42, -98), (0, -104), (42, -98), (40, -72), (0, -66), (-40, -72)], -84, col="#ff7ab8", mouth=(0, -66, 18)), hat=crystals("#c98aff", "#3a1868", ((-32, -128, -26, .95), (0, -142, 0, 1.2), (32, -128, 26, .95))), hatAt=(0, -130), R=fistrock(), Rat=(80, -42), Rrot=0, L=fistrock(), Lat=(-80, -42), shw=88)
def drill(p): return g(S(P((0, -30), (66, -6), (66, 6), (0, 30)), STEEL, STEEL_D, 8, (-2, -8), "#8fa5c2", inner="".join(L(f"M{x + (p.t * 40) % 20:.0f},-34 L{x - 12 + (p.t * 40) % 20:.0f},34", "#8fa5c2", 6) for x in (0, 20, 40, 60))) + S(R(-26, -32, 30, 64, 9), GOLD, GOLD_D, 8), 14, 0)
foe("rock_foreman", scale=1.4, big=True, size=(1.1, 1), hc=KO, hr=14, feet="#8a3a1c", atk="punch", tail=kobtail(KO, KOD), body=lambda p: egg(KO, cloth(-46, "#a3633a", GOLD)) + mask(p, None, -86) + snout(KO, KOD, p), hat=lambda p: g(minerhat(p), 0, 0) + S(R(-20, -178, 40, 14, 6), RED, RED_D, 6), hatAt=(0, -108), R=drill, Rrot=0, Rat=(68, -42), Lat=(-58, -42), behind=lambda p: S(R(-88, -88, 34, 50, 9), RED, RED_D, 7))

# ================================================================== camp 5: Howling wood
def wolf(p, c="#5a608c", c2="#aab0cc", st="#15172b"):
    s = g(S(C((0, 10), (-34, -6), (-56, -36), (-44, -58), (-18, -46), (8, -14)), c2, st, 8), -54, -46, 1, 10 * p.wing) + legs4(p, (-48, -26, 24, 46), c2, st, 28, 18, 14)
    s += S(P((-70, -30), (-66, -72), (-46, -92), (-34, -84), (-22, -100), (-8, -88), (6, -102), (16, -86), (34, -80), (30, -26), (-20, -18)), c, st, 8, (-8, -9))
    ear = S(P((-12, 12), (-8, -26), (14, 6)), c, st, 7, (-4, -3)); s += g(ear, 26, -104, 1, -10) + g(ear, 56, -102, 1, 8, True)
    s += S(C((6, -62), (14, -100), (44, -112), (72, -98), (106, -72), (104, -56), (70, -44), (24, -42)), c, st, 8) + S(E(102, -72, 9, 8), "#2b1b30", None, 3, (0, 0)) + g(S(C((-24, -13), (0, -16), (26, -13), (24, 8), (0, 12), (-24, 8)), INKF, INK, 5, (0, 0)) + face(p, -3, 0, sock=None, col=YEL, sc=.64), 46, -82)
    return s + (fangs((66, 82), -52, 13, 6) if p.mouth < .3 else maw(p, 78, -46, 26, h1=30, teeth=5))
foe("howl_wolf", feet=None, gait="run", atk="bite", body=wolf, shw=84)
def owlwing(p, f): return g(g(S(C((0, 0), (30, -20), (66, -16), (78, 12), (62, 26), (56, 40), (38, 34), (28, 46), (6, 30)), "#a3633a", "#3a1e10", 7, (-5, -7), inner=L("M20,0 Q40,2 62,22", "#7a4630", 6)), 0, 0, 1, -24 * p.wing), -40 if f else 40, -78, 1, 0, f)
foe("howl_owl", feet=None, gait="fly", fly=26, atk="cast", body=lambda p: owlwing(p, True) + owlwing(p, False) + egg("#a3633a", F(E(0, -36, 32, 34), "#ffe6b8") + "".join(L(f"M{x},{y} q6,7 12,0", "#d99a55", 5) for x, y in ((-20, -46), (4, -46), (-8, -30), (-20, -16), (6, -16))), "#3a1e10") + "".join(S(E(x, -84, 22, 21), INKF, INK, 5, (0, 0)) for x in (-20, 22)) + face(p, -84, 1, sock=None, col=YEL, sc=.9) + S(P((-9, -74), (11, -74), (1, -56 + 8 * p.mouth)), GOLD, GOLD_D, 5) + "".join(S(R(x - 7, -16, 14, 12, 4), GOLD, GOLD_D, 5, (0, 0)) for x in (-16, 16)), hat=lambda p: g(S("M-54,-108 C-42,-150 -52,-186 -90,-182 C-78,-214 -34,-220 0,-190 C26,-166 44,-140 56,-108Z", PURPLE, PURPLE_D, 8) + S("M-57,-110 C-52,-120 -49,-128 -47,-136 C-16,-126 22,-126 47,-134 C52,-126 56,-118 59,-108Z", GOLD, GOLD_D, 6) + S(C((-80, -100), (-46, -114), (0, -117), (46, -114), (80, -100), (46, -92), (0, -90), (-46, -92)), "#8f5fd8", PURPLE_D, 8, (0, -6)), 0, -8), shw=40)
def stump(p):
    s = S("M-58,-128 L58,-128 C54,-80 58,-30 88,4 L52,-2 L36,10 L10,-2 L-14,10 L-34,-2 L-86,6 C-58,-30 -54,-80 -58,-128Z", "#a3633a", "#3a1e10", 9, inner=L("M-32,-120 V-90 M36,-54 V-14 M-40,-40 V-10 M12,-118 V-104", "#7a4630", 7))
    return s + mask(p, [(-40, -94), (0, -100), (42, -94), (40, -66), (0, -60), (-40, -66)], -80, col="#8fe9ff", glow="#55d6ff") + maw(p, 0, -42, 30, h0=16, h1=34, teeth=5) + S(E(0, -128, 60, 20), "#ecc58b", "#3a1e10", 8, (0, 0)) + L(E(0, -128, 34, 10), "#c4915a", 5) + S(C((10, -132), (14, -160), (44, -176), (66, -166), (52, -146), (26, -138)), "#5cb544", GREEN_D, 7, inner=L("M16,-136 Q34,-154 60,-164", "#3a8a30", 5))
foe("howl_stump", size=(1.02, 1), feet=None, gait="waddle", atk="punch", body=stump, R=fistrock("#a3633a", "#3a1e10"), Rrot=0, Rat=(84, -52), Rsc=.86, L=fistrock("#a3633a", "#3a1e10"), Lat=(-84, -52), Lsc=.86, shw=82)
leafp = S("M0,6 C-10,-20 -46,-40 -62,-24 C-66,-2 -30,14 0,6Z", "#6fcc4a", GREEN_D, 7, (-4, -6), inner=L("M-4,2 Q-28,-10 -52,-18", "#3a8a30", 5))
foe("howl_sprout", scale=.92, gait="hop", atk="bite", feet="#7a4630", body=lambda p: S(C((-50, -30), (-46, -76), (0, -94), (46, -76), (50, -30), (0, -10)), "#a3633a", "#3a1e10", 8, inner="".join(F(E(x, y, 4, 3), "#7a4630") for x, y in ((-34, -28), (34, -34), (0, -20)))) + mask(p, [(-36, -72), (0, -78), (38, -72), (36, -48), (0, -42), (-36, -48)], -60, col="#8fe9ff", glow="#55d6ff", sc=.86) + ("" if p.mouth < .3 else maw(p, 0, -34, 24, h1=26, teeth=4)), hat=lambda p: L("M0,-88 V-116", "#3a1e10", 16) + L("M0,-88 V-116", "#6fcc4a", 7) + g(leafp, 0, -116, 1.05, 10 * p.wing) + g(leafp, 0, -116, 1.05, -10 * p.wing, True), hatAt=(0, -90), taillag=1)
def wisp(p):
    w = 7 * p.wing; s = F(C((0, -150), (62, -60), (40, 4), (0, 14), (-40, 4), (-62, -60)), "#8fe9ff", .28)
    s += "".join(S(C((0, 0), (22, -16), (36, 2), (14, 14)), "#8fe0ff", "#14406c", 6, (-3, -4)).join(["", ""]) if False else g(S(C((0, 0), (20, -22), (38, -4), (16, 14)), "#8fe0ff", "#14406c", 6, (-3, -4)), x, -46, 1, 10 * p.wing, f) for x, f in ((-44, True), (44, False)))
    return s + S(f"M{w:.0f},-146 C16,-108 56,-86 54,-46 C52,-12 26,0 0,0 C-26,0 -52,-12 -54,-46 C-56,-86 -10,-100 {w:.0f},-146Z", "#8fe0ff", "#14406c", 8, (-9, -8), "#4a9fe0", inner=F(E(0, -14, 34, 16), "#e0fbff")) + mask(p, [(-38, -66), (0, -72), (40, -66), (38, -40), (0, -34), (-38, -40)], -52, sc=.88, mouth=(0, -32, 16))
foe("howl_wisp", feet=None, gait="fly", fly=22, atk="bite", body=wisp, shw=38)
def banshee(p):
    w = 6 * p.wing; hair = S(C((30, -160), (-20, -182), (-64, -168), (-116 + w, -140), (-94, -128), (-126 + w, -104), (-90, -98), (-104 + w, -70), (-60, -78), (-30, -100), (20, -120)), "#f0f2ff", "#4a4a80", 8, inner=L("M10,-160 Q-50,-150 -100,-116 M10,-142 Q-40,-130 -80,-92", "#c0c4e8", 6))
    s = hair + S(P((-34, -84), (34, -84), (54, -20), (40, -30), (30, 0), (14, -16), (0, 6), (-14, -16), (-30, 0), (-40, -30), (-54, -20)), PURPLE, PURPLE_D, 8)
    return s + S(E(0, -118, 44, 42), "#7fe0b8", "#0f4a48", 8, (-7, -8)) + S(C((-46, -118), (-40, -158), (0, -172), (42, -158), (48, -116), (26, -140), (0, -146), (-26, -138)), "#f0f2ff", "#4a4a80", 7) + mask(p, [(-34, -130), (0, -134), (36, -130), (34, -108), (0, -102), (-34, -108)], -118, col="#ff5fa8", sc=.8) + S(E(2, -92, 11, 7 + 14 * p.mouth), "#2b1b40", "#0f4a48", 5, (0, 0))
foe("howl_banshee", scale=1.35, big=True, feet=None, gait="fly", fly=18, atk="cast", hc="#7fe0b8", hr=13, body=banshee, hat=crown("#c98aff", "#3a1868", 32, 32, -158, "#ff5fa8", "#8f5fd8"), hatAt=(0, -150), Rat=(66, -72), Lat=(-46, -66), R=S(P((-6, -8), (-2, -28), (6, -10)), "#7fe0b8", "#0f4a48", 5, (0, 0)), Rrot=60, shw=50)
clawh = lambda c, st, r=26: S(E(0, 0, r), c, st, 8, (-6, -7)) + "".join(g(S(P((-6, 0), (6, 0), (2, 20)), BONE, BONE_D, 5, (0, 0)), x, r - 9, 1, -x * 1.2) for x in (-15, 0, 15))
def werewolf(p, c="#6a78b0", st="#15172b", belly="#c3cbe6"):
    s = g(S(C((0, 8), (-40, -4), (-70, -40), (-60, -66), (-30, -50), (6, -18)), c, st, 8), -44, -30, 1, 9 * p.wing)
    ear = S(P((-15, 14), (-10, -32), (17, 6)), c, st, 8, (-4, -3), inner=F(P((-7, 8), (-6, -14), (8, 5)), "#ff9cb0")); s += g(ear, -30, -146, 1, -10) + g(ear, 32, -146, 1, 10, True)
    s += S(P((-60, -20), (-66, -84), (-80, -92), (-60, -106), (-66, -124), (-44, -126), (-36, -150), (0, -156), (40, -150), (48, -126), (68, -122), (60, -104), (78, -90), (64, -82), (58, -18), (0, -8)), c, st, 9, inner=F(C((-30, -10), (-34, -46), (0, -60), (34, -46), (30, -10)), belly) + F(R(-90, -26, 180, 40, 0), "#7a4bc2"))
    return s + mask(p, [(-42, -116), (0, -122), (44, -116), (42, -90), (0, -84), (-42, -90)], -102) + S(C((-8, -92), (18, -98), (50, -86), (44, -68), (14, -64), (-12, -72)), c, st, 7) + S(E(42, -88, 8, 7), "#2b1b30", None, 3, (0, 0)) + (fangs((10, 28), -68, 13, 6) if p.mouth < .3 else maw(p, 18, -62, 28, h1=30, teeth=5))
foe("howl_werewolf", scale=1.4, big=True, size=(1.05, 1.05), feet="#5a6494", footw=26, atk="punch", body=werewolf, R=clawh("#6a78b0", "#15172b"), Rrot=0, Rat=(74, -56), L=clawh("#6a78b0", "#15172b"), Lat=(-72, -52), shw=76)

# ================================================================== camp 6: Bandits
def raccoon(p):
    ear = S(P((-16, 14), (-14, -22), (16, 4)), "#8d93ac", "#22253a", 7, (-4, -3), inner=F(P((-8, 8), (-8, -8), (7, 4)), "#33364a")); return g(ear, -36, -122, 1, -8) + g(ear, 36, -122, 1, 8, True)
def rtail(p): return "".join(S(E(x, y, r), c, "#22253a", 7, (-4, -5)) for x, y, r, c in ((-58, -30, 18, "#8d93ac"), (-78, -44, 19, "#474b60"), (-94, -64, 19, "#8d93ac"), (-102, -88, 17, "#474b60")))
def bandhat(c=RED, st=RED_D): return S(C((-46, -124), (-78, -142), (-106, -134), (-88, -118), (-102, -98), (-72, -102), (-46, -108)), c, st, 7) + S(R(-54, -128, 108, 22, 9), c, st, 7, (0, -6), inner="".join(F(E(x, -118, 4), "#fff3e0") for x in (-34, -10, 14, 38)))
def cutlass(): return S("M-8,-18 C-10,-60 0,-92 32,-112 C34,-72 26,-42 14,-18Z", "#e7eef8", STEEL_D, 7, (-7, -2), "#a9b8d6") + S(C((-24, -16), (0, -26), (26, -14), (20, 2), (-18, 2)), GOLD, GOLD_D, 6) + S(R(-5, -2, 11, 20, 5), "#8a4b2a", None, 5)
foe("band_cutthroat", hc="#8d93ac", hr=13, tail=rtail, body=lambda p: raccoon(p) + egg("#8d93ac", F(E(0, -56, 40, 24), "#f0f2fb") + cloth(-38, "#c7303c", "#6b3a22"), "#22253a") + mask(p, None, -84) + S(E(2, -64, 7, 5), "#22253a", None, 2, (0, 0)) + ("" if p.mouth < .3 else maw(p, 2, -50, 22, h1=24, teeth=4)), hat=bandhat(), hatAt=(0, -116), R=cutlass(), Rrot=18, Rat=(62, -44), Lat=(-56, -40), trail=(40, 116, "#fff"))
def fox(p, c="#ff8a34", st="#6e2408"):
    ear = S(P((-16, 14), (-10, -34), (17, 4)), c, st, 7, (-4, -3), inner=F(P((-8, 8), (-7, -16), (8, 4)), "#4a1c14")); return g(ear, -34, -122, 1, -8) + g(ear, 34, -122, 1, 8, True)
def foxtail(p, k=1): return g(S(C((0, 8), (-34, 6), (-62, -18), (-70, -56), (-48, -68), (-24, -46), (2, -20)), "#ff8a34", "#6e2408", 8) + clip(C((0, 8), (-34, 6), (-62, -18), (-70, -56), (-48, -68), (-24, -46), (2, -20)), F(E(-62, -60, 28, 26), "#fff6e6")) + L(C((0, 8), (-34, 6), (-62, -18), (-70, -56), (-48, -68), (-24, -46), (2, -20)), "#6e2408", 8), -40, -26, k, 6 * p.wing)
def xbow(p):
    s = S(R(-34, -9, 92, 18, 6), WOOD, WOOD_D, 7, (0, -5)); pull = p.clip != "attack" or p.t < .3; x = 0 if pull else 44
    s += L(f"M44,-44 L{x},0 L44,44", "#fff7e0", 4) + S("M38,-50 C70,-24 70,24 38,50 C46,20 46,-20 38,-50Z", STEEL, STEEL_D, 7, (-3, 0))
    return s + (L("M4,-6 L74,-6", WOOD_D, 10) + L("M4,-6 L74,-6", "#f0c890", 4) + S(P((70, -16), (94, -6), (70, 4)), "#e7eef8", STEEL_D, 5, (0, -3)) if pull else "")
def foxmuzzle(p, st="#6e2408"): return S(C((-22, -66), (4, -74), (30, -66), (20, -48), (4, -42), (-14, -48)), "#fff6e6", st, 6, (-2, -3)) + S(E(4, -68, 7, 5), "#2b1b20", None, 2, (0, 0)) + ("" if p.mouth < .3 else maw(p, 4, -48, 20, h1=22, teeth=4))
foe("band_crossbow", hc="#ff8a34", hr=13, atk="shoot", tail=foxtail, body=lambda p: fox(p) + egg("#ff8a34", cloth(-46, "#3f7a4a", "#6b3a22"), "#6e2408") + mask(p, None, -84) + foxmuzzle(p), hat=bandhat(PURPLE, PURPLE_D), hatAt=(0, -116), R=xbow, Rrot=0, Rsc=.82, Rat=(56, -42), Lat=(-54, -40))
def bearears(c, st):
    e = S(E(0, 0, 18), c, st, 8, (-4, -5), inner=F(E(0, 3, 9), "#d99a6a")); return g(e, -40, -128) + g(e, 40, -128)
foe("band_barrel", size=(1.12, 1.03), hc="#8a5030", hr=17, feet="#5a3020", atk="chop", body=lambda p: bearears("#8a5030", "#2e1410") + egg("#8a5030", "", "#2e1410") + mask(p, None, -86, mouth=(0, -62, 18)) + S("M-60,-60 C-70,-40 -68,-20 -58,-6 Q0,8 58,-6 C68,-20 70,-40 60,-60 Q0,-48 -60,-60Z", "#d08a48", "#3a1a10", 8, inner=L("M-30,-60 V6 M0,-56 V6 M30,-60 V6", "#a9662f", 5)) + L("M-64,-50 Q0,-36 64,-50 M-62,-14 Q0,0 62,-14", STEEL_D, 13) + L("M-64,-50 Q0,-36 64,-50 M-62,-14 Q0,0 62,-14", STEEL_S, 6), hat=bandhat(), hatAt=(0, -116), R=S("M-9,20 L-7,-30 C-26,-60 -24,-100 4,-106 C32,-100 32,-60 11,-30 L9,20Z", "#c98a4c", "#3a1a10", 8, (-5, -5)) + "".join(S(E(x, y, 6), STEEL, STEEL_D, 4, (-2, -2)) for x, y in ((-8, -84), (16, -80), (4, -62))), Rrot=16, Rat=(66, -48), Lat=(-64, -44), trail=(36, 110, "#fff"))
def rat(p):
    e = S(E(0, 0, 20), "#8a8298", "#2a2234", 7, (-4, -5), inner=F(E(0, 2, 11), "#ff9cb8")); s = L(f"M-40,-24 C-80,-10 -90,-40 {-112 + 5 * p.wing:.0f},-30", "#6a2a44", 13) + L(f"M-40,-24 C-80,-10 -90,-40 {-112 + 5 * p.wing:.0f},-30", "#ff9cb8", 6)
    return s + g(e, -28, -128) + g(e, 34, -128) + egg("#8a8298", cloth(-44, "#5a6a94", "#6b3a22"), "#2a2234") + mask(p, None, -86) + S(C((-6, -74), (24, -80), (60, -66), (50, -52), (16, -48), (-8, -56)), "#a59cb4", "#2a2234", 6) + S(E(56, -67, 7), "#ff7fa0", "#6a2a44", 4, (0, 0)) + (S(R(20, -52, 13, 15, 3), "#fffbe8", "#2a2234", 5, (0, 0)) if p.mouth < .3 else maw(p, 24, -46, 22, h1=22, teeth=4))
def sack(): return S(C((-36, 24), (-46, -14), (-24, -44), (0, -52), (26, -44), (48, -12), (36, 24), (0, 34)), "#d9a35a", "#5a3410", 8, (-8, -9), inner=S(star(5, 18, 8, cy=-4), GOLD, GOLD_D, 5)) + S(C((-18, -48), (-26, -70), (0, -62), (26, -70), (18, -48)), "#d9a35a", "#5a3410", 7)
foe("band_looter", hc="#a59cb4", hr=13, body=rat, L=sack(), Lat=(-74, -92), Lback=True, Lnohand=True, Lsc=1, R=dagger(46, GOLD, GOLD_D), Rrot=20, Rat=(62, -42), trail=(30, 70, "#fff"), feet="#ff9cb8")
bombi = lambda p: S(E(0, -20, 28), "#3a3550", "#14101f", 8, (-6, -7)) + F(E(-9, -30, 7, 5), "#8f8ab0") + S(R(-8, -56, 16, 12, 4), STEEL_S, STEEL_D, 5) + L("M0,-56 Q4,-70 16,-72", CREAM_D, 7) + g(F(star(8, 18, 8), "#ff7a2b") + F(star(8, 11, 5), "#fff3b0"), 20, -74, 1 + .2 * p.wing, 45 * p.t)
def pig(p):
    e = S(P((-16, 12), (-20, -18), (14, 0)), "#ffa6a8", "#6e2430", 7, (-3, -4)); return g(e, -42, -118) + g(e, 42, -118, 1, 0, True) + egg("#ffa6a8", cloth(-50, "#c7303c", GOLD, GOLD) + F(P((-14, -50), (18, -50), (2, -18)), "#fff6e6"), "#6e2430") + mask(p, None, -88) + S(E(3, -66, 20, 14), "#ff8a94", "#6e2430", 6, (-3, -4), inner=F(E(-4, -66, 4, 6), "#6e2430") + F(E(10, -66, 4, 6), "#6e2430")) + ("" if p.mouth < .3 else maw(p, 3, -42, 24, h1=22, teeth=4)) + fangs((-22, 28), -58, 15, 6, up=True)
foe("band_powder", scale=1.4, big=True, size=(1.14, 1), hc="#ffa6a8", hr=15, feet="#3a2038", atk="throw", body=pig, hat=lambda p: g(bicorne(p), 0, -2).replace("#2f56c4", "#3a3550").replace("#101c4a", "#14101f"), hatAt=(0, -116), R=bombi, Rrot=0, Rat=(72, -52), L=bombi, Lat=(-72, -50))
def rapier(): return S(P((-4, -20), (-3, -128), (0, -142), (3, -128), (4, -20)), "#eef4fb", STEEL_D, 6, (-3, 0)) + S(C((-24, -18), (0, -30), (24, -18), (16, -4), (-16, -4)), GOLD, GOLD_D, 6) + S(R(-5, -6, 10, 22, 4), "#4d2394", None, 5)
foe("band_duelist", scale=1.35, big=True, hc="#ff8a34", hr=13, atk="thrust", tail=lambda p: foxtail(p, 1.35), tailAt=(-30, -30), body=lambda p: fox(p) + egg("#ff8a34", cloth(-52, PURPLE, GOLD, GOLD) + F(P((-12, -52), (18, -52), (3, -24)), "#fff6e6"), "#6e2408") + mask(p, None, -84) + foxmuzzle(p), hat=bandhat(), hatAt=(0, -116), R=rapier(), Rrot=24, Rat=(64, -50), Lat=(-56, -50), behind=cape("#4d2394", PURPLE_D, 56), cape=cape("#4d2394", PURPLE_D, 56), trail=(40, 140, "#ffd1e2"))

# ================================================================== camp 7: Frost fortress
OG, OGD = "#5aa8d0", "#123a5c"
def ohelm(p): return horns(sc=1.1, y=-122, x=42) + S("M-55,-100 C-58,-146 -28,-164 0,-164 C28,-164 58,-146 55,-100Z", "#3f6fe0", "#14204f", 8) + S(R(-62, -114, 124, 20, 8), GOLD, GOLD_D, 7, (0, -6))
def otusks(p): return fangs((-22, 24), -50, 17, 7, up=True) if p.mouth < .3 else maw(p, 0, -48, 28, teeth=5) + fangs((-26, 28), -40, 17, 7, up=True)
def tower(): return S("M-34,-52 Q0,-64 34,-52 V44 Q0,58 -34,44Z", "#3f6fe0", "#14204f", 8, (-5, -7), inner=F(R(-10, -70, 20, 130, 0), "#2f56b0")) + S(P((0, -20), (15, 0), (0, 20), (-15, 0)), GOLD, GOLD_D, 6, (-3, -4))
foe("fort_guard", size=(1.08, 1), hc=OG, hr=14, feet="#5a3a28", atk="thrust", body=lambda p: egg(OG, cloth(-44, "#3f6fe0", "#6b3a22"), OGD) + mask(p, None, -82) + otusks(p), hat=ohelm, hatAt=(0, -106), R=spear("#d8f4ff", "#8fd0f0", GOLD), Rrot=20, Rat=(62, -44), L=tower(), Lat=(-62, -46), Lnohand=True)
def rockb(p): return S(P((-46, 4), (-50, -30), (-26, -58), (14, -62), (48, -40), (50, -4), (22, 14), (-22, 16)), "#9fb0c8", "#33405a", 9, (-9, -10), inner=F(P((-30, -28), (-10, -46), (14, -44), (-6, -28)), "#d8e4f0")) if not (p.clip == "attack" and .3 < p.t < .85) else ""
foe("fort_thrower", size=(1.05, 1.03), hc=OG, hr=17, feet="#4a3020", atk="throw", body=lambda p: egg(OG, cloth(-42, "#8a5030", GOLD), OGD) + mask(p, None, -84) + otusks(p), hat=S(P((-54, -96), (-66, -128), (-40, -138), (-32, -160), (-4, -150), (16, -166), (32, -144), (58, -136), (56, -96), (0, -108)), "#8a5030", "#2e1410", 8), hatAt=(0, -110), R=lambda p: g(rockb(p), -14, -20, .92), Rrot=0, Rat=(62, -122), Lat=(-62, -46))
def hammer(c=STEEL, st=STEEL_D, gem="#55d6ff", n=112, sc=1): return g(S(R(-7, -n, 14, n + 46, 6), WOOD, WOOD_D, 7, (-4, 0)) + S(R(-44, -n - 36, 88, 54, 10), c, st, 9, (-7, -8)) + S(R(-52, -n - 30, 16, 42, 5), GOLD, GOLD_D, 7) + S(R(36, -n - 30, 16, 42, 5), GOLD, GOLD_D, 7) + S(E(0, -n - 9, 13), gem, "#10527c", 6, (-3, -4)), 0, 0, sc)
foe("fort_hammer", size=(1.2, 1.05), hc=OG, hr=18, feet="#4a3020", atk="chop", force=1.1, body=lambda p: egg(OG, cloth(-46, "#7f8fb0", "#6b3a22"), OGD) + mask(p, None, -82) + otusks(p), hat=ohelm, hatAt=(0, -106), R=hammer(sc=.9), Rrot=18, Rat=(70, -48), Lat=(-68, -46), trail=(40, 140, "#dff4ff"))
def gnomehat(p): return S("M-56,-96 C-50,-140 -30,-180 -66,-206 C-20,-216 40,-170 56,-96 C20,-108 -20,-108 -56,-96Z", "#3f6fe0", "#14204f", 8) + S(R(-60, -110, 120, 18, 8), "#eef2fb", "#5a6690", 7, (0, -5)) + S(E(-68, -204, 13), "#eef2fb", "#5a6690", 6)
def keg(p): return S("M-34,-52 C-44,-20 -44,16 -34,44 Q0,56 34,44 C44,16 44,-20 34,-52 Q0,-62 -34,-52Z", RED, RED_D, 8, (-8, -4), inner=F(R(-50, -22, 100, 34, 0), CREAM)) + T(0, 5, "TNT", 25, RED, sw=0, drop=False) + L("M-40,-30 Q0,-20 40,-30 M-40,24 Q0,36 40,24", STEEL_D, 9) + L("M0,-56 Q4,-72 16,-74", CREAM_D, 7) + g(F(star(8, 19, 8), "#ff7a2b") + F(star(8, 11, 5), "#fff3b0"), 20, -76, 1 + .2 * p.wing, 45 * p.t)
foe("fort_sapper", size=(.94, .92), hc=SKIN, hr=13, atk="punch", body=lambda p: egg(SKIN, cloth(-44, "#3f6fe0", "#6b3a22"), OGD) + mask(p, None, -84) + beard("#f0f4ff", "#5a6690", -70, 48, -12) + S(E(3, -66, 10, 8), "#ff9c84", "#8a3a28", 5, (-2, -3)), hat=gnomehat, hatAt=(0, -104), L=keg, Lat=(-72, -78), Lback=True, Rat=(58, -44), feet="#5a3a28")
def furhood(p): return S("M-60,-50 C-74,-120 -44,-172 2,-172 C50,-172 76,-120 62,-50 C40,-36 -38,-36 -60,-50Z", "#3f6fe0", "#14204f", 8) + ("" if p.back else S(cloud(48, 46, 12, 2, -88), "#f4f7ff", "#5a6690", 7, (-3, -4)) + S(E(2, -88, 38, 34), INKF, INK, 5, (0, 0)) + face(p, -92, 2, sock=None, col="#8fe9ff", glow="#55d6ff", sc=.85) + S(C((-30, -76), (2, -68), (34, -76), (24, -44), (2, -30 + 8 * p.mouth), (-20, -44)), "#f4f7ff", "#5a6690", 6))
foe("fort_shaman", scale=1.4, big=True, hc=OG, hr=14, feet="#4a3020", atk="cast", body=lambda p: egg("#3f6fe0", F(R(-70, -26, 140, 9, 0), "#8fe9ff"), "#14204f") + furhood(p), hat=lambda p: antlers(BONE, BONE_D, y=-160, x=30, sc=.95), hatAt=(0, -150), R=lambda p: staff(S(ngon_p(8, 34), "#7f8fb0", STEEL_D, 8, (-5, -6)) + S(P((-4, -20), (12, -8), (0, 0), (12, 10), (-6, 22), (2, 6), (-12, -4)), "#8fe9ff", "#10527c", 5, (0, 0)) + (F(star(8, 60, 26), "#d8f8ff", .55) if p.smear else ""), n=104), Rrot=6, Rat=(74, -46), Lat=(-60, -44))
def ngon_p(n, r): return P(*ngon(n, r, a0=22.5))

# ================================================================== summons
def base3(col="#6a76a0", st="#262c48"): return L("M0,-34 L-30,0 M0,-34 L30,0 M0,-34 V-2", st, 18) + L("M0,-34 L-30,0 M0,-34 L30,0 M0,-34 V-2", col, 8)
def turret(p):
    k = -12 * p.smear; s = base3() + "".join(g(S(R(0, -8, 62, 17, 5), STEEL_S, STEEL_D, 7, (0, -5)) + S(R(52, -11, 15, 23, 5), GOLD, GOLD_D, 6), 20 + k, y) for y in (-72, -48))
    if p.smear: s += g(F(star(8, 34, 14), "#ffb02e") + F(star(8, 20, 9), "#fff6cf"), 100, -60, p.smear)
    return s + S(C((-44, -44), (-40, -84), (0, -98), (34, -82), (36, -42), (0, -30)), "#e8343c", RED_D, 8, (-7, -8)) + g(S(E(0, 0, 13), "#8fe9ff", "#10527c", 6, (-3, -4)) + F(E(-4, -4, 4), "#fff"), -6, -98) + face(p, -62, -6, sock="#8a1f30", sc=.72)
foe("sum_turret", feet=None, scale=.86, atk="shoot", gait="slide", body=turret, shw=44)
foe("sum_flamer", feet=None, scale=.86, atk="shoot", gait="slide", shw=44, body=lambda p: base3() + S(R(-64, -86, 26, 50, 9), "#ff8a34", "#6e2408", 7) + S(R(18, -72, 62, 24, 7), "#d9893f", WOOD_D, 7, (0, -6)) + g(flame("#ff7a2b", "#fff3b0", "#7a1a0c", 1.0 + 1.3 * p.smear, p), 88, -56, 1, 90) + S(C((-44, -40), (-42, -82), (0, -94), (34, -80), (36, -40), (0, -28)), STEEL_S, STEEL_D, 8, (-7, -8)) + face(p, -60, -6, sock="#5a6690", sc=.72))
foe("sum_barricade", feet=None, atk="punch", gait="slide", shw=84, body=lambda p: "".join(S(P((x - 13, -58), (x, -100), (x + 13, -58)), STEEL, STEEL_D, 7, (-5, 0)) for x in (-58, -20, 20, 58)) + S(R(-80, -66, 160, 30, 8), "#c98a4c", WOOD_D, 8, (0, -8), inner=L("M-80,-50 H80", "#a9662f", 5)) + S(R(-84, -34, 168, 30, 8), "#c98a4c", WOOD_D, 8, (0, -8), inner=L("M-80,-18 H80", "#a9662f", 5)) + S(E(0, -36, 28), GOLD, GOLD_D, 8, (-5, -6)) + face(p, -36, 0, sock="#c98a1c", sc=.62))
def titan(p): return S(R(-64, -100, 128, 92, 30), GOLD, GOLD_D, 9, (-10, -10)) + S(E(0, -50, 25), "#474b70", "#15172b", 7, (0, 0)) + g(S(gear(17), "#ff7a2b", "#7a1a0c", 5, (-3, -3)), 0, -50, 1, 45 * p.t) + S(R(-36, -152, 72, 56, 20), STEEL_S, STEEL_D, 8) + face(p, -124, 2, sock="#22253a", col="#ffe173", sc=.8, mouth=(0, -106, 16)) + S(P((-14, -150), (0, -180), (14, -150)), RED, RED_D, 7) + g(S(R(-9, -50, 18, 60, 5), STEEL_S, STEEL_D, 7) + F(cloud(12, 10, 6, 0, -64 - 8 * abs(p.wing)), "#fff", .6), -62, -100)
fistm = lambda c=GOLD, st=GOLD_D: S(C((-28, 10), (-30, -18), (-8, -32), (20, -30), (32, -6), (24, 22), (-8, 24)), c, st, 8, (-6, -7), inner=L("M-6,-8 V10 M10,-10 V8", dark(c, .75), 5))
foe("sum_titan", scale=1.3, feet="#6a76a0", footw=28, atk="slam", heavy=1, body=titan, R=fistm(), Rrot=0, Rat=(84, -46), L=fistm(), Lat=(-84, -46), shw=80)
def skel(p, helm=True):
    s = S(R(-24, -44, 48, 36, 10), BONE, BONE_D, 7, inner=L("M-18,-32 H18 M-18,-20 H18", BONE_D, 5)) + S(C((-46, -62), (-54, -100), (-30, -136), (0, -142), (30, -136), (54, -100), (46, -62), (22, -48), (-22, -48)), BONE, BONE_D, 8)
    return s + "".join(S(E(x, -90, 16, 17), INKF, INK, 4, (0, 0)) for x in (-18, 24)) + face(p, -90, 3, sock=None, col="#8dffc0", glow="#3ddc8a", sc=.7) + F(P((-2, -70), (8, -70), (3, -78)), BONE_D) + (L("M-14,-58 H20 M-6,-63 V-53 M4,-63 V-53 M13,-63 V-53", BONE_D, 4) if p.mouth < .3 else maw(p, 3, -54, 20, h1=22, teeth=4))
foe("sum_skeleton", scale=.9, hc=BONE, hr=12, feet="#d8c49a", body=skel, hat=S("M-56,-108 C-56,-144 -28,-160 0,-160 C28,-160 56,-144 56,-108 C20,-120 -20,-120 -56,-108Z", "#474b70", "#15172b", 7) + S(R(-62, -118, 124, 14, 6), "#6a6f96", "#15172b", 6, (0, -4)), hatAt=(0, -110), R=sword(66, 7, guard=GOLD, gw=16), Rrot=20, Rat=(54, -40), Lat=(-46, -38), trail=(34, 88, "#d8ffe8"))
boneclub = S(C((-9, 16), (-8, -56), (-24, -72), (-14, -92), (2, -82), (18, -92), (28, -72), (11, -56), (10, 16)), BONE, BONE_D, 8, (-4, -4))
foe("sum_colossus", scale=1.32, size=(1.15, 1), hc=BONE, hr=18, feet="#d8c49a", footw=26, atk="chop", heavy=1, body=lambda p: horns(sc=1.1, y=-126, x=40) + S(R(-46, -64, 92, 56, 20), BONE, BONE_D, 8, inner=L("M-46,-50 H46 M-46,-34 H46 M-46,-18 H46", "#474b70", 8)) + S(P((0, -52), (14, -36), (0, -18), (-14, -36)), "#5affa8", "#0f5a3c", 6, (-3, -4)) + g(skel(p).split("</g><path", 1)[0] * 0 + S(C((-46, -62), (-54, -100), (-30, -136), (0, -142), (30, -136), (54, -100), (46, -62), (22, -52), (-22, -52)), BONE, BONE_D, 8) + "".join(S(E(x, -92, 16, 17), INKF, INK, 4, (0, 0)) for x in (-18, 24)) + face(p, -92, 3, sock=None, col="#8dffc0", glow="#3ddc8a", sc=.7) + (L("M-14,-64 H20 M-6,-69 V-59 M4,-69 V-59 M13,-69 V-59", BONE_D, 4) if p.mouth < .3 else maw(p, 3, -62, 22, h1=22, teeth=4)), 0, -4), R=boneclub, Rrot=16, Rsc=1.1, Rat=(66, -44), Lat=(-64, -42), trail=(40, 116, "#d8ffe8"), shw=80)
def tentacle(p):
    """an arm of the Kraken: one tapering piece that grows out of the water and curls in at the tip, suckers along its inner side. ex slam: 0 upright .. 1 down on the ground"""
    slam = (p.ex or {}).get("slam", 0); a = p.t * 2 * math.pi if not p.ex else 0; n = 46; H_ = 232; x = y = 0.; c = []; th = 0.
    for i in range(n + 1):
        q = i / n; th = -.42 * math.cos(q * 2.6) * (1 - abs(slam)) + .26 * math.sin(a - q * 3.4) * q * (1 - abs(slam)) + (1.95 * q ** .8 * slam if slam > 0 else 1.5 * q * slam) + 8.5 * max(0, q - .52) ** 1.5 * (1 - .75 * max(0, slam))
        c.append((x, y, th, 33 * (1 - q) ** .8 + 5)); x += math.sin(th) * H_ / n; y -= math.cos(th) * H_ / n
    side = lambda k, i: (c[i][0] + math.cos(c[i][2]) * c[i][3] * k, c[i][1] + math.sin(c[i][2]) * c[i][3] * k)
    tip = [(c[-1][0] + math.sin(c[-1][2] + b) * 5.5, c[-1][1] - math.cos(c[-1][2] + b) * 5.5) for b in (-.8, 0, .8)]; rim = lambda k0, k1, m=n: P(*[side(k0, i) for i in range(m + 1)], *[side(k1, i) for i in range(m, -1, -1)])
    d = P(*[side(-1, i) for i in range(n + 1)], *tip, *[side(1, i) for i in range(n, -1, -1)])
    s = clip(d, F(d, "#8a3fd0") + F(rim(-1.1, -.45), "#a75cf0") + F(rim(-.78, -.56, 34), "#d9a6ff") + F(rim(.1, 1.1), "#f7b3d6") + F(rim(.1, .24), "#6a28a8")) + L(d, "#2c0d52", 8)
    for q in range(4, 42, 5): x, y = side(.64, q); r = c[q][3] * .34; s += g(S(E(0, 0, r * .8, r), "#ffe3f0", "#a8447e", 3.2, (0, 0)) + F(E(r * .12, 0, r * .3, r * .42), "#c85a94"), x, y, 1, math.degrees(c[q][2]))
    w = p.t * 2 * math.pi; bob = lambda i: 3 * math.sin(w + i * 1.9)
    front = "".join(S(cloud(z, z * .72, 7, x, 2 + bob(i) * .5), "#ffffff", "#4a9ad6", 4, (-2, -3), "#c8eafc") for i, (x, z) in enumerate(((-40, 13), (40, 14), (-20, 16), (22, 15), (0, 17))))
    return g(S(E(0, 0, 54 + bob(0), 15), "#5cc0f4", "#1b5a9c", 5, (0, -3), "#3f9fe0") + L(E(0, 0, 40 - bob(0), 10), "#d8f4ff", 4), 0, 2) + s + front
def tentacle_slam():
    """it rears back, comes down hard and gets up again; the blow is on the third frame like everywhere"""
    return [Pose(clip="attack", t=i / 6, sx=sx, sy=sy, ex=dict(slam=v)) for i, (v, sx, sy) in enumerate(((-.35, 1, 1), (-.7, .95, 1.06), (1, 1.06, .95), (.92, 1.03, .98), (.55, 1, 1), (.2, 1, 1)))]
foe("sum_tentacle", scale=1.3, feet=None, noshadow=1, gait="slide", atk=tentacle_slam, body=tentacle, shw=46)

# ================================================================== bosses, seen from the front: bosses.py
H.update(bosses.BOSSES)                # the Sun Tyrant; the drawings of the other six are the old ones (2026-12-27) ...
H.update(boss7.BOSSES)                 # ... replaced on 2026-12-28 by the rounder concept without fingers. Take this line away to get them back
# ================================================================== monsters and elites, seen from the front since 2026-12-29: enemies/roster.py
OLD = dict(H)                          # the drawings before that, in parts: the goblin on the flag of the meadow (icons.py)
from enemies import roster
roster.install(H)                      # takes scale, gait, attack and shadow from the entries above and replaces the drawing. Without this line the old ones come back
# their colours, for the fortresses of the home march (vista.py)
BI, BR = "#2a1216", "#9a5638"
GN, GND = "#4aa65a", "#0f3322"
TY, TYD = "#f0b45a", "#6e3f12"
CJ, CJD = "#d8352f", "#3f0a10"
MF, MFD = "#eef0ff", "#4a4a80"
RV, RVD = "#4a3a7c", "#150c2c"
KG, KGD = "#6ab0d8", "#123a5c"
def mane(c, st, r1=268, r0=196, n=23, y=-292):
    return S(P(*[(math.cos(math.radians(-200 + i * 220 / (n - 1))) * (r1 if i % 2 else r0) * .98, y + math.sin(math.radians(-200 + i * 220 / (n - 1))) * (r1 if i % 2 else r0) * .92) for i in range(n)]), c, st, 10, (-12, -14))


def skill_clip(u):
    """the skill of a boss: `hit` frames of wind-up, then the blow and the way back"""
    return u["skill"][0]()
