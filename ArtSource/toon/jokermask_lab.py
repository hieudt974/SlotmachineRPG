"""Concept of the Joker mask: a reel symbol that makes no line but fills a bar; the full bar sends the Joker into the centre cell.
python jokermask_lab.py OUTDIR SCREENSHOT      SCREENSHOT: 1080 x 1920 of the ready phase (Tools/dev/shots_...). Nothing is written into the game.
Writes OUTDIR/preview.html (page: jokermask_lab.html, plays the three states) and OUTDIR/layers.png. jokermask_film.js turns the page into videos and pictures."""
import base64, io, sys, pathlib
from PIL import Image, ImageEnhance
import json, icons as Q
from kit import *
from build_joker import L_, asleep, word
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SHOT = Image.open(sys.argv[2]).convert("RGB"); PANEL = 1060      # the slot panel starts at this row

for i in range(9): L_[f"n{i}"] = (word(f"{i}/8", 32, "#ffffff" if i < 8 else "#ffe173"), (60, 32, 60, 32), 1.5)
names = list(L_); ims = render([(g(s, r[0] * k, r[1] * k, k), (r[0] + r[2]) * k, (r[1] + r[3]) * k) for s, r, k in L_.values()], workers=3)
data = {}
def uri(im, fmt="PNG", **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()
def put(n, im, ox, oy, k): data[n] = dict(src=uri(im), ox=ox, oy=oy, k=k)
for n, im in zip(names, ims):
    _, r, k = L_[n]; put(n, im, r[0] * k, r[1] * k, k)
    if n == "blink":      # asleep: a navy shadow of himself
        put("sleep", asleep(im), r[0] * k, r[1] * k, k)
for n in ("knight", "axe", "bow", "blade", "hook"): im = Image.open(ART / f"Slot/hero_{n}.png").convert("RGBA"); put(n, im, im.width / 2, im.height / 2, im.width / 144)
for n in ("slot_cell", "slot_cell_hit", "slot_frame", "slot_win", "slot_lever_up", "slot_lever_down"):
    im = Image.open(ART / f"UI/Field/{n}.png").convert("RGBA"); w = {"slot_frame": 570, "slot_lever_up": 132, "slot_lever_down": 132}.get(n, 144); put(n, im, im.width / 2, im.height / 2, im.width / w)
# the screen without machine and lever: both are drawn by the page, so that they can shake
bg = Image.open(ART / "Bg/Field/bg_slot.png").convert("RGB"); base = SHOT.copy()
for x0, y0, x1, y1 in ((250, 42, 830, 612), (850, 204, 1000, 536)): base.paste(bg.crop((x0, y0, x1, y1)), (x0, y0 + PANEL))
data["base"] = dict(src=uri(base), ox=0, oy=0, k=1)
page = (HERE / "jokermask_lab.html").read_text(encoding="utf8").replace("/*LAYERS*/{}", json.dumps(data))
(OUT / "preview.html").write_text(page, encoding="utf8")
contact(ims, 7, 250, 220, OUT / "layers.png", (95, 63, 180), names)
print(len(page) // 1024, "KB")
