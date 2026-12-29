"""Demo: the bubble of the team power (PowerBubble.cs) in one place on all screens, above the power of the hero. Drawn on shots of the test tour.
python bubble_lab.py SHOTS OUTDIR"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
from homenav_lab import icon
from herodetail_lab import left, tw
S_, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
def shot(n): return Image.open(next(S_.glob(f"*_{n}.png"))).convert("RGB")
rank, star_, team = shot("detail_rank_up_bubble"), shot("detail_star_bubble"), shot("team_swap_after")
box = (425, 136, 992, 254); rank.paste(shot("detail_star_tab").crop(box), box)                    # the old bubble away
star_.paste(star_.crop((425, 134, 992, 135)).resize((567, 118)), box)
def bubble(y, power, diff, swords, H=88):
    n, d = str(power), str(abs(diff)); up = diff > 0; x = 108 if swords else 34; s = ""
    a = x; x += tw(n, 54) + 20; b = x; x += 64; c = x; x += tw(d, 50) + 34; ox = 540 - x / 2
    s = F(R(ox, y - H / 2, x, H, 24), "#0e0e1f", .9) + (icon("swords", ox + 36, y, 118) if swords else "")
    ar = P((0, -28), (26, 0), (11, 0), (11, 26), (-11, 26), (-11, 0), (-26, 0))
    col = "#7be06a" if up else "#ff8f9c"
    s += left(ox + a, y, n, 54, "#ffe15a") + g(S(ar, "#55cf3c" if up else "#f2606f", INK, 7, (0, 0)), ox + b + 30, y, 1, 0 if up else 180) + left(ox + c, y, d, 50, col)
    return s
Y = dict(A=764, B=778); JOBS = [(k, i, bubble(Y[k], p, d, k == "A")) for k in "AB" for i, (p, d) in enumerate(((765, 10), (787, 11), (762, -28)))]
ims = render([(s, 1080, 1920) for _, _, s in JOBS], page=4096, workers=1); f = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); done = {}
for (k, i, _), m in zip(JOBS, ims): q = (rank, star_, team)[i].copy(); q.paste(m, (0, 0), m); done[k, i] = q
for k, t in (("A", "A: có biểu tượng kiếm"), ("B", "B: chỉ số và mức tăng, không kiếm")):
    o = Image.new("RGB", (3 * 740 + 20, 1280 + 160), "#20233f"); d = ImageDraw.Draw(o); d.text((20, 12), t, "#ffd76e", f(44))
    for i, n in enumerate(("Rank Up", "Star Up", "Change Team")): d.text((20 + i * 740, 84), n, "#c9d0f5", f(34)); o.paste(done[k, i].resize((720, 1280), Image.LANCZOS), (20 + i * 740, 140))
    o.save(OUT / f"bubble_{k}.png")
o = Image.new("RGB", (2 * 1100 + 20, 780), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, t) in enumerate((("A", "A: có biểu tượng kiếm"), ("B", "B: không kiếm"))): d.text((20 + i * 1100, 12), t, "#ffd76e", f(44)); o.paste(done[k, 0].crop((0, 420, 1080, 1100)), (20 + i * 1100, 80))
o.save(OUT / "bubble_closeup.png")
