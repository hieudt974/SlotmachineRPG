"""Pictures and the moving preview of the draft in rush_art.py (Concept/EnemiesRush_v01). Changes nothing in the game.
python -B rush_lab.py OUTDIR [sheet,layers,battle,html]      from ArtSource/toon"""
import sys, json, pathlib
from kit import *
from kit import _shot
import rush_art as A
from PIL import ImageDraw, ImageFont
OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True); TMP.mkdir(exist_ok=True)
WHAT = sys.argv[2].split(",") if len(sys.argv) > 2 else ["sheet", "layers", "battle", "html"]
GAME = .30                                    # drawing units -> pixels of the 1080 wide screen
size = lambda n: GAME * (1.2 if n == "boar" else 1)          # the boss as big as the one in the game
UN = {u["id"]: u for u in json.loads((ART / "units.json").read_text(encoding="utf8"))["items"]}
rr = lambda x, y, w, h, r, c, op=None: F(R(x, y, w, h, r), c, op)
def vt(x, y, s, size, c="#23351c", an="middle", w=700): return f'<text x="{x}" y="{y}" text-anchor="{an}" font-family="Segoe UI" font-weight="{w}" font-size="{size}" fill="{c}">{s}</text>'
def put(u, x, y, k, clip_=None, t=0, **kw): return F(E(x, y - 2, u.shadow * k * 1.1, u.shadow * k * .34), "#1b1a3a", .2) + g(A.svg(u, clip_, t, **kw), x, y, k)
def img(p, x, y, w, h): return f'<image href="{(p if isinstance(p, pathlib.Path) else ART / p).as_uri()}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>'
def old(n, clip_="idle", i=0):
    """a frame of the sheet that is in the game: file, offset from the feet, size, height, all in screen pixels"""
    u = UN[n]; c = u.get(clip_) or u["walk"]; k = c["start"] + min(i, c["count"] - 1); x, y, w, h, ox, oy = u["rects"][k * 6:k * 6 + 6]; f = TMP / f"rl_{n}_{k}.png"
    if not f.exists(): Image.open(ART / f"Units/{n}.png").convert("RGBA").crop((x, y, x + w, y + h)).save(f)
    s = 80 / u["ppu"] * u["scale"]; return f, (ox - u["pivotX"] * u["fw"]) * s, (oy - (1 - u["pivotY"]) * u["fh"]) * s, w * s, h * s, u["topPx"] * s
def was(n, x, y, k=1.0, c="idle", i=0): f, ox, oy, w, h, _ = old(n, c, i); return img(f, x + ox * k, y + oy * k, w * k, h * k)


# ------------------------------------------------------------------ line-up
ROLE = dict(goblin="Cận chiến, dao phay", archer="Bắn xa, một mắt nheo", sentry="Khiên, đâm giáo", briar="Lao vào cắn, không có tay", shroom="Nện gậy, sát thương vùng", boar="Búa thùng gỗ, đầu là layer riêng")
def sheet():
    W, H = 2200, 2330; s = rr(0, 0, W, H, 0, "#97c95f") + vt(60, 92, "CHAPTER 1: REDTHORN GLADE", 60, an="start", w=900) + vt(60, 140, "Bản nháp theo cách vẽ của Garden Rushers. Vẽ bằng code, chưa đưa vào game.", 30, an="start", w=500)
    for i, (n, x, y, k) in enumerate((("goblin", 290, 700, 1.08), ("archer", 830, 700, 1.08), ("sentry", 1380, 700, 1.08), ("briar", 1910, 700, 1.08), ("shroom", 620, 1480, .92), ("boar", 1500, 1480, .74))):
        u = A.BY[n]; s += put(u, x, y, k) + vt(x, y + 62, u.name, 34, w=800) + vt(x, y + 100, f"{u.tier.capitalize()}. {ROLE[n]}", 25, w=500)
    s += rr(40, 1625, W - 80, 665, 28, "#a9d673") + vt(80, 1685, "Đúng cỡ trong trận (màn hình 1080)", 30, an="start", w=800)
    for j, (t, y) in enumerate((("Đang có", 1960), ("Bản mới", 2255))):
        s += vt(80, y - 40, t, 28, an="start", w=600)
        for i, u in enumerate(A.UNITS):
            x = 300 + i * 172 + (i > 3) * 30 + (i > 4) * 70; s += (F(E(x, y - 2, 40, 12), "#1b1a3a", .2) + was("mon_thorn_" + u.id, x, y)) if j == 0 else put(u, x, y - 8, size(u.id))
        for i, u in enumerate(A.UNITS):
            x = 1540 + i * 96 + (i > 4) * 40; q = g(was("mon_thorn_" + u.id, 0, 0), x, y, .46) if j == 0 else g(A.svg(u), x, y - 8, size(u.id) * .46); s += f'<g filter="url(#sil)">{q}</g>'
    return _shot(("rl_sheet", W, H, '<filter id="sil"><feColorMatrix values="0 0 0 0 .1  0 0 0 0 .1  0 0 0 0 .16  0 0 0 1 0"/></filter>' + s, TMP / "rl_sheet_o.png")).convert("RGB").save(OUT / "chapter1_concept.png")


