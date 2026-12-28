"""Takes for a calmer battle screen (slot machine open), drawn from the game's own art. Changes nothing in the game.
python battlehud_lab.py OUTDIR [H [mix|frame]]      mix = takes D2 to D4 (hearts), frame = takes E1 to E3 (thinner machine); H = screen height, 1920 by default; canvas units, 1080 wide"""
import sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
from kit import _shot
OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(exist_ok=True)
H = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
W, PH = 1080, 836; P0 = H - PH                      # top of the slot panel
NAVY, NAVY2, WELL, LINE_ = "#4a55a4", "#6a77cc", "#2b3166", "#1a1c3c"
CREAMY, YEL, CYAN, ESS = "#fff4dc", "#ffe14a", "#6fe0ff", "#f5a8ff"
rr = lambda x, y, w, h, r, c, op=None: F(R(x, y, w, h, r), c, op)
def img(path, x, y, w, h=None, op=1, extra=""):
    p = path if isinstance(path, pathlib.Path) else ART / path; h = h or w
    return f'<image href="{p.as_uri()}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" opacity="{op}" preserveAspectRatio="none" {extra}/>'
def ic(n, cx, cy, s, op=1): return img(f"Icons/Field/{n}.png" if (ART / f"Icons/Field/{n}.png").exists() else f"Icons/{n}.png", cx - s / 2, cy - s / 2, s, s, op)
def tx(x, y, s, size, c="#fff", an="middle", sw=None): return T(x, y + size * .36, s, size, c, 0, LINE_, size * .26 if sw is None else sw, an)
def btn(c, x, y, w, h, r=30):       # the game's button art at any size
    return rr(x, y, w, h, r, INK) + rr(x + 8, y + 8, w - 16, h - 16, r - 7, dark(c, .66)) + rr(x + 8, y + 8, w - 16, h - 29, r - 7, c) + rr(x + 18, y + 14, w - 36, 8, 4, lite(c, .6))
def panel(x, y, w, h, c=NAVY, e=NAVY2, lip=None, r=30): return rr(x, y, w, h, r, LINE_) + rr(x + 7, y + 7, w - 14, h - 14, r - 6, e) + rr(x + 13, y + 13, w - 26, h - 26, r - 11, c) + (rr(x + 13, y + h - 25, w - 26, 12, 5, lip) if lip else "")
def pill(x, y, w, h=56, c="#262c56"): return rr(x, y, w, h, h / 2, INK) + rr(x + 5, y + 5, w - 10, h - 10, h / 2 - 5, c)
# parts of the Joker sheet
J = json.loads((ART.parent / "Art/joker.json").read_text()); js = Image.open(ART / "Joker/joker.png").convert("RGBA")
def joker(n, x, y, s, low=1.0):
    i = J["names"].index(n); u = J["units"][i]; a, b, w, h, ox, oy = J["rects"][i * 6:i * 6 + 6]; cut = round(h * (1 - low)); f = TMP / f"jk_{n}_{cut}.png"
    js.crop((a, b + cut, a + w, b + h)).save(f); return img(f, x + ox / u * s, y + (oy + cut) / u * s, w / u * s, (h - cut) / u * s)
def jhead(x, y, s, n, need=10): return joker("sleep", x, y, s) + (joker("joker", x, y, s, n / need) if n else joker("zed", x + 62 * s / .66, y - 64 * s / .66, .8 * s / .66))
SEG = ["#b05cf0", "#c65cf0", "#df60e2", "#f463c6", "#ff66a0", "#ff7d6a", "#ffa043", "#ffc93e"]
def jbar(x, y, w, h, n, need=10, size=36, r=20):
    s = rr(x, y, w, h, r, INK) + rr(x + 6, y + 6, w - 12, h - 12, r - 5, "#1c2048"); b = 12; q = (w - 2 * b) / need
    for i in range(need):
        s += rr(x + b + i * q + 1, y + b, q - 3, h - 2 * b, 5, SEG[round(i * 7 / (need - 1))] if i < n else "#2f3768")
        if i < n: s += rr(x + b + i * q + 4, y + b + 4, q - 9, 4, 2, "#fff", .55)
    return s + tx(x + w / 2, y + h / 2, f"{n}/{need}", size)

