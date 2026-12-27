"""Briarling and Elder Shroom of camp 1, traced from the user's concept in Concept/Redthorn_v02.

The points are pixels of the concept pictures (Briarling: of the small picture enlarged 8 times); at() turns them into drawing units, feet at (0, 0).
"""
from rig import *

def at(ox, oy, k): return lambda *pts: [((x - ox) * k, (y - oy) * k) for x, y in pts]
YEL = "#ffd52e"

# ================================================================== Briarling: a hedgehog seen from the side, runs on four short legs
b_ = at(430, 706, .245)
BR, BRD, BRL, BRS = "#a95c36", "#2a1413", "#c4703f", "#7f4229"
TH, THL = "#ee3d47", "#ff6a62"
# thorns from the tail to the brow: tip, valley behind it, valley before it, where the red ends (back, middle, front)
TIPS = [((92, 505), (165, 605), (180, 490)), ((115, 362), (180, 490), (225, 372)), ((198, 220), (225, 372), (350, 270)), ((425, 113), (350, 270), (547, 262)), ((636, 176), (547, 262), (683, 305)), ((729, 280), (683, 305), (762, 430))]
DEEP = [.8, .95, 1, .95, .95, .8]                                   # how far down the red goes

def thorn(tip, back, front, k):
    """red point with a lighter side towards the light, torn lower edge"""
    mixp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); mid = mixp(back, front, .5); wide = lambda q: mixp(mid, q, 1.2)
    m = mixp(tip, mid, k * 1.3); B, Fr = mixp(tip, wide(back), k), mixp(tip, wide(front), k); up = lambda q, t: mixp(q, tip, t)
    return F(P(*b_(mixp(mid, tip, 1.4), B, up(mixp(B, m, .5), .1), m)), TH) + F(P(*b_(mixp(mid, tip, 1.4), m, up(mixp(m, Fr, .5), .1), Fr)), THL)

def briar_legs(p):
    """trot: near back + far front leg together, then the other two. On the ground a foot slides back, in the air it swings forward.
    The feet stay on the ground while the body rocks above them, the legs reach up behind the body, so no gap opens"""
    o = ""; run = p.clip == "walk"
    for hip, far, ph in ((-12, 1, .5), (57, 1, 0), (-38, 0, 0), (33, 0, .5)):
        q = (p.t + ph) % 1; dx = lift = 0
        if run: dx, lift = (9 - 36 * q, 0) if q < .5 else (-9 + 36 * (q - .5), 10 * math.sin(math.pi * (q - .5) * 2))
        y = -2 * far - lift; toe = 1.5 if lift else 0
        d = f"M{hip - 11},-44 L{hip + 11},-44 L{hip + dx + 13:.1f},{y - 7 - toe:.1f} Q{hip + dx + 14:.1f},{y + 2 - toe:.1f} {hip + dx + 6:.1f},{y + 2:.1f} L{hip + dx - 8:.1f},{y + 2:.1f} Q{hip + dx - 15:.1f},{y + 2:.1f} {hip + dx - 13:.1f},{y - 7:.1f}Z"
        o += S(d, BRS if far else BR, BRD, 7, (-3, -3), BRS)
    return f'<g transform="scale({1 / p.sx:.4f} {1 / p.sy:.4f}) rotate({-p.lean:.2f}) translate({-p.x:.2f} {-p.y:.2f})">{o}</g>' if run else o      # undoes the move of the body (rig.draw)

