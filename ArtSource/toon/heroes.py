"""10 heroes x 4 forms. Every entry is a unit dict for rig.draw. `backview` is the body seen from behind (home march)."""
from rig import *
from weapons import *
import crest, nyx

H = {}
def hero(name, **k):
    k.setdefault("hc", SKIN); k.setdefault("feet", "#3a3350"); H[name] = k
def bk(col, cl="", hair=None, st=INK):
    """from behind: hair or hood down to the collar"""
    return egg(col, cl) if hair is None else egg(col, cl) + clip(EGG, F(R(-80, -150, 160, 88, 0), hair) + F(C((-60, -76), (-40, -54), (-20, -66), (0, -48), (20, -66), (40, -54), (60, -76), (60, -110), (-60, -110)), hair)) + L(EGG, st, 8)
def wings(p, col="#f6f8ff", st="#4a5a86", sh="#c9d6f2", sc=1, x=34, y=-86):
    w = "M0,0 C24,-54 78,-74 124,-66 C112,-50 118,-42 108,-34 C112,-24 100,-14 92,-14 C90,-2 76,6 66,2 C54,16 22,18 0,14Z"
    o = ""
    for f in (False, True): o += g(g(S(w, col, st, 7, (-4, -9), sh, inner=L("M30,-8 Q60,-20 100,-36 M28,4 Q54,-2 86,-14", sh, 6)), 0, 0, sc, -14 * p.wing), -x if f else x, y, 1, 0, f)
    return o
def scarf(col="#ff4f86", st="#6b1436", d2="#d42e68", big=1):
    return g(S(C((0, 0), (-40, -4), (-82, -32), (-74, -6), (-98, 10), (-52, 22), (-4, 18)), col, st, 8, inner=L("M-10,8 Q-46,8 -78,-12", d2, 6)), -30, -60, big)
def cape(col, st=None, w=62, h=96): return S(f"M-30,-110 C{-w},-90 {-w - 14},-40 {-w - 8},-6 L{-w * .55:.0f},-16 L{-w * .2:.0f},-4 L{w * .2:.0f},-16 L{w * .55:.0f},-4 L{w + 8},-6 C{w + 14},-40 {w},-90 30,-110Z", col, st or line(col), 8)
def cape_low(col, st=None):
    """a cape seen from the front: it hangs behind the back and the feet, only its lower edge looks out on both sides (concept: Concept/Rowan_v02/rowan_cape_front.webp)"""
    return S("M-34,-104 C-54,-84 -60,-46 -66,-20 Q-67,-14 -61,-12 Q0,2 61,-12 Q67,-14 66,-20 C60,-46 54,-84 34,-104Z", col, st or line(col), 8, (0, -5))
def horns(col=BONE, st=BONE_D, x=48, y=-132, sc=1):
    h = S("M0,8 C22,2 34,-14 32,-46 C56,-22 50,18 6,28Z", col, st, 7, (-4, -4)); return g(h, x, y, sc) + g(h, -x, y, sc, 0, True)
def antlers(col=GOLD, st=GOLD_D, x=26, y=-150, sc=1, tip=None):
    a = L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", st, 21) + L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", col, 10)
    if tip: a += "".join(S(cloud(10, 10, 5, cx, cy), tip, None, 5, (-2, -3)) for cx, cy in ((40, -66), (64, -52), (1, -62), (28, -34)))
    return g(a, x, y, sc) + g(a, -x, y, sc, 0, True)
def crown(col="#ffc933", st=GOLD_D, w=40, h=44, y=-150, gem="#e2443f", sh="#ea9a22"):
    return S(P((-w, y), (-w - 7, y - h * .8), (-w * .48, y - h * .45), (0, y - h), (w * .48, y - h * .45), (w + 7, y - h * .8), (w, y)), col, st, 8, (-8, -4), sh) + S(E(0, y - 12, 8), gem, line(gem), 5, (-2, -3))
def halo(y=-190, rx=44): return L(E(0, y, rx, 12), GOLD_D, 15) + L(E(0, y, rx, 12), "#ffe173", 8)
def beard(col, st, y0=-76, w=54, lo=-14, line_=None):
    return S(C((-w, y0 - 14), (-w * .6, y0 + 4), (0, y0 + 2), (w * .6, y0 + 4), (w, y0 - 14), (w + 3, y0 + 22), (w * .72, lo - 14), (w * .5, lo), (w * .25, lo - 9), (0, lo + 8), (-w * .25, lo - 9), (-w * .5, lo), (-w * .72, lo - 14), (-w - 3, y0 + 22), t=.7), col, st, 8, inner=L(f"M{-w * .5},{y0 + 22} q6,14 4,22 M{w * .5},{y0 + 22} q-6,14 -4,22 M0,{y0 + 28} V{lo - 6}", line_ or dark(col, .84), 6))
def stache(col, st, y=-70, w=44): return S(C((0, y - 4), (w * .5, y - 12), (w, y + 6), (w * .55, y + 16), (0, y + 8), (-w * .55, y + 16), (-w, y + 6), (-w * .5, y - 12)), col, st, 7)
def nose(x=3, y=-76, col="#f0a071", st="#8a4428"): return S(E(x, y, 10, 8), col, st, 5, (-2, -3))
def fringe(col, st=None, y=0): return S(C((-57, -50), (-60, -108), (-34, -140), (0, -149), (34, -140), (60, -108), (58, -50), (46, -82), (34, -96), (16, -86), (4, -100), (-14, -88), (-34, -96), (-44, -82), t=.6), col, st or line(col), 7)


# ================================================================== ROWAN, knight
def plume(p, col, st, y=-180, sc=1, cup=(GOLD, GOLD_D)):
    """Rowan's plume (crest.py) in its holder on the crest: behind the helmet seen from the front, over it seen from behind. (under the helmet, holder, over the helmet)"""
    if p.back: a, b = crest.plume(col, st, sw=6.6, back=True); return g(a, 0, y + 1), "", g(b, 0, y + 1)
    return g(crest.plume(col, st, sw=7.4 / sc), 0, y, sc), g(crest.holder(*cup), 0, y), ""
def helm_f1(p):
    s, cup, top = plume(p, "#ff8f2e", "#7c2d0c", -176, .82)
    s += S("M-57,-98 C-60,-150 -32,-172 0,-172 C32,-172 60,-150 57,-98Z", STEEL, STEEL_D, 8, inner=F("M-38,-114 C-38,-140 -26,-154 -12,-156 C-26,-140 -27,-126 -27,-114Z", "#f3f9ff"))
    return s + (top if p.back else cup + S(R(-7, -169, 14, 69, 5), GOLD, GOLD_D, 6, (-4, 0))) + S(R(-70, -110, 140, 22, 10), STEEL_S, STEEL_D, 8, (0, -7)) + "".join(F(E(x, -99, 4), STEEL_D) for x in (-48, -24, 24, 48))
def nape(p):
    """form 1 from behind: the hair ends in a zigzag on the collar"""
    z = "M-80,-150 H80 V-62 L51,-58 L27,-66 L6,-49 L-19,-65 L-39,-51 L-60,-68 H-80Z"
    return egg(SKIN, F(R(-90, -80, 180, 38, 0), GOLD) + cloth(-43, BLUE, "#8a4b2a") + S(z, "#8a4b2a", "#4a2415", 5, (0, -6)))
def off_hand(shield):
    """the shield; from behind its inside, with the hand in the straps"""
    return lambda p: shield(p.back) + (hand(SKIN, 13) if p.back else "")
hero("knight_f1", size=(1.04, 1), body=lambda p: egg(SKIN, cloth(-56, BLUE, "#8a4b2a", GOLD)) + fringe("#8a4b2a") + face(p, -79, 8, mouth=(12, -58, 18)) + ("" if p.mouth else L("M2,-58 Q12,-62 22,-58", "#8a4428", 5)), backview=nape, hat=helm_f1,
     R=sword(), Rrot=20, Rsc=1.02, L=off_hand(lambda b: g(round_shield(back=b), 0, 0, .9)), Lat=(-62, -40), Lnohand=True, Rbehind=True, trail=(60, 132, "#ffffff"))
