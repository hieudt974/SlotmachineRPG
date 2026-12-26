"""Big busts of all heroes in all forms for the evolution cut-ins (cutin_acts.py moves them, build_cutins.py writes the files).
A form is a dict of layers with one origin (the middle of the bust, about 110 units to each side): body, face, hat, beard, what the hands hold ...
Everybody looks to the right. Nobody shows a hand: what is held stands below the lower edge of the band. y = 128 is about where the band cuts.
python cutin_art.py OUT.png [hero]        contact sheet of the finished forms
"""
import re, sys
from kit import *
from build_portraits import Egg, eye, O
from rig import Pose
import weapons as W, heroes as HE, crest, nyx
P0 = Pose(); HR, HS = "#8a4b2a", "#4a2415"
LIP, MOUTH, TONGUE, TEETH = "#5a2413", "#7c2f36", "#ff7d86", "#fffdf2"


class Dome(Egg):
    """the same solid, but round on top like a pot"""
    @staticmethod
    def rad(t): return math.sqrt(max(0, 1 - (1 - 2 * max(0, min(1, t)) ** .92) ** 2)) ** .72
def egg(cx=0, cy=40, w=84, h=210, yaw=15, pitch=2, roll=-4): return Egg(cx, cy, w, h, yaw, pitch, roll)
def thin(s, k=.74): return re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{float(m[1]) * k:.1f}"', s)
def fit(e, s, dx=0, dy=0, rot=0, sc=1, k=.74):
    """something drawn for the small front view (heroes.py), put on the big egg"""
    return f'<g transform="translate({e.cx + dx:.1f} {e.cy + dy:.1f}) rotate({math.degrees(e.rol) + rot:.1f}) scale({e.W / 55 * sc:.3f} {e.H / 128 * sc:.3f}) translate(0 76)">{thin(s, k)}</g>'
def bod(e, skin=SKIN, inner="", st=INK, off=(-9, -10)): return S(e.body(), skin, st, 9, off, inner=inner)
def cl(e, y, col, trim=None, belt=None):
    s = F(e.band(y, 40), col) + F(e.w(f"M24,{y} H54 V-10 H8 Q28,-30 24,{y}Z"), dark(col, .8))
    if trim: s += F(e.band(y, y + 8), trim)
    if belt: s += F(e.band(-36, -26), belt)
    return s
def gem(e, y=-34, col=GOLD, st=GOLD_D, r=13): return S(P(*[e.q(x, yy, 1.02) for x, yy in ((3, y - r), (3 + r * .9, y), (3, y + r), (3 - r * .9, y))]), col, st, 6, (-3, -4))


# ------------------------------------------------------------------ expressions
def eyes(e, k="calm", sock="#8a4428", col="#fffdf2", gl=None, y=-83, ring=10, dx=4):
    ln = lambda d: L(e.ln(d), sock or col, 8)
    shut, joy = f"M{{0}},{y + 1} Q{{1}},{y + 11} {{2}},{y}", f"M{{0}},{y + 5} Q{{1}},{y - 14} {{2}},{y + 5}"
    both = lambda q: ln(q.format(-40 + dx, -22 + dx, -4)) + ln(q.format(12, 22 + dx, 40 + dx))
    if k == "shut": return both(shut)
    if k == "joy": return both(joy)
    ka = dict(sock=sock, col=col, glow_=gl, ring=ring, dx=dx); q = dict(calm=(11, 17, 15, 16), mad=(18, 13, 21, 14), wow=(-4, 23, -4, 22), half=(4, 8, 4, 8), wide=(9, 20, 13, 19))[("calm" if k == "wink" else k)]
    a = eye(e, -1, y, sl=q[0], h=q[1], w=41, **ka); return a + (ln(joy.format(12, 22 + dx, 40 + dx)) if k == "wink" else eye(e, 1, y - 1, sl=q[2], h=q[3], w=40, **ka))
def brow(e, col, k="mad", w=11): a, b = dict(mad=("M-46,-101 L-6,-92", "M12,-93 L46,-106"), up=("M-44,-108 Q-26,-120 -8,-112", "M14,-113 Q30,-123 44,-110"), sad=("M-44,-100 L-10,-110", "M14,-111 L44,-103"))[k]; return L(e.ln(a), col, w) + L(e.ln(b), col, w)
def mouth(e, k="smirk", y=-57):
    d = y + 57; q = lambda s: re.sub(r",(-\d+)", lambda m: f",{int(m[1]) + d}", s)
    if k == "smirk": return L(e.ln(q("M-10,-60 C4,-52 26,-53 40,-66")), "#8a4428", 8) + L(e.ln(q("M37,-70 Q44,-68 43,-61")), "#8a4428", 6)
    if k == "smile": return L(e.ln(q("M-10,-59 Q12,-48 32,-60")), "#8a4428", 8)
    if k == "flat": return L(e.ln(q("M-4,-58 Q4,-63 12,-58 Q20,-53 28,-59")), "#7c3020", 7)
    if k == "o": return S(e.w(O(13, y + 1, 10, 9)), MOUTH, LIP, 7, (0, 0))
    if k == "laugh": return S(e.w(q("M-22,-66 C-4,-60 24,-60 42,-72 C44,-48 26,-34 10,-34 C-8,-35 -21,-48 -22,-66Z")), MOUTH, LIP, 7, (0, 0), inner=F(e.w(q("M-28,-76 H52 V-58 C30,-52 -8,-52 -28,-57Z")), TEETH) + F(e.w(O(12, y + 21, 15, 8)), TONGUE))
    if k == "roar": return S(e.w(q("M-14,-68 C0,-72 24,-72 36,-70 C44,-50 30,-32 11,-32 C-8,-32 -22,-50 -14,-68Z")), MOUTH, LIP, 7, (0, 0), inner=F(e.w(q("M-24,-80 H50 V-62 H-24Z")), TEETH) + F(e.w(O(11, y + 23, 14, 8)), TONGUE))
    if k == "grin": gd = e.w(q("M-28,-70 C-10,-60 18,-60 42,-78 C46,-58 28,-42 6,-41 C-14,-41 -26,-54 -28,-70Z")); return S(gd, "#fffbe8", LIP, 7, (0, 0), inner=F(e.w(q("M8,-90 H20 V-30 H8Z")), GOLD) + "".join(L(e.ln(q(f"M{x},-90 V-30")), "#c79a78", 4) for x in (-16, -4, 8, 20, 31)) + L(e.ln(q("M-34,-54 C-12,-49 20,-49 48,-63")), "#c79a78", 4))
def held(s, x=122, y=128, sc=1.45, rot=13, flip=False): return g(s, x, y, sc, rot, flip)
def back_cape(col, st, d2): return S(C((-40, -10), (-112, 6), (-190, 44), (-236, 34), (-214, 78), (-232, 120), (-190, 170), (60, 170), (110, 120), (70, 10), t=.6), col, st, 9, inner=L("M-70,30 Q-140,60 -196,66 M-70,60 Q-140,100 -190,120", d2, 8))
def bigwings(col="#f6f8ff", st="#4a5a86", sh="#c9d6f2"):
    w = "M0,20 C30,-60 100,-120 196,-128 C186,-104 196,-92 176,-78 C188,-62 170,-46 156,-46 C162,-28 142,-14 124,-18 C120,2 96,14 78,6 C62,34 20,44 0,34Z"; one = S(w, col, st, 9, (-6, -12), sh, inner=L("M44,-14 Q100,-40 168,-66 M40,6 Q90,-12 146,-34 M36,22 Q70,12 112,-6", sh, 9)); return g(one, -44, 30, 1.12, 0, True), g(one, 50, 30, 1.12)
def mane(e, col, st, locks="l"):
    """hair as one piece: the top, the fringe and the locks beside the face (l, r) share one outline"""
    ds = [e.cap(lambda u: -108, 1.03), e.w("M-54,-94 C-46,-88 -36,-91 -29,-101 C-18,-89 -2,-91 6,-102 C18,-91 34,-95 42,-104 L56,-98 V-126 H-54 V-94Z", 1.03)]; li = ""
    if "l" in locks: ds.append(C(e.q(-53, -112, 1.04), e.q(-40, -104, 1.03), e.q(-47, -82, 1.02), e.q(-51, -62, 1.02), (-72, 78), (-92, 92), (-102, 56), (-98, 6), t=.7)); li += "M-84,-2 Q-90,34 -86,66 "
    if "r" in locks: ds.append(C(e.q(42, -108, 1.03), e.q(54, -112, 1.04), (92, 0), (102, 48), (94, 90), (80, 76), (78, 34), e.q(53, -88, 1.02), t=.7)); li += "M88,16 Q93,44 90,68 "
    return union(ds, col, st, 7, (-6, -8), inner=L(li + f"M{P(*[e.q(-24, -128, 1.03), e.q(-30, -112, 1.03)])[1:-1]} M{P(*[e.q(20, -130, 1.03), e.q(26, -114, 1.03)])[1:-1]}", dark(col, .84), 6))
