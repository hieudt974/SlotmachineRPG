"""Takes for the level bar of the hero info popup in a battle: 1 to 20, the big stops are the evolutions (5, 10, 15) and the cap (20).
python levelbar_lab.py OUTDIR [SCREENSHOT]      the screenshot: a battle, 1080 x 1920, goes dimmed behind the popup"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FT = str(HERE / "font/ToonFont-Black.ttf"); W = 940
NAVY, NAVY2, WELL, LINE = "#4a55a4", "#6a77cc", "#2b3166", "#1a1c3c"
YEL, GRN, CRM, LIGHT, CYAN = "#ffe14a", "#6fdc4a", "#fff4dc", "#d3dcf5", "#7fd0f0"
XP = [1, 2, 4, 6, 8, 10, 12, 14, 16, 19, 22, 25, 28, 32, 36, 40, 44, 48, 52, 56]                 # levels.csv
STOPS = (5, 10, 15); FORMS = ["Woodcutter", "Raider", "Bear Chief", "Storm Jarl"]; MULT = (1, 1.15, 1.3, 1.6)   # level_rules.csv
SK = [("whirlwind", "bloodlust"), ("earthsplitter", "twin_axes"), ("jarl_rage", "meteor_axe")]
INFO = dict(whirlwind=("Whirlwind", "ACTIVE", "Spins three times, each spin dealing 70% ATK to all enemies around."), twin_axes=("Twin Axes", "ATTACK", "Every attack strikes twice, the second hit deals 65% damage."))
PICK = (0, 1, 1)                                                  # what the shown Brunn has taken

def rr(x, y, w, h, r, c, op=None): return F(R(x, y, w, h, r), c, op)
def panel(x, y, w, h, c, edge, r=10, lip=None):                    # build_ui.panel, 3 canvas units a pixel
    w, h = w / 3, h / 3
    return g(rr(0, 0, w, h, r, LINE) + rr(2.4, 2.4, w - 4.8, h - 4.8, r - 2, edge) + rr(4.4, 4.4, w - 8.8, h - 8.8, r - 3.6, c) + (rr(4.4, h - 8.4, w - 8.8, 4, 1.6, lip) if lip else ""), x, y, 3)
def img(path, x, y, w, h, view=None, css=""):
    u = (ART / path).as_uri(); st = f' style="{css}"' if css else ""
    if view: return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {view} {view}"><image href="{u}"{st}/></svg>'
    return f'<image href="{u}" x="{x}" y="{y}" width="{w}" height="{h}"{st}/>'
def txt(x, y, s, scale, col="#fff", anchor="middle"): z = {2: 24, 2.5: 29, 3: 35.5, 4: 47.5, 5: 59}[scale]; return T(x, y + z * .36, s, z, col, anchor=anchor, sw=z * .2)
def wrap(s, scale, w):
    f = ImageFont.truetype(FT, {2: 24, 3: 35}[scale]); out = [""]
    for q in s.split():
        if f.getlength(out[-1] + " " + q) > w: out.append(q)
        else: out[-1] = (out[-1] + " " + q).strip()
    return out
def level(xp): return sum(xp >= v for v in XP)
def state(xp):
    l = level(xp); have, need = (xp - XP[l - 1], XP[l] - XP[l - 1]) if l < 20 else (0, 0)
    return l, have, need, (l + (have / need if need else 0)) / 20

# ------------------------------------------------------------------ parts of a bar
X0, X1 = 14, 862                                                  # 0 and level 20
def at(lv): return X0 + (X1 - X0) * lv / 20
def track(y, h, p, col=("#5bc93f", "#a5f07a", "#3a9a30")):
    x1 = X0 + (X1 - X0) * p; r = h / 2; s = rr(X0 - 8, y - r - 8, X1 - X0 + 16, h + 16, r + 8, INK) + rr(X0, y - r, X1 - X0, h, r, "#2b3166")
    fill = rr(X0, y - r, x1 - X0, h, 0, col[0]) + rr(X0, y + r - h * .26, x1 - X0, h * .26, 0, col[2]) + rr(X0 + 8, y - r + h * .16, max(0, x1 - X0 - 14), h * .18, 4, col[1]) + (rr(x1 - 6, y - r, 6, h, 0, "#efffdc") if p < 1 else "")
    ticks = "".join(rr(at(i) - 2, y - r, 4, h, 0, INK, .42) for i in range(1, 20) if i % 5)
    return s + clip(R(X0, y - r, X1 - X0, h, r), fill + ticks)
def tag(xp, y):                                                   # XP to the next level, over the tip of the bar
    l, have, need, p = state(xp); tip = X0 + (X1 - X0) * p
    s = "MAX LEVEL" if l == 20 else f"{have}/{need} XP"; w = ImageFont.truetype(FT, 29).getlength(s) + 44; x = min(max(tip - w / 2, 0), W - w); t = min(max(tip, x + 26), x + w - 26)
    c = "#ffb52e" if l == 20 else "#fff4dc"
    return F(P((t - 19, y + 40), (t + 19, y + 40), (t, y + 68)), INK) + rr(x, y, w, 50, 16, INK) + rr(x + 6, y + 6, w - 12, 38, 11, c) + F(P((t - 10, y + 40), (t + 10, y + 40), (t, y + 56)), c) + f'<text x="{x + w / 2:.1f}" y="{y + 35.5}" text-anchor="middle" font-family="ToonFont" font-weight="900" font-size="29" fill="#3a2a3c">{s}</text>'
def crown(x, y, s, on): return g(S(P((-40, 26), (-46, -22), (-20, 0), (0, -36), (20, 0), (46, -22), (40, 26)), GOLD if on else "#7c86ab", GOLD_D if on else INK, 9, (-4, -6)), x, y, s)
def disc(x, y, r, st):                                            # done, next, later
    ring, back = dict(done=("#ffc23d", "#7a4fd0"), next=("#ffffff", "#3f9bf5"), later=("#7c86ab", "#39418a"))[st]
    return F(E(x, y + 3, r + 7), INK) + F(E(x, y, r + 1), ring) + F(E(x, y, r - 6), back)
def st_of(i, l): return "done" if l >= STOPS[i] else "next" if i == 0 or l >= STOPS[i - 1] else "later"
def face(i, x, y, r, st):
    z = r * 2.12; k = f"f{i}{x:.0f}{st}"; keep = f'<clipPath id="{k}"><path d="{R(x - r * 1.5, y - r * 2, r * 3, r * 2, 0)}"/><path d="{E(x, y, r - 6)}"/></clipPath>'     # free above, inside the ring below
    css = {"done": "", "next": "", "later": "filter:grayscale(.75) brightness(.42)"}[st]
    return disc(x, y, r, st) + keep + f'<g clip-path="url(#{k})">' + img(f"Units/hero_axe_f{i + 2}_face.png", x - z / 2, y - z * .6, z, z, css=css) + "</g>"
def tick(x, y, s=1): return F(E(x, y, 19 * s), INK) + F(E(x, y, 14 * s), "#5bc93f") + g(L("M-7,0 L-2,6 L8,-6", "#fff", 5), x, y, s)
def last(x, y, r, l): on = l >= 20; return disc(x, y, r, "done" if on else "later") + crown(x, y + 2, r / 72, on)
def skill(n, x, y, z, op=1): return f'<g opacity="{op}">' + img(f"Skills/{n}.png", x - z / 2, y - z / 2, z, z) + "</g>"

# ------------------------------------------------------------------ the takes: xp -> svg, each says its height
def a(xp):      # the faces of the forms sit on the bar
    l, *_, p = state(xp); y = 124; s = track(y, 34, p)
    for i in range(3): s += face(i, at(STOPS[i]), y, 46, st_of(i, l)) + txt(at(STOPS[i]), y + 74, f"Lv {STOPS[i]}", 2.5, {"done": YEL, "next": "#fff", "later": "#a3aed4"}[st_of(i, l)])
    return s + last(at(20), y, 46, l) + txt(at(20), y + 74, "Lv 20", 2.5, YEL if l == 20 else "#a3aed4") + tag(xp, 0)
def b(xp):      # and under each stop the skills: the one taken, or the two to choose from
    l, *_, p = state(xp); s = a(xp); y = 274
    for i in range(3):
        x, st = at(STOPS[i]), st_of(i, l); n = SK[i]
        if st == "done": s += skill(n[PICK[i]], x, y, 84) + tick(x + 38, y - 34)
        else:
            on = st == "next"; s += (rr(x - 100, y - 52, 200, 104, 26, INK) + rr(x - 94, y - 46, 188, 92, 20, "#fff") + rr(x - 89, y - 41, 178, 82, 16, "#3f9bf5") if on else "") + skill(n[0], x - 44, y, 76, 1 if on else .42) + skill(n[1], x + 44, y, 76, 1 if on else .42)
    return s
def c(xp):      # only numbers
    l, *_, p = state(xp); y = 112; s = track(y, 46, p)
    for i in range(3):
        x, st = at(STOPS[i]), st_of(i, l); co = dict(done=("#ffb52e", "#ffe08a"), next=("#3f9bf5", "#8fd0ff"), later=("#5b6480", "#8a94b8"))[st]
        s += g(rr(-34, -34, 68, 68, 16, INK) + rr(-27, -27, 54, 54, 11, co[1]) + rr(-22, -22, 44, 44, 8, co[0]), x, y, 1, 45) + txt(x, y, str(STOPS[i]), 3, "#fff")
    on = l == 20; s += g(rr(-34, -34, 68, 68, 16, INK) + rr(-27, -27, 54, 54, 11, "#ffe08a" if on else "#8a94b8") + rr(-22, -22, 44, 44, 8, "#ffb52e" if on else "#5b6480"), at(20), y, 1.12, 45)
    return s + txt(at(20), y, "20", 3, "#fff") + ("" if on else crown(at(20), y - 56, .62, on)) + tag(xp, 0)
TAKES = [("A", "Mặt các dạng tiến hóa nằm ngay trên thanh", a, 220), ("B", "Như A, thêm skill của từng mốc (đề xuất)", b, 332), ("C", "Gọn nhất: chỉ số cấp, không có hình", c, 176)]

# ------------------------------------------------------------------ the popup, RunUnitUI.ShowUnit
def popup(xp, bar, bh):
    l = level(xp); form = 1 + sum(l >= q for q in STOPS); m = 1.1 ** (l - 1) * MULT[form - 1]; got = [SK[i][PICK[i]] for i in range(form - 1)]
    H = 90 + 372 + len(got) * 262 + 14 + bh + 46; s = panel(0, 0, 1000, H, NAVY, NAVY2) + panel(140, -40, 720, 110, "#7a4fd0", "#9a72ea", lip="#6640b4") + txt(500, 14, "Brunn the Axe", 5, CRM)
    s += g(rr(0, 0, 100 / 3, 100 / 3, 10, INK) + rr(2.6, 2.6, 28.1, 28.1, 7.6, dark("#f0504a", .66)) + rr(2.6, 2.6, 28.1, 23.7, 7.6, "#f0504a") + rr(5.4, 4.8, 22.5, 3, 1.5, lite("#f0504a", .6)), 920, -20, 3) + L("M956,14 L984,42 M984,14 L956,42", INK, 22) + L("M956,14 L984,42 M984,14 L956,42", "#fff", 11)
    q = panel(0, 10, 340, 340, WELL, "#1f2347", 9, "#363d7c"); z = {1: 264, 2: 336, 3: 312, 4: 408}[form]; q += img(f"Units/hero_axe_f{form}_icon.png", 10, 16, 320, 320, z)
    q += txt(364, 44, f"Lv {l}  {FORMS[form - 1]}", 4, YEL, "start")
    for i, t in enumerate(wrap("Crowd Fighter: +8% ATK for every enemy close to him, up to +40%.", 2, 560)): q += txt(364, 92 + i * 31, f'<tspan fill="{CYAN}">Crowd Fighter:</tspan>' + t[14:] if i == 0 else t, 2, LIGHT, "start")
    for i, (n, v) in enumerate((("ATK", f"{round(112 * m)}"), ("HP", f"{round(470 * m)}"), ("Range", "Melee"))): q += txt(364, 197 + i * 58, n, 3, CRM, "start") + txt(544, 197 + i * 58, v, 4, "#fff", "start")
    y = 372
    for n in got:
        t, k, d = INFO[n]; q += panel(0, y, 940, 250, WELL, "#1f2347", 9, "#363d7c") + img(f"Skills/{n}.png", 26, y + 32, 160, 160) + txt(210, y + 48, t, 4, YEL, "start") + txt(210, y + 94, k, 2, "#6fe0ff" if k == "ACTIVE" else "#ff9b3d", "start")
        for i, u in enumerate(wrap(d, 3, 690)): q += txt(210, y + 136 + i * 44, u, 3, "#fff", "start")
        y += 262
    return s + g(q + g(bar(xp), 14, y + 14), 30, 90), H

SHOWN = [("Lv 1, vừa triệu hồi", 1), ("Lv 7, đã tiến hóa 1 lần", 13), ("Lv 12, đã tiến hóa 2 lần", 26), ("Lv 20, tối đa", 56)]
def main():
    q, pops = [], []
    for _, _, f, h in TAKES:
        s, H = popup(1, f, h); q.append((g(s, 20, 60), 1060, H + 80))
    s, H = popup(26, b, 332); q.append((g(s, 20, 60), 1060, H + 80))
    for _, _, f, h in TAKES:
        for _, xp in SHOWN: q.append((rr(0, 0, 1000, h + 40, 26, NAVY) + g(f(xp), 34, 20), 1000, h + 40))
    ims = render(q); vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); back = "#20233f"
    CW, top = 1120, 150; ph = max(i.height for i in ims[:3]); o = Image.new("RGB", (CW * 3 + 40, top + ph + 50 + 4 * 480), back); d = ImageDraw.Draw(o); low = 0
    for n, (k, note, f, h) in enumerate(TAKES):
        x = 40 + CW * n; d.text((x + 20, 36), k, "#ffd76e", vn(76)); d.text((x + 100, 62), note, "#ffffff", vn(40)); o.paste(ims[n], (x, top), ims[n]); y = top + ph + 40
        for j, (t, _) in enumerate(SHOWN): im = ims[4 + n * 4 + j]; d.text((x + 34, y), t, "#aeb8e6", vn(32)); o.paste(im, (x + 30, y + 50), im); y += 50 + im.height + 34
        low = max(low, y)
    o.crop((0, 0, o.width, low + 10)).save(OUT / "options.png")
    for name, im in (("in_game_lv1", ims[1]), ("in_game_lv12", ims[3])):
        s = Image.new("RGB", (1080, 1920), "#3c6b3a") if len(sys.argv) < 3 else Image.open(sys.argv[2]).convert("RGB").resize((1080, 1920))
        s = Image.blend(s, Image.new("RGB", s.size, (13, 10, 26)), .6); s.paste(im, (10, (1920 - im.height) // 2), im); s.save(OUT / f"{name}.png")
if __name__ == "__main__": main()