def helm_full(col, st, face_, cross, pcol, pst, long=False, sh=None):
    def f(p):
        s, cup, top = plume(p, pcol, pst, -181, 1 if long else .9, (cross, GOLD_D if cross != STEEL else STEEL_D))
        s += S("M-60,-62 C-64,-150 -34,-176 0,-176 C34,-176 64,-150 60,-62 C30,-48 -30,-48 -60,-62Z", col, st, 8, shade=sh, inner=L("M-52,-108 C-52,-146 -30,-166 4,-169", lite(col, .45), 5) + F("M-43,-124 C-41,-142 -32,-155 -20,-159 C-12,-161 -10,-155 -14,-150 C-21,-142 -25,-134 -27,-124 C-29,-116 -44,-115 -43,-124Z", "#ffffff", .7))
        if not p.back: s += S(P((-46, -104), (-6, -94), (4, -94), (52, -104), (52, -78), (4, -70), (-6, -70), (-46, -78)), "#1f2438", st, 6, (0, 0)) + face(p, -84, 3, slant=8, h=7, sock=None, col=face_, glow=face_, sc=.92)
        if not p.back: s += cup + S(R(-5, -173, 14, 125, 5), cross, GOLD_D if cross != STEEL else STEEL_D, 6, (-4, 0))
        if p.mouth and not p.back: s += "".join(F(E(x, -58, 3), "#1f2438") for x in (-26, -14, 20, 32))
        return s + top
    return f
hero("knight_f2", size=(1.08, 1.02), body=lambda p: egg(SKIN, cloth(-60, BLUE, "#8a4b2a", GOLD) + S(P((3, -46), (14, -32), (3, -18), (-8, -32)), GOLD, GOLD_D, 5)), hat=helm_full(STEEL, STEEL_D, "#9fe9ff", GOLD, BLUE, BLUE_D), hatAt=(0, -60),
     R=sword(112, 12), Rrot=20, L=off_hand(lambda b: kite(sc=.92, back=b)), Lat=(-62, -46), Lnohand=True, Rbehind=True, trail=(60, 142, "#dff2ff"), under=cape_low("#2f5fc0"), cape=cape("#2f5fc0"))
hero("knight_f3", size=(1.13, 1.05), body=lambda p: egg(SKIN, cloth(-60, "#e2343a", GOLD, GOLD) + S(P((-7, -52), (9, -52), (9, -40), (20, -40), (20, -28), (9, -28), (9, -14), (-7, -14), (-7, -28), (-18, -28), (-18, -40), (-7, -40)), GOLD_L, GOLD_D, 5)), hat=helm_full("#ffc93e", GOLD_D, "#fff3a8", STEEL, "#e52d39", RED_D, True, "#e2952a"), hatAt=(0, -60),
     R=sword(120, 13, guard="#e8343c", gst=RED_D), Rrot=20, L=off_hand(lambda b: kite(BLUE, BLUE_D, GOLD, GOLD_D, GOLD_L, 1.04, b)), Lat=(-66, -48), Lnohand=True, Rbehind=True, trail=(60, 152, "#ffe9a8"), under=cape_low("#c5202f", RED_D), cape=cape("#c5202f", RED_D))
hero("knight_f4", size=(1.13, 1.05), body=lambda p: egg(SKIN, cloth(-60, "#f6f8ff", GOLD, GOLD) + ("" if p.back else S(star(4, 20, 8, cx=2, cy=-34), "#6fe0ff", "#1d5a78", 5))), hat=helm_full("#ffd65a", GOLD_D, "#b8f4ff", "#f6f8ff", "#55d6ff", "#10527c", True, "#eba32e"), hatAt=(0, -60),
     R=sword(126, 13, "#fff6c8", "#ffd23f", GOLD_D, "#55d6ff", "#10527c", glowc="#ffe173"), Rrot=20, L=off_hand(lambda b: kite("#55b8ff", "#10527c", GOLD, GOLD_D, "#ffffff", 1.06, b)), Lat=(-66, -48), Lnohand=True, Rbehind=True, trail=(60, 164, "#fff1a8"), behind=lambda p: wings(p, sc=1.05), cape=lambda p: wings(p, sc=1.05))

# ================================================================== BRUNN, axe
def beanie(p):
    s = S("M-54,-118 C-56,-164 -28,-180 0,-180 C28,-180 56,-164 54,-118Z", "#2fa06a", "#0f3f33", 8, inner=L("M-24,-176 Q-34,-142 -31,-116 M0,-180 V-116 M24,-176 Q34,-142 31,-116", "#23855a", 7))
    return s + S(R(-66, -131, 132, 28, 13), CREAM, CREAM_D, 8, (0, -8), inner="".join(L(f"M{x},-127 V-107", "#e0c79a", 5) for x in range(-48, 60, 16))) + S(cloud(20, 18, 8, 0, -188), CREAM, CREAM_D, 7, (-5, -6))
def dwarf(cl, bc="#ff8a2b", bs="#7c2d0c", eye=-86, **k):
    return lambda p: egg(SKIN, cl) + face(p, eye, slant=11, **k) + beard(bc, bs, -72, lo=-16 + 4 * p.mouth) + face(replace(p, eye="blink"), 999, mouth=(3, -999 - 52, 22)) * 0 + (S(E(3, -50, 13, 6 + 8 * p.mouth), "#7c2f36", bs, 5, (0, 0)) if p.mouth and not p.back else "") + stache(lite(bc, .3), bs) + nose()
hero("axe_f1", size=(1.16, .98), feet="#5b3524", hr=17, body=dwarf(cloth(-50, "#d8433f", "#6b3a22")), backview=bk(SKIN, cloth(-50, "#d8433f", "#6b3a22"), "#d9601a"), hat=beanie, hatAt=(0, -116), R=axe(n=112, sc=.92), Rrot=10, L=None, trail=(50, 138, "#fff"), atk="chop")
def vhorns():
    """horns that sit in rings on the sides of the helmet, above its rim"""
    h = S("M-4,-16 C26,-18 40,-34 36,-68 C64,-40 58,8 -2,14Z", BONE, BONE_D, 7, (-4, -4)) + S(P((-12, -21), (5, -20), (7, 16), (-10, 19)), GOLD, GOLD_D, 6, (-4, 0))
    return g(h, 53, -139, 1.05, -6) + g(h, -53, -139, 1.05, 6, True)
def vhelm(p, horns_=True):
    return ("" if not horns_ else vhorns()) + S("M-56,-108 C-58,-158 -30,-174 0,-174 C30,-174 58,-158 56,-108Z", "#6a76a0", "#262c48", 8, inner=F(R(-60, -150, 22, 60, 0), "#8d9bc4")) + S(R(-9, -176, 18, 78, 6), GOLD, GOLD_D, 6) + S(R(-64, -122, 128, 24, 9), GOLD, GOLD_D, 8, (0, -7))
hero("axe_f2", size=(1.2, 1), feet="#5b3524", hr=18, body=dwarf(cloth(-50, "#8794b8", "#6b3a22") + "".join(F(E(x, y, 4), "#5a6690") for y in (-46, -20) for x in range(-50, 60, 14))), backview=bk(SKIN, cloth(-50, "#8794b8", "#6b3a22"), "#d9601a"), hat=vhelm, hatAt=(0, -110), R=axe(n=118, sc=.92, double=True), Rrot=24, Rat=(68, -48), trail=(50, 150, "#fff"), atk="chop")
def bear(p):
    ear = S(E(0, 0, 19), "#7a4a30", "#2e1810", 8, inner=F(E(0, 3, 10), "#d99a6a")); s = g(ear, -44, -160) + g(ear, 44, -160)
    s += S("M-62,-92 C-70,-160 -34,-186 0,-186 C34,-186 70,-160 62,-92 C44,-112 -44,-112 -62,-92Z", "#7a4a30", "#2e1810", 8)
    if p.back: return s
    s += S(C((-26, -132), (0, -150), (26, -132), (22, -112), (0, -106), (-22, -112)), "#a87048", "#2e1810", 6) + S(E(0, -138, 11, 8), "#2e1810", None, 3, (0, 0)) + "".join(L(f"M{x - 9},-150 L{x + 9},{-150 + 6 * (1 if x < 0 else -1)}", "#ffcf33", 6) for x in (-32, 32))
    return s + "".join(S(P((x - 7, -112), (x + 7, -112), (x, -92)), BONE, BONE_D, 5, (0, 0)) for x in (-34, -14, 14, 34))