def fringe(e, col, st, y=0): return S(e.cap(lambda u: -112, 1.02), col, st, 8, (-7, -9)) + S(e.w(f"M-54,{-90 + y} C-44,{-86 + y} -34,{-90 + y} -28,{-99 + y} C-18,{-88 + y} -2,{-90 + y} 6,{-100 + y} C18,{-90 + y} 34,{-94 + y} 42,{-103 + y} L56,{-96 + y} V-128 H-54Z", 1.03), col, st, 8, (-5, -7))
def tuft(col, st, y=-92, sc=1, cup=(GOLD, GOLD_D)):
    """the plume of the helmet (crest.py): grows out of a holder on the crest and falls back. (plume, holder)"""
    return g(crest.plume(col, st, sw=9 / sc), 2, y, sc), g(crest.holder(*cup, 8 / sc), 2, y, sc)
def lock(col, st, d2=None): return S(C((-94, -10), (-58, -18), (-58, 26), (-68, 58), (-88, 64), (-104, 32)), col, st, 8, (-6, -7), inner=L("M-79,2 Q-78,30 -88,48", d2 or dark(col, .8), 7))


# ------------------------------------------------------------------ ROWAN
def rowan_hair():
    """his hair without the helmet, traced from the user's concept Concept/Rowan_v02/rowan_cutin_f1.webp in its pixels (3.39 are one unit): a bun behind, one lock beside the face, tuft and fringe in one piece"""
    c, st, d1, li, hi = "#9c4a28", "#43190e", "#702c17", "#cf7044", "#e6966a"
    top = ("M315,652 C332,646 346,640 355,626 C360,564 386,506 430,459 C452,438 476,424 506,414 C498,390 482,362 469,340 C500,328 548,340 578,368 C590,330 588,290 587,256 C640,275 688,325 706,380 C715,362 730,348 748,343 C760,372 758,412 750,438"
           " C810,460 850,508 870,555 C890,600 896,640 890,672 C865,632 815,612 776,586 C765,625 735,667 668,662 V596 C640,628 600,640 560,648 C520,690 480,712 420,712 C370,710 335,690 315,652Z")
    bun, side = E(335, 622, 97, 127), "M350,690 C335,745 350,802 382,838 C385,800 400,750 428,706Z"
    s = S(bun, c, st, 24, (0, 0), inner=F("M274,628 C285,600 315,583 360,580 H450 V770 H220 V628Z", d1) + F("M246,628 C246,545 300,490 380,512 C310,510 275,570 274,628Z", li)) + S(side, c, st, 22, (0, 0), inner=F("M330,680 H440 V738 H330Z", d1))
    dk = ("M322,656 C380,690 460,660 500,640 C560,605 575,590 594,563 C590,580 585,595 577,606 C620,590 655,555 677,522 V600 L600,670 L440,735 L330,710Z", "M756,500 C768,570 745,612 677,647 L660,690 L800,650Z", "M776,542 C810,565 850,590 880,610 L910,690 L770,600Z", "M535,437 C600,441 660,441 712,434 L745,452 C680,438 600,438 520,456Z")
    lt = ("M475,342 C530,343 570,370 586,395 C598,350 600,300 592,258 C650,300 690,360 701,406 C680,360 640,310 608,292 C610,350 600,385 585,416 C565,385 520,355 475,342Z", "M746,350 L745,377 C725,385 712,395 701,406 C715,385 730,370 746,350Z", "M505,436 C440,452 390,520 364,616 C385,560 430,500 487,468Z")
    ct = ("M451,568 C425,605 395,625 350,630 L330,652 C370,642 435,620 451,568Z", "M755,500 C758,535 765,560 764,592 L784,592 C780,550 772,520 755,500Z", "M487,473 C503,460 520,455 545,448 C528,440 518,430 508,416 L498,446Z")
    s += S(top, c, st, 24, (0, 0), inner="".join(F(q, d1) for q in dk) + "".join(F(q, li) for q in lt) + F("M578,488 C545,485 485,530 484,560 C486,575 515,560 540,530 C555,512 570,500 578,488Z", hi) + "".join(F(q, st) for q in ct))
    return f'<g transform="scale({1 / 3.39:.5f}) translate(-620.6 -621.8)">{s}</g>'
def knight(n):
    e = egg(0, 40, 86, 218, 18); d = Dome(0, 38, 90, 206, 18, 2, -4); k = 1.06; o = {}
    cloth_, belt = {1: (BLUE, GOLD), 2: (BLUE, GOLD), 3: ("#e2343a", GOLD), 4: ("#f6f8ff", GOLD)}[n]
    em = gem(e) if n < 3 else S(P(*[e.q(x, y, 1.02) for x, y in ((-3, -48), (9, -48), (9, -38), (18, -38), (18, -29), (9, -29), (9, -18), (-3, -18), (-3, -29), (-12, -29), (-12, -38), (-3, -38))]), GOLD_L, GOLD_D, 5, (-2, -3)) if n == 3 else S(star(4, 24, 9, cx=e.q(3, -33)[0], cy=e.q(3, -33)[1]), "#6fe0ff", "#1d5a78", 6, (-3, -3))
    if n == 4: o["wingL"], o["wingR"] = bigwings()
    elif n > 1: o["cape"] = back_cape(*(("#2f5fc0", BLUE_D, "#244b9a") if n == 2 else ("#c5202f", RED_D, "#961726")))
    o["body"] = bod(e, SKIN, F(e.band(-52, 40), cloth_) + F(e.band(-52, -44), belt)) + em
    if n <= 2:
        o["hair"] = rowan_hair(); o["calm"], o["wow"] = (eyes(e, k_, "#6b2a16", ring=14) for k_ in ("calm", "wow"))      # the eyes lie over the hair; no mouth (the user's wish)
    if n == 1: return o
    col, st, sh, cross, cst, pl, pst, ec, gl = {2: (STEEL, STEEL_D, STEEL_S, GOLD, GOLD_D, "#3f7fe0", BLUE_D, "#d5f6ff", "#2f8fc4"), 3: ("#ffc93e", GOLD_D, "#e2952a", STEEL, STEEL_D, "#e52d39", RED_D, "#fff8cf", "#d98a1c"), 4: ("#ffd65a", GOLD_D, "#eba32e", "#f6f8ff", STEEL_D, "#55d6ff", "#10527c", "#e4fdff", "#3fb8e8")}[n]
    plume, cup = tuft(pl, pst, -85, 1.3 if n == 2 else 1.42, (cross, cst))
    h = S(d.cap(lambda u: -56 + 5 * (1 - u * u), k), col, st, 10, (-11, -10), sh if n > 2 else None, inner=F(d.w("M-40,-108 C-42,-124 -36,-131 -25,-134 C-30,-124 -31,-116 -30,-107Z", k), "#ffffff", .85))
    h += S(d.band(lambda u: -64 + 5 * (1 - u * u), lambda u: -52 + 5 * (1 - u * u), 1.1), sh, st, 8, (0, -6)) + "".join(F(E(*d.q(x, y, k), 4.6), "#1f2438") for x, y in ((-36, -69), (-26, -68), (-16, -67), (24, -67), (33, -68), (41, -69)))
    if n == 3: h += S(d.band(-121, -111, 1.09), "#e8343c", RED_D, 7, (0, -5))
    if n == 4: h += S(d.band(-121, -111, 1.09), "#55d6ff", "#10527c", 7, (0, -5))
    slit = d.w(P((-49, -108), (-4, -97), (8, -97), (50, -109), (50, -81), (8, -75), (-4, -75), (-49, -81)), 1.07)
    o["hat"] = plume + h + S(slit, "#1f2438", st, 8, (0, 0))
    o["lit"] = clip(slit, "".join(eye(d, sd, -91, sl=11, h=9, w=w, gap=9, sock=None, col=ec, glow_=gl, k=1.07) for sd, w in ((-1, 40), (1, 38))))
    o["ridge"] = cup + S(d.w("M-8,-139 H8 V-58 H-8Z", 1.1), cross, cst, 7, (-5, 0))
    o["wR"] = held({2: W.sword(118, 13), 3: W.sword(124, 14, guard="#e8343c", gst=RED_D), 4: W.sword(130, 14, "#fff6c8", "#ffd23f", GOLD_D, "#55d6ff", "#10527c", glowc="#ffe173")}[n], 124)
    o["wL"] = g({2: W.kite(), 3: W.kite(BLUE, BLUE_D, GOLD, GOLD_D, GOLD_L), 4: W.kite("#55b8ff", "#10527c", GOLD, GOLD_D, "#ffffff")}[n], -112, 104, 1.34 + .06 * (n - 2), -10)
    return o