# ------------------------------------------------------------------ layers: every sprite alone, then put together, then the blow
VN = dict(body="thân + đầu + chân", body_dead="mặt khi chết", cap="mũ", crown="vương miện", hand_L="tay trái", hand_R="tay phải", cleaver="dao", bow="cung", arrow="tên", shield="khiên", spear="giáo", thorns="lưng gai", staff="gậy", mane="bờm", head="đầu", head_dead="đầu khi chết", hammer="búa")
def layers():
    W, RH = 2580, 350; H = 170 + RH * 6 + 30; s = rr(0, 0, W, H, 0, "#2a2f4a") + vt(50, 78, "TÁCH LAYER", 56, "#fff", "start", 900) + vt(50, 126, "Mỗi ô là một sprite rời. Mọi chuyển động chỉ là dời, xoay, co giãn các sprite này.", 28, "#c9cee6", "start", 500)
    jobs = [(u, l) for u in A.UNITS for l in u.layers]
    ims = render([(g(l[3], 420, 420, .8), 840, 840) for u, l in jobs]); box = {(u.id, l[0]): im.getchannel("A").getbbox() for (u, l), im in zip(jobs, ims)}
    n = [0]
    for r, u in enumerate(A.UNITS):
        y = 160 + r * RH; s += rr(30, y, W - 60, RH - 16, 24, "#3a4164"); k = dict(boar=.31, shroom=.44).get(u.id, .58)
        s += put(u, 200, y + 286, k) + vt(200, y + 322, u.name, 24, "#fff", w=800)
        x = 390
        for l in sorted(u.layers, key=lambda q: (q[4] == "dead", {"body": 0, "head": 1}.get(q[1], 2), q[0])):
            b = box[u.id, l[0]]; w, h = (b[2] - b[0]) / .8 * k, (b[3] - b[1]) / .8 * k; cx, cy = ((b[0] + b[2]) / 2 - 420) / .8 * k, ((b[1] + b[3]) / 2 - 420) / .8 * k; cw = max(w, 104) + 22
            s += g(l[3], x + cw / 2 - cx, y + 150 - cy, k); q = g(l[3], 0, 0, 1)
            if l[4] != "dead" or True: s += L(f"M{x + cw / 2 - cx - 9:.0f},{y + 150 - cy:.0f} h18 M{x + cw / 2 - cx:.0f},{y + 150 - cy - 9:.0f} v18", "#fff", 7) + L(f"M{x + cw / 2 - cx - 8:.0f},{y + 150 - cy:.0f} h16 M{x + cw / 2 - cx:.0f},{y + 150 - cy - 8:.0f} v16", "#ff3d7f", 4)
            s += vt(x + cw / 2, y + 322, "thân + chân" if (u.id, l[0]) == ("boar", "body") else VN[l[0]], 19, "#c9cee6", w=500); x += cw
        T = A.CLIPS[u.id]["attack"][0]; best = dict(goblin=(.21, .33, .5), archer=(.40, .54, .7), sentry=(.28, .4, .62), briar=(.26, .37, .5), shroom=(.4, .52, .7), boar=(.46, .58, .8))[u.id]
        k2 = k * .68; x0 = W - 780; s += rr(x0, y + 14, 736, RH - 62, 18, "#7fb552")
        for i, t in enumerate(best): s += put(u, x0 + 135 + i * 235, y + 226, k2, "attack", t) + vt(x0 + 125 + i * 235, y + 324, ("lấy đà", "ra đòn", "thu về")[i] + f" {t:.2f}s", 19, "#c9cee6", w=500)
        if x > x0: print("row too long:", u.id, round(x - x0))
    return _shot(("rl_layers", W, H, s, TMP / "rl_layers_o.png")).convert("RGB").save(OUT / "layers.png")