hero("axe_f3", size=(1.24, 1.05), feet="#4a2a1c", hr=19, body=dwarf(cloth(-52, "#8a5a38", GOLD) + L("M-60,-50 L50,-14", "#4a2a1c", 10)), backview=egg("#7a4a30", cloth(-40, "#6a3e28", GOLD), "#2e1810"), hat=bear, hatAt=(0, -110), behind=cape("#7a4a30", "#2e1810", 66), cape=cape("#7a4a30", "#2e1810", 66), R=axe("#dfe8f4", "#9fb3cd", double=True, n=124, sc=.98), Rrot=26, Rat=(70, -48), trail=(50, 166, "#ffe9d0"), atk="chop")
def jarl(p):
    return antlers(sc=1.15, y=-158) + S("M-60,-96 C-62,-160 -32,-180 0,-180 C32,-180 62,-160 60,-96 C40,-108 -40,-108 -60,-96Z", "#474b70", "#15172b", 8) + S(R(-66, -126, 132, 22, 9), GOLD, GOLD_D, 8, (0, -7)) + S(P((0, -164), (14, -146), (0, -128), (-14, -146)), "#ff7a2b", "#7a1a0c", 6, (-3, -4))
hero("axe_f4", size=(1.26, 1.07), feet="#2c2340", hr=19, body=dwarf(cloth(-52, "#c7302f", GOLD) + S(P((-12, -50), (16, -50), (2, -28)), GOLD, GOLD_D, 5), "#5a5f8c", "#15172b", glow="#ffb02e", col="#fff1b8", sock=None), backview=egg("#474b70", cloth(-46, "#c7302f", GOLD)), hat=jarl, hatAt=(0, -110), behind=cape("#8a1f30", None, 68), cape=cape("#8a1f30", None, 68),
     R=axe("#ffb545", "#ff7a2b", "#7a1a0c", double=True, n=126, sc=1.02, collar="#ffe173", fire=True), Rrot=28, Rat=(70, -48), trail=(50, 176, "#ffb545"), atk="chop")

# ================================================================== NYX, blade: all drawings in nyx.py, after the user's concept Concept/Nyx_v02
def nyx_form(front, back): return lambda p: back(p) if p.back else front(p)
def nyx_tail(f, x, y): return lambda p: nyx.px(f(), x, y)
NYX = dict(hc=nyx.HAND, hr=14.5, feet="#381c59", Lat=(-45, -32), Rat=(49, -33), R=lambda p: nyx.dagger(), Rrot=32, tailAt=(-42, -56))
hero("blade_f1", **{**NYX, "body": nyx.form1, "backview": nyx.back1, "tail": lambda p: "" if p.back else nyx.px(nyx.tail1(), 427, 768), "Rbehind": True, "Ratback": (54, -44), "Latback": (-51, -25), "trail": (44, 92, "#ffd1e2")})
hero("blade_f2", **{**NYX, "size": (1.02, 1.02), "body": nyx.form2, "backview": nyx.plain_back(2), "tail": nyx_tail(nyx.tail2, 1148, 768), "taillag": 1, "trail": (46, 98, "#ffb6dc")})
hero("blade_f3", **{**NYX, "size": (1.04, 1.04), "hc": "#513f88", "feet": "#3c2163", "Rrot": 30, "Lat": (-42, -37), "Rat": (49, -37), "body": nyx.form3, "backview": nyx.plain_back(3), "tail": lambda p: g(nyx.px(nyx.tail1(), 427, 768), 2, -2, 1.07), "trail": (48, 106, "#ff9cc8")})
hero("blade_f4", **{**NYX, "size": (1.06, 1.06), "Rsc": 1.06, "hc": "#5a398f", "feet": "#381c59", "Rrot": 8.5, "Lat": (-35, -40), "Rat": (48, -48), "R": lambda p: nyx.scythe(), "body": nyx.form4, "backview": nyx.plain_back(4), "hat": nyx.crown_hat, "hatAt": (2, -126), "tail": nyx_tail(nyx.tail4, 1032, 771), "tailAt": (-38, -60), "taillag": 1.4, "trail": (56, 142, "#e2b8ff"), "atk": "slash"})

# ================================================================== FERN, bow
def quiver(col="#8a4b2a", band=GOLD, f1c="#fff0cf", f2c="#ee4a4a", st=WOOD_D):
    ar = "".join(L(f"M{x},-40 V-64", WOOD_D, 7) + S(P((x - 8, -60), (x, -82), (x + 8, -60)), c, None, 5, (-3, 0)) for x, c in ((-9, f1c), (6, f2c)))
    return g(ar + S(R(-15, -44, 30, 74, 8), col, st, 7, (-6, 0), inner=F(R(-20, -34, 40, 8, 0), band)), -50, -72, 1.05, -28)
def robin(p):
    return S(C((-26, -146), (-56, -180), (-60, -214), (-36, -208), (-14, -184), (-4, -158)), "#ee4a4a", None, 7, inner=L("M-18,-152 L-50,-204", "#ff8f80", 6)) + S("M-74,-100 C-48,-116 -44,-158 4,-176 C30,-164 46,-130 86,-106 C48,-92 -34,-90 -74,-100Z", "#4aa63c", GREEN_D, 8, inner=L("M-52,-112 Q4,-126 62,-114", "#2f7a30", 8))
freck = "".join(F(E(x, -60, 2.8), "#c9764a") for x in (-22, -30, 32, 40))
BOWK = dict(Rat=(72, -54), Rrot=-8, Rsc=.88, atk="shoot", Rnohand=False)
hero("bow_f1", size=(.96, 1), feet="#6b4028", body=lambda p: egg(SKIN, cloth(-56, GREEN, "#8a4b2a") + L("M-46,-54 L40,-22", "#6b3a22", 9)) + fringe("#f0692b", "#6e2408") + face(p, -78, mouth=(4, -58, 20)) + (freck if not p.back else ""), backview=bk(SKIN, cloth(-56, GREEN, "#8a4b2a"), "#f0692b"), hat=robin, behind=quiver(), cape=quiver(), R=lambda p: bow(p), **BOWK)
def dhood(p):
    s = S("M-58,-62 C-70,-120 -46,-164 -4,-172 C-20,-190 -46,-192 -66,-184 C-44,-212 6,-206 26,-172 C56,-156 72,-116 60,-62 C52,-92 40,-112 2,-114 C-36,-112 -50,-92 -58,-62Z", "#2f8a4a", "#0f3322", 8)
    return s if not p.back else S("M-58,-52 C-70,-120 -46,-164 -4,-172 C-20,-190 -46,-192 -66,-184 C-44,-212 6,-206 26,-172 C56,-156 72,-116 60,-52Z", "#2f8a4a", "#0f3322", 8)
hero("bow_f2", size=(1, 1.02), feet="#4a3020", body=lambda p: egg(SKIN, cloth(-56, "#2f8a4a", GOLD) + L("M-46,-54 L40,-22", "#6b3a22", 9)) + fringe("#f0692b", "#6e2408") + face(p, -78, mouth=(4, -58, 20)) + (S(C((-44, -66), (2, -60), (48, -66), (46, -44), (2, -36), (-42, -44)), "#5cc46a", "#0f3322", 6) if not p.back else ""), hat=dhood, behind=cape("#25703c", "#0f3322") + quiver(), cape=cape("#25703c", "#0f3322") + quiver(), R=lambda p: bow(p, "#a3633a", h=86, tip="#c9ffd2"), **BOWK)
def leafcrown(p):
    lf = "M0,10 C-14,-2 -12,-24 0,-34 C12,-24 14,-2 0,10Z"; return "".join(g(S(lf, c, GREEN_D, 6, (-4, -3)), x, y, 1, r) for x, y, r, c in ((-46, -128, -40, "#5cb544"), (-24, -142, -20, "#8fdc5a"), (0, -148, 0, "#5cb544"), (24, -142, 20, "#8fdc5a"), (46, -128, 40, "#5cb544")))
