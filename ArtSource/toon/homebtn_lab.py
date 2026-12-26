"""Takes for the wave text without its bar and for smaller BATTLE / Rewards / Patrol buttons, on take 2 of camptitle_lab.py.
python homebtn_lab.py OUTDIR      OUTDIR holds camp_title_2.png of camptitle_lab.py"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import HERE, ART, INK
OUT = pathlib.Path(sys.argv[1]); A = Image.open(OUT / "camp_title_2.png").convert("RGB"); W, X = 1080, 540
FONT = str(HERE / "font/ToonFont-Black.ttf"); GOLD, CREAMY, MINT = "#ffd94a", "#fff6e0", "#9cf07a"
atlas = Image.open(ART / "UI/home_atlas.png").convert("RGBA")
cell = lambda i: atlas.crop((i % 6 * 200, i // 6 * 200, i % 6 * 200 + 200, i // 6 * 200 + 200))
ENERGY, CHEST, PATROL = cell(0), cell(6), cell(7); PLATE = {n: atlas.crop((10 + i * 210, 620, 210 + i * 210, 820)) for n, i in (("frame", 0), ("battle", 4))}
sky = lambda n: Image.open(ART / f"Home/March/{n} 1.png").convert("RGB").crop((0, 440, W, 1520))      # without the extra sky for tall phones
def put(o, im, x, y, z): im = im.resize((z, z), Image.LANCZOS); o.paste(im, (round(x - z / 2), round(y - z / 2)), im)
def text(o, x, y, s, size, col, an="mm", k=.14):
    d = ImageDraw.Draw(o); ft = ImageFont.truetype(FONT, size); st = round(size * k)
    d.text((x, y + 4), s, INK, ft, an, stroke_width=st); d.text((x, y), s, INK, ft, an, stroke_width=st); d.text((x, y), s, col, ft, an); return d.textlength(s, ft)
def plate(o, n, x, y, w, h):      # the nine-slice of the game: border 62 texels, 150 texels per 100 units
    s, b, B = PLATE[n], 62, 41; r = Image.new("RGBA", (w, h))
    for sx0, sx1, dx0, dx1 in ((0, b, 0, B), (b, 200 - b, B, w - B), (200 - b, 200, w - B, w)):
        for sy0, sy1, dy0, dy1 in ((0, b, 0, B), (b, 200 - b, B, h - B), (200 - b, 200, h - B, h)): r.paste(s.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    o.paste(r, (round(x), round(y)), r)
# ---- the wave text ----
def w_text(col): return lambda o, y, a, b: text(o, X, y, f"Wave {a}/{b}", 42, col)
def w_line(o, y, a, b):      # the text and a thin line that fills up
    text(o, X, y - 8, f"Wave {a}/{b}", 40, GOLD); d = ImageDraw.Draw(o); x0, x1, t = X - 130, X + 130, y + 28
    d.rounded_rectangle((x0 - 5, t - 5, x1 + 5, t + 13), 9, INK); d.rounded_rectangle((x0, t, x1, t + 8), 4, "#4a4f80")
    if a: d.rounded_rectangle((x0, t, x0 + 260 * a / b, t + 8), 4, "#5bc93f")
WAVES = [("a", "Vàng", w_text(GOLD)), ("b", "Xanh lá", w_text(MINT)), ("c", "Kem", w_text(CREAMY)), ("d", "Vàng + vạch tiến độ mảnh", w_line)]
# ---- the buttons, y from the lower edge of the page (1720) ----
def small(o, x, y, w, h, icon, s, z, size):
    plate(o, "frame", x, y, w, h); put(o, icon, x + w / 2, y + h * .38, z); text(o, x + w / 2, y + h * .75, s, size, CREAMY, k=.1)
def battle(o, w, h, y, size=48):
    plate(o, "battle", X - w / 2, y, w, h); text(o, X, y + h * .35, "BATTLE", size, CREAMY, k=.1); put(o, ENERGY, X - 16, y + h * .70, 44); text(o, X + 20, y + h * .70, "5", 32, "#ffffff", k=.1)
def b1(o):      # two rows as now, narrower, clear gaps
    for x, i, s in ((X - 16 - 212, CHEST, "Rewards"), (X + 16, PATROL, "Patrol")): small(o, x, 1390, 212, 128, i, s, 74, 32)
    battle(o, 456, 142, 1546)
def b2(o):      # one row: the two small squares stand beside BATTLE
    small(o, X - 220 - 30 - 164, 1548, 164, 146, CHEST, "Rewards", 78, 28); battle(o, 440, 146, 1548); small(o, X + 220 + 30, 1548, 164, 146, PATROL, "Patrol", 78, 28)
BTNS = [("1", b1), ("2", b2)]

base = A.copy(); v = sky("bg_redrock"); base.paste(v.crop((270, 312, 812, 390)), (270, 328))      # the wave bar away
px = A.load()
for y in range(1384, 1716):      # the old buttons away: every row in the usual colour of the ground there
    row = sorted((px[x, y] for x in [*range(120, 220, 4), *range(862, 960, 4)]), key=sum); c = row[len(row) * 2 // 3]
    for x in range(222 if y < 1450 else 150, 860): base.putpixel((x, y), c)
full = []
for k, f in BTNS: im = base.copy(); WAVES[0][2](im, 356, 0, 15); f(im); im.save(OUT / f"home_buttons_{k}.png"); full.append(im)
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
o = Image.new("RGB", (3 * 700 + 40, 1330), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, im) in enumerate(zip(("Nút đang có", "Nút 1: hai hàng, hẹp lại", "Nút 2: một hàng"), [A] + full)):
    o.paste(im.resize((660, 1173), Image.LANCZOS), (40 + i * 700, 110)); d.text((40 + i * 700, 30), k, "#ffd76e", vn(44))
o.save(OUT / "home_buttons_screens.png")
CAMPS = [("bg_redrock", 4, "Red Rock Hills", 0, 15), ("bg_meadow", 1, "Redthorn Glade", 7, 10), ("bg_darkwood", 5, "Howling Woods", 7, 15)]; H = 290
o = Image.new("RGB", (3 * (W + 40) + 40, 40 + 4 * (H + 110)), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, t, f) in enumerate(WAVES):
    y = 24 + i * (H + 110); d.text((40, y), k, "#ffd76e", vn(50)); d.text((100, y + 9), t, "#c9d0f5", vn(38))
    for j, (bg, n, name, a, b) in enumerate(CAMPS):
        im = sky(bg).crop((0, 134, W, 134 + H)); w = text(im, X, 48, f"CAMP {n}", 42, CREAMY) / 2 + 26; q = ImageDraw.Draw(im)
        for p in (X - w - 64, X + w): q.rounded_rectangle((p - 4, 41, p + 68, 56), 7, INK); q.rounded_rectangle((p, 45, p + 64, 51), 3, CREAMY)
        text(im, X, 131, name, 66, CREAMY); f(im, 206, a, b); o.paste(im, (40 + j * (W + 40), y + 78))
o.save(OUT / "wave_text.png")
