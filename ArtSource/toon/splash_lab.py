"""Simpler takes of the loading picture. The user picked B on 2026-12-28: build_splash.py puts it into the game.
python splash_lab.py OUTDIR [A,B,C]
Every take is drawn in the three layers of build_splash.py (back, scene, logo) and put together with the numbers of LoadingScreen.Layout,
so a picked take fits the game as it is. The bar is cut out of a real screenshot, the old picture (JACKPOT) is drawn anew. Also draws compare_1920.png and compare_2400.png."""
from brand_lab import *
from PIL import ImageChops, ImageDraw, ImageStat
W, H = 1400, 1760      # the scene; its lower edge is the lower edge of the screen, the bar covers rows 1550..1700: feet stay above 1500
SHOT = ROOT / "Tools/dev/shots_upgrade_heroes/000_loading_1920.png"      # the 2400 one there was taken a frame too early, with the layout of 2160

def back_(sky, disc): return F(R(0, 0, 1080, 2640, 0), sky) + F(E(540, 2640 - 1010, 610), disc)
def ground(col, st, lit): return S(C((-300, 1520), (0, 1440), (350, 1405), (700, 1395), (1050, 1405), (1400, 1440), (1700, 1520), (1700, 2100), (-300, 2100), t=.8), col, st, 12, (0, 18), lit)
def shadow(x, y, rx, col): return F(E(x, y, rx, rx * .11), col, .55)

# ------------------------------------------------------------------ A: the knight of the app icon, all of him, pulls his own lever
def fist(x, y, r=62): return S(E(x, y, r), SKIN, INK, 24, (-12, -14), "#e2a06a")
def knight():
    """icon_b_front of brand_lab.py with a body and feet; 1024 units wide, feet at y = 1250"""
    s = "".join(S(f"M{x - 78},1110 H{x + 78} V1206 Q{x + 78},1250 {x + 40},1250 H{x - 56} Q{x - 90},1246 {x - 78},1200Z", "#3a3350", INK, 26, (-14, -10)) for x in (372, 652))
    arm = "M846,640 C930,640 930,560 926,330"
    s += L(arm, INK, 74) + L(arm, STEEL_S, 36) + L("M846,634 C920,634 922,560 918,330", STEEL_L, 14) + S(E(922, 268, 82), "#ff4a4a", INK, 26, (-14, -16), "#c4232c") + F(E(894, 238, 24, 17), "#fff", .95)
    s += g(crest.plume("#ff9330", "#7c2d0c", sw=6.6), 512, 112, 3.1)
    body = "M176,560 C176,500 848,500 848,560 V880 C848,1080 720,1170 512,1170 C304,1170 176,1080 176,880Z"
    s += S(body, SKIN, INK, 30, (-18, -16), "#e2a06a", inner=F(R(150, 968, 724, 240, 0), BLUE) + F(P((800, 968), (900, 968), (900, 1200), (640, 1200)), dark(BLUE, .8)) + F(R(150, 948, 724, 34, 0), GOLD) + F(R(150, 1068, 724, 40, 0), "#8a4b2a"))
    s += S(E(512, 862, 98, 68), "#7c2030", INK, 22, (0, 0), inner=F(R(390, 786, 250, 38, 0), "#fff") + F(E(512, 924, 70, 38), "#ff7d86"))
    s += S("M150,560 C150,290 300,130 512,130 C724,130 874,290 874,560Z", STEEL, INK, 30, (-34, -20), STEEL_S, inner=F("M250,470 C260,330 330,240 420,206 C370,300 350,380 350,480Z", "#f3f8ff"))
    s += g(crest.holder(GOLD, INK, 6.8), 512, 100, 3.8) + S(P((462, 128), (562, 128), (572, 470), (452, 470)), GOLD, INK, 26, (-20, 0), "#e2952a")
    s += S(R(112, 438, 800, 342, 74), GOLD, INK, 30, (0, -22), "#d97f22", inner=F(R(150, 454, 724, 24, 12), "#fff0a8"))
    for x in (166, 402, 638): s += S(R(x, 508, 220, 208, 34), "#fffaf0", "#6b2410", 18, (0, 0), inner=F(R(x, 500, 220, 36, 0), "#dccfb8") + F(R(x, 688, 220, 36, 0), "#dccfb8"))
    for f in (False, True): s += g(S("M36,556 L190,612 C196,664 160,690 118,684 C70,678 40,630 36,556Z", INK, INK, 12, (0, 0)) + F("M62,592 L172,632 C168,660 146,668 122,662 C90,656 70,630 62,592Z", "#ffd23f"), 858 if f else 166, 0, 1, 0, f)
    s += seven(512, 688, 214)
    return s + g(weapons.sword(st=INK, gst=INK), 92, 960, 4.4, -9) + fist(92, 960) + fist(930, 352, 60)