def elfears(col=SKIN): return S(P((-46, -92), (-92, -106), (-50, -72)), col, dark(col, .36), 7, (-3, -4)) + S(P((46, -92), (92, -106), (50, -72)), col, dark(col, .36), 7, (-3, -4))
hero("bow_f3", size=(1, 1.05), feet="#6b4028", body=lambda p: elfears() + egg(SKIN, cloth(-56, "#9ad64a", GOLD, GOLD)) + fringe("#ffcf45", "#7c4a0c") + face(p, -78, mouth=(4, -58, 20)), backview=bk(SKIN, cloth(-56, "#9ad64a", GOLD, GOLD), "#ffcf45"), hat=leafcrown, hatAt=(0, -124), behind=S(C((-30, -110), (-74, -70), (-70, -10), (-40, -24), (-20, -10), (20, -10), (40, -24), (70, -10), (74, -70), (30, -110)), "#ffcf45", "#7c4a0c", 8) + quiver(GOLD, "#5cb544", "#d8ff9a", "#5cb544", GOLD_D), cape=quiver(GOLD, "#5cb544", "#d8ff9a", "#5cb544", GOLD_D),
     R=lambda p: bow(p, "#ffc93e", GOLD_D, "#d8ff9a", h=90, grip="#5cb544"), **BOWK)
def leafwings(p):
    lf = S("M0,0 C20,-40 70,-58 110,-46 C104,-10 60,22 0,12Z", "#8fe07a", "#1e5c3a", 7, (-4, -8), inner=L("M6,2 Q50,-18 98,-40", "#5cb85a", 6)); lo = S("M0,0 C24,-14 60,-10 82,14 C56,34 20,30 0,12Z", "#5cc8a0", "#124a44", 7, (-4, -6)); o = ""
    for f in (0, 1): o += g(g(lf, 0, 0, 1, -12 * p.wing) + g(lo, 0, 12, 1, 8 * p.wing), -32 if f else 32, -88, 1, 0, bool(f))
    return o
hero("bow_f4", size=(1, 1.06), feet="#4a3020", body=lambda p: elfears("#c9f5dc") + egg("#c9f5dc", cloth(-56, "#3fae8a", GOLD, "#ff9cc0")) + fringe("#7fe8c0", "#145048") + face(p, -78, sock="#3f9a80", glow="#c9ffd2", mouth=(4, -58, 20)), backview=bk("#c9f5dc", cloth(-56, "#3fae8a", GOLD, "#ff9cc0"), "#7fe8c0"), hat=lambda p: antlers("#a3633a", WOOD_D, y=-128, sc=.95, tip="#ff9cc0"), hatAt=(0, -128), behind=leafwings, cape=leafwings, hc="#c9f5dc",
     R=lambda p: bow(p, "#ff9cc0", "#7a2a50", "#d8ff9a", h=94, grip="#3fae8a", orn="".join(S(cloud(9, 9, 5, 22, y), "#ffd1e2", "#7a2a50", 5, (-2, -2)) for y in (-52, 52))), **BOWK)

# ================================================================== PIP, mage
def whathat(col, st, brim, band, orn, tipc=GOLD, tst=GOLD_D, big=1):
    def f(p):
        s = S("M-54,-110 C-42,-152 -52,-196 -104,-196 C-92,-226 -34,-232 0,-196 C26,-170 44,-140 56,-110Z", col, st, 8, inner=L("M-30,-206 Q-14,-196 -10,-180", dark(col, .8), 7)) + S(E(-104, -190, 12), tipc, tst, 6)
        s += S("M-57,-112 C-52,-122 -49,-132 -47,-142 C-16,-130 22,-130 47,-140 C52,-130 56,-120 59,-110Z", band, line(band), 7, (-6, -5)) + S(C((-90, -100), (-46, -118), (0, -121), (46, -118), (90, -100), (46, -90), (0, -88), (-46, -90)), brim, st, 8, (0, -7))
        return g(s + ("" if p.back else orn), 0, (big - 1) * 108, big)
    return f
starorn = S(star(5, 19, 9, cx=8, cy=-168), GOLD_L, GOLD_D, 6, (-3, -3)); moonorn = S("M14,-186 C-8,-182 -10,-154 14,-150 C2,-160 2,-176 14,-186Z", GOLD_L, GOLD_D, 6, (-2, -3))
hero("mage_f1", size=(1, .95), feet="#5b3524", atk="cast", body=lambda p: egg(SKIN, cloth(-56, "#3b66d9", GOLD) + S(R(-10, -39, 22, 17, 4), GOLD_L, GOLD_D, 5, (-2, -2))) + fringe("#8a4b2a") + face(p, -78, slant=11, h=14, mouth=(4, -57, 20)), backview=bk(SKIN, cloth(-56, "#3b66d9", GOLD), "#8a4b2a"), hat=whathat("#3b66d9", "#14204f", "#4c7bf0", GOLD, starorn),
     R=lambda p: staff(claw() + orb("#55d6ff", "#10527c") + (g(burst_c("#b8f4ff"), 0, 0, 1.2) if p.smear else "") + spark(34, -32, 13) + spark(-36, -26, 9)), Rrot=8, Rat=(76, -42))
def burst_c(col): return F(star(8, 52, 22), col, .6)
def sage(cl, bc, bs, sk=SKIN, lo=-6, **k): return lambda p: egg(sk, cl) + face(p, -86, slant=11, **k) + beard(bc, bs, -74, 50, lo) + (S(E(3, -50, 12, 5 + 8 * p.mouth), "#7c2f36", bs, 5, (0, 0)) if p.mouth and not p.back else "") + stache(lite(bc, .4), bs, -68, 40) + nose(3, -74)
hero("mage_f2", size=(1.02, 1), feet="#5b3524", atk="cast", body=sage(cloth(-54, "#3b66d9", GOLD), "#eef2fb", "#5a6690"), backview=bk(SKIN, cloth(-56, "#3b66d9", GOLD), "#eef2fb"), hat=whathat("#3b66d9", "#14204f", "#4c7bf0", GOLD, starorn, big=1.06), R=lambda p: staff(claw("#a3633a") + orb("#8fe9ff", "#10527c", 25) + (burst_c("#d8f8ff") if p.smear else "")), Rrot=8, Rat=(76, -44), behind=cape("#2c4cad", "#14204f"), cape=cape("#2c4cad", "#14204f"))
hero("mage_f3", size=(1.04, 1.04), feet="#3a2458", atk="cast", body=sage(cloth(-54, "#7a3fc4", GOLD, GOLD), "#eef2fb", "#5a5290"), backview=bk(SKIN, cloth(-56, "#7a3fc4", GOLD), "#eef2fb"), hat=whathat("#7a3fc4", "#2a0f50", "#9a5fe4", GOLD, moonorn, big=1.1), hc=SKIN, R=lambda p: staff(L(E(0, 0, 34), GOLD_D, 15) + L(E(0, 0, 34), GOLD, 7) + orb("#d08aff", "#4a1a7c", 21) + (burst_c("#ecc8ff") if p.smear else ""), wood=GOLD, st=GOLD_D, straight=True), Rrot=8, Rat=(78, -44),
     L=g(S(P((-30, -20), (0, -12), (30, -20), (30, 18), (0, 26), (-30, 18)), CREAM, CREAM_D, 7, (0, -4), inner=L("M0,-12 V24 M-22,-6 L-8,-2 M-22,6 L-8,10 M22,-6 L8,-2 M22,6 L8,10", "#c98a5a", 4)), 0, -14), Lat=(-66, -44), behind=cape("#5c2a9c", "#2a0f50"), cape=cape("#5c2a9c", "#2a0f50"))
def orbit(near):
    """the ring goes around him: its far half is behind the body, the near half in front, and so are the planets on it"""
    def f(p):
        a = p.t * 2 * math.pi + .5; d = f"M-92,-40 A92,22 0 0 {0 if near else 1} 92,-40"; s = L(d, "#6b3a10", 11) + L(d, GOLD, 5)
        for q, r, c, st in ((a, 14, "#d08aff", "#4a1a7c"), (a + math.pi, 10, "#8fe9ff", "#10527c")):
            if (math.sin(q) >= 0) == near: s += S(E(-math.cos(q) * 92, -40 + math.sin(q) * 22, r), c, st, 6, (-3, -4))
        return s
    return f