def briar(p):
    puff = p.lag * .0042                                            # the thorns bristle and lie down with the movement
    tips = [((t[0] - (t[0] - 430) * puff, t[1] - (t[1] - 480) * puff), a, b) for t, a, b in TIPS]
    xy = lambda *q: " ".join("%.1f,%.1f" % r for r in b_(*q))
    def bow(a, b, k=.1):                                            # an edge that bulges away from the middle of the body
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; nx, ny = -(b[1] - a[1]), b[0] - a[0]
        return (x + nx * k, y + ny * k)
    d = "M" + xy((262, 652)) + " Q" + xy((190, 650), (146, 630)) + " L" + xy((186, 604))
    q = (186, 604)
    for t, _, f in tips: d += " Q" + xy(bow(q, t, -.09), t) + " Q" + xy(bow(t, f, -.09), f); q = f
    d += " C" + xy((778, 490), (776, 570), (757, 618)) + " C" + xy((746, 648), (720, 654), (670, 654)) + "Z"
    fur = "".join(F(P(*b_((x - 26, y - 20), (x + 14, y - 6), (x + 28, y + 24), (x - 8, y + 12))), c) for x, y, c in ((465, 366, BRS), (590, 366, BRS), (362, 456, BRS), (268, 482, BRS), (378, 566, BRS), (275, 566, BRS), (385, 415, BRL), (530, 335, BRL), (372, 335, BRL), (455, 470, BRL)))
    inner = F(C(*b_((130, 600), (300, 622), (480, 628), (640, 630), (800, 600), (800, 720), (400, 740), (130, 720))), BRS) + fur + "".join(thorn(*t, k) for t, k in zip(tips, DEEP))
    s = briar_legs(p) + S(d, BR, BRD, 9, (0, 0), BR, inner)
    s += clip(d, F("M" + xy((503, 445)) + " L" + xy((800, 436)) + " L" + xy((800, 576)) + " C" + xy((720, 588), (650, 588), (590, 580)) + " C" + xy((525, 570), (500, 520), (503, 445)) + "Z", BRD))
    s += face(p, -50, 53, slant=6, h=14, sock=None, col=YEL, gap=6, w=22)
    if p.mouth > .3:                                                # the mouth tears open below the mask
        h = 9 + 13 * p.mouth; s += S(C((30, -31), (52, -33), (74, -31), (71, -31 + h * .8), (52, -31 + h), (33, -31 + h * .8)), "#7c2030", BRD, 6, (0, 0), inner=F(E(52, -29 + h, 14, 7), "#ff7d86"))
    return s + "".join(S(C(*b_((x - r, 618), (x - r * .6, 594), (x + r * .6, 594), (x + r, 618), (x + r * .75, 650), (x, 662), (x - r * .75, 650))), "#ffe9c6", BRD, 2.6, (-1.5, -2), "#e6bd8d") for x, r in ((578, 41), (694, 37)))


# ================================================================== Elder Shroom
k_ = .145
s_ = at(853, 1565, k_)
CAP, CAPS, CAPD = "#ee3a3b", "#c81f2c", "#5e0a14"
LEAF, LEAFS, LEAFL, LEAFD = "#58a03f", "#2f7a40", "#8cc049", "#1d421f"
WD, WDS, WDL, WDD = "#a4672f", "#7d4324", "#cc8b4b", "#43210f"
BLK, BLK2 = "#16101c", "#241f2d"
NECK = (0, -92)

