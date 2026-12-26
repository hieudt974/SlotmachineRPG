"""Takes for the CAMP label of the home screen without its red plate; Power and Rec. are gone, the bar is take A of topbar_lab.py.
python camptitle_lab.py OUTDIR      OUTDIR holds option_A_campaign.png of topbar_lab.py"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import HERE, ART, INK
OUT = pathlib.Path(sys.argv[1]); A = Image.open(OUT / "option_A_campaign.png").convert("RGB"); W, X = 1080, 540
FONT = str(HERE / "font/ToonFont-Black.ttf"); GOLD, CREAMY = "#ffd94a", "#fff6e0"
atlas = Image.open(ART / "UI/home_atlas.png").convert("RGBA")
LEAF, CHECK = atlas.crop((600, 400, 800, 600)), atlas.crop((0, 400, 200, 600))
sky = lambda n: Image.open(ART / f"Home/March/{n} 1.png").convert("RGB").crop((0, 440, W, 960))      # below the extra sky for tall phones, screen row = picture row + 16
def put(o, im, x, y, z, flip=False):
    im = im.resize((z, z), Image.LANCZOS); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; o.paste(im, (round(x - z / 2), round(y - z / 2)), im)
def text(o, x, y, s, size, col, an="mm"):
    d = ImageDraw.Draw(o); ft = ImageFont.truetype(FONT, size); st = round(size * .14)
    d.text((x, y + 5), s, INK, ft, an, stroke_width=st); d.text((x, y), s, INK, ft, an, stroke_width=st); d.text((x, y), s, col, ft, an); return d.textlength(s, ft)
# every take draws the label with its middle at row y and gives the half width, the check of a cleared camp stands right of it
def t1(o, y, s):      # the laurels stay and hug the word
    w = text(o, X, y, s, 46, GOLD) / 2 + 46; put(o, LEAF, X - w, y, 72, True); put(o, LEAF, X + w, y, 72); return w + 34
def t2(o, y, s):      # a short line on both sides (the reference: "- Deployed Units -")
    w = text(o, X, y, s, 42, CREAMY) / 2 + 26; d = ImageDraw.Draw(o)
    for a in (X - w - 64, X + w): d.rounded_rectangle((a - 4, y - 7, a + 68, y + 8), 7, INK); d.rounded_rectangle((a, y - 3, a + 64, y + 3), 3, CREAMY)
    return w + 72
def t3(o, y, s): return text(o, X, y + 6, s, 42, GOLD) / 2 + 8      # only the word
TAKES = [("1", "Chữ vàng, giữ 2 nhành lá", t1), ("2", "Gạch ngang hai bên (như ảnh tham khảo)", t2), ("3", "Chỉ còn chữ", t3)]
def label(o, f, y, s, done):
    w = f(o, y, s)
    if done: put(o, CHECK, X + w + 26, y, 50)

base = A.copy(); base.paste(sky("bg_redrock").crop((0, 134, W, 229)), (0, 150))      # Power, CAMP and Rec. away, the sky behind them back
full = []
for k, _, f in TAKES: im = base.copy(); label(im, f, 198, "CAMP 4", False); im.save(OUT / f"camp_title_{k}.png"); full.append(im)
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
o = Image.new("RGB", (4 * 580 + 40, 1110), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, im) in enumerate(zip(("A (còn nền)", "1", "2", "3"), [A] + full)):
    o.paste(im.resize((540, 960), Image.LANCZOS), (40 + i * 580, 110)); d.text((40 + i * 580, 26), k, "#ffd76e", vn(52))
o.save(OUT / "camp_title_screens.png")
# the label over other skies, on a cleared camp
CAMPS = [("bg_meadow", 1, "Redthorn Glade"), ("bg_darkwood", 5, "Howling Woods"), ("bg_fortress", 7, "Giant's Fortress")]; H = 210
o = Image.new("RGB", (3 * (W + 40) + 40, 40 + 3 * (H + 110)), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, t, f) in enumerate(TAKES):
    y = 24 + i * (H + 110); d.text((40, y), k, "#ffd76e", vn(50)); d.text((100, y + 9), t + ", camp đã qua", "#c9d0f5", vn(38))
    for j, (bg, n, name) in enumerate(CAMPS):
        im = sky(bg).crop((0, 134, W, 134 + H)); label(im, f, 48, f"CAMP {n}", True); text(im, X, 131, name, 66, CREAMY); o.paste(im, (40 + j * (W + 40), y + 78))
o.save(OUT / "camp_title_skies.png")