hero("mage_f4", size=(1.02, 1.06), feet="#1d2a5c", atk="cast", hc="#8fd8ff", body=sage(cloth(-54, "#26357c", GOLD, GOLD) + "".join(F(E(x, y, 2.6), "#fff") for x, y in ((-34, -40), (-12, -24), (24, -44), (38, -22), (6, -18))), "#7fe4ff", "#134a78", "#8fd8ff", glow="#e4fbff", sock="#2f7ab0"), backview=bk("#8fd8ff", cloth(-56, "#26357c", GOLD), "#7fe4ff"), hat=whathat("#26357c", "#0b1236", "#3a50b8", GOLD, starorn, GOLD_L, big=1.12), behind=orbit(False), front=orbit(True), cape=orbit(True),
     R=lambda p: staff(L(E(0, 0, 38), GOLD_D, 15) + L(E(0, 0, 38), GOLD, 7) + glow(0, 0, 50, "#8fe9ff") + S(star(4, 30, 11), "#d8f8ff", "#10527c", 6, (-3, -4)) + (burst_c("#ffffff") if p.smear else ""), wood=GOLD, st=GOLD_D, straight=True), Rrot=8, Rat=(80, -46))

# ================================================================== BO, hook
stripes = F(R(-70, -56, 140, 90, 0), "#fff6e6") + "".join(F(R(-70, y, 140, 9, 0), "#3b66d9") for y in (-50, -33, -16)) + F("M26,-56 H70 V0 H4 Q30,-20 26,-56Z", "#1b1b50", .18)
def grin(p): return "" if p.back else S(C((-24, -66), (4, -62), (36, -68), (28, -48 + 12 * p.mouth), (6, -42 + 16 * p.mouth), (-16, -48 + 12 * p.mouth), t=.6), "#fffbe8" if not p.mouth else "#7c2f36", "#5a2413", 6, (0, 0), inner=(L("M-10,-66 V-40 M6,-66 V-40 M22,-66 V-40", "#d9b79a", 4) + F(R(7, -70, 14, 34, 0), GOLD)) if not p.mouth else F(R(-30, -72, 80, 14, 0), "#fffbe8") + F(R(7, -72, 13, 14, 0), GOLD) + F(E(6, -26, 16, 12), "#ff7d86"))
def bandana(p):
    s = S(C((-46, -128), (-80, -150), (-112, -142), (-94, -124), (-110, -102), (-78, -106), (-48, -110)), "#e8343c", RED_D, 8)
    return s + S("M-57,-102 C-62,-150 -34,-172 0,-172 C34,-172 62,-150 57,-102 C20,-116 -20,-116 -57,-102Z", "#e8343c", RED_D, 8, inner="".join(F(E(x, y, r), "#fff3e0") for x, y, r in ((-32, -128, 7), (-8, -148, 8), (20, -130, 7), (38, -150, 7), (-30, -158, 5)))) + L("M-54,-104 Q0,-120 54,-104", "#a81e2c", 7)
def rope(p): return L("M-60,-40 C-70,0 -30,24 14,24 C48,24 70,10 78,-20", "#6e5236", 14) + L("M-60,-40 C-70,0 -30,24 14,24 C48,24 70,10 78,-20", "#f0d8a0", 7) if p.clip == "idle" and not p.back else ""
hero("hook_f1", size=(1.12, 1), feet="#5b3524", hc=SKIN2, hr=17, atk="thrust", body=lambda p: egg(SKIN2, stripes) + face(p, -88, sock="#8a4428", brow="#3a2018") + grin(p), backview=bk(SKIN2, stripes, "#3a2018"), hat=bandana, over=rope, R=harpoon(), Rrot=14, Rat=(72, -54), trail=None)
def souwester(p): return S("M-52,-112 C-52,-158 -28,-172 0,-172 C28,-172 52,-158 52,-112Z", "#ffc93e", GOLD_D, 8) + S(C((-92, -92), (-50, -118), (0, -122), (50, -118), (88, -100), (50, -92), (0, -94), (-50, -90)), "#ffd75f", GOLD_D, 8, (0, -7))
hero("hook_f2", size=(1.16, 1.02), feet="#3a3350", hc=SKIN2, hr=17, atk="thrust", body=lambda p: egg(SKIN2, cloth(-54, "#ffc93e", "#8a4b2a") + L("M0,-54 V-8", "#d98a1c", 6) + F(E(14, -44, 4), "#8a4b2a") + F(E(14, -20, 4), "#8a4b2a")) + face(p, -88, sock="#8a4428") + beard("#4a7be0", "#16275c", -74, 52, -20) + (S(E(3, -52, 12, 6 + 8 * p.mouth), "#7c2f36", "#16275c", 5, (0, 0)) if p.mouth else "") + stache("#7fa4f4", "#16275c", -70, 40) + nose(3, -76, "#e08a5a"), backview=bk(SKIN2, cloth(-54, "#ffc93e", "#8a4b2a"), "#4a7be0"), hat=souwester, over=rope, R=harpoon(), Rrot=14, Rsc=1.08, Rat=(72, -54))
def bicorne(p):
    s = S(C((-70, -150), (-96, -190), (-70, -204), (-44, -186), (-40, -160)), "#eef2fb", "#5a6690", 7) + S("M-84,-122 C-70,-168 -30,-160 0,-186 C30,-160 70,-168 84,-122 C50,-104 -50,-104 -84,-122Z", "#2f56c4", "#101c4a", 8) + L("M-78,-122 C-50,-108 50,-108 78,-122", GOLD_D, 14) + L("M-78,-122 C-50,-108 50,-108 78,-122", GOLD, 7)
    return s if p.back else s + g(S(E(0, 0, 14, 12), BONE, BONE_D, 5) + F(E(-5, 0, 3.6), "#2b1b20") + F(E(5, 0, 3.6), "#2b1b20") + S(R(-7, 9, 14, 8, 3), BONE, BONE_D, 4), 0, -142)
hero("hook_f3", size=(1.2, 1.05), feet="#2c2340", hc=SKIN2, hr=18, atk="chop", body=lambda p: egg(SKIN2, cloth(-54, "#2f56c4", GOLD, GOLD) + F(P((-14, -54), (20, -54), (4, -20)), "#fff6e6")) + face(p, -88, sock="#8a4428") + beard("#4a7be0", "#16275c", -74, 52, -20) + (S(E(3, -52, 12, 6 + 8 * p.mouth), "#7c2f36", "#16275c", 5, (0, 0)) if p.mouth else "") + stache("#7fa4f4", "#16275c", -70, 42) + nose(3, -76, "#e08a5a"), backview=bk(SKIN2, cloth(-54, "#2f56c4", GOLD, GOLD), "#4a7be0"), hat=bicorne, hatAt=(0, -112), behind=cape("#24439c", "#101c4a", 66), cape=cape("#24439c", "#101c4a", 66), R=anchor(), Rrot=10, Rsc=.98, Rat=(74, -50), trail=(70, 190, "#dfeaf5"))
def coral(p):
    c = "M0,0 C-4,-24 -22,-30 -26,-54 M-4,-20 C6,-34 4,-48 8,-66 M-14,-34 C-26,-36 -36,-44 -42,-40"; o = ""
    for x, r in ((-34, -14), (0, 0), (34, 14)): o += g(L(c, "#7c2d0c", 20) + L(c, "#ff8a3c", 10), x, -128, .82, r, x > 0)
    return o + S(R(-54, -134, 108, 18, 8), GOLD, GOLD_D, 7, (0, -5))
def tent(p):
    d = "M0,0 C-34,6 -58,-14 -50,-44 C-42,-24 -20,-30 0,-20Z"; return "".join(g(S(d, "#7fe8c8", "#0f4a48", 7, (-4, -5), inner="".join(F(E(x, y, 4), "#ff9cc0") for x, y in ((-16, -8), (-32, -14)))), x, y, k, r + 5 * p.wing, f) for x, y, k, r, f in ((-34, -20, 1.1, 0, False), (34, -20, 1.1, 0, True), (-30, -46, .9, 24, False), (30, -46, .9, -24, True)))
hero("hook_f4", size=(1.2, 1.08), feet="#124a48", hc="#7fe8c8", hr=18, atk="thrust", body=lambda p: egg("#7fe8c8", cloth(-50, "#7a3fc4", GOLD, GOLD)) + face(p, -90, sock="#1f8a80", glow="#d8fff0") + ("" if p.back else "".join(g(S("M-8,0 C-14,20 -4,30 4,38 C-2,44 -12,40 -16,34", "#5cd0b0", "#0f4a48", 6, (-3, -3)), x, -72 - (4 if x == 4 else 0), .95 + .15 * p.mouth, r) for x, r in ((-26, 12), (-6, 4), (16, -4), (36, -12)))), backview=egg("#7fe8c8", cloth(-50, "#7a3fc4", GOLD, GOLD)), hat=coral, hatAt=(0, -122), behind=lambda p: tent(p), cape=lambda p: tent(p), R=trident(), Rrot=12, Rsc=1.04, Rat=(76, -54))

