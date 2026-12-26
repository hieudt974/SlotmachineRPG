"""Takes for the bottom bar of a sub menu (hero detail): smaller buttons that do not fill the bar.
python subbar_lab.py OUTDIR SCREENSHOT      the screenshot: hero detail of a hero outside the team, 1080 x 1920"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); SHOT = Image.open(sys.argv[2]).convert("RGBA")
FONT = str(pathlib.Path(__file__).parent / "font/ToonFont-Black.ttf"); W, H = 1080, 200
SKIN = dict(yellow=("#ffb52e", "#ffe08a", "#d9801a"), blue=("#3f9bf5", "#8fd0ff", "#1f66b4"), green=("#5bc93f", "#a5f07a", "#2f8a2a"), frame=("#6f7ee8", "#a5b2ff", "#4a55a4"), inset=("#4a55a4", "#6a77cc", "#363d7c"), well=("#2b3166", "#1f2347", "#363d7c"))
def rr(x, y, w, h, r, c): return F(R(x, y, w, h, r), c)
def plate(skin, x, y, w, h, r=34):
    c, edge, lip = SKIN[skin]
    if skin == "well": return rr(x, y, w, h, r, INK) + rr(x + 6, y + 6, w - 12, h - 12, r - 6, c)
    return rr(x, y, w, h, r, INK) + rr(x + 7, y + 7, w - 14, h - 14, r - 6, lip) + rr(x + 7, y + 7, w - 14, h - 24, r - 6, edge) + rr(x + 12, y + 12, w - 24, h - 34, r - 10, c)
def arrow(x, y, s, left): return g(S(P((-44, 0), (0, -44), (0, -20), (44, -20), (44, 20), (0, 20), (0, 44)), "#fff", INK, 11, (0, -7), "#c9d6f2"), x, y, s, 0, not left)
def check(x, y, s): return g(L("M-30,2 L-8,24 L32,-24", INK, 30) + L("M-30,2 L-8,24 L32,-24", "#6fdc4a", 15), x, y, s)
BAR = rr(0, 0, W, H, 0, "#363d7c") + rr(0, 0, W, H, 40, INK) + rr(8, 8, W - 16, H - 16, 34, "#6a77cc") + rr(14, 14, W - 28, H - 32, 28, "#4a55a4")
# every take: (title, note, function(in team) -> svg, texts (x, y, text, size, colour))
def a(on):      # everything on one line, one height
    s = plate("yellow", 32, 44, 252, 108) + arrow(86, 95, .56, True) + (check(398, 96, .8) if on else plate("blue", 314, 44, 408, 108)) + plate("frame", 752, 44, 136, 108) + arrow(820, 95, .62, True) + plate("frame", 912, 44, 136, 108) + arrow(980, 95, .62, False)
    return s, [(194, 96, "Back", 42, "#fff")] + [(530 if on else 518, 96, "In team" if on else "Deploy", 46, "#fff6e0" if on else "#fff")]
def b(on):      # Back is only an icon, Deploy in the middle of the screen, the two arrows in one switch
    s = plate("yellow", 32, 44, 124, 108) + arrow(94, 95, .66, True) + (check(424, 96, .8) if on else plate("green", 340, 38, 400, 120, 40)) + plate("well", 804, 50, 244, 96, 44) + arrow(852, 98, .5, True) + arrow(1000, 98, .5, False)
    return s, [(556 if on else 540, 96, "In team" if on else "Deploy", 46 if on else 52, "#fff6e0" if on else "#fff"), (926, 98, "6/9", 36, "#ffd76e")]
def c(on):      # Deploy between the two arrows
    s = plate("yellow", 32, 44, 124, 108) + arrow(94, 95, .66, True) + plate("frame", 262, 50, 104, 96, 32) + arrow(314, 95, .52, True) + (check(536, 96, .8) if on else plate("blue", 386, 40, 532, 116, 38)) + plate("frame", 938, 50, 104, 96, 32) + arrow(990, 95, .52, False)
    return s, [(666 if on else 652, 96, "In team" if on else "Deploy", 46 if on else 50, "#fff6e0" if on else "#fff")]
TAKES = [("A", "Cùng bố cục cũ, nút thấp hơn (108 / 200)", a), ("B", "Back chỉ còn icon, Deploy xanh lá ở giữa, chuyển hero gộp 1 cụm", b), ("C", "Deploy to nhất, nằm giữa 2 mũi tên chuyển hero", c)]

def bars():
    q = [(BAR + f(on)[0], W, H) for _, _, f in TAKES for on in (False, True)]; ims = render(q); n = 0
    for _, _, f in TAKES:
        for on in (False, True):
            d = ImageDraw.Draw(ims[n])
            for x, y, t, size, col in f(on)[1]:
                ft = ImageFont.truetype(FONT, size)
                d.text((x, y + 5), t, INK, ft, "mm", stroke_width=6); d.text((x, y), t, col, ft, "mm", stroke_width=6, stroke_fill=INK); d.text((x, y), t, col, ft, "mm")
            n += 1
    return ims
ims = bars(); vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)      # the game font has no Vietnamese letters
def screen(im): s = SHOT.copy(); s.paste(im.convert("RGB"), (0, 1920 - H)); return s
old = SHOT.crop((0, 1920 - H, W, 1920))
for i, (k, _, _) in enumerate(TAKES): screen(ims[i * 2]).convert("RGB").save(OUT / f"option_{k}_screen.png")
o = Image.new("RGB", (2 * W + 180, 130 + 4 * 330), "#20233f"); d = ImageDraw.Draw(o); d.text((60, 36), "Bottom bar ở màn chi tiết hero: đang có và 3 phương án", "#fff", vn(46))
rows = [("Đang có", "Nút cao gần kín thanh (182 / 200)", (old, None))] + [(k, t, (ims[i * 2], ims[i * 2 + 1])) for i, (k, t, _) in enumerate(TAKES)]
for i, (k, t, pair) in enumerate(rows):
    y = 130 + i * 330; d.text((60, y + 10), k, "#ffd76e", vn(44)); d.text((60 + d.textlength(k, vn(44)) + 28, y + 18), t, "#c9d0f5", vn(34))
    for j, im in enumerate(pair):
        if im: o.paste(im.convert("RGB"), (60 + j * (W + 60), y + 84))
o.save(OUT / "options.png")
sw = Image.new("RGB", (3 * 560 + 40, 1080), "#20233f"); d = ImageDraw.Draw(sw)
for i, (k, _, _) in enumerate(TAKES): sw.paste(screen(ims[i * 2]).convert("RGB").resize((520, 924), Image.LANCZOS), (40 + i * 560, 110)); d.text((40 + i * 560, 30), k, "#ffd76e", vn(48))
sw.save(OUT / "screens.png")
