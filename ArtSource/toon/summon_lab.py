"""Takes for the summon page without its info panel and with smaller SUMMON buttons that stand higher.
python summon_lab.py OUTDIR      drawn over real screenshots of the game (Tools/dev/shots_*)"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import HERE, ART, ROOT
OUT = pathlib.Path(sys.argv[1]); SH = ROOT / "Tools/dev"; W = 1080; INK = "#1b1d3a"
FONT = str(HERE / "font/ToonFont-Black.ttf")
SPR = {n: Image.open(ART / f"UI/btn_{n}.png").convert("RGBA") for n in ("blue", "yellow", "red")}
ICO = {n: Image.open(ART / f"Icons/{n}.png").convert("RGBA") for n in ("diamond", "key_summon")}
def text(o, x, y, s, size, col, an="mm", k=.12):
    d = ImageDraw.Draw(o); ft = ImageFont.truetype(FONT, round(size)); st = round(size * k)
    d.text((x, y + 4), s, INK, ft, an, stroke_width=st); d.text((x, y), s, INK, ft, an, stroke_width=st); d.text((x, y), s, col, ft, an); return d.textlength(s, ft)
def plate(o, n, x, y, w, h, b=48, B=None):
    s, S = SPR[n], SPR[n].width; B = B or b; r = Image.new("RGBA", (w, h))
    for a0, a1, c0, c1 in ((0, b, 0, B), (b, S - b, B, w - B), (S - b, S, w - B, w)):
        for e0, e1, f0, f1 in ((0, b, 0, B), (b, S - b, B, h - B), (S - b, S, h - B, h)): r.paste(s.crop((a0, e0, a1, e1)).resize((c1 - c0, f1 - f0), Image.LANCZOS), (c0, f0))
    o.paste(r, (x, y), r)
def floor(im, f, y0, y1):      # MetaScene.Tent, rows y0..y1 of the screen; f = row of the floor's edge (418 in the scene)
    S = 2; c = Image.new("RGBA", (W * S, im.height * S), INK); Y = lambda y: (f + (y - 418) * 3) * S; X = lambda x: x * 3 * S; end = 418 + (y1 - f) / 3 + 2
    d = ImageDraw.Draw(c); rect = lambda x, y, w, h, col: d.rectangle((X(x), Y(y), X(x + w) - 1, Y(y + h) - 1), col)
    i = 0
    while 422 + i * 18 < end:
        y = 422 + i * 18; rect(0, y, 360, 17, "#a3633a" if i % 2 else "#96582f"); rect(0, y, 360, 2, "#c98a50")
        for j in range(4): rect((j * 97 + i * 53) % 360, y + 2, 1, 15, "#6b3a22")
        i += 1
    def strip(n, a, b, col):
        wa, wb = 88 + (a - 424) * .42 - n, 88 + (b - 424) * .42 - n
        d.polygon([(X(180 - wa), Y(a)), (X(180 + wa), Y(a)), (X(180 + wb), Y(b)), (X(180 - wb), Y(b))], col)
    for n, col in ((-2, INK), (0, "#ffb52e"), (6, "#8f1c3a"), (8, "#e23c4a")): strip(n, 424, end, col)
    y = 438
    while y < end: strip(8, y, min(end, y + 4), "#c02a40"); y += 28
    for cy, rx, ry, col in ((424, 170, 24, (255, 180, 74, 26)), (420, 134, 12, (12, 16, 34, 128))):
        g = Image.new("RGBA", c.size); ImageDraw.Draw(g).ellipse((X(180 - rx), Y(cy - ry), X(180 + rx), Y(cy + ry)), col); c = Image.alpha_composite(c, g)
    im.paste(c.resize((W, im.height), Image.LANCZOS).convert("RGB").crop((0, y0, W, y1)), (0, y0))
def btn(o, col, x, y, w, h, n, cost, z):
    plate(o, col, x, y, w, h); text(o, x + w / 2, y + h * .33, f"SUMMON x{n}", 50 * z, "#ffffff")
    icon, s, c = cost; k = round(44 * z); q = ImageDraw.Draw(o).textlength(s, ImageFont.truetype(FONT, round(40 * z))); x0 = x + w / 2 - (k + 6 + q) / 2; yy = y + h * .70
    i = ICO[icon].resize((k, k), Image.LANCZOS); o.paste(i, (round(x0), round(yy - k / 2)), i); text(o, x0 + k + 6, yy, s, 40 * z, c, "lm")
def tag(o, x, y, w, h, size): plate(o, "red", x, y, w, h, 48, 22); text(o, x + w / 2, y + h * .46, "JACKPOT", size, "#ffe14a", k=.11)
# name, button width, height, gap, text scale, tag
TAKES = [("A", 420, 146, 40, .88, True), ("B", 350, 128, 60, .74, False), ("A2", 420, 174, 40, .96, True)]
SCREENS = [("1920", "shots_foefix_run/146_homeT_summon.png", 1260, 1255, 1720, (("diamond", "300", "#ff8f9c"), ("diamond", "3000", "#ff8f9c"))),
           ("2400", "shots_rowan_home/022_home2400_summon.png", 1500, 1735, 2200, (("key_summon", "x1", "#ffffff"), ("key_summon", "x10", "#ffffff")))]
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); rows = []
for name, shot, f, y0, y1, cost in SCREENS:
    src = Image.open(SH / shot).convert("RGB"); row = [src]
    base = src.copy(); floor(base, f, y0, y1)
    if name == "2400":      # the drawn floor must match the game's own where both can be seen
        t = src.copy(); floor(t, f, f + 6, y1); from PIL import ImageChops, ImageStat
        print("floor vs game, mean difference 0-255:", [round(v, 2) for v in ImageStat.Stat(ImageChops.difference(t, src).crop((0, f + 6, W, 1730))).mean])
    for k, w, h, gap, z, tg in TAKES:
        im = base.copy(); y = round(f + .47 * (y1 - f) - h / 2); x = (W - gap) // 2 - w
        btn(im, "blue", x, y, w, h, 1, cost[0], z); btn(im, "yellow", x + w + gap, y, w, h, 10, cost[1], z)
        if tg: tag(im, x + 2 * w + gap - 150, y - 34, 162, 50, 26)
        im.save(OUT / f"summon_{k}_{name}.png"); row.append(im)
    rows.append(row)
for (name, *_), row in zip(SCREENS, rows):
  for out, titles, pick in (("compare", ("Đang có", "A: nút nhỏ hơn, giữ nhãn JACKPOT", "B: nút nhỏ nhất, bỏ nhãn"), row[:3]), ("compare_A2", ("Đang có", "A", "A2: nút cao hơn, béo hơn"), (row[0], row[1], row[3]))):
    h = round(660 * row[0].height / W); o = Image.new("RGB", (3 * 700 + 40, h + 150), "#20233f"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(zip(titles, pick)):
        o.paste(im.resize((660, h), Image.LANCZOS), (40 + i * 700, 110)); d.text((40 + i * 700, 34), t, "#ffd76e", vn(36))
    o.save(OUT / f"{out}_{name}.png")