# ------------------------------------------------------------------ on the real field, between the real heroes
HEROES = [("hero_knight_f2", -1.1, 2.0, "attack", 2, .7), ("hero_axe_f2", 1.5, 1.5, "attack", 2, .55), ("hero_bow_f1", -2.4, -1.8, "attack", 2, 1), ("hero_mage_f1", 2.2, -2.1, "attack", 2, .9)]
FOES = [("boar", .2, 6.3, "attack", .30, .72), ("goblin", -1.3, 3.6, "attack", .33, .35), ("goblin", 1.6, 3.3, "attack", .20, .6), ("sentry", -3.0, 4.3, "walk", .1, .8), ("briar", 3.1, 4.6, "walk", .12, 1), ("shroom", -2.8, 8.0, "walk", .22, 1), ("archer", 2.9, 7.4, "attack", .42, 1), ("goblin", 1.4, 10.2, "walk", .4, 1), ("briar", -.6, 10.8, "walk", .3, 1), ("archer", 3.2, 10.6, "walk", .2, 1), ("sentry", -3.2, 11.3, "walk", .5, 1)]
LINE_, CREAMY = "#1a1c3c", "#fff4dc"
def tx(x, y, s, size, c="#fff", an="middle", sw=None): return T(x, y + size * .36, s, size, c, 0, LINE_, size * .26 if sw is None else sw, an)
def ic(n, cx, cy, s): return img(f"Icons/Field/{n}.png" if (ART / f"Icons/Field/{n}.png").exists() else f"Icons/{n}.png", cx - s / 2, cy - s / 2, s, s)
def btn(c, x, y, w, h, r=30): return rr(x, y, w, h, r, INK) + rr(x + 8, y + 8, w - 16, h - 16, r - 7, dark(c, .66)) + rr(x + 8, y + 8, w - 16, h - 29, r - 7, c) + rr(x + 18, y + 14, w - 36, 8, 4, lite(c, .6))
def pill(x, y, w, h=56): return rr(x, y, w, h, h / 2, INK) + rr(x + 5, y + 5, w - 10, h - 10, h / 2 - 5, "#262c56")
def hud(H):
    s = '<linearGradient id="sh" x2="0" y2="1"><stop offset="0" stop-color="#262c56" stop-opacity=".34"/><stop offset="1" stop-color="#262c56" stop-opacity="0"/></linearGradient><rect width="1080" height="160" fill="url(#sh)"/>'
    s += btn("#3f9bf5", 20, 22, 100, 100) + ic("pause", 70, 68, 52) + tx(500, 72, "Wave 15/15", 58, CREAMY) + pill(748, 44, 166) + ic("gold", 754, 72, 68) + tx(892, 72, "1250", 38, CREAMY, "end", 0) + pill(952, 44, 108) + ic("essence", 958, 72, 64) + tx(1040, 72, "7", 38, CREAMY, "end", 0)
    y = H - 58; s += rr(428, y - 38, 224, 76, 38, "#000", .6) + "".join(ic("heart", 474 + i * 66, y, 62) for i in range(3))
    return s + btn("#ffb52e", 934, H - 138, 126, 112) + tx(997, H - 86, "x2", 52) + rr(16, H - 127, 132, 64, 32, "#000", .6) + ic("skull", 52, H - 95, 50) + tx(106, H - 95, "11", 40, CREAMY, sw=0)
_top = {}
def battle(new, by=None, tag=None):
    by = by or A.BY
    W, H, b = 1080, 1920, -6.75; sy = lambda y: H - (y - b) * 80; bg = Image.open(ART / "Bg/Field/bg_meadow.png"); h = 1080 * bg.height / bg.width; k = max(1, (sy(-10) + 16) / h)
    s = img("Bg/Field/bg_meadow.png", 540 - 540 * k, sy(-10) - h * k, 1080 * k, h * k) + img("Bg/Field/wall_bg_meadow.png", 0, sy(-6.75) - 216, 1080, 216)
    for n, x, y, c, i, hp in sorted(HEROES + FOES, key=lambda u: -u[2]):
        X, Y = 540 + x * 80, sy(y); hero = n.startswith("hero"); big = n in ("boar", "shroom")
        if hero: q, top = was(n, X, Y, 1, c, i), old(n)[5]
        elif new: q, top = g(A.svg(by[n], c, i * (1 if c == "attack" else A.CLIPS[n][c][0])), X, Y, size(n)), _top[n]
        else: q, top = was("mon_thorn_" + n, X, Y, 1, c, 2 if c == "attack" else int(i * 8)), old("mon_thorn_" + n)[5]
        rx = 48 if hero else A.BY[n].shadow * (size(n) * .9 if new else GAME) * 1.22 + 6; bw = 150 if n == "boar" else 96
        s += L(E(X, Y, rx, rx * .37), "#6fe0ff" if hero else "#ff5a5a", 5, .8) + F(E(X, Y, rx - 2, rx * .33), INK, .2) + q + rr(X - bw / 2, Y - top - 24, bw, 18, 5, LINE_) + rr(X - bw / 2 + 4, Y - top - 20, (bw - 8) * hp, 10, 3, "#6fd84a" if hero else "#f0504a")
    for t, x, y, z in (("245", -1.5, 6.0, 58), ("118", 2.2, 5.6, 48)): s += tx(540 + x * 80, sy(y), t, z)
    n = tag or ("new" if new else "now"); im = _shot((f"rl_b{n}", W, H, s + hud(H), TMP / f"rl_b{n}_o.png")).convert("RGB")
    if new and not tag: im.save(OUT / "battle_new.png")
    return im
