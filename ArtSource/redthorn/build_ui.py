"""UI kit, slot machine, icons, cards, skill icons, projectiles: python build_ui.py
1 art px = 3 canvas units (Art.UI_PPU = 100/3); world props use the same 80/3 px per unit as the units."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from forge import Forge, INK, RAMP, rgb, shifted, dilate, catmull
from rig import sword, dagger, axe, spear, bow, staff

ART = os.path.join(HERE, "..", "..", "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art")
R = RAMP
P = lambda *a: [(a[i], a[i + 1]) for i in range(0, len(a), 2)]


def save(c, folder, name):
    d = os.path.join(ART, folder)
    os.makedirs(d, exist_ok=True)
    (c.image() if isinstance(c, Forge) else Image.fromarray(c)).save(os.path.join(d, name + ".png"))


# ================================================================ nine-slice kit
def rr(w, h, x0, y0, x1, y1, r):
    yy, xx = np.mgrid[0:h, 0:w]
    m = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    dx = np.maximum(np.maximum(x0 + r - 1 - xx, xx - (x1 - r)), 0)
    dy = np.maximum(np.maximum(y0 + r - 1 - yy, yy - (y1 - r)), 0)
    return m & (dx * dx + dy * dy <= (r - .4) ** 2 if r > 0 else True)


def layers(w, h, spec):
    a = np.zeros((h, w, 4), np.uint8)
    for x0, y0, x1, y1, r, c, *k in spec:
        m = rr(w, h, x0, y0, x1 if x1 > 0 else w + x1, y1 if y1 > 0 else h + y1, r)
        if k: a[m, :3] = (a[m, :3] * (1 - k[0]) + np.array(rgb(c)) * k[0]).astype(np.uint8); a[m, 3] = 255
        else: a[m] = (*rgb(c), 255)
    return a


def button(col):
    d, b, l = R[col]
    return layers(24, 24, [(0, 0, 24, 24, 5, INK), (2, 2, 22, 22, 3, d), (2, 2, 22, 18, 3, b), (4, 2, 20, 4, 1, l), (3, 3, 5, 5, 0, l)])


def kit():
    for n, c in (("blue", "blue"), ("green", "leaf"), ("red", "red"), ("yellow", "ochre"), ("grey", "iron")): save(button(c), "UI", "btn_" + n)
    def studs(a, c="gold"):
        h, w = a.shape[:2]
        for x, y in ((4, 4), (w - 7, 4), (4, h - 7), (w - 7, h - 7)):
            a[y - 1:y + 4, x - 1:x + 4, :3] = rgb(INK); a[y:y + 3, x:x + 3, :3] = rgb(R[c][1]); a[y, x, :3] = rgb(R[c][2]); a[y + 2, x:x + 3, :3] = rgb(R[c][0])
        return a
    save(studs(layers(28, 28, [(0, 0, 28, 28, 5, INK), (2, 2, 26, 26, 3, "#3d4870"), (2, 24, 26, 26, 0, "#2c3558"), (4, 4, 24, 24, 2, "#1d223c"), (5, 5, 23, 23, 1, "#262d4d")])), "UI", "panel_dark")
    save(layers(24, 24, [(0, 0, 24, 24, 4, "#10131f"), (2, 2, 22, 22, 2, "#1a1f36"), (2, 4, 22, 22, 2, "#20263f"), (2, 21, 22, 22, 0, "#2f3860")]), "UI", "panel_inset")
    save(layers(24, 24, [(0, 0, 24, 24, 5, INK), (2, 2, 22, 22, 3, R["cream"][0]), (2, 2, 22, 20, 3, R["cream"][2]), (4, 4, 20, 20, 2, R["cream"][1]), (5, 5, 19, 19, 1, "#f6e2b3")]), "UI", "panel_parchment")
    save(studs(layers(28, 28, [(0, 0, 28, 28, 5, INK), (2, 2, 26, 26, 3, R["brown"][0]), (2, 2, 26, 23, 3, R["brown"][1]), (4, 2, 24, 4, 0, R["brown"][2]), (4, 13, 24, 14, 0, R["brown"][0])])), "UI", "panel_wood")
    save(layers(24, 24, [(0, 0, 24, 24, 5, INK), (1, 1, 23, 23, 4, R["steel"][1]), (2, 2, 22, 22, 3, INK), (3, 3, 21, 21, 2, "#1d223c")]), "UI", "tooltip")
    save(layers(12, 12, [(0, 0, 12, 12, 3, INK), (2, 2, 10, 10, 1, "#2c3558"), (2, 2, 10, 4, 0, "#1a1f36")]), "UI", "bar_bg")
    save(layers(24, 24, [(0, 0, 24, 30, 5, INK), (2, 2, 22, 30, 3, "#3d4870"), (4, 4, 20, 30, 2, "#2f3860"), (4, 2, 20, 4, 0, R["gold"][1])]), "UI", "tab_on")
    save(layers(24, 24, [(0, 3, 24, 30, 5, INK), (2, 5, 22, 30, 3, "#262d4d"), (4, 7, 20, 30, 2, "#1d223c")]), "UI", "tab_off")
    save(layers(16, 16, [(0, 0, 16, 16, 8, INK), (2, 2, 14, 14, 6, R["red"][1]), (4, 3, 8, 5, 1, R["red"][2])]), "UI", "badge_red")
    for n, c in (("rare", "sky"), ("epic", "violet"), ("legendary", "gold"), ("common", "steel")):
        d, b, l = R[c]
        a = layers(32, 32, [(0, 0, 32, 32, 5, INK), (2, 2, 30, 30, 3, d), (2, 2, 30, 27, 3, b), (4, 2, 28, 4, 0, l), (5, 5, 27, 27, 2, INK), (6, 6, 26, 26, 1, "#1d223c"), (7, 7, 25, 25, 0, "#262d4d")])
        save(studs(a, "gold" if c != "gold" else "red"), "UI", "card_" + n)
    c = Forge(4, 4); c.px[:] = 255; save(c, "UI", "bar_fill_white")


# ================================================================ slot machine
def slot():
    # symbol cell 48 x 48
    def cell(bg, hi, lo, rim):
        a = layers(48, 48, [(0, 0, 48, 48, 4, rim), (1, 1, 47, 47, 3, lo), (1, 3, 47, 47, 3, bg)])
        yy, xx = np.mgrid[0:48, 0:48]
        a[((xx - 24) ** 2 + (yy - 26) ** 2 < 19 ** 2)] = (*rgb(hi), 255)
        return a
    save(cell("#e7d3a4", "#f4e5c0", "#b59868", "#6b4f3f"), "UI", "slot_cell")
    save(cell("#ffd76e", "#fff0a8", "#d08a2e", "#8c4f22"), "UI", "slot_cell_hit")
    save(cell("#e08a62", "#ffb98a", "#8c2f3d", "#5c1f2d"), "UI", "slot_cell_bomb")
    # frame 166 x 166, window 150 x 150
    N = 166
    a = layers(N, N, [(0, 0, N, N, 9, INK), (2, 2, N - 2, N - 2, 7, R["gold"][0]), (2, 2, N - 2, N - 4, 7, R["gold"][1]), (4, 2, N - 4, 4, 0, R["gold"][2]), (6, 6, N - 6, N - 6, 4, INK)])
    hole = rr(N, N, 8, 8, N - 8, N - 8, 3); a[hole] = 0
    for k in (57, 107):                                            # reel dividers
        a[8:N - 8, k:k + 2] = (*rgb(INK), 255); a[k:k + 2, 8:N - 8] = (*rgb("#6b4f3f"), 255)
    c = Forge(N + 24, N + 24, 12, 12); c.px[12:12 + N, 12:12 + N] = a
    for x in range(22, N - 10, 20):
        for y in (4, N - 4): c.el(x, y, 2, 2, "red" if (x // 20) % 2 else "cream", ol=0, sh=0)
    for x, y in ((5, 5), (N - 5, 5), (5, N - 5), (N - 5, N - 5)): c.el(x, y, 6, 6, "gold", sh=2); c.el(x, y, 2.6, 2.6, "red", ol=1, sh=0)
    c.pg(P(N / 2 - 14, 3, N / 2, -9, N / 2 + 14, 3, N / 2, 10), "gold", sh=2); c.pg(P(N / 2 - 6, 2, N / 2, -4, N / 2 + 6, 2, N / 2, 6), "red", ol=1, sh=1)
    save(c, "UI", "slot_frame")
    # lever 44 x 110
    for n, up in (("slot_lever_up", 1), ("slot_lever_down", 0)):
        c = Forge(44, 110, 22, 104)
        c.pg(P(-13, 2, -13, -40, 13, -40, 13, 2), "iron", sh=3); c.pg(P(-4, -6, -4, -34, 4, -34, 4, -6), "void", ol=1, sh=0)
        for x, y in ((-9, -36), (9, -36), (-9, -3), (9, -3)): c.el(x, y, 1.8, 1.8, "steel", ol=0, sh=0)
        y = -86 if up else -10
        if up: c.st(P(0, -22, 0, y + 4), 6, 6, "steel", sh=2)
        else: c.st(P(0, -24, 2, y), 7, 8, "steel", sh=2)
        c.el(0, y, 11, 11, "red", sh=4); c.del_(None, -4, y - 4, 3, 2.4, R["red"][2])
        save(c, "UI", n)
    # joker symbol
    c = Forge(48, 48, 24, 26)
    c.sp([(-4, -6), (-14, -16), (-21, -10, 1), (-17, 2), (-8, 4)], "violet", sh=2); c.sp([(4, -6), (14, -16), (21, -10, 1), (17, 2), (8, 4)], "red", sh=2)
    c.sp([(-8, 0), (-6, -14), (0, -21, 1), (6, -14), (8, 0)], "gold", sh=2)
    for x, y in ((-21, -9), (21, -9), (0, -21)): c.el(x, y, 2.6, 2.6, "gold", ol=1, sh=1)
    m = c.sp([(-10, -1), (-10, 9), (0, 17), (10, 9), (10, -1), (0, -4)], "white", sh=2)
    c.on(m, [c.ell(-4.4, 4, 2, 3)], INK); c.on(m, [c.ell(4.4, 4, 2, 3)], INK); c.on(m, c.stroke_poly(P(-5, 9.6, 0, 12.4, 5, 9.6), 1.6, 1.6), R["red"][1]); c.del_(m, -8, 8, 1.6, 1.4, R["pink"][2]); c.del_(m, 8, 8, 1.6, 1.4, R["pink"][2])
    save(c, "UI", "slot_joker")
    c = Forge(24, 20, 12, 10); c.pg(P(-10, -5, 0, 7, 10, -5, 4, -5, 4, -8, -4, -8, -4, -5), "cream", sh=2); save(c, "UI", "slot_arrow")   # nudge: points down
    # cabinet 360 x 300
    c = Forge(360, 300, 0, 0)
    a = c.px; a[:] = (*rgb(INK), 255)
    a[3:, :] = (*rgb(R["bark"][1]), 255); a[3:6, :] = (*rgb(R["gold"][2]), 255); a[6:9, :] = (*rgb(R["gold"][1]), 255); a[9:11, :] = (*rgb(R["gold"][0]), 255); a[11:13, :] = (*rgb(INK), 255)
    rng = np.random.default_rng(4)
    for i, x in enumerate(range(0, 360, 30)):                      # planks
        a[13:, x:x + 30] = (*rgb(["#553b3a", "#5d4140", "#4f3736"][(i * 7) % 3]), 255); a[13:, x:x + 2] = (*rgb("#3a2829"), 255); a[13:, x + 2:x + 3] = (*rgb("#6d4d49"), 255)
        for _ in range(3):
            y = int(rng.integers(20, 280)); L = int(rng.integers(14, 40)); xx = x + 8 + int(rng.integers(0, 16)); a[y:y + L, xx:xx + 1] = (*rgb("#46302f"), 255)
    a[234:236] = (*rgb(INK), 255); a[236:238] = (*rgb(R["gold"][1]), 255); a[238:240] = (*rgb(INK), 255); a[240:] = (a[240:] * np.array([.72, .72, .76, 1])).astype(np.uint8)
    for x, y in ((12, 32), (348, 32), (12, 226), (348, 226)): c.el(x, y, 5, 5, "gold", sh=2); c.dst(None, P(x - 2, y, x + 2, y), 1.4, 1.4, R["gold"][0])
    save(c, "Bg", "bg_slot")


# ================================================================ icon motifs (origin = centre, radius about 12)
def coin(c, x=0, y=0, r=10, s="gold", star=True):
    m = c.el(x, y, r, r, s, sh=2); c.on(m, [c.ell(x, y, r * .72)], R[s][0]); c.on(m, [c.ell(x, y, r * .6)], R[s][1])
    if star: starp(c, x, y, r * .5, R[s][2])
    c.del_(m, x - r * .45, y - r * .55, r * .22, r * .16, R[s][2])
def spts(x, y, r, n=5, k=.45, rot=0): return [(x + (r if i % 2 == 0 else r * k) * math.sin(i * math.pi / n + rot), y - (r if i % 2 == 0 else r * k) * math.cos(i * math.pi / n + rot)) for i in range(2 * n)]
def starp(c, x, y, r, col): c.on(None, [spts(x, y, r)], col)
def star(c, x=0, y=0, r=12, col="gold", ol=2): m = c.pg(spts(x, y, r, 5, .5), col, ol=ol, sh=2 if r > 6 else 1); c.del_(m, x - r * .2, y - r * .25, r * .2, r * .2, R[col][2]); return m
def gemi(c, x=0, y=0, s=1.0, col="sky"):
    with c.at(x, y, 0, s, snap=False):
        m = c.pg(P(-6, -9, 6, -9, 11, -3, 0, 10, -11, -3), col, sh=0); d, b, l = R[col]
        c.dpg(m, P(-6, -9, -3, -3, -11, -3), l); c.dpg(m, P(6, -9, 11, -3, 4, -3), d); c.dpg(m, P(4, -3, 11, -3, 0, 10), d); c.dpg(m, P(-3, -3, 4, -3, 0, -9), l)
def heart(c, x=0, y=0, s=1.0, col="red"):
    with c.at(x, y, 0, s, snap=False):
        m = c.sp([(0, -5, 1), (-5, -9), (-11, -5), (-9, 3), (0, 11, 1), (9, 3), (11, -5), (5, -9)], col, sh=3); c.del_(m, -6, -4, 2.4, 1.8, R[col][2]); return m
def shield(c, x=0, y=0, s=1.0, col="blue", trim="steel", cross=None):
    with c.at(x, y, 0, s, snap=False):
        c.sp([(0, -12, 1), (6, -9), (11, -9, 1), (10, 2), (0, 13, 1), (-10, 2), (-11, -9, 1), (-6, -9)], trim, sh=2)
        m = c.sp([(0, -8.6, 1), (5, -6), (8, -6, 1), (7, 1), (0, 9, 1), (-7, 1), (-8, -6, 1), (-5, -6)], col, ol=0, sh=2)
        if cross: c.dst(m, P(0, -9, 0, 10), 3, 3, cross); c.dst(m, P(-9, -1, 9, -1), 3, 3, cross)
        return m
def skull(c, x=0, y=0, s=1.0, col="bone", eye=INK):
    with c.at(x, y, 0, s, snap=False):
        c.pg(P(-5, 4, 5, 4, 5, 10, -5, 10), col, sh=2); m = c.sp([(-10, -1), (-8, -9), (0, -12), (8, -9), (10, -1), (6, 6), (-6, 6)], col, sh=2)
        c.del_(m, -4, 0, 2.8, 3, eye); c.del_(m, 4, 0, 2.8, 3, eye); c.on(m, [P(-1, 5, 0, 2.6, 1, 5)], INK)
        for k in (-2, 2): c.dst(None, P(k, 6.4, k, 9), 1.2, 1.2, INK)
def flame(c, x=0, y=0, s=1.0, a="orange", b="gold", w="#fff1cf"):
    with c.at(x, y, 0, s, snap=False):
        c.sp([(-9, 6), (-9, -3), (-5, -8), (-3, -5), (1, -14, 1), (5, -6), (8, -8, 1), (10, 2), (6, 10), (-5, 11)], a, sh=2)
        c.sp([(-5, 7), (-4, 0), (1, -6, 1), (5, 1), (5, 7), (0, 10)], b, ol=0, sh=0)
        if w: c.sp([(-2, 8), (-1, 3), (1, 0, 1), (3, 5), (2, 9)], w, ol=0, sh=0)
def bolt(c, x=0, y=0, s=1.0, col="gold"):
    with c.at(x, y, 0, s, snap=False): m = c.pg(P(3, -13, -8, 2, -1, 2, -4, 13, 9, -4, 2, -4, 7, -13), col, sh=2); return m
def bomb(c, x=0, y=0, s=1.0, col="coal"):
    with c.at(x, y, 0, s, snap=False):
        c.st(P(4, -7, 7, -12, 12, -11), 2.4, 2, "tan", ol=1, sh=0)
        with c.at(5, -7, -30): c.pg(P(-3.4, -3, 3.4, -3, 3.4, 2, -3.4, 2), "iron", sh=1)
        m = c.el(-1, 2, 10, 10, col, sh=3); c.del_(m, -5, -2, 2.8, 2.2, R[col][2] if col != "coal" else R["steel"][2]); c.on(None, [spts(13, -11, 5, 4, .4)], R["magma"][1]); c.on(None, [spts(13, -11, 3, 4, .4)], "#fff1cf")
def snow(c, x=0, y=0, r=11, col="sky"):
    c.part([q for k in range(3) for q in c.stroke_poly([(x + r * math.cos(k * math.pi / 3 + math.pi / 2), y + r * math.sin(k * math.pi / 3 + math.pi / 2)), (x - r * math.cos(k * math.pi / 3 + math.pi / 2), y - r * math.sin(k * math.pi / 3 + math.pi / 2))], 2.6, 2.6)]
           + [q for k in range(6) for sgn in (-1, 1) for q in c.stroke_poly([(x + r * .55 * math.cos(k * math.pi / 3 + math.pi / 2), y + r * .55 * math.sin(k * math.pi / 3 + math.pi / 2)), (x + r * .9 * math.cos(k * math.pi / 3 + math.pi / 2 + sgn * .38), y + r * .9 * math.sin(k * math.pi / 3 + math.pi / 2 + sgn * .38))], 2, 2)], col, sh=1)
def arrow(c, x0, y0, x1, y1, head="steel", fl="red", w=2.2, hs=1.0):
    L = math.hypot(x1 - x0, y1 - y0)
    with c.at(x0, y0, math.degrees(math.atan2(-(y1 - y0), x1 - x0))):
        c.st(P(0, 0, L - 4, 0), w, w, "wood", ol=1, sh=0); c.pg(P(L - 6 * hs, -4 * hs, L + 2, 0, L - 6 * hs, 4 * hs), head, ol=1, sh=1)
        for k in (-1, 1): c.pg(P(-1, 0, -4, k * 4, 3, k * 4, 6, 0), fl, ol=1, sh=0)
def crown(c, x=0, y=0, s=1.0, col="gold", gem="red"):
    with c.at(x, y, 0, s, snap=False):
        c.pg(P(-11, 7, -12, -6, -6, 0, 0, -10, 6, 0, 12, -6, 11, 7), col, sh=3)
        for a, b in ((-12, -7), (0, -11), (12, -7)): c.el(a, b, 2, 2, col, ol=1, sh=0)
        c.el(0, 2.5, 2.4, 2.4, gem, ol=1, sh=0)
def bell(c, x=0, y=0, s=1.0, col="gold"):
    with c.at(x, y, 12, s, snap=False):
        c.el(0, 10, 3, 3, "bark", sh=0); c.st(P(0, -9, 0, -12), 3.4, 3.4, col, sh=0); m = c.sp([(-11, 7, 1), (-7, 0), (-6, -7), (0, -11), (6, -7), (7, 0), (11, 7, 1)], col, sh=3); c.dst(m, P(-4, -6, -5, 2), 1.8, 1.4, R[col][2]); c.dst(m, P(-9, 4.6, 9, 4.6), 1.4, 1.4, R[col][0])
def book(c, col="red", star_=None, x=0, y=0, s=1.0):
    with c.at(x, y, 0, s, snap=False):
        c.pg(P(-8, -11, 10, -11, 10, 11, -8, 11), "cream", sh=1); m = c.pg(P(-10, -12, 8, -12, 8, 9, -10, 9), col, sh=2); c.dst(m, P(-7, -13, -7, 10), 2, 2, R[col][0])
        if star_: starp(c, 1, -1.6, 6, R[star_][1])
def scroll(c, x=0, y=0, s=1.0, ink="brown"):
    with c.at(x, y, 0, s, snap=False):
        c.pg(P(-8, -9, 8, -9, 8, 9, -8, 9), "cream", sh=2)
        for k in (-4, 0, 4): c.dst(None, P(-5, k, 5 - abs(k), k), 1.4, 1.4, R[ink][1])
        for k in (-10, 10): c.st(P(-9, k, 9, k), 4, 4, "tan", sh=1)
def clock(c, x=0, y=0, r=10, rim="gold"):
    c.el(x, y, r, r, rim, sh=2); m = c.el(x, y, r * .74, r * .74, "white", ol=1, sh=0); c.dst(m, P(x, y, x, y - r * .5), 1.8, 1.8, INK); c.dst(m, P(x, y, x + r * .4, y + r * .14), 1.8, 1.8, R["red"][1])
def dice(c, x=0, y=0, s=1.0, rot=0, col="white", dots=(( -3, -3), (3, 3), (0, 0))):
    with c.at(x, y, rot, s, snap=False):
        c.part([[(-7, -8), (7, -8), (8, -7), (8, 7), (7, 8), (-7, 8), (-8, 7), (-8, -7)]], col, sh=2)
        for a, b in dots: c.el(a * 1.2, b * 1.2, 1.5, 1.5, INK, ol=0, sh=0)
def lock(c, x=0, y=0, s=1.0, col="gold"):
    with c.at(x, y, 0, s, snap=False): c.st([(-5, 0), (-5, -7), (0, -11), (5, -7), (5, 0)], 3, 3, "steel", sh=0); m = c.pg(P(-9, -2, 9, -2, 9, 10, -9, 10), col, sh=3); c.del_(m, 0, 3, 2, 2, INK); c.dst(m, P(0, 3, 0, 7), 2, 2, INK)
def key(c, x=0, y=0, s=1.0, col="gold", rot=45):
    with c.at(x, y, rot, s, snap=False):
        c.st(P(-2, 0, 11, 0), 3, 3, col, sh=1)
        for k in (7, 11): c.st(P(k, 0, k, 4), 3, 3, col, sh=0)
        c.dst(None, P(-2, 0, 11, 0), 3, 3, R[col][1]); c.el(-7, 0, 6, 6, col, sh=2); c.el(-7, 0, 2.2, 2.2, INK, ol=0, sh=0)
def gear(c, x=0, y=0, r=10, col="steel"):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        for da, rr_ in ((-.24, .74), (-.17, 1.08), (.17, 1.08), (.24, .74)): pts.append((x + r * rr_ * math.cos(a + da), y + r * rr_ * math.sin(a + da)))
    c.pg(pts, col, sh=2); c.el(x, y, r * .3, r * .3, INK, ol=0, sh=0)
def joker(c, x=0, y=0, s=.62):
    with c.at(x, y, 0, s, snap=False):
        c.sp([(-4, -6), (-14, -16), (-21, -10, 1), (-17, 2), (-8, 4)], "violet", sh=2); c.sp([(4, -6), (14, -16), (21, -10, 1), (17, 2), (8, 4)], "red", sh=2); c.sp([(-8, 0), (-6, -14), (0, -21, 1), (6, -14), (8, 0)], "gold", sh=2)
        m = c.sp([(-10, -1), (-10, 9), (0, 17), (10, 9), (10, -1), (0, -4)], "white", sh=2); c.on(m, [c.ell(-4.4, 4, 2.4, 3)], INK); c.on(m, [c.ell(4.4, 4, 2.4, 3)], INK); c.on(m, c.stroke_poly(P(-5, 9.6, 0, 12.4, 5, 9.6), 2, 2), R["red"][1])
def medal(c, col):
    for k in (-1, 1): c.pg(P(k * 2, -12, k * 9, -12, k * 5, 2, 0, 0), "red" if k < 0 else "navy", sh=1)
    coin(c, 0, 4, 8, "ochre", False)
def chest(c, op):
    m = c.pg(P(-12, 0, 12, 0, 12, 10, -12, 10), "brown", sh=3); c.dst(m, P(-8, 0, -8, 11), 2, 2, R["gold"][1]); c.dst(m, P(8, 0, 8, 11), 2, 2, R["gold"][1])
    if op:
        c.sp([(-12, -4, 1), (-11, -12), (0, -14), (11, -12), (12, -4, 1)], "brown", sh=0); c.sp([(-9, 0), (-6, -5), (0, -7), (6, -5), (9, 0)], "gold", sh=0)
        for x, y in ((-4, -3), (2, -4), (5, -1)): c.dot(x, y, 2, 2, R["gold"][2])
    else: t = c.sp([(-12, 0, 1), (-12, -6), (-7, -10), (7, -10), (12, -6), (12, 0, 1)], "brown", sh=0); c.dst(t, P(-8, -11, -8, 1), 2, 2, R["gold"][1]); c.dst(t, P(8, -11, 8, 1), 2, 2, R["gold"][1])
    c.pg(P(-3, -3, 3, -3, 3, 4, -3, 4), "gold", sh=1); c.dot(-1, 0, 2, 2, INK)
def wing(c, k, x, y, s=1.0, col="white"):
    with c.at(x, y, 0, s * k, s, snap=False): c.sp([(0, 2, 1), (4, -8), (14, -11, 1), (12, -6), (14, -3, 1), (10, 0), (11, 3, 1), (4, 5)], col, sh=1)


ICONS = {}
def icon(n, size=28):
    def d(f): ICONS[n] = (f, size); return f
    return d
def simple(n, f, size=28): ICONS[n] = (f, size)

simple("arrow_up", lambda c: c.pg(P(0, -12, 11, 0, 5, 0, 5, 11, -5, 11, -5, 0, -11, 0), "leaf", sh=3))
simple("nudge", lambda c: c.pg(P(0, 12, 11, 0, 5, 0, 5, -11, -5, -11, -5, 0, -11, 0), "sky", sh=3))
@icon("bag")
def _(c): m = c.sp([(-4, -5), (-11, 3), (-9, 11), (9, 11), (11, 3), (4, -5)], "tan", sh=3); c.sp([(-5, -6), (-8, -12, 1), (0, -9), (8, -12, 1), (5, -6)], "tan", sh=1); c.st(P(-5, -5, 5, -5), 3, 3, "red", ol=1, sh=0); starp(c, 0, 4, 5, R["gold"][1])
@icon("calendar")
def _(c):
    c.pg(P(-11, -9, 11, -9, 11, 11, -11, 11), "cream", sh=2); c.pg(P(-11, -10, 11, -10, 11, -4, -11, -4), "red", sh=1)
    for x in (-6, 6): c.st(P(x, -13, x, -8), 2.4, 2.4, "steel", ol=1, sh=0)
    for y in (0, 5):
        for x in (-7, -2, 3): c.dot(x, y, 3, 3, R["cream"][0] if (x, y) != (3, 5) else R["red"][1])
simple("check", lambda c: c.st([(-9, 0, 1), (-3, 7, 1), (10, -8)], 5, 5, "leaf", sh=2)); simple("close", lambda c: c.part(c.stroke_poly(P(-8, -8, 8, 8), 5.4, 5.4) + c.stroke_poly(P(8, -8, -8, 8), 5.4, 5.4), "cream", sh=2)); simple("plus", lambda c: c.part(c.stroke_poly(P(0, -9, 0, 9), 6, 6) + c.stroke_poly(P(-9, 0, 9, 0), 6, 6), "leaf", sh=2))
simple("chest_closed", lambda c: chest(c, False), 32); simple("chest_open", lambda c: chest(c, True), 32); simple("clock", clock); simple("diamond", gemi); simple("gem", lambda c: gemi(c, col="mint")); simple("gold", coin); simple("heart", heart); simple("energy", bolt); simple("lock", lock); simple("key_summon", key); simple("gear", gear); simple("scroll", scroll); simple("bomb", bomb); simple("star_gold", lambda c: star(c, 0, 1, 13)); simple("star_silver", lambda c: star(c, 0, 1, 13, "steel")); simple("star_plat", lambda c: star(c, 0, 1, 13, "sky")); simple("skull", skull); simple("soul", lambda c: flame(c, 0, 1, 1.0, "sky", "ghost", "#ffffff"))
@icon("skull_elite")
def _(c): [c.sp([(k * 7, -4), (k * 12, -7), (k * 11, -14, 1), (k * 5, -9)], "ochre", sh=1) for k in (-1, 1)]; skull(c, 0, 2, .86)
@icon("skull_boss")
def _(c): skull(c, 0, 4, .8, "red", "#ffd166"); crown(c, 0, -8, .62)
@icon("gift")
def _(c): m = c.pg(P(-10, -2, 10, -2, 10, 11, -10, 11), "red", sh=3); c.pg(P(-12, -6, 12, -6, 12, -1, -12, -1), "red", sh=1); c.dst(None, P(0, -6, 0, 11), 4, 4, R["gold"][1]); [c.sp([(0, -6, 1), (k * 3, -12), (k * 9, -11), (k * 7, -7)], "gold", ol=2, sh=1) for k in (-1, 1)]
@icon("hand", 40)
def _(c): c.sp([(-6, 16), (-12, 6), (-15, 1), (-11, -2), (-6, 2), (-6, -14), (-3, -17), (0, -14), (1, -4), (5, -5), (8, -3), (12, -2), (14, 3), (12, 12), (8, 17)], "white", sh=3); c.st(P(-6, 17, 9, 17), 5, 5, "blue", sh=1)
@icon("helmet")
def _(c): c.sp([(0, -9), (-4, -14), (-12, -11), (-13, -3, 1), (-7, -7)], "red", sh=1); m = c.sp([(-9, 9, 1), (-10, -3), (0, -11), (10, -3), (9, 9, 1), (0, 11)], "steel", sh=3); c.on(m, [P(-6, -1, 10, -1, 10, 4, -6, 4)], INK); c.dst(m, P(2, -11, 2, 10), 2, 2, R["gold"][1])
@icon("home")
def _(c): c.pg(P(-9, 0, 9, 0, 9, 11, -9, 11), "cream", sh=2); c.pg(P(0, -13, 13, 0, 9, 2, -9, 2, -13, 0), "red", sh=3); c.pg(P(-3, 11, -3, 4, 3, 4, 3, 11), "brown", ol=1, sh=0)
@icon("info")
def _(c): m = c.el(0, 0, 11, 11, "blue", sh=2); c.dot(-2, -7, 4, 4, "#ffffff"); c.dot(-2, -1, 4, 8, "#ffffff")
@icon("mail")
def _(c): m = c.pg(P(-12, -8, 12, -8, 12, 9, -12, 9), "cream", sh=2); c.dst(m, P(-12, -8, 0, 2), 1.8, 1.8, R["cream"][0]); c.dst(m, P(12, -8, 0, 2), 1.8, 1.8, R["cream"][0]); c.el(0, 2, 3.4, 3.4, "red", ol=1, sh=1)
@icon("medal_attacker")
def _(c): medal(c, 0); c.dst(None, P(-4, 8, 4, 0), 2.4, 2.4, R["cream"][2]); c.dst(None, P(-4, 4, 0, 8), 2, 2, R["brown"][0])
@icon("medal_support")
def _(c): medal(c, 0); c.dst(None, P(0, 0, 0, 8), 2.6, 2.6, R["cream"][2]); c.dst(None, P(-4, 4, 4, 4), 2.6, 2.6, R["cream"][2])
@icon("medal_tanker")
def _(c): medal(c, 0); c.on(None, [P(-4, 0, 4, 0, 4, 4, 0, 9, -4, 4)], R["cream"][2])
simple("patrol", lambda c: ([c.part(c.stroke_poly(P(-10, 11, 10, 7), 5, 5), "brown", sh=1), c.part(c.stroke_poly(P(10, 11, -10, 7), 5, 5), "brown", sh=1)], flame(c, 0, -2, 1.0)), 32)
simple("pause", lambda c: [c.pg(P(x - 3, -9, x + 3, -9, x + 3, 9, x - 3, 9), "cream", sh=2) for x in (-6, 6)])
@icon("refresh")
def _(c):
    for r in (0, 180):
        with c.at(0, 0, r): c.part(c.stroke_poly([(9 * math.cos(math.radians(a)), -9 * math.sin(math.radians(a))) for a in (10, 45, 80, 115, 140)], 4, 4), "sky", sh=0); c.pg(P(3, 0, 15, 0, 9, 7), "sky", sh=0); c.on(None, c.stroke_poly([(9 * math.cos(math.radians(a)), -9 * math.sin(math.radians(a))) for a in (0, 10, 45, 80)], 4, 4), R["sky"][1])
def two_swords(c):
    with c.at(8, 8, 135): sword(c, 22, 5)
    with c.at(-8, 8, 45): sword(c, 22, 5)
simple("swords", two_swords); simple("role_attacker", lambda c: _sw(c)); simple("role_tanker", lambda c: shield(c, cross=R["cream"][2])); simple("role_support", lambda c: _st(c)); simple("melee", lambda c: _sw(c)); simple("ranged", lambda c: _bw(c))
def _sw(c):
    with c.at(-7, 7, 45): sword(c, 22, 6)
def _st(c):
    with c.at(-5, 5, 45): staff(c, 26, 12, "wood", 3); c.el(14, 0, 5, 5, "mint", sh=1)
def _bw(c):
    with c.at(-3, 3, 45): bow(c, 13, .4, "wood", 4, curve=5)
simple("speed1", lambda c: c.pg(P(-7, -10, 10, 0, -7, 10), "cream", sh=2)); simple("speed2", lambda c: [c.pg(P(x - 5, -9, x + 7, 0, x - 5, 9), "cream", sh=2) for x in (-6, 5)])
simple("token_upgrade", lambda c: (book(c, "blue"), c.pg(P(-1, -9, 6, -2, 2, -2, 2, 5, -4, 5, -4, -2, -8, -2), "gold", ol=1, sh=0)))
@icon("token_break")
def _(c): m = c.sp([(0, -12), (9, -7), (10, 4), (3, 12), (-6, 10), (-11, 1), (-7, -9)], "violet", sh=3); c.dst(m, [(-2, -11), (2, -4), (-3, 0), (2, 6), (0, 11)], 1.8, 1.8, R["violet"][2])
@icon("essence")   # a round flask of glowing essence: pays for card rerolls in a run
def _(c):
    g = c.el(0, 3.5, 9.5, 9, "ghost", sh=0); n = c.raster([c.ell(0, 3.5, 8, 7.6)])
    c.on(n, [P(-12, -12, 12, -12, 12, 16, -12, 16)], R["violet"][0]); c.on(n, [P(-12, 2, 12, 2, 12, 16, -12, 16)], R["pink"][1])
    c.on(n, [P(-12, 8, 12, 8, 12, 16, -12, 16)], R["violet"][1]); c.on(n, [P(-12, 1, 12, 1, 12, 3, -12, 3)], R["pink"][2])
    c.pg(P(-4, -12, 4, -12, 4, -8, -4, -8), "brown", sh=1); c.dot(-2, -7, 4, 3, R["ghost"][1])
    c.on(None, [spts(1, 6, 4, 4, .3)], "#ffffff"); c.dot(-6, -2, 2, 3, "#ffffff")
@icon("wall")
def _(c): m = c.pg(P(-12, 11, -12, -10, -7, -10, -7, -6, -3, -6, -3, -10, 3, -10, 3, -6, 7, -6, 7, -10, 12, -10, 12, 11), "steel", sh=3); c.sp([(-4, 11, 1), (-4, 4), (0, 0), (4, 4), (4, 11, 1)], "brown", ol=2, sh=0); [c.dst(m, P(x, y, x + 5, y), 1.4, 1.4, R["steel"][0]) for x, y in ((-10, -2), (4, -2), (-11, 4), (7, 5))]


# ================================================================ cards (38 x 38, no tile)
CARDS = {}
def card(n):
    def d(f): CARDS[n] = f; return f
    return d
K = 1.18
CARDS["slot_twisted_bell"] = lambda c: bell(c, 0, 0, K)
@card("slot_double_ledger")
def _(c): book(c, "blue", None, 3, 3, .95); book(c, "red", "gold", -3, -2, .95)
@card("slot_ban_stamp")
def _(c): c.pg(P(-13, 9, 13, 9, 13, 14, -13, 14), "red", sh=1); c.pg(P(-10, 3, 10, 3, 11, 9, -11, 9), "wood", sh=2); c.sp([(-4, 4), (-3, -4), (-6, -10), (0, -15), (6, -10), (3, -4), (4, 4)], "wood", sh=2)
def txt(c, s, col="gold", px=2):
    F = {"X": ["101", "101", "010", "101", "101"], "2": ["110", "001", "010", "100", "111"], "7": ["111", "001", "010", "010", "010"], "?": ["110", "001", "010", "000", "010"], "!": ["1", "1", "1", "0", "1"], "+": ["000", "010", "111", "010", "000"]}
    W = sum(len(F[k][0]) + 1 for k in s) - 1; x = -W * px / 2; polys = []
    for k in s:
        for r, row in enumerate(F[k]):
            for q, b in enumerate(row):
                if b == "1": X, Y = x + q * px, (r - 2.5) * px; polys.append(P(X, Y, X + px, Y, X + px, Y + px, X, Y + px))
        x += (len(F[k][0]) + 1) * px
    return c.part(polys, col, sh=1)
CARDS["slot_x2"] = lambda c: (c.el(0, 0, 15, 15, "red", sh=3), txt(c, "X2", "gold", 3.4))
@card("slot_echo_mirror")
def _(c): c.st(P(0, 8, 0, 15), 5, 5, "gold", sh=1); m = c.el(0, -3, 11, 12, "gold", sh=2); g = c.el(0, -3, 7.6, 8.6, "sky", ol=1, sh=0); c.dst(g, P(-4, 0, 3, -9), 2.4, 2.4, R["sky"][2]); c.dst(g, P(-2, 4, 6, -5), 1.4, 1.4, R["sky"][2])
@card("slot_greedy_tail")
def _(c): c.sp([(-13, 13), (-15, 2), (-6, -4), (1, -13), (13, -13, 1), (12, -3), (5, 7), (-3, 14)], "orange", sh=3); c.sp([(4, -11), (14, -14, 1), (12, -4), (8, -7)], "white", ol=0, sh=0); coin(c, -5, 7, 7)
CARDS["slot_old_crown"] = lambda c: crown(c, 0, 1, 1.25)
@card("slot_spare_battery")
def _(c): c.pg(P(-4, -15, 4, -15, 4, -11, -4, -11), "steel", sh=1); m = c.pg(P(-9, -12, 9, -12, 9, 14, -9, 14), "leaf", sh=3); c.dpg(m, P(-9, -12, 9, -12, 9, -6, -9, -6), R["coal"][1]); bolt(c, 0, 4, .6)
@card("slot_twin_cherries")
def _(c): c.st([(-7, 5), (-3, -6), (6, -14)], 2.4, 2.4, "moss", ol=1, sh=0); c.st([(8, 6), (7, -5), (6, -14)], 2.4, 2.4, "moss", ol=1, sh=0); c.sp([(6, -14, 1), (-2, -16), (-8, -12, 1), (-1, -9)], "leaf", sh=1); [(c.el(x, y, 7, 7, "red", sh=3), c.del_(None, x - 3, y - 3, 1.8, 1.6, R["red"][2])) for x, y in ((-7, 7), (8, 8))]
@card("slot_joker_seed")
def _(c): c.pg(P(-9, 4, 9, 4, 7, 15, -7, 15), "clay", sh=2); c.st(P(0, 4, 0, -4), 2.6, 2.6, "leaf", ol=1, sh=0); c.sp([(0, 2, 1), (-8, 0), (-11, -4, 1), (-4, -4)], "leaf", ol=1, sh=1); joker(c, 0, -8, .52)
@card("slot_torn_note")
def _(c): c.pg(P(-11, -13, 10, -13, 7, -8, 11, -3, 7, 3, 11, 8, 8, 14, -11, 14), "cream", sh=2); joker(c, -2, 0, .5)
CARDS["slot_rewind_clock"] = lambda c: (clock(c, 1, 1, 13), c.pg(P(-16, -9, -5, -9, -11, 1), "sky", sh=1))
@card("slot_copycap")
def _(c): c.sp([(-13, 5), (-11, -8), (0, -13), (11, -8), (13, 5)], "blue", sh=3); c.sp([(-15, 8), (-8, 3), (8, 3), (17, 9, 1), (4, 9), (-10, 11)], "navy", sh=1); c.el(0, -13, 2.6, 2.6, "red", ol=1, sh=0); starp(c, 0, -4, 6, R["gold"][1])
@card("slot_echo_lantern")
def _(c): c.st([(-5, -10), (0, -16), (5, -10)], 2.4, 2.4, "iron", ol=1, sh=0); c.pg(P(-7, -10, 7, -10, 9, -6, -9, -6), "iron", sh=1); g = c.pg(P(-8, -6, 8, -6, 8, 9, -8, 9), "gold", sh=0); flame(c, 0, 2, .56, "orange", "#fff1cf", None); c.pg(P(-10, 9, 10, 9, 8, 14, -8, 14), "iron", sh=1)
@card("slot_witch_torch")
def _(c): c.st(P(0, 0, -3, 15), 5, 4, "bark", sh=1); c.pg(P(-7, -1, 7, -1, 5, 5, -5, 5), "iron", sh=1); flame(c, 0, -7, .85, "lime", "mint", "#ffffff")
@card("slot_chalice")
def _(c): c.pg(P(-8, 11, 8, 11, 9, 15, -9, 15), "gold", sh=1); c.st(P(0, 3, 0, 12), 4, 4, "gold", sh=1); [coin(c, x, y, 5, "gold", False) for x, y in ((-5, -10), (5, -10), (0, -13))]; c.sp([(-12, -9, 1), (-10, 0), (0, 6), (10, 0), (12, -9, 1)], "gold", sh=3); c.el(0, -2, 3, 3, "red", ol=1, sh=1)
@card("slot_gold_tooth")
def _(c): m = c.sp([(-10, -9), (-5, -13), (0, -11), (5, -13), (10, -9), (10, 0), (7, 13, 1), (3, 12), (0, 3), (-3, 12), (-7, 13, 1), (-10, 0)], "gold", sh=3); c.del_(m, -5, -7, 2.6, 3, R["gold"][2]); c.on(None, [spts(12, -12, 5, 4, .3)], "#ffffff")
@card("slot_black_note")
def _(c): c.pg(P(-11, -14, 11, -14, 11, 14, -11, 14), "coal", sh=2); c.on(None, [P(-8, -11, 8, -11, 8, 11, -8, 11)], R["coal"][0]); joker(c, 0, 1, .6)
@card("slot_resonant_anvil")
def _(c): c.pg(P(-9, 14, -5, 6, 5, 6, 9, 14), "iron", sh=2); c.sp([(-16, -5, 1), (-8, -7), (12, -7, 1), (12, -1, 1), (6, 6, 1), (-5, 6, 1), (-8, 0)], "iron", sh=2); c.dst(None, P(-8, -6, 11, -6), 2, 2, R["iron"][2]); [c.on(None, [spts(x, y, r, 4, .3)], R["gold"][k]) for x, y, r, k in ((0, -13, 5, 1), (8, -12, 3, 2), (-7, -12, 3, 2))]
@card("slot_crooked_fang")
def _(c): c.sp([(-14, -11), (0, -5), (14, -11)] + [(9, -14), (0, -10), (-9, -14)], "wood", sh=1); m = c.sp([(-6, -8, 1), (7, -8, 1), (8, 1), (2, 9), (-4, 15, 1), (-1, 4)], "bone", sh=3); c.dst(m, P(-2, -6, 1, 4), 1.8, 1.4, R["bone"][2]); [c.el(x, -9, 2.6, 2.6, k, ol=1, sh=0) for x, k in ((-10, "red"), (10, "red"))]
@card("slot_magic_lamp")
def _(c): c.st([(9, 2), (15, -2), (13, -9), (7, -5)], 3, 3, "gold", sh=0); c.sp([(-17, -6, 1), (-9, -1), (0, -5), (9, -2), (10, 4), (3, 9), (-7, 8), (-11, 3)], "gold", sh=3); c.pg(P(-6, 9, 6, 9, 9, 14, -9, 14), "gold", sh=1); c.el(0, -6, 3, 2.4, "red", ol=1, sh=0); c.sp([(-15, -8), (-17, -14), (-10, -16), (-12, -11)], "sky", ol=1, sh=1)
@card("slot_clover")
def _(c):
    c.st([(0, 2), (2, 9), (7, 15)], 3, 3, "moss", ol=1, sh=0)
    for a in (45, 135, 225, 315):
        with c.at(0, -2, a): heart_ = c.sp([(1, 0, 1), (8, -6), (14, -4), (12, 0, 1), (14, 4), (8, 6)], "leaf", sh=1); c.dst(heart_, P(2, 0, 9, 0), 1.2, 1.2, R["leaf"][2])
CARDS["slot_rebound_axis"] = lambda c: (gear(c, 0, 0, 14), c.pg(P(0, 9, 7, 1, 3, 1, 3, -8, -3, -8, -3, 1, -7, 1), "sky", sh=1))
CARDS["slot_wildcard"] = lambda c: (star(c, 0, 2, 17), joker(c, 0, 2, .56))
@card("slot_golden_lever")
def _(c): c.pg(P(-10, 15, -10, 5, 10, 5, 10, 15), "iron", sh=2); c.st(P(0, 6, 0, -6), 5, 5, "gold", sh=1); c.el(0, -8, 7.6, 7.6, "gold", sh=3); c.del_(None, -3, -11, 2, 2, R["gold"][2])
CARDS["slot_golden_crest"] = lambda c: (shield(c, 0, 1, 1.3, "red", "gold"), crown(c, 0, 0, .5))
@card("slot_powder_keg")
def _(c): m = c.sp([(-10, -11), (-13, 1), (-10, 13), (10, 13), (13, 1), (10, -11)], "wood", sh=3); [c.dst(m, [(-14, y), (0, y + 1.4), (14, y)], 2.6, 2.6, R["iron"][1]) for y in (-7, 8)]; c.el(0, -11, 9, 3.4, "bark", sh=0); c.st([(1, -11), (4, -16), (9, -15)], 2, 2, "cream", ol=1, sh=0); c.on(None, [spts(11, -15, 5, 4, .4)], R["magma"][1]); bomb(c, 0, 2, .55)
CARDS["slot_long_fuse"] = lambda c: (c.st([(-13, 12), (0, 15), (8, 9), (-2, 5), (4, -2)], 2.6, 2.6, "tan", ol=1, sh=0), bomb(c, 0, -3, 1.0))
CARDS["card_generic"] = lambda c: (c.pg(P(-11, -14, 11, -14, 11, 14, -11, 14), "navy", sh=2), txt(c, "?", "gold", 4))


# ================================================================ skill icons (40 x 40 tile)
SKILLS = {}
def skill(n, tile):
    def d(f): SKILLS[n] = (f, tile); return f
    return d
def slash(c, x, y, r, a0, a1, col="#fff1cf", w=5):
    n = 16; o = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y - r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    q = [(x + (r - w * math.sin(math.pi * i / n)) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y - (r - w * math.sin(math.pi * i / n)) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n, -1, -1)]
    c.on(None, [o + q], col)
KN, AX, BL, BW, MG = "#2f4f8f", "#7a3d2c", "#46306b", "#2f6243", "#2a3a78"
@skill("shield_bash", KN)
def _(c): slash(c, 2, 0, 16, -60, 60, "#74aef0", 6); shield(c, -3, 0, 1.05, "blue", "steel", R["cream"][2]); [c.on(None, [spts(x, y, 4, 4, .3)], "#fff1cf") for x, y in ((13, -9), (15, 6))]
@skill("iron_skin", KN)
def _(c): m = c.sp([(-13, -7), (-7, -12), (0, -9), (7, -12), (13, -7), (10, 0), (10, 13), (-10, 13), (-10, 0)], "steel", sh=3); c.dst(m, P(0, -9, 0, 13), 1.6, 1.6, R["steel"][0]); c.dst(m, [(-9, 3), (0, 6), (9, 3)], 1.6, 1.6, R["steel"][0]); c.dst(m, P(-7, -7, -7, 0), 2, 2, R["steel"][2]); c.el(0, -2, 3, 3, "gold", ol=1, sh=1)
@skill("guardian_banner", KN)
def _(c): c.st(P(-9, 15, -9, -14), 3, 3, "wood", sh=1); m = c.pg(P(-8, -13, 13, -13, 9, -6, 13, 2, -8, 2), "red", sh=2); starp(c, 0, -5.6, 5.6, R["gold"][1]); c.el(-9, -15, 2.4, 2.4, "gold", ol=1, sh=0)
@skill("cleave", KN)
def _(c):
    slash(c, -6, 8, 23, -8, 100, "#fff1cf", 10)
    with c.at(-9, 10, 42): sword(c, 26, 6)
@skill("sunfall", "#8a5a1f")
def _(c): [c.on(None, [[(0, 2), (30 * math.cos(a - .1), 2 + 30 * math.sin(a - .1)), (30 * math.cos(a + .1), 2 + 30 * math.sin(a + .1))]], "#d49a45") for a in np.arange(0, 6.28, .785)]; c.el(0, 2, 9, 9, "gold", sh=2); c.pg(P(-3, -16, 3, -16, 3, 0, 7, 0, 0, 10, -7, 0, -3, 0), "cream", sh=1)
@skill("undying", "#8a5a1f")
def _(c): wing(c, 1, 5, 2, 1.05); wing(c, -1, -5, 2, 1.05); heart(c, 0, 1, .86, "gold")
@skill("whirlwind", AX)
def _(c):
    for r in (20, 140, 260): slash(c, 0, 0, 16, r, r + 85, "#ffb557", 6)
    with c.at(0, 1, 45): axe(c, 7, size=.8)
@skill("bloodlust", AX)
def _(c): m = c.sp([(0, -15, 1), (8, -3), (9, 6), (0, 13), (-9, 6), (-8, -3)], "red", sh=3); c.del_(m, -4, 3, 2.2, 3.4, R["red"][2]); [c.pg(P(x - 3, -4 + 10, x, -10 + 10, x + 3, -4 + 10), "gold", ol=1, sh=0) for x in (0,)]
@skill("earthsplitter", AX)
def _(c): c.pg(P(-17, 6, 17, 6, 17, 17, -17, 17), "bark", sh=0); c.on(None, [P(-2, 6, 4, 6, 1, 10, 5, 13, -1, 18, 1, 13, -4, 10)], R["magma"][1]); [c.pg(P(x - 4, 7, x + d, 7 - h, x + 4, 7), "clay", sh=1) for x, h, d in ((-11, 9, -2), (11, 11, 3), (-3, 16, -1), (4, 13, 2))]
@skill("twin_axes", AX)
def _(c):
    with c.at(8, 9, 135): axe(c, 19, size=.72)
    with c.at(-8, 9, 45): axe(c, 19, size=.72)
@skill("jarl_rage", "#7f2530")
def _(c): flame(c, 0, -1, 1.35, "red", "orange", None); m = c.sp([(-7, 10), (-8, 1), (0, -4), (8, 1), (7, 10), (0, 13)], "coal", sh=1); c.dpg(m, P(-6, 2, -1, 5, -6, 6), R["gold"][2]); c.dpg(m, P(6, 2, 1, 5, 6, 6), R["gold"][2])
@skill("meteor_axe", "#7f2530")
def _(c):
    c.on(None, [catmull([(-3, 8), (0, -4), (14, -17, 1), (10, 0), (6, 9)])], R["orange"][1]); c.on(None, [catmull([(-1, 7), (2, 0), (11, -11, 1), (7, 2), (3, 8)])], R["gold"][1])
    with c.at(5, -5, 225): axe(c, 13, size=.95, double=True)
@skill("shadowstep", BL)
def _(c):
    c.alpha = 110
    for x in (-10, -4): c.sp([(x - 5, 13), (x - 5, 0), (x, -10), (x + 6, 0), (x + 5, 13)], "violet", ol=0, sh=0)
    c.alpha = 255; m = c.sp([(0, 13), (0, 0), (6, -11), (13, 0), (12, 13)], "plum", sh=2); c.on(m, [c.ell(8, -1, 4, 3.4)], INK); c.dot(6, -2, 2, 2, R["pink"][2]); c.dot(10, -2, 2, 2, R["pink"][2])
@skill("deadly_precision", BL)
def _(c): r = c.raster([c.ell(0, 0, 13)]) & ~c.raster([c.ell(0, 0, 10)]); c.put(dilate(r, 1), INK); c.put(r, R["red"][1]); [c.st([(x, y), (x * .55, y * .55)], 3, 3, "red", ol=1, sh=0) for x, y in ((0, -16), (0, 16), (16, 0), (-16, 0))]; skull(c, 0, 0, .62)
@skill("fan_of_knives", BL)
def _(c):
    for a in (150, 120, 90, 60, 30):
        with c.at(0, 12, a):
            with c.at(9, 0): dagger(c, 12, 4.4)
@skill("venom", BL)
def _(c): c.pg(P(-3, -14, 3, -14, 3, -5, -3, -5), "ghost", sh=0); m = c.el(0, 4, 10, 9.6, "ghost", sh=0); c.on(m, [P(-12, 2, 12, 2, 12, 16, -12, 16)], R["lime"][1]); c.on(m, [P(-12, 9, 12, 9, 12, 16, -12, 16)], R["lime"][0]); c.pg(P(-4, -17, 4, -17, 4, -13, -4, -13), "tan", sh=1); [c.del_(m, x, y, r, r, R["lime"][2]) for x, y, r in ((-3, 6, 1.8), (3, 4, 1.4), (1, 9, 1.2))]
@skill("execute", "#5a1f45")
def _(c):
    slash(c, 3, 2, 17, 60, 200, "#ffb0d2", 7)
    with c.at(-6, 11, 58): c.st(P(-4, 0, 20, 0), 3, 3, "bark", sh=1); c.sp([(20, 3, 1), (22, -6), (16, -16), (4, -20, 1), (12, -12), (15, -3, 1)], "arc", sh=2)
@skill("phantom_legion", "#5a1f45")
def _(c):
    for x, y, s, k in ((-9, -2, .75, "violet"), (9, -2, .75, "violet"), (0, 3, 1, "plum")):
        with c.at(x, y, 0, s, snap=False): m = c.sp([(-8, 12), (-9, 0), (0, -13, 1), (9, 0), (8, 12), (0, 9)], k, sh=2); c.on(m, [c.ell(0, -1, 5, 4.4)], INK); c.dot(-3, -2, 2, 2, R["pink"][2]); c.dot(2, -2, 2, 2, R["pink"][2])
@skill("multishot", BW)
def _(c): arrow(c, -13, 6, 8, -14); arrow(c, -13, 10, 13, -4); arrow(c, -11, 14, 13, 8)
@skill("power_shot", BW)
def _(c): c.on(None, [P(-18, 8, 12, -16, 16, -10, -10, 18)], R["gold"][0]); c.on(None, [P(-14, 9, 12, -14, 15, -10, -10, 14)], R["gold"][1]); arrow(c, -12, 12, 13, -13, "steel", "red", 3, 1.6)
@skill("frost_arrows", BW)
def _(c): snow(c, 5, -4, 11); arrow(c, -13, 13, 6, -5, "sky", "blue", 2.4, 1.2)
@skill("eagle_eye", BW)
def _(c): m = c.sp([(-16, 0, 1), (-7, -9), (7, -9), (16, 0, 1), (7, 8), (-7, 8)], "cream", sh=2); c.on(m, [c.ell(0, 0, 7)], R["ochre"][0]); c.on(m, [c.ell(0, 0, 5.6)], R["gold"][1]); c.on(m, [c.ell(0, 0, 3)], INK); c.dot(-2, -3, 2, 2, "#ffffff"); c.st([(-15, -7), (-6, -14), (8, -13), (15, -8)], 3, 2, "brown", ol=1, sh=0)
@skill("arrow_rain", "#246a62")
def _(c): c.on(None, [c.ell(0, 13, 14, 4)], "#174a46"); [arrow(c, x + 4, y - 17, x, y, "mint", "leaf", 2) for x, y in ((-10, 9), (8, 8), (-1, 14))]
@skill("ricochet", "#246a62")
def _(c): c.on(None, c.stroke_poly([(-15, 8, 1), (-6, -9, 1), (2, 8, 1)], 2.4, 2.4, False), R["mint"][2]); arrow(c, 2, 9, 12, -10, "mint", "leaf", 2.4, 1.2); [c.on(None, [spts(x, y, 5, 4, .35)], "#fff1cf") for x, y in ((-6, -10), (2, 10))]
@skill("fireball", MG)
def _(c): c.on(None, [catmull([(2, 12), (-10, 4), (-17, -16, 1), (-4, -8), (0, -16, 1), (12, -2)])], R["orange"][1]); c.on(None, [catmull([(0, 9), (-7, 1), (-11, -9, 1), (0, -4), (8, 0)])], R["gold"][1]); c.el(4, 4, 9, 9, "magma", sh=2); c.del_(None, 2, 2, 4, 4, R["magma"][2])
@skill("chain_spark", MG)
def _(c): p = [(-13, -8, 1), (-3, -2, 1), (-6, 6, 1), (4, 2, 1), (3, 10, 1), (13, 9)]; c.st(p, 3, 3, "arc", sh=0); c.on(None, c.stroke_poly(p, 1.4, 1.4), "#ffffff"); [c.el(x, y, r, r, "arc", sh=1) for x, y, r in ((-13, -9, 4), (13, 9, 4), (6, -9, 3))]
@skill("frost_nova", MG)
def _(c): snow(c, 0, 0, 14); [c.on(None, [spts(14 * math.cos(a), 14 * math.sin(a), 3.4, 4, .3)], "#ffffff") for a in (.52, 1.57 + 1.05, 3.67, 5.76)]
@skill("arcane_focus", MG)
def _(c): r = c.raster([c.ell(0, 2, 15, 6)]) & ~c.raster([c.ell(0, 2, 12.6, 4)]); c.put(r, R["arc"][2]); gemi(c, 0, 0, .95, "arc"); c.on(None, [P(-15, 3, 15, 3, 15, 10, -15, 10)], INK, a=0); c.put(r & c.raster([P(-20, 4, 20, 4, 20, 12, -20, 12)]), R["arc"][2])
@skill("meteor_storm", "#2c1f5e")
def _(c):
    for x, y, s in ((-9, 8, .62), (8, 10, .8), (3, -5, .55)):
        with c.at(x, y, 0, s, snap=False): c.on(None, [catmull([(-7, 3), (2, -10), (16, -20, 1), (12, -4), (5, 7)])], R["orange"][1]); c.on(None, [catmull([(-4, 2), (3, -5), (11, -12, 1), (7, 1), (3, 5)])], R["gold"][1]); c.el(0, 1, 7, 7, "clay", sh=3)
@skill("astral_beam", "#2c1f5e")
def _(c): c.on(None, [P(-18, 11, 15, -17, 18, -13, -11, 18)], R["arc"][0]); c.on(None, [P(-17, 13, 14, -14, 16, -12, -13, 16)], R["arc"][2]); star(c, 8, -8, 9, "sky"); [c.on(None, [spts(x, y, 3, 4, .3)], "#fff1cf") for x, y in ((-12, -8), (12, 9), (-3, -14))]


import ui_more
ui_more.add(sys.modules[__name__])


def draw_icons():
    for n, (f, s) in ICONS.items(): c = Forge(s, s, s / 2, s / 2); f(c); save(c, "Icons", n)
    for n, f in CARDS.items(): c = Forge(40, 40, 20, 20); f(c); save(c, "Cards", n)
    for n, (f, t) in SKILLS.items():
        c = Forge(40, 40, 20, 20); f(c)
        d = tuple(int(v * .72) for v in rgb(t)); l = tuple(min(255, int(v * 1.35) + 12) for v in rgb(t))
        a = layers(40, 40, [(0, 0, 40, 40, 6, INK), (2, 2, 38, 38, 4, l), (3, 3, 37, 37, 3, d), (3, 5, 37, 37, 3, t)])
        inner = rr(40, 40, 2, 2, 38, 38, 4); keep = c.px[..., 3:4] / 255 * inner[..., None]
        a[..., :3] = (a[..., :3] * (1 - keep) + c.px[..., :3] * keep).astype(np.uint8)
        save(a, "Skills", n)


# ================================================================ world props
def props():
    def pr(n, w, h, f): c = Forge(w, h, w / 2, h / 2); f(c); save(c, "Props", n)
    ar = lambda head, fl: lambda c: arrow(c, -9, 0, 9, 0, head, fl)
    pr("arrow", 28, 13, ar("steel", "red")); pr("arrow_thorn", 28, 13, ar("bone", "sage")); pr("arrow_frost", 28, 13, ar("sky", "blue")); pr("arrow_leaf", 28, 13, ar("mint", "leaf"))
    pr("arrow_power", 44, 21, lambda c: (c.on(None, [P(-21, 0, 6, -8, 16, 0, 6, 8)], R["gold"][1], a=150), arrow(c, -14, 0, 14, 0, "gold", "red", 3, 1.5)))
    def kn(c):
        with c.at(-4, 0): dagger(c, 11, 4)
    pr("knife", 22, 12, kn); pr("knife_venom", 22, 12, lambda c: [c.pg(P(-3, -2.4, 6, -2.4, 9, 0, 6, 2.4, -3, 2.4), "lime", ol=1, sh=1), c.st(P(-8, 0, -4, 0), 2.4, 2.4, "bark", ol=1, sh=0)])
    def orb(col, tail=True):
        def f(c):
            if tail: c.on(None, [catmull([(-13, 0, 1), (-2, -5), (4, 0), (-2, 5)])], R[col][1], a=150)
            c.el(3, 0, 5, 5, col, ol=1, sh=1); c.on(None, [c.ell(2, -1, 2.2)], R[col][2])
        return f
    for n, k in (("orb_arcane", "arc"), ("orb_fire", "magma"), ("orb_ice", "sky"), ("orb_holy", "gold"), ("orb_poison", "lime"), ("orb_sun", "turq")): pr(n, 28, 16, orb(k))
    def fb(c): c.on(None, [catmull([(-19, 0, 1), (-8, -7), (4, -8), (10, 0), (4, 8), (-8, 7)])], R["orange"][1]); c.on(None, [catmull([(-12, 0, 1), (-3, -5), (6, 0), (-3, 5)])], R["gold"][1]); c.el(5, 0, 7, 7, "magma", sh=1); c.on(None, [c.ell(4, -1, 3.4)], R["magma"][2])
    pr("fireball", 42, 22, fb); pr("stinger", 22, 9, lambda c: c.pg(P(-8, -2.4, 9, 0, -8, 2.4, -5, 0), "lime", ol=1, sh=1))
    def pot(c): m = c.sp([(-3, -7, 1), (3, -7, 1), (2, -4), (7, 0), (5, 6), (-5, 6), (-7, 0), (-2, -4)], "clay", sh=2); c.dst(m, P(-7, 0, 7, 0), 2, 2, R["turq"][1])
    pr("pot", 20, 20, pot); pr("bomb", 30, 30, lambda c: bomb(c, -1, 1, .9)); pr("bolt", 34, 13, lambda c: arrow(c, -12, 0, 12, 0, "red", "bark", 3, 1.2)); pr("spark", 12, 12, lambda c: c.on(None, [spts(0, 0, 6, 4, .4)], "#ffffff"))
    ui_more.props(sys.modules[__name__], pr)
    c = Forge(26, 10, 13, 5); c.on(None, [c.ell(0, 0, 12, 4)], INK, a=110); save(c, "Props", "shadow")
    c = Forge(4, 4); c.px[:] = 255; save(c, "Props", "white")
    N = 128
    c = Forge(N, N, N / 2, N / 2); m = c.raster([c.ell(0, 0, 62)]); i = c.raster([c.ell(0, 0, 58)]); c.put(m, "#ffffff", 90); c.put(m & ~i, "#ffffff", 255)
    j = c.raster([c.ell(0, 0, 50)]) & ~c.raster([c.ell(0, 0, 48)]); yy, xx = np.mgrid[0:N, 0:N]; an = np.degrees(np.arctan2(yy - 64, xx - 64)) % 30; c.put(j & (an < 18), "#ffffff", 200); save(c, "Props", "telegraph_circle")
    c = Forge(N, N, 0, N / 2); m = c.raster([c.ell(0, 0, 124, a0=-30, a1=30) + [(0, 0)]]); i = m.copy()
    for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)): i &= shifted(m, dx, dy)
    c.put(m, "#ffffff", 90); c.put(m & ~i, "#ffffff", 255); save(c, "Props", "telegraph_cone")
    # level badges (one per form) and digits
    for f, k in enumerate(("tan", "steel", "gold", "arc"), 1):
        c = Forge(24, 16, 12, 8); c.part([[(-9, -6), (9, -6), (11, 0), (9, 6), (-9, 6), (-11, 0)]], k, ol=0, sh=0); m = c.px[..., 3] > 0; c.px[:] = 0
        c.put(m, INK); q = m & shifted(m, 1, 0) & shifted(m, -1, 0) & shifted(m, 0, 1) & shifted(m, 0, -1); c.put(q, R[k][1]); q2 = q & shifted(q, 1, 0) & shifted(q, -1, 0) & shifted(q, 0, 1) & shifted(q, 0, -1); c.put(q2, "#262d4d"); save(c, "Props", "lv_%d" % f)
    F = ["111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111"]
    for d, s in enumerate(F):
        a = np.zeros((7, 5, 4), np.uint8); m = np.zeros((7, 5), bool); m[1:6, 1:4] = np.array([k == "1" for k in s]).reshape(5, 3); a[dilate(m, 1)] = (*rgb(INK), 255); a[m] = 255; save(a, "Props", "num_%d" % d)


def sheet(out):
    W = 1180; o = Image.new("RGB", (W, 1500), "#39406a"); x = y = h = 0
    from itertools import chain
    L = [("UI", n) for n in ("btn_blue", "btn_green", "btn_red", "btn_yellow", "btn_grey", "panel_dark", "panel_inset", "panel_parchment", "panel_wood", "tooltip", "tab_on", "tab_off", "card_rare", "card_epic", "card_legendary", "badge_red", "slot_cell", "slot_cell_hit", "slot_cell_bomb", "slot_joker", "slot_arrow", "slot_lever_up", "slot_lever_down", "slot_frame")]
    L += [("Icons", n) for n in sorted(ICONS)] + [("Cards", n) for n in CARDS] + [("Skills", n) for n in SKILLS] + [("Props", f[:-4]) for f in sorted(os.listdir(os.path.join(ART, "Props"))) if f.endswith(".png") and "tele" not in f]
    for d, n in L:
        i = Image.open(os.path.join(ART, d, n + ".png")).convert("RGBA")
        if x + i.width > W: x = 0; y += h + 4; h = 0
        o.paste(i, (x, y), i); x += i.width + 4; h = max(h, i.height)
    o = o.crop((0, 0, W, y + h)); o.resize((W * 2, o.height * 2), 0).save(out)


if __name__ == "__main__":
    kit(); slot(); draw_icons(); props()
    if len(sys.argv) > 1: sheet(sys.argv[1])