# ------------------------------------------------------------------ what the run looks like: the user's screenshot, and the middle of a run
START = dict(wave=1, gold=450, ess=0, hearts=3, units=[], limit=6, bomb=1, nudge=1, mask=0, board=None, cards=[], x2=False, cost=100)
MID = dict(wave=7, gold=1250, ess=7, hearts=2, limit=6, bomb=2, nudge=2, mask=6, x2=True, cost=250, cards=[("rare", "clover"), ("common", "gold_tooth"), ("uncommon", "chalice")],
           units=[("axe_f2", -2.6, 1.6, 10), ("knight_f2", .2, 2.4, 12), ("bow_f1", 3, 1.2, 4), ("mage_f1", -2.2, -2.2, 3), ("necro_f1", 2.4, -2.6, 6)],
           board=["knight", "bow", "M", "axe", "knight", "necro", "mage", "axe", "bow"])
WX, WY = 315, 102
def sy(y): return H - (y + 17.35) * 80            # field tiles to screen, as ReadyBottom sets the camera
def world(st, marks):
    s = img("Bg/Field/bg_desert.png", 0, sy(-10) - 2400, 1080, 2400) + img("Bg/Field/wall_bg_desert.png", 0, sy(-6.75) - 216, 1080, 216)
    if marks:
        y0, y1 = sy(4.9), sy(-4.75); s += rr(108, y0, 864, y1 - y0, 0, CREAMY, .08)
        for x, d in ((108, 1), (972, -1)):
            for y, e in ((y0, 1), (y1, -1)): s += rr(min(x, x + 58 * d), y - 3, 58, 6, 0, CREAMY, .9) + rr(x - 3, min(y, y + 58 * e), 6, 58, 0, CREAMY, .9)
    for n, x, y, lv in sorted(st["units"], key=lambda u: -u[2]):
        f = TMP / f"hud_{n}.png"
        if not f.exists(): i = Image.open(ART / f"Units/hero_{n}_icon.png").convert("RGBA"); i.crop((0, 0, i.height, i.height)).save(f)
        X, Y = 540 + x * 80, sy(y); s += F(E(X, Y - 4, 52, 13), INK, .22) + img(f, X - 92, Y - 172, 184) + rr(X - 40, Y + 2, 80, 40, 12, LINE_) + rr(X - 35, Y + 7, 70, 30, 8, WELL) + tx(X, Y + 22, str(lv), 27, sw=0)
    return s
def strip(st, y):
    s = ""
    for i, (r, c) in enumerate(st["cards"]): s += img(f"UI/Field/offer_tile_{r}.png", 14, y + i * 78, 70) + img(f"Cards/Field/small_slot_{c}.png", 19, y + 2 + i * 78, 60)
    return s
