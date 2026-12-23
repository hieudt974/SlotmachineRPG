"""python sheets.py: writes ../sprites/<id>.png (1x, transparent) and the review sheets."""
import json, multiprocessing, os, re, sys
from body import *
from PIL import Image, ImageDraw, ImageFont
import h_a, h_b, h_c, h_bow, m_a, m_b
F = {}
for m in (h_a, h_b, h_c, h_bow, m_a, m_b): F.update(m.F)
OUT = os.path.join(HERE, "..")
GAME = os.path.join(HERE, "..", "..", "..", "SlotBattlerUnity", "SlotBattler", "Assets")
DB = open(os.path.join(GAME, "Scripts", "Core", "Db.cs"), encoding="utf8").read()
FT = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)
BG, PANEL, TXT, DIM = (20, 18, 26), (33, 31, 43), (245, 240, 230), (165, 160, 178)
S = 3


def one(uid):
    fn = F[uid]; r = {}
    for sh in (0, 1):
        c = new(260, 200, 118, 180); fn(c); c.finish()
        if getattr(fn, "halo", None): c.halo(fn.halo)
        if sh: shadow(c, getattr(fn, "sh", 19), 2)
        im = c.image(); b = im.getbbox()
        if b[0] < 1 or b[1] < 1 or b[2] > 259 or b[3] > 199: print("CLIPPED", uid, b)
        r[sh] = (im.crop(b), 118 - b[0], 180 - b[1])
    r[0][0].save(os.path.join(OUT, "sprites", uid + ".png")); return uid, r[1]


def up(im, k): return im.resize((im.width * k, im.height * k), 0)


def put(sheet, spr, x, y, k=S):
    im, ox, oy = spr; q = up(im, k); sheet.paste(q, (int(x - ox * k), int(y - oy * k)), q)


def swatch(d, x, y, im, n=7):
    q = im.convert("RGBA"); cnt = {}
    for p in q.getdata():
        if p[3] == 255 and sum(p[:3]) > 190: cnt[p[:3]] = cnt.get(p[:3], 0) + 1
    pick = []
    for col, _ in sorted(cnt.items(), key=lambda t: -t[1]):
        if all(sum(abs(a - b) for a, b in zip(col, o)) > 95 for o in pick): pick.append(col)
        if len(pick) == n: break
    for i, col in enumerate(pick): d.rectangle([x + i * 26, y, x + i * 26 + 23, y + 17], fill=col)


def heroes(R, ids, name, title):
    CW, CH, L = 400, 372, 250
    im = Image.new("RGB", (L + CW * 4 + 24, 96 + CH * len(ids)), BG); d = ImageDraw.Draw(im); d.text((28, 22), title, font=FT(38, True), fill=TXT)
    for r, (art, nm, ti, forms) in enumerate(ids):
        y = 90 + r * CH; d.rounded_rectangle([14, y, im.width - 14, y + CH - 12], 14, fill=PANEL); d.text((34, y + 118), nm, font=FT(36, True), fill=TXT); d.text((34, y + 164), ti, font=FT(22), fill=DIM); swatch(d, 34, y + 206, R[art + "_f3"][0])
        for f in range(4):
            cx = L + CW * f + CW // 2; put(im, R["%s_f%d" % (art, f + 1)], cx - 14, y + CH - 58); d.text((cx, y + CH - 32), "%d. %s" % (f + 1, forms[f]), font=FT(20, True), fill=DIM, anchor="mm")
    im.save(os.path.join(OUT, name)); print(name, im.size)


def camps(R, C, name, title):
    rows = []
    for nm, ids in C:
        w = [max(R[i][0].width * S, 190) + 34 for i in ids]; h = max(R[i][2] for i in ids) * S; rows.append((nm, ids, w, h))
    W = max(sum(r[2]) for r in rows) + 70; H = 96 + sum(r[3] + 142 for r in rows)
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); d.text((28, 22), title, font=FT(38, True), fill=TXT); y = 90
    for nm, ids, w, h in rows:
        d.rounded_rectangle([14, y, W - 14, y + h + 130], 14, fill=PANEL); d.text((34, y + 12), nm, font=FT(28, True), fill=TXT); gap = (W - 70 - sum(w)) / len(ids); x = 35
        for i, ww in zip(ids, w):
            spr = R[i]; cx = x + (ww + gap) / 2; put(im, spr, cx - spr[0].width * S / 2 + spr[1] * S, y + h + 66)
            n, k = MON[i]; d.text((cx, y + h + 104), n + ("" if k == "Normal" else "  [%s]" % k.upper()), font=FT(20, True), fill={"Normal": DIM, "Elite": (180, 148, 232), "Boss": (255, 190, 80)}[k], anchor="mm"); x += ww + gap
        y += h + 142
    im.save(os.path.join(OUT, name)); print(name, im.size)


