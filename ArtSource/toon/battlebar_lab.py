"""Takes for the battle screen while the heroes fight: no bar below the wall, the x2 button somewhere else. Changes nothing in the game.
python battlebar_lab.py OUTDIR [H] [theme]      H = screen height, 1920 by default; canvas units, 1080 wide"""
import sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
from kit import _shot
OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(exist_ok=True)
H = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
THEME = sys.argv[3] if len(sys.argv) > 3 else "bg_meadow"
W = 1080
NAVY, NAVY2, LINE_, CREAMY, YEL = "#4a55a4", "#6a77cc", "#1a1c3c", "#fff4dc", "#ffb52e"
UN = {u["id"]: u for u in json.loads((ART / "units.json").read_text())["items"]}
rr = lambda x, y, w, h, r, c, op=None: F(R(x, y, w, h, r), c, op)
def img(path, x, y, w, h): p = path if isinstance(path, pathlib.Path) else ART / path; return f'<image href="{p.as_uri()}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>'
def ic(n, cx, cy, s): return img(f"Icons/Field/{n}.png" if (ART / f"Icons/Field/{n}.png").exists() else f"Icons/{n}.png", cx - s / 2, cy - s / 2, s, s)
def tx(x, y, s, size, c="#fff", an="middle", sw=None): return T(x, y + size * .36, s, size, c, 0, LINE_, size * .26 if sw is None else sw, an)
def btn(c, x, y, w, h, r=30): return rr(x, y, w, h, r, INK) + rr(x + 8, y + 8, w - 16, h - 16, r - 7, dark(c, .66)) + rr(x + 8, y + 8, w - 16, h - 29, r - 7, c) + rr(x + 18, y + 14, w - 36, 8, 4, lite(c, .6))
def panel(x, y, w, h, r=30): return rr(x, y, w, h, r, LINE_) + rr(x + 7, y + 7, w - 14, h - 14, r - 6, NAVY2) + rr(x + 13, y + 13, w - 26, h - 26, r - 11, NAVY)
def pill(x, y, w, h=56): return rr(x, y, w, h, h / 2, INK) + rr(x + 5, y + 5, w - 10, h - 10, h / 2 - 5, "#262c56")

# ------------------------------------------------------------------ the field in the middle of a fight; b = tile at the lower edge of the screen
# unit, x, y (tiles), clip, frame, health
FIGHT = [("hero_knight_f2", -.9, 1.9, "attack", 2, .7), ("hero_axe_f2", 1.3, 1.6, "attack", 2, .55), ("hero_bow_f1", -2.3, -1.6, "attack", 2, 1), ("hero_mage_f1", 2.2, -1.9, "attack", 2, .9),
         ("mon_thorn_goblin", -1.0, 3.7, "attack", 1, .35), ("mon_thorn_goblin", 1.5, 3.5, "attack", 2, .6), ("mon_thorn_archer", 3.0, 4.6, "walk", 2, 1), ("mon_thorn_goblin", -.3, 6.6, "walk", 1, 1), ("mon_thorn_goblin", 1.2, 7.4, "walk", 4, 1), ("mon_thorn_briar", -2.2, 7.0, "walk", 5, 1)]
def unit(n, clip_, i):
    u = UN[n]; c = u.get(clip_) or u["walk"]; k = c["start"] + min(i, c["count"] - 1); x, y, w, h, ox, oy = u["rects"][k * 6:k * 6 + 6]; f = TMP / f"bb_{n}_{k}.png"
    if not f.exists(): Image.open(ART / f"Units/{n}.png").convert("RGBA").crop((x, y, x + w, y + h)).save(f)
    s = 80 / u["ppu"] * u["scale"]; return f, (ox - u["pivotX"] * u["fw"]) * s, (oy - (1 - u["pivotY"]) * u["fh"]) * s, w * s, h * s, u["topPx"] * s
def world(b):
    sy = lambda y: H - (y - b) * 80; bg = Image.open(ART / f"Bg/Field/{THEME}.png"); h = 1080 * bg.height / bg.width
    k = max(1, (sy(-10) + 16) / h)      # a tall screen enlarges the field from its lower edge, as RunController.FitScreen does
    s = img(f"Bg/Field/{THEME}.png", 540 - 540 * k, sy(-10) - h * k, 1080 * k, h * k) + img(f"Bg/Field/wall_{THEME}.png", 0, sy(-6.75) - 216, 1080, 216)
    for n, x, y, c, i, hp in sorted(FIGHT, key=lambda u: -u[2]):
        f, ox, oy, w, h, top = unit(n, c, i); X, Y = 540 + x * 80, sy(y); hero = n.startswith("hero")
        s += L(E(X, Y, 48, 18), "#6fe0ff" if hero else "#ff5a5a", 5, .8) + F(E(X, Y, 46, 14), INK, .2) + img(f, X + ox, Y + oy, w, h) + rr(X - 48, Y - top - 22, 96, 18, 5, LINE_) + rr(X - 44, Y - top - 18, 88 * hp, 10, 3, "#6fd84a" if hero else "#f0504a")
    for t, x, y, z in (("245", -1.0, 5.5, 58), ("118", 1.8, 5.2, 48)): s += tx(540 + x * 80, sy(y), t, z)
    y = sy(-6.75) - 58; return s + rr(428, y - 38, 224, 76, 38, "#000", .6) + "".join(ic("heart", 474 + i * 66, y, 62) for i in range(3))