def tops():
    for u, im in zip(A.UNITS, render([(g(A.svg(u), 200, 390, size(u.id)), 400, 400) for u in A.UNITS])): _top[u.id] = 390 - im.getchannel("A").getbbox()[1]
def battles():
    tops()
    with ThreadPoolExecutor(2) as ex: a, b = ex.map(battle, (False, True))
    o = Image.new("RGB", (2220, 2020), "#20233f"); d = ImageDraw.Draw(o); f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)
    for x, im, t in ((20, a, "Đang có trong game"), (1120, b, "Bản nháp mới")): o.paste(im, (x, 80)); d.text((x + 540, 40), t, "#fff", f, "mm")
    o.save(OUT / "battle_compare.png"); return {k: round(v) for k, v in _top.items()}


# ------------------------------------------------------------------ takes for the eyes, large and on the field at game size
def eyes():
    W, k0 = 2640, dict(boar=.40, shroom=.54); takes = (("dots", "Trước: có chấm"), ("white", "A: trắng, không chấm"), ("yellow", "B: vàng, không chấm"), ("slit", "C: chỉ còn khe mắt đen"))
    H = 60 + 480 * len(takes); s = rr(0, 0, W, H, 0, "#a4c76a")
    for j, (e, t) in enumerate(takes):
        y = 470 + j * 480; s += vt(40, y - 380, t, 34, an="start", w=800); us = A.build(e)
        for i, u in enumerate(us): s += put(u, 190 + i * 285 + (i == 5) * 60, y, k0.get(u.id, .68))
        for i, u in enumerate(us): s += put(u, (2050, 2230, 2420, 2030, 2210, 2470)[i], y - (250 if i < 3 else 0), size(u.id) * (.72 if i == 5 else 1))
    tops(); o = Image.new("RGB", (3 * 900 + 40, 900), "#20233f"); d = ImageDraw.Draw(o); ft = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
    for j, (e, t) in enumerate(takes[1:]): o.paste(battle(True, {u.id: u for u in A.build(e)}, "eye_" + e).crop((110, 330, 990, 1150)), (20 + j * 910, 70)); d.text((460 + j * 910, 36), t, "#fff", ft, "mm")
    o.save(OUT / "eyes_battle.png")
    return _shot(("rl_eyes", W, H, s, TMP / "rl_eyes_o.png")).convert("RGB").save(OUT / "eyes.png")


# ------------------------------------------------------------------ moving preview: the same layers and keys, played by the browser
def html():
    us = [dict(id=u.id, name=u.name, tier=u.tier, role=ROLE[u.id], shadow=u.shadow, bones=u.bones, layers=[dict(n=n, b=b, z=z, s=s, st=st, vn=VN[n]) for n, b, z, s, st in sorted(u.layers, key=lambda l: l[2])], clips=A.CLIPS[u.id]) for u in A.UNITS]
    (OUT / "preview.html").write_text((HERE / "rush_lab.html").read_text(encoding="utf8").replace("/*DATA*/null", json.dumps(us, ensure_ascii=False, separators=(",", ":"))), encoding="utf8")


JOB = dict(sheet=sheet, layers=layers, battle=battles, html=html, eyes=eyes)
with ThreadPoolExecutor(4) as ex:
    for w, r in zip(WHAT, ex.map(lambda w: JOB[w](), WHAT)): print(w, r or "ok")
