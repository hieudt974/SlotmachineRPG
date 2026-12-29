"""Bo, all his drawings for battle and cut-ins, traced from the concept the user gave on 2026-12-27 (Concept/Bo_v02, bo_f1 .. bo_f4).
The pictures were painted over real frames of the game (idle 0): `lay` undoes the lean of that frame, `lay_hat` also the turn of the hat, so he keeps his size on the rig.
Paths are in pixels of enlarged cut-outs of those pictures (CUT: left, top, zoom); G is the ground between his feet there and how many of its pixels are one unit.
The cut-ins have no concept of their own: `bust` takes the same paths and turns them to the right (`WARP`), with thinner outlines (`OUT`).
Icon, face, slot symbol, shard and card show him too. Only the home march still shows the old Bo: `old_bo` in heroes.py, handed over as `march`.
Used by heroes.py and cutin_art.py. After a change: build_units.py hero_hook, build_cutins.py hook,fx, build_portraits.py hook, build_ui.py icons shard_hook, showcase.py"""
from kit import *
from rig import EGG, Pose
from nyx import px
from pip_art import mp
import fern

CUT = {1: (140, 160, 1.9), 2: (250, 450, 1.4), 3: (230, 400, 1.3), 4: (240, 400, 1.45)}
G = {1: (680.2, 1200.8, 5.13), 2: (770, 1253.7, 6.89), 3: (709.8, 1418.3, 7.02), 4: (717, 1354.3, 6.31)}
SIZE = {1: (1.14, 1), 2: (1.16, 1.02), 3: (1.2, 1.05), 4: (1.19, 1.08)}
FEET = {1: "#5e3422", 2: "#3a3250", 3: "#2b2140", 4: "#114b48"}
HAT_Y = {1: -104, 2: -104, 3: -112, 4: -122}
BLACK, SKN, SKND, RING = "#1a1020", "#dc9357", "#c67a45", "#8c4225"
NAVY_, BE, BED, ST, STD = "#14225a", "#4878e2", "#2f62b8", "#7ca3f8", "#5f88c4"
SEA, SEAD, SEAL, SEAO = "#7cebca", "#53baa3", "#b6fbe7", "#0c4a4a"
AU, AUL, AUD, AUO = "#fdbd30", "#ffe07e", "#dd951d", "#77400f"
WARP, OUT, LONG = None, 1.0, 1.0      # LONG: in the cut-ins the egg goes on below the band, so that no round bottom floats above its edge


# ------------------------------------------------------------------ tools
def W_(d): return mp(d, WARP) if WARP else d
def El(x, y, rx, ry=None):
    """an ellipse of curves: arcs cannot be warped"""
    ry = rx if ry is None else ry; a, b = rx * .5523, ry * .5523
    return f"M{x - rx:.1f},{y:.1f} C{x - rx:.1f},{y - b:.1f} {x - a:.1f},{y - ry:.1f} {x:.1f},{y - ry:.1f} C{x + a:.1f},{y - ry:.1f} {x + rx:.1f},{y - b:.1f} {x + rx:.1f},{y:.1f} C{x + rx:.1f},{y + b:.1f} {x + a:.1f},{y + ry:.1f} {x:.1f},{y + ry:.1f} C{x - a:.1f},{y + ry:.1f} {x - rx:.1f},{y + b:.1f} {x - rx:.1f},{y:.1f}Z"
def Z(d): return d if d.rstrip().endswith("Z") else d + "Z"
def Fw(d, c, op=None): return F(Z(W_(d)), c, op)
def Lw(d, c, sw): return L(W_(d), c, sw)
def cen(d, fill, parts=(), st=BLACK, sw=44):
    """the path is the middle of the outline"""
    q = Z(W_(d)); return clip(q, F(q, fill) + "".join(Fw(a, c) for a, c in parts)) + L(q, st, sw * OUT)
def out(d, fill, parts=(), st=BLACK, vis=26, extra=""):
    """the path is the edge of the colour, the outline lies around it"""
    q = Z(W_(d)); return L(q, st, 2 * vis * OUT) + clip(q, F(q, fill) + "".join(Fw(a, c) for a, c in parts) + extra)
def lay(n, s): x, y, k = G[n]; return px(s, x, y, k, -1.2)
def lay_hat(n, s): return around(lay(n, s), 0, HAT_Y[n], -3.2)
def at(n, x, y, dx):
    """the place of a hand, x and y in the pixels of the whole concept; dx: what the first idle frame adds"""
    (l, t, z), (cx, cy, k) = CUT[n], G[n]; (u, v), = turned([(((x - l) * z - cx) / k, ((y - t) * z - cy) / k)], 0, 0, -1.2); return u - dx, v
def egg_px(n):
    (cx, cy, k), (sx, sy) = G[n], SIZE[n]
    def f(x, y): (u, v), = turned([(x * sx, y * sy if y < -66 else (-66 + (y + 66) * LONG) * sy)], 0, 0, 1.2); return cx + u * k, cy + v * k
    return mp(EGG, f)
