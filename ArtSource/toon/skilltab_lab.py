"""Takes for the Skills tab of the hero detail: tap a look, only its two skills show; tap a skill, its text shows.
python skilltab_lab.py OUTDIR      A: two icons side by side, the text below.  B: two icons on top of each other, the text beside them"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
from herodetail_lab import *

FERN = dict(NYX, key="bow", name="Fern", tint="#5cb544", form=1, star=2, power=651)
LOOKS = [("Lv 1", [("trait", "Hawk Eye", "TRAIT", "+40% damage to flying and ranged enemies.")]),
         ("Lv 5", [("multishot", "Multishot", "ACTIVE  4.5s", "Fires 5 arrows spread over the closest enemies, 100% ATK each."), ("power_shot", "Power Shot", "ACTIVE  5s", "A heavy arrow that goes through every enemy in its path for 280% ATK.")]),
         ("Lv 10", [("frost_arrows", "Frost Arrows", "ATTACK", "Arrows slow by 35% for 2s and deal +20% damage to slowed enemies."), ("eagle_eye", "Eagle Eye", "PASSIVE", "+2.5 range, and up to +45% damage the farther away the target is.")]),
         ("Lv 15", [("arrow_rain", "Arrow Rain", "ACTIVE  8s", "3 volleys of 5 arrows rain on an area. Each arrow deals 45% ATK to the enemy it hits: big ones catch more of them."), ("ricochet", "Ricochet Gale", "ATTACK", "Arrows bounce twice for 65% damage: to new enemies first, back to the first one when nobody else is left.")])]
XS = (150, 410, 670, 930); FACE, LOOK_H, TRAY_H = 140, 186, 412

def tile(x, y, z, on, inner):      # x, y = middle
    a, b = z / 2, z / 2 - z * .054
    return rr(x - a, y - a, z, z, z * .27, INK) + rr(x - b, y - b, 2 * b, 2 * b, z * .225, YEL if on else "#5460ad") + inner
def skill(h, k, x, y, z, on):
    r = z * .39
    if k == "trait": return tile(x, y, z, on, rr(x - r, y - r, 2 * r, 2 * r, z * .175, "#7a4bd8") + icon(h["icon"], x, y, z * .68))
    return tile(x, y, z, on, clip(R(x - r, y - r, 2 * r, 2 * r, z * .175), pic(f"Skills/{k}.png", x, y, z * .87)))
def looks(h, y, form):
    s = rr(XS[0], y + FACE / 2 - 6, XS[3] - XS[0], 12, 6, DEEP)
    for i, x in enumerate(XS):
        on = i + 1 == form; m = y + FACE / 2; r = FACE * .39
        s += tile(x, m, FACE, on, clip(R(x - r, m - r, 2 * r, 2 * r, FACE * .175), F(R(x - r, m - r, 2 * r, 2 * r, 0), dark(h["tint"], .72)) + pic(f"Units/hero_{h['key']}_f{i + 1}_face.png", x, m + 4, FACE * .85))) + txt(x, y + FACE + 16, LOOKS[i][0], 38, YEL if on else "#ffffff")
    return s
def tray(y, form): x = XS[form - 1]; return F(P((x - 34, y + 4), (x, y - 26), (x + 34, y + 4)), DEEP) + strip(40, y, 1000, TRAY_H)
def body(q, x, y, w, size):      # name, kind and text of one skill
    _, n, kind, d = q; s = left(x, y, n, 48, YEL) + right(x + w, y, kind, 32, "#6fd8ff" if "ACT" in kind else GAIN)
    ls = wrap(d, size, w)
    for i, l in enumerate(ls): s += left(x, y + 58 + i * size * 1.26, l, size)
    return s, y + 58 + (len(ls) - .5) * size * 1.26
def lower_a(h, y, form, pick):
    s = tray(y, form); two = LOOKS[form - 1][1]; z = 152; m = y + 22 + z / 2; xs = (540,) if len(two) == 1 else (390, 690); end = 0
    for (i, q), x in zip(enumerate(two), xs): s += skill(h, q[0], x, m, z, i == pick)
    if len(two) == 2: s += txt(540, m, "or", 44, DIM)
    if pick is None: s += txt(540, y + 288, "Tap a skill to see what it does", 38, DIM)
    else: t, end = body(two[pick], 76, y + 214, 928, 36); s += t
    assert end < y + TRAY_H - 20, ("text leaves the tray", two[pick])
    return s
def lower_b(h, y, form, pick):
    s = tray(y, form); two = LOOKS[form - 1][1]; z = 174; ys = (y + TRAY_H / 2,) if len(two) == 1 else (y + 24 + z / 2, y + TRAY_H - 24 - z / 2); end = 0
    for (i, q), v in zip(enumerate(two), ys): s += skill(h, q[0], 64 + z / 2, v, z, i == pick)
    s += rr(268, y + 28, 4, TRAY_H - 56, 2, "#3d4688")
    if pick is None: s += txt(650, y + TRAY_H / 2 - 28, "Tap a skill", 48, DIM) + txt(650, y + TRAY_H / 2 + 34, "to see what it does", 38, DIM)
    else: t, end = body(two[pick], 304, y + 62, 700, 40); s += t
    assert end < y + TRAY_H - 20, ("text leaves the tray", two[pick])
    return s
def tap(x, y): return f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="{INK}" stroke-width="17"/><circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#fff" stroke-width="8"/>' + F(E(x, y, 26), INK) + F(E(x, y, 21), "#ffffff")
def screen(h, H, form, pick, lower, at=None):
    ph = 780 if H < 2100 else 880; ty = H - BAR - ph; p0, p1 = ty + 118, H - BAR; a, b = spread(p0, p1, (LOOK_H, TRAY_H))
    s = stage(h, ty, form, 450 if H < 2100 else 610) + head(h, ty) + rr(0, p0, W, p1 - p0, 0, PANEL) + looks(h, a, form) + lower(h, b, form, pick)
    if at == "look": s += tap(XS[form - 1] + 50, a + FACE - 62)
    if at == "skill": s += tap(*((390 + 300 * pick + 52, b + 22 + 76 + 40) if lower is lower_a else (64 + 87 + 54, b + 24 + 87 + 54 + pick * (TRAY_H - 48 - 174))))
    return s + tabs(ty, 2, [0]) + bar(h, H)

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); jobs = {}
    for n, f in (("A", lower_a), ("B", lower_b)):
        jobs[f"{n}1_open"] = (screen(FERN, 1920, 1, 0, f), 1920); jobs[f"{n}2_look"] = (screen(FERN, 1920, 4, None, f, "look"), 1920)
        jobs[f"{n}3_skill"] = (screen(FERN, 1920, 4, 0, f, "skill"), 1920); jobs[f"{n}4_other"] = (screen(FERN, 1920, 4, 1, f, "skill"), 1920)
    jobs["A3_skill_2400"] = (screen(FERN, 2400, 4, 0, lower_a), 2400); jobs["B3_skill_2400"] = (screen(FERN, 2400, 4, 0, lower_b), 2400)
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for s, h in jobs.values()], page=2400, workers=4))}
    for k, q in im.items(): q.save(OUT / f"{k}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    def sheet(name, cols, w=620):
        hh = round(w * cols[0][2].height / W); o = Image.new("RGB", (len(cols) * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); d.text((x, 78), sub, "#c9d0f5", vn(25)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / name)
    for n in "AB":
        sheet(f"{n}_flow.png", [(f"{n} – 1. Mở tab", "Lv 1 chỉ có 1 nội tại nên hiện luôn", im[f"{n}1_open"]), ("2. Bấm mốc Lv 15", "Chỉ hiện 2 skill của mốc đó", im[f"{n}2_look"]), ("3. Bấm skill", "Hiện tên, loại và mô tả", im[f"{n}3_skill"]), ("4. Bấm skill còn lại", "Mô tả đổi tại chỗ", im[f"{n}4_other"])])
    sheet("phone_2400.png", [("A – máy dài", "", im["A3_skill_2400"]), ("B – máy dài", "", im["B3_skill_2400"])])
