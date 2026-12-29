"""Take D2 of heroes4_lab.py: how a card shows the role of its hero. White signs instead of little weapons (a sword on an archer reads as her weapon), the filter buttons carry the same signs.
python heroes5_lab.py OUTDIR      R1: badge and rank in one tag.  R2: badge at the start of the star strip.  R3: a large pale sign behind the hero.  R4: only the colour of the card"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import heroes3_lab as D, heroes4_lab as H4
from homenav_lab import SH, W, icon, txt, dot, DIM
from herodetail_lab import left, tw
HOW = "R1"
SHIELD = "M0,-40 C14,-30 26,-28 36,-28 V-2 C36,22 18,36 0,44 C-18,36 -36,22 -36,-2 V-28 C-26,-28 -14,-30 0,-40Z"
SWORD = P((0, -56), (11, -42), (11, 10), (-11, 10), (-11, -42)) + P((-27, 16), (27, 16), (27, 27), (-27, 27)) + P((-6, 32), (6, 32), (6, 50), (-6, 50))      # blade, guard and grip apart, so that it stays a sword when small
SIGN = dict(t=SHIELD, a=SWORD, s=star(4, 46, 17))
def sign(role, x, y, z, col="#fff", op=None): return g(F(SIGN[role], col, op) + (L(SIGN[role], col, 2 if role == "a" else 6) if op is None else ""), x, y, z / 100, 40 if role == "a" else 0)
def badge(role, x, y, r): c = D.ROLE[role][0]; return F(E(x, y, r), INK) + F(E(x, y, r * .84), dark(c, .72)) + F(E(x, y - r * .06, r * .78), c) + sign(role, x, y + r * .06, r * 1.16, INK, .35) + sign(role, x, y - r * .02, r * 1.1)
def card(c, x, y, w, h, up, note):
    key, _, role, rk, st, a, b = c; z = w / 188; m = x + w / 2; d = R(x, y, w, h, 24 * z); col = D.ROLE[role][0] if rk else "#454a72"; strip = 40 * z if st or not rk else 0
    s = F(d, col) + (sign(role, x + w * .74, y + h * .3, 150 * z, "#ffffff", .3) if rk and HOW == "R3" else "") + H4.face(key, x, y, w, h - strip * 1.02, not rk, min(1.12, (h - strip * 1.02) / (w * H4.RATIO)) if strip else h / (w * H4.RATIO) * .9)
    if strip: s += F(P((x, y + h - 36 * z), (x + w, y + h - 46 * z), (x + w, y + h), (x, y + h)), mix(col, INK, .62))
    s = F(R(x, y + 7, w, h, 24 * z), INK, .3) + clip(d, s) + L(d, INK, 7)
    if not rk: return s + icon("lock", m, y + h * .5, 80 * z) + txt(m, y + h - 21 * z, "Camp 5", 28 * z, DIM)
    q = 0
    if HOW == "R1":      # as the currency pills: the badge hangs over the left end, the number follows
        t = f"Lv.{rk}"; end = (26 + 106) * z; room = end - 52 * z; fs = 34 * z * min(1, (room - 6 * z) / tw("Lv.88", 34 * z)); s += F(R(x + 26 * z, y + 11 * z, 106 * z, 38 * z, 13 * z), INK, .7) + badge(role, x + 25 * z, y + 30 * z, 27 * z) + txt(x + (52 * z + end) / 2, y + 30 * z, t, fs, "#fff")
    else: s += left(x + 15 * z, y + 29 * z, f"Rank {rk}", 30 * z, "#fff")
    if HOW == "R2": s += badge(role, x + 26 * z, y + h - 26 * z, 26 * z); q = 24 * z
    n = 30 if HOW == "R2" else 33
    for i in range(st): s += icon("star_silver", m + q + (i - (st - 1) / 2) * n * z, y + h - 20 * z, (36 if HOW == "R2" else 40) * z)
    return s + (icon("arrow_up", x + w - 14, y + 2, 58) if up else "") + (dot(x + w - 10, y + 6, 46) if note else "")
def filters(y):
    s = F(E(98, y, 46), "#fff") + F(E(98, y, 40), INK) + F(E(98, y, 37), "#36b0d8") + txt(98, y, "All", 36, "#fff")
    return s + "".join(badge(r, 204 + i * 100, y, 41) for i, r in enumerate("tas"))
D.card, D.filters = card, filters

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); jobs = {}
    for k in ("R1", "R2", "R3", "R4"):
        HOW = k
        for h in (1920, 2400): jobs[k, h] = D.take(h, 4)
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"heroes_D2_{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); old = Image.open(OUT / "heroes_D2_face_1920.png").convert("RGB")
    cols = [("Vòng trước", "Icon vũ khí nhỏ trong đĩa xanh đen", old), ("R1: gắn liền với rank", "Huy hiệu + số rank thành một nhãn", im["R1", 1920]), ("R2: đầu dải sao", "Huy hiệu và sao chung một dải", im["R2", 1920]), ("R3: hình chìm sau lưng", "Ký hiệu lớn, mờ trên nền thẻ", im["R3", 1920]), ("R4: chỉ dùng màu thẻ", "Bỏ hẳn ký hiệu trên thẻ", im["R4", 1920])]
    def sheet(name, box, w, cols):
        q0 = cols[0][2].crop(box); hh = round(w * q0.height / q0.width); o = Image.new("RGB", (len(cols) * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.crop(box).resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / name)
    sheet("compare_role_1920.png", (0, 0, W, 1920), 560, cols)
    for n, part in (("1", cols[:3]), ("2", cols[3:])): sheet(f"closeup_role_{n}.png", (0, 230, W, 1190), 860, part)
