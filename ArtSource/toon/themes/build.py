"""Pictures of the theme concepts, drafts for Concept/Themes_v01; nothing here goes into the game.
python -m themes.build OUTDIR [garden,mafia] [scene,lineup,sprites]      run from ArtSource/toon; scene = 1080 x 1920, laid out like the battle screen of today"""
import sys, pathlib, random
from kit import *
from kit import _shot
from .tkit import svg
from . import garden as GA, mafia as MA
OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(exist_ok=True)
WHO = sys.argv[2].split(",") if len(sys.argv) > 2 else ["garden", "mafia"]; WHAT = sys.argv[3].split(",") if len(sys.argv) > 3 else ["scene", "lineup", "sprites"]
W, H, LINE_, CREAMY = 1080, 1920, "#1a1c3c", "#fff4dc"
rr = lambda x, y, w, h, r, c, op=None: F(R(x, y, w, h, r), c, op)
sha = lambda rx, ry, x=0, y=2, a=.22: F(E(x, y, rx, ry), "#1b1a3a", a)
def img(path, x, y, w, h): return f'<image href="{(ART / path).as_uri()}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
def ic(n, cx, cy, s): return img(f"Icons/Field/{n}.png" if (ART / f"Icons/Field/{n}.png").exists() else f"Icons/{n}.png", cx - s / 2, cy - s / 2, s, s)
def tx(x, y, s, size, c="#fff", an="middle", sw=None): return T(x, y + size * .36, s, size, c, 0, LINE_, size * .26 if sw is None else sw, an)
def btn(c, x, y, w, h, r=30): return rr(x, y, w, h, r, INK) + rr(x + 8, y + 8, w - 16, h - 16, r - 7, dark(c, .66)) + rr(x + 8, y + 8, w - 16, h - 29, r - 7, c) + rr(x + 18, y + 14, w - 36, 8, 4, lite(c, .6))
def pill(x, y, w, h=56): return rr(x, y, w, h, h / 2, INK) + rr(x + 5, y + 5, w - 10, h - 10, h / 2 - 5, "#262c56")
def hud(wave, left, hy=1862):
    s = '<linearGradient id="sh" x2="0" y2="1"><stop offset="0" stop-color="#262c56" stop-opacity=".34"/><stop offset="1" stop-color="#262c56" stop-opacity="0"/></linearGradient><rect width="1080" height="160" fill="url(#sh)"/>'
    s += btn("#3f9bf5", 20, 22, 100, 100) + ic("pause", 70, 68, 52) + tx(500, 72, wave, 58, CREAMY)
    s += pill(748, 44, 166) + ic("gold", 754, 72, 68) + tx(892, 72, "1250", 38, CREAMY, "end", 0) + pill(952, 44, 108) + ic("essence", 958, 72, 64) + tx(1040, 72, "7", 38, CREAMY, "end", 0)
    s += rr(428, hy - 38, 224, 76, 38, "#000", .6) + "".join(ic("heart", 474 + i * 66, hy, 62) for i in range(3))
    return s + rr(16, H - 90, 132, 64, 32, "#000", .6) + ic("skull", 52, H - 58, 50) + tx(106, H - 58, left, 40, CREAMY, sw=0) + btn("#ffb52e", 934, H - 138, 126, 112) + tx(997, H - 86, "x2", 52)


_n = [0]
def soft(x, y, r, c, a=.5): _n[0] += 1; return f'<radialGradient id="so{_n[0]}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient><circle cx="{x}" cy="{y}" r="{r}" fill="url(#so{_n[0]})"/>'


# ------------------------------------------------------------------ units on the field
_top = {}
def tops(figs):
    """height of every figure above its feet, measured on a small render"""
    ims = render([(g(svg(f), 90, 150, .15), 180, 160) for f in figs.values()])
    for k, im in zip(figs, ims): _top[k] = (150 - im.getchannel("A").getbbox()[1]) / .15
