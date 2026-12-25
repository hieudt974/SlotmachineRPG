"""Backdrops: the 7 battlefields and walls, the home march (road atlas + castle in the distance), menu backgrounds.
python build_bg.py [field,wall,home,menu] [theme]
"""
import sys
import icons as Q
import foes
from kit import *
from rig import Pose, draw
from heroes import flame
from foes import crystals

args = sys.argv[1:]; part = set(args[0].split(",")) if args else {"field", "wall", "home", "menu"}; only = args[1] if len(args) > 1 and args[1] != 'sheet' else None
sh = lambda rx, ry, x=8, y=2, c="#1b2a3a", a=.26: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{a}"/>'


# ------------------------------------------------------------------ props, feet at (0, 0), sizes in pixels at 1080 wide
def tree(col="#57ad55", r=112, fruit=None, trunk="#94593a"):
    st = dark(col, .34); s = sh(r * .8, r * .2) + S("M-24,-64 L24,-64 C22,-34 30,-14 46,2 L8,-4 L-8,4 L-46,0 C-30,-14 -22,-34 -24,-64Z", trunk, None, 8)
    hi = g(F(cloud(r * .42, r * .26, 7), lite(col, .32)), -r * .34, -r * .5); lf = "".join(g(L("M-20,0 q10,14 20,0 q10,14 20,0", dark(col, .8), 7), x * r / 112, y * r / 112) for x, y in ((-46, -20), (28, 14), (8, -60), (54, -34)))
    s += g(S(cloud(r, r * .86, 11), col, st, 9, (-14, -18), inner=hi + lf), 0, -64 - r * .72)
    return s + "".join(S(E(x * r / 112, -64 - r * .72 + y * r / 112, 13), fruit, None, 6, (-4, -4)) for x, y in ((-56, 10), (40, -48), (60, 34), (-10, 40), (-30, -60))) if fruit else s
def pine(col="#3f8a5a", snow=None, k=1):
    s = sh(62, 16) + S(R(-13, -40, 26, 44, 5), "#8a5a3a", None, 8)
    for i, (w, y) in enumerate(((78, -30), (64, -82), (48, -130))):
        s += S(C((0, y - 84), (w * .5, y - 34), (w, y), (w * .4, y + 6), (0, y + 10), (-w * .4, y + 6), (-w, y), (-w * .5, y - 34), t=.7), col, None, 8, (-10, -8), inner=(F(C((0, y - 90), (w * .36, y - 44), (w * .16, y - 30), (0, y - 42), (-w * .2, y - 28), (-w * .4, y - 44)), snow) if snow else ""))
    return g(s, 0, 0, k)