def compare(R, ids, name):
    U = {i["id"]: i for i in json.load(open(os.path.join(GAME, "Resources", "Art", "units.json")))["items"]}; CW, CH, n = 330, 660, 6
    im = Image.new("RGB", (CW * n + 28, 96 + CH * -(-len(ids) // n)), BG); d = ImageDraw.Draw(im); d.text((28, 22), "Cũ (đang trong game)  →  Mới (16-bit JRPG), cùng tỉ lệ", font=FT(36, True), fill=TXT)
    for k, i in enumerate(ids):
        x, y = 14 + k % n * CW, 90 + k // n * CH; d.rounded_rectangle([x, y, x + CW - 10, y + CH - 12], 14, fill=PANEL); u = U[i]; o = Image.open(os.path.join(GAME, "Resources", "Art", "Units", i + ".png")).convert("RGBA").crop((0, 0, u["fw"], u["fh"])); o = up(o, 2)
        im.paste(o, (x + (CW - 10 - o.width) // 2, y + 250 - o.height), o); s = R[i]; put(im, s, x + (CW - 10 - s[0].width * 2) / 2 + s[1] * 2, y + 575, 2); d.line([x + 30, y + 272, x + CW - 40, y + 272], fill=(70, 66, 88), width=2); d.text((x + CW / 2 - 5, y + 618), MON[i][0] if i in MON else FORM[i], font=FT(20, True), fill=DIM, anchor="mm")
    im.save(os.path.join(OUT, name)); print(name, im.size)


MON = {m[0]: (m[1], m[2]) for m in re.findall(r'E\("(mon_\w+)", "([^"]+)", EnemyType\.(\w+)', DB)}
HER = [(a, n, t, re.findall(r'"([^"]+)"', f)) for n, t, a, f in re.findall(r'H\("H_\w+", "([^"]+)", "([^"]+)", "(hero_\w+)".*?\n.*?new\[\] \{([^}]*)\}', DB)]
FORM = {"%s_f%d" % (a, i + 1): "%s: %s" % (n, f[i]) for a, n, t, f in HER for i in range(4)}
if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "sprites"), exist_ok=True)
    need = set(MON) | set(FORM); print("missing:", sorted(need - set(F)), "extra:", sorted(set(F) - need), "heroes", len(HER), "forms", len(FORM), "monsters", len(MON))
    with multiprocessing.Pool(8) as p: R = dict(p.map(one, list(F), 4))
    heroes(R, HER[:5], "01_heroes_a.png", "HERO 1/2  ·  16-bit JRPG"); heroes(R, HER[5:], "02_heroes_b.png", "HERO 2/2  ·  16-bit JRPG")
    K = [("Camp 1  ·  Redthorn Glade", "thorn"), ("Camp 2  ·  Glowmire", "mire"), ("Camp 3  ·  Sunken Sands", "sand"), ("Camp 4  ·  Red Rock Hills", "rock"), ("Camp 5  ·  Howling", "howl"), ("Camp 6  ·  Bandits", "band"), ("Camp 7  ·  Fort", "fort")]
    for i, nm in enumerate(re.findall(r'AddCamp\("([^"]+)"', DB)[:7]): K[i] = ("Camp %d  ·  %s" % (i + 1, nm), K[i][1])
    C = [(n, [i for i in MON if i.startswith("mon_" + k + "_")]) for n, k in K]
    camps(R, C[:4], "03_monsters_a.png", "QUÁI 1/2  ·  16-bit JRPG"); camps(R, C[4:], "04_monsters_b.png", "QUÁI 2/2  ·  16-bit JRPG")
    compare(R, [a + "_f3" for a, *_ in HER] + ["mon_thorn_goblin", "mon_thorn_boar", "mon_mire_gnash", "mon_sand_scorpion", "mon_howl_werewolf", "mon_band_raven", "mon_rock_foreman", "mon_fort_shaman"], "05_compare_old_new.png")