# ================================================================== MORROW, necro
def cowl(col, st, robe, trim, eyec="#c9ffdd", gl="#3ddc8a", clasp=True):
    def f(p):
        s = egg(col, F(R(-70, -48, 140, 60, 0), robe) + F(R(-70, -26, 140, 9, 0), trim) + F("M20,-140 H70 V0 H0 Q34,-50 20,-140Z", dark(col, .78), .8), st)
        s += S("M-54,-60 C-66,-120 -48,-158 -10,-172 C-2,-198 -26,-212 -54,-210 C-22,-238 26,-222 36,-176 C60,-150 66,-110 56,-60 C40,-44 -36,-44 -54,-60Z", col, st, 8)
        if p.back: return s
        s += S(C((4, -138), (38, -120), (46, -88), (34, -62), (4, -54), (-26, -62), (-38, -88), (-30, -120)), "#171326", trim, 8, (0, 0)) + face(p, -90, slant=12, h=13, sock=None, col=eyec, glow=gl, mouth=(4, -70, 20), mcol=gl)
        if clasp: s += S(C((-13, -54), (-14, -40), (-8, -32), (-7, -24), (9, -24), (10, -32), (16, -40), (15, -54), (1, -62)), BONE, st, 6, (-2, -3)) + F(E(-5, -44, 4, 5), st) + F(E(7, -44, 4, 5), st)
        return s
    return f
PALE = "#e6e0f0"
hero("necro_f1", size=(.96, 1.04), feet="#2a2438", hc=PALE, hr=14, atk="cast", body=cowl("#4a4a70", "#12101f", "#3f3f62", "#3ddc8a"), R=shovel(), Rrot=8, Rat=(78, -50), L=g(lantern(), 0, 46, .92), Lat=(-78, -84))
hero("necro_f2", size=(.98, 1.02), feet="#2a2438", hc=PALE, hr=14, atk="cast", body=cowl("#43436a", "#12101f", "#35355a", "#3ddc8a"), hat=lambda p: horns(sc=1.35, y=-136, x=42), hatAt=(0, -120), R=lambda p: staff(S(C((-20, 0), (-24, -24), (0, -40), (24, -24), (20, 0), (12, 10), (12, 22), (-12, 22), (-12, 10)), BONE, BONE_D, 7) + F(E(-9, -8, 6, 7), "#1c3a30") + F(E(10, -8, 6, 7), "#1c3a30") + F(E(-9, -8, 3), "#3ddc8a") + F(E(10, -8, 3), "#3ddc8a") + (burst_c("#8dffc0") if p.smear else ""), wood=BONE, st=BONE_D, straight=True), Rrot=8, Rat=(76, -46), L=g(lantern(), 0, 46, .8), Lat=(-76, -76))
def flame(col="#3ddc8a", li="#c9ffdd", st="#0f5a3c", sc=1, p=None):
    w = 0 if p is None else 5 * math.sin(p.t * 2 * math.pi); return g(F("M0,-54 C34,-20 30,18 0,20 C-30,18 -34,-20 0,-54Z", col, .3) + S(f"M{w:.1f},-44 C24,-16 24,12 0,14 C-24,12 -20,-10 -12,-18 C-10,-8 -4,-8 {w:.1f},-44Z", col, st, 6, (-3, -4)) + F("M0,-14 C10,-4 10,8 0,9 C-10,8 -8,-4 0,-14Z", li), 0, 0, sc)
hero("necro_f3", size=(1.02, 1.05), feet="#2a1b44", hc="#c9ffdd", hr=14, atk="cast", body=cowl("#7a3fb8", "#1f0a38", "#5a2a94", "#5affa8"), hat=crown("#6a6f96", "#15172b", 34, 40, -162, "#3ddc8a", "#474b70"), hatAt=(0, -150), behind=cape("#4d2394", "#1f0a38", 60), cape=cape("#4d2394", "#1f0a38", 60), R=lambda p: staff(flame(p=p, sc=1.1) + (burst_c("#8dffc0") if p.smear else ""), wood="#474b70", st="#15172b", straight=True), Rrot=8, Rat=(78, -46), L=lambda p: g(flame(p=p, sc=.9), 0, -26), Lat=(-74, -56))
hero("necro_f4", size=(1.06, 1.06), feet="#2a0f1c", hc="#ffe4d8", hr=15, atk="slash", body=cowl("#c7303c", "#2a060e", "#8f1c30", GOLD, "#d8ffe8", "#3ddc8a"), hat=lambda p: horns("#4a4a70", "#12101f", 40, -146, 1.6) + crown(GOLD, GOLD_D, 30, 34, -164, "#3ddc8a"), hatAt=(0, -150), behind=cape("#7a1428", "#2a060e", 64), cape=cape("#7a1428", "#2a060e", 64), R=scythe("#b8ffd8", "#5affa8", "#0f5a3c", "#4a4a70", "#12101f", glowc="#5affa8"), Rrot=10, Rsc=1.06, Rat=(76, -48), L=lambda p: g(flame(p=p, sc=.85), 0, -24), Lat=(-72, -52), trail=(56, 172, "#b8ffd8"))

# ================================================================== OTTO, tink
def goggles(y=-112, lens="#6fe0ff", fr="#d9a441", strap="#6b4028"):
    s = S(R(-60, y - 7, 120, 17, 7), strap, "#2e1710", 7, (0, -5))
    for x in (-22, 26): s += S(E(x, y, 21), fr, "#5a3410", 7, (-3, -4)) + S(E(x, y, 12), lens, "#1d5a78", 5, (-3, -4)) + F(E(x - 4, y - 5, 3.5), "#fff")
    return s
