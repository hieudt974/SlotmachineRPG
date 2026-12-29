"""Second round of team_lab.py: T2 without the numbers and without the two faces beside SWAP.
python team2_lab.py OUTDIR      a: SWAP in the middle of the screen.  b: SWAP fills the bar beside Back"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
from team_lab import *
def take(H, x, w):
    tall = H > 2100; ch = 255 if tall else 245; y = 142; s = ground(H) + head(y, "Pick a hero to rest"); y += 128; s += team(y, ch); y += ch + 42
    s += head(y, "Pick who comes in", True); y += 126; s += rest(y, 322 if tall else 310); b = H - BAR
    return s + bar(H) + fat("green", x, b + 28, w, 126, 46, 18, False) + txt(x + w / 2, b + 83, "SWAP", 62, "#fff") + top()
POS = dict(a=(310, 460), b=(200, 848))
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); jobs = {(k, h): take(h, *p) for k, p in POS.items() for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"team_T3{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    cols = [("T2: vòng trước", Image.open(OUT / "team_T2_1920.png").convert("RGB")), ("T3a: SWAP ở giữa", im["a", 1920]), ("T3b: SWAP lấp thanh dưới", im["b", 1920])]
    w = 700; hh = round(w * 1920 / W); o = Image.new("RGB", (3 * (w + 40) + 40, hh + 130), "#20233f"); d = ImageDraw.Draw(o)
    for i, (t, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 90))
    o.save(OUT / "compare_team_T3_1920.png")