def scene_a(): return ground("#4a2298", "#2a1160", "#6a3cc4") + shadow(700, 1488, 400, "#1d0c48") + g(knight(), 700 - 504 * .93, 1488 - 1250 * .93, .93)

# ------------------------------------------------------------------ B: one machine, the middle reel holds Rowan
def machine_b():
    """feet at (0, 0), 1080 high; the middle reel is larger: he has pushed it open"""
    s = g(S(R(-34, -90, 70, 190, 26), "#a3b2de", INK, 22, (-10, 0)) + L("M8,0 C76,-30 92,-150 94,-270", INK, 60) + L("M8,0 C76,-30 92,-150 94,-270", STEEL_L, 28) + S(E(94, -320, 76), "#ffd23f", INK, 22, (-13, -15), "#e2952a") + F(E(68, -348, 21, 15), "#fff"), 380, -400)
    s += S("M-376,-40 V-690 C-376,-960 -210,-1080 0,-1080 C210,-1080 376,-960 376,-690 V-40Z", "#e2303c", INK, 26, (-28, -14), inner=F("M-326,-700 C-322,-880 -230,-990 -90,-1026 C-190,-950 -254,-860 -262,-700Z", "#ff7a6a"))
    s += S(R(-410, -96, 820, 96, 36), "#8f1c2c", INK, 26, (0, -16)) + S(R(-210, -196, 420, 58, 28), "#3a1230", INK, 20, (0, 0))
    s += S(R(-412, -676, 824, 432, 64), GOLD, INK, 26, (0, -20), "#d97f22", inner=F(R(-370, -662, 740, 22, 11), "#fff0a8"))
    for x in (-376, 186): s += S(R(x, -606, 190, 292, 34), "#fffaf0", "#6b2410", 18, (0, 0), inner=F(R(x, -616, 190, 52, 0), "#dccfb8") + F(R(x, -366, 190, 56, 0), "#dccfb8")) + seven(x + 95, -386, 214)
    return s + S(R(-168, -632, 336, 344, 40), "#4a2298", "#6b2410", 18, (0, 0))
def scene_b():
    p = Pose(eye="mad", mouth=1); y, k = -284, 2.85; low = "M-1000,-3000 H1000 V-522 H159 V-326 Q159,-297 130,-297 H-130 Q-159,-297 -159,-326 V-522 H-1000Z"      # cut off by the window below the brim of his helmet
    who = clip(low, unit("knight_f1", p, 0, y, k, R=None, L=None, hc=None, feet=None))
    arms = g(weapons.sword(), 262, -640, 2.9, 20) + "".join(g(rig.hand(SKIN, 15), x, yy, 3) for x, yy in ((262, -640), (-250, -630)))
    return ground("#1c4fa8", "#0f2a63", "#3576d8") + shadow(635, 1486, 480, "#0b2152") + g(machine_b() + who + arms, 635, 1486, .96)

