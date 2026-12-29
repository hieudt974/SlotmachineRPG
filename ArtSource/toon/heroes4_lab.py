"""The takes A, C1, C2, D1, D2 of the Heroes page again, with the close-ups of Art/Portraits on every card (also the team) instead of the whole heroes.
python heroes4_lab.py OUTDIR      layouts come from heroes_lab, heroes2_lab and heroes3_lab, only the cards are drawn here"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import heroes_lab as A, heroes2_lab as B, heroes3_lab as D
from homenav_lab import SH, W, rr, icon, txt, dot, DIM
from herodetail_lab import left, DEEP
from heroes_lab import img, TINT, rank
RATIO = 304 / 292
def face(key, x, y, w, h, lock=False, big=1.1):      # rays and close-up standing on the lower edge of the window; a bit larger and lower than the file, some files end short of their edge
    k = min(big, h / (w * RATIO) * 1.05); pw, ph = w * k, w * RATIO * k; q = f"Portraits/hero_{key}.png"; x0, y0 = x + (w - pw) / 2, y + h - ph * .965
    return (f'<g filter="url(#sil)" opacity=".85">' + img(q, x0, y0, pw, ph) + "</g>") if lock else img("Portraits/light.png", x, y + h - max(h, w * RATIO), w, max(h, w * RATIO)) + img(q, x0, y0, pw, ph)
def team_a(xs, feet, k, size=38):
    s = ""
    for x, (key, n, r, up) in zip(xs, A.TEAM): w, h = 186, 172; d = R(x - w / 2, feet + 12 - h, w, h, 26); s += clip(d, F(d, TINT[key]) + face(key, x - w / 2, feet + 12 - h, w, h)) + L(d, INK, 7) + txt(x, feet + 58, n, size, "#fff") + rank(x, feet + 102, r, up, 32)
    return s
def card_c(c, x, y, w, h, k, byrole, size):
    key, n, role, rk, st, a, b = c; m = x + w / 2; bar, name = 46, 56; col = (B.ROLE[role] if byrole else B.SAND) if rk else "#4c5a86"; d = R(x, y, w, h, 26); v = y + h - bar - name
    inner = F(d, col) + clip(R(x, y, w, v - y, 0), face(key, x, y, w, v - y, not rk)) + F(R(x, v, w, name, 0), mix(col, B.BR, .28) if rk else "#39446e") + F(R(x, v - 2, w, 4, 0), B.BR if rk else "#262d55", .7)
    inner += B.foot(x, y + h - bar, w, bar, rk, a, b, 0) + F(R(x, y + h - bar - 3, w, 4, 0), B.BR, .7) if rk else F(R(x, y + h - bar, w, bar, 0), DEEP) + txt(m, y + h - bar / 2, "Camp 5", 30, DIM)
    s = F(R(x, y + 7, w, h, 26), INK, .22) + clip(d, inner) + L(d, B.BR if rk else "#262d55", 5) + txt(m, v + name / 2 - 1, n, size, "#fff" if rk else DIM)
    if not rk: return s + icon("lock", m, y + (v - y) * .56, 84)
    s += B.badge(x + 20, y + h - bar / 2, rk, .9) + (B.tag(x + w - 20, y + 14, st, .84) if st else "")
    return s + (icon("arrow_up", x + w - 24, y + h - bar / 2 - 2, 46) if a >= b else "")
def card_d(c, x, y, w, h, up, note):
    key, _, role, rk, st, a, b = c; z = w / 188; m = x + w / 2; d = R(x, y, w, h, 24 * z); col, ic = D.ROLE[role]; col = col if rk else "#454a72"; strip = 40 * z if st or not rk else 0
    s = F(d, col) + face(key, x, y, w, h - strip * 1.02, not rk, 1.12)
    if strip: s += F(P((x, y + h - 36 * z), (x + w, y + h - 46 * z), (x + w, y + h), (x, y + h)), mix(col, INK, .62))
    s = F(R(x, y + 7, w, h, 24 * z), INK, .3) + clip(d, s) + L(d, INK, 7)
    if not rk: return s + icon("lock", m, y + h * .5, 80 * z) + txt(m, y + h - 21 * z, "Camp 5", 28 * z, DIM)
    s += left(x + 15 * z, y + 29 * z, f"Rank {rk}", 30 * z, "#fff")
    ex, ey = x + w - 32 * z, y + 68 * z; s += F(E(ex, ey, 21 * z), INK) + F(E(ex, ey, 17 * z), "#2f3a78") + icon(ic, ex, ey, 34 * z)
    for i in range(st): s += icon("star_silver", m + (i - (st - 1) / 2) * 33 * z, y + h - 20 * z, 40 * z)
    return s + (icon("arrow_up", x + w - 14, y + 2, 58) if up else "") + (dot(x + w - 10, y + 6, 46) if note else "")
A.team, B.card, D.card, D.CH, D.TRIM = team_a, card_c, card_d, (290, 304), .92

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); SHOT = SH / "shots_spotlight"
    f = dict(A=A.take_a, C1=lambda h: B.take(h, False), C2=lambda h: B.take(h, True), D1=lambda h: D.take(h, 5), D2=lambda h: D.take(h, 4)); jobs = {(k, h): q(h) for k, q in f.items() for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"heroes_{k}_face_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    NAME = dict(A=("A: giữ bố cục, bỏ khung", "Mỗi hero một màu nền"), C1=("C1: ref 1, thẻ một màu", "Có tên và thanh mảnh"), C2=("C2: ref 1, màu theo vai trò", "Có tên và thanh mảnh"), D1=("D1: ref 2, 5 thẻ mỗi hàng", "Không tên; rank, vai trò, sao"), D2=("D2: ref 2, dự bị to hơn", "4 thẻ mỗi hàng"))
    for h, n in ((1920, "006_heroes.png"), (2400, "094_phone2400_list.png")):
      for part, ks in (("AC", ("A", "C1", "C2")), ("D", ("D1", "D2"))):
        cols = [("Đang có", "", Image.open(SHOT / n).convert("RGB"))] + [(*NAME[k], im[k, h]) for k in ks]; w = 660; hh = round(w * h / W); o = Image.new("RGB", (len(cols) * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / f"compare_face_{part}_{h}.png")
