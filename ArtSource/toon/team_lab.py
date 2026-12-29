"""Takes for the Change Team page in the look of take D2 with role badges R1 (heroes3_lab, heroes4_lab, heroes5_lab), next to a real screenshot of the same trade.
python team_lab.py OUTDIR      T1: the three parts of now - team, trade, reserves.  T2: no trade panel, the two picked cards are marked where they lie and the difference stands above SWAP"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import icons as Q, heroes3_lab as D, heroes4_lab as H4, heroes5_lab as H5
from homenav_lab import SH, W, rr, icon, txt, fat, DIM
from herodetail_lab import left, right, tw, NAVY, DEEP, YEL, GAIN, LACK
from heroes_lab import SIL, img, top
from heroes2_lab import TEAM, REST
H5.HOW = "R1"; BAR = 176; IN, OUT_ = "#6fdc4a", "#ff7d8e"
TEAM = [(k, n, r, 15 if k == "blade" else rk, st, 0, 9) for k, n, r, rk, st, _, _ in TEAM]; REST = [(k, n, r, rk, st, 0, 9) for k, n, r, rk, st, _, _ in REST]
OLD, NEW = TEAM[0], REST[0]; STATS = (("swords", "POWER", 855, 805), ("role_attacker", "ATK", 698, 523), ("heart", "HP", 3989, 4293), ("role_tanker", "ARMOR", 199, 255))
def ring(x, y, w, h, col, r): return L(R(x - 5, y - 5, w + 10, h + 10, r + 5), INK, 21) + L(R(x - 5, y - 5, w + 10, h + 10, r + 5), col, 11)
def tag(x, y, t, col, size=30): w = tw(t, size) + 40; return rr(x - w / 2, y - 25, w, 50, 16, INK) + rr(x - w / 2 + 6, y - 19, w - 12, 38, 11, dark(col, .62)) + txt(x, y, t, size, "#fff")
def picked(c, x, y, w, h, on, t, col): return (ring(x, y, w, h, col, 24 * w / 188) if on else "") + H5.card(c, x, y, w, h, False, False) + (tag(x + w / 2, y - 13, t, col) if on else "")
def ground(H): return SIL + '<radialGradient id="lit"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' + img("Bg/bg_home.png", 0, (H - 2400) / 2, W, 2400) + F(R(0, 0, W, H, 0), "#38365e", .88)
def head(y, t, filt=False):
    s = F(R(24, y, W - 48, 84, 42), "#141530", .55) + left(64, y + 42, t, 42, "#fff")
    if filt: s += F(E(718, y + 42, 38), "#fff") + F(E(718, y + 42, 33), INK) + F(E(718, y + 42, 30), "#36b0d8") + txt(718, y + 42, "All", 30, "#fff") + "".join(H5.badge(r, 812 + i * 90, y + 42, 35) for i, r in enumerate("tas"))
    return s
def team(y, h): return "".join(picked(c, 34 + i * 206, y, 188, h, c is OLD, "RESTS", OUT_) for i, c in sorted(enumerate(TEAM), key=lambda q: q[1] is OLD))
def rest(y, h): return "".join(picked(c, 34 + i % 4 * 258, y + i // 4 * (h + 26), 238, h, c is NEW, "COMES IN", IN) for i, c in sorted(enumerate(REST), key=lambda q: q[1] is NEW))
def back(y): return fat("yellow", 32, y + 36, 136, 112, 36, 14, False) + g(S(Q.arrow_d(), "#ffffff", INK, 12, (-5, -6), "#c9d6f2"), 100, y + 84, .68, 90)
def bar(H): return rr(0, H - BAR, W, BAR, 0, INK) + rr(0, H - BAR + 7, W, BAR, 0, NAVY) + back(H - BAR)
def tile(c, x, y, z, col): d = R(x, y, z, z, z * .16); return clip(d, F(d, D.ROLE[c[2]][0]) + H4.face(c[0], x, y, z, z, False, 1.0)) + L(d, INK, 13) + L(d, col, 6)
def point(x, y, k, col="#fff", rot=-90): return g(S(Q.arrow_d(), col, INK, 14, (-5, -6), dark(col, .8)), x, y, k, rot)
def take1(H):
    tall = H > 2100; ch = 304 if tall else 280; y = 142; s = ground(H) + head(y, "Pick a hero to rest"); y += 126; s += team(y, ch); y += ch + 38
    ph = 330; s += F(R(24, y, W - 48, ph, 42), "#141530", .55)      # the trade: who, the four numbers, SWAP
    for c, x, t, col in ((NEW, 54, "COMES IN", IN), (OLD, W - 54 - 244, "RESTS", OUT_)): s += tile(c, x, y + 46, 244, col) + tag(x + 122, y + 46, t, col, 32)
    for i, (ic, n, a, b) in enumerate(STATS):
        q = y + 46 + i * 46; up = a >= b; s += right(490, q, str(a), 38, GAIN if up else LACK) + icon(ic, 540, q, 44 if i else 40) + left(590, q, str(b), 38, "#fff")
    s += fat("green", 366, y + 216, 348, 100, 40, 16, False) + txt(540, y + 258, "SWAP", 52, "#fff")
    y += ph + 34; s += head(y, "Pick who comes in", True); y += 124
    return s + rest(y, 348 if tall else 318) + top() + bar(H) + txt(540, H - BAR + 92, "Change Team", 50, YEL)
def take2(H):
    tall = H > 2100; ch = 304 if tall else 290; y = 142; s = ground(H) + head(y, "Pick a hero to rest"); y += 128; s += team(y, ch); y += ch + 42
    s += head(y, "Pick who comes in", True); y += 126; s += rest(y, 360 if tall else 340); b = H - BAR; dk = 150
    s += rr(0, b - dk, W, dk + 20, 0, INK) + rr(0, b - dk + 7, W, dk, 0, "#33396e")
    for i, (ic, n, a, o) in enumerate(STATS):      # as on the hero page: the new number, below it the difference
        x = 18 + i * 264; m = b - dk / 2 + 4; e = a - o
        s += icon(ic, x + 50, m - 14, 70 if i else 60) + txt(x + 50, m + 42, n, 23, DIM) + left(x + 110, m - 22, str(a), 48, "#fff") + left(x + 110, m + 32, f"{'+' if e >= 0 else '−'}{abs(e)}", 38, GAIN if e >= 0 else LACK)
        if i: s += rr(x - 6, b - dk + 32, 4, dk - 56, 2, "#4a5299")
    s += bar(H) + tile(OLD, 246, b + 38, 108, OUT_) + point(400, b + 92, .56) + tile(NEW, 446, b + 38, 108, IN)
    return s + fat("green", 622, b + 30, 426, 124, 44, 18, False) + txt(835, b + 84, "SWAP", 60, "#fff") + top()

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); SHOT = SH / "shots_spotlight"
    jobs = {(k, h): f(h) for k, f in (("T1", take1), ("T2", take2)) for h in (1920, 2400)}
    im = {k: q.convert("RGB") for k, q in zip(jobs, render([(s, W, h) for (_, h), s in jobs.items()], page=2400, workers=4))}
    for (k, h), q in im.items(): q.save(OUT / f"team_{k}_{h}.png")
    vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
    for h, n in ((1920, "073_team.png"), (2400, "098_phone2400_team.png")):
        cols = [("Đang có", "", Image.open(SHOT / n).convert("RGB")), ("T1: giữ ba phần như cũ", "Đội, bảng so sánh, dự bị", im["T1", h]), ("T2: bỏ bảng ở giữa", "Chọn ngay trên thẻ, so sánh nằm trên nút SWAP", im["T2", h])]
        w = 700; hh = round(w * h / W); o = Image.new("RGB", (3 * (w + 40) + 40, hh + 170), "#20233f"); d = ImageDraw.Draw(o)
        for i, (t, sub, q) in enumerate(cols): x = 40 + i * (w + 40); d.text((x, 20), t, "#ffd76e", vn(38)); d.text((x, 78), sub, "#c9d0f5", vn(26)); o.paste(q.resize((w, hh), Image.LANCZOS), (x, 130))
        o.save(OUT / f"compare_team_{h}.png")