def cactus(col="#4aa65a"): return sh(50, 13) + S("M-20,2 V-60 C-66,-54 -66,-96 -62,-112 C-60,-126 -42,-126 -42,-112 C-42,-94 -40,-84 -20,-84 V-150 C-20,-180 20,-180 20,-150 V-104 C40,-104 42,-114 42,-132 C42,-146 62,-146 62,-132 C64,-100 60,-80 20,-78 V2Z", col, None, 9, (-9, -4), inner=L("M0,-160 V-10 M-52,-108 V-84 M52,-128 V-104", dark(col, .8), 6)) + S(cloud(13, 11, 6, 0, -174), "#ff8fc0", None, 6)
def rock(c="#9fb0c4", k=1): return g(sh(74, 17) + S(P((-66, 0), (-58, -40), (-20, -66), (28, -58), (62, -26), (66, 2), (0, 10)), c, None, 8, (-12, -14), inner=F(P((-40, -34), (-16, -54), (14, -50), (-14, -34)), lite(c, .5))), 0, 0, k)
def mush(c="#e8574a", k=1, stem="#fbe6c2"): return g(sh(46, 12) + S("M-18,-50 C-16,-24 -26,-8 -20,2 Q0,10 20,2 C26,-8 16,-24 18,-50Z", stem, None, 7) + S("M-60,-44 C-60,-90 -28,-108 0,-108 C28,-108 60,-90 60,-44 C30,-32 -30,-32 -60,-44Z", c, None, 8, inner="".join(F(E(*e), lite(c, .75)) for e in ((-22, -76, 12, 10), (14, -90, 9, 7), (30, -60, 10, 8)))), 0, 0, k)
def stump(): return sh(82, 18) + S("M-54,-60 L54,-60 C52,-30 62,-8 80,8 L38,2 L16,12 L-16,4 L-44,12 L-78,6 C-60,-10 -52,-32 -54,-60Z", "#a8693f", None, 8) + S(E(0, -62, 56, 22), "#ecc58b", "#432318", 8, (0, 0)) + L(E(0, -62, 32, 12), "#c4915a", 5)
def barrel(c="#c8794a"): return sh(56, 14) + S("M-46,-112 C-60,-76 -60,-36 -46,-2 Q0,14 46,-2 C60,-36 60,-76 46,-112Z", c, "#432318", 8, (-14, 0), inner=L("M-18,-112 V10 M18,-112 V10", dark(c, .78), 5)) + L("M-54,-84 Q0,-70 54,-84 M-54,-30 Q0,-16 54,-30", "#432318", 18) + L("M-52,-84 Q0,-70 52,-84 M-52,-30 Q0,-16 52,-30", "#8d9bb8", 9) + S(E(0, -112, 46, 17), mix(c, "#ffe0a8", .4), "#432318", 8, (0, 0))
def crate(): return sh(74, 16) + S(R(-62, -100, 124, 102, 8), "#c98a4c", "#432318", 9, (-9, -8), inner=L("M-62,-100 L62,0 M62,-100 L-62,0", "#a9662f", 12)) + L(R(-48, -86, 96, 74, 4), "#432318", 5)
def crystal(c="#b48aff", k=1): return g(sh(58, 14) + crystals(c, None, ((-30, -14, -24, 1.4), (30, -12, 24, 1.3), (0, -24, 0, 2.1))), 0, 0, k)
def reeds(c="#5a9a6a"): return "".join(L(f"M{x},2 Q{x + b},-60 {x + b * 1.4:.0f},{-h}", dark(c, .4), 15) + L(f"M{x},2 Q{x + b},-60 {x + b * 1.4:.0f},{-h}", c, 7) + S(R(x + b * 1.4 - 9, -h - 30, 18, 42, 9), "#8a5a3a", None, 6) for x, b, h in ((-26, -14, 104), (0, 4, 134), (24, 18, 96)))
def bush(c="#6fc05b", k=1, berry=None): return g(sh(58, 13) + S(cloud(58, 36, 9, 0, -30), c, None, 8, (-10, -12), inner=F(E(-20, -46, 20, 10), lite(c, .35))) + "".join(S(E(x, y, 8), berry, None, 5, (-2, -2)) for x, y in ((-28, -28), (4, -44), (26, -22))) if berry else g(sh(58, 13) + S(cloud(58, 36, 9, 0, -30), c, None, 8, (-10, -12), inner=F(E(-20, -46, 20, 10), lite(c, .35)))), 0, 0, k)
def deadtree(c="#6a5a8a"): d = "M0,2 V-70 M0,-60 C-10,-90 -40,-96 -50,-140 M-24,-100 C-40,-100 -60,-104 -70,-96 M0,-70 C6,-110 34,-116 40,-164 M22,-122 C40,-122 56,-130 64,-150"; return sh(52, 13) + L(d, dark(c, .35), 34) + L(d, c, 17)
def lamp(c="#ffd23f"): return sh(28, 9) + S(R(-7, -150, 14, 154, 5), "#8a5a3a", None, 7) + S(R(-6, -156, 52, 12, 5), "#8a5a3a", None, 7) + glow(38, -112, 46, c) + S(R(20, -138, 36, 46, 9), c, "#5a3410", 7, (-4, -5)) + S(R(16, -146, 44, 12, 5), "#5b6480", None, 6)
def tent(c="#d8433f"): return sh(98, 20) + S(P((-92, 0), (0, -146), (92, 0)), c, None, 9, (-12, -4), inner="".join(F(P((x, 0), (x + 26, 0), (0, -146)), "#fff4dc") for x in (-60, -6, 46))) + S(P((-26, 0), (0, -66), (26, 0)), "#3a2038", None, 7, (0, 0)) + L("M0,-146 V-178", WOOD_D, 8) + S(P((0, -178), (34, -166), (0, -154)), GOLD, GOLD_D, 6, (0, -3))
def pillar(c="#e8b866", gem="#55c4f0"): return sh(54, 14) + S(R(-34, -150, 68, 152, 5), c, None, 9, (-10, 0), inner="".join(L(f"M{x},-150 V4", dark(c, .84), 6) for x in (-12, 12)) + F(R(-40, -100, 80, 16, 0), gem)) + S(R(-46, -170, 92, 28, 8), lite(c, .25), line(c), 9, (0, -8)) + S(R(-46, -16, 92, 22, 8), lite(c, .25), line(c), 9, (0, -7))
def cart(): return sh(82, 16) + S(P((-66, -76), (66, -76), (50, -16), (-50, -16)), "#7f8fb0", "#262c48", 9, (-9, -8)) + S(cloud(50, 20, 8, 0, -80), "#ffa63f", "#6e2408", 7) + "".join(S(E(x, -10, 17), "#5a6690", "#1b1f38", 8, (-3, -4)) for x in (-34, 34))
def banner(c, e=""): return sh(30, 8) + S(R(-6, -176, 12, 180, 4), WOOD, WOOD_D, 7) + S(P((0, -168), (64, -168), (64, -84), (32, -66), (0, -84)), c, None, 8, (-6, 0)) + g(e, 32, -124, .42)
def igloo(): return sh(90, 18) + S("M-82,2 C-82,-76 -36,-104 0,-104 C36,-104 82,-76 82,2Z", "#e4f2ff", "#4a6a9c", 9, (-12, -12), inner=L("M-82,-34 H82 M-66,-66 H66 M-30,-100 V-66 M30,-100 V-66 M0,-66 V-34 M-50,-34 V4 M50,-34 V4", "#b4d0ee", 6)) + S("M-26,2 V-24 Q0,-56 26,-24 V2Z", "#2f4a7c", "#4a6a9c", 7, (0, 0))
def snowp(k=1): return g(F(E(0, -4, 60, 18), "#ffffff") + F(E(-20, -14, 30, 14), "#ffffff"), 0, 0, k)