def egg_(n, inner): d = egg_px(n); k = G[n][2]; return L(d, BLACK, 9.4 * k * OUT) + clip(d, inner) + L(d, BLACK, 8 * k * OUT)
def eyes(p, prs, sock, vis, lid=None):
    """prs: outer end, inner end, lowest point of both eyes"""
    if p.eye in ("blink", "joy"): return "".join(Lw(f"M{i[0]},{i[1]} Q{(i[0] + o[0]) / 2},{(i[1] + o[1]) / 2 + (34 if p.eye == 'blink' else -52)} {o[0]},{o[1] + (24 if p.eye == 'blink' else 40)}", lid or sock, 30 * (.85 if OUT < 1 else 1)) for o, i, _ in prs)
    ds = [W_(fern.eye(*q, p.eye)) for q in prs]; return "".join(L(d, sock, 2 * vis * OUT) for d in ds) + "".join(F(d, "#fffdf2") for d in ds)
def low(prs, dy): return tuple(((o[0], i[1] + dy), (i[0], i[1] + dy), yb) for o, i, yb in prs)      # closed lids lie below the brim of the hat
def sway(p): return p.lag - 3.2


# ------------------------------------------------------------------ what he holds: origin = the hand, upright, in units
def harpoon():
    st = "#48200f"; s = S(R(-5.5, -108, 11, 170, 4), "#ab5f32", st, 8, (0, 0), inner=F(R(1.4, -110, 10, 176, 0), "#94502a"))
    s += S("M0,-177 C7,-158 14,-142 20,-131 L31,-109 L11,-121 L9,-100 H-9 L-11,-121 L-31,-109 L-20,-131 C-14,-142 -7,-158 0,-177Z", "#e4ecf9", "#35425e", 8, (0, 0), inner=F("M0,-180 C6,-160 11,-140 14,-130 L26,-108 L40,-104 V-180Z M4,-124 L4,-98 H14 V-124Z", "#a3b3cf"))
    return s + S(R(-11, -107, 22, 19, 5), "#b69867", "#6b4e30", 7.4, (0, 0), inner=F("M-14,-110 H6 V-101 Q4,-97 -2,-97 H-14Z", "#e8c98d"))