spikes = S(P((-58, -84), (-84, -118), (-58, -122), (-72, -164), (-38, -152), (-30, -198), (-2, -164), (24, -204), (34, -158), (72, -174), (60, -128), (88, -120), (60, -84), (50, -104), (-46, -104)), "#ff8a1f", "#7c2d0c", 8, (-8, -10), inner=L("M-28,-168 L-20,-134 M24,-172 L18,-138 M58,-150 L42,-130", "#ffc05a", 7))
def apron(col="#a3633a"): return S(R(-30, -46, 64, 36, 11), col, WOOD_D, 7, (-6, -6), inner=F(R(-20, -30, 44, 5, 0), "#ffe0a8")) + L("M-30,-42 L-46,-56 M34,-42 L48,-56", WOOD_D, 10)
def tooth(p): return "" if p.back or p.mouth else S(C((-10, -64), (4, -61), (20, -66), (14, -52), (0, -52)), "#7c2f36", "#5a2413", 5, (0, 0), inner=F(R(-12, -68, 36, 8, 0), "#fff"))
def cog(r=27, sc=1): return g(S(gear(r), GOLD, GOLD_D, 7, (-5, -5)) + S(E(0, 0, r * .33), "#7a4712", GOLD_D, 5, (0, 0)), 0, 0, sc)
backgear = lambda p: g(S(gear(44), "#d9893f", WOOD_D, 8, (-6, -7)), -48, -92, 1, 10 + 22 * p.t)
def tinker(cl, ap="#a3633a"): return lambda p: egg(SKIN, cl) + (apron(ap) if not p.back else "") + face(p, -82, slant=9, h=13, mouth=(4, -62, 22)) + tooth(p)
hero("tink_f1", size=(1, .92), feet="#6b4028", atk="chop", body=tinker(cloth(-56, "#4aa65a")), backview=bk(SKIN, cloth(-56, "#4aa65a", "#8a4b2a"), "#ff8a1f"), hat=lambda p: spikes + (goggles() if not p.back else S(R(-60, -119, 120, 17, 7), "#6b4028", "#2e1710", 7, (0, -5))), hatAt=(0, -108), behind=backgear, cape=backgear, R=wrench(), Rrot=14, Rat=(72, -46), L=g(cog(), -8, -28, 1, 12), Lat=(-64, -44), trail=(50, 138, "#fff"))
def cap(p): return S("M-58,-104 C-60,-152 -30,-168 0,-168 C30,-168 60,-152 58,-104 C20,-118 -20,-118 -58,-104Z", "#ffc93e", GOLD_D, 8) + S("M4,-116 C40,-124 78,-116 92,-102 C70,-96 30,-98 4,-104Z", "#eba32e", GOLD_D, 7) + (goggles(-130) if not p.back else "") + S(P((-52, -108), (-74, -96), (-62, -84), (-78, -70), (-46, -74)), "#ff8a1f", "#7c2d0c", 7)
hero("tink_f2", size=(1.04, .98), feet="#6b4028", atk="chop", body=tinker(cloth(-56, "#e07a35", "#6b4028"), "#8a5a38"), backview=bk(SKIN, cloth(-56, "#e07a35", "#6b4028"), "#ff8a1f"), hat=cap, hatAt=(0, -108), behind=lambda p: backgear(p) + S(R(-74, -88, 34, 56, 9), "#b5522f", "#4a1c10", 7) + S(R(-72, -112, 12, 28, 4), STEEL_S, STEEL_D, 6), cape=lambda p: S(R(-34, -96, 68, 66, 12), "#b5522f", "#4a1c10", 8) + g(cog(24), 0, -62, 1, 22 * p.t), R=wrench(GOLD, GOLD_D), Rrot=14, Rsc=1.06, Rat=(74, -48), L=g(cog(30), -8, -30), Lat=(-66, -46), trail=(50, 146, "#ffe9a8"))
def tophat(col, st, band, h=66, w=40, orn="", y=-112, tilt=-6): return lambda p: around(S(P((-w, y), (-w - 7, y - h), (w + 7, y - h), (w, y)), col, st, 8, (-9, -4)) + S(P((-w - 1, y - 2), (-w - 3, y - 22), (w + 3, y - 22), (w + 1, y - 2)), band, line(band), 6, (0, -5)) + S(R(-w - 34, y - 9, (w + 34) * 2, 18, 9), lite(col, .14), st, 8, (0, -6)) + ("" if p.back else orn), 0, y, tilt)
hero("tink_f3", size=(1.06, 1.02), feet="#3a2458", atk="chop", body=lambda p: tinker(cloth(-56, "#7a3fc4", GOLD, GOLD), "#5c2a9c")(p) + stache("#ff8a1f", "#7c2d0c", -66, 34), backview=bk(SKIN, cloth(-56, "#7a3fc4", GOLD, GOLD), "#ff8a1f"), hat=tophat("#7a3fc4", "#2a0f50", GOLD, 74, 42, g(cog(20), 2, -150) + S(E(32, -124, 13), "#6fe0ff", "#5a3410", 6, (-3, -4))), hatAt=(0, -108), behind=lambda p: backgear(p) + g(cog(24), 58, -104, 1, -30 * p.t), cape=lambda p: g(cog(40), 0, -60, 1, 22 * p.t), R=wrench(GOLD, GOLD_D, "#ffe0a0"), Rrot=14, Rsc=1.12, Rat=(76, -50), L=g(cog(34), -8, -32), Lat=(-68, -48), trail=(50, 154, "#ffe9a8"))
def mech(p):
    s = S(R(-74, -96, 148, 92, 26), STEEL_S, STEEL_D, 9, (-10, -9), inner=F(R(-74, -96, 148, 16, 0), STEEL_L))
    if p.back: return s + g(cog(30), 0, -52, 1, 22 * p.t)
    s += S(R(-46, -76, 92, 56, 12), "#2b3050", GOLD, 9, (0, 0), inner="".join(F(R(-40, y, 80, 6, 0), "#6fe0ff", .8) for y in (-66, -52, -38)))
    return s + "".join(F(E(x, y, 4.5), STEEL_D) for x in (-62, 62) for y in (-82, -20))
def king(p): return g(egg(SKIN) + face(p, -82, slant=9, h=13, mouth=(4, -60, 22)) + tooth(p) + S(P((-54, -92), (-74, -112), (-50, -122), (50, -122), (74, -112), (54, -92), (46, -106), (-46, -106)), "#ff8a1f", "#7c2d0c", 7) + (goggles(-106) if False else ""), 0, -58, .86) if not p.back else g(bk(SKIN, "", "#ff8a1f"), 0, -58, .86)
hero("tink_f4", size=(1.05, 1), feet="#6a76a0", footw=34, hc=GOLD, hr=22, atk="chop", shw=78, body=lambda p: king(p) + mech(p), hat=crown(w=36, h=42, y=-164), hatAt=(0, -150), behind=lambda p: S(R(-96, -120, 26, 60, 9), "#d9893f", WOOD_D, 7) + g(cog(34), 66, -98, 1, 30 * p.t), cape=lambda p: "", R=wrench(GOLD, GOLD_D, "#ffe0a0", 1.1), Rrot=12, Rsc=1.1, Rat=(88, -52), L=g(cog(24), 0, 0), Lat=(-86, -46), trail=(56, 172, "#ffe9a8"))

# ================================================================== MIRA, heal
def mhood(p):
    s = S("M-60,-52 C-72,-120 -44,-172 2,-174 C50,-172 76,-120 62,-52 C40,-36 -38,-36 -60,-52Z", "#f6f8ff", "#2d3050", 8, shade="#cfd8f0")
    if p.back: return s
    s += S(C((2, -132), (38, -118), (48, -86), (34, -58), (2, -48), (-30, -58), (-44, -86), (-34, -118)), SKIN, BLUE, 9, (-3, -4)) + S("M-38,-84 C-44,-118 -16,-130 2,-130 C24,-130 50,-116 42,-84 C34,-100 22,-108 8,-110 C-8,-100 -28,-100 -38,-84Z", "#ffd55c", "#8a4b12", 6)
    return s + sweet(p)
def sweet(p, y=-82):
    if p.back: return ""
    return face(p, y, slant=5, h=15, sock="#b86a45", sc=.92, mouth=(4, y + 21, 16)) + "".join(F(E(x, y + 20, 7, 4.5), "#ff9a8a", .8) for x in (-22, 30)) + ("" if p.mouth else L(f"M-3,{y + 21} Q4,{y + 27} 11,{y + 21}", "#8a4428", 5))
