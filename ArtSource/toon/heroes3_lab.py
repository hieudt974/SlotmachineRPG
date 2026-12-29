"""Third round of heroes_lab.py, after a second reference: dark calm ground, cards without names - only rank, role, stars and an arrow. Filters as round buttons above the tab bar.
python heroes3_lab.py OUTDIR      D1: five cards in a row everywhere.  D2: the reserves larger, four in a row.  Run heroes2_lab.py first (the sheet shows C2)"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import rig, heroes
from homenav_lab import SH, W, rr, icon, txt, fat, dot, SKIN, CREAMY, DIM
from herodetail_lab import left, right, tw, NAVY, DEEP, YEL
from heroes_lab import SIL, img, top, nav
from heroes2_lab import TEAM, REST
SKIN.update(blue=("#4a9af5", "#8cc4ff", "#2a66b8"))
ROLE = dict(t=("#4a94ee", "role_tanker"), a=("#f2b32e", "role_attacker"), s=("#9a62e4", "role_support"))      # the colours the roles have in the game now
SHIFT = dict(knight=4, axe=-14, blade=14, bow=-2, mage=-16, hook=-10, necro=-2, tink=0, heal=-14, luck=-4)
def body(key, x, feet, k): u = heroes.H[f"{key}_f1"]; return g(rig.draw({**u, "noshadow": 1}, rig.idle(u)[0]), x + SHIFT[key] * k, feet, k)
def card(c, x, y, w, h, up, note):
    key, _, role, rk, st, a, b = c; z = w / 188; m = x + w / 2; d = R(x, y, w, h, 24 * z); col, ic = ROLE[role]; col = col if rk else "#454a72"; feet = y + h - (44 if st or not rk else 26) * z; k = .74 * z
    s = F(d, col) + F(E(m, y + h * .5, w * .75, h * .5), "url(#lit)", None if rk else .2)
    if rk: s += F(E(m, feet + 2, 66 * k, 13 * k), INK, .3) + body(key, m, feet, k)
    else: s += f'<g filter="url(#sil)" opacity=".8">{body(key, m, feet, k)}</g>'
    if st or not rk: s += F(P((x, y + h - 36 * z), (x + w, y + h - 46 * z), (x + w, y + h), (x, y + h)), INK, .55)
    s = F(R(x, y + 7, w, h, 24 * z), INK, .3) + clip(d, s) + L(d, INK, 7)
    if not rk: return s + icon("lock", m, y + h * .46, 80 * z) + txt(m, y + h - 21 * z, "Camp 5", 28 * z, DIM)
    s += left(x + 15 * z, y + 29 * z, f"Rank {rk}", 30 * z, "#fff")      # on the left: the arrow has the right corner, weapons stay free
    s += F(E(x + 33 * z, y + 70 * z, 21 * z), INK) + F(E(x + 33 * z, y + 70 * z, 17 * z), "#2f3a78") + icon(ic, x + 33 * z, y + 70 * z, 34 * z)
    for i in range(st): s += icon("star_silver", m + (i - (st - 1) / 2) * 33 * z, y + h - 22 * z, 40 * z)
    return s + (icon("arrow_up", x + w - 14, y + 2, 58) if up else "") + (dot(x + w - 10, y + 6, 46) if note else "")
def head(y, t): return F(R(24, y, W - 48, 84, 42), "#141530", .55) + left(76, y + 42, t, 46, "#fff")
def filters(y):
    s = F(E(98, y, 46), "#fff") + F(E(98, y, 40), INK) + F(E(98, y, 37), "#36b0d8") + txt(98, y, "All", 36, "#fff")
    for i, r in enumerate("tas"): x = 204 + i * 100; s += F(E(x, y, 40), INK) + F(E(x, y, 34), ROLE[r][0]) + icon(ROLE[r][1], x, y, 52)
    return s
TRIM = 1      # the larger reserves of D2 may be lower than their width asks for
CH = (252, 272)      # height of a team card on a short and on a tall screen
def take(H, cols):
    tall = H > 2100; ch = CH[tall]; y = 142
    s = SIL + '<radialGradient id="lit"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><linearGradient id="dim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15162e" stop-opacity="0"/><stop offset=".45" stop-color="#15162e" stop-opacity=".9"/><stop offset="1" stop-color="#15162e"/></linearGradient>'
    s += img("Bg/bg_home.png", 0, (H - 2400) / 2, W, 2400) + F(R(0, 0, W, H, 0), "#38365e", .88)
    s += F(R(24, y, W - 48, 84, 42), "#141530", .55) + icon("swords", 82, y + 42, 112) + left(150, y + 42, "Team", 46, "#fff") + left(166 + tw("Team", 46) + 14, y + 42, "755", 46, YEL) + fat("blue", 800, y + 2, 250, 80, 38, 10, False) + txt(925, y + 37, "Change", 40, "#fff")
    y += 128
    for i, c in enumerate(TEAM): s += card(c, 34 + i * 206, y, 188, ch, True, False)
    y += ch + 42; s += head(y, "Reserves"); y += 118
    w = 188 if cols == 5 else 238; st = 206 if cols == 5 else 258; h = round(ch * w / 188 * (TRIM if cols == 4 else 1))
    for i, c in enumerate(REST): s += card(c, 34 + i % cols * st, y + i // cols * (h + 24), w, h, False, c[3] and c[5] >= c[6])
    f = H - 176 - 96; s += F(R(0, f - 150, W, 260, 0), "url(#dim)") + filters(f)
    return s + top() + nav(H)

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); D = SH / "shots_spotlight"
    jobs = {(k, h): take(h, n) for k, n in (("D1", 5), ("D2", 4)) for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"heroes_{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    for h, f in ((1920, "006_heroes.png"), (2400, "094_phone2400_list.png")):
        cols = [("Đang có", "", Image.open(D / f).convert("RGB")), ("C2: theo ref trước", "Thẻ nhạt, có tên và thanh mảnh", Image.open(OUT / f"heroes_C2_{h}.png").convert("RGB")), ("D1: theo ref mới, 5 thẻ mỗi hàng", "Không tên; rank, vai trò, sao", im["D1", h]), ("D2: dự bị to hơn, 4 thẻ mỗi hàng", "Đỡ trống khi còn ít hero", im["D2", h])]
        w = 660; hh = round(w * h / W); o = Image.new("RGB", (4 * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / f"compare_D_{h}.png")