# ------------------------------------------------------------------ C: the lever is too big for him
def scene_c():
    rod = "M330,1440 C330,980 330,500 640,410 C760,376 850,392 930,440"
    s = L(rod, INK, 104) + L(rod, STEEL_S, 58) + L("M320,1440 C320,980 322,496 636,400 C752,366 838,378 916,424", STEEL_L, 22)
    s += S(E(985, 494, 128), "#ff4a4a", INK, 28, (-20, -24), "#c4232c") + F(E(940, 444, 38, 27), "#fff", .95)
    s += S(R(160, 1376, 340, 124, 50), GOLD, INK, 26, (0, -24), "#d97f22", inner=F(R(190, 1390, 280, 20, 10), "#fff0a8")) + S(R(246, 1356, 168, 58, 29), "#3a1230", INK, 20, (0, 0))
    s += L("M330,1390 V1300", INK, 104) + L("M330,1390 V1290", STEEL_S, 58) + L("M320,1390 V1290", STEEL_L, 22)
    p = Pose(eye="wow", mouth=1, lean=6, lag=-7, fL=(-14, 2, 28), fR=(18, 2, -30), sy=1.05, sx=.97)
    s += unit("knight_f1", p, 700, 1235, 2.95, R=None, L=None, hc=None) + "".join(g(rig.hand(SKIN, 15), x, y, 3.1) for x, y in ((655, 408), (835, 400)))
    s += sweat(972, 850, 1.9, 55) + sweat(1000, 960, 1.4, 78)
    s += F(E(1000, 1468, 74, 13), "#064541", .7) + clip(R(700, 900, 600, 566, 0), g(weapons.sword(), 1024, 1262, 2.7, 188))      # it fell and stuck in the ground
    return ground("#0f7f78", "#07403f", "#28aa98") + shadow(745, 1482, 170, "#064541") + g(s, 38, 0)

# ------------------------------------------------------------------ the old one
def rays():
    """the picture until 2026-12-28 (take 3 of brand_lab.py), too busy: kept for the compare sheets"""
    y = 2640 - 1070; box = R(0, 0, 1080, 2640, 0)
    return burst(540, y, "#5a2ab8", "#7440d8", 20, 2600, box=box) + F(E(540, y, 680), "#a060f0", .5) + F(E(540, y, 500), "#ff8ad0", .45)
def scene_():
    s = S(C((-400, 2030), (0, 1975), (270, 1950), (540, 1940), (810, 1950), (1080, 1975), (1480, 2030), (1480, 2600), (-400, 2600), t=.8), "#4a2298", "#241050", 10, (0, 16), "#7a50d8")
    s += g(machine(), 540, 1990, 1.06) + g(Q.JOKERFACE("n", True), 540, 960, 2.15); rn = random.Random(11)
    for x, y in [(80, 800), (210, 900), (330, 780), (70, 1010), (190, 1090), (90, 1210), (200, 1300), (-60, 900), (740, 790), (870, 880), (1000, 790), (830, 1020), (1010, 1030), (900, 1150), (1120, 930), (290, 990), (770, 930), (960, 930), (-40, 1130), (1130, 1180)]:
        s += coin(x + rn.randint(-20, 20), y + rn.randint(-20, 20), rn.uniform(.6, 1.15), rn.uniform(-40, 40), rn.uniform(.5, 1))
    fly = lambda l, **k: Pose(lean=l, eye="mad", mouth=1, lag=-14, **{**dict(R=(8, -44, 6), L=(-8, -30, -10), fL=(-12, -10, 40), fR=(14, -16, -30)), **k})
    s += unit("blade_f1", fly(12), 150, 1475, 1.6, True) + unit("bow_f1", fly(10, R=(6, -8, -10)), 950, 1690, 1.65)
    # a heap of coins, the bar lies on it
    for row, y in enumerate((2215, 2270, 2325, 2385)):
        for i in range(13): s += coin(-130 + i * 115 + (row % 2) * 57, y + rn.randint(-10, 10) + round(abs(i - 6) * -5), rn.uniform(1.25, 1.5), rn.randint(-20, 20))
    s += unit("mage_f1", fly(-9), 225, 2090, 2.35, True) + unit("axe_f1", fly(11, R=(4, -36, 0)), 850, 2095, 2.4)
    return g(s + unit("knight_f1", fly(6, R=(10, -44, 14)), 525, 2190, 3.05), 160, -640)      # drawn in the 1080 x 2400 picture of brand_lab, this is its corner