GILL = E(*s_((860, 895))[0], 571 * k_, 198 * k_)
CAPSH = C(*s_((231, 780), (310, 590), (480, 385), (680, 238), (905, 180), (1120, 235), (1300, 385), (1415, 570), (1466, 790), (1444, 905), (1370, 985), (1200, 1050), (860, 1093), (500, 1042), (345, 972), (256, 895)))
def shroomcap():
    dots = "".join(F(E(*s_((x, y))[0], rx * k_, ry * k_), "#fdeed0") for x, y, rx, ry in ((950, 350, 139, 99), (618, 512, 113, 86), (1223, 604, 93, 80), (885, 648, 72, 45), (610, 262, 96, 68), (283, 620, 98, 74)))
    band = F(C(*s_((200, 800), (430, 690), (640, 642), (860, 630), (1090, 650), (1290, 705), (1500, 800), (1500, 1150), (200, 1150))), CAPS) + F(P(*s_((1370, 500), (1410, 640), (1430, 800), (1520, 820), (1500, 560))), CAPS)
    gills = "".join(L("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % sum(s_((853 + 330 * math.sin(a), 960 - 130 * math.cos(a)), (853 + 480 * math.sin(a), 940 - 150 * math.cos(a)), (853 + 620 * math.sin(a), 925 - 240 * math.cos(a))), ()), "#d9a172", 3.2) for a in (-1.8, -1.5, -1.2, -.92, -.66, -.42, -.2, 0, .2, .42, .66, .92, 1.2, 1.5, 1.8))
    return S(CAPSH, CAP, CAPD, 7.5, (0, 0), CAP, band + dots) + S(GILL, "#f6d8a4", CAPD, 6, (0, 0), "#f6d8a4", gills)

def leaf(pts, vein, st=LEAFD, sw=5.5, inner=""): return S(C(*s_(*pts), t=.42), LEAF, st, sw, (0, 0), LEAF, inner + L("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % sum(s_(*vein), ()), LEAFS, 2.8))
def cape(p):
    """a coat of four leaves under a rolled collar; the leaves swing with the lag"""
    def side(q):
        a = p.lag * (.5 if q else -.5) + 5 * p.mouth
        outer = around(S("M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f L%.1f,%.1fZ" % sum(s_((490, 1120), (390, 1200), (325, 1290), (322, 1386), (400, 1402), (500, 1380), (600, 1350), (640, 1160)), ()), LEAF, LEAFD, 5.5, (0, 0), LEAF,
                         F(C(*s_((440, 1120), (520, 1210), (660, 1200), (660, 1100))), LEAFS) + F(C(*s_((560, 1190), (480, 1300), (470, 1420), (640, 1420), (640, 1190))), LEAFS) + L("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % sum(s_((376, 1328), (450, 1220), (560, 1170)), ()), LEAFS, 2.8)), *s_((560, 1130))[0], a)
        front = around(S("M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1fZ" % sum(s_((650, 1170), (530, 1270), (480, 1390), (519, 1498), (640, 1450), (800, 1440), (853, 1260), (820, 1210), (740, 1180), (650, 1170)), ()), LEAF, LEAFD, 5.5, (0, 0), LEAF,
                         F(C(*s_((600, 1200), (760, 1230), (784, 1320), (720, 1430), (900, 1420), (900, 1180), (700, 1130))), LEAFS) + L("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % sum(s_((556, 1436), (620, 1300), (735, 1215)), ()), LEAFS, 2.8)), *s_((700, 1180))[0], a * .7)
        coll = S(C(*s_((474, 1008), (424, 1030), (424, 1095), (490, 1142), (640, 1178), (760, 1218), (846, 1262), (842, 1205), (740, 1148), (620, 1112), (520, 1070)), t=.45), LEAF, LEAFD, 5.5, (0, 0), LEAF,
                 F(C(*s_((490, 1040), (540, 1110), (650, 1150), (790, 1200), (850, 1240), (850, 1170), (700, 1100), (540, 1040))), LEAFL) + F(C(*s_((400, 1010), (440, 1040), (450, 1100), (560, 1170), (420, 1160))), LEAFS))
        return outer, front, coll
    l, r = side(False), side(True); return "".join(l[i] + g(r[i], flip=True) for i in range(3))

def shroom(p):
    egg_ = C(*s_((853, 832), (1080, 850), (1205, 930), (1228, 1100), (1180, 1330), (1040, 1440), (853, 1455), (666, 1440), (526, 1330), (478, 1100), (501, 930), (626, 850)))
    s = around(shroomcap(), *NECK, p.lag * .45)
    s += S(egg_, "#fbe7c0", BLK, 7, (0, 0), "#fbe7c0", F(R(-70, -46, 140, 50, 0), "#8d4f2a") + F(P(*s_((700, 1480), (853, 1340), (1010, 1480), (1200, 1480), (1200, 1220), (500, 1220), (500, 1480))), "#69341f"))
    s += S(C(*s_((853, 862), (1050, 872), (1150, 925), (1186, 1020), (1150, 1120), (1040, 1158), (853, 1165), (666, 1158), (556, 1120), (520, 1020), (556, 925), (656, 872))), BLK2, BLK, 5, (0, 0), BLK2)
    s += around(L("M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % sum(s_((498, 888), (690, 780), (1010, 780), (1218, 902)), ()), "#7f4530", 5.6), *NECK, p.lag * .45)
    s += face(p, s_((0, 1000))[0][1], 0, slant=7, h=9, sock=None, col=YEL, gap=7, w=28)
    s += cape(p)
    x, y = s_((850, 1251))[0]; s += S(R(x - 7, y - 7, 14, 14, 3), "#ffc02f", "#7a3f08", 4.5, (-2, -2), "#e8981f", F(R(x - 4.5, y - 4.5, 5, 5, 1.5), "#ffeb9c"))
    if p.mouth > 0:                                                 # shouts over the collar, below the nose
        h = 5 + 11 * p.mouth; s += S(E(0, -53 + h * .3, 12, h), "#7c2f36", BLK, 5, (0, 0), "#7c2f36", F(E(0, -53 + h * 1.1, 8, h * .5), "#ff7d86"))
    return s + g(S(C(*s_((853, 1066), (900, 1082), (904, 1122), (880, 1160), (853, 1166), (824, 1160), (802, 1122), (806, 1082))), "#fbb52b", "#7a3f08", 4.6, (-2.5, -2.5), "#d98f1c"), 0, -4 * p.mouth)

h_ = at(1420, 1235, k_)      # the staff, measured from the hand
def twigleaf(x0, y0, x1, y1, w):
    (a, b), (c, d) = h_((x0, y0), (x1, y1)); n = math.dist((a, b), (c, d)); u = f"M0,0 C{n * .25:.1f},{-w:.1f} {n * .7:.1f},{-w:.1f} {n:.1f},0 C{n * .7:.1f},{w:.1f} {n * .25:.1f},{w:.1f} 0,0Z"
    return g(S(u, "#74b33a", "#254713", 4, (0, -2.5), "#4f8a2b") + L(f"M2,0 H{n * .55:.1f}", "#254713", 2), a, b, 1, math.degrees(math.atan2(d - b, c - a)))
STAFF = C(*h_((1318, 1520), (1365, 1330), (1408, 1125), (1448, 950), (1460, 840), (1446, 765), (1462, 742), (1488, 752), (1488, 640), (1466, 560), (1404, 470), (1390, 390), (1412, 315), (1470, 272), (1530, 236), (1562, 256), (1545, 290), (1480, 330), (1456, 390), (1472, 460), (1520, 520), (1560, 548), (1640, 512), (1696, 450), (1702, 380), (1656, 290), (1632, 225), (1664, 198), (1692, 226), (1704, 290), (1760, 350), (1774, 420), (1748, 500), (1680, 570), (1608, 626), (1572, 740), (1548, 868), (1578, 862), (1574, 900), (1530, 965), (1498, 1080), (1450, 1310), (1406, 1525), (1370, 1552)), t=.5)
def staff(p):
    ln = lambda *q, c=WDS, w=2.4: L("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % sum(h_(*q), ()), c, w)
    grain = (ln((1520, 780), (1500, 900), (1450, 1060)) + ln((1540, 1000), (1500, 1100), (1475, 1200), w=6) + ln((1430, 1330), (1400, 1430), (1385, 1540), w=6) + ln((1370, 1420), (1350, 1480), (1345, 1520)) + ln((1506, 660), (1522, 700), (1510, 750))
             + ln((1745, 400), (1740, 500), (1600, 600), w=5) + ln((1420, 360), (1420, 460), (1490, 540)) + ln((1430, 340), (1470, 300), (1530, 262), c=WDL, w=5) + ln((1655, 230), (1670, 290), (1715, 350), c=WDL, w=4) + ln((1476, 800), (1480, 880), (1462, 960), c=WDL, w=4))
    x, y = h_((1577, 415))[0]
    glow_ = (F(star(8, 40, 19, cx=x, cy=y), "#ffe98a", .85 * p.smear) if p.smear else "")
    orb = S(E(x, y, 12), "#ffc72e", "#a85c12", 4.5, (-3, -3), "#f09a1e", F(E(x - 3.6, y - 4.8, 3.6, 3), "#fff8dc") + F(E(x + 4.6, y + 6, 2, 1.7), "#fff0c0"))
    lv = twigleaf(1610, 645, 1772, 676, 9) + twigleaf(1762, 478, 1862, 442, 6.5) + twigleaf(1722, 306, 1790, 200, 7.5)
    return glow_ + lv + S(STAFF, WD, WDD, 5, (0, 0), WD, grain) + twigleaf(1455, 752, 1358, 652, 8) + orb


# ================================================================== shared with mire_sand.py and bosses.py; the boss himself is in bosses.py
def xy(*q, m): return " ".join("%.1f,%.1f" % r for r in m(*q))
def sym(s): return s + g(s, flip=True)
def mallet():
    s = S(R(-13, -150, 26, 252, 9), "#a9693a", "#43210f", 9, (-6, 0), "#7d4324") + S("M-93,-228 Q0,-254 93,-228 Q104,-178 93,-130 Q0,-104 -93,-130 Q-104,-178 -93,-228Z", "#b06e38", "#43210f", 10, (-4, -20), "#8a4e28",
          inner="".join(L(d, c, w) for d, c, w in (("M-40,-214 Q0,-222 36,-212", "#8a4e28", 4), ("M-30,-190 H20", "#8a4e28", 5), ("M-6,-168 Q20,-164 44,-170", "#8a4e28", 4), ("M-40,-148 H-8", "#8a4e28", 4), ("M10,-198 H46", "#cc8b4b", 5), ("M-86,-206 V-190", "#cc8b4b", 5))))
    return s + "".join(S(R(x - 14, -248, 28, 137, 6), "#8fa3bd", "#2f3b52", 8, (0, 0), "#8fa3bd", F(R(x - 14, -160, 28, 60, 0), "#667893") + F(R(x - 8, -238, 16, 18, 3), "#b9c9dc")) for x in (-62, 62))
