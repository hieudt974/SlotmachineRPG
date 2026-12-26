"""Takes of the app icon and the splash picture, for choosing. Nothing here goes into the game.
python brand_lab.py OUTDIR [icons,splash,logo] [filter]      icons 1024 x 1024, splashes 1080 x 2400
"""
import sys
from PIL import ImageFont
import vista
from vista import *
import heroes, foes, icons as Q, rig, weapons, crest

FONT = HERE / "font/ToonFont-Black.ttf"
def unit(n, p=None, x=0, y=0, k=1, flip=False, rot=0, **over):
    u = heroes.H.get(n) or foes.H[n]; return g(draw({**u, "noshadow": 1, **over}, p or Pose()), x, y, k, rot, flip)
def burst(x, y, a, b, n=16, r=2600, w=.5, a0=0, box=None):
    box = box or R(0, 0, 1080, 2400, 0); q = math.tau / n
    return F(box, a) + clip(box, "".join(F(P((x, y), (x + r * math.cos(a0 + i * q), y + r * math.sin(a0 + i * q)), (x + r * math.cos(a0 + (i + w) * q), y + r * math.sin(a0 + (i + w) * q))), b) for i in range(n)))
def coin(x, y, k=1, rot=0, sq=1): return f'<g transform="translate({x} {y}) rotate({rot}) scale({k * sq:.3f} {k})">' + S(E(0, 0, 44), GOLD, GOLD_D, 9, (-6, -7)) + L(E(0, 0, 30), "#e2952a", 5) + S(star(5, 21, 10), GOLD_L, GOLD_D, 5, (-2, -3)) + "</g>"
def dust(x, y, k=1, c="#fff8ea", st="#b9a184"): return g(S(cloud(62, 40, 9), c, st, 8, (-8, -10), dark(c, .88)), x, y, k)
def speed(pts, c="#ffffff", a=.8): return "".join(F(P((x, y), (x + l, y - w), (x + l * 1.02, y + w)), c, a) for x, y, l, w in pts)