T_ = dict(
    meadow=dict(g="#93c561", d="#85b856", l="#a0d06c", path="#e6c388", pe="#b48a55", name="#93c561", wall="#a9b9d4", ban="#e2443f", pr=lambda r: r.choice([tree("#e4564c"), tree("#57ad55"), tree("#57ad55", 104, "#ffb340"), tree("#6fc05b", 100), tree("#e4564c", 96), mush(), mush("#ffa63f", 1.1), stump(), bush("#6fc05b", 1, "#e8343c"), rock()]), tuft="#6da348", fl=("#fff", "#ff9c9c", "#ffe173")),
    mire=dict(g="#4f9a86", d="#468c7a", l="#5aa892", path="#7fae98", pe="#3a7466", wall="#7f9fb4", ban="#7a4bc2", pr=lambda r: r.choice([tree("#3f8a8a", 104, None, "#6a4a5a"), mush("#4fc8d8", 1.3), mush("#a56be0", 1.1), reeds(), reeds("#4a8a7a"), bush("#3f9a86"), rock("#6a8a9c"), tree("#5a7ac0", 92, None, "#6a4a5a")]), tuft="#3a7a6a", fl=("#ff9cc0", "#c9ffd8", "#ffe173"), pond="#5fd0c8"),
    desert=dict(g="#f0c878", d="#e6bb68", l="#f8d68c", path="#e2ae66", pe="#c08a48", wall="#e8b866", ban="#2f86c8", pr=lambda r: r.choice([cactus(), cactus("#5cb86a"), pillar(), pillar("#e0a85a", "#e2574c"), rock("#d99a5a"), rock("#c98a5a", .8), bush("#c0b050", .8), banner("#2f86c8", foes.star(8, 60, 30) and "")]), tuft="#cf9f52", fl=("#fff3d6", "#e2954a", "#fff3d6")),
    redrock=dict(g="#d9774c", d="#cb6a42", l="#e4875a", path="#b9583a", pe="#8a3a28", wall="#c0704e", ban="#ffb52e", pr=lambda r: r.choice([rock("#c05a3c", 1.2), rock("#a84a34"), crystal("#ff9b3d"), crystal("#a56be0"), cactus("#5a9a5a"), cart(), lamp(), crate(), barrel("#a8583a")]), tuft="#b0523a", fl=("#ffb060", "#ffcf8a", "#ff9b3d"), rail=True),
    darkwood=dict(g="#5a63a8", d="#505898", l="#6771b8", path="#8f8ac8", pe="#4a4688", wall="#7f88c0", ban="#a56be0", pr=lambda r: r.choice([tree("#4a5ac0", 108, None, "#4a4078"), tree("#7a5ad0", 100, None, "#4a4078"), deadtree(), deadtree("#5a5078"), mush("#6fd0f5", 1.2), crystal("#9fb0ff"), bush("#5a7ac8"), rock("#7a82b8")]), tuft="#444c8a", fl=("#b8c8ff", "#e0b8ff", "#8fe9ff")),
    hideout=dict(g="#a89a5c", d="#9b8d52", l="#b6a868", path="#d0a468", pe="#8a6638", wall="#a87c5c", ban="#c7303c", pr=lambda r: r.choice([tent(), tent("#7a4bc2"), crate(), barrel(), barrel("#d99550"), tree("#e89a3c", 104), tree("#8aa04a", 100), lamp(), bush("#d98a3c"), banner("#c7303c")]), tuft="#80743e", fl=("#fff3c0", "#ffb060", "#fff3c0")),
    fortress=dict(g="#cfe0f4", d="#c0d4ec", l="#e0eefc", path="#aebfdc", pe="#7f94bc", wall="#b4c8ea", ban="#3f6fe0", pr=lambda r: r.choice([pine("#4f8a8a", "#ffffff"), pine("#5a9ab0", "#ffffff", .9), pine("#3f7a8a", "#ffffff", 1.05), crystal("#8fe0ff"), igloo(), rock("#9fb4d8"), pillar("#a9bde0", "#55c4f0"), barrel("#a87c5c")]), tuft="#a4bcdc", fl=("#ffffff", "#b8e8ff", "#ffffff")),
)
def rblob(r, cx, cy, rx, ry, n=9, j=.13): return C(*[(cx + math.cos(i * 2 * math.pi / n) * rx * r.uniform(1 - j, 1 + j), cy + math.sin(i * 2 * math.pi / n) * ry * r.uniform(1 - j, 1 + j)) for i in range(n)], t=1)
def tuft(c): return L("M-12,0 q-2,-12 -9,-18 M0,0 V-24 M12,0 q2,-12 9,-18", c, 6)
def flower(c): return "".join(F(E(math.cos(a) * 7, math.sin(a) * 6, 5.5), c) for a in [i * 1.2566 for i in range(5)]) + F(E(0, 0, 4), "#ffb52e")
def pebble(c, k=1): return g(S(C((-26, 0), (-16, -16), (12, -18), (28, -4), (16, 10), (-14, 11)), c, dark(c, .72), 5), 0, 0, k)

