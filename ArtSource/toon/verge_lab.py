"""Takes for the two verges of the home march: fewer, smaller things beside the road, and a new tree for camp 1. Picked: B, tree 1 (build_bg.VERGE, HomeMarch.cs).
python verge_lab.py OUTDIR SCREENSHOT [props]      the screenshot: campaign page, 1080 x 1920 (its buttons are cut out for the preview)
Writes preview.html (the march in motion, the same maths as HomeMarch.cs). props: only the sheet of the drawings."""
import sys, pathlib, io, base64, json
OUT = pathlib.Path(sys.argv[1]); SHOT = sys.argv[2]; ONLY = sys.argv[3:]; sys.argv = sys.argv[:1]
from build_bg import *
import vista as V
from PIL import ImageDraw
OUT.mkdir(parents=True, exist_ok=True)
NAMES = dict(meadow="Camp 1", mire="Camp 2", desert="Camp 3", redrock="Camp 4", darkwood="Camp 5", hideout="Camp 6", fortress="Camp 7")


# ------------------------------------------------------------------ before
def tall1(k): return dict(meadow=lambda: tree("#6fc05b", 74, "#ff6a5a"), mire=lambda: mush("#5fd8e4", 1.5), desert=lambda: g(cactus(), 0, 0, .98), redrock=lambda: g(tree("#e08a3c", 80), 0, 0), darkwood=lambda: pine("#5a72c8", "#dce6ff", .84), hideout=lambda: tree("#f0913c", 78), fortress=lambda: pine("#6aa8c0", "#ffffff", .84))[k]()
def low1(k): return dict(meadow=lambda: bush("#7cc866", 1.1, "#ff6a5a"), mire=lambda: bush("#4a9a8a", 1.1, "#ff9cc0"), desert=lambda: rock("#d99a5a", 1.0), redrock=lambda: rock("#c06a48", 1.0), darkwood=lambda: bush("#6a82d0", 1.1), hideout=lambda: bush("#e0a040", 1.1), fortress=lambda: rock("#a8c0e4", 1.0))[k]()
def tiny1(k): return dict(meadow=lambda: mush("#ff6a5a", .62), mire=lambda: mush("#b07ae8", .62), desert=lambda: pebble("#e0a868", 1.4), redrock=lambda: pebble("#b0603c", 1.4), darkwood=lambda: crystal("#a8b8ff", .62), hideout=lambda: g(barrel(), 0, 0, .56), fortress=lambda: snowp(.8))[k]()
def road1(k):
    """384 x 968 logical: 768 rows of road that wrap around, then the six things of the verge, 3 x 2 cells of 128 x 100, feet 88 below the top of a cell"""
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
    return s