PLUS = S(P((-8, -24), (8, -24), (8, -8), (24, -8), (24, 8), (8, 8), (8, 24), (-8, 24), (-8, 8), (-24, 8), (-24, -8), (-8, -8)), "#8dff7a", "#1e6b35", 7, (-3, -4))
def healhand(p): return g(glow(0, 0, 40, "#b8ffa0") + g(PLUS, 0, 0, .8 + .08 * math.sin(p.t * 6.28), -8), -14, -48 - 4 * math.sin(p.t * 6.28)) if not p.back else ""
def sunstaff(sc=1, core=None): return lambda p: staff(g(glow(0, 0, 60, "#fff3a8") + (core or sun()) + (burst_c("#fff6c8") if p.smear else ""), 0, 0, sc), n=110, wood=GOLD, st=GOLD_D, straight=True)
hero("heal_f1", size=(1.02, .98), feet="#6b4a8a", atk="cast", body=lambda p: egg("#f6f8ff", F("M20,-140 H70 V0 H0 Q34,-50 20,-140Z", "#cfd8f0") + F(R(-70, -30, 140, 12, 0), BLUE), "#2d3050") + mhood(p) + ("" if p.back else S(P((2, -46), (14, -32), (2, -16), (-10, -32)), GOLD, GOLD_D, 6, (-3, -3))), R=sunstaff(), Rrot=8, Rat=(78, -46), L=healhand, Lat=(-68, -50))
def mitre(p): return S("M-44,-114 C-58,-156 -24,-190 2,-214 C28,-190 62,-156 48,-114Z", "#f6f8ff", "#2d3050", 8, shade="#cfd8f0") + S(P((-6, -196), (10, -196), (10, -172), (28, -172), (28, -156), (10, -156), (10, -128), (-6, -128), (-6, -156), (-24, -156), (-24, -172), (-6, -172)), GOLD, GOLD_D, 5) + S(R(-50, -128, 104, 18, 7), GOLD, GOLD_D, 7, (0, -5))
hero("heal_f2", size=(1.02, 1), feet="#6b4a8a", atk="cast", body=lambda p: egg(SKIN, cloth(-56, "#f6f8ff", GOLD, BLUE)) + fringe("#ffd55c", "#8a4b12") + sweet(p, -80), backview=bk(SKIN, cloth(-56, "#f6f8ff", GOLD, BLUE), "#ffd55c"), hat=mitre, hatAt=(0, -114), behind=cape(BLUE), cape=cape(BLUE), R=sunstaff(1, L(E(0, 0, 32), GOLD_D, 15) + L(E(0, 0, 32), GOLD, 7) + orb("#8fe9ff", "#10527c", 18)), Rrot=8, Rat=(78, -46), L=healhand, Lat=(-68, -50))
def sunhalo(p): return g(S(star(16, 88, 66), GOLD, GOLD_D, 8, (-6, -7)) + S(E(0, 0, 58), "#ffe173", GOLD_D, 6, (-5, -6)), 0, -112)
hero("heal_f3", size=(1.04, 1.02), feet="#8a4b2a", atk="cast", body=lambda p: egg(SKIN, cloth(-56, "#fff6e6", GOLD, GOLD) + S(star(8, 15, 8, cx=2, cy=-42), "#ffd23f", GOLD_D, 5)) + fringe("#ffb545", "#7c3a0c") + sweet(p, -80), backview=bk(SKIN, cloth(-56, "#fff6e6", GOLD, GOLD), "#ffb545"), hat=crown(w=36, h=30, y=-122), hatAt=(0, -120), behind=sunhalo, cape=lambda p: "", R=sunstaff(1.06, sun(44, 8, "#ff9b3d", "#7c2d0c")), Rrot=8, Rat=(80, -48), L=healhand, Lat=(-70, -52), backhat=lambda p: sunhalo(p))
hero("heal_f4", size=(1.04, 1.02), feet="#c98a1c", atk="cast", body=lambda p: egg(SKIN, cloth(-56, "#fffdf4", GOLD, GOLD) + S(P((2, -50), (14, -36), (2, -20), (-10, -36)), "#6fe0ff", "#1d5a78", 5)) + fringe("#ffdf6a", "#8a5a12") + sweet(p, -80), backview=bk(SKIN, cloth(-56, "#fffdf4", GOLD, GOLD), "#ffdf6a"), hat=lambda p: halo(-176 - 3 * p.wing), hatAt=(0, -140), behind=lambda p: wings(p, sc=1.15), cape=lambda p: wings(p, sc=1.15), R=sunstaff(1.05, L(E(0, 0, 36), GOLD_D, 15) + L(E(0, 0, 36), GOLD, 7) + S(star(4, 30, 11), "#d8f8ff", "#10527c", 6, (-3, -4))), Rrot=8, Rat=(80, -48), L=healhand, Lat=(-70, -52))

# ================================================================== JINX, luck
def purplehair(): return S(C((-57, -54), (-66, -90), (-54, -124), (0, -146), (56, -124), (68, -90), (58, -54), (50, -78), (42, -98), (26, -88), (12, -100), (-8, -90), (-26, -100), (-44, -80), t=.7), "#8b52d6", "#2a1048", 7)
def smirk(p): return "" if p.back or p.mouth else L("M-6,-60 Q10,-54 24,-66", "#7c3020", 6)
def bowtie(col=RED): return S(P((-14, -58), (3, -49), (20, -58), (20, -40), (3, -47), (-14, -40)), col, None, 6, (0, -3)) + F(E(3, -26, 4.5), GOLD)
def vest(col): return cloth(-56, "#fff6e6") + F(P((-70, -60), (-14, -60), (2, -26), (20, -60), (70, -60), (70, 10), (-70, 10)), col) + F("M34,-60 H70 V0 H10 Q38,-24 34,-60Z", dark(col, .78))
def rogue(cl, tie=RED): return lambda p: egg(SKIN, cl) + ("" if p.back else bowtie(tie)) + purplehair() + face(p, -78, 0, slant=11, mouth=(6, -58, 22)) + smirk(p)
def flip(p):
    k = math.sin(p.t * 2 * math.pi); return g(coin(), -20, -58 - 10 * k, 1, 0, sy=max(.25, abs(math.cos(p.t * 2 * math.pi)))) if p.clip in ("idle", "walk") and not p.back else ""
def newsboy(p):
    clv = "".join(S(E(x, y, 9), "#9dff6a", "#1e6b35", 5, (-2, -2)) for x, y in ((-8, 0), (8, 0), (0, -10)))
    s = S("M-64,-108 C-70,-158 -30,-180 6,-176 C46,-172 66,-146 62,-108 C24,-122 -30,-122 -64,-108Z", "#35ad55", "#0f4028", 8, inner=L("M4,-176 Q-24,-148 -26,-112 M4,-176 Q30,-150 30,-112", "#23833f", 6))
    return s + S("M-20,-124 C10,-134 62,-132 90,-114 C70,-102 10,-102 -20,-108Z", "#23833f", "#0f4028", 8, (0, -6)) + S(E(4, -178, 9, 6), GOLD, GOLD_D, 5) + ("" if p.back else g(clv, -34, -136))
def cards(n=3, **k): return lambda p: fan(n if p.clip != "attack" or p.t < .3 else max(1, n - 1), 36 if n < 4 else 27, **k)
hero("luck_f1", size=(.97, 1), feet="#5b3524", atk="throw", body=rogue(vest("#2f9a4a")), backview=bk(SKIN, vest("#2f9a4a"), "#8b52d6"), hat=newsboy, R=cards(), Rrot=16, Rat=(80, -40), L=flip, Lat=(-62, -50))
hero("luck_f2", size=(1, 1.02), feet="#2c2340", atk="throw", body=rogue(vest("#474b70")), backview=bk(SKIN, vest("#474b70"), "#8b52d6"), hat=tophat("#3a3d60", "#12131f", RED, 62, 40, g(card(HEART), 34, -118, .62, 14)), hatAt=(0, -108), R=cards(4), Rrot=16, Rat=(82, -42), L=flip, Lat=(-62, -50))
hero("luck_f3", size=(1.03, 1.03), feet="#1d3568", atk="throw", body=rogue(vest("#7a3fc4"), GOLD), backview=bk(SKIN, vest("#7a3fc4"), "#8b52d6"), hat=tophat("#3f6fe0", "#14204f", "#35ad55", 74, 42, g(card(SPADE), -22, -122, .62, -12) + g(die(), 24, -146, .62)), hatAt=(0, -108), R=cards(5), Rrot=16, Rat=(84, -42), L=flip, Lat=(-64, -52), behind=cape("#5c2a9c", "#2a0f50", 56), cape=cape("#5c2a9c", "#2a0f50", 56))
def jester(p):
    a = lambda c, st: S("M0,0 C-10,-50 -50,-70 -86,-40 C-70,-44 -56,-34 -54,-14 C-40,-26 -30,-10 -34,14Z", c, st, 8, (-5, -7))
    return g(a("#8b52d6", "#2a1048"), -16, -128) + g(a("#35ad55", "#0f4028"), 16, -128, 1, 0, True) + S("M-34,-116 C-30,-150 -16,-190 0,-196 C16,-190 30,-150 34,-116Z", "#ffc93e", GOLD_D, 8) + "".join(S(E(x, y, 12), GOLD_L, GOLD_D, 6, (-3, -4)) for x, y in ((-102, -164), (102, -164), (0, -204))) + S(R(-56, -128, 112, 18, 8), GOLD, GOLD_D, 7, (0, -5))
hero("luck_f4", size=(1.05, 1.04), feet="#8f1c30", atk="throw", body=lambda p: rogue(cloth(-56, "#e8343c", GOLD) + F(R(2, -56, 80, 70, 0), "#7a3fc4") + "".join(S(P((x, -56), (x + 26, -56), (x + 13, -34)), GOLD, GOLD_D, 5) for x in (-46, -20, 6, 32)), GOLD)(p), backview=bk(SKIN, cloth(-56, "#e8343c", GOLD) + F(R(2, -56, 80, 70, 0), "#7a3fc4"), "#8b52d6"), hat=jester, hatAt=(0, -116), R=cards(5, face="#fff3b8", st=GOLD_D), Rrot=16, Rat=(84, -44), L=lambda p: g(die(), -16, -44 - 8 * math.sin(p.t * 6.28), 1, 360 * p.t if p.clip == "walk" else 14 * math.sin(p.t * 6.28)) if not p.back else "", Lat=(-66, -52))
