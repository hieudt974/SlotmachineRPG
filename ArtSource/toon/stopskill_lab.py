"""Takes for the hero sheet in a battle (RunUnitUI.ShowUnit): tap a stop of the level bar, its two skills show; tap a skill, its text shows.
python stopskill_lab.py OUTDIR [SCREENSHOT]      A: a bubble over the stop, the popup stays as it is.  B: a tray under the bar, in place of the rows of the chosen skills"""
import re
from levelbar_lab import *

SRC = (ROOT / "SlotBattlerUnity/SlotBattler/Assets/Scripts/Core/Db.cs").read_text(encoding="utf8")
KIND = dict(Act="ACTIVE", Pas="PASSIVE", Atk="ATTACK")
def skills(src): return [(m[2], m[3], KIND[m[1]] + (f"  {float(m[4]):g}s" if m[4] else ""), m[5]) for m in re.finditer(r'\b(Act|Pas|Atk)\("(\w+)", "([^"]+)",(?: ([\d.]+)f,)? "([^"]+)"\)', src)]
ALL = skills(SRC); S6 = skills(SRC[SRC.index('H("H_NECRO"'):SRC.index('H("H_TINK"')]); PAIRS = [S6[i:i + 2] for i in (0, 2, 4)]
NAMES = ["Gravedigger", "Bone Caller", "Lich", "Death King"]; CREAMY, DARK = "#fff4dc", "#3a2a3c"
def fw(s, z): return ImageFont.truetype(FT, 100).getlength(s) * z / 100
def lines(s, z, w):
    out = [""]
    for q in s.split():
        if fw((out[-1] + " " + q).strip(), z) > w: out.append(q)
        else: out[-1] = (out[-1] + " " + q).strip()
    return out
def ink(x, y, s, z, col, anchor="start"): return f'<text x="{x:.1f}" y="{y + z * .36:.1f}" text-anchor="{anchor}" font-family="ToonFont" font-weight="900" font-size="{z}" fill="{col}">{s}</text>'
def out(x, y, s, z, col, anchor="start"): return T(x, y + z * .36, s, z, col, anchor=anchor, sw=z * .2)
def stop(i, x, y, st, on):
    r = 46; z = r * 2.12; k = f"n{i}{st}{int(on)}"; keep = f'<clipPath id="{k}"><path d="{R(x - r * 1.5, y - r * 2, r * 3, r * 2, 0)}"/><path d="{E(x, y, r - 6)}"/></clipPath>'
    css = "filter:grayscale(.75) brightness(.42)" if st == "later" and not on else ""
    return disc(x, y, r, st) + keep + f'<g clip-path="url(#{k})">' + img(f"Units/hero_necro_f{i + 2}_face.png", x - z / 2, y - z * .6, z, z, css=css) + "</g>"
def bar(xp, sel=None, xptag=True):      # as in the game; the tapped stop is larger and never dark
    l, *_, p = state(xp); y = 124; s = track(y, 34, p) + (tag(xp, 0) if xptag else "") + last(at(20), y, 46, l) + out(at(20), y + 74, "Lv 20", 29, "#a3aed4", "middle")
    for i in sorted(range(3), key=lambda i: i == sel):
        x = at(STOPS[i]); st = st_of(i, l); on = i == sel
        s += g(stop(i, 0, 0, st, on), x, y, 1.16 if on else 1) + out(x, y + (80 if on else 74), f"Lv {STOPS[i]}", 29, {"done": YEL, "next": "#fff", "later": "#fff" if on else "#a3aed4"}[st], "middle")
    return s
def icon2(k, x, y, z, on, took, miss):      # on: explained now, took: the one this hero has, miss: the one it did not take
    s = rr(x - z / 2 - 9, y - z / 2 - 9, z + 18, z + 18, 34, "#ffb52e") if on else ""
    return s + (f'<g opacity=".45">' if miss and not on else "<g>") + img(f"Skills/{k}.png", x - z / 2, y - z / 2, z, z) + "</g>" + (tick(x + z / 2 - 8, y - z / 2 + 8, 1.25) if took else "")
def pair(i, xp, x, y, z, gap, pick, col, took):
    done = level(xp) >= STOPS[i]; s = "" if done else col(x, y, "or", 36, "middle")
    for n in (0, 1): s += icon2(PAIRS[i][n][0], x + (n * 2 - 1) * (z + gap) / 2, y, z, n == pick, done and n == took[i], done and n != took[i])
    return s