# ------------------------------------------------------------------ drawings of the takes that were not picked
def blossom(c="#ff9dbd"): return tree2(c, "#7a4a44") + "".join(g(petal5("#fff"), x, y, k) for x, y, k in ((-52, -112, .9), (26, -164, 1), (42, -98, .8), (-12, -128, .8))) + "".join(g(F(E(0, 0, 6, 4), "#ffc4d8"), x, y, 1, a) for x, y, a in ((-54, -4, 20), (46, 4, -30), (-24, 12, 0)))
def apple(k=1): return g(L("M0,-9 Q1,-18 5,-22", "#5a3018", 5) + S(C((0, -9), (12, -11), (15, 2), (8, 14), (0, 12), (-8, 14), (-15, 2), (-12, -11)), "#f0483f", "#5e1016", 5.5, (-3, -3)) + F(E(-6, -3, 3, 4), "#ffb0a0") + F("M4,-17 q12,-8 18,2 q-12,6 -18,-2Z", "#8fdc6a"), 0, 0, k)
def appletree(): return tree2("#62b850") + g(apple(), -56, -82, 1, 10) + g(apple(), 14, -72, 1, -8) + g(apple(.9), 60, -96, 1, -6)
def fence(): return sh(104, 11) + L("M-96,-30 H96", WOOD_D, 24) + L("M-96,-30 H96", "#c98a55", 11) + L("M-92,-58 L94,-66", WOOD_D, 24) + L("M-92,-58 L94,-66", "#c98a55", 11) + "".join(g(S(P((-13, 4), (-13, -80), (0, -94), (13, -80), (13, 4)), "#b8753f", WOOD_D, 8, (-6, -2)), x, 0, 1, a) for x, a in ((-62, -5), (0, 2), (62, 6)))
def signpost(): return sh(36, 10) + S(R(-9, -132, 18, 136, 5), WOOD, WOOD_D, 8, (-5, 0)) + g(S(P((-62, -28), (38, -28), (66, 0), (38, 28), (-62, 28), (-50, 0)), "#d99a5c", WOOD_D, 9, (-5, -7), inner=L("M-44,16 H20 M-30,-16 H-8", "#b8753f", 5)) + g(S(E(0, -4, 17, 15), BONE, BONE_D, 5) + S(R(-9, 6, 18, 10, 3), BONE, BONE_D, 5) + F(E(-6, -4, 4.4), "#2a1216") + F(E(6, -4, 4.4), "#2a1216"), -4, 0), 2, -104, 1, -7)
def sheep(): return sh(62, 13) + L("M-26,-22 V0 M-8,-20 V2 M18,-20 V2 M34,-22 V0", "#33262e", 13) + S(cloud(48, 32, 10, 0, -48), "#fff8ec", "#6a5a64", 8, (-8, -9), "#dccfd6") + S(C((38, -84), (62, -80), (72, -58), (62, -38), (46, -40), (36, -60)), "#4a3a44", "#241a22", 7, (-4, -4)) + S(C((36, -76), (18, -84), (16, -70), (34, -66)), "#4a3a44", "#241a22", 6, (-2, -3)) + S(cloud(17, 11, 6, 46, -86), "#fff8ec", "#6a5a64", 6, (-3, -4)) + S(E(52, -64, 7.5), "#fff", "#241a22", 3, (0, 0)) + S(E(66, -63, 6), "#fff", "#241a22", 3, (0, 0)) + F(E(54, -62, 3), "#241a22") + F(E(65, -60, 2.6), "#241a22") + L("M58,-42 q12,2 18,-6", "#7cc866", 5)
def bullskull(): return sh(56, 12) + g(L("M-26,-56 C-60,-54 -72,-72 -66,-94 M26,-56 C60,-54 72,-72 66,-94", BONE_D, 25) + L("M-26,-56 C-60,-54 -72,-72 -66,-94 M26,-56 C60,-54 72,-72 66,-94", "#e8d0a0", 11) + S(C((-34, -66), (0, -74), (34, -66), (30, -36), (18, -4), (-18, -4), (-30, -36)), BONE, BONE_D, 8, (-6, -5)) + F(E(-15, -44, 8, 9), "#5a2a1c") + F(E(15, -44, 8, 9), "#5a2a1c") + F(E(-6, -14, 3, 5), "#5a2a1c") + F(E(6, -14, 3, 5), "#5a2a1c"), 0, 2, 1, -8)
def snowman(): c, s = "#f7fbff", "#4a6a9c"; return sh(48, 12) + L("M-34,-62 L-66,-86 M34,-62 L66,-92", "#5a3a22", 8) + S(E(0, -32, 40, 36), c, s, 8, (-8, -8), "#c4d8f0") + S(E(0, -92, 30), c, s, 8, (-7, -7), "#c4d8f0") + L("M-26,-70 Q0,-58 26,-70 M14,-64 L20,-42", "#e2443f", 13) + F(E(-9, -98, 4), "#20304c") + F(E(11, -98, 4), "#20304c") + S(P((0, -92), (30, -84), (0, -82)), "#ff9b3d", "#7a3410", 4, (0, -2)) + S(P((-24, -112), (-18, -146), (18, -146), (24, -112)), "#5b6480", "#232a44", 7, (-5, -4)) + L("M-34,-112 H34", "#232a44", 12)
TREES = [("Hiện tại", lambda: tree("#6fc05b", 74, "#ff6a5a")), ("1. Tán mây", tree2), ("2. Bạch dương", poplar), ("3. Hoa anh đào", blossom), ("4. Táo vẽ lại", appletree)]

