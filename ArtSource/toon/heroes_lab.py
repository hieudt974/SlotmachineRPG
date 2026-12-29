"""Takes for a lighter Heroes page, next to real screenshots of the game.
python heroes_lab.py OUTDIR      A: same layout, one plate for the whole team, no frames.  B: the team stands on a stage as on the hero detail page, the reserves on a flat sheet below"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import rig, heroes
from homenav_lab import SH, W, SKIN as PLATE, rr, icon, txt, fat, nav_b, CREAMY, DIM
from herodetail_lab import left, right, tw, NAVY, PANEL, DEEP, YEL
BAR = 176
TINT = dict(knight="#4a9af5", mage="#4a9af5", bow="#5cbf4a", heal="#ffbe3d", tink="#f0884a", axe="#ee5a48", blade="#9a66e8", hook="#36b0b8", necro="#40b880", luck="#d65aa8")
TEAM = [("knight", "Rowan", 14, 1), ("axe", "Brunn", 13, 1), ("blade", "Nyx", 14, 1), ("bow", "Fern", 12, 1), ("mage", "Pip", 13, 1)]       # the last: can rank up
REST = [("hook", "Bo", 15, 1), ("necro", "Morrow", 9, 1), ("tink", "Otto", 8, 1), ("heal", "Mira", 10, 1), ("luck", "Jinx", 0, 0)]
def img(f, x, y, w, h): return f'<image href="{(ART / f).as_uri()}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>'
NUDGE = dict(axe=-10, blade=12, mage=-14, knight=4)      # wide weapons and capes keep clear of the neighbours and the edge
def hero(key, x, feet, k): u = heroes.H[f"hero_{key}_f1"] if f"hero_{key}_f1" in heroes.H else heroes.H[f"{key}_f1"]; x += NUDGE.get(key, 0); return F(E(x, feet, 74 * k, 15 * k), INK, .32) + g(rig.draw({**u, "noshadow": 1}, rig.idle(u)[0]), x, feet, k)
def top():
    m = 59; pill = lambda x, w: rr(x, 28, w, 62, 20, INK) + rr(x + 6, 34, w - 12, 50, 15, NAVY)
    s = pill(62, 238) + pill(384, 212) + pill(680, 212) + F(E(1018, m, 40), INK) + F(E(1018, m, 34), NAVY)
    for n, x, z in (("energy", 62, 104), ("gold", 384, 92), ("diamond", 680, 94), ("gear", 1018, 62)): s += icon(n, x, m, z)
    return s + right(282, m, "30/30", 38) + right(578, m, "48.2K", 38) + right(874, m, "3270", 38)
def nav(H): return g(nav_b(dict(on=1, dots=(0, 2, 3))), 0, H - 1920)
def rank(x, y, n, up, size=34):       # "Rank 14", with the arrow right behind it when there is something to do
    t = f"Rank {n}"; w = tw(t, size); a = 40 if up else 0; x0 = x - (w + a) / 2
    return left(x0, y, t, size, YEL) + (icon("arrow_up", x0 + w + 26, y - 1, 36) if up else "")
def power(x, y): return rr(x + 30, y - 32, 190, 64, 32, DEEP) + icon("swords", x + 36, y, 84) + left(x + 88, y, "755", 46, YEL)
def change(x, y, w=230, h=88): return fat("frame", x, y - h / 2, w, h, 32, 12, False) + txt(x + w / 2, y - 6, "Change", 42, "#fff")
def filters(x, y, chip):              # icons only; the open one lies on a flat pill
    s = rr(x, y - 36, 110, 72, 36, chip) + txt(x + 55, y, "All", 42, "#fff")
    for i, n in enumerate(("role_tanker", "role_attacker", "role_support")): s += icon(n, x + 172 + i * 104, y, 62, .8)
    return s
def cards(x0, y, w, h, gap, row):     # the picture is the card: one outline, name and rank below it on the ground
    s = ""
    for i, (k, n, r, up) in enumerate(REST):
        x, q = x0 + i % 4 * (w + gap), y + i // 4 * row; m = x + w / 2; lock = not r; ph = w * 228 / 219
        body = F(R(x, q, w, h, 30), "#4a5499" if lock else TINT[k])
        if not lock: body += img("Portraits/light.png", x, q + h - ph, w, ph)
        body += (f'<g filter="url(#sil)">' if lock else "<g>") + img(f"Portraits/hero_{k}.png", x, q + h - ph, w, ph) + "</g>"
        s += clip(R(x, q, w, h, 30), body) + L(R(x, q, w, h, 30), INK, 7)
        if lock: s += icon("lock", m, q + h / 2, 84) + txt(m, q + h + 36, n, 42, DIM) + txt(m, q + h + 80, "Clear Camp 5", 28, DIM)
        else: s += txt(m, q + h + 36, n, 42, "#fff") + rank(m, q + h + 80, r, up)
    return s
SIL = '<filter id="sil" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 .1  0 0 0 0 .115  0 0 0 0 .27  0 0 0 1 0"/></filter>'
def team(xs, feet, k, size=38): return "".join(hero(key, x, feet, k) + txt(x, feet + 58, n, size, "#fff") + rank(x, feet + 102, r, up, 32) for x, (key, n, r, up) in zip(xs, TEAM))
def take_a(H):
    tall = H > 2100; th = 450 if tall else 414; y = 146; gy = y + th + 30
    s = SIL + img("Bg/bg_home.png", 0, (H - 2400) / 2, W, 2400) + rr(24, y, 1032, th, 44, PANEL)
    s += power(48, y + 66) + change(802, y + 66) + team([142 + i * 199 for i in range(5)], y + th - 132, .8 if tall else .76)
    s += filters(36, gy + 40, PANEL) + right(1040, gy + 40, "4/5", 40, CREAMY)
    return s + cards(36, gy + 100, 234, 234 if tall else 226, 24, 360 if tall else 348) + top() + nav(H)
def take_b(H):
    tall = H > 2100; y1 = 730 if tall else 650; feet = y1 - 156; c = "#7a5cf0"; night = "#141831"
    s = SIL + f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(c, night, .62)}"/><stop offset="1" stop-color="{mix(c, night, .3)}"/></linearGradient><radialGradient id="halo"><stop offset="0" stop-color="{lite(c, .35)}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    s += F(R(0, 0, W, y1, 0), "url(#sky)") + F(E(540, feet - 110, 640, 330), "url(#halo)") + F(f"M0,{feet - 36} Q540,{feet - 84} 1080,{feet - 36} V{y1} H0Z", mix(c, night, .5), .8)
    s += power(30, 188) + change(816, 188) + team([126 + i * 207 for i in range(5)], feet, .86 if tall else .8, 40)
    s += rr(0, y1, W, H - y1, 0, INK) + rr(0, y1 + 7, W, H - y1, 0, PANEL) + filters(36, y1 + 66, "#5866b8") + right(1040, y1 + 66, "4/5", 40, CREAMY)
    return s + cards(36, y1 + 126, 234, 234 if tall else 226, 24, 360 if tall else 348) + top() + nav(H)

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); D = SH / "shots_spotlight"
    jobs = {(k, h): f(h) for k, f in (("A", take_a), ("B", take_b)) for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"heroes_{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    for h, f in ((1920, "006_heroes.png"), (2400, "094_phone2400_list.png")):
        cols = [("Đang có", "Mỗi thẻ 3 lớp khung, 2 bảng lớn", Image.open(D / f).convert("RGB")), ("A: giữ bố cục, bỏ khung", "Cả đội chung một tấm nền", im["A", h]), ("B: đội đứng trên sân khấu", "Cùng kiểu với màn chi tiết hero", im["B", h])]
        w = 660; hh = round(w * h / W); o = Image.new("RGB", (3 * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(40)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / f"compare_{h}.png")