def cards(y=158): return "".join(img(f"UI/Field/offer_tile_{r}.png", 14, y + i * 78, 70, 70) + img(f"Cards/Field/small_slot_{c}.png", 19, y + 2 + i * 78, 60, 60) for i, (r, c) in enumerate([("rare", "clover"), ("common", "gold_tooth"), ("uncommon", "chalice")]))
def top():
    s = '<linearGradient id="sh" x2="0" y2="1"><stop offset="0" stop-color="#262c56" stop-opacity=".34"/><stop offset="1" stop-color="#262c56" stop-opacity="0"/></linearGradient><rect width="1080" height="160" fill="url(#sh)"/>'
    s += btn("#3f9bf5", 20, 22, 100, 100) + ic("pause", 70, 68, 52) + tx(500, 72, "Wave 7/15", 58, CREAMY)
    return s + pill(748, 44, 166) + ic("gold", 754, 72, 68) + tx(892, 72, "1250", 38, CREAMY, "end", 0) + pill(952, 44, 108) + ic("essence", 958, 72, 64) + tx(1040, 72, "7", 38, CREAMY, "end", 0)

# ------------------------------------------------------------------ the button: yellow = x2 is on, grey blue = x1
def speed(x, y, w, h, on, size=48): return btn(YEL if on else "#8792bd", x, y, w, h) + tx(x + w / 2, y + h / 2 - 4, "x2" if on else "x1", size)
def flag(cx, y, on):      # hangs over the right banner of the wall, same rod
    c, d = (YEL, "#7a3f0c") if on else ("#8792bd", "#2b3166"); q = P((cx - 56, y), (cx + 56, y), (cx + 56, y + 126), (cx, y + 164), (cx - 56, y + 126))
    return S(q, c, d, 9, (-7, -8)) + rr(cx - 68, y - 18, 136, 28, 13, GOLD_D) + rr(cx - 62, y - 13, 124, 17, 8, GOLD) + tx(cx, y + 72, "x2" if on else "x1", 52)
def left(x, y): return rr(x, y, 132, 64, 32, "#000", .6) + ic("skull", x + 36, y + 32, 50) + tx(x + 90, y + 32, "6", 40, CREAMY, sw=0)

LOW, EDGE = -8.6, -6.75      # lower edge of the screen today, and with the wall standing on it
def now(on): return world(LOW) + cards() + top() + panel(0, H - 148, 1080, 148) + tx(30, H - 98, "Enemies left: 6", 36, CREAMY, "start") + tx(30, H - 50, "Group 1/2   6s", 36, CREAMY, "start") + btn(YEL, 800, H - 130, 260, 110) + tx(930, H - 79, "x2" if on else "x1", 48)
def A(on): return world(EDGE) + cards() + top() + speed(132, 22, 100, 100, on, 44)
def B(on): return world(EDGE) + cards() + top() + speed(934, H - 138, 126, 112, on, 52) + left(16, H - 127)
def Cc(on): return world(EDGE) + cards() + top() + flag(830, H - 182, on)
TAKES = [("now", now, "Đang có"), ("A", A, "A: cạnh nút tạm dừng"), ("B", B, "B: góc phải tường + số quái"), ("C", Cc, "C: lá cờ trên tường")]
def shot(j): k, f, on = j; n = f"bar_{k}_{'x2' if on else 'x1'}_{H}"; _shot((n, W, H, f(on), TMP / f"{n}_shot.png")).convert("RGB").save(OUT / f"{n}.png")
with ThreadPoolExecutor(4) as ex: list(ex.map(shot, [(k, f, on) for k, f, _ in TAKES for on in (True, False)]))
vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
w, h = 620, round(620 * H / W); o = Image.new("RGB", (len(TAKES) * (w + 24) + 24, h + 96), "#20233f"); d = ImageDraw.Draw(o)
for i, (k, _, t) in enumerate(TAKES): x = 24 + i * (w + 24); o.paste(Image.open(OUT / f"bar_{k}_x2_{H}.png").resize((w, h), Image.LANCZOS), (x, 76)); d.text((x + w / 2, 38), t, "#fff", vn(32), "mm")
o.save(OUT / f"compare_{H}.png")
# the button close up, off and on
BOX = {"A": (0, 0, 540, 260), "B": (540, H - 260, 1080, H), "C": (540, H - 260, 1080, H)}
o = Image.new("RGB", (3 * 564 + 24, 2 * 284 + 84), "#20233f"); d = ImageDraw.Draw(o)
for i, k in enumerate("ABC"):
    x = 24 + i * 564; d.text((x + 270, 34), f"{k}: tắt (x1) / bật (x2)", "#fff", vn(30), "mm")
    for j, s in enumerate(("x1", "x2")): o.paste(Image.open(OUT / f"bar_{k}_{s}_{H}.png").crop(BOX[k]), (x, 68 + j * 284))
o.save(OUT / f"zoom_{H}.png")