# what stands beside the road: tall, tall2, low, tiny, grass, flowers, three landmarks
KIT = dict(
    meadow=[tree2, poplar, lambda: bush2("#7cc866", "#fff"), lambda: mush("#ff6a5a", .62), fence, signpost, sheep],
    mire=[lambda: mush("#5fd8e4", 1.35), lambda: tree2("#4a9a9a", "#6a4a5a"), reeds, lambda: mush("#b07ae8", .62), lambda: lamp("#9fffd0"), deadtree, lambda: rock("#7a8ab0", .9)],
    desert=[cactus, lambda: palm(1.25, 12), lambda: rock("#d99a5a", .85), lambda: pebble("#e0a868", 1.4), bullskull, pillar, lambda: banner("#2f86c8")],
    redrock=[lambda: tree2("#e08a3c"), lambda: crystal("#a56be0", .9), lambda: rock("#c06a48", .85), lambda: pebble("#b0603c", 1.4), cart, lamp, crate],
    darkwood=[lambda: pine("#5a72c8", "#dce6ff", .84), deadtree, lambda: bush2("#6a82d0"), lambda: crystal("#a8b8ff", .62), lamp, lambda: mush("#6fd0f5", 1.1), stump],
    hideout=[lambda: tree2("#f0913c"), lambda: tree2("#a8b048"), lambda: bush2("#e0a040"), lambda: g(barrel(), 0, 0, .56), lambda: g(tent(), 0, 0, .95), lambda: banner("#c7303c"), crate],
    fortress=[lambda: pine("#6aa8c0", "#ffffff", .84), lambda: pine("#5a94b4", "#ffffff", .7), lambda: rock("#a8c0e4", .85), lambda: snowp(.8), snowman, lambda: lamp("#8fe9ff"), lambda: g(igloo(), 0, 0, .95)])
def cells(k):
    a, b, c, d, *land = KIT[k]; t = T_[k]
    return [tall1(k), low1(k), tiny1(k), a(), b(), c(), d(), grass(mix(ROAD[k][0], t["tuft"], .55)), posies(t["tuft"], t["fl"]), *[f() for f in land]]

# ------------------------------------------------------------------ where they stand: a along the loop of 768, side, distance to the road, kind, size, mirrored
TALL, TALL2, LOW, TINY, GRASS, FLOWERS, LAND = 3, 4, 5, 6, 7, 8, 9
def now():
    r = []
    for j in range(96):
        kind = 0 if j % 12 in (0, 5) else 2 if j % 5 < 2 else 1; r.append((j * 8 + j * 37 % 7, 1 if j % 2 else -1, 48 if kind == 0 else 14 + j % 15 if kind == 1 else j % 8 - 2, kind, (1.54 + (j * 17 % 11) * .075) * (.9 if kind == 0 else 1), 0))
    return r