def anchor():
    st, c, d, l = "#33425f", "#98adc8", "#687c98", "#cfddef"
    s = S(R(-6.6, -100, 13.2, 124, 4), "#b26b37", "#4a2010", 8, (0, 0), inner=F(R(1.5, -110, 10, 140, 0), "#97502a") + L("M-1,-86 V-66 M-1.4,-44 V-30", "#8a4826", 2.2))
    arm = "M180,68 L222,225 L165,208 C172,300 240,385 325,408 C365,420 385,395 397,365 C410,330 418,300 425,262 L492,280 C480,330 468,370 470,410 C472,450 500,462 545,462 C630,462 715,420 752,350 L690,340 L800,223 C835,280 845,340 840,402 L797,365 C740,470 650,540 540,552 C480,558 430,565 378,600 C340,560 290,535 240,500 C150,435 112,330 117,215 L130,192 L62,206 C90,140 130,95 180,68Z"
    q = L("M352,700 L385,560", st, 118) + L("M160,652 L543,748", st, 106) + L(arm, st, 70) + L(E(485, 171, 96), st, 104)
    q += clip(arm, F(arm, c) + F("M100,190 L138,196 C136,290 180,370 250,420 C320,470 360,520 380,560 C420,520 470,512 530,508 C640,500 730,440 775,352 L820,370 V620 H100Z", d) + F("M462,262 L500,270 L480,440 L392,566 C404,480 440,380 462,262Z", d) + F("M180,68 L222,225 L165,208Z M800,223 L840,402 L797,365Z", d) + F("M180,60 L55,212 L132,192 C140,140 160,100 180,68Z M800,215 L680,344 L752,350 C780,310 795,270 800,223Z", l)
        + L("M140,196 C138,290 185,370 255,418 C320,462 362,512 386,570 M432,262 C420,390 398,450 387,560", l, 11) + L("M606,502 C660,480 710,440 742,398", l, 7))
    q += L(E(485, 171, 96), c, 42) + L("M394,190 C385,120 430,78 490,78 C520,78 545,88 560,100", l, 13) + L("M566,120 C590,170 580,225 520,256", d, 13)
    q += F(P((347, 600), (408, 614), (400, 648), (337, 632)), d)
    for a, b in (((158, 651), (262, 677)), ((444, 723), (545, 748))): q += L(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", d, 42) + L(f"M{a[0]},{a[1]} L{b[0]},{b[1]}", c, 30) + L(f"M{a[0] + 5},{a[1] - 11} L{b[0]},{b[1] - 12}", l, 11)
    b = P((306, 646), (414, 673), (394, 754), (288, 727)); q += L(b, st, 66) + clip(b, F(b, c) + F(P((306, 646), (414, 673), (411, 687), (320, 664), (304, 728), (288, 724)), l) + F(P((414, 673), (394, 754), (288, 727), (292, 714), (380, 734), (398, 670)), d))
    return s + px(q, 200, 1286, 5.94, -14.3)
def trident():
    s = S(R(-6.2, -116, 12.4, 174, 4), "#22888f", "#0b4048", 5.6, (0, 0), inner=F(R(-7, -120, 5.4, 176, 0), "#45bec6") + F(R(1.6, -120, 6, 182, 0), "#166d76"))
    d = "M214,102 L252,212 L228,208 C222,280 250,345 305,362 C322,366 330,360 336,345 L384,190 L360,188 L449,68 L461,215 L425,185 L400,335 C395,370 405,388 440,390 C500,392 545,350 560,300 L538,292 L631,218 C615,290 605,335 580,370 C545,420 500,445 445,445 C410,444 385,432 372,460 L330,500 L312,440 C305,415 255,405 218,375 C178,335 170,275 180,225 C190,170 205,130 214,102Z"
    q = L(d, AUO, 46) + clip(d, F(d, AU) + F("M640,210 C600,300 570,350 520,385 C480,412 420,415 372,424 L350,520 H470 L640,420Z M449,60 L461,215 L425,185 L412,250 L400,335 C396,360 398,376 410,390 L380,380 C378,340 395,260 408,190Z", AUD) + F("M214,96 L246,212 L228,205 L212,150 L200,230 C194,290 205,340 235,385 L160,340 V200Z M449,62 L354,190 L384,190 L338,345 C332,362 318,368 300,362 L330,372 C345,368 350,356 354,342 L402,184Z M631,218 L532,294 L560,300 C590,275 610,250 631,218Z", AUL))
    return s + px(q, 148, 1099, 5.22, -16.3) + S(E(0, -119, 11), "#45cff2", "#1c5a7e", 5, (-1.6, -1.8), "#2a9fd0") + F(E(-3, -122.6, 3.6), "#c2f7ff")


# ------------------------------------------------------------------ form 1: bandana, gold tooth
EYES = {1: (((514, 672), (679, 743), 801), ((915, 682), (750, 743), 806)), 2: (((530, 545), (770, 640), 712), ((1100, 556), (868, 642), 716)), 3: (((473, 673), (709, 771), 850), ((1049, 684), (811, 772), 852)), 4: (((497, 636), (717, 734), 816), ((1030, 650), (805, 736), 824))}
def torso1(): return egg_(1, Fw("M200,500 H1200 V1300 H200Z", SKN) + Fw("M940,640 C978,740 978,850 940,930 L1100,930 V600Z", SKND) + Fw("M300,902 L1080,916 V1500 H300Z", "#fff6e6") + Fw("M300,935 L1080,947 V993 L300,982Z M300,1023 L1080,1036 V1082 L300,1070Z" + (" M300,1111 L1080,1125 V1171 L300,1158Z" if LONG > 1 else ""), "#3a63da") + Fw("M905,912 H1100 V1500 H800 C835,1090 842,1030 830,992 C880,980 900,940 905,912Z", "#1b1b50", .17))
def grin(m=0):
    """closed: a row of teeth with a gold one; open: he shouts, the gold tooth stays"""
    d = f"M557,870 C620,886 660,893 705,893 C770,890 830,874 891,865 C{885 + 8 * m:.0f},{915 + 50 * m:.0f} {835 + 20 * m:.0f},{965 + 78 * m:.0f} {742},{968 + 88 * m:.0f} C{640 - 18 * m:.0f},{968 + 80 * m:.0f} {568 - 8 * m:.0f},{935 + 52 * m:.0f} 557,870Z"
    if not m: return out(d, "#fffdf0", [("M727,850 H813 V1000 H727Z", "#ffc13a"), ("M617,850 H639 V1000 H617Z", "#dcb59d"), ("M709,850 H727 V1000 H709Z", "#dcb59d"), ("M813,850 H828 V1000 H813Z", "#dcb59d")], "#5e210f", 33)
    y = 916 + 12 * m; return out(d, "#7a2530", [(El(735, 1018 + 62 * m, 98, 58), "#ff7d86"), (f"M540,840 H910 V{y - 6:.0f} C830,{y + 8:.0f} 780,{y + 12:.0f} 705,{y + 12:.0f} C640,{y + 10:.0f} 590,{y:.0f} 540,{y - 12:.0f}Z", "#fffdf0"), (f"M727,850 H813 V{y + 6:.0f} L727,{y + 12:.0f}Z", "#ffc13a"), (f"M619,850 H633 V{y + 8:.0f} H619Z", "#dcb59d")], "#5e210f", 33)
def face1(p, m=None):
    dy = {"mad": 9, "wow": -26, "joy": -16}.get(p.eye, 0); u = 16 if p.eye == "wow" else 0
    return eyes(p, EYES[1], RING, 26) + Lw(f"M545,{622 + dy - u} L683,{696 + dy}", "#3a2012", 42) + Lw(f"M746,{697 + dy} L890,{634 + dy - u}", "#3a2012", 42) + grin(p.mouth if m is None else m)
def knot(p):
    s = cen("M400,470 C350,430 300,395 262,390 C200,378 120,382 55,415 C95,450 150,480 152,515 C150,545 90,585 48,625 C120,630 230,608 390,618Z", "#ea3138", [("M60,612 C130,562 250,563 400,568 V650 H40Z", "#bc1a2b"), ("M95,415 C150,392 230,390 290,420 C230,408 160,408 95,425Z", "#ff6a66")], "#5f0d13", 42)
    return around(s, 385, 530, sway(p) * 1.7)
def bandana():
    d = "M357,645 C350,560 362,480 395,440 C455,350 560,305 690,305 C830,305 950,370 1000,480 C1040,570 1040,640 1030,692 C950,650 820,612 690,610 C570,608 450,622 357,645Z"; dots = [(El(*q), "#fff1df") for q in ((540, 365, 30, 27), (665, 425, 47, 42), (516, 520, 41, 37), (820, 531, 41, 36), (932, 435, 40, 36))]
    s = cen(d, "#ea3138", [("M985,430 C1000,520 1000,600 980,640 L1060,700 V430Z", "#d5232f")] + dots + [("M340,586 C480,560 600,555 720,570 C830,585 930,610 1060,660 V730 H340Z", "#bc1a2b")], "#5f0d13", 44)
    return s + Lw("M375,640 C500,615 620,609 720,615 C850,627 950,655 1012,684", "#ad1826", 35) + Lw("M384,612 C520,588 620,586 740,597 C850,611 940,640 996,662", "#74101a", 7)
def form1(p): return lay(1, torso1() + face1(p))
def hat1(p): return lay_hat(1, knot(p) + bandana())


# ------------------------------------------------------------------ form 2 and 3: the blue beard
def nose(x, y, rx, ry, k=1.): return Fw(El(x, y, rx, ry), "#8c3f24") + clip(W_(El(x, y, rx * .6, ry * .52)), Fw(El(x, y, rx, ry), "#c7673a") + Fw(El(x - 4, y - 7, rx * .6, ry * .5), "#e58755"))
def gape(x, y, w, h, m):
    """his mouth below the moustache, seen only while he shouts or laughs"""
    d = f"M{x - w},{y} C{x - w * .4},{y - 14} {x + w * .4},{y - 14} {x + w},{y} C{x + w * .96},{y + h * m:.0f} {x + w * .5},{y + h * m * 1.2:.0f} {x},{y + h * m * 1.2:.0f} C{x - w * .5},{y + h * m * 1.2:.0f} {x - w * .96},{y + h * m:.0f} {x - w},{y}Z"
    return out(d, "#7a2530", [(El(x, y + h * m * 1.15, w * .62, h * m * .42), "#ff7d86"), (f"M{x - w * 2},{y - 40} H{x + w * 2} V{y + 26} H{x - w * 2}Z", "#fffdf0"), (f"M{x + 10},{y - 40} H{x + 52} V{y + 26} H{x + 10}Z", "#ffc13a")], NAVY_, 24)
def torso2(): return egg_(2, Fw("M200,300 H1400 V1300 H200Z", SKN) + Fw("M200,860 H1400 V1700 H200Z", "#ffc63a") + Fw(El(888, 1112, 32), "#9c5324") + Fw("M940,860 H1300 V1700 H900Z", "#dd951d"))
BEARD2 = "M383,625 C345,650 330,720 330,790 C330,860 360,920 420,960 C480,1000 510,1060 545,1095 C570,1125 595,1115 612,1080 C635,1040 685,1040 705,1075 C730,1120 750,1165 775,1170 C800,1168 820,1110 845,1070 C865,1040 910,1040 930,1080 C950,1120 985,1130 1010,1095 C1050,1040 1090,1015 1140,985 C1200,945 1236,870 1236,790 C1236,720 1222,660 1190,645 C1160,680 1130,710 1085,740 L470,740 C430,700 405,650 383,625Z"
def beard2(): return cen(BEARD2, BE, [("M383,640 C362,690 356,760 366,830 C372,860 384,884 400,900 C380,820 384,740 402,690Z", "#6b97f2"), ("M530,860 L600,880 C620,940 628,1000 640,1030 C600,1050 590,1100 575,1100 C555,1085 542,1060 536,1035 C560,1015 578,1000 580,985 C580,950 560,905 530,860Z", BED), ("M753,940 C753,903 802,903 802,940 V1000 C815,985 845,985 865,1008 L880,1040 L775,1170 L748,1090Z", BED), ("M960,890 C930,950 915,1000 922,1040 L980,1110 L1060,1020 L1215,920 L1240,740 L1188,660 L1172,690 C1178,780 1150,850 1100,880 C1040,910 1000,950 975,1000 C980,960 990,930 1015,880Z", BED)], NAVY_, 58)
def stache2(): return cen("M463,800 C500,740 580,675 640,678 C690,680 740,720 780,740 C830,710 880,685 935,688 C990,690 1060,760 1100,815 C1080,850 1010,880 955,882 C890,880 830,825 780,823 C720,825 660,872 605,873 C550,870 480,850 463,800Z", ST, [("M480,805 C560,820 620,770 700,758 L780,760 C830,800 880,820 920,815 C980,805 1030,775 1040,770 L1120,815 L950,900 L600,890Z", STD)], NAVY_, 50) + nose(806, 722, 97, 72)
def hat2_():
    st = "#6e390c"; s = cen("M388,400 C400,290 430,200 500,140 C580,75 680,50 780,50 C890,52 1000,85 1080,150 C1160,215 1205,320 1207,450 L390,420Z", "#ffc83a", [("M1132,240 C1150,300 1152,370 1148,440 L1230,450 V200Z", "#d2961b"), ("M470,350 C480,240 560,140 690,105 C600,160 540,240 520,352Z", "#ffe07e")], st, 48)
    return s + cen("M50,562 C100,500 260,420 390,395 C480,385 640,388 800,398 C1000,412 1130,430 1215,455 C1310,490 1390,520 1440,560 C1455,590 1420,625 1360,635 C1220,648 1080,635 950,618 C820,595 750,590 640,595 C500,605 250,600 110,588 C70,585 45,578 50,562Z", "#ffd65c", [("M30,536 C250,562 450,556 650,548 C800,545 950,575 1100,592 C1200,598 1300,595 1470,575 V680 H30Z", "#d0a03a")], st, 50)
def form2(p):
    e = low(EYES[2], 26) if p.eye in ("blink", "joy") else EYES[2]; b = around(beard2() + (gape(784, 880, 98, 80, p.mouth) if p.mouth else ""), 780, 760, -sway(p) * .35, 1, 1 + .03 * math.sin(p.t * 2 * math.pi))
    return lay(2, torso2() + eyes(p, e, RING, 34) + b + around(stache2(), 790, 730, sway(p) * .3))
def hat2(p): return lay_hat(2, g(hat2_(), 0, -78))      # higher than in the concept: the brim leaves his eyes free

def torso3(): return egg_(3, Fw("M100,300 H1400 V1500 H100Z", SKN) + Fw("M1060,660 C1110,760 1130,840 1130,940 H1300 V600Z", SKND) + Fw("M100,1090 H1400 V1900 H100Z", "#2d52cf"))
BEARD3 = "M297,758 C262,790 250,870 250,950 C252,1030 290,1090 350,1120 C410,1150 430,1210 460,1245 C490,1290 530,1270 545,1230 C570,1190 620,1190 645,1225 C670,1270 690,1325 715,1325 C740,1325 760,1270 785,1230 C810,1195 860,1195 880,1235 C900,1275 930,1285 960,1250 C1000,1200 1050,1160 1110,1135 C1175,1100 1200,1010 1198,930 C1196,850 1185,790 1152,780 C1110,820 1080,860 1040,890 L400,885 C360,850 330,790 297,758Z"
def beard3(): return cen(BEARD3, BE, [("M297,770 C276,830 272,900 284,970 C290,1010 304,1040 324,1060 C300,980 300,890 318,830Z", "#6b97f2"), ("M465,1030 L530,1035 C550,1090 555,1140 562,1160 L582,1180 C540,1200 515,1250 502,1262 C480,1255 465,1220 460,1190 C490,1160 512,1150 510,1140 C510,1100 490,1055 465,1030Z", BED), ("M695,1085 C695,1050 740,1050 740,1085 V1145 C770,1135 800,1150 822,1182 L770,1240 L715,1325 L688,1250Z", BED), ("M905,1030 L970,1035 C940,1090 925,1130 922,1165 C950,1110 1010,1085 1060,1060 C1120,1030 1145,950 1135,830 L1152,790 C1200,830 1210,900 1200,960 C1190,1080 1120,1120 1040,1150 C990,1180 950,1240 930,1270 L880,1200 C870,1140 885,1080 905,1030Z", BED)], NAVY_, 50)
def stache3(): return cen("M368,940 C410,880 500,812 560,814 C620,816 680,850 720,870 C780,840 830,818 890,820 C950,824 1030,890 1075,955 C1060,990 990,1025 920,1027 C850,1022 780,965 720,964 C650,965 590,1015 525,1017 C460,1012 385,990 368,940Z", ST, [("M380,942 C470,970 530,910 620,900 L700,910 L760,915 C800,955 850,965 890,955 C940,945 970,925 1000,912 L1090,960 L920,1050 L520,1040Z", STD)], NAVY_, 48) + nose(748, 860, 101, 76)
def skull():
    d = "M652,372 C652,320 700,305 748,305 C800,305 844,335 844,378 C844,420 815,435 790,438 C780,445 780,465 783,487 L697,482 C697,465 703,450 700,435 C690,425 652,415 652,372Z"
    return out(d, "#fdf0d3", [("M800,300 C822,350 815,400 780,440 L783,500 H870 V290Z M680,464 L800,474 V500 H680Z", "#dccdb2")] + [(El(*q), "#2c1a20") for q in ((706, 373, 29, 26), (790, 379, 29, 25), (727, 441, 9, 14), (757, 444, 9, 15))], "#5e462f", 36)
def hat3_():
    s = cen("M50,440 C70,370 150,280 250,235 C370,185 560,165 680,105 C720,85 750,70 773,55 C800,75 840,100 880,120 C1000,180 1130,235 1230,290 C1320,340 1370,400 1405,490 L1395,560 L700,600 L70,480Z", "#4c80ec", [("M90,460 C130,370 210,300 300,262 C420,215 600,195 700,150 C730,135 755,125 771,120 C800,140 840,165 880,185 C1000,240 1120,290 1200,340 C1280,390 1340,460 1385,560 L1380,640 H60Z", "#20419c"),
        ("M293,355 C300,310 320,280 345,262 C430,225 610,195 700,155 L771,122 L880,185 C1000,240 1100,285 1180,340 C1230,400 1200,450 1100,490 C950,530 750,545 600,530 C420,510 300,430 293,355Z", "#2d52c6")], "#0e1848", 44)
    r = "M75,474 C250,545 480,590 700,606 C950,620 1220,612 1392,568"; o = 26 * OUT
    return s + skull() + Lw(r, "#6e390c", 48 + 2 * o) + Lw(r, "#e59a1d", 48) + Lw("M78,466 C250,535 480,580 700,596 C950,610 1180,604 1300,582", "#fdc133", 29)
def cape3_():
    st = "#0e1848"; s = cen("M330,700 C240,760 150,880 110,980 C70,1080 62,1200 62,1320 C70,1370 120,1410 190,1420 C185,1390 175,1350 172,1320 C250,1295 350,1300 440,1325 L980,1385 C1080,1395 1130,1355 1240,1368 C1245,1390 1240,1420 1240,1445 C1310,1435 1365,1390 1368,1330 C1372,1220 1370,1100 1310,960 C1280,880 1230,790 1180,740Z", "#17317e", [], st, 36)
    s += cen("M262,790 C180,870 120,970 92,1080 C70,1180 62,1240 62,1322 C70,1370 120,1412 190,1420 C166,1340 158,1270 166,1190 C176,1060 220,920 262,790Z", "#2d52cf", [("M262,780 C160,880 100,1020 80,1200 V1340 L108,1380 C100,1200 130,1020 210,880Z", "#4c80f0")], st, 34)
    return s + cen("M1190,790 C1250,850 1300,950 1330,1040 C1362,1140 1372,1240 1368,1330 C1362,1390 1310,1438 1240,1445 C1262,1360 1270,1290 1264,1200 C1254,1060 1230,910 1190,790Z", "#2d52cf", [("M1230,830 C1290,920 1330,1040 1338,1180 L1334,1380 L1390,1340 V1100 L1260,800Z", "#4c80f0")], st, 34)
def form3(p):
    e = low(EYES[3], 8) if p.eye == "joy" else EYES[3]; b = around(beard3() + (gape(724, 1022, 100, 84, p.mouth) if p.mouth else ""), 722, 900, -sway(p) * .35, 1, 1 + .03 * math.sin(p.t * 2 * math.pi))
    return lay(3, torso3() + eyes(p, e, "#8c3f24", 34) + b + around(stache3(), 735, 870, sway(p) * .3))
def hat3(p): return lay_hat(3, hat3_())
def cape3(p): return around(lay(3, cape3_()), 0, -100, -1.6)


# ------------------------------------------------------------------ form 4: lord of the krakens
def torso4():
    s = Fw("M200,200 H1300 V1400 H200Z", SEA) + Fw("M430,520 C330,640 300,800 318,960 L345,1000 C322,840 360,680 470,540Z", SEAL) + Fw("M1010,560 C1090,680 1110,860 1086,960 C1070,1010 1050,1030 1020,1060 H1250 V500Z", SEAD) + Fw("M380,520 L1130,520 V612 L380,556Z", "#55bfa8")
    s += Fw("M250,1002 L1250,1024 V1100 L250,1062Z M250,1116 L1250,1140 V1204 L250,1178Z", "#fdc032") + Fw("M250,1062 L1250,1086 V1140 L250,1116Z M250,1178 L1250,1202 V1700 H250Z", "#8a41c6")
    return egg_(4, s + Fw("M1064,1010 H1250 V1700 H700 C900,1240 1020,1150 1064,1010Z", "#5a1c50", .24))
TENT = [((485, 850), "M485,845 C425,870 420,950 443,1000 C450,1040 425,1068 392,1070 C400,1105 470,1120 510,1085 C555,1045 535,985 585,935", "M484,850 C450,890 448,950 462,1000 C450,960 446,890 484,850Z", 1), ((622, 876), "M622,872 C575,890 570,960 592,1000 C612,1050 605,1078 562,1090 C580,1130 660,1135 690,1085 C715,1035 690,960 738,915", "M620,880 C596,920 594,970 610,1010 C620,1040 622,1056 616,1070 C600,1000 580,930 620,880Z", 1),
        ((862, 890), "M862,885 C895,920 895,960 878,1010 C850,1050 850,1090 890,1110 C860,1145 790,1140 770,1090 C750,1040 785,950 738,915", "M864,900 C880,940 868,980 850,1020 C840,1050 842,1070 850,1084 C836,1060 836,1030 846,1000 C858,960 866,930 864,900Z", -1), ((962, 872), "M962,868 C1010,880 1035,950 1020,1010 C1012,1060 1030,1080 1085,1080 C1070,1130 990,1145 950,1100 C925,1060 925,1010 884,990", "M968,880 C1004,910 1014,960 1004,1020 C1004,1050 1010,1070 1020,1080 C990,1060 990,1020 990,980 C992,940 986,905 968,880Z", -1)]
def tentacles(p):
    """the four ends of his beard: they sway one after the other and fly apart when he roars"""
    o = ""
    for i, ((x, y), d, hi, s) in enumerate(TENT):
        w = lambda q: mp(q, lambda a, b: (a - 15 if s > 0 else a + 3, b - 13 if s > 0 else b - 15)); sh = Z(W_(d)); r = 3.4 * (math.sin(p.t * 2 * math.pi + i * 1.3) - math.sin(i * 1.3)) + p.mouth * (24, 13, -13, -24)[i]
        o += around(clip(sh, F(sh, SEAD) + F(Z(W_(w(d))), SEA) + Fw(hi, SEAL)) + Lw(d, SEAO, 26 * OUT), x, y, r, 1, 1 + .07 * p.mouth)
    return o
def form4(p): return lay(4, torso4() + eyes(p, EYES[4], "#1b8a85", 25) + tentacles(p))
def arm(d, sh, hi, spots, x, y, r):
    q = [(sh, SEAD), (hi, SEAL)] + [(El(*s), "#ff9cc6") for s in spots]; return around(cen(d, SEA, q, SEAO, 28), x, y, r)
def arms(p, side):
    """two tentacles on each side, behind the body"""
    w = p.wing - 1; k = 1 if OUT == 1 else 0
    if side < 0: return arm("M350,632 C270,690 235,790 275,890 L360,920 L370,700Z", "M250,820 C262,860 285,900 330,900 V930 H240Z", "M350,650 C300,700 285,740 282,780 C290,730 320,690 360,670Z", (), 370, 860, 5 * w * k) + arm("M70,838 C40,870 35,960 50,1020 C75,1120 170,1200 300,1215 C370,1222 420,1215 540,1215 L560,1090 C420,1100 330,1080 260,1020 C180,990 110,950 70,838Z", "M40,940 C70,1050 180,1160 330,1165 C400,1165 480,1160 560,1150 V1240 H200 L40,1120Z", "M70,850 C90,920 130,960 200,990 C150,985 90,950 66,880Z", ((125, 1008, 21), (330, 1145, 31, 26)), 440, 1150, -5 * w * k)
    return arm("M1195,685 C1262,760 1262,890 1150,975 L1100,900 L1110,800 C1170,770 1190,730 1195,685Z", "M1245,800 C1220,880 1180,920 1120,940 V990 H1270Z", "M1196,700 C1192,745 1180,775 1160,800 C1190,780 1204,745 1204,712Z", (), 1110, 880, -5 * w * k) + arm("M1455,925 C1482,970 1470,1050 1430,1110 C1380,1180 1300,1235 1180,1248 C1100,1253 1020,1248 900,1230 L960,1040 C1080,1040 1160,1055 1230,1040 C1330,1020 1420,1000 1455,925Z", "M1470,960 C1440,1090 1340,1180 1200,1190 C1100,1196 1000,1185 900,1170 V1270 H1300 L1490,1100Z", "M1452,935 C1430,1000 1370,1030 1300,1045 C1380,1040 1440,1010 1460,960Z", ((1127, 1178, 33, 28), (1225, 1130, 28, 22)), 1000, 1150, 5 * w * k)
def tail4(p): return lay(4, arms(p, -1) + arms(p, 1))
CORAL = {"L": ("M452,440 C430,330 452,250 454,75", "M450,440 C400,320 330,262 260,258 C220,256 190,262 168,262", "M300,262 C280,215 262,195 252,174", ((443, 68, 11, 16), (245, 160, 12, 9))), "M": ("M755,440 C735,360 770,270 790,210 L820,100", "M745,440 C700,310 640,245 560,228 C530,220 510,220 488,221", "M640,250 C620,200 608,175 598,153", ((806, 90, 12, 15), (594, 140, 13, 9))), "R": ("M1050,460 C1080,380 1030,330 1060,220 L1085,118", "M1040,460 C1110,350 1180,325 1240,325 C1290,328 1320,340 1340,345", "M1185,330 C1220,290 1250,265 1268,247", ((1072, 112, 13, 16), (1262, 232, 13, 9)))}
def coral(k):
    *ds, li = CORAL[k]; m = lambda d: mp(d, lambda x, y: (x - 5, y - 6)); o = 25 * OUT
    return "".join(Lw(d, "#8c2f0d", 62 + 2 * o) for d in ds) + "".join(Lw(d, "#ea6323", 62) for d in ds) + "".join(Lw(m(d), "#ff8430", 50) for d in ds) + "".join(Fw(El(*q), "#ffb478") for q in li)
def band4():
    """goes around his head: the middle hangs lower than the ends"""
    return out("M368,398 Q730,574 1108,450 C1130,446 1138,458 1137,478 L1134,514 C1132,534 1122,540 1102,545 Q730,668 362,490 C345,482 337,474 338,456 L341,418 C343,402 352,392 368,398Z", AU, [("M330,470 Q730,650 1150,520 V640 H330Z", AUD), ("M340,392 Q730,566 1130,444 V462 Q730,590 340,416Z", AUL)], AUO, 27)
def hat4(p): return lay_hat(4, "".join(around(coral(k), x, 440, (p.lag - 3.2) * .7) for k, x in (("L", 450), ("M", 750), ("R", 1045))) + band4())


# ------------------------------------------------------------------ his own thrust: the shaft stays below his face, the point flies out level
def thrust():
    k = [dict(x=-10, sx=1.08, sy=.9, lean=-6, R=(-24, 19, 60), L=(6, -2, 0), lag=7, eye="mad"), dict(x=-15, sx=1.13, sy=.87, lean=-9, R=(-36, 22, 76), L=(10, -4, 0), lag=11, eye="mad", mouth=.35),
         dict(x=27, sx=1.12, sy=.92, lean=12, R=(36, 2, 62), L=(-14, -6, 0), lag=-18, eye="mad", mouth=1, fR=(14, 0, 0), fL=(-4, 0, 0)), dict(x=26, sx=1.08, sy=.94, lean=10, R=(31, 2, 63), L=(-12, -5, 0), lag=-9, eye="mad", mouth=.9, fR=(14, 0, 0)),
         dict(x=11, sx=1.02, sy=.98, lean=4, R=(12, 4, 42), L=(-5, 0, 0), lag=6, fR=(6, 0, 0)), dict(x=2, sx=.99, sy=1.01, R=(2, 0, 10), lag=4)]
    return [Pose(clip="attack", t=i / 6, wing=(-.6, -1, 1, .7, 0, .6)[i], **q) for i, q in enumerate(k)]


def sea_call(n=8):
    """Kraken, a loop: he calls it up and keeps it there. Trident high in the air, turning from side to side, the other hand lifts the water, the beard flies"""
    out = []
    for i in range(n):
        a = i / n * 2 * math.pi; s, c = math.sin(a), math.cos(a)
        out.append(Pose(clip="sea", t=i / n, y=-6 - 5 * s, sx=1.02 - .04 * s, sy=1 + .045 * s, lean=5 * c, R=(4 + 5 * c, -58 - 7 * s, -10 + 11 * c), L=(-10 + 5 * c, -44 + 14 * s, 0), lag=3.2 + 9 * c, eye="mad", mouth=.8 + .2 * s, wing=s, fL=(-5, 0, 0), fR=(5, 0, 0)))
    return out
def chop():
    """the anchor goes up over his hat, never across his face, and comes down in front of him"""
    k = [dict(x=-7, sx=1.1, sy=.88, lean=-7, R=(4, -22, -16), L=(8, -2, 0), lag=8, eye="mad"), dict(x=-9, y=-7, sx=.93, sy=1.11, lean=-11, R=(4, -64, -34), L=(12, -8, 0), lag=13, eye="mad", mouth=.5),
         dict(x=20, sx=1.13, sy=.9, lean=14, R=(24, 8, 70), L=(-10, -6, 0), lag=-18, eye="mad", mouth=1, smear=.95, fR=(12, 0, 0)), dict(x=22, sx=1.1, sy=.92, lean=12, R=(20, 14, 84), L=(-10, -4, 0), lag=-10, eye="mad", mouth=1, smear=.5, fR=(12, 0, 0)),
         dict(x=11, sx=1.02, sy=.98, lean=6, R=(10, 8, 56), L=(-4, -2, 0), lag=6, fR=(6, 0, 0)), dict(x=2, sx=.98, sy=1.02, lean=-1, R=(2, 0, 14), lag=5)]
    return [Pose(clip="attack", t=i / 6, **q) for i, q in enumerate(k)]


# ------------------------------------------------------------------ the busts of the cut-ins, origin like cutin_art.py: the same drawing, turned to the right
BS = {1: (1.52, 158), 2: (1.44, 156), 3: (1.38, 156), 4: (1.4, 152)}
def bust(n):
    global WARP, OUT, LONG
    cx, cy, k = G[n]; sc, dy = BS[n]
    def turn(a, r, long=1.):
        """moves the middle of the drawing a units to the right, its edges (r units out) not at all: the near side grows, the far side shrinks.
        long: what is below his nose gets longer, so that the edge of the band cuts him and no round bottom floats above it"""
        def f(x, y): u, v, y0 = (x - cx) / k, (y - cy) / k, -62; return cx + (u + (a * (1 - (u / r) ** 2) if abs(u) < r else 0)) * k, y if v < y0 else cy + (y0 + (v - y0) * long) * k
        return f
    P_ = lambda s, up=0: f'<g transform="translate(0 {dy - up}) scale({sc})">{px(s, cx, cy, k, -5)}</g>'; H_ = lambda s, up=0: f'<g transform="translate(0 {dy - up}) scale({sc})">{around(px(s, cx, cy, k, -5), 0, HAT_Y[n], -2)}</g>'
    q = lambda e, m=0: Pose(eye=e, mouth=m, lag=3.2, wing=1); o = {}; OUT, LONG = .8, 1.6
    try:
        head = turn(11, 66); wide = turn(9, 104)
        if n == 1:
            WARP = None; o["tail"] = H_(knot(q("n"))); WARP = turn(5, 66); o["body"] = P_(torso1()); WARP = head
            o["wow"] = P_(face1(q("wow"), .45)); o["face"] = P_(face1(q("n"))); o["joy"] = P_(face1(q("joy"), .8)); WARP = turn(7, 74); o["hat"] = H_(bandana())
        if n in (2, 3):
            if n == 3: o["cape"] = cen("M-20,-6 C-90,-20 -150,30 -204,38 C-222,40 -236,30 -240,36 C-232,60 -214,72 -218,92 C-222,112 -240,126 -236,140 L-190,190 H70 L110,120 L70,10Z", "#17317e", [("M-20,-20 C-90,-34 -150,14 -204,24 L-250,30 L-230,74 C-170,70 -90,40 -20,34Z", "#2d52cf"), ("M-20,-20 C-90,-34 -150,14 -204,24 L-250,24 L-240,46 C-170,46 -90,8 -20,6Z", "#4c80f0")], "#0e1848", 11.5) + L("M-70,62 Q-140,96 -196,104 M-70,94 Q-140,130 -186,150", "#10245f", 8)
            WARP = turn(5, 68); o["body"] = P_({2: torso2, 3: torso3}[n]()); WARP = head; f = lambda e: P_(eyes(q(e), low(EYES[n], {2: 30, 3: 8}[n]) if e == "joy" else tuple((a, b, yb + 12) for a, b, yb in EYES[n]) if n == 2 else EYES[n], RING, 32))
            o["wow"], o["face"], o["joy"] = f("wow"), f("n"), f("joy"); WARP = turn(9, 76, 1.45); o["beard"] = P_({2: beard2, 3: beard3}[n]()); x, y = {2: (786, 856), 3: (728, 998)}[n]
            WARP = head; o["mouthO"] = P_(gape(x, y, 50, 74, 1)); o["mouthL"] = P_(gape(x, y, 112, 108, 1)); o["stache"] = P_({2: stache2, 3: stache3}[n]()); WARP = wide; o["hat"] = H_({2: hat2_, 3: hat3_}[n](), {2: 24, 3: 2}[n])
        if n == 4:
            WARP = None; o["tentL"], o["tentR"] = P_(arms(q("n"), -1)), P_(arms(q("n"), 1)); WARP = turn(5, 70); o["body"] = P_(torso4()); WARP = head
            f = lambda e: P_(eyes(q(e), EYES[4], "#1b8a85", 25)); o["wow"], o["face"], o["joy"] = f("wow"), f("n"), f("joy"); o["beard"] = P_(tentacles(q("n"))); WARP = turn(7, 104)
            for c in "LMR": o["horn" + c] = H_(coral(c))
            o["hat"] = H_(band4())
    finally: WARP, OUT, LONG = None, 1.0, 1.0
    return o