def reels(st, x, y, p=150, well=14):
    s = rr(x - well, y - well, 3 * p + 2 * well, 3 * p + 2 * well, 24, INK)
    for i in range(9):
        a, b = x + p * (i % 3) + 3, y + p * (i // 3) + 3; s += img("UI/Field/slot_cell.png", a, b, p - 6)
        if st["board"]: k = st["board"][i]; s += img("UI/Field/slot_mask.png" if k == "M" else f"Slot/hero_{k}.png", a, b, p - 6)
    return s
def goldcost(st, x, y, k=1): return ic("gold", x, y, 68 * k) + tx(x + 44 * k, y, str(st["cost"]), 56 * k, an="start")

# ------------------------------------------------------------------ top of the screen
def heart(st, x, y, s, step): return "".join(ic("heart", x + i * step, y, s) if i < st["hearts"] else f'<g style="filter:brightness(.35) saturate(.4)">{ic("heart", x + i * step, y, s)}</g>' for i in range(3))
def top_now(st):
    s = panel(0, 0, 1080, 150) + btn("#3f9bf5", 16, 22, 104, 104) + ic("pause", 68, 70, 56) + tx(480, 42, f"Camp 3  -  Wave {st['wave']}/15", 44, CREAMY)
    for w in range(1, 16):
        x = 480 + (w - 8) * 38.67; n = w % 5
        if n: s += F(E(x, 103, 17), INK) + F(E(x, 103, 12), "#ffe14a" if w == st["wave"] else "#4fc04a" if w < st["wave"] else NAVY)
        else: s += f'<g style="filter:brightness({1 if w < st["wave"] else .7})">{ic("skull_boss" if w == 15 else "skull_elite", x, 103, 45)}</g>'
    return s + heart(st, 878, 40, 64, 76) + ic("gold", 802, 101, 48) + tx(830, 101, str(st["gold"]), 44, YEL, "start") + ic("essence", 982, 101, 48) + tx(1010, 101, str(st["ess"]), 44, ESS, "start")
def track(st, x, y, w, h=20):       # one line instead of 15 pips; only the elites and the boss are marked
    k = (st["wave"] - 1) / 14; s = rr(x, y - h / 2, w, h, h / 2, INK) + rr(x + 5, y - h / 2 + 5, w - 10, h - 10, (h - 10) / 2, "#4a5394")
    if k: s += rr(x + 5, y - h / 2 + 5, max(h - 10, (w - 10) * k), h - 10, (h - 10) / 2, "#5bc93f")
    for v in (5, 10, 15): s += ic("skull_boss" if v == 15 else "skull_elite", x + 5 + (w - 10) * (v - 1) / 14, y, 50 if v == 15 else 42)
    X = x + 5 + (w - 10) * k; return s + F(E(X, y, 17), INK) + F(E(X, y, 11.5), YEL)
def top_light(st, bar=False):
    s = panel(0, 0, 1080, 150) if bar else '<linearGradient id="sh" x2="0" y2="1"><stop offset="0" stop-color="#262c56" stop-opacity=".34"/><stop offset=".55" stop-color="#262c56" stop-opacity=".2"/><stop offset="1" stop-color="#262c56" stop-opacity="0"/></linearGradient><rect width="1080" height="190" fill="url(#sh)"/>'
    s += btn("#3f9bf5", 20, 24, 100, 100) + ic("pause", 70, 70, 52)
    s += tx(440, 52, f"Wave {st['wave']}/15", 50, CREAMY) + track(st, 240, 104, 400)
    s += heart(st, 880, 46, 60, 70)
    a, b = str(st["gold"]), str(st["ess"])
    if bar: return s + ic("gold", 790, 104, 46) + tx(820, 104, a, 42, YEL, "start") + ic("essence", 972, 104, 46) + tx(1000, 104, b, 42, ESS, "start")
    return s + pill(776, 82, 152, 48) + ic("gold", 782, 106, 60) + tx(908, 106, a, 34, CREAMY, "end", 0) + pill(960, 82, 100, 48) + ic("essence", 966, 106, 56) + tx(1042, 106, b, 34, CREAMY, "end", 0)

# ------------------------------------------------------------------ the slot panel, drawn from its own top left corner
def ground(foot=False):             # one flat colour, a soft light behind the machine, a thin gold edge
    s = rr(0, 0, 1080, PH + 60, 0, "#5b3fb0") + '<radialGradient id="gl"><stop offset="0" stop-color="#7d5fd6"/><stop offset="1" stop-color="#5b3fb0" stop-opacity="0"/></radialGradient>' + '<ellipse cx="540" cy="340" rx="560" ry="400" fill="url(#gl)"/>'
    return s + rr(0, 0, 1080, 22, 0, INK) + rr(0, 6, 1080, 10, 0, "#ffb52e") + rr(0, 6, 1080, 4, 0, "#ffe08a") + (rr(0, 684, 1080, 212, 0, "#4a3298") if foot else "")
def machine(x, y, w, h):            # the red frame without its 36 bulbs
    return rr(x, y, w, h, 44, INK) + rr(x + 8, y + 8, w - 16, 90, 37, "#ff7a6a") + rr(x + 8, y + 17, w - 16, h - 25, 34, "#d23a44") + clip(R(x + 8, y + 17, w - 16, h - 25, 34), rr(x, y + h - 22, w, 30, 0, "#a8283a"))
def gold_edge(x, y, w, h): return rr(x, y, w, h, 28, GOLD_D) + rr(x + 3, y + 3, w - 6, h - 6, 26, GOLD)
def arrow(cx, cy, on, s=1): return g(img("UI/Field/slot_arrow.png", -30, -25, 60, 50, 1 if on else .35), cx, cy, s)
def badge(cx, cy, t, c="#f0504a", r=27): return F(E(cx, cy, r), INK) + F(E(cx, cy, r - 5), c) + tx(cx, cy, t, r * 1.15, sw=0)
def lever(cx, y, k=1): return img("UI/Field/slot_lever_up.png", cx - 66 * k, y, 132 * k, 330 * k)
def big(st, y, h, x=30, w=620, gap=30):
    x2 = x + w + gap; w2 = 1080 - x - x2; m = y + h / 2 - 5
    return btn("#5bc93f", x, y, w, h, 34) + tx(x + 200, m, "SPIN", 72) + goldcost(st, x + 374, m) + btn("#f0504a", x2, y, w2, h, 34) + tx(x2 + w2 / 2, m, "BATTLE", 58)
def bomb(st, cx, cy, s=150): return btn(NAVY2, cx - s / 2, cy - s / 2, s, s, 36) + ic("bomb", cx, cy - 5, s * .68) + ("" if st["board"] else rr(cx - s / 2, cy - s / 2, s, s, 36, "#2a1a5e", .5)) + badge(cx + s / 2 - 12, cy - s / 2 + 12, str(st["bomb"]), "#f0504a" if st["board"] else "#7c86ab")
def x2(st, cx, cy, s=150): return (btn("#3f9bf5", cx - s / 2, cy - 42, s, 84, 28) + tx(cx, cy - 5, "X2", 46)) if st["x2"] else ""
def tools_lip(st, cx, cy, p=150, w=126):  # the nudge arrows sit in the lip of the machine, right under their columns
    s = ""
    for i in range(3): X = cx + (i - 1) * p; s += rr(X - w / 2, cy - 33, w, 66, 20, "#8c1f30") + rr(X - w / 2, cy - 33, w, 58, 20, "#b32f3e") + arrow(X, cy - 2, st["nudge"] > 0 and st["board"], .92)
    return s
def sign(st, y): n = len(st["units"]); return pill(452, y, 176, 60) + ic("helmet", 492, y + 30, 46) + tx(566, y + 30, f"{n}/{st['limit']}", 38, YEL if n == st["limit"] else CREAMY, sw=0)

def now(st):
    s = img("Bg/Field/bg_slot.png", 0, 0, 1080, 900) + reels(st, WX, WY) + img("UI/Field/slot_frame.png", WX - 60, WY - 60, 570)
    for i in range(3): X = WX + 75 + i * 150; s += btn("#3f9bf5", X - 63, WY + 514, 126, 64, 26) + ("" if st["board"] else rr(X - 63, WY + 514, 126, 64, 26, INK, .5)) + arrow(X, WY + 542, True)
    s += panel(30, WY + 494, 216, 84, WELL, "#1f2347", "#363d7c", 26) + ic("nudge", 74, WY + 536, 56) + tx(114, WY + 522, "NUDGE", 25, an="start") + tx(114, WY + 552, f"{st['nudge']} free", 25, an="start")
    s += btn("#f0504a", 30, 78, 216, 226) + ic("bomb", 138, 159, 112) + tx(138, 258, f"BOMB x{st['bomb']}", 36) + ("" if st["board"] else rr(30, 78, 216, 226, 30, INK, .5))
    if st["x2"]: s += btn("#3f9bf5", 30, 314, 216, 84) + tx(138, 351, "X2", 44)
    s += panel(834, 78, 222, 104) + ic("helmet", 882, 130, 60) + tx(980, 130, f"{len(st['units'])}/{st['limit']}", 46, CYAN) + lever(926, 204)
    s += btn("#5bc93f", 30, 712, 610, 114) + tx(214, 764, "SPIN", 66) + goldcost(st, 428, 764) + btn("#f0504a", 656, 712, 394, 114) + tx(853, 764, "BATTLE", 56)
    return s + jhead(138, 480, .66, st["mask"]) + jbar(30, 514, 216, 70, st["mask"])
def thin(st, p, red, y):      # a slim frame: ink line, red rim, gold line, a narrow dark well; p = cell pitch, y = top of the reels
    x = 540 - 1.5 * p; q = 3 * p; s = ""; r0 = 26
    def box(k, c): return rr(x - k, y - k, q + 2 * k, q + 2 * k, r0 + k * .55, c)
    if red: s = box(red + 20, INK) + box(red + 13, "#ff7a6a") + clip(R(x - red - 13, y - red - 13, q + 2 * red + 26, q + 2 * red + 26, r0 + (red + 13) * .55), rr(x - red - 13, y - red - 7, q + 2 * red + 26, q + 2 * red + 26, 30, "#d23a44") + rr(x - red - 13, y + q + red + 5, q + 2 * red + 26, 20, 0, "#a8283a")) + box(12, GOLD_D) + box(10, GOLD)
    else: s = box(18, INK) + box(12, GOLD_D) + box(11, GOLD)
    return s + box(5, INK) + reels(st, x, y, p, 0) + g(S(star(5, 34, 16), GOLD, GOLD_D, 7, (-4, -6)), 540, y - (red + 20 if red else 18) - 4)
def takeA(st, body=None, p=150):      # everything stays where it is, the plates go
    s = ground() + (body or machine(255, 44, 570, 564) + gold_edge(295, 82, 490, 490) + reels(st, WX, WY) + g(S(star(5, 40, 19), GOLD, GOLD_D, 8, (-5, -7)), 540, 48))
    for i in range(3): X = 540 + (i - 1) * p; s += rr(X - 60, 616, 120, 56, 24, "#432c8c") + arrow(X, 642, st["nudge"] > 0 and st["board"], .9)
    s += tx(810, 643, f"x{st['nudge']}", 36, CREAMY, "start")
    s += bomb(st, 138, 170) + x2(st, 138, 312) + jhead(138, 494, .7, st["mask"]) + jbar(30, 536, 216, 64, st["mask"], size=32)
    n = len(st["units"]); s += ic("helmet", 892, 116, 62) + tx(932, 116, f"{n}/{st['limit']}", 46, YEL if n == st["limit"] else CREAMY, "start") + lever(940, 204)
    return s + big(st, 696, 122)
def takeB(st):      # one thing on each side of the machine, no lever
    s = ground() + machine(255, 48, 570, 610) + gold_edge(295, 86, 490, 490) + reels(st, WX, 106) + tools_lip(st, 540, 612)
    s += badge(822, 612, str(st["nudge"]), "#5bc93f" if st["nudge"] and st["board"] else "#7c86ab")
    s += bomb(st, 134, 331 if not st["x2"] else 270, 164) + x2(st, 134, 416, 164)
    return s + jhead(944, 318, .86, st["mask"]) + jbar(846, 386, 196, 58, st["mask"], size=30, r=22) + big(st, 692, 122)
def takeC(st):      # the Joker's meter is the head of the machine, the lever stays
    s = ground() + machine(255, 40, 570, 644) + gold_edge(304, 131, 472, 472) + reels(st, 324, 151, 144) + tools_lip(st, 540, 640, 144, 122)
    s += badge(822, 640, str(st["nudge"]), "#5bc93f" if st["nudge"] and st["board"] else "#7c86ab")
    s += jbar(330, 62, 462, 62, st["mask"], size=34, r=24) + jhead(306, 100, .62, st["mask"])
    s += bomb(st, 134, 366 if not st["x2"] else 306, 164) + x2(st, 134, 452, 164)
    return s + lever(946, 214) + big(st, 704, 116)

# second round, asked for on 2026-12-28: the panel of A, the top of B in one row without the wave track, the hearts on the wall
def top_row(st):
    y = 72; a, b = str(st["gold"]), str(st["ess"])
    s = '<linearGradient id="sh" x2="0" y2="1"><stop offset="0" stop-color="#262c56" stop-opacity=".34"/><stop offset="1" stop-color="#262c56" stop-opacity="0"/></linearGradient><rect width="1080" height="160" fill="url(#sh)"/>'
    s += btn("#3f9bf5", 20, 22, 100, 100) + ic("pause", 70, 68, 52) + tx(500, y, f"Wave {st['wave']}/15", 58, CREAMY)
    return s + pill(748, y - 28, 166) + ic("gold", 754, y, 68) + tx(892, y, a, 38, CREAMY, "end", 0) + pill(952, y - 28, 108) + ic("essence", 958, y, 64) + tx(1040, y, b, 38, CREAMY, "end", 0)
def wall_hearts(st, plate, glass=0):
    y = sy(-6.75) - 58
    if glass: return rr(428, y - 38, 224, 76, 38, "#000", glass) + heart(st, 540 - 66, y, 62, 66)      # a see-through black shadow, no rim
    return pill(432, y - 38, 216, 76) + heart(st, 540 - 62, y, 58, 62) if plate else heart(st, 540 - 78, y - 4, 74, 78)
TAKES = [("now", now, top_now, True), ("A", takeA, lambda st: top_light(st, True), True), ("B", takeB, top_light, False), ("C", takeC, top_light, False)]
SET = "compare"
E1 = lambda st: takeA(st, thin(st, 150, 16, 106))
E2 = lambda st: takeA(st, thin(st, 160, 16, 84), 160)
E3 = lambda st: takeA(st, thin(st, 160, 0, 90), 160)
if "frame" in sys.argv: SET, TAKES = "compareE", [("D4", takeA, top_row, False), ("E1", E1, top_row, False), ("E2", E2, top_row, False), ("E3", E3, top_row, False)]
if "mix" in sys.argv: SET, TAKES = "compareD3", [("D2", takeA, top_row, False), ("D3", takeA, top_row, False), ("D4", takeA, top_row, False)]
def shot(k, slot, top, marks, name, st):
    b = world(st, marks) + g(slot(st), 0, P0) + (sign(st, sy(-6.75) - 72) if k in "BC" else wall_hearts(st, k == "D2", .4 if k == "D3" else 0 if k in ("D1", "D2") else .6) if k[0] in "DE" else "") + strip(st, 158) + top(st)
    im = _shot((f"hud_{k}_{name}_{H}", W, H, b, TMP / f"hud_{k}_{name}_{H}_shot.png")); im.convert("RGB").save(OUT / f"hud_{k}_{name}_{H}.png")
jobs = [(k, a, b, m, n, st) for k, a, b, m in TAKES for n, st in (("start", START), ("mid", MID))]
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: shot(*j), jobs))
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
TT = {"now": "Đang có", "A": "A: giữ bố cục, bớt khung", "B": "B: mỗi bên một thứ, bỏ cần gạt", "C": "C: thanh Joker nằm trên máy", "D1": "D1: tim gắn thẳng lên cổng", "D2": "D2: bảng xanh đậm có viền", "D3": "D3: bóng đen trong 40%", "D4": "D4: khung đang có" if "frame" in sys.argv else "D4: bóng đen đậm hơn 60%", "E1": "E1: khung mỏng, ô giữ cỡ cũ", "E2": "E2: khung mỏng, ô to hơn", "E3": "E3: bỏ viền đỏ, ô to hơn"}
for n in ("start", "mid"):
    w, h = 620, round(620 * H / W); o = Image.new("RGB", (len(TAKES) * (w + 24) + 24, h + 96), "#20233f"); d = ImageDraw.Draw(o)
    for i, (k, *_) in enumerate(TAKES):
        x = 24 + i * (w + 24); o.paste(Image.open(OUT / f"hud_{k}_{n}_{H}.png").convert("RGB").resize((w, h), Image.LANCZOS), (x, 76)); d.text((x + w / 2, 38), TT[k], "#fff", vn(34), "mm")
    o.save(OUT / f"{SET}_{n}_{H}.png")