# ------------------------------------------------------------------ BRUNN
def axe(n):
    e = egg(0, 44, 92, 204, 12, 3, -3); bc, bs = ("#ff8a2b", "#7c2d0c") if n < 4 else ("#5a5f8c", "#15172b"); o = {}
    if n > 2: o["cape"] = back_cape(*(("#7a4a30", "#2e1810", "#5c3622") if n == 3 else ("#8a1f30", RED_D, "#6a1524")))
    o["body"] = bod(e, SKIN, cl(e, -50, {1: "#d8433f", 2: "#8794b8", 3: "#8a5a38", 4: "#c7302f"}[n], GOLD if n > 2 else None))
    ka = dict(sock=None, col="#fff1b8", gl="#ffb02e") if n == 4 else {}
    o["face"] = eyes(e, "wide", y=-90, **ka); o["wow"] = eyes(e, "wow", y=-90, **ka); o["joy"] = eyes(e, "joy", y=-90, **({**ka, "gl": None} if ka else {}))
    # sideburns come out from under the hat and lie on the cheeks; the beard starts below the eyes
    beard = S(C(e.q(-54, -100, 1.08), e.q(-44, -100, 1.02), e.q(-45, -78, 1.02), e.q(-36, -66, 1.02), e.q(-16, -58, 1.02), e.q(4, -56, 1.02), e.q(26, -59, 1.02), e.q(43, -68, 1.02), e.q(50, -80, 1.02), e.q(51, -100, 1.02), e.q(56, -100, 1.08), (98, 40), (98, 88), (72, 138), (30, 150), (6, 172), (-22, 152), (-64, 146), (-96, 100), (-104, 44), t=.7), bc, bs, 10, (-10, -11), inner=L("M-78,66 Q-74,92 -60,108 M70,62 Q68,88 56,104 M-36,104 Q-32,120 -22,128 M34,102 Q32,118 24,128", dark(bc, .84), 8))
    if n == 4: beard += "".join(S(R(x, 118, 22, 13, 5), GOLD, GOLD_D, 6, (-3, -3)) for x in (-52, 30))
    o["beard"] = beard
    m = lambda d, t: S(e.w(d, 1.06), MOUTH, bs, 7, (0, 0), inner=(F(e.w("M-34,-68 H42 V-52 H-34Z", 1.06), TEETH) if t else "") + F(e.w(O(4, -30, 14, 8), 1.06), TONGUE))
    o["mouthO"] = m("M-8,-50 C-2,-56 12,-56 18,-50 C22,-40 14,-32 5,-32 C-5,-32 -12,-40 -8,-50Z", False); o["mouthL"] = m("M-30,-58 C-12,-54 20,-54 38,-60 C36,-38 20,-27 4,-27 C-14,-27 -30,-40 -30,-58Z", True)
    o["stache"] = S(e.w("M4,-66 C16,-76 36,-73 54,-50 C38,-45 18,-47 4,-56 C-12,-47 -34,-45 -50,-50 C-34,-73 -10,-76 4,-66Z", 1.1), lite(bc, .3), bs, 8, (-4, -7)) + S(E(*e.q(3, -70, 1.14), 16, 12), "#f0a071", "#8a4428", 7, (-3, -4))
    if n == 1: o["hat"] = fit(e, HE.beanie(P0), 4, -12)
    elif n == 2:
        q = HE.vhorns(); a, b = q.split("</g><g ", 1); o["hornR"] = fit(e, a + "</g>", 4, -8); o["hornL"] = fit(e, "<g " + b, 4, -8)      # they sit in rings on the helmet, not on the head
        o["hat"] = fit(e, HE.vhelm(P0, False), 4, -8)
    elif n == 3: o["hat"] = fit(e, HE.bear(P0), 4, -12)
    else:
        a = L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", GOLD_D, 17) + L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", GOLD, 9)
        o["hornL"] = fit(e, g(a, -26, -166, 1.15, 0, True), k=1); o["hornR"] = fit(e, g(a, 34, -166, 1.15), k=1); o["hat"] = fit(e, HE.jarl(P0).replace(HE.antlers(sc=1.15, y=-158), ""), 4, -10)
    o["wR"] = held({1: W.axe(n=112), 2: W.axe(n=118, double=True), 3: W.axe("#dfe8f4", "#9fb3cd", double=True, n=124), 4: W.axe("#ffb545", "#ff7a2b", "#7a1a0c", double=True, n=126, collar="#ffe173", fire=True)}[n], 134 if n == 1 else 122, 136, 1.42, 7 if n == 1 else 12)
    return o


# ------------------------------------------------------------------ NYX: drawn in nyx.py after the user's concept Concept/Nyx_v02
def blade(n): return nyx.bust(n)