TAKES = {"A": (("#6a34cc", "#8450e6"), scene_a), "B": (("#2f7fe8", "#5aa4fa"), scene_b), "C": (("#17a596", "#46c9b4"), scene_c)}
def lerp(a, b, t): return a + (b - a) * t
def screen(h, back, scene, logo_, bar):
    """LoadingScreen.Layout"""
    t = max(0, min(1, (h - 1886) / 514)); lk, top = lerp(.82, .97, t), lerp(36, 116, t); lw, lh = logo_.width * lk, logo_.height * lk; k = max(.78, min(1.1, (h - top - lh + 20) / 1640))
    o = Image.new("RGBA", (1080, h)); o.paste(back, (0, round(h - 2640 - (k - 1) * 1070)))
    if (d := round(h - 2640 - (k - 1) * 1070)) > 0: o.paste(back.crop((0, 0, 1080, 8)).resize((1080, d)), (0, 0))
    q = scene.resize((round(W * k), round(H * k)), Image.LANCZOS); o.alpha_composite(q.crop(((q.width - 1080) // 2, 0, (q.width - 1080) // 2 + 1080, q.height)), (0, h - q.height))
    q = logo_.resize((round(lw), round(lh)), Image.LANCZOS); o.alpha_composite(q, (round(540 - lw / 2), round(top)))
    o.alpha_composite(bar, (126, h - round(lerp(62, 92, t)) - 104)); return o.convert("RGB")

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); names = sys.argv[2].split(",") if len(sys.argv) > 2 else list(TAKES)
    cells = [c for n in names for c in ((back_(*TAKES[n][0]), 1080, 2640), (TAKES[n][1](), W, H))] + [(rays(), 1080, 2640), (scene_(), W, H)]
    with ThreadPoolExecutor(4) as ex: ims = [r[0] for r in ex.map(lambda c: render([c]), cells)]
    old_b, old_s = ims[-2:]; logo_ = Image.open(ART / "Splash/logo.png").convert("RGBA"); shot = Image.open(SHOT).convert("RGB")
    bar = shot.convert("RGBA").crop((126, 1752, 954, 1856)); m = Image.new("L", (828 * 4, 104 * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 828 * 4 - 1, 104 * 4 - 1), 76, fill=255); bar.putalpha(m.resize(bar.size, Image.LANCZOS))
    ft = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); TITLES = dict(A=("A · Hiệp sĩ máy slot", "một nhân vật, trùng icon app"), B=("B · Kẹt trong ô quay", "một máy slot, Rowan chui ra"), C=("C · Cần gạt quá to", "Rowan treo lủng lẳng"))
    for h in (1920, 2400):
        old = screen(h, old_b.convert("RGB"), old_s, logo_, bar); row = [(("Đang có", "6 nhân vật, khoảng 60 đồng xu"), old)]
        if h == 1920: print("my layout vs the game's, mean difference 0-255:", [round(v, 2) for v in ImageStat.Stat(ImageChops.difference(old, shot)).mean])
        for i, n in enumerate(names):
            im = screen(h, ims[i * 2].convert("RGB"), ims[i * 2 + 1], logo_, bar); im.save(out / f"splash_{n}_{h}.png"); row.append((TITLES[n], im))
        ph = round(560 * h / 1080); o = Image.new("RGB", (40 + 600 * len(row), ph + 190), "#20233f"); d = ImageDraw.Draw(o)
        for i, ((a, b), im) in enumerate(row): o.paste(im.resize((560, ph), Image.LANCZOS), (40 + i * 600, 150)); d.text((40 + i * 600, 30), a, "#ffd76e", ft(38)); d.text((40 + i * 600, 84), b, "#c8cdeb", ft(26))
        o.save(out / f"compare_{h}.png")