# ------------------------------------------------------------------ logo, about 900 x 470 around (0, 0)
_n = [0]
def grad(*stops):
    """flat bands from top to bottom of a letter"""
    _n[0] += 1; i = f"lg{_n[0]}"; o, last = "", 0
    for c, to in stops: o += f'<stop offset="{last}" stop-color="{c}"/><stop offset="{to}" stop-color="{c}"/>'; last = to
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">{o}</linearGradient>', f"url(#{i})"
def word(s, size, cx, y, arc=0, sp=0, tilt=0):
    """letters on an arch: (letter, x, y, turn)"""
    f = ImageFont.truetype(str(FONT), 400); ws = [f.getlength(c) * size / 400 + sp for c in s]; W = sum(ws); x = cx - W / 2; out = []
    for c, w in zip(s, ws): t = (x + w / 2 - cx) / (W / 2); out.append((c, x + w / 2, y + arc * t * t, tilt * t, w)); x += w
    return out
def glyph(c, x, y, rot, size, fill, st=None, sw=0, dy=0):
    a = f' stroke="{st}" stroke-width="{sw}" stroke-linejoin="round"' if st else ""
    return f'<text transform="translate({x:.1f} {y + dy:.1f}) rotate({rot:.1f})" text-anchor="middle" font-family="ToonFont" font-weight="900" font-size="{size}" fill="{fill}"{a}>{c}</text>'
def reel_o(layer, w=212, h=226):
    """the O of SLOT is the machine: a window with a 7 and a lever"""
    fr = R(-w / 2, -h / 2, w, h, 74); arm = f"M{w / 2 - 6},16 C{w / 2 + 40},10 {w / 2 + 30},-60 {w / 2 + 40},-128"; bx, by = w / 2 + 42, -150
    if layer < 2:
        c, q = (("#ffffff", 50), (INK, 28))[layer]; o = ""
        for dy in ((0, 9, 18) if layer else (0, 20)): o += g(L(fr, c, q) + F(fr, c) + L(arm, c, q + 22) + F(E(bx, by, 40 + q / 2), c), 0, dy)
        return o
    s = L(arm, "#8a96b8", 24) + L(arm, "#e4edf7", 13) + S(E(bx, by, 40), "#ff4a4a", None, 0, (-7, -8), "#c4232c") + F(E(bx - 13, by - 14, 11, 8, ), "#fff", .9)
    s += S(fr, GOLD, None, 0, (0, -12), "#e2852a", inner=F(R(-w / 2 + 16, -h / 2 + 10, w - 32, 22, 11), "#fff0a8")) + S(R(-64, -78, 128, 156, 30), "#fffaf0", "#6b2410", 13, (0, 0), inner=F(R(-70, -84, 140, 30, 0), "#d8cdbc") + F(R(-70, 56, 140, 30, 0), "#d8cdbc"))
    return s + T(0, 50, "7", 142, "#f0303a", st="#6b0d18", sw=15, drop=False)
def logo(x=0, y=0, k=1, rot=0):
    up = word("SLOT", 280, -22, -18, 0, 4); lo = word("BATTLER", 192, 0, 196, 24, 4, 5); s = ""
    # the machine is wider than the letter it replaces
    fix = []; add = {0: -26, 1: -22, 2: 8, 3: 78}
    for i, (c, px, py, r_, w) in enumerate(up): fix.append((c, px + add[i], py + (0, -8, 0, 4)[i], (-6, -2, 0, 5)[i], 280))
    allg = [(q, 0) for q in fix] + [((c, px, py, r_, 192), 1) for c, px, py, r_, w in lo]
    d1, gold = grad(("#fff2a0", .36), ("#ffcb3a", .74), ("#f79a26", 1)); d2, red = grad(("#ff9a86", .36), ("#f5414a", .74), ("#cf2036", 1)); ox, oy = fix[2][1], fix[2][2] - 104
    for lay, (c, sw) in enumerate((("#ffffff", 84), (INK, 58))):
        for (ch, px, py, r_, sz), low in allg:
            if ch == "O": s += g(reel_o(lay), ox, oy); continue
            for dy in ((0, 9, 18) if lay else (0, 20)): s += glyph(ch, px, py, r_, sz, c, c, sw, dy)
    for (ch, px, py, r_, sz), low in allg:
        s += g(reel_o(2), ox, oy) if ch == "O" else glyph(ch, px, py, r_, sz, "#8c1024" if low else "#a34a10", "#8c1024" if low else "#a34a10", 21 if low else 27) + glyph(ch, px, py, r_, sz, red if low else gold, red if low else gold, 7 if low else 13)
    return g(d1 + d2 + s, x, y, k, rot)


# ------------------------------------------------------------------ icons
BOX = R(0, 0, 1024, 1024, 0)
def back(a, b, c=None, n=16, x=512, y=560): return burst(x, y, a, b, n, 1200, .5, .1, BOX) + (F(E(x, y, 420), c, .5) if c else "")
def seven(x, y, size, rot=0, col="#f0303a", st="#6b0d18"): return T(x, y, "7", size, col, rot, st=st, sw=size * .13, drop=False)
def icon_a():
    """the knight right in front of the camera, shouting"""
    p = Pose(eye="mad", mouth=1, lean=-5, lag=-6, R=(16, -16, 2), L=(8, 26, 0))
    return back("#2f8df0", "#55b4ff", "#bfeaff") + unit("knight_f1", p, 490, 1050, 5.5)
def icon_b():
    """knight and slot machine are one: the eyes are two reels, the 7 is between them"""
    return icon_b_back() + icon_b_front()
def icon_b_back(glow_="#ffb36a"): return back("#e2303c", "#f5524a", glow_, 14)
def icon_b_front():
    s = ""
    arm = "M846,640 C930,640 930,560 926,330"
    s += L(arm, INK, 74) + L(arm, STEEL_S, 36) + L("M846,634 C920,634 922,560 918,330", STEEL_L, 14) + S(E(922, 268, 82), "#ffd23f", INK, 26, (-14, -16), "#e2952a") + F(E(894, 238, 24, 17), "#fff", .95)
    s += g(crest.plume("#ff9330", "#7c2d0c", sw=6.6), 512, 112, 3.1)      # grows out of the holder on the crest
    s += F(R(168, 560, 688, 420, 200), INK) + S(R(176, 520, 672, 440, 190), SKIN, INK, 30, (-18, -22), "#e2a06a")
    s += S(E(512, 862, 104, 74), "#7c2030", INK, 22, (0, 0), inner=F(R(390, 780, 250, 42, 0), "#fff") + F(E(512, 930, 74, 40), "#ff7d86"))
    s += S("M150,560 C150,290 300,130 512,130 C724,130 874,290 874,560Z", STEEL, INK, 30, (-34, -20), STEEL_S, inner=F("M250,470 C260,330 330,240 420,206 C370,300 350,380 350,480Z", "#f3f8ff"))
    s += g(crest.holder(GOLD, INK, 6.8), 512, 100, 3.8) + S(P((462, 128), (562, 128), (572, 470), (452, 470)), GOLD, INK, 26, (-20, 0), "#e2952a")
    s += S(R(112, 438, 800, 342, 74), GOLD, INK, 30, (0, -22), "#d97f22", inner=F(R(150, 454, 724, 24, 12), "#fff0a8"))
    for i, x in enumerate((166, 402, 638)):
        w = 220; s += S(R(x, 508, w, 208, 34), "#fffaf0", "#6b2410", 18, (0, 0), inner=F(R(x, 500, w, 36, 0), "#dccfb8") + F(R(x, 688, w, 36, 0), "#dccfb8"))
    e = P((28, 552), (196, 604), (186, 664), (120, 690), (54, 664))
    for f in (False, True): s += g(S("M36,556 L190,612 C196,664 160,690 118,684 C70,678 40,630 36,556Z", INK, INK, 12, (0, 0)) + F("M62,592 L172,632 C168,660 146,668 122,662 C90,656 70,630 62,592Z", "#ffd23f"), 1024 - 166 if f else 166, 0, 1, 0, f)
    s += seven(512, 688, 214)
    for x in (142, 882): s += "".join(F(E(x, y, 11), "#fff6c0") for y in (540, 610, 680))
    return g(s, 512 * .1, 1000 * .1, .9)      # room for the plume above the helmet
ZIG = [(566, -40), (470, 210), (590, 330), (452, 560), (566, 690), (450, 1070)]
def icon_c():
    """half hero, half boss, a lightning between them"""
    l = "M-40,-40 " + " ".join(f"L{x},{y}" for x, y in ZIG) + " L-40,1070Z"; r = "M1070,-40 " + " ".join(f"L{x},{y}" for x, y in ZIG) + " L1070,1070Z"
    kn = unit("knight_f1", Pose(eye="mad", mouth=1), 500, 1100, 6.2, R=None, L=None, hc=None); bo = unit("thorn_boar", Pose(eye="mad", mouth=1), 500, 1380, 2.6)
    s = clip(l, back("#1f6fe0", "#3f95ff", "#a8e0ff") + kn) + clip(r, back("#a81430", "#d42a3a", "#ff9a5a") + bo)
    z = "M" + " L".join(f"{x},{y}" for x, y in ZIG); return s + L(z, INK, 74) + L(z, "#ffc21f", 44) + L(z, "#fffbe0", 18)
def bulbs(x0, y0, x1, y1, n, r=17):
    pts = [(x0 + (x1 - x0) * i / n, y) for i in range(n + 1) for y in (y0, y1)] + [(x, y0 + (y1 - y0) * i / n) for i in range(1, n) for x in (x0, x1)]
    return "".join(F(E(x, y, r + 6), GOLD_D) + F(E(x, y, r), "#fff3b0" if (i // 2) % 2 else "#ffc93a") + F(E(x - r * .3, y - r * .3, r * .3), "#fff") for i, (x, y) in enumerate(pts))
def icon_d():
    """the icon is a reel of the machine and the knight jumps out of it"""
    s = F(BOX, "#c7303c") + L(R(18, 18, 988, 988, 90), "#ff7a6a", 16) + bulbs(66, 66, 958, 958, 8) + S(R(118, 118, 788, 788, 70), "#7a4bc2", INK, 26, (0, 0), inner=burst(512, 560, "#6a35c0", "#8f5ae6", 16, 1200, .5, .1, R(118, 118, 788, 788, 70)) + F(E(512, 580, 330), "#d9b0ff", .45)) + L(R(118, 118, 788, 788, 70), GOLD, 12)
    p = Pose(eye="mad", mouth=1, lean=6, lag=-10, R=(8, -40, -6), L=(-4, 4, -8), fL=(-14, -6, 34), fR=(14, -22, -26))
    return s + coin(160, 838, 1.5, -20) + unit("knight_f1", p, 490, 920, 4.05) + coin(884, 842, 1.25, 16)
def icon_e():
    """the Jester has a jackpot in his eyes"""
    s = back("#149a78", "#1fbf8f", "#c8ffd8", 14)
    f = S(C((0, -32), (44, -22), (56, 18), (36, 66), (0, 84), (-36, 66), (-56, 18), (-44, -22)), "#fffaf4", INK, 7, (-6, -7), "#d8d4ec") + F(E(-43, 40, 8, 6), "#ff9cb0") + F(E(43, 40, 8, 6), "#ff9cb0")
    for q in (-1, 1): f += S(R(q * 23 - 18, -10, 36, 42, 10), "#ffffff", GOLD_D, 9, (0, 0)) + L(R(q * 23 - 18, -10, 36, 42, 10), GOLD, 4.4) + seven(q * 23, 25, 37)
    f += S(E(0, 32, 9, 8), RED, RED_D, 5, (-2, -3))
    f += S("M-34,43 Q0,55 34,43 C34,73 14,75 0,75 C-14,75 -34,73 -34,43Z", "#7c2030", "#3a1020", 6, (0, 0), inner=F("M-42,39 Q0,57 42,39 V51 Q0,65 -42,51Z", "#fff") + F(E(0, 79, 15, 10), "#ff7d86"))
    return s + coin(130, 812, 1.7, -18) + coin(900, 830, 1.45, 14) + g(f + g(heroes.jester(Pose(lag=4)), 0, 92, .98), 512, 520, 5.3)
ICONS = dict(icon_1_knight=icon_a, icon_2_slot_knight=icon_b, icon_3_versus=icon_c, icon_4_out_of_reel=icon_d, icon_5_jester=icon_e)


# ------------------------------------------------------------------ splashes, 1080 x 2400; what matters stays inside rows 240..2160
def scene(k, y=0, sun=(430, 165), sk=2):
    """sky of a camp, 540 units wide"""
    a, b, h1, h2 = SKY[k]; return F(R(0, 0, 1080, 2400, 0), b) + g(sky(k, sun), 0, y, sk)
def run(i, lean=12, mouth=1, eye="mad", R=(10, -30, 10), L=(-12, -14, -8), up=30):
    f = [(-20, -8, 40), (20, -up, -28)]; f = f if i % 2 == 0 else [(-24, -up, 46), (18, -4, -10)]; return Pose(y=-14, lean=lean, lag=-16, eye=eye, mouth=mouth, R=R, L=L, fL=f[0], fR=f[1], sx=.98, sy=1.04, clip="walk")
def splash_a():
    """down the hill with a shout"""
    s = burst(760, 760, "#3fb4f6", "#5cc4fb", 18, 2600) + F(E(760, 760, 470), "#c9f2ff", .4)
    s += "".join(g(cloudp(0, 0, 3.6), x, y, k) for x, y, k in ((90, 700, 1), (980, 610, .9), (520, 905, .8), (1010, 1010, 1.05), (30, 1010, .8)))
    s += S(C((-60, 1240), (200, 1120), (480, 1180), (760, 1060), (1140, 1120), (1140, 2500), (-60, 2500), t=.8), "#a8dca0", "#6aa86a", 7, (0, 10)) + g(haze(a_meadow(), "#dff5ee", .08), 830, 1120, 1.55)
    s += S(C((-60, 1250), (160, 1200), (460, 1240), (800, 1140), (1140, 1200), (1140, 2500), (-60, 2500), t=.8), "#8fd07a", "#4f9350", 8, (0, 12))
    s += "".join(g(tree(c, 100, fr), x, y, k) for x, y, k, c, fr in ((40, 1300, .8, "#57ad55", None), (1010, 1260, .72, "#e4564c", None), (560, 1270, .55, "#57ad55", "#ffb340"), (470, 1262, .5, "#6fc05b", None)))
    s += S(P((-60, 1390), (1140, 1890), (1140, 2500), (-60, 2500)), "#7cc84e", "#3f8038", 9, (0, 14), "#a5e06f") + S(P((-60, 1480), (1140, 2010), (1140, 2500), (-60, 2500)), "#6fbd45", None, 0, (0, 0)) + "".join(g(tuft("#4f9a38"), x, y, 1.9, 20) for x, y in ((90, 1700), (240, 1980), (420, 2200), (120, 2250), (700, 2260), (960, 2200), (900, 2080))) + "".join(g(flower(c), x, y, 2.4) for x, y, c in ((170, 2120, "#ff8ac0"), (560, 2290, "#fff3c0"), (330, 2310, "#ff8ac0"), (840, 2300, "#fff3c0"), (60, 1900, "#fff3c0")))
    s += "".join(dust(x, y, k) for x, y, k in ((40, 1420, 1), (120, 1500, 1.3), (30, 1560, 1.2), (250, 1580, 1.1), (330, 1700, 1.3), (210, 1690, 1), (450, 1810, 1.1)))
    s += coin(110, 1010, 1.25, -18) + coin(560, 985, 1, 12, .7) + coin(975, 1330, 1.15, 20) + coin(150, 1850, 1.7, -14)
    s += unit("tink_f1", run(1, 10, R=(4, -44, -10)), 165, 1420, 1.95) + unit("mage_f1", run(0, 10, R=(0, -24, -26)), 430, 1440, 1.95) + unit("axe_f1", run(1, 12, R=(6, -40, -6)), 250, 1760, 2.35) + unit("bow_f1", run(0, 10, R=(8, -8, 4)), 800, 1640, 2.1)
    s += "".join(dust(x, y, k) for x, y, k in ((330, 2110, 1.3), (230, 2060, 1.1), (430, 2180, 1.4), (150, 2130, 1)))
    return s + unit("knight_f1", run(0, 9, R=(8, -36, -8), L=(-6, 4, -6)), 590, 2190, 3.5) + logo(530, 460, .98, -3)
def sweat(x, y, k=1, rot=0): return g(S("M0,-26 C10,-8 18,2 18,12 C18,24 8,30 0,30 C-8,30 -18,24 -18,12 C-18,2 -10,-8 0,-26Z", "#8fe4ff", "#1a5a8c", 6, (-3, -4)), x, y, k, rot)
def splash_b():
    """RUN: the dragon is awake"""
    s = burst(540, 1010, "#4a1f6e", "#5f2a86", 18, 2600) + F(E(540, 1000, 760), "#a8325a", .5) + F(E(540, 1000, 600), "#ea5a3a", .55) + F(E(540, 1010, 440), "#ffb03f", .6)
    s += S(P((-40, 1700), (-40, 1240), (120, 1010), (210, 1090), (330, 900), (480, 1700)), "#6a2450", "#3a1238", 8, (-10, 0)) + S(P((600, 1700), (770, 930), (860, 1060), (960, 960), (1130, 1240), (1130, 1700)), "#6a2450", "#3a1238", 8, (-10, 0))
    rn = random.Random(4); s += "".join(F(E(rn.uniform(20, 1060), rn.uniform(620, 1560), rn.uniform(4, 11)), rn.choice(["#ffd23f", "#ff8a2b", "#fff0a0"]), .9) for _ in range(46))
    s += unit("rock_cinderjaw", rig.Pose(eye="mad", mouth=1, L=(-26, -96, 0), R=(26, -96, 0), lean=0), 540, 1700, 2.1)
    s += S(C((-60, 1560), (240, 1520), (540, 1560), (840, 1520), (1140, 1560), (1140, 2500), (-60, 2500), t=.8), "#d9774c", "#7a2c20", 10, (0, 14), "#f0a070")
    d = P((420, 1548), (660, 1548), (1150, 2420), (-70, 2420)); s += F(d, "#8a3a28") + F(P((436, 1552), (644, 1552), (1090, 2420), (-10, 2420)), "#f4c090")
    s += g(rock("#a84a34"), 70, 1700, 1.5) + g(rock("#a84a34"), 1010, 1680, 1.4) + g(crystal("#ff9b3d"), 960, 1860, 1.35) + g(crystal("#a56be0"), 60, 1900, 1.5)
    s += "".join(dust(x, y, k, "#ffe3c4", "#a8623c") for x, y, k in ((330, 1770, .8), (560, 1740, .7), (760, 1770, .8), (180, 1990, 1.1), (900, 2000, 1.1), (540, 2050, 1)))
    w = lambda i, l=0, **k: run(i, l, 1, "wow", **{**dict(R=(6, -66, 10), L=(-6, -66, -10)), **k})
    s += unit("bow_f1", w(1, 6), 300, 1815, 1.85) + unit("tink_f1", w(0, -6, R=(10, -40, 40)), 770, 1825, 1.85, True)
    s += unit("mage_f1", w(0, -7), 215, 2180, 2.35, True) + unit("axe_f1", w(1, 7), 845, 2180, 2.35)
    return s + unit("knight_f1", w(0, -4, R=(10, -40, 20), L=(-6, -34, 0)), 530, 2325, 3) + "".join(sweat(x, y, k, q) for x, y, k, q in ((262, 1800, 1.5, -50), (225, 1870, 1.2, -70), (330, 1940, 1.3, -40), (770, 1905, 1.5, 45), (815, 1965, 1.2, 65), (70, 2010, 1.3, -55), (1015, 1990, 1.4, 50), (1040, 2065, 1.1, 70))) + logo(525, 455, .98, -3)
def machine():
    """640 x 900, the feet at (0, 0)"""
    s = F(E(0, 0, 400, 46), "#1b1040", .4) + S(R(-330, -120, 660, 120, 34), "#8f1c2c", INK, 18, (0, -16)) + S(C((-300, -60), (-310, -640), (-250, -820), (0, -900), (250, -820), (310, -640), (300, -60), t=.6), "#e2303c", INK, 20, (-24, -12), inner=F(C((-262, -120), (-270, -640), (-220, -790), (0, -858), (-180, -760), (-226, -600), (-220, -120)), "#ff7a6a"))
    s += g(lever_big(), 336, -420)
    s += S(R(-262, -690, 524, 300, 40), GOLD, INK, 16, (0, -14), inner=F(R(-240, -680, 480, 16, 8), "#fff0a8")) + bulbs(-236, -664, 236, -416, 8, 9)
    for x, c in ((-212, "7"), (-68, "7"), (76, "7")): s += S(R(x, -642, 136, 204, 20), "#fffaf0", "#6b2410", 11, (0, 0), inner=F(R(x, -650, 136, 40, 0), "#dccfb8") + F(R(x, -466, 136, 40, 0), "#dccfb8")) + seven(x + 68, -482, 168)
    return s + S(R(-216, -350, 432, 270, 60), "#3a1230", INK, 16, (0, 0), inner=F(E(0, -80, 210, 170), "#ff9b3d") + F(E(0, -60, 150, 120), "#ffe173")) + L(R(-216, -350, 432, 270, 60), GOLD, 8)
def lever_big(): return S(R(-30, -70, 60, 170, 22), "#a3b2de", INK, 16, (-10, 0)) + L("M8,0 C70,-30 84,-120 86,-250", INK, 44) + L("M8,0 C70,-30 84,-120 86,-250", STEEL_L, 20) + S(E(86, -290, 58), "#ffd23f", INK, 16, (-10, -12), "#e2952a") + F(E(66, -312, 16, 11), "#fff")
def splash_c():
    """JACKPOT: the machine throws out heroes"""
    s = burst(540, 1330, "#5a2ab8", "#7440d8", 20, 2600) + F(E(540, 1330, 680), "#a060f0", .5) + F(E(540, 1330, 500), "#ff8ad0", .45)
    s += S(C((-60, 1990), (270, 1950), (540, 1940), (810, 1950), (1140, 1990), (1140, 2500), (-60, 2500), t=.8), "#4a2298", "#241050", 10, (0, 16), "#7a50d8")
    s += g(machine(), 540, 1990, 1.06) + g(Q.JOKERFACE("n", True), 540, 960, 2.15)
    rn = random.Random(11)
    for i in range(20):
        x, y = [(80, 800), (210, 900), (330, 780), (70, 1010), (190, 1090), (90, 1210), (200, 1300), (60, 1390), (740, 790), (870, 880), (1000, 790), (830, 1020), (1010, 1030), (900, 1150), (1010, 1420), (120, 1500), (290, 990), (770, 930), (960, 930), (40, 1120)][i % 20]; s += coin(x + rn.randint(-20, 20), y + rn.randint(-20, 20), rn.uniform(.6, 1.15), rn.uniform(-40, 40), rn.uniform(.5, 1))
    fly = lambda l, **k: Pose(lean=l, eye="mad", mouth=1, lag=-14, **{**dict(R=(8, -44, 6), L=(-8, -30, -10), fL=(-12, -10, 40), fR=(14, -16, -30)), **k})
    s += unit("blade_f1", fly(12), 150, 1475, 1.6, True) + unit("bow_f1", fly(10, R=(6, -8, -10)), 950, 1690, 1.65)
    s += "".join(coin(x, y, k, r, q) for x, y, k, r, q in ((90, 2230, 1.5, -10, 1), (250, 2280, 1.3, 14, 1), (420, 2300, 1.4, -6, 1), (650, 2305, 1.35, 12, 1), (840, 2280, 1.45, -14, 1), (1000, 2230, 1.5, 9, 1), (160, 2330, 1.5, 9, 1), (340, 2370, 1.5, -9, 1), (540, 2360, 1.6, 0, 1), (740, 2370, 1.5, 12, 1), (930, 2335, 1.5, -4, 1)))
    s += unit("mage_f1", fly(-9), 215, 2100, 2.4, True) + unit("axe_f1", fly(11, R=(4, -36, 0)), 850, 2110, 2.45)
    return s + unit("knight_f1", fly(6, R=(10, -44, 14)), 525, 2210, 3.1) + logo(525, 455, .98, -3)
def splash_d():
    """two sides, the logo is where they crash into each other"""
    top = P((-20, -20), (1100, -20), (1100, 1090), (-20, 1420)); bot = P((-20, 1420), (1100, 1090), (1100, 2420), (-20, 2420))
    s = clip(top, burst(560, 700, "#8f1236", "#b01c3e", 18, 2600) + F(E(560, 640, 560), "#ff5a3a", .4)) + clip(bot, burst(480, 1840, "#1f6fe0", "#3a8df5", 18, 2600) + F(E(480, 1800, 560), "#a8e8ff", .4))
    pb = lambda **k: Pose(eye="mad", mouth=1, **k)
    t = unit("howl_moonfang", pb(), 190, 700, 1.2) + unit("rock_cinderjaw", pb(R=(10, -40, 0), L=(-10, -40, 0)), 530, 800, 1.35) + unit("fort_king", pb(), 905, 680, 1.2) + unit("mire_gnash", pb(), 235, 1130, 1.4) + unit("thorn_boar", pb(R=(6, -20, 0)), 815, 1090, 1.45)
    s += clip(top, t); s += L("M-20,1420 L1100,1090", INK, 60) + L("M-20,1420 L1100,1090", "#ffc21f", 34) + L("M-20,1420 L1100,1090", "#fffbe0", 12)
    fly = lambda l, **k: run(0, l, **k)
    s += unit("bow_f1", fly(8, R=(6, -8, -14)), 170, 1880, 1.9) + unit("mage_f1", fly(8), 900, 1800, 2.05) + unit("blade_f1", fly(10), 860, 2230, 2.3) + unit("axe_f1", fly(8, R=(4, -40, -4)), 235, 2250, 2.45) + unit("knight_f1", fly(10, R=(10, -46, 10), L=(-4, 0, 0)), 530, 2150, 3.2)
    s += "".join(g(spark(0, 0, r, "#fff6c0", None), x, y) for x, y, r in ((80, 1200, 46), (1010, 1330, 52), (960, 1000, 30), (130, 1560, 32)))
    return s + g(S(star(16, 640, 420), "#fff0a0", "#c2551a", 16, (0, 0)), 540, 1270, .82, -8, sy=.52) + logo(525, 1225, .9, -8)
SPLASH = dict(splash_1_charge=splash_a, splash_2_run=splash_b, splash_3_jackpot=splash_c, splash_4_versus=splash_d)

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); part = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else {"icons", "splash", "logo"}; flt = sys.argv[3] if len(sys.argv) > 3 else ""
    todo = [(n, f, 1024, 1024) for n, f in ICONS.items() if "icons" in part] + [(n, f, 1080, 2400) for n, f in SPLASH.items() if "splash" in part] + ([("logo", lambda: logo(540, 300, 1), 1080, 640)] if "logo" in part else [])
    todo = [t for t in todo if any(q in t[0] for q in flt.split(","))]; cells = [(f(), w, h) for n, f, w, h in todo]
    with ThreadPoolExecutor(5) as ex:      # one Chrome per picture, all at the same time
        for (n, *_), (im,) in zip(todo, ex.map(lambda c: render([c]), cells)): save(im if n == "logo" else im.convert("RGB"), out / f"{n}.png"); print(n)