def place(figs, units, k0):
    """units: key, x, y (feet), hp 0..1, lean, flip, scale; drawn from far to near"""
    under, s = "", ""
    for key, x, y, hp, lean, flip, k in sorted(units, key=lambda u: u[2]):
        foe = key.startswith("-"); k *= k0; rx = 185 * k * (1.45 if k > k0 * 1.5 else 1)
        under += L(E(x, y - 4, rx + 6, rx * .38 + 2), "#ff5a5a" if foe else "#6fe0ff", 5, .85) + F(E(x, y - 4, rx, rx * .34), "#1b1a3a", .24)
        s += g(svg(figs[key]), x, y, k, lean, flip); w = 150 if k > k0 * 1.5 else 84
        t = y - _top[key] * k - 20; s += f'<!--bar-->' + rr(x - w / 2, t, w, 16, 5, LINE_) + rr(x - w / 2 + 4, t + 4, (w - 8) * hp, 8, 3, "#f0504a" if foe else "#6fd84a")
    return under + s
def slash(x, y, r, a, c="#ffffff", flip=False): return g(F("M-100,20 C-80,-70 40,-110 110,-30 C40,-66 -40,-40 -100,20Z", c, .95), x, y, r / 100, a, flip)
def hit(x, y, r, c="#fff3a0"): return g(S(star(8, r, r * .5), "#ffffff", c, r * .16, (0, 0)), x, y, 1, 12)
def dmg(x, y, t, size=46, c="#fff"): return tx(x, y, t, size, c)
def trail(x0, y0, x1, y1, w, c, a=.5):
    d = math.dist((x0, y0), (x1, y1)); nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2; return F(P((x0, y0), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny)), c, a)


# ------------------------------------------------------------------ Mad Garden
def lumps(bs, col):
    d = "".join(E(*b) for b in bs); st = dark(col, .36)
    return L(d, st, 17) + clip(d, F(d, dark(col, .8, -.012)) + "".join(F(E(x - r * .13, y - r * .17, r * .93), col) for x, y, r in bs) + g(F(E(0, 0, 18, 10), lite(col, .4)), bs[-1][0] - bs[-1][2] * .4, bs[-1][1] - bs[-1][2] * .5, 1, -28))
