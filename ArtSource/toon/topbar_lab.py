"""Takes for the top bar of the home screen: lighter than the framed plates of 2026-12-26.
python topbar_lab.py OUTDIR CAMPAIGN HEROES SUMMON      the last three: 1080 x 1920 screenshots of the tabs (camp 4 on the campaign page)"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
CAMP, HERO, SUMM = [Image.open(p).convert("RGB") for p in sys.argv[2:5]]
FONT = str(HERE / "font/ToonFont-Black.ttf"); W, BAR = 1080, 150
NAVY, CREAMY = "#262c56", "#fff6e0"
atlas = Image.open(ART / "UI/home_atlas.png").convert("RGBA")
ICON = {n: atlas.crop((i * 200, 0, i * 200 + 200, 200)) for i, n in enumerate(("energy", "gold", "diamond", "gear"))}
SWORDS = atlas.crop((800, 200, 1000, 400))
def rr(x, y, w, h, r, c, op=None): return F(R(x, y, w, h, r), c, op)

# ---- the three tabs with the old bar taken away, the scene goes up to the edge ----
def camp():
    s = CAMP.copy(); v = Image.open(ART / "Home/March/bg_redrock 1.png").convert("RGB").crop((0, 440, W, 1520))
    s.paste(v.crop((0, 0, W, 1)).resize((W, 16)), (0, 0)); s.paste(v.crop((0, 0, W, BAR - 16)), (0, 16)); return s, v
def hero():
    s = HERO.copy(); b = Image.open(ART / "Bg/bg_home.png").convert("RGB"); s.paste(b.crop((0, 240, W, 240 + BAR + 2)), (0, 0)); return s
def summon():
    s = SUMM.copy(); tile = SUMM.crop((0, 300, 180, 301)); row = Image.new("RGB", (W, 1))
    for x in range(0, W, 180): row.paste(tile, (x, 0))
    rows = row.resize((W, 280)); top = SUMM.crop((0, 150, W, 280)); s.paste(rows.crop((0, 0, W, 240)), (0, 0))
    for a, b in ((0, 436), (646, W)): s.paste(rows.crop((a, 240, b, 280)), (a, 240)); s.paste(top.crop((a, 0, b, 130)), (a, 0))
    s.paste(top.crop((436, 0, 646, 70)), (436, 0)); return s

# ---- takes: svg under the icons, icons (name, middle x, y, size), texts (x, y, text, size, colour, anchor) ----
def pill(x, y, w, h=62, op=None): return rr(x, y, w, h, 20, INK) + rr(x + 6, y + 6, w - 12, h - 12, 15, NAVY)
def a(v):      # floating pills, the icon hangs over the left end (the reference)
    y = 28; m = y + 31
    s = pill(62, y, 238) + pill(384, y, 212) + pill(680, y, 212) + F(E(1018, m, 40), INK) + F(E(1018, m, 34), NAVY)
    t = [(282, m, v[0], 38, CREAMY, "rm"), (578, m, v[2], 38, CREAMY, "rm"), (874, m, v[3], 38, CREAMY, "rm")]
    if v[1]: t.append((190, y + 82, v[1], 26, CREAMY, "mm"))
    return s, [("energy", 62, m, 104), ("gold", 384, m, 96), ("diamond", 680, m, 98), ("gear", 1018, m, 62)], t
def b(v):      # nothing behind: icons and outlined numbers only
    m = 60
    t = [(104, m, v[0], 44, CREAMY, "lm"), (426, m, v[2], 44, CREAMY, "lm"), (722, m, v[3], 44, CREAMY, "lm")]
    if v[1]: t.append((104, m + 44, v[1], 26, CREAMY, "lm"))
    return "", [("energy", 58, m, 104), ("gold", 380, m, 92), ("diamond", 676, m, 94), ("gear", 1018, m, 80)], t
def c(v):      # one see-through band, thin lines between the groups
    h, m = 104, 54
    s = rr(0, 0, W, h, 0, "#1b1f45", .62) + "".join(rr(x, 28, 4, h - 52, 2, "#ffffff", .22) for x in (372, 656, 940))
    t = [(112, m - (14 if v[1] else 0), v[0], 38, CREAMY, "lm"), (466, m, v[2], 40, CREAMY, "lm"), (750, m, v[3], 40, CREAMY, "lm")]
    if v[1]: t.append((112, m + 24, v[1], 24, CREAMY, "lm"))
    return s, [("energy", 66, m, 88), ("gold", 424, m, 78), ("diamond", 708, m, 80), ("gear", 1010, m, 72)], t
TAKES = [("A", "Viên nổi: bỏ thanh nền, icon tràn khỏi viên (theo ảnh tham khảo)", a), ("B", "Trần: chỉ còn icon và số có viền", b), ("C", "Dải mờ: một dải trong suốt mỏng, bỏ hết ô con", c)]
NOW, BIG = ("25/30", "+1 in 02:52", "117", "60"), ("30/30", "", "812.4K", "12.5M")

def text(d, t):
    for x, y, s, size, col, an in t:
        ft = ImageFont.truetype(FONT, size); st = max(4, round(size * .14))
        d.text((x, y + 4), s, INK, ft, an, stroke_width=st); d.text((x, y), s, INK, ft, an, stroke_width=st); d.text((x, y), s, col, ft, an)
def put(base, layer, icons, texts):
    o = base.convert("RGBA"); o.alpha_composite(layer)
    for n, x, y, z in icons: im = (SWORDS if n == "swords" else ICON[n]).resize((z, z), Image.LANCZOS); o.alpha_composite(im, (round(x - z / 2), round(y - z / 2)))
    text(ImageDraw.Draw(o), texts); return o.convert("RGB")
# A with the camp row (Power, Rec.) in the same pills
def rowplus():
    s = pill(44, 166, 268) + pill(806, 166, 250)
    return s, [("swords", 50, 197, 84)], [(297, 197, "Power 289", 34, "#ffd94a", "rm"), (931, 197, "Rec. 312", 34, CREAMY, "mm")]

(cs, vista), hs, ss = camp(), hero(), summon(); clean = cs.copy()
for x0, x1 in ((0, 340), (740, W)): clean.paste(vista.crop((x0, 134, x1, 230)), (x0, 150))
cells = [(f(v)[0] or "<g/>", W, 400) for _, _, f in TAKES for v in (NOW, BIG)] + [(rowplus()[0], W, 400)]; ims = render(cells)
def make(i, base, v): f = TAKES[i][2]; _, ic, tx = f(v); return put(base, ims[i * 2 + (v is BIG)], ic, tx)
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)      # the game font has no Vietnamese letters
full = [make(i, cs, NOW) for i in range(3)]
_, ic, tx = rowplus(); plus = put(make(0, clean, NOW), ims[6], ic, tx)
for (k, _, _), im in zip(TAKES, full): im.save(OUT / f"option_{k}_campaign.png")
plus.save(OUT / "option_A_plus_campaign.png")
# whole screens side by side
o = Image.new("RGB", (5 * 580 + 40, 1110), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, im) in enumerate(zip(("Đang có", "A", "A+", "B", "C"), (CAMP, full[0], plus, full[1], full[2]))):
    o.paste(im.resize((540, 960), Image.LANCZOS), (40 + i * 580, 110)); d.text((40 + i * 580, 26), k, "#ffd76e", vn(52))
o.save(OUT / "screens.png")
# the bar over every tab: campaign, heroes, summon (the last one with the largest numbers)
CH = 330; o = Image.new("RGB", (3 * (W + 40) + 40, 130 + 4 * (CH + 110)), "#20233f"); d = ImageDraw.Draw(o)
for j, t in enumerate(("Campaign", "Heroes", "Summon (số to nhất)")): d.text((40 + j * (W + 40), 30), t, "#ffffff", vn(50))
rows = [("Đang có", "Thanh nền + 4 ô có viền = 2 lớp khung, cao 150", (CAMP, HERO, SUMM))] + [(k, t, (full[i], make(i, hs, NOW), make(i, ss, BIG))) for i, (k, t, _) in enumerate(TAKES)]
for i, (k, t, shots) in enumerate(rows):
    y = 120 + i * (CH + 110); d.text((40, y), k, "#ffd76e", vn(50)); d.text((40 + d.textlength(k, vn(50)) + 28, y + 9), t, "#c9d0f5", vn(38))
    for j, im in enumerate(shots): o.paste(im.crop((0, 0, W, CH)), (40 + j * (W + 40), y + 78))
o.save(OUT / "bars_all_tabs.png")
