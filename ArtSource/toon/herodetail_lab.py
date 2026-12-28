"""Takes for a clearer hero detail screen (rank up, star up, skills), next to real screenshots of the game.
python herodetail_lab.py OUTDIR      A: hero on top, three tabs below, one job and one button per tab.  B: everything on one page, skills as icons"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import rig, heroes
import icons as Q
from homenav_lab import SH, W, SKIN as PLATE, rr, icon, txt, fat, CREAMY, DIM
PLATE.update(green=("#5ccb3f", "#a5f08a", "#33862a"), grey=("#8089ab", "#b4bbd6", "#565e80"))
NAVY, PANEL, DEEP, GAIN, LACK, YEL = "#262b58", "#3a4387", "#232750", "#7be06a", "#ff8f9c", "#ffd84a"
BAR = 176; FT = str(HERE / "font/ToonFont-Black.ttf")
def tw(s, size): return ImageFont.truetype(FT, 100).getlength(s) * size / 100
def left(x, y, s, size, col=CREAMY, k=.19): return T(x, y + size * .35, s, size, col, sw=size * k, anchor="start")
def right(x, y, s, size, col=CREAMY, k=.19): return T(x, y + size * .35, s, size, col, sw=size * k, anchor="end")
def pic(f, x, y, w): return f'<image href="{(ART / f).as_uri()}" x="{x - w / 2:.1f}" y="{y - w / 2:.1f}" width="{w}" height="{w}"/>'
def wrap(s, size, w):
    o = [""]
    for q in s.split():
        if tw((o[-1] + " " + q).strip(), size) > w: o.append(q)
        else: o[-1] = (o[-1] + " " + q).strip()
    return o

NYX = dict(key="blade", name="Nyx", role="Attacker", icon="role_attacker", tint="#9a66e8", form=2, star=4, team=True, power=867, rank=14, cap=50, stats=((751, 47, 54), (2890, 179, 206), (166, 10, 12)),
           cost=(("gold", "48.2K", "4000", 1), ("token_upgrade", "86", "7", 1)), shards=(9, 8), trait=("Backstab", "TRAIT", "+35% damage to enemies that are busy with somebody else."),
           skills=(("shadowstep", "deadly_precision"), ("fan_of_knives", "venom"), ("execute", "phantom_legion")), pick=("shadowstep", "Shadowstep", "ACTIVE  5s", "Appears behind the weakest enemy for 240% ATK, then cannot be targeted for 1.2s."))
MORROW = dict(key="necro", name="Morrow", role="Support", icon="role_support", tint="#40b880", form=1, star=0, team=False, power=427, rank=9, cap=40, stats=((299, 27, 30), (1353, 121, 135), (71, 7, 7)),
              cost=(("gold", "44.2K", "200", 1), ("token_upgrade", "79", "3", 1), ("token_break", "4", "10", 0)), shards=(3, 3), trait=("Gravecall", "TRAIT", "Starts with a skeleton. Every 3rd monster that dies rises as another one (up to 3)."),
              skills=(("raise_dead", "soul_curse"), ("corpse_blast", "grave_guard"), ("bone_colossus", "endless_army")), pick=("soul_curse", "Soul Curse", "ATTACK", "His bolts curse: the target takes 25% more damage for 4s, and always rises as a skeleton when it dies."))

# ---- the stage: the hero alone in the middle, no plates ----
def hero_svg(h, form): u = heroes.H[f"{h['key']}_f{form}"]; return rig.draw({**u, "noshadow": 1}, rig.idle(u)[0])
def stage(h, y1, form=None, tall=470):
    c = h["tint"]; i = c[1:]; feet = y1 - 216; night = "#141831"
    s = f'<linearGradient id="b{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(c, night, .66)}"/><stop offset="1" stop-color="{mix(c, night, .34)}"/></linearGradient><radialGradient id="h{i}"><stop offset="0" stop-color="{lite(c, .3)}" stop-opacity=".75"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    s += f'<rect width="{W}" height="{y1}" fill="url(#b{i})"/><ellipse cx="540" cy="{feet - 200}" rx="560" ry="470" fill="url(#h{i})"/>'
    s += F(P((400, 0), (680, 0), (860, feet), (220, feet)), "#fff6d8", .07) + F(f"M0,{feet - 40} Q540,{feet - 96} 1080,{feet - 40} V{y1} H0Z", mix(c, night, .58), .75) + F(E(540, feet + 6, 400, 62), lite(c, .2), .22)
    s += F(E(540, feet + 22, 262, 54), INK) + F(E(540, feet + 18, 254, 48), "#5a66a8") + F(E(540, feet + 4, 262, 54), INK) + F(E(540, feet + 2, 254, 48), "#a9b5dc") + F(E(540, feet + 3, 228, 40), c) + F(E(540, feet + 3, 132, 20), INK, .4)
    return s + g(hero_svg(h, form or h["form"]), 540, feet + 4, tall / 205)
def chevron(x, y, d): return g(L("M14,-34 L-18,0 L14,34", INK, 40) + L("M14,-34 L-18,0 L14,34", "#ffffff", 20), x, y, 1, 0, d > 0)
def head(h, y1):
    s = left(48, 92, h["name"], 92, "#ffffff", .17) + icon(h["icon"], 78, 176, 66) + left(120, 176, h["role"], 42)
    for i in range(5): s += star_(74 + i * 58, 248, 60, i < h["star"])
    if h["team"]: s += icon("check", 1006 - tw("In team", 38) - 28, 84, 58) + right(1032, 84, "In team", 38)
    m = tw(str(h["power"]), 52)       # the pill of the home screen, its icon hangs over the left end
    s += rr(540 - 130, y1 - 132, 270, 72, 36, INK) + rr(540 - 124, y1 - 126, 258, 60, 30, DEEP) + icon("swords", 428, y1 - 98, 96) + txt(572, y1 - 96, str(h["power"]), 52, YEL)
    return s + chevron(66, y1 - 400, -1) + chevron(W - 66, y1 - 400, 1)
def star_(x, y, z, on, op=.55): return icon("star_silver", x, y, z) if on else g(S(star(5, 42, 20), "#39406f", INK, 9, (0, 0)), x, y + 2, z / 100, op=op + .35)
def bar(h, H):
    y = H - BAR; s = rr(0, y, W, BAR, 0, INK) + rr(0, y + 7, W, BAR, 0, NAVY) + fat("yellow", 32, y + 36, 136, 112, 36, 14, False) + g(S(Q.arrow_d(), "#ffffff", INK, 12, (-5, -6), "#c9d6f2"), 100, y + 84, .68, 90)
    return s if h["team"] else s + fat("frame", W - 32 - 300, y + 36, 300, 112, 36, 14, False) + txt(W - 182, y + 84, "Deploy", 48, "#fff")

# ---- the pieces of the lower half ----
def strip(x, y, w, h): return rr(x, y, w, h, 30, DEEP)
def stats(h, x, y, w, hh, gain, z=1.0):
    s = ""; n = w / 3
    for i, (ic, nm) in enumerate((("role_attacker", "ATK"), ("heart", "HP"), ("role_tanker", "ARMOR"))):
        v = h["stats"][i]; q = x + i * n; m = y + hh / 2
        s += icon(ic, q + 70 * z, m - 16 * z, 80 * z) + txt(q + 70 * z, m + 46 * z, nm, 25 * z, DIM) + left(q + 146 * z, m - 26 * z, str(v[0]), 54 * z, "#ffffff") + left(q + 146 * z, m + 32 * z, f"+{v[gain]}", 40 * z, GAIN)
        if i: s += rr(q, y + 26, 4, hh - 52, 2, "#3d4688")
    return s
def costs(h, y, z=1.0, cx=540):
    ws = [z * (92 + tw(f"{a}/{b}", 42)) for _, a, b, _ in h["cost"]]; gap = 34 * z; x = cx - (sum(ws) + gap * (len(ws) - 1)) / 2; s = ""
    for (ic, a, b, ok), w in zip(h["cost"], ws):
        s += rr(x + 14 * z, y - 31 * z, w - 14 * z, 62 * z, 31 * z, DEEP) + icon(ic, x + 32 * z, y, 74 * z) + left(x + 74 * z, y, a, 42 * z, "#ffffff" if ok else LACK) + left(x + 74 * z + tw(a, 42 * z), y, "/" + b, 42 * z, DIM if ok else LACK); x += w + gap
    return s
def shardbar(h, x, y, w, z=1.0):
    a, b = h["shards"]; hh = 60 * z; f = min(1, a / b)
    return rr(x, y - hh / 2, w, hh, hh / 2, INK) + rr(x + 7, y - hh / 2 + 7, (w - 14) * f, hh - 14, hh / 2 - 7, "#5ccb3f" if f == 1 else "#4a9af5") + rr(x + 30, y - hh / 2 + 12, (w - 60) * f, 8, 4, "#ffffff", .35) + txt(x + w / 2 + 14, y, f"{a}/{b}", 42 * z, "#ffffff") + pic(f"Icons/shard_{h['key']}.png", x + 4, y, 112 * z)
def button(t, skin, x, y, w, h, size): return fat(skin, x, y, w, h, 46, 20, False) + txt(x + w / 2, y + h / 2 - 7, t, size, "#fff")
def rankbar(h, x, y, w, size=54):
    t = f"Rank {h['rank']}"; q = x + tw(t, size) + 34; bw = x + w - q; a, b = h["rank"], h["cap"]
    return left(x, y, t, size, YEL) + rr(q, y - 24, bw, 48, 24, INK) + rr(q + 7, y - 17, (bw - 14) * a / b, 34, 17, "#ffb52e") + rr(q + 22, y - 12, (bw - 14) * a / b - 32, 7, 3, "#fff", .4) + right(q + bw - 26, y, f"Max {b}", 34, "#fff")
def evolve(h, y, sel, form):      # the way through a battle: a face for every look, under it what the hero gets there
    s = ""; xs = (100, 328, 621, 915); s += rr(100, y + 58, 815, 12, 6, DEEP)
    for i, x in enumerate(xs):
        on = i + 1 == form
        s += rr(x - 62, y, 124, 124, 34, INK) + rr(x - 55, y + 7, 110, 110, 28, YEL if on else "#6f7ee8") + clip(R(x - 48, y + 14, 96, 96, 22), F(R(x - 48, y + 14, 96, 96, 0), dark(h["tint"], .72)) + pic(f"Units/hero_{h['key']}_f{i + 1}_face.png", x, y + 66, 104)) + txt(x, y + 134, "Lv " + ("1", "5", "10", "15")[i], 34, YEL if on else "#ffffff")
        ids = ("trait",) if not i else h["skills"][i - 1]
        for n, k in enumerate(ids):
            q = x + (0 if len(ids) == 1 else (-65, 65)[n]); v = y + 232; p = k == sel
            s += rr(q - 60, v - 60, 120, 120, 32, INK) + rr(q - 54, v - 54, 108, 108, 27, YEL if p else "#5460ad")
            s += (rr(q - 47, v - 47, 94, 94, 21, "#7a4bd8") + icon(h["icon"], q, v, 82)) if k == "trait" else clip(R(q - 47, v - 47, 94, 94, 21), pic(f"Skills/{k}.png", q, v, 104))
    return s
def about(h, x, y, w, hh, k, size=35):
    n, kind, d = (h["trait"] if k == "trait" else h["pick"][1:]); s = strip(x, y, w, hh) + left(x + 34, y + 44, n, 44, YEL) + right(x + w - 34, y + 44, kind, 30, "#6fd8ff" if "ACT" in kind else GAIN)
    for i, l in enumerate(wrap(d, size, w - 68)): s += left(x + 34, y + 98 + i * size * 1.26, l, size)
    return s

def spread(y0, y1, hs):      # equal gaps between the blocks
    gap = (y1 - y0 - sum(hs)) / (len(hs) + 1); y = y0 + gap
    for q in hs: yield y; y += q + gap
def tabs(y, on, up):
    s = rr(0, y, W, 118, 0, INK) + rr(0, y + 7, W, 118, 0, NAVY); n = W / 3; top = ""
    for i, (ic, t) in enumerate((("token_upgrade", "Rank Up"), ("star_gold", "Star Up"), ("energy", "Skills"))):
        x = i * n; size = 46 if i == on else 40; w = 74 + tw(t, size); q = x + n / 2 - w / 2; o = icon(ic, q + 30, y + (48 if i == on else 62), 76 if i == on else 62) + left(q + 76, y + (50 if i == on else 62), t, size, "#ffffff" if i == on else DIM)
        if i == on: top = fat("purple", x + 6, y - 22, n - 12, 136, 38, 16) + o
        else: s += o
        if i in up: top += icon("arrow_up", x + n - 40, y + (-14 if i == on else 14), 66)
    return s + top
def take_a(h, H, tab=0, form=None):
    ph = 780 if H < 2100 else 880; ty = H - BAR - ph; p0, p1 = ty + 118, H - BAR; ok = all(c[3] for c in h["cost"]); st = h["shards"][0] >= h["shards"][1]
    s = stage(h, ty, form, 450 if H < 2100 else 610) + head(h, ty) + rr(0, p0, W, p1 - p0, 0, PANEL)
    if tab < 2:
        a, b, c, d = spread(p0, p1, (60 if not tab else 96, 156, 72, 150))
        if not tab: s += rankbar(h, 60, a + 30, 960) + costs(h, c + 36) + button("RANK UP", "green" if ok else "grey", 310, d, 460, 150, 64)
        else:
            for i in range(5):
                x = 540 + (i - 2) * 112; nx = i == h["star"]
                s += (glow(x, a + 48, 66, "#fff3a8", .3) if nx else "") + star_(x, a + 48, 116, i < h["star"]) + (icon("plus", x, a + 52, 50) if nx else "")
            s += shardbar(h, 270, c + 36, 560) + button("STAR UP", "yellow" if st else "grey", 310, d, 460, 150, 64)
        s += strip(40, b, 1000, 156) + stats(h, 40, b, 1000, 156, 1 + tab)
    else:
        a, b, c = spread(p0, p1, (292, 34, 200)); k = h["pick"][0]
        s += evolve(h, a, k, form or h["form"]) + txt(540, b + 17, "In battle you pick 1 of 2 at every new level", 32, DIM) + about(h, 40, c, 1000, 200, k)
    return s + tabs(ty, tab, [i for i, q in enumerate((ok, st)) if q]) + bar(h, H)
def take_b(h, H):
    ph = 950 if H < 2100 else 1040; ty = H - BAR - ph; ok = all(c[3] for c in h["cost"]); st = h["shards"][0] >= h["shards"][1]
    s = stage(h, ty, None, 350 if H < 2100 else 580) + head(h, ty) + rr(0, ty, W, ph, 0, INK) + rr(0, ty + 7, W, ph, 0, PANEL); a, b, c, d, e = spread(ty, H - BAR, (130, 292, 196, 60, 138))
    s += strip(30, a, 1020, 130) + txt(132, a + 42, "Rank", 34, DIM) + txt(132, a + 86, f"{h['rank']}/{h['cap']}", 46, YEL) + rr(236, a + 24, 4, 82, 2, "#3d4688") + stats(h, 240, a, 810, 130, 1, .84)
    k = h["pick"][0]; s += evolve(h, b, k, h["form"]) + about(h, 30, c, 1020, 196, k, 33)
    m = dict(h, cost=[(i, "" if i == "gold" else p, q, o) for i, p, q, o in h["cost"]]); s += costs_b(m, d + 30) + shardbar(h, 610, d + 30, 420, .92)
    return s + button("RANK UP", "green" if ok else "grey", 40, e, 480, 138, 58) + button("STAR UP", "yellow" if st else "grey", 560, e, 480, 138, 58) + bar(h, H)
def costs_b(h, y, z=.84, cx=280):
    T_ = lambda a, b: f"{a}/{b}" if a else b
    ws = [z * (84 + tw(T_(a, b), 42)) for _, a, b, _ in h["cost"]]; gap = 16; x = cx - (sum(ws) + gap * (len(ws) - 1)) / 2; s = ""
    for (ic, a, b, ok), w in zip(h["cost"], ws): s += icon(ic, x + 32 * z, y, 70 * z) + left(x + 72 * z, y, T_(a, b), 42 * z, "#ffffff" if ok else LACK); x += w + gap
    return s

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); D = SH / "shots_homenav_heroes"
    jobs = dict(A1_rank_1920=(take_a(NYX, 1920), 1920), A2_star_1920=(take_a(NYX, 1920, 1), 1920), A3_skills_1920=(take_a(NYX, 1920, 2), 1920), A_lack_1920=(take_a(MORROW, 1920), 1920), B_1920=(take_b(NYX, 1920), 1920),
                A1_rank_2400=(take_a(MORROW, 2400), 2400), A3_skills_2400=(take_a(MORROW, 2400, 2), 2400), B_2400=(take_b(MORROW, 2400), 2400))
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for s, h in jobs.values()], page=2400, workers=4))}
    for k, q in im.items(): q.save(OUT / f"{k}.png")
    now, now2 = Image.open(D / "011_detail.png").convert("RGB"), Image.open(D / "078_phone2400_detail.png").convert("RGB"); vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    def sheet(name, cols, w=660):
        hh = round(w * cols[0][2].height / W); o = Image.new("RGB", (len(cols) * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(40)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / name)
    sheet("compare_1920.png", [("Đang có", "", now), ("A: chia 3 tab", "Mỗi tab một việc, một nút", im["A1_rank_1920"]), ("B: gom một trang", "Không tab, skill thu thành icon", im["B_1920"])])
    sheet("A_tabs_1920.png", [("A – tab Rank Up", "Chỉ số tăng bao nhiêu, tốn gì", im["A1_rank_1920"]), ("A – tab Star Up", "Sao kế tiếp, mảnh đang có", im["A2_star_1920"]), ("A – tab Skills", "Bấm icon để đọc mô tả", im["A3_skills_1920"]), ("A – khi thiếu đồ", "Món thiếu màu đỏ, nút xám", im["A_lack_1920"])])
    sheet("compare_2400.png", [("Đang có", "Máy dài", now2), ("A: chia 3 tab", "", im["A1_rank_2400"]), ("A – tab Skills", "", im["A3_skills_2400"]), ("B: gom một trang", "", im["B_2400"])])