def field(k):
    t = T_[k]; r = random.Random(k); W, H = 1080, 2400; s = F(R(0, 0, W, H, 0), t["g"])
    for i in range(20): s += F(rblob(r, r.uniform(0, W), 80 + i * 105 + r.uniform(-30, 30), r.uniform(120, 230), r.uniform(60, 110)), t["d"] if i % 2 else t["l"])
    # the road, or the mine rails
    xs = [560, 600, 530, 450, 470, 560, 590, 520, 500]; w = 118 if t.get("rail") else 142; lp = [(x - w - r.uniform(-14, 14), i * 270 - 40) for i, x in enumerate(xs)]; rp = [(x + w + r.uniform(-14, 14), i * 270 - 40) for i, x in enumerate(xs)]
    d = C(*(lp + rp[::-1]), t=1); s += g(F(d, dark(t["g"], .84)), 12, 14) + S(d, t["path"], t["pe"], 9, (-20, 0), dark(t["path"], .93))
    for i in range(12): y = 100 + i * 165; x = xs[min(8, y // 270)] + r.uniform(-60, 60); s += F(rblob(r, x, y, r.uniform(50, 84), r.uniform(18, 30)), dark(t["path"], .94))
    if t.get("rail"):
        pts = [(x, i * 270 - 40) for i, x in enumerate(xs)]; mid = lambda y: xs[max(0, min(7, int((y + 40) // 270)))] + (xs[max(1, min(8, int((y + 40) // 270) + 1))] - xs[max(0, min(7, int((y + 40) // 270)))]) * (3 * (q := ((y + 40) % 270) / 270) ** 2 - 2 * q ** 3)
        for y in range(0, 2080, 52): s += g(S(R(-70, -11, 140, 22, 6), "#8a5238", "#4a2418", 6, (0, -5)), mid(y), y)
        for dx in (-44, 44): dd = "M" + " L".join(f"{mid(y) + dx:.0f},{y}" for y in range(-20, 2100, 20)); s += L(dd, "#3a3f58", 19) + L(dd, "#aab8d4", 9)
    else:
        for i in range(11): y = 60 + i * 180; s += g(pebble(dark(t["path"], .88), r.uniform(.6, 1.1)), xs[min(8, y // 270)] + r.uniform(-100, 100), y)
    if t.get("pond"):
        for x, y, a, b in ((250, 420, 110, 46), (860, 700, 120, 52), (230, 1180, 120, 50), (850, 1500, 110, 46), (260, 1820, 100, 40)): s += S(rblob(r, x, y, a, b, 9, .1), t["pond"], "#2a6a64", 8, (0, 9), dark(t["pond"], .8)) + g(S(E(0, 0, 26, 12), "#7fd06a", GREEN_D, 5, (-2, -3)), x + 30, y + 4) + g(S(E(0, 0, 18, 9), "#7fd06a", GREEN_D, 5, (-2, -3)), x - 34, y - 8)
    for i in range(6):
        x, y = (r.uniform(200, 330) if i % 2 else r.uniform(780, 880)), 240 + i * 310
        if not t.get("pond"): s += g(S(R(-74, -50, 148, 100, 20), dark(t["g"], .92, .03), dark(t["g"], .72, .03), 7, (0, -8), inner="".join(F(R(-46, q, 92, 13, 6), dark(t["g"], .8, .03)) for q in (-32, -8, 16))), x, y, 1, r.uniform(-7, 7))
    for i in range(34):
        x, y = r.choice([r.uniform(150, 370), r.uniform(720, 930)]), 70 + i * 59; s += g(tuft(t["tuft"]) if i % 3 else g(flower(r.choice(t["fl"])), 0, 0, 1.2), x, y)
    # big things along both edges, cut by the screen
    items = [];
    for side in (0, 1):
        y = r.uniform(100, 180)
        while y < 2090: items.append((y, (r.uniform(-18, 62) if side == 0 else 1080 - r.uniform(-18, 62)), t["pr"](r), r.uniform(.92, 1.12))); y += r.uniform(108, 170)
    for y, x, p, z in sorted(items, key=lambda i: i[0]): s += g(p, x, y, z)
    # paving behind the wall
    c = t["wall"]; s += F(R(0, 2070, W, 330, 0), dark(c, .62))
    for row in range(6):
        for i in range(-1, 9): s += F(R(i * 136 + (row % 2) * 68 + 4, 2076 + row * 54, 128, 46, 12), dark(c, .72 if (i * 7 + row * 3) % 5 else .8))
    return s

def wall(k):
    t = T_[k]; c, st = t["wall"], dark(t["wall"], .32, 0, 1.2); hi, lo = lite(c, .35), dark(c, .86); s = F(R(0, 30, 1080, 20, 0), "#1b2a3a", .3)
    for x in (124, 196, 268, 340, 686, 758, 830, 902): s += S(R(x, 6, 54, 50, 10), hi, st, 8, (0, -10))
    r = random.Random(k); br = "".join(F(R(x, y, w, 22, 7), lo) for x, y, w in ((140, 92, 70), (222, 92, 40), (330, 78, 56), (170, 132, 60), (322, 136, 72), (706, 84, 60), (780, 120, 74), (870, 84, 66), (700, 146, 50), (890, 136, 46), (140, 176, 64), (300, 184, 70), (720, 184, 76), (880, 178, 60)))
    s += S(R(-20, 42, 1120, 200, 4), c, st, 9, (0, 0), inner=F(R(-20, 42, 1120, 18, 0), hi) + br)
    for x in (-34, 976): s += "".join(S(R(x - 6 + i * 50, 2, 44, 40, 9), hi, st, 8, (0, -10)) for i in range(3)) + S(R(x, 28, 138, 230, 12), c, st, 9, (-16, 0), inner=F(R(x, 28, 138, 18, 0), hi)) + F(R(x + 56, 92, 24, 58, 12), st)
    em = g(Q.I["flag_bg_" + "bg_" + k] if False else "", 0, 0)
    for x in (250, 830): s += S(P((x - 40, 42), (x + 40, 42), (x + 40, 140), (x, 170), (x - 40, 140)), t["ban"], None, 8, (-12, 0)) + S(R(x - 50, 32, 100, 18, 8), GOLD, GOLD_D, 7, (0, -5)) + S(P((x, 74), (x + 17, 98), (x, 122), (x - 17, 98)), "#fff3d6", GOLD_D, 6, (-4, -4))
    s += S("M420,250 V22 Q540,-18 660,22 V250Z", hi, st, 10, (-14, 0)) + S("M456,250 V96 Q456,30 540,30 Q624,30 624,96 V250Z", "#c07a45", "#432318", 10, (-8, 0), inner=L("M498,20 V250 M540,20 V250 M582,20 V250", "#8f5530", 6) + L("M440,112 H640 M440,196 H640", "#432318", 26) + L("M440,112 H640 M440,196 H640", "#7f8fb0", 14))
    return s + S(E(524, 154, 9), GOLD, GOLD_D, 5) + S(E(556, 154, 9), GOLD, GOLD_D, 5)


# ------------------------------------------------------------------ home march
SKY = dict(meadow=("#6fc8f5", "#c9f0ff", "#a8d8a0", "#7cc070"), mire=("#6a55c0", "#e0a0d8", "#7a68b8", "#4f8a94"), desert=("#5cc4e8", "#fff0b8", "#f0c078", "#e0a45c"), redrock=("#7cc4f0", "#ffe0b8", "#d88a5c", "#b85c40"), darkwood=("#2a3478", "#7a88d8", "#5a68b0", "#46549c"), hideout=("#e87aa0", "#ffd8a0", "#d08a6a", "#b8704a"), fortress=("#5aa8ec", "#e4f6ff", "#b0ccec", "#94b8e0"))
ROAD = dict(meadow=("#a5d66f", "#f3d49a"), mire=("#5aa892", "#b8a0d8"), desert=("#f2c677", "#fbe2a8"), redrock=("#d98a5c", "#f4c090"), darkwood=("#7088cc", "#c4d0f4"), hideout=("#d99a50", "#f6cc84"), fortress=("#c4dcf2", "#fff6e2"))
def tall(k): return dict(meadow=lambda: tree("#6fc05b", 74, "#ff6a5a"), mire=lambda: mush("#5fd8e4", 1.5), desert=lambda: g(cactus(), 0, 0, .98), redrock=lambda: g(tree("#e08a3c", 80), 0, 0), darkwood=lambda: pine("#5a72c8", "#dce6ff", .84), hideout=lambda: tree("#f0913c", 78), fortress=lambda: pine("#6aa8c0", "#ffffff", .84))[k]()
def low(k): return dict(meadow=lambda: bush("#7cc866", 1.1, "#ff6a5a"), mire=lambda: bush("#4a9a8a", 1.1, "#ff9cc0"), desert=lambda: rock("#d99a5a", 1.0), redrock=lambda: rock("#c06a48", 1.0), darkwood=lambda: bush("#6a82d0", 1.1), hideout=lambda: bush("#e0a040", 1.1), fortress=lambda: rock("#a8c0e4", 1.0))[k]()
def tiny(k): return dict(meadow=lambda: mush("#ff6a5a", .62), mire=lambda: mush("#b07ae8", .62), desert=lambda: pebble("#e0a868", 1.4), redrock=lambda: pebble("#b0603c", 1.4), darkwood=lambda: crystal("#a8b8ff", .62), hideout=lambda: g(barrel(), 0, 0, .56), fortress=lambda: snowp(.8))[k]()
def road(k):
    """384 x 864 logical: 768 rows of road that wrap around, then three things for the verge (96 x 96, feet on row 84)"""
    gc, pc = ROAD[k]; r = random.Random(k + "r"); s = F(R(0, 0, 384, 768, 0), gc)
    for i in range(70):
        x, y, rx, ry, c = r.choice([r.uniform(-6, 84), r.uniform(300, 390)]), i * 768 / 70, r.uniform(12, 30), r.uniform(5, 11), dark(gc, .92) if i % 2 else lite(gc, .22)
        for o in (-768, 0, 768): s += F(E(x, y + o, rx, ry), c)
    e = lambda sd, y: 192 + sd * (91 + 6 * math.sin(6 * y * math.tau / 768 + sd) + 3 * math.sin(13 * y * math.tau / 768)) + 6 * math.sin(4 * y * math.tau / 768)
    ys = range(-8, 777, 6); pts = [(e(-1, y), y) for y in ys] + [(e(1, y), y) for y in reversed(ys)]; d = P(*pts); s += F(d, dark(pc, .62, -.01)).replace("/>", ' transform="translate(192 0) scale(1.075 1) translate(-192 0)"/>') + F(d, dark(pc, .9)) + F(d, pc).replace("/>", ' transform="translate(192 0) scale(.94 1) translate(-192 0)"/>')
    for i in range(54):
        x, y = r.uniform(116, 268), i * 768 / 54
        for o in (-768, 0, 768): s += (F(E(x, y + o, r.uniform(5, 13), 2.6), dark(pc, .92)) if i % 6 else g(pebble(dark(pc, .84), .24), x, y + o))
    s = clip(R(0, 0, 384, 768, 0), s)
    for i, f in enumerate((tall, low, tiny)): s += g(f(k), 48 + 96 * i, 768 + 84, .36 if i == 0 else .4)
    return s
def hills(c, y, seed, amp=26, n=7, w=540):
    r = random.Random(seed); p = [(-20, 560), (-20, y)] + [(i * w / n + r.uniform(-14, 14), y - r.uniform(0, amp) * (1 if i % 2 else .3)) for i in range(n + 1)] + [(w + 20, y), (w + 20, 560)]; return S(C(*p, t=.8), c, dark(c, .74), 3, (0, 4), lite(c, .12))
def cloudp(x, y, k, c="#ffffff"): return g(F(cloud(50, 17, 8), c, .92) + F(E(-14, -12, 22, 15), c, .92) + F(E(16, -9, 18, 12), c, .92), x, y, k)
def tower(x, y, w, h, c, roof, k=0):
    st = dark(c, .36); s = S(R(x - w / 2, y - h, w, h + 8, 2), c, st, 3.4, (-4, 0), inner="".join(F(R(x - w / 2 + 6 + (i % 2) * w * .4, y - h + 14 + i * 15, w * .26, 5, 2), dark(c, .87)) for i in range(int(h // 16)))) + F(R(x - 3.6, y - h + 20, 7.2, 13, 3.6), "#3a2438")
    return s + (S(P((x - w / 2 - 7, y - h + 2), (x, y - h - 36), (x + w / 2 + 7, y - h + 2)), roof, None, 3.4, (-4, 0)) + L(f"M{x},{y - h - 36} V{y - h - 54}", "#3a2438", 2.6) + S(P((x, y - h - 54), (x + 18, y - h - 48), (x, y - h - 42)), "#ffcf3f", GOLD_D, 2.2, (0, -1)) if roof else "".join(S(R(x - w / 2 - 3 + i * (w + 6) / 3, y - h - 9, (w + 6) / 3 - 2.6, 12, 2), lite(c, .2), st, 3, (0, -2)) for i in range(3)))
BOSS = dict(meadow="thorn_boar", mire="mire_gnash", desert="sand_tyrant", redrock="rock_cinderjaw", darkwood="howl_moonfang", hideout="band_raven", fortress="fort_king")
BHEAD = dict(meadow=foes.boarhead, mire=foes.gnashhead, desert=foes.tyrhead, redrock=foes.cjhead, darkwood=foes.mfhead, hideout=foes.rvhead, fortress=foes.kghead)
def vista(k):
    """540 x 540 square: sky, hills and the boss's castle with his face over the gate. The crest of the road starts near row 480."""
    a, b, h1, h2 = SKY[k]; s = "".join(F(R(0, i * 27, 540, 28, 0), mix(a, b, i / 15)) for i in range(16)); r = random.Random(k + "v")
    if k in ("darkwood", "mire"): s += "".join(F(E(r.uniform(0, 540), r.uniform(80, 300), 1.6), "#fff", .8) for _ in range(40)) + glow(420, 170, 52, "#fff6d0") + S(E(420, 170, 30), "#fff6d0", "#e0d0a0", 2.4, (-4, -4))
    else: s += "".join(F(P((430, 165), (430 + 300 * math.cos(q), 165 + 300 * math.sin(q)), (430 + 300 * math.cos(q + .14), 165 + 300 * math.sin(q + .14))), "#fff", .13) for q in [i * .39 for i in range(16)]) + S(E(430, 165, 30), "#fff0a0", "#f0b840", 2.8, (-4, -4))
    s += cloudp(92, 190, 1.0) + cloudp(300, 148, .74) + cloudp(500, 236, .9) + cloudp(16, 262, .7) + hills(mix(h1, b, .4), 330, k + "1", 74, 8) + hills(h1, 366, k + "2", 48, 7)
    c = T_[k]["wall"]; roof = dict(meadow="#d8433f", mire="#4a5ac0", desert="#2f86c8", redrock="#8f2c24", darkwood="#7a4bc2", hideout="#c7303c", fortress="#3f6fe0")[k]; X, Y = 270, 440; cs = ""
    for q in (-1, 1): cs += tower(X + q * 150, Y - 6, 44, 96, dark(c, .92), roof) + tower(X + q * 104, Y, 52, 132, c, None if k in ("redrock", "desert") else roof)
    cs += S(R(X - 152, Y - 74, 304, 88, 4), c, dark(c, .36), 3.8, (0, 0), inner=F(R(X - 152, Y - 74, 304, 9, 0), lite(c, .35)) + "".join(F(R(X - 140 + (i * 47) % 280, Y - 56 + (i % 4) * 16, 24, 7, 3), dark(c, .88)) for i in range(16)))
    cs += "".join(S(R(X - 156 + i * 29, Y - 90, 20, 18, 3), lite(c, .2), dark(c, .36), 3.2, (0, -3)) for i in range(11)) + S(P((X - 66, Y + 12), (X - 60, Y - 158), (X + 60, Y - 158), (X + 66, Y + 12)), lite(c, .12), dark(c, .36), 4.4, (-7, 0))
    cs += S(f"M{X - 34},{Y + 14} V{Y - 34} Q{X},{Y - 72} {X + 34},{Y - 34} V{Y + 14}Z", "#3a1a30", dark(c, .3), 4.4, (0, 0), inner=F(f"M{X - 24},{Y + 14} V{Y - 26} Q{X},{Y - 56} {X + 24},{Y - 26} V{Y + 14}Z", "#ff9b3d") + F(f"M{X - 13},{Y + 14} V{Y - 14} Q{X},{Y - 38} {X + 13},{Y - 14} V{Y + 14}Z", "#ffe173"))
    if k == "hideout": cs += g(foes.rvwings(Pose()), X, Y - 48, .42)
    if k in ("meadow", "darkwood"): cs += g(foes.mane("#f0483f" if k == "meadow" else "#8f86d8", "#4b0f1c" if k == "meadow" else "#3a2a70"), X, Y - 28, .38)
    cs += g(BHEAD[k](Pose()), X, Y - 28, .38)
    for q in (-1, 1): cs += S(P((X + q * 104 - 11, Y - 92), (X + q * 104 + 11, Y - 92), (X + q * 104 + 11, Y - 48), (X + q * 104, Y - 38), (X + q * 104 - 11, Y - 48)), T_[k]["ban"], None, 3, (-3, 0))
    s += cs + hills(h2, 452, k + "3", 12, 6) + F(P((236, 446), (304, 446), (360, 545), (180, 545)), ROAD[k][1]) + L("M236,446 L180,545 M304,446 L360,545", dark(ROAD[k][1], .7), 4)
    items = sorted([(r.uniform(446, 500), r.choice([r.uniform(-6, 168), r.uniform(372, 546)])) for _ in range(15)])
    for y, x in items: s += g(tall(k) if r.random() < .72 else low(k), x, y, .3 + (y - 440) * .0024)
    return s


# ------------------------------------------------------------------ menus
def pattern(c, c2, icons, W=1080, H=2400, op=.16, step=190):
    s = F(R(0, 0, W, H, 0), c); n = 0
    for j in range(-1, H // step + 2):
        for i in range(-1, W // step + 2):
            x, y = i * step + (j % 2) * step / 2, j * step; s += g(F(P((0, -step / 2), (step / 2, 0), (0, step / 2), (-step / 2, 0)), c2, .3), x, y) if (i + j) % 2 == 0 else ""
            s += f'<g opacity="{op}">' + g(icons[(i * 3 + j * 5) % len(icons)], x, y, .62, -14 if (i + j) % 2 else 14) + "</g>"; n += 1
    return s
def silhouette(k):
    return dict(star=F(star(5, 46, 22), "#fff"), sword=F(P((-6, 40), (-6, 14), (-22, 14), (-22, 4), (-7, 4), (-7, -34), (0, -46), (7, -34), (7, 4), (22, 4), (22, 14), (6, 14), (6, 40)), "#fff"), skull=F(C((0, -42), (38, -28), (42, 6), (26, 22), (24, 40), (-24, 40), (-26, 22), (-42, 6), (-38, -28)), "#fff"), coin=F(E(0, 0, 36), "#fff"), spark=F(star(4, 44, 13), "#fff"), heart=F("M0,40 C-52,8 -46,-38 -18,-36 C-6,-35 0,-24 0,-20 C0,-24 6,-35 18,-36 C46,-38 52,8 0,40Z", "#fff"))[k]
def slotbg():
    s = pattern("#5b3fb0", "#6a4cc4", [silhouette("star"), silhouette("coin"), silhouette("spark")], 1080, 900, .1, 170)
    s += F(R(0, 0, 1080, 40, 0), INK) + F(R(0, 6, 1080, 26, 0), "#ffb52e") + F(R(0, 6, 1080, 8, 0), "#ffe08a") + "".join(F(E(30 + i * 60, 19, 7), "#fff6cf") + F(E(30 + i * 60, 19, 7), "#c97b18", .0) for i in range(18))
    s += F(R(0, 40, 1080, 16, 0), "#1b1420", .3) + F(R(0, 706, 1080, 200, 0), "#3a2880") + F(R(0, 700, 1080, 8, 0), INK) + F(R(0, 708, 1080, 6, 0), "#7f63dc")
    return s

jobs = []
for k in T_:
    if only and k != only: continue
    if "field" in part: jobs.append((field(k), 1080, 2400, [f"Bg/Field/bg_{k}.png"], False))
    if "wall" in part: jobs.append((wall(k), 1080, 216, [f"Bg/Field/wall_bg_{k}.png"], True))
    if "home" in part: jobs += [(g(road(k), 0, 0, 3), 1152, 2592, [f"Home/March/bg_{k}.png"], True), (g(vista(k), 0, 0, 2), 1080, 1080, [f"Home/March/bg_{k} 1.png"], False)]
if "menu" in part:
    jobs += [(pattern("#6f86ea", "#7d94f4", [silhouette(k) for k in ("star", "sword", "coin", "spark", "heart")]), 1080, 2400, ["Bg/bg_home.png"], False), (pattern("#b06ad8", "#bd7ae4", [silhouette(k) for k in ("skull", "star", "spark", "sword")]), 1080, 2400, ["Bg/Field/bg_home.png"], False), (slotbg(), 1080, 900, ["Bg/Field/bg_slot.png"], False)]
ims = render([(s, w, h) for s, w, h, _, _ in jobs], page=2600, workers=5)
for (s, w, h, ps, alpha), im in zip(jobs, ims):
    for p in ps: save(im if alpha else im.convert("RGB"), ART / p)
print(len(jobs), "backdrops")
if "sheet" in args: contact(ims, 7, 260, 580, args[-1], (60, 60, 80))