# ---- A: the bubble. Its icons stay where they came up, the text opens above them. bottom: y of the tip ----
Z, GAP = 128, 74
def bubble(i, xp, pick, bottom, took):
    x = at(STOPS[i]) + 14; ih = Z + 44; iw = 2 * Z + GAP + 56; tx = 36; w, h, ls = iw, ih, []
    if pick is not None: w = 800; ls = lines(PAIRS[i][pick][3], 34, w - 2 * tx); h = ih + 92 + len(ls) * 43
    x0 = min(max(x - w / 2, -10), 950 - w); y1 = bottom - 26; y0 = y1 - h
    s = F(P((x - 30, y1 - 12), (x + 30, y1 - 12), (x, bottom)), INK) + rr(x0, y0, w, h, 34, INK) + rr(x0 + 8, y0 + 8, w - 16, h - 16, 27, CREAMY) + F(P((x - 18, y1 - 12), (x + 18, y1 - 12), (x, bottom - 14)), CREAMY)
    if ls:
        _, n, kind, _ = PAIRS[i][pick]; s += ink(x0 + tx, y0 + 46, n, 44, "#7a3fc4") + ink(x0 + w - tx, y0 + 46, kind, 28, "#1f7fc4" if "ACT" in kind else "#d0661a" if "ATT" in kind else "#2f8a28", "end")
        for q, l in enumerate(ls): s += ink(x0 + tx, y0 + 98 + q * 43, l, 34, DARK)
        s += rr(x0 + tx, y1 - ih + 4, w - 2 * tx, 4, 2, "#e2cfa4")
    return s + pair(i, xp, x, y1 - ih / 2 - (0 if not ls else -4), Z, GAP, pick, lambda *a: ink(*a[:4], "#a08a68", a[4]), took), y0
# ---- B: the tray ----
TRAY = 408
def tray(i, xp, pick, y, took):
    x = at(STOPS[i]) + 14; s = panel(0, y, 940, TRAY, WELL, "#1f2347", 9, "#363d7c") + F(P((x - 34, y + 8), (x, y - 24), (x + 34, y + 8)), LINE) + F(P((x - 22, y + 14), (x, y - 8), (x + 22, y + 14)), WELL)
    s += pair(i, xp, 470, y + 104, 140, 90, pick, lambda *a: out(*a[:4], "#a3aed4", a[4]), took)
    if pick is None: return s + out(470, y + 290, "Tap a skill to see what it does", 36, "#a3aed4", "middle")
    _, n, kind, d = PAIRS[i][pick]; s += out(34, y + 214, n, 44, YEL) + out(906, y + 214, kind, 28, "#6fe0ff" if "ACT" in kind else "#ff9b3d" if "ATT" in kind else GRN, "end")
    for q, l in enumerate(lines(d, 34, 872)): s += out(34, y + 265 + q * 42, l, 34, "#fff")
    return s

def popup(take, xp, sel, pick, tap=None, took=(0, 1, 0)):
    l = level(xp); form = 1 + sum(l >= q for q in STOPS); m = 1.1 ** (l - 4) * MULT[form - 1]; got = [PAIRS[i][took[i]] for i in range(form - 1)] if take != "B" else []
    H = 90 + 372 + len(got) * 262 + 10 + 220 + 40 + (TRAY + 26 if take == "B" else 0)
    s = panel(0, 0, 1000, H, NAVY, NAVY2) + panel(140, -40, 720, 110, "#7a4fd0", "#9a72ea", lip="#6640b4") + txt(500, 14, "Morrow the Grave", 5, CRM)
    s += g(rr(0, 0, 100 / 3, 100 / 3, 10, INK) + rr(2.6, 2.6, 28.1, 28.1, 7.6, dark("#f0504a", .66)) + rr(2.6, 2.6, 28.1, 23.7, 7.6, "#f0504a"), 920, -20, 3) + L("M956,14 L984,42 M984,14 L956,42", INK, 22) + L("M956,14 L984,42 M984,14 L956,42", "#fff", 11)
    q = panel(0, 10, 340, 340, WELL, "#1f2347", 9, "#363d7c") + img(f"Units/hero_necro_f{form}_icon.png", 14, 18, 312, 312, Image.open(ART / f"Units/hero_necro_f{form}_icon.png").height) + txt(364, 44, f"Lv {l}  {NAMES[form - 1]}", 4, YEL, "start")
    for i, t in enumerate(lines("Gravecall: Raises 2 skeletons every 8s, up to 3 at once.", 24, 560)): q += txt(364, 92 + i * 31, f'<tspan fill="{CYAN}">Gravecall:</tspan>' + t[10:] if i == 0 else t, 2, LIGHT, "start")
    for i, (n, v) in enumerate((("ATK", f"{round(255 * m)}"), ("HP", f"{round(1153 * m)}"), ("Range", "5.2"))): q += txt(364, 197 + i * 58, n, 3, CRM, "start") + txt(544, 197 + i * 58, v, 4, "#fff", "start")
    y = 372
    for k, n, kind, d in got:
        q += panel(0, y, 940, 250, WELL, "#1f2347", 9, "#363d7c") + img(f"Skills/{k}.png", 26, y + 32, 160, 160) + txt(210, y + 48, n, 4, YEL, "start") + txt(210, y + 94, kind, 2, "#6fe0ff" if "ACT" in kind else "#ff9b3d" if "ATT" in kind else GRN, "start")
        for i, u in enumerate(lines(d, 35, 690)): q += txt(210, y + 136 + i * 44, u, 3, "#fff", "start")
        y += 262
    y += 10; q += g(bar(xp, sel, take == "B" or sel is None), 14, y); top = 0
    if sel is not None and take == "A": b, top = bubble(sel, xp, pick, y + 58, took); q += b; yi = y + 58 - 26 - (Z + 44) / 2; xi = at(STOPS[sel]) + 14 + ((pick or 0) * 2 - 1) * (Z + GAP) / 2
    if take == "B": q += tray(sel, xp, pick, y + 246, took); yi = y + 246 + 104; xi = 470 + ((pick or 0) * 2 - 1) * 115
    if tap == "stop": q += finger(at(STOPS[sel]) + 14 + 50, y + 122)
    if tap == "skill": q += finger(xi + 46, yi + 42)
    return g(q, 30, 90) + "", H, s, top
