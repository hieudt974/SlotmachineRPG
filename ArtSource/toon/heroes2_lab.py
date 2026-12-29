"""Second round of heroes_lab.py, after a reference picture: a warm band across the screen holds the team, every card is one flat colour with the whole hero, rank and shards in one bar at its foot.
python heroes2_lab.py OUTDIR      C1: all cards in one colour.  C2: soft colour by role.  Stars and shards are sample numbers"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import rig, heroes
from homenav_lab import SH, W, rr, icon, txt, fat, CREAMY, DIM
from herodetail_lab import left, right, tw, NAVY, DEEP, YEL
from heroes_lab import SIL, img, top, nav, change
BR = "#5b3420"; SAND = "#f3c493"; ROLE = dict(t="#7cb2f4", a=SAND, s="#8fd0a0")
#        key, name, role, rank, star, shards, needed
TEAM = [("knight", "Rowan", "t", 14, 3, 6, 8), ("axe", "Brunn", "a", 13, 2, 3, 5), ("blade", "Nyx", "a", 14, 4, 9, 8), ("bow", "Fern", "a", 12, 2, 4, 5), ("mage", "Pip", "s", 13, 2, 1, 5)]
REST = [("hook", "Bo", "a", 15, 3, 5, 8), ("necro", "Morrow", "s", 9, 0, 3, 3), ("tink", "Otto", "s", 8, 0, 1, 3), ("heal", "Mira", "s", 10, 1, 2, 3), ("luck", "Jinx", "s", 0, 0, 0, 3)]
SHIFT = dict(knight=2, axe=-14, blade=14, bow=-4, mage=-16, hook=-8, necro=-4, tink=0, heal=-12, luck=0)      # hero and weapon together stand in the middle of the card
def body(key, x, feet, k, op=1): u = heroes.H[f"{key}_f1"]; x += SHIFT[key] * k; return F(E(x, feet, 70 * k, 14 * k), BR, .3 * op) + g(rig.draw({**u, "noshadow": 1}, rig.idle(u)[0]), x, feet, k)
def tag(x, y, n, z=1.0): return g(S(star(5, 41, 24), "#6fb4e8", "#2b4a86", 7, (-3, -4), "#4f8fcb"), x, y, z) + T(x, y + 13 * z, str(n), 34 * z, "#fff", st="#2b4a86", sw=7 * z)
def foot(x, y, w, h, rank, a, b, r):       # rank on a round badge, behind it the shards towards the next star
    f = min(1, a / b); x0 = x + 30; w0 = w - 30; full = f == 1; c = "#6fd04a" if full else "#f79a34"
    s = F(R(x, y, w, h, r), "#2f3a62") + (F(R(x, y, 30 + w0 * f, h, 0), c) + F(R(x, y + 5, 30 + w0 * f, 8, 0), "#fff", .3))
    for i in range(1, b): s += F(R(x0 + 14 + (w0 - 14) * i / b - 1.5, y, 3, h, 0), "#141a38", .35)
    return s
def badge(x, y, n, z=1.0): return F(E(x, y + 4, 38 * z), INK, .25) + F(E(x, y, 38 * z), BR) + F(E(x, y, 32 * z), "#f08a26") + F(E(x, y - 3 * z, 28 * z, 26 * z), "#ffa83c") + T(x, y + 13 * z, str(n), 37 * z, "#fff", st=BR, sw=8 * z)
def card(c, x, y, w, h, k, byrole, size):
    key, n, role, rk, st, a, b = c; m = x + w / 2; bar = 46; col = (ROLE[role] if byrole else SAND) if rk else "#4c5a86"; d = R(x, y, w, h, 26); feet = y + h - bar - 66
    s = F(R(x, y + 7, w, h, 26), INK, .22)
    inner = F(d, col) + F(R(x + 5, y + 5, w - 10, 9, 5), "#fff", .28 if rk else .1)
    inner += foot(x, y + h - bar, w, bar, rk, a, b, 0) + F(R(x, y + h - bar - 3, w, 4, 0), BR, .55) if rk else F(R(x, y + h - bar, w, bar, 0), DEEP) + txt(m, y + h - bar / 2, "Camp 5", 30, DIM)
    s += clip(d, inner) + L(d, BR if rk else "#262d55", 5)
    s += body(key, m, feet, k) if rk else f'<g filter="url(#sil)" opacity=".75">{body(key, m, feet, k)}</g>'
    s += txt(m, feet + 36, n, size, "#fff" if rk else DIM)
    if not rk: return s + icon("lock", m, feet - 82 * k, 84)
    s += badge(x + 20, y + h - bar / 2, rk, .9) + (tag(x + w - 20, y + 14, st, .84) if st else "")
    return s + (icon("arrow_up", x + w - 24, y + h - bar / 2 - 2, 46) if a >= b else "")
def ribbon(x, y, w, h, t, n):
    k = 22; v = w - 150; q = P((x, y), (x + v, y), (x + v + k * 0, y + h), (x, y + h), (x + k, y + h / 2)); s = P((x, y), (x + w, y), (x + w - k, y + h / 2), (x + w, y + h), (x, y + h), (x + k, y + h / 2))
    return F(g_shift(s, 6), INK, .22) + F(s, "#f07a34") + F(q, "#ffa526") + F(R(x + 14, y + 6, w - 28, 7, 3), "#fff", .3) + L(s, BR, 6) + L(f"M{x + v},{y} V{y + h}", BR, 5) + txt(x + v / 2 + 10, y + h / 2, t, 44, "#fff") + txt(x + v + 66, y + h / 2, n, 44, "#fff")
def g_shift(d, dy): import re; return re.sub(r"(-?[\d.]+),(-?[\d.]+)", lambda m: f"{m[1]},{float(m[2]) + dy:.1f}", d)
def take(H, byrole):
    tall = H > 2100; y0 = 238; ch = 356 if tall else 322; bh = ch + 82
    s = SIL + '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb35e"/><stop offset=".5" stop-color="#ffdf86"/><stop offset="1" stop-color="#ffb859"/></linearGradient>'
    s += img("Bg/bg_home.png", 0, (H - 2400) / 2, W, 2400) + F(R(0, 0, W, H, 0), "#5a43b0", .62)
    # the band with its tab: the tab says what it is and how strong
    s += F(R(0, y0 + 8, W, bh, 0), INK, .25) + F(R(0, y0, W, bh, 0), "url(#gold)") + F(R(0, y0 - 3, W, 6, 0), BR) + F(R(0, y0 + bh - 3, W, 6, 0), BR)
    d = f"M36,{y0 + 6} V{y0 - 72} Q36,{y0 - 104} 68,{y0 - 104} H392 Q424,{y0 - 104} 424,{y0 - 72} V{y0 + 6}"
    s += F(d + "Z", "#ffb35e") + F(R(62, y0 - 95, 336, 8, 4), "#fff", .4) + L(f"M36,{y0} V{y0 - 72} Q36,{y0 - 104} 68,{y0 - 104} H392 Q424,{y0 - 104} 424,{y0 - 72} V{y0}", BR, 6) + txt(136, y0 - 48, "Team", 50, "#fff") + icon("swords", 252, y0 - 50, 78) + left(300, y0 - 48, "755", 48, "#fff")
    s += change(814, y0 - 58)
    for i, c in enumerate(TEAM): s += card(c, 32 + i * 207, y0 + 42, 188, ch, .62 if tall else .6, byrole, 40)
    y = y0 + bh + 44; s += ribbon(36, y, 500, 84, "Reserves", "4/5")
    s += F(R(608, y + 6, 104, 72, 36), "#ffffff", .22) + txt(660, y + 42, "All", 42, "#fff")
    for i, n in enumerate(("role_tanker", "role_attacker", "role_support")): s += icon(n, 776 + i * 106, y + 42, 64, .85)
    y += 122; w, h = 234, 372 if tall else 344
    for i, c in enumerate(REST): s += card(c, 36 + i % 4 * 258, y + i // 4 * (h + 34), w, h, .78 if tall else .74, byrole, 44)
    return s + top() + nav(H)

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); D = SH / "shots_spotlight"
    jobs = {(k, h): take(h, k == "C2") for k in ("C1", "C2") for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"heroes_{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    for h, f in ((1920, "006_heroes.png"), (2400, "094_phone2400_list.png")):
        cols = [("Đang có", "", Image.open(D / f).convert("RGB")), ("B: vòng trước", "Đội đứng trên sân khấu", Image.open(OUT / f"heroes_B_{h}.png").convert("RGB")), ("C1: theo ref, thẻ một màu", "Mọi thẻ cùng màu cát", im["C1", h]), ("C2: theo ref, màu theo vai trò", "Xanh: đỡ đòn, cát: tấn công, lục: hỗ trợ", im["C2", h])]
        w = 660; hh = round(w * h / W); o = Image.new("RGB", (4 * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(40)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / f"compare_C_{h}.png")