def take_a():     # the same even rhythm, half as many, a third smaller, nothing on the road
    r = random.Random(3); o = []
    for j in range(44):
        kind = (TALL, TINY, LOW, GRASS, LOW, TINY, TALL2, GRASS)[(j // 2 * 3 + j % 2 * 5) % 8]; o.append((j * 768 / 44 + r.uniform(-4, 4), 1 if j % 2 else -1, {TALL: 38, TALL2: 34, LOW: 21, TINY: 12, GRASS: 9}[kind] + r.uniform(-2, 4), kind, r.uniform(1.02, 1.22), r.random() < .5))
    return o
def take_b():     # groves and open ground take turns, left and right out of step
    r = random.Random(8); o = []; n = 6; st = 768 / n
    for sd in (-1, 1):
        for i in range(n):
            a = i * st + (0 if sd < 0 else st / 2) + r.uniform(-9, 9); q = r.random() < .5
            o += [(a, sd, 41, TALL2 if i % 3 == 1 else TALL, 1.3, q), (a - 13, sd, 23, LOW, .98, q), (a - 23, sd, 11, TINY if i % 2 else GRASS, .95, q)]
            if i % 2: o.append((a + 13, sd, 60, TALL, 1.12, not q))
            o += [(a - 52, sd, 14, FLOWERS, .9, q), (a - 60, sd, 27, GRASS, 1, not q), (a - 78, sd, 9, GRASS, .85, q), (a - 86, sd, 38, FLOWERS, .85, not q)]
    return o
def take_c():     # low grass beside the road, one landmark at a time, trees only in the back
    r = random.Random(5); o = []
    for i in range(9): sd = -1 if i % 2 else 1; a = i * 768 / 9; o += [(a, sd, 24, LAND + i % 3, 1.14, sd > 0), (a - 12, sd, 9, GRASS, .9, 0), (a + 14, sd, 46, LOW, .95, 0), (a + 10, -sd, 46, TALL if i % 3 else TALL2, 1.2, i % 2)]
    for i in range(24): o.append((i * 32 + r.uniform(-6, 6), 1 if i % 2 else -1, r.uniform(7, 30), GRASS if i % 3 else FLOWERS, r.uniform(.75, .95), i % 4 < 2))
    return o
TAKES = [("now", "Hiện tại", now()), ("A", "A. Thưa đều", take_a()), ("B", "B. Cụm và khoảng trống", take_b()), ("C", "C. Điểm nhấn", take_c())]

def uri(im, q=88): b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=5); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
CELL, CK, FOOT = 144, 4, 126
def cell_svg(s, i): return g(s, 72 * CK, FOOT * CK, (.36 if i in (0, TALL) else .4) * CK)

def ui():
    """the buttons of a real screenshot, the camp's name and number are written again by the page"""
    im = Image.open(SHOT).convert("RGBA"); m = Image.new("L", (im.width * 2, im.height * 2), 0); d = ImageDraw.Draw(m)
    for x0, y0, x1, y1, r in ((0, 0, 1080, 150, 0), (0, 1720, 1080, 1920, 0), (11, 158, 320, 236, 26), (376, 156, 704, 238, 26), (760, 158, 1070, 236, 26), (276, 330, 804, 402, 28), (12, 300, 164, 456, 26), (916, 300, 1068, 456, 26), (224, 1390, 528, 1540, 28), (552, 1390, 856, 1540, 28), (224, 1546, 856, 1710, 32)): d.rounded_rectangle((x0 * 2, y0 * 2, x1 * 2 - 1, y1 * 2 - 1), r * 2, fill=255)
    im.putalpha(m.resize(im.size, Image.LANCZOS)); ImageDraw.Draw(im).rectangle((452, 176, 628, 214), fill=im.getpixel((430, 195))); return im

if __name__ == "__main__":
    if "props" in ONLY:
        q = [g(f(), 150, 250, 1.1) for _, f in TREES]; ims = render([(s, 300, 290) for s in q]); contact(ims, 5, 300, 290, OUT / "_trees.png", (165, 214, 111))
        al = [(g(s, 130, 210, 1), 260, 240) for k in T_ for s in cells(k)[3:]]; contact(render(al), 9, 200, 185, OUT / "_props.png", (190, 200, 170)); sys.exit()
    jobs = []
    for k in T_:
        jobs += [(g(road1(k), 0, 0, 3), 1152, 2304), (g(road(k), 0, 0, 3), 1152, 2304), ]
        new = V.tall, V.low; V.tall, V.low = tall1, low1; jobs.append((g(V.vista(k, 46), 0, 0, 2), 1080, 1080)); V.tall, V.low = new; jobs.append((g(V.vista(k), 0, 0, 2), 1080, 1080))
        jobs.append(("".join(g(clip(R(0, 0, CELL * CK, CELL * CK, 0), cell_svg(s, i)), i % 4 * CELL * CK, i // 4 * CELL * CK) for i, s in enumerate(cells(k))), CELL * CK * 4, CELL * CK * 3))
    ims = iter(render(jobs, page=2600, workers=4)); maps = {}
    for k in T_: r1, r2, v1, v2, at = (next(ims) for _ in range(5)); maps[k] = dict(name=NAMES[k], road=[uri(r1), uri(r2)], vista=[uri(v1.convert("RGB")), uri(v2.convert("RGB"))], props=uri(at, 92))
    team = [uri(Image.open(ART / f"Home/Walk/hero_{h}_f1.png").convert("RGBA")) for h in ("knight", "axe", "hook", "necro", "tink")]
    font = base64.b64encode((HERE / "font/ToonFont-Black.ttf").read_bytes()).decode()
    data = dict(maps=maps, takes=[dict(id=i, name=n, items=t) for i, n, t in TAKES], team=team, ui=uri(ui(), 92))
    html = (HERE / "verge_lab.html").read_text(encoding="utf8").replace("/*DATA*/null", json.dumps(data)).replace("/*FONT*/", font)
    (OUT / "preview.html").write_text(html, encoding="utf8"); print("preview", len(html) // 1024, "KB")