def finger(x, y): return f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="{INK}" stroke-width="17"/><circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#fff" stroke-width="8"/>' + F(E(x, y, 26), INK) + F(E(x, y, 21), "#ffffff")

SHOTS = [("A", "A1_stop", "A – 1. Bấm mốc Lv 5", "Bong bóng nổi lên, chỉ có 2 icon", 7, 0, None, "stop"), ("A", "A2_skill", "2. Bấm 1 skill", "Bong bóng mở lên trên, icon đứng yên", 7, 0, 1, "skill"),
         ("A", "A3_far", "3. Mốc còn xa: Lv 15", "Xem trước được, mốc sáng lên", 7, 2, 0, "skill"), ("A", "A4_done", "4. Mốc đã qua (hero Lv 12)", "Skill đã chọn có dấu tích", 26, 1, 1, "skill"),
         ("B", "B1_open", "B – 1. Mở bảng", "Có sẵn khung của mốc kế tiếp", 7, 0, None, None), ("B", "B2_skill", "2. Bấm 1 skill", "Mô tả hiện trong khung", 7, 0, 1, "skill"),
         ("B", "B3_far", "3. Mốc còn xa: Lv 15", "Khung đổi sang mốc được bấm", 7, 2, 0, "skill"), ("B", "B4_done", "4. Mốc đã qua (hero Lv 12)", "Thay cho các ô skill đã chọn", 26, 1, 1, "skill")]
def fits():
    a = max(len(lines(d, 34, 728)) for *_, d in ALL); b = max(len(lines(d, 34, 872)) for *_, d in ALL); print(len(ALL), "skills, most lines: A", a, " B", b, " B ends at", 265 + (b - .5) * 42, "of", TRAY); assert 265 + (b - .5) * 42 < TRAY - 14
if __name__ == "__main__":
    fits(); q = []
    for take, _, _, _, xp, sel, pick, tap in SHOTS:
        body, H, back, top = popup(take, xp, sel, pick, tap); q.append((g(back + body, 40, (1920 - H) / 2), 1080, 1920)); assert (1920 - H) / 2 > 45
    ims = render(q); shot = Image.open(sys.argv[2]).convert("RGB").resize((1080, 1920)) if len(sys.argv) > 2 else Image.new("RGB", (1080, 1920), "#3c6b3a"); shot = Image.blend(shot, Image.new("RGB", shot.size, (13, 10, 26)), .6); full = []
    for im, sh in zip(ims, SHOTS): s = shot.copy(); s.paste(im, (0, 0), im); s.save(OUT / f"{sh[1]}.png"); full.append(s)
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); w = 640
    for n, k in enumerate("AB"):
        o = Image.new("RGB", (4 * (w + 36) + 36, 1138 + 160), "#20233f"); d = ImageDraw.Draw(o)
        for i in range(4): x = 36 + i * (w + 36); sh = SHOTS[n * 4 + i]; d.text((x, 18), sh[2], "#ffd76e", vn(36)); d.text((x, 74), sh[3], "#c9d0f5", vn(26)); o.paste(full[n * 4 + i].resize((w, 1138), Image.LANCZOS), (x, 128))
        o.save(OUT / f"{k}_flow.png")