# ------------------------------------------------------------------ FERN
def bow(n):
    sk = "#c9f5dc" if n == 4 else SKIN; sock = "#3f9a80" if n == 4 else "#8a4428"; hc, hs = {1: ("#f0692b", "#6e2408"), 2: ("#f0692b", "#6e2408"), 3: ("#ffcf45", "#7c4a0c"), 4: ("#7fe8c0", "#145048")}[n]
    e = egg(0, 40, 82, 208, 15, 1, -3); o = {}
    if n == 2: o["cape"] = back_cape("#25703c", "#0f3322", "#1c5a30")
    if n == 3: o["cape"] = S(C((-40, -50), (-100, -20), (-124, 50), (-118, 130), (-70, 170), (70, 170), (112, 120), (112, 30), (70, -40)), "#e29f2c", hs, 9, inner=L("M-100,30 Q-108,80 -98,130 M100,40 Q104,90 94,130", "#c4801c", 8))      # the hair behind the head is in its shade
    if n == 4:
        lf = S("M0,10 C30,-60 110,-96 190,-78 C178,-20 100,34 0,24Z", "#8fe07a", "#1e5c3a", 9, (-5, -11), inner=L("M10,10 Q86,-26 168,-68", "#5cb85a", 8)); lo = S("M0,0 C40,-20 100,-14 136,26 C92,58 32,50 0,20Z", "#5cc8a0", "#124a44", 9, (-5, -8)); w = lf + g(lo, 0, 26); o["wingL"], o["wingR"] = g(w, -50, 20, 1, 0, True), g(w, 54, 20)
    o["body"] = bod(e, sk, cl(e, -52, {1: GREEN, 2: "#2f8a4a", 3: "#9ad64a", 4: "#3fae8a"}[n], {3: GOLD, 4: "#ff9cc0"}.get(n), GOLD if n > 1 else "#8a4b2a"))
    fr = "".join(F(E(*e.q(x, y), 3.6), "#c9764a") for x, y in ((-34, -64), (-25, -60), (-38, -57), (40, -66), (34, -61))) if n < 3 else ""
    f = lambda k, b="mad": eyes(e, k, sock=sock, gl="#c9ffd2" if n == 4 else None) + fr + brow(e, hs, b, 8)      # no mouth in any form, picked by the user
    o["face"] = f("mad" if n == 2 else "calm"); o["wow"] = f("wow", "up"); o["aim"] = f("half")
    o["hair"] = mane(e, hc, hs, {1: "l", 2: "", 3: "lr", 4: ""}[n])      # nothing sticks out of the hood of form 2
    if n >= 3:
        er = lambda fl: S(P((0, -16), (72, -34), (0, 20)), sk, INK, 8, (-3, -4)); o["earL"], o["earR"] = g(er(0), -74, 24, 1, 6, True), g(er(1), 76, 16, 1, -4)
    if n == 1: o["hat"] = fit(e, HE.robin(P0), 4, 8, 0, .98)
    if n == 2:
        o["hat"] = fit(e, HE.dhood(P0), 4, 0); o["mask"] = S(e.w("M-54,-70 C-30,-60 30,-60 56,-71 L55,-42 C30,-28 -26,-28 -52,-42Z", 1.05), "#5cc46a", "#0f3322", 8, inner=L(e.ln("M-40,-52 Q0,-42 44,-53", 1.05), "#3f9a50", 6))
    if n == 3: o["hat"] = fit(e, HE.leafcrown(P0), 4, 6, 0, 1.04)
    if n == 4:
        q = HE.antlers("#a3633a", WOOD_D, y=0, x=0, sc=1, tip="#ff9cc0"); a = q[:len(q) // 2]; one = L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", WOOD_D, 16) + L("M0,0 C10,-22 34,-26 40,-62 M22,-24 C40,-22 56,-32 62,-50 M10,-14 C12,-34 8,-44 2,-58", "#a3633a", 8) + "".join(S(cloud(11, 11, 5, cx, cy), "#ff9cc0", "#7a2a50", 4, (-2, -3)) for cx, cy in ((40, -66), (64, -52), (1, -62), (28, -34)))
        o["hornL"], o["hornR"] = fit(e, g(one, -20, -128, 1.02, 0, True), k=1), fit(e, g(one, 28, -128, 1.02), k=1)
    kw = {1: {}, 2: dict(wood="#a3633a"), 3: dict(wood="#ffc93e", st=GOLD_D, grip="#5cb544"), 4: dict(wood="#ff9cc0", st="#7a2a50", grip="#3fae8a", orn="".join(S(cloud(9, 9, 5, 22, y), "#ffd1e2", "#7a2a50", 5, (-2, -2)) for y in (-52, 52)))}[n]
    o["wR"] = g(W.bow(P0, arrow=False, h=104, **kw), 104, 64, 1.3, 6); return o


# ------------------------------------------------------------------ PIP
def mage(n):
    e = egg(-10, 44, 82, 204, 14, 3, -5); o = {}; sk = "#8fd8ff" if n == 4 else SKIN; sock = "#2f7ab0" if n == 4 else "#8a4428"
    bl, bd, br_, d2, rb = {1: ("#3b66d9", "#14204f", "#4c7bf0", "#2c4cad", "#3b66d9"), 2: ("#3b66d9", "#14204f", "#4c7bf0", "#2c4cad", "#3b66d9"), 3: ("#7a3fc4", "#2a0f50", "#9a5fe4", "#5c2a9c", "#7a3fc4"), 4: ("#26357c", "#0b1236", "#3a50b8", "#1b2660", "#26357c")}[n]; bc, bs = ("#7fe4ff", "#134a78") if n == 4 else ("#eef2fb", "#5a6690")
    if n > 1: o["cape"] = S(C((-40, 0), (-104, 20), (-160, 90), (-196, 150), (-120, 170), (90, 170), (120, 120), (60, 10)), d2, bd, 9, inner=L("M-80,60 Q-110,110 -140,150", dark(d2, .8), 8) + ("".join(F(star(4, 8, 3, cx=x, cy=y), "#fff") for x, y in ((-110, 60), (-140, 110), (-90, 110), (84, 70))) if n == 4 else ""))
    o["body"] = bod(e, sk, cl(e, -46, rb, GOLD)) + (S(e.cap(lambda u: -108 - 5 * math.cos(u * 9), 1.03), bc, bs, 8, (-7, -9)) if n > 1 else "")      # white hair under the hat
    if n == 1:
        o["cast"] = L(e.ln("M-44,-80 Q-26,-70 -6,-79 M-42,-90 L-8,-86"), "#8a4428", 8) + L(e.ln("M12,-80 Q28,-72 44,-82 M12,-87 L42,-93"), "#8a4428", 8) + mouth(e, "flat"); o["hair"] = mane(e, HR, HS)
    else:
        gl = "#e4fbff" if n == 4 else None; o["wow"] = eyes(e, "wow", sock=sock, gl=gl); o["face"] = eyes(e, "calm", sock=sock, gl=gl); o["shut"] = eyes(e, "shut", sock=sock)
        lo = {2: 0, 3: 8, 4: 8}[n]; o["beard"] = S(C(e.q(-56, -112, 1.07), e.q(-43, -112, 1.03), e.q(-46, -82, 1.02), e.q(-37, -64, 1.02), e.q(-16, -53, 1.02), e.q(4, -51, 1.02), e.q(26, -55, 1.02), e.q(43, -66, 1.02), e.q(48, -82, 1.02), e.q(46, -112, 1.03), e.q(58, -112, 1.07), (90, 34), (92, 84), (108, 118), (74, 128 + lo), (60, 164), (18, 150), (-22, 174), (-44, 146), (-88, 150), (-90, 112), (-116, 94), (-106, 40), t=.7), bc, bs, 10, (-10, -11), inner=L("M-70,58 Q-68,84 -54,100 M-32,66 Q-32,92 -22,112 M10,70 Q12,96 14,116 M50,60 Q50,84 42,102", dark(bc, .86), 8))
        o["mouthO"] = S(e.w(O(4, -38, 13, 11), 1.08), MOUTH, bs, 7, (0, 0), inner=F(e.w(O(4, -31, 9, 5), 1.08), TONGUE))
        o["mouthL"] = S(e.w("M-24,-47 C-8,-43 18,-43 32,-49 C32,-32 16,-23 4,-23 C-10,-23 -24,-33 -24,-47Z", 1.06), MOUTH, bs, 7, (0, 0), inner=F(e.w("M-30,-60 H38 V-41 H-30Z", 1.06), TEETH) + F(e.w(O(5, -25, 13, 7), 1.06), TONGUE))
        o["stache"] = S(e.w("M4,-62 C18,-74 38,-70 58,-46 C38,-41 16,-43 4,-52 C-10,-43 -34,-41 -52,-46 C-34,-70 -12,-74 4,-62Z", 1.1), lite(bc, .6), bs, 8, (-4, -7), dark(bc, .9)) + S(E(*e.q(3, -65, 1.14), 15, 12), "#f0a071" if n < 4 else "#5ab4e8", "#8a4428" if n < 4 else bs, 7, (-3, -4))
        o["brows"] = S(e.w("M-50,-108 C-38,-119 -18,-113 -5,-98 C-20,-101 -36,-101 -50,-108Z", 1.05), lite(bc, .6), bs, 6, (0, -4), dark(bc, .9)) + S(e.w("M12,-99 C22,-114 40,-121 52,-111 C40,-103 26,-101 12,-99Z", 1.05), lite(bc, .6), bs, 6, (0, -4), dark(bc, .9))
    cone = S(C((-66, -42), (-64, -82), (-86, -112), (-134, -108), (-122, -146), (-58, -172), (4, -156), (42, -104), (58, -48)), bl, bd, 10, (-11, -11), inner=L("M-70,-146 Q-42,-134 -38,-104", d2, 9) + ("".join(F(star(4, 8, 3, cx=x, cy=y), "#fff") for x, y in ((-90, -130), (-40, -150), (22, -98), (-48, -90))) if n == 4 else "")) + S(E(-134, -102, 18), GOLD_L if n == 4 else GOLD, GOLD_D, 8)
    hb = S(C((-72, -30), (-68, -64), (0, -76), (58, -66), (64, -36), (0, -36)), GOLD, GOLD_D, 8, (-5, -6)); br = S(C((-134, -6), (-80, -44), (0, -56), (74, -52), (122, -28), (72, -22), (0, -24), (-72, -8)), br_, bd, 9, (0, -8))
    orn = g(S(star(5, 27, 13), GOLD_L, GOLD_D, 7, (-3, -4)), -8, -98, 1, -8) if n != 3 else g(S("M10,-26 C-24,-22 -26,20 10,26 C-6,12 -6,-12 10,-26Z", GOLD_L, GOLD_D, 7, (-3, -3)), -8, -100, 1.1, -10)
    o["hat"] = g(cone + hb + orn + br, -3, 4, 1.02, -4)      # down on the forehead, tilted like the head
    head = {1: W.claw() + W.orb("#55d6ff", "#10527c", 27), 2: W.claw("#d9893f") + W.orb("#8fe9ff", "#10527c", 31), 3: L(E(0, 0, 36), GOLD_D, 16) + L(E(0, 0, 36), GOLD, 8) + W.orb("#d08aff", "#4a1a7c", 23), 4: L(E(0, 0, 40), GOLD_D, 16) + L(E(0, 0, 40), GOLD, 8) + S(star(4, 33, 12), "#d8f8ff", "#10527c", 6, (-3, -4))}[n]
    head = re.sub(r'<path d="[^"]*" fill="#\w+" opacity="0\.(24|31)"/>', "", head)
    o["wR"] = g(W.staff(glow(0, 0, 46, "#e8f8ff", .22) + head, n=80, **({} if n < 3 else dict(wood=GOLD, st=GOLD_D, straight=True))), 134, 112, 1.2, 9)
    if n == 3: o["wL"] = g(S(P((-46, -30), (0, -18), (46, -30), (46, 30), (0, 42), (-46, 30)), CREAM, CREAM_D, 9, (0, -5), inner=L("M0,-18 V40 M-34,-10 L-12,-4 M-34,8 L-12,14 M34,-10 L12,-4 M34,8 L12,14", "#c98a5a", 5)), -128, 70, 1, -10)
    return o


# ------------------------------------------------------------------ BO
def hook(n):
    e = egg(0, 42, 88, 212, 16, 3, -4); sk = "#7fe8c8" if n == 4 else SKIN2; o = {}
    if n == 1: o["tail"] = S(C((-62, -44), (-88, -86), (-134, -96), (-116, -62), (-142, -32), (-96, -34), (-62, -20)), "#e8343c", RED_D, 9, inner=L("M-72,-42 Q-96,-66 -122,-74 M-74,-34 Q-100,-44 -124,-42", "#a81e2c", 6))
    if n == 3: o["cape"] = back_cape("#24439c", "#101c4a", "#1a3278")
    if n == 4:
        d = "M0,0 C-60,10 -112,-20 -100,-90 C-84,-44 -40,-54 0,-40Z"; t = S(d, "#7fe8c8", "#0f4a48", 9, (-5, -7), inner="".join(F(E(x, y, 7), "#ff9cc0") for x, y in ((-30, -16), (-60, -26), (-82, -48)))); o["tentL"], o["tentR"] = g(t, -60, 104, 1.15, 6) + g(t, -56, 50, .95, 26), g(t, 64, 104, 1.15, -6, True) + g(t, 60, 50, .95, -26, True)
    st_ = F(e.band(-50, 40), "#fff6e6") + "".join(F(e.band(y, y + 8), "#3b66d9") for y in (-46, -31, -16))
    o["body"] = bod(e, sk, {1: st_, 2: cl(e, -52, "#ffc93e", None, "#8a4b2a"), 3: cl(e, -52, "#2f56c4", GOLD) + F(e.w("M-14,-52 H22 L4,-20Z"), "#fff6e6"), 4: cl(e, -40, "#7a3fc4", GOLD)}[n])
    sock = "#1f8a80" if n == 4 else "#8a4428"; gl = "#d8fff0" if n == 4 else None; y = -88
    f = lambda k: eyes(e, k, sock=sock, gl=gl, y=y); o["wow"] = f("wow") + (brow(e, "#3a2018", "up", 12) + mouth(e, "o") if n == 1 else ""); o["face"] = f("calm") + (brow(e, "#3a2018", "mad", 12) + mouth(e, "grin") if n == 1 else ""); o["joy"] = f("joy")
    if n in (2, 3):
        bc, bs = "#4a7be0", "#16275c"; o["beard"] = S(C((-90, 10), (-68, 50), (-20, 62), (40, 58), (78, 8), (98, 48), (88, 96), (66, 136), (28, 140), (6, 164), (-20, 142), (-60, 138), (-88, 98), (-102, 48), t=.7), bc, bs, 10, (-10, -11), inner=L("M-72,62 Q-68,88 -54,102 M62,58 Q62,84 50,98 M-30,92 Q-26,108 -16,116", dark(bc, .84), 8))
        m = lambda d, t: S(e.w(d, 1.06), MOUTH, bs, 7, (0, 0), inner=(F(e.w("M-34,-68 H42 V-52 H-34Z", 1.06), TEETH) + F(e.w("M10,-68 H20 V-52 H10Z", 1.06), GOLD) if t else "") + F(e.w(O(4, -30, 14, 8), 1.06), TONGUE)); o["mouthO"] = m("M-8,-50 C-2,-56 12,-56 18,-50 C22,-40 14,-32 5,-32 C-5,-32 -12,-40 -8,-50Z", False); o["mouthL"] = m("M-26,-56 C-10,-52 20,-52 36,-58 C34,-38 18,-28 4,-28 C-12,-28 -26,-40 -26,-56Z", True)
        o["stache"] = S(e.w("M4,-72 C18,-84 38,-80 56,-55 C38,-50 16,-52 4,-61 C-10,-52 -34,-50 -52,-55 C-34,-80 -12,-84 4,-72Z", 1.1), "#7fa4f4", bs, 8, (-4, -7)) + S(E(*e.q(3, -75, 1.14), 16, 12), "#e08a5a", "#8a4428", 7, (-3, -4))
    if n == 4:
        T = lambda x, y, sc, r: g(S("M-12,0 C-20,34 -6,50 6,62 C-4,74 -20,66 -26,56 C-34,72 -8,88 12,78 C30,66 20,48 12,34 C10,20 12,10 12,0Z", "#5cd0b0", "#0f4a48", 8, (-4, -4)), x, y, sc, r); o["beard"] = T(-52, 62, 1.0, 12) + T(58, 58, 1.0, -16) + T(-18, 68, 1.12, 5) + T(24, 68, 1.12, -6)
    if n == 1: o["hat"] = S(e.cap(lambda u: -108 - 3 * u, 1.05), "#e8343c", RED_D, 9, inner="".join(F(e.w(O(x, y, r), 1.05), "#fff3e0") for x, y, r in ((-40, -118, 5), (-14, -120, 6), (14, -118, 6), (38, -122, 5), (-2, -132, 5))) + L(P(*e.arc(lambda u: -110 - 3 * u, 1.05)).replace("Z", ""), "#a81e2c", 9))
    if n == 2: o["hat"] = fit(e, HE.souwester(P0), 4, -12)
    if n == 3: o["hat"] = fit(e, HE.bicorne(P0), 4, 2, 0, 1.0)
    if n == 4:
        c = "M0,0 C-4,-24 -22,-30 -26,-54 M-4,-20 C6,-34 4,-48 8,-66 M-14,-34 C-26,-36 -36,-44 -42,-40"; o["hornL"] = fit(e, g(L(c, "#7c2d0c", 17) + L(c, "#ff8a3c", 9), -22, -126, .98, -12), k=1); o["hornR"] = fit(e, g(L(c, "#7c2d0c", 17) + L(c, "#ff8a3c", 9), 32, -126, .98, 12, True), k=1); o["hat"] = S(e.band(-126, -112, 1.06), GOLD, GOLD_D, 9, (0, -6)) + S(E(*e.q(3, -119, 1.1), 11), "#6fe0ff", "#1d5a78", 6, (-3, -3))
    o["wR"] = held({1: W.harpoon(), 2: W.harpoon(), 3: W.anchor(), 4: W.trident()}[n], 128, 134, 1.3 if n == 3 else 1.34, 10); return o


# ------------------------------------------------------------------ MORROW
def necro(n):
    e = egg(0, 36, 82, 210, 13, 0, -3); c, st, rb, tr = {1: ("#4a4a70", "#12101f", "#3f3f62", "#3ddc8a"), 2: ("#43436a", "#12101f", "#35355a", "#3ddc8a"), 3: ("#7a3fb8", "#1f0a38", "#5a2a94", "#5affa8"), 4: ("#c7303c", "#2a060e", "#8f1c30", GOLD)}[n]; gl, ec = "#3ddc8a", "#d8ffe8"; o = {}
    if n > 2: o["cape"] = back_cape(*(("#4d2394", "#1f0a38", "#3a1868") if n == 3 else ("#7a1428", "#2a060e", "#5c0e1e")))
    o["body"] = S(C((-96, 150), (-84, 84), (-40, 60), (40, 60), (86, 84), (98, 150)), rb, st, 9) + S(C((-88, 66), (-94, 6), (-76, -48), (-40, -80), (-30, -112), (-66, -132), (-108, -126), (-60, -158), (6, -146), (28, -96), (70, -60), (92, 0), (90, 66), (50, 92), (-46, 92), t=.55), c, st, 10, (-10, -11), inner=L("M8,-116 Q26,-96 26,-78 M66,-50 Q82,-10 78,40", dark(c, .78), 8))
    hole = e.w("M4,-122 C34,-122 50,-104 50,-82 C50,-58 30,-46 4,-44 C-24,-46 -46,-58 -46,-82 C-46,-104 -26,-122 4,-122Z", 1.04); o["body"] += S(hole, "#171326", tr, 10, (0, 0))
    ek = dict(sock=None, col=ec, gl=gl, y=-84); lk = dict(sock=ec, y=-84); o["eyes"] = eyes(e, "calm", **ek); o["wow"] = eyes(e, "wow", **ek); o["shut"] = eyes(e, "shut", **lk); o["joy"] = eyes(e, "joy", **lk)
    o["grin"] = S(e.w("M-24,-62 L-12,-57 L-4,-62 L6,-56 L15,-62 L24,-58 L34,-66 C30,-50 18,-46 5,-46 C-8,-46 -20,-50 -24,-62Z"), gl, None, 0, (0, 0))
    o["skull"] = g(S(C((-17, -14), (-10, -26), (8, -27), (17, -14), (13, 2), (8, 6), (8, 14), (-8, 14), (-8, 6), (-14, 2)), BONE, st, 6, (-3, -4)) + F(E(-7, -9, 5, 6), st) + F(E(6, -9, 5, 6), st), 4, 94, 1.3)
    if n in (2, 4):
        hc, hs = (BONE, BONE_D) if n == 2 else ("#4a4a70", "#12101f"); h = S("M0,12 C38,4 58,-24 54,-80 C98,-40 86,30 12,46Z", hc, hs, 9, (-6, -6)); o["hornL"], o["hornR"] = g(h, -70, -24, 1.05 + .1 * (n > 2), 0, True), g(h, 68, -26, 1.05 + .1 * (n > 2))
    if n > 2: o["hat"] = g(HE.crown(*(("#6a6f96", "#15172b", 48, 52, 0, "#3ddc8a", "#474b70") if n == 3 else (GOLD, GOLD_D, 48, 54, 0, "#3ddc8a"))), 8, -58, 1.12, -3)
    ln = lambda s: g(W.lantern().replace(glow(0, 0, 54, "#6dffb0"), glow(0, 0, 60, "#c9ffdd", .22)), -124, 62, s, -6)
    o["wL"] = ln(1.4) if n < 3 else g(HE.flame(), -128, 66, 1.35)
    sk = W.staff(S(C((-20, 0), (-24, -24), (0, -40), (24, -24), (20, 0), (12, 10), (12, 22), (-12, 22), (-12, 10)), BONE, BONE_D, 7) + F(E(-9, -8, 6, 7), "#1c3a30") + F(E(10, -8, 6, 7), "#1c3a30") + F(E(-9, -8, 3.4), "#3ddc8a") + F(E(10, -8, 3.4), "#3ddc8a"), wood=BONE, st=BONE_D, straight=True)
    o["wR"] = held({1: W.shovel(), 2: sk, 3: W.staff(HE.flame(sc=1.25), wood="#474b70", st="#15172b", straight=True), 4: g(W.scythe("#b8ffd8", "#5affa8", "#0f5a3c", "#4a4a70", "#12101f", glowc="#5affa8"), flip=True)}[n], 134, 138, 1.34, 8 if n < 4 else -3); return o


# ------------------------------------------------------------------ OTTO
def tink(n):
    e = egg(0, 44, 86, 204, 15, 4, -3) if n < 4 else egg(0, 4, 72, 170, 14, 2, -3); hc, hs = "#ff8a1f", "#7c2d0c"; o = {}
    if n < 4: o["gear"] = g(S(gear(62), "#d9893f", WOOD_D, 9, (-7, -8)) + S(E(0, 0, 22), "#7a4712", WOOD_D, 7, (0, 0)), -96, 0)
    if n < 3 or n == 4: o["hairB"] = g(S(P((-66, 30), (-104, 6), (-74, -8), (-112, -48), (-66, -44), (-84, -92), (-38, -68), (-26, -122), (4, -78), (34, -118), (44, -72), (86, -98), (80, -52), (116, -52), (92, -18), (112, 4), (84, 28)), hc, hs, 9, (-9, -10), inner=L("M-32,-96 L-20,-56 M34,-94 L30,-60 M-72,-74 L-50,-44 M80,-80 L62,-48 M-92,-36 L-66,-22", "#ffc05a", 7)), -4 if n < 4 else -2, 6 if n < 4 else -26, 1 if n < 4 else .82)
    if n == 2: o["hairB"] = S(P((-60, -20), (-112, -12), (-86, 6), (-118, 34), (-80, 34), (-92, 62), (-56, 46)), hc, hs, 9, (-6, -7)) + S(P((62, -20), (112, -16), (90, 4), (116, 30), (82, 32), (88, 56), (60, 44)), hc, hs, 9, (-6, -7))
    if n == 3: o["hairB"] = S(P((-60, -26), (-108, -22), (-84, 0), (-114, 24), (-78, 26), (-86, 50), (-54, 36)), hc, hs, 9, (-6, -7)) + S(P((62, -26), (108, -26), (88, -4), (112, 20), (80, 24), (84, 46), (60, 36)), hc, hs, 9, (-6, -7))
    ap = S(e.w("M-30,-38 H34 V10 H-30Z"), {1: "#a3633a", 2: "#8a5a38", 3: "#5c2a9c", 4: "#a3633a"}[n], WOOD_D, 7, (-6, -6)) if n < 4 else ""
    o["body"] = bod(e, SKIN, cl(e, -48, {1: "#4aa65a", 2: "#e07a35", 3: "#7a3fc4", 4: "#e8343c"}[n], GOLD if n > 2 else None) + ap)
    my = -57 if n != 3 else -50
    o["face"] = eyes(e, "calm", y=-90) + (mouth(e, "laugh", -60) if n != 3 else ""); o["wow"] = eyes(e, "wow", y=-90) + (mouth(e, "o") if n != 3 else ""); o["joy"] = eyes(e, "joy", y=-90) + (mouth(e, "laugh", -60) if n != 3 else "")
    if n == 1:
        soot = F(e.body(), "#2b2430") + L(e.body(), INK, 9); o["soot"] = soot + eyes(e, "wow", sock="#4a4050", y=-90) + S(e.w(O(13, -54, 9, 7)), "#fff6e0", "#120d18", 6, (0, 0)); o["sootBlink"] = soot + eyes(e, "shut", sock="#fff6e0", y=-90) + S(e.w(O(13, -54, 6, 5)), "#fff6e0", "#120d18", 6, (0, 0))
    gog = lambda y, k=1.05: S(e.band(y - 6, y + 7, k), "#6b4028", "#2e1710", 7, (0, -5)) + "".join(S(e.w(O(x, y, 21, 15), k + .05), "#d9a441", "#5a3410", 8, (-4, -5)) + S(e.w(O(x, y, 13, 9), k + .05), "#6fe0ff", "#1d5a78", 6, (-4, -5)) + F(e.w(O(x - 4, y - 3, 4, 2.6), k + .05), "#fff") for x in (-22, 26))
    if n == 1: o["hat"] = S(e.cap(lambda u: -114, 1.02), hc, hs, 7, (0, 0)) + gog(-118)
    if n == 2: o["hat"] = S(e.cap(lambda u: -107, 1.07), "#ffc93e", GOLD_D, 10) + S(C((0, -34), (50, -46), (112, -34), (142, -8), (104, -6), (50, -18), (4, -16), t=.55), "#eba32e", GOLD_D, 9, (0, -6)) + gog(-124, 1.09)
    if n == 3:
        o["hat"] = fit(e, HE.H["tink_f3"]["hat"](P0), 6, -6, 0, 1.02); o["mouthL"] = mouth(e, "laugh", -46); o["stache"] = S(e.w("M4,-70 C18,-82 40,-78 58,-62 C66,-70 60,-78 54,-76 C70,-84 76,-60 58,-53 C38,-49 16,-52 4,-60 C-10,-52 -34,-49 -52,-53 C-70,-60 -64,-84 -48,-76 C-54,-78 -60,-70 -52,-62 C-34,-78 -12,-82 4,-70Z", 1.09), hc, hs, 8, (-4, -7)) + S(E(*e.q(3, -73, 1.13), 15, 12), "#f0a071", "#8a4428", 7, (-3, -4))
    if n == 4:
        o["hat"] = g(HE.crown(w=46, h=54, y=0), 6, -74, 1.1, -3)
        half = lambda fl: S("M4,34 H92 C124,34 142,54 142,84 V190 H4Z", STEEL_S, STEEL_D, 10, (-10, -9), inner=F(R(0, 34, 150, 20, 0), STEEL_L)) + "".join(F(E(x, y, 6), STEEL_D) for x, y in ((116, 66), (116, 120))) + S(R(120, -14, 34, 78, 12), "#d9893f", WOOD_D, 9, (-6, -6))
        o["shellL"], o["shellR"] = g(half(1), 4, 0, 1, 0, True), g(half(0), 0, 0); o["grille"] = S(R(-62, 62, 128, 84, 16), "#2b3050", GOLD_D, 16, (0, 0)) + L(R(-62, 62, 128, 84, 16), GOLD, 8) + "".join(F(R(-52, y, 108, 9, 3), "#6fe0ff", .9) for y in (76, 95, 114, 133)); o["gear"] = g(S(gear(44), "#d9893f", WOOD_D, 9, (-6, -7)) + S(E(0, 0, 15), "#7a4712", WOOD_D, 6, (0, 0)), 100, -34)
    o["wR"] = held({1: W.wrench(), 2: W.wrench(GOLD, GOLD_D), 3: W.wrench(GOLD, GOLD_D, "#ffe0a0"), 4: W.wrench(GOLD, GOLD_D, "#ffe0a0", 1.05)}[n], 134 if n < 4 else 150, 128, 1.5, 14); return o


# ------------------------------------------------------------------ MIRA
def heal(n):
    e = egg(0, 40, 84, 208, 13, 1, -3); o = {}; hc, hs = {1: ("#ffd55c", "#8a4b12"), 2: ("#ffd55c", "#8a4b12"), 3: ("#ffb545", "#7c3a0c"), 4: ("#ffdf6a", "#8a5a12")}[n]
    if n == 2: o["cape"] = back_cape(BLUE, BLUE_D, "#2f66c0")
    if n == 3: o["halo"] = g(S(star(16, 150, 114), GOLD, GOLD_D, 10, (-8, -9)) + S(E(0, 0, 102), "#ffe173", GOLD_D, 8, (-6, -8)), 0, -4)
    if n == 4: o["wingL"], o["wingR"] = bigwings()
    back = S(C((-70, -40), (-98, 10), (-96, 70), (-70, 110), (70, 110), (98, 66), (96, 4), (66, -44)), hc, hs, 9, inner=L("M-82,20 Q-86,60 -72,90 M82,20 Q86,60 74,88", dark(hc, .85), 7)) if n > 1 else S(C((-76, 80), (-90, 20), (-78, -44), (-40, -84), (8, -96), (54, -80), (86, -36), (94, 24), (82, 84), (40, 130), (-40, 130), t=.55), "#f6f8ff", "#2d3050", 10, (-11, -10), "#cfd8f0")
    o["back"] = back; tr = {1: BLUE, 2: GOLD, 3: GOLD, 4: GOLD}[n]
    if n == 1: hole = e.w("M4,-128 C34,-128 50,-106 50,-82 C50,-58 32,-42 4,-41 C-26,-42 -45,-58 -45,-82 C-45,-106 -26,-128 4,-128Z", 1.04); o["body"] = S(hole, SKIN, BLUE, 12, (-4, -5)) + g(S(P((0, -20), (17, 0), (0, 20), (-17, 0)), GOLD, GOLD_D, 6, (-3, -4)), 8, 108, 1.2)
    else: o["body"] = bod(e, SKIN, cl(e, -50, "#f6f8ff" if n != 3 else "#fff6e6", tr, BLUE if n == 2 else GOLD)) + (gem(e, -33, "#6fe0ff", "#1d5a78") if n == 4 else S(star(8, 22, 12, cx=e.q(3, -33)[0], cy=e.q(3, -33)[1]), "#ffd23f", GOLD_D, 6, (-3, -3)) if n == 3 else "")
    ch = "".join(F(e.w(O(x, -62, 8, 4.5)), "#ff9a8a", .85) for x in (-28, 38)); sk = "#b86a45"
    o["face"] = eyes(e, "calm" if n > 1 else "calm", sock=sk) + ch + mouth(e, "smile"); o["pray"] = eyes(e, "shut", sock=sk) + ch + mouth(e, "smile"); o["wow"] = eyes(e, "wow", sock=sk) + ch + mouth(e, "o"); o["joy"] = eyes(e, "joy", sock=sk) + ch + mouth(e, "laugh", -58); o["wink"] = eyes(e, "wink", sock=sk) + ch + mouth(e, "laugh", -58)
    o["hair"] = (clip(hole, fringe(e, hc, hs)) + L(hole, BLUE, 10)) if n == 1 else lock(hc, hs) + fringe(e, hc, hs)
    if n == 2: o["hat"] = fit(e, HE.mitre(P0), 4, 8, 0, 1.02)
    if n == 3: o["hat"] = fit(e, HE.crown(w=44, h=34, y=-118), 4, 6)
    if n == 4: o["hat"] = L(E(6, -112, 72, 20), GOLD_D, 24) + L(E(6, -112, 72, 20), "#ffe173", 13)
    o["wL"] = g(HE.PLUS, -128, 56, 1.35, -10) + spark(-156, 6, 15) + spark(-88, 2, 10)
    core = {1: W.sun(46), 2: L(E(0, 0, 34), GOLD_D, 16) + L(E(0, 0, 34), GOLD, 8) + S(E(0, 0, 20), "#8fe9ff", "#10527c", 7, (-5, -6)), 3: W.sun(50, 8, "#ff9b3d", "#7c2d0c"), 4: L(E(0, 0, 38), GOLD_D, 16) + L(E(0, 0, 38), GOLD, 8) + S(star(4, 32, 12), "#d8f8ff", "#10527c", 6, (-3, -4))}[n]
    o["wR"] = g(W.staff(glow(0, 0, 60, "#fffbe0", .22) + core, n=84, wood=GOLD, st=GOLD_D, straight=True), 134, 116, 1.22, 9); return o


# ------------------------------------------------------------------ JINX
def luck(n):
    e = egg(0, 40, 82, 208, 16, 1, -3); hc, hs = "#8b52d6", "#2a1048"; o = {}
    if n == 3: o["cape"] = back_cape("#5c2a9c", "#2a0f50", "#451f78")
    o["back"] = S(C((-86, 74), (-104, 30), (-94, -26), (-42, -60), (42, -58), (86, -20), (98, 34), (84, 74), t=.55), hc, hs, 9)
    v = {1: "#2f9a4a", 2: "#474b70", 3: "#7a3fc4", 4: "#e8343c"}[n]
    o["body"] = bod(e, SKIN, F(e.band(-46, 40), "#fff6e6") + F(e.w("M-60,-50 H-16 L2,-10 L20,-50 H60 V20 H-60Z"), v) if n < 4 else F(e.band(-46, 40), "#e8343c") + F(e.w("M4,-46 H60 V20 H4Z"), "#7a3fc4") + "".join(F(e.w(f"M{x},-46 H{x + 24} L{x + 12},-26Z"), GOLD) for x in (-48, -24, 0, 24))) + g(S(P((-26, -17), (0, -4), (26, -17), (26, 15), (0, 4), (-26, 15)), RED if n < 3 else GOLD, None if n < 3 else GOLD_D, 7, (0, -4)), 6, 96, 1.15, -3)
    br = brow(e, hs, "mad", 8); o["face"] = eyes(e, "calm") + mouth(e) + br; o["wow"] = eyes(e, "wow") + mouth(e, "o") + brow(e, hs, "up", 8); o["joy"] = eyes(e, "joy") + mouth(e, "laugh", -58); o["wink"] = eyes(e, "wink") + mouth(e, "laugh", -58)
    o["hair"] = lock(hc, hs, "#6f3cb8") + fringe(e, hc, hs)
    if n == 1: o["hat"] = fit(e, HE.newsboy(P0), 4, 6)
    if n in (2, 3): o["hat"] = fit(e, HE.H[f"luck_f{n}"]["hat"](P0), 6, -4, 0, 1.02)
    if n == 4: o["hat"] = fit(e, HE.jester(P0), 4, 6)
    o["wL"] = g(W.coin(), -124, 60, 1.6, -10) if n < 4 else g(W.die(), -128, 60, 1.35, -8)
    o["wR"] = g(W.fan({1: 3, 2: 4, 3: 5, 4: 5}[n], {1: 30, 2: 26, 3: 24, 4: 24}[n], **(dict(face="#fff3b8", st=GOLD_D) if n == 4 else {})), 116, 128, 1.75, 12); return o


FORMS = dict(knight=knight, axe=axe, blade=blade, bow=bow, mage=mage, hook=hook, necro=necro, tink=tink, heal=heal, luck=luck)
BACK = {("axe", 2), ("axe", 3), ("axe", 4), ("blade", 4), ("necro", 4)}      # the thing in the hand stands behind the hero
HIDE = {"wow", "joy", "shut", "narrow", "eyes!", "calm", "cast", "aim", "pray", "wink", "mouthO", "soot", "sootBlink"}     # not part of the finished look
def finished(h, n):
    a = FORMS[h](n); hide = HIDE - ({"calm"} if h == "knight" and n == 1 else {"cast"} if h == "mage" and n == 1 else set())
    if h == "knight" and n == 2: hide = hide | {"hair"}
    ks = [k for k in a if k not in hide and not (k == "eyes" and h == "blade")]
    if (h, n) in BACK: ks.remove("wR"); ks.insert(ks.index("body"), "wR")
    return "".join(a[k] for k in ks)


# ------------------------------------------------------------------ things that fly through the picture, origin = the point they turn around
def props():
    o = dict(puff=S(cloud(40, 34, 8), "#ffffff", "#8a94b8", 7, (-8, -9), "#d9dff0"), smoke=S(cloud(40, 34, 8), "#5a5468", "#231d2e", 7, (-8, -9), "#423c50"), star=S(star(5, 40, 19), GOLD_L, GOLD_D, 8, (-5, -6)), hit=F(star(11, 120, 62), "#fffbe6"), spark=F(star(4, 40, 9), "#ffffff"))
    o["feather"] = S("M-34,6 C-20,-22 20,-26 40,-8 C24,14 -8,20 -34,6Z", "#f6f8ff", "#4a5a86", 6, (-3, -5), "#c9d6f2", inner=L("M-30,6 Q4,-6 32,-8", "#c9d6f2", 4))
    o["bolt"] = S(P((18, -330), (-46, -120), (-8, -128), (-40, 0), (54, -176), (12, -166), (62, -330)), "#fff6b8", "#3a4ac0", 10, (-8, 0), "#ffd23f")
    o["leaf"] = S("M-30,8 C-24,-24 14,-30 36,-14 C28,16 -4,26 -30,8Z", "#8fdc5a", GREEN_D, 6, (-3, -5), inner=L("M-26,8 Q4,-4 28,-12", "#5cb544", 4)); o["petal"] = S("M-18,10 C-24,-12 -4,-26 4,-10 C14,-24 30,-6 18,10 C8,22 -10,22 -18,10Z", "#ffb0cf", "#7a2a50", 5, (-3, -4))
    o["arrow"] = L("M-330,0 H40", WOOD_D, 20) + L("M-330,0 H40", "#f0c890", 9) + S(P((26, -34), (98, 0), (26, 34), (40, 0)), STEEL_L, STEEL_D, 9, (0, -7)) + S(P((-340, 0), (-372, -30), (-300, -30), (-272, 0), (-300, 30), (-372, 30)), "#ee4a4a", RED_D, 8, (0, -6))
    o["book"] = S(R(-88, -52, 176, 88, 10), "#7a3fc4", "#2a0f50", 10, (-8, -8)) + S(R(-80, 22, 164, 26, 6), CREAM, CREAM_D, 8, (0, -5), inner=L("M-76,30 H90 M-76,39 H90", "#d8b98a", 4)) + S(R(-60, -34, 120, 40, 6), GOLD, GOLD_D, 7, (-4, -4)) + g(F(star(5, 17, 8), "#7a3fc4"), 0, -14)
    wv = "M-330,-40 C-300,-92 -240,-92 -214,-50 C-184,-96 -124,-96 -100,-50 C-70,-96 -10,-96 14,-50 C44,-96 104,-96 128,-50 C158,-96 218,-96 242,-50 C262,-88 306,-88 330,-50 V330 H-330Z"; o["wave"] = S(wv, "#3f9bf5", "#10407c", 11, (0, 16), "#d8f2ff", inner=L("M-280,30 Q-250,8 -220,30 M-120,70 Q-90,48 -60,70 M80,20 Q110,-2 140,20 M200,90 Q230,68 260,90 M-240,140 Q-210,118 -180,140 M20,150 Q50,128 80,150", "#8fd0ff", 10))
    o["fish"] = S(C((-46, 0), (-14, -26), (26, -22), (46, 0), (26, 22), (-14, 24)), "#ff9b3d", "#7c2d0c", 7, (-4, -6)) + S(P((-40, 0), (-74, -26), (-66, 0), (-74, 26)), "#ff9b3d", "#7c2d0c", 7, (-3, -4)) + S(E(24, -6, 9), "#fff", "#7c2d0c", 4, (0, 0)) + F(E(26, -6, 4), INK) + L("M4,-16 Q-6,0 4,16", "#d9701c", 5)
    o["drop"] = S("M0,-30 C18,-2 20,20 0,22 C-20,20 -18,-2 0,-30Z", "#8fd0ff", "#10407c", 6, (-3, -4)); o["bubble"] = S(E(0, 0, 24), "#c8f4ff", "#1d6a9a", 6, (-4, -5), "#8fdcf5") + F(E(-8, -9, 6), "#fff")
    o["anchor"] = g(W.anchor(), 0, 40, 1.5, 180); o["tentacle"] = S("M-34,320 C-52,180 -34,80 -8,10 C12,-46 62,-54 76,-16 C82,14 48,26 40,4 C30,34 24,60 26,110 C30,190 36,250 34,320Z", "#7fe8c8", "#0f4a48", 10, (-8, -8), inner="".join(F(E(x, y, r), "#ff9cc0") for x, y, r in ((-4, 70, 9), (-10, 116, 10), (-12, 168, 11), (-12, 224, 12), (-10, 282, 12))))
    o["dirt"] = S(C((-26, 6), (-14, -20), (14, -22), (28, 2), (14, 20), (-14, 20)), "#7a5238", "#2e1810", 7, (-5, -5)); o["flameG"] = g(HE.flame(), 0, 20, 1.3); o["flameO"] = g(HE.flame("#ff8a2b", "#fff3b0", "#7a1a0c"), 0, 20, 1.3)
    o["bone"] = S("M-34,-8 C-46,-22 -24,-32 -20,-14 H20 C24,-32 46,-22 34,-8 C48,0 36,20 20,8 H-20 C-36,20 -48,0 -34,-8Z", BONE, BONE_D, 6, (-3, -4)); o["gear"] = S(gear(36), GOLD, GOLD_D, 8, (-5, -5)) + S(E(0, 0, 13), "#7a4712", GOLD_D, 6, (0, 0)); o["bolts"] = S(P(*ngon(6, 20)), STEEL_S, STEEL_D, 7, (-4, -5)) + F(E(0, 0, 7), STEEL_D)
    o["spring"] = "".join(L(f"M-40,{y} C-40,{y + 16} 40,{y - 2} 40,{y + 14}", "#38445e", 20) + L(f"M-40,{y} C-40,{y + 16} 40,{y - 2} 40,{y + 14}", "#c3d2e4", 10) for y in range(-10, 210, 24)); o["plus"] = g(HE.PLUS, 0, 0, 1.4)
    o["shades"] = S(C((-86, -18), (-10, -16), (-2, 4), (6, -16), (84, -22), (78, 18), (48, 28), (16, 20), (2, 8), (-12, 22), (-48, 30), (-80, 20), t=.35), "#1b1b2c", INK, 8, (0, 0), inner=L("M-64,-6 L-44,14 M-50,-8 L-34,8 M34,-10 L54,10 M48,-12 L62,2", "#6fe0ff", 6))
    o["coin"] = W.coin(34); o["card"] = g(W.card(W.HEART), 0, 42, 1.5); o["cardS"] = g(W.card(W.SPADE), 0, 42, 1.5); o["cardback"] = S(R(-120, -165, 240, 330, 26), "#fffaf0", "#2d3050", 11, (-6, -6), "#d8d4e6") + S(R(-98, -143, 196, 286, 16), "#d8407c", "#6b1436", 8, (0, 0), inner="".join(F(P((x, y - 26), (x + 20, y), (x, y + 26), (x - 20, y)), "#ff8fb8") for y in range(-130, 150, 52) for x in range(-80, 100, 40))) + S(star(5, 54, 26), GOLD_L, GOLD_D, 9, (-5, -6))
    o["die"] = S(R(-92, -92, 184, 184, 38), "#e8343c", "#5e1016", 12, (-12, -13), inner="".join(F(E(x, y, 18), "#fff") for x in (-44, 44) for y in (-50, 0, 50))); o["confA"], o["confB"], o["confC"] = (S(R(-20, -9, 40, 18, 4), c, None, 5, (-2, -2)) for c in ("#ff4f86", "#55d6ff", "#9dff6a"))
    o["sprout"] = L("M0,30 Q-2,0 0,-24", GREEN_D, 15) + L("M0,30 Q-2,0 0,-24", "#5cb544", 7) + S("M0,-22 C-10,-56 -50,-58 -62,-40 C-50,-14 -18,-10 0,-22Z", "#8fdc5a", GREEN_D, 7, (-3, -5)) + S("M0,-22 C10,-60 48,-66 62,-48 C52,-18 18,-10 0,-22Z", "#8fdc5a", GREEN_D, 7, (-3, -5)); o["note"] = S(E(-10, 20, 16, 12), "#2d2440", INK, 5, (0, 0)) + L("M5,18 V-30 Q24,-26 26,-8", INK, 9)
    o["sweat"] = g(o["drop"], 0, 0, .8, 20); o["snow"] = spark(0, 0, 26, "#fff")
    return o

def bust_cell(svg, k=1.2): return F(R(0, 0, 600 * k, 400 * k, 0), "#6a74b8") + g(svg, 300 * k, 250 * k, k) + F(R(0, (250 + 128) * k, 600 * k, 60, 0), "#2b3166"), 600 * k, 400 * k
if __name__ == "__main__":
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(FORMS)
    if only == ["props"]: q = props(); contact(render([(F(R(0, 0, 400, 400, 0), "#6a74b8") + g(s, 200, 200, .55), 400, 400) for s in q.values()], workers=2), 10, 200, 200, sys.argv[1], names=list(q))
    else: contact(render([bust_cell(finished(h, n)) for h in only for n in range(1, 5)], page=3000, workers=4), 4, 480, 320, sys.argv[1], names=[f"{h}_f{n}" for h in only for n in range(1, 5)])