def bush(c, k=1): return g(sha(70, 15) + lumps(((44, -28, 34), (-46, -28, 35), (0, -50, 42)), c), 0, 0, k)
def sunflower(k=1): return g(sha(30, 9) + L("M0,0 Q-8,-60 0,-124", "#235c2c", 22) + L("M0,0 Q-8,-60 0,-124", "#4fa344", 11) + S("M0,-34 C-26,-70 -60,-60 -66,-44 C-44,-24 -20,-22 0,-34Z", "#5cb544", None, 7) + S(cloud(46, 44, 11, 0, -152, .62), "#ffc93e", "#7a4310", 8, (-5, -6)) + S(E(0, -152, 25, 24), "#8a5232", "#4a2415", 7, (-4, -4)), 0, 0, k)
def cabbage(c="#9ad25f"): return sha(40, 11) + S(cloud(42, 28, 8, 0, -20), dark(c, .84), dark(c, .34), 8) + S(E(0, -28, 25, 21), c, dark(c, .34), 7, (-4, -5), inner=L("M0,-46 V-12 M0,-26 L-14,-36 M0,-26 L14,-36", lite(c, .5), 5))
def carrot(): return sha(24, 7) + "".join(S(C((0, 0), (b * .4 - 11, -34), (b, -64), (b * .4 + 11, -34)), c, None, 7, (-3, -3)) for b, c in ((-34, "#4fa344"), (34, "#4fa344"), (0, "#6cc257"))) + S(E(0, -2, 19, 13), "#ff9330", None, 7, (-3, -4))
def pumpkin(): return sha(50, 13) + S("M-12,-52 Q-10,-76 8,-80 L18,-66 Q8,-62 10,-50Z", "#5a9a3e", None, 7) + S(cloud(46, 28, 7, 0, -26), "#ff9a35", None, 9, (-7, -8), inner=L("M-18,-56 Q-34,-26 -18,4 M18,-56 Q34,-26 18,4", "#dd7424", 7))
def grave(): return sha(56, 14) + S("M-44,2 V-70 C-44,-112 44,-112 44,-70 V2Z", "#a9b1c6", "#3a3d58", 9, inner=L("M-20,-66 H20 M-20,-46 H20", "#7a829e", 8))
def mound(hand="#9cc46a"): return F(E(0, 0, 74, 22), "#1b1a3a", .16) + (S(C((-13, 0), (-16, -56), (-40, -78), (-28, -94), (-10, -82), (0, -106), (14, -84), (34, -92), (30, -66), (14, -50), (14, 0)), hand, None, 8, (-5, -5)) if hand else "") + S(cloud(58, 20, 9, 0, -4), "#8a5a3a", None, 8, (-6, -7))
def tuft(x, y, c): return g(L("M-14,0 Q-16,-14 -22,-22 M0,0 V-28 M14,0 Q16,-14 22,-22", c, 7), x, y)
def bed(x, y, w, h): return rr(x + 4, y + 10, w, h, 30, "#1b1a3a", .16) + S(R(x, y, w, h, 30), "#9a653f", "#4a2a1a", 10, (0, -10), inner="".join(rr(x + 20, y + 44 + i * 92, w - 40, 12, 6, "#7d4e30") for i in range(int(h // 92) + 1)))
def picket(x, w=62, h=178, c="#fff6e4"): return S(P((x, 1704), (x + w / 2, 1666), (x + w, 1704), (x + w, 1704 + h), (x, 1704 + h)), c, "#5b4a55", 9, (-7, -6))
def garden_scene():
    A = "#a5d46c"; s = rr(0, 0, W, H, 0, A) + "".join(F(P((130, y + 60), (950, y - 20), (950, y + 90), (130, y + 170)), "#97c95f") for y in range(-120, 1760, 220))      # a mown lawn
    s += F("M0,0 H128 C150,300 104,600 134,900 S108,1500 130,1800 H0Z", "#7db552") + F("M1080,0 H952 C930,300 976,600 946,900 S972,1500 950,1800 H1080Z", "#7db552")
    rnd = random.Random(4); s += "".join(tuft(rnd.randint(170, 910), rnd.randint(200, 1640), "#82b850") for _ in range(20))
    s += "".join(g(F(E(7, 0, 6), c) + F(E(-7, 0, 6), c) + F(E(0, 7, 6), c) + F(E(0, -7, 6), c) + F(E(0, 0, 5), "#ffb52e"), x, y, 1.25) for x, y, c in ((196, 560, "#fff"), (880, 420, "#ffd0e4"), (870, 1190, "#fff"), (204, 1320, "#ffd0e4"), (300, 240, "#fff"), (760, 1610, "#fff")))
    s += bed(-60, 990, 166, 480) + bed(972, 560, 170, 500)
    pr = [(60, 260, bush("#4fae62", 1.15)), (28, 470, grave()), (66, 640, bush("#7cc866")), (44, 880, sunflower(1.05)), (92, 930, sunflower(.8)), (50, 1090, cabbage()), (50, 1182, cabbage("#c98adf")), (50, 1276, cabbage()), (50, 1368, cabbage("#c98adf")), (50, 1452, cabbage()), (62, 1640, bush("#4fae62", 1.1)),
          (1040, 250, bush("#7cc866", 1.1)), (1022, 440, sunflower(1)), (1036, 660, carrot()), (1036, 752, carrot()), (1036, 844, carrot()), (1036, 936, carrot()), (1036, 1030, carrot()), (1030, 1250, pumpkin()), (1052, 1420, bush("#4fae62", 1.15)), (1010, 1620, sunflower(.9)), (330, 330, mound("#8cc3a5")), (850, 716, mound("#9a8cc4")), (236, 800, mound(None))]
    s += "".join(g(q, x, y) for x, y, q in sorted(pr, key=lambda p: p[1]))
    figs = {f"s{n}": GA.sharkmelon(n) for n in (1, 2, 3)} | {f"c{n}": GA.corncluck(n) for n in (1, 2, 3)} | {f"k{n}": GA.skunion(n) for n in (1, 2, 3)} | {"b": GA.broccolamb(), "-g": GA.gnombie(), "-s": GA.snoozer(), "-p": GA.postie(), "-m": GA.mower()}
    tops(figs); gas = "".join(F(cloud(rx, ry, 9, x, y), c, a) for x, y, rx, ry, c, a in ((770, 838, 150, 80, "#a6e04a", .5), (740, 800, 96, 56, "#c8f27a", .55), (840, 822, 70, 44, "#c8f27a", .5)))
    U = [("s3", 420, 1080, .82, 8, False, 1.22), ("s1", 640, 1140, .5, -8, True, 1.0), ("s2", 246, 1190, .66, 6, False, 1.1), ("c3", 380, 1480, 1, 0, False, 1.14), ("c1", 210, 1530, 1, 0, False, .94), ("k2", 800, 1330, .9, 4, False, 1.08), ("b", 590, 1440, 1, 0, False, 1.0), ("c2", 800, 1560, 1, 0, False, 1.02),
         ("-m", 540, 650, .74, 6, False, 1.95), ("-g", 480, 836, .4, -8, False, .84), ("-g", 700, 1000, .55, 10, True, .84), ("-s", 250, 990, .5, 8, False, 1.0), ("-s", 780, 880, .3, 0, False, 1.0), ("-g", 880, 960, .8, 0, False, .84), ("-g", 330, 600, 1, 0, False, .84), ("-p", 860, 560, 1, 0, True, 1.0), ("-g", 250, 440, 1, 0, True, .84), ("-s", 720, 370, 1, 0, True, 1.0), ("-p", 420, 330, 1, 0, False, 1.0), ("-g", 880, 330, 1, 0, False, .84)]
    s += place(figs, U, .25) + gas
    fx = Fig_puffs([(496, 1236, 26), (548, 1000, 28), (590, 806, 30), (268, 1300, 24), (930, 1210, 24), (936, 1070, 26)])
    s += trail(470, 1345, 588, 820, 34, "#fff3d2", .55) + trail(284, 1352, 268, 1308, 26, "#fff3d2", .5) + trail(900, 1440, 936, 1080, 28, "#fff3d2", .5) + fx + hit(486, 600, 48) + hit(330, 1010, 40)
    s += slash(400, 930, 104, -14) + slash(690, 1036, 84, 160) + dmg(640, 596, "386", 66, "#ffe14a") + dmg(196, 786, "142", 46) + dmg(700, 872, "58", 40, "#c8ff5a") + dmg(884, 822, "58", 40, "#c8ff5a") + tx(650, 1286, "+45", 40, "#8dff7a")
    # the doctor behind his fence; the gate is where the wall gate of today is
    s += g(sha(0, 0) + svg(GA.doctor()), 540, 1772, .37)
    s += rr(0, 1806, W, 120, 0, "#8cc25a") + "".join(picket(x) for x in range(-20, 330, 70)) + "".join(picket(x) for x in range(724, 1100, 70))
    s += "".join(S(R(x, y, w, 26, 8), "#efdcc0", "#5b4a55", 8, (0, -6)) for x, w in ((-20, 380), (720, 400)) for y in (1748, 1820))
    s += "".join(S(R(x, 1640, 54, 270, 14), "#d9574a", "#5a1a22", 10, (-9, 0)) + S(E(x + 27, 1636, 34, 26), "#ffc53a", "#6b3a10", 9, (-5, -6)) for x in (346, 680))
    s += S(R(402, 1744, 276, 200, 14), "#c98a4c", "#4a2a1a", 10, (0, -10), inner=L("M471,1740 V1940 M540,1740 V1940 M609,1740 V1940", "#a9662f", 7))
    return s + hud("Wave 5/15", "12")
def Fig_puffs(ps):
    from enemies.ekit import Fig; from .tkit import puff
    f = Fig("fx", "fx", GA.INK)
    for x, y, r in ps: puff(f, 0, 0, 100); q = "".join(f.o); f.o.clear(); f.parts.append((q, x, y, r))
    return "".join(g(q, x, y, r / 100) for q, x, y, r in [p for p in f.parts if isinstance(p, tuple)])


# ------------------------------------------------------------------ Nine Lives
def lampost(k=1, flip=False): return g(sha(34, 10) + soft(48, -196, 110, "#ffd98a", .75) + S(R(-9, -216, 18, 218, 6), "#4a4568", "#1d1830", 8, (-4, 0)) + S(R(-9, -226, 70, 16, 7), "#4a4568", "#1d1830", 8, (0, -4)) + S(E(48, -196, 24, 24), "#ffe08a", "#5a3410", 8, (-4, -5)) + S(R(-20, -16, 40, 18, 6), "#4a4568", "#1d1830", 8, (0, -5)), 0, 0, k, 0, flip)
def hydrant(): return sha(36, 10) + S("M-24,0 V-62 C-24,-90 24,-90 24,-62 V0Z", "#e2364a", None, 9) + S(R(-38, -52, 76, 20, 9), "#e2364a", None, 8, (0, -5)) + S(E(0, -42, 13), "#ffc53a", None, 7, (-2, -3))
def trash(lid=True): return sha(46, 12) + S("M-38,-86 L38,-86 L32,2 Q0,12 -32,2Z", "#8d95b4", "#2a2a48", 9, (-9, 0), inner=L("M-14,-86 V6 M14,-86 V6", "#6d7598", 7)) + S(E(0, -88, 45, 16), "#a9b1cc", "#2a2a48", 9, (0, -5)) + (S(R(-12, -114, 24, 16, 6), "#a9b1cc", "#2a2a48", 7, (0, -4)) if lid else "")
def car(c="#d8303f", k=1):       # parked, nose to the viewer
    st = "#2a1530"; return g(sha(112, 26) + "".join(S(R(x, -44, 40, 54, 12), "#3a3450", st, 9, (-4, -4)) for x in (-92, 52)) + S("M-66,-120 C-60,-172 60,-172 66,-120 L78,-96 H-78Z", lite(c, .1), st, 10) + S("M-50,-122 C-46,-152 46,-152 50,-122Z", "#9fd8ee", st, 8, (-6, -6)) + S("M-104,-90 C-104,-124 104,-124 104,-90 V-26 C104,-14 -104,-14 -104,-26Z", c, st, 10, (0, -13)) + S(R(-44, -88, 88, 42, 12), "#d5dbe8", st, 8, (0, -5), inner=L("M-22,-88 V-46 M0,-88 V-46 M22,-88 V-46", "#7f88a6", 7)) + "".join(S(E(x, -68, 19), "#ffe9a0", st, 8, (-3, -4)) for x in (-74, 74)) + S(R(-112, -38, 224, 20, 10), "#d5dbe8", st, 8, (0, -5)), 0, 0, k)
def chips(c="#e2364a", n=3): return sha(36, 10) + "".join(S(E(0, -8 - i * 15, 32, 17), q, INK, 7, (0, -6), inner=L(E(0, -13 - i * 15, 17, 8), "#fff4e4", 5)) for i, q in zip(range(n), (c, "#3d3650", c, "#ffc53a")))
def die(rot=0): return g(sha(34, 9, 0, 20) + S(R(-28, -28, 56, 56, 14), "#fff4e4", INK, 8, (-5, -6), inner="".join(F(E(x, y, 6), "#e2364a") for x, y in ((-13, -13), (13, 13), (0, 0), (13, -13), (-13, 13)))), 0, 0, 1, rot)
def manhole(open_=False): return S(E(0, 0, 70, 30), "#6a6390", "#2d2848", 9, (0, -5), inner=L("M-44,-8 H44 M-52,4 H52", "#524c76", 7)) if not open_ else S(E(0, 0, 74, 32), "#241c3c", "#2d2848", 12, (0, 0), inner=F(E(0, 14, 60, 20), "#5fd07a", .5)) + g(S(E(0, 0, 66, 28), "#6a6390", "#2d2848", 9, (0, -6)), 104, 14, 1, 14)
def neon(t, c, w=150, k=1): return g(sha(30, 9) + S(R(-9, -120, 18, 122, 5), "#4a4568", "#1d1830", 8, (-4, 0)) + soft(0, -164, w * .9, c, .6) + S(R(-w / 2, -210, w, 92, 22), "#352d55", "#1d1830", 9, (0, -6)) + L(R(-w / 2 + 13, -197, w - 26, 66, 13), c, 6) + T(0, -151, t, 38, "#fff", 0, dark(c, .6), 8, drop=False), 0, 0, k)
def mafia_scene():
    RO = "#9087b8"; s = rr(0, 0, W, H, 0, RO); s += "".join(F(E(x, y, rx, ry), "#877dae") for x, y, rx, ry in ((400, 520, 260, 80), (760, 980, 220, 74), (300, 1330, 210, 70), (720, 260, 200, 60)))
    s += "".join(rr(526, y, 28, 96, 8, "#c9c1e2", .75) for y in range(-20, 1240, 190))
    for x0, x1, e in ((0, 118, 1), (962, 1080, -1)):
        s += rr(x0, 0, x1 - x0, H, 0, "#c2b6d6") + "".join(rr(x0, y, x1 - x0, 6, 0, "#ab9dc4") for y in range(30, 1720, 120)); ex = x1 if e > 0 else x0
        s += rr(ex - 13, 0, 26, H, 0, "#4b4270") + rr(ex - 7, 0, 14, H, 0, "#dcd2ea")
    s += S(P((404, 1360), (676, 1360), (712, 1760), (368, 1760)), "#d8303f", "#4a1024", 10, (0, 0), inner=L("M426,1350 L394,1770 M654,1350 L686,1770", "#ffc53a", 12)) + "".join(rr(x, y, 90, 11, 5, "#7a70a2") for x, y in ((220, 300), (800, 720), (190, 900), (830, 1240), (240, 1600)))
    s += "".join(g(manhole(o), x, y) for x, y, o in ((330, 300, True), (800, 520, True), (250, 1420, False)))
    s += "".join(g(q, x, y, k, r) for x, y, k, r, q in ((190, 1180, .8, 14, die(0)), (900, 1130, .8, -12, die(0)), (884, 1660, .9, 0, chips("#2f9c95", 2))))
    pr = [(40, 330, car("#3f7fd0", .92)), (54, 540, trash()), (58, 740, lampost(1)), (46, 900, hydrant()), (30, 1130, car("#e0a32e", .92)), (46, 1330, trash()), (58, 1560, lampost(1)), (46, 1650, chips("#e2364a", 4)),
          (1028, 400, lampost(1, True)), (1030, 560, trash()), (1046, 800, car("#d8303f", .92)), (1032, 960, hydrant()), (1012, 1290, neon("BAR", "#ff6fb0", 124)), (1036, 1420, trash()), (1028, 1650, lampost(1, True))]
    s += "".join(g(q, x, y) for x, y, q in sorted(pr, key=lambda p: p[1]))
    figs = {f"t{n}": MA.tony(n) for n in (1, 2, 3)} | {f"w{n}": MA.tommy(n) for n in (1, 2, 3)} | {f"l{n}": MA.lady(n) for n in (1, 2, 3)} | {"u": MA.lucky(), "-p": MA.pipe_rat(), "-r": MA.racer_rat(), "-s": MA.safe_rat(), "-c": MA.cheese()}
    tops(figs)
    U = [("t3", 430, 1090, .8, 8, False, 1.2), ("t1", 690, 1130, .55, -7, True, 1.0), ("t2", 250, 1210, .7, 6, False, 1.08), ("w3", 360, 1500, 1, 0, False, 1.1), ("w1", 830, 1570, 1, 0, False, .94), ("l2", 780, 1350, .92, 3, False, 1.04), ("u", 570, 1420, 1, 0, False, 1.0), ("w2", 210, 1620, 1, 0, False, 1.0), ("l1", 640, 1600, 1, 0, False, .94),
         ("-c", 560, 660, .7, 5, False, 1.75), ("-p", 480, 846, .35, -8, False, .94), ("-p", 740, 990, .5, 10, True, .94), ("-r", 250, 1000, .5, 6, False, 1.0), ("-s", 830, 860, .7, 0, False, 1.04), ("-p", 300, 760, .8, 0, True, .94), ("-r", 850, 640, 1, 0, True, 1.0), ("-p", 330, 400, 1, 0, False, .94), ("-s", 740, 380, 1, 0, False, 1.04), ("-r", 480, 330, 1, 0, True, 1.0), ("-p", 230, 560, 1, 0, False, .94), ("-p", 880, 330, 1, 0, True, .94)]
    s += place(figs, U, .25)
    bullet = lambda x, y, a: g(rr(-9, -26, 18, 40, 9, "#6b3a10") + rr(-5, -22, 10, 32, 5, "#ffe173"), x, y, 1, a)
    flash = lambda x, y, a, k=1: g(S(star(7, 40, 19), "#fff3a0", "#ff9330", 9, (0, 0)), x, y, k, a)
    tracer = lambda x, y, a: g(F(P((0, 120), (-7, 14), (7, 14)), "#ffe8a0", .7), x, y, 1, a) + bullet(x, y, a)
    s += flash(462, 1346, 10, .8) + flash(258, 1346, -8, .8) + flash(286, 1540, 30, .7) + flash(888, 1500, 30, .7) + tracer(536, 1130, 14) + tracer(912, 1300, 4) + tracer(926, 1050, 4)
    from enemies.ekit import Fig
    def cardfly(st, x, y, a, x0, y0): f = Fig("c", "c", MA.INK); MA.card(f, 0, st); return trail(x0, y0, x, y, 40, "#fff4e4", .5) + g("".join(f.o), x, y + 30, .3, a)
    s += cardfly("H", 800, 1080, 24, 836, 1240) + cardfly("S", 640, 800, -30, 800, 1230) + hit(628, 740, 50) + hit(338, 1030, 40)
    s += slash(440, 940, 108, -14) + slash(720, 1026, 88, 160) + dmg(690, 560, "412", 66, "#ffe14a") + dmg(196, 806, "136", 46) + dmg(918, 706, "24", 40) + tx(500, 1240, "+60", 40, "#8dff7a")
    s += "".join(g(ic("gold", 0, 0, 40), x, y) for x, y in ((520, 1290), (630, 1236), (462, 1216)))
    # the club
    wall = "#a8283f"; s += rr(0, 1716, W, 220, 0, INK) + rr(0, 1726, W, 200, 0, wall) + "".join(rr(x, 1790 + 40 * (i % 2), 60, 22, 7, "#8c1f35") for i, x in enumerate(list(range(170, 400, 92)) + list(range(700, 930, 92))))
    s += S(R(-20, 1694, 1120, 44, 10), "#ffc53a", "#6b3a10", 10, (0, -10)) + "".join(F(E(x, 1716, 9), "#fff6d0") for x in range(24, 1080, 43))
    s += S("M388,1930 V1748 C388,1650 692,1650 692,1748 V1930Z", "#ffc53a", "#6b3a10", 11, (-8, -8)) + S("M424,1930 V1762 C424,1700 656,1700 656,1762 V1930Z", "#5a2f4a", INK, 9, (0, -6), inner=L("M540,1690 V1930", INK, 9) + "".join(F(E(x, 1850, 9), "#ffc53a") for x in (518, 562)))
    s += S(R(352, 1614, 376, 92, 26), "#352d55", "#1d1830", 11, (0, -8)) + L(R(368, 1630, 344, 60, 16), "#ff6fb0", 6) + T(540, 1675, "NINE LIVES", 44, "#fff", 0, "#a82a6c", 9, drop=False)
    for x in (222, 858): s += S(P((x - 44, 1760), (x + 44, 1760), (x + 44, 1860), (x, 1888), (x - 44, 1860)), "#3d3650", INK, 9, (-6, -6)) + g(S("M0,-34 L26,0 L0,34 L-26,0Z" if x < 540 else "M0,30 C-46,-4 -24,-36 0,-14 C24,-36 46,-4 0,30Z", "#e2364a", INK, 7, (-3, -4)), x, 1812) + S(R(x - 56, 1746, 112, 22, 10), "#ffc53a", "#6b3a10", 7, (0, -5))
    return s + hud("Wave 5/15", "12", 1872)


# ------------------------------------------------------------------ line-up sheet
def vt(x, y, s, size, c="#fff", an="middle", w=700): return f'<text x="{x}" y="{y}" text-anchor="{an}" font-family="Segoe UI" font-weight="{w}" font-size="{size}" fill="{c}">{s}</text>'
INFO = {"garden": dict(mod=GA, bg="#8fc65c", row="#a5d46c", foe="#8f86b8", ink="#23351c", title="THEME 1: VƯỜN THÍ NGHIỆM", sub="Bác học điên lai thực vật với động vật để giữ vườn khỏi zombie",
        t=["Dưa hấu + cá mập: đứng trước, cắn", "Ngô + gà: bắn bỏng từ xa", "Hành + chồn hôi: xịt khí cả vùng", "Súp lơ + cừu: tưới nước hồi máu"], ft=["Đông, chạy bầy", "Mộng du, đập gối", "Ném báo từ xa", "BOSS: búa máy cắt cỏ"], h="PHE TA: SINH VẬT LAI", e="PHE ĐỊCH: ZOMBIE XÂM LẤN"),
        "mafia": dict(mod=MA, bg="#6f659c", row="#8379b0", foe="#4d7f86", ink="#ffffff", title="THEME 3: THẾ GIỚI NGẦM", sub="Băng mèo giữ sòng bạc trước băng chuột cống",
        t=["Bảo kê: đứng trước, gậy bóng chày", "Tay súng: bắn liên thanh từ xa", "Cao thủ bài: phi bài nảy mục tiêu", "Mèo thần tài: hồi máu, rải vàng"], ft=["Đông, cờ lê", "Khiên lốp xe, cờ đua", "Mặc két sắt, rất trâu", "BOSS: trùm phô mai"], h="PHE TA: BĂNG MÈO", e="PHE ĐỊCH: BĂNG CHUỘT")}
def lineup(key):
    q = INFO[key]; m = q["mod"]; W2, H2 = 2200, 2120; k = .56; s = rr(0, 0, W2, H2, 0, q["bg"]) + vt(60, 92, q["title"], 62, q["ink"], "start", 900) + vt(60, 142, q["sub"], 32, q["ink"], "start", 500)
    s += vt(60, 218, q["h"], 34, q["ink"], "start", 800); y0 = 240
    lv = lambda x, y, t: rr(x - 50, y, 100, 42, 21, LINE_, .85) + vt(x, y + 31, t, 27, "#ffe173", w=800)
    for i, (fn, name, c) in enumerate(m.HEROES[:3]):
        x = 40 + i * 720; s += rr(x, y0, 680, 1040, 40, q["row"]) + vt(x + 340, y0 + 60, name, 42, q["ink"], w=900) + vt(x + 340, y0 + 102, q["t"][i], 27, q["ink"], w=600)
        for n, (px, py, kk) in enumerate(((160, 452, .34), (486, 452, .375), (340, 962, .54)), 1): s += F(E(x + px, y0 + py - 4, 200 * kk, 46 * kk), "#1b1a3a", .2) + g(svg(fn(n)), x + px, y0 + py, kk) + lv(x + px, y0 + py + 18, f"LV {(1, 5, 10)[n - 1]}")
    y1 = 1310; fn, name, _ = m.HEROES[3]
    s += rr(40, y1 + 58, 440, 720, 40, q["row"]) + vt(260, y1 + 120, name, 40, q["ink"], w=900) + vt(260, y1 + 160, q["t"][3], 25, q["ink"], w=600) + F(E(260, y1 + 636, 110, 26), "#1b1a3a", .2) + g(svg(fn()), 246, y1 + 640, .5) + lv(260, y1 + 666, "LV 1")
    s += vt(520, y1 + 38, q["e"], 34, q["ink"], "start", 800) + rr(520, y1 + 58, 1640, 720, 40, q["foe"])
    for i, (fn, name) in enumerate(m.FOES): x = (680, 985, 1310, 1800)[i]; kk = (.4, .42, .43, .56)[i]; s += F(E(x, y1 + 636, 210 * kk, 50 * kk), "#1b1a3a", .24) + g(svg(fn()), x - (20 if i == 3 else 0), y1 + 640, kk) + vt(x, y1 + 698, name, 34, "#fff", w=900) + vt(x, y1 + 738, q["ft"][i], 26, "#fff", w=500)
    return s, W2, H2


def one(j):
    kind, key = j; n = f"th_{key}_{kind}"
    if kind == "scene": _shot((n, W, H, (garden_scene if key == "garden" else mafia_scene)(), TMP / f"{n}.png")).convert("RGB").save(OUT / f"{key}_battle.png")
    elif kind == "lineup": s, w, h = lineup(key); _shot((n, w, h, s, TMP / f"{n}.png")).convert("RGB").save(OUT / f"{key}_characters.png")
    else:
        m = INFO[key]["mod"]; fs = [(f"{fn.__name__}_lv{(1, 5, 10)[i - 1]}", fn(i)) for fn, _, c in m.HEROES for i in range(1, c + 1)] + [(fn.__name__, fn()) for fn, _ in m.FOES] + ([("doctor", GA.doctor())] if key == "garden" else [])
        for (name, _), im in zip(fs, render([(g(svg(f), 700, 1060), 1400, 1120) for _, f in fs])):
            assert im.getchannel("A").getbbox()[0] > 0 and im.getchannel("A").getbbox()[2] < 1400 and im.getchannel("A").getbbox()[1] > 0, ("cut off", name)
            save(im, OUT / "sprites" / key / f"{name}.png")
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, [(a, b) for a in WHAT for b in WHO]))
    print("done", OUT)
