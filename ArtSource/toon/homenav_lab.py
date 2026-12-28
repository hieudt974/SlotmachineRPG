"""Takes for the tab bar of the home screen and for fatter BATTLE / Rewards / Patrol buttons, drawn over real screenshots.
python homenav_lab.py OUTDIR      y counts as on a screen of 1080 x 1920; both blocks hang on the lower edge, so a taller screen only shifts them"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
from kit import *
import icons as Q
SH = ROOT / "Tools/dev"; W, X, TOP = 1080, 540, 1320      # TOP: first row of the drawn part
BAR = 176                                        # height of the new bar (200 now); the open tab stands out above it
CREAMY, NAVY, TILE, DIM = "#fff6e0", "#1a1c3c", "#2c3264", "#b9c1ea"
SKIN = dict(yellow=("#ffb52e", "#ffe08a", "#d9801a"), frame=("#6f7ee8", "#a5b2ff", "#4a55a4"), purple=("#8a55ea", "#b991ff", "#5a2fae"))
TABS = [("key_summon", "Summon"), ("helmet", "Heroes"), ("swords", "Campaign"), ("scroll", "Quests")]
def rr(x, y, w, h, r, c, op=None): return F(R(x, y, w, h, r), c, op)
def icon(n, x, y, z, op=None): return g(Q.I[n], x, y, z / 100 * (1.32 if n == "swords" else 1), op=op)      # the swords fill less of their box
def txt(x, y, s, size, col=CREAMY, k=.19): return T(x, y + size * .35, s, size, col, sw=size * k)      # y = middle of the capitals
def dot(x, y, z=50): return g(F(E(0, 0, 40), INK) + F(E(0, 0, 32), "#ff3b3b") + L("M0,-14 V3", "#fff", 11) + F(E(0, 18, 6.5), "#fff"), x, y, z / 80)
def fat(skin, x, y, w, h, r=46, lip=20, dots=True):      # the plate of the game with a thicker lower lip, rounder corners and a gloss
    c, e, d = SKIN[skin]
    return rr(x, y, w, h, r, INK) + rr(x + 8, y + 8, w - 16, h - 16, r - 7, d) + rr(x + 8, y + 8, w - 16, h - 16 - lip, r - 7, e) + rr(x + 14, y + 14, w - 28, h - 28 - lip, r - 12, c) + (g(F(E(0, 0, 15, 8), "#fff", .8), x + 40, y + 33, 1, -28) + F(E(x + 63, y + 25, 5), "#fff", .8) if dots else "")
def bolt(x, y, z): return g(L(Q.BOLT_D, INK, 21) + F(Q.BOLT_D, "#fff27a"), x, y, z / 100)
Q.BOLT_D = P((10, -46), (-30, 6), (-4, 6), (-12, 46), (30, -10), (4, -10))
def fight(s, x, y, w, h, size): m = x + w / 2; return fat("yellow", x, y, w, h, 50, 22, False) + txt(m, y + 49, s, size) + bolt(m - 24, y + 110, 44) + txt(m + 20, y + 110, "5", 42, "#fff")
def back(st, y, h): return fat("yellow", 880, y, 172, h, 44, 20) + g(S(Q.arrow_d(), "#ffffff", INK, 12, (-5, -6), "#c9d6f2"), 966, y + h * .36, .62, -90) + txt(966, y + h * .71, st["back"], 32) if st.get("back") else ""

# ---- the three buttons. st: fight (BATTLE or REPLAY), rewards (its red dot), back ("Camp 7": back to the current camp) ----
def btn_a(st):      # as in the reference: a dark capsule with two big icons that stand out of it, a fat BATTLE below
    s = rr(X - 190, 1398, 380, 100, 50, INK) + rr(X - 182, 1406, 364, 84, 42, "#363d7c")
    for x, i, t in ((X - 90, "chest_closed", "Rewards"), (X + 90, "patrol", "Patrol")): s += icon(i, x, 1408, 106) + txt(x, 1469, t, 33)
    return s + (dot(X - 38, 1374) if st.get("rewards") else "") + fight(st["fight"], X - 180, 1524, 360, 164, 58) + back(st, 1532, 148)
def btn_b(st):      # two rows as now, but nearly square: the icon stands out of the upper edge
    s = ""
    for x, i, t in ((X - 196, "chest_closed", "Rewards"), (X + 14, "patrol", "Patrol")): s += fat("frame", x, 1374, 182, 128, 40, 16, False) + icon(i, x + 91, 1408, 104) + txt(x + 91, 1468, t, 32)
    return s + (dot(X - 28, 1382) if st.get("rewards") else "") + fight(st["fight"], X - 196, 1530, 392, 160, 60) + back(st, 1532, 148)
def btn_c(st):      # no plates behind Rewards and Patrol at all, the fattest BATTLE
    s = ""
    for x, i, t in ((X - 94, "chest_closed", "Rewards"), (X + 94, "patrol", "Patrol")): s += F(E(x, 1452, 62, 11), INK, .2) + icon(i, x, 1408, 112) + txt(x, 1474, t, 37)
    return s + (dot(X - 40, 1374) if st.get("rewards") else "") + fight(st["fight"], X - 170, 1518, 340, 168, 58) + back(st, 1530, 148)

# ---- the tab bar. on: the open tab, dots: tabs with a red dot, lock: a locked tab ----
def slots(on, x0, x1, wide, gap):
    n = (x1 - x0 - wide - 3 * gap) / 3; x = x0
    for i in range(4): w = wide if i == on else n; yield i, x, w; x += w + gap
def locked(x, y, st, icn): return icon(icn, x, y - 14, 104, .28) + icon("lock", x, y - 16, 72) + txt(x, y + 52, st["lock"][1], 25, DIM)
def open_tab(x, y, w, h, i, r=40, z=138, size=48): n, t = TABS[i]; return fat("purple", x, y, w, h, r, 18) + icon(n, x + w / 2, y + (36 if n == "swords" else 50), z) + txt(x + w / 2, y + h - 55, t, size, "#fff")
def nav_a(st):      # as in the reference: flat dark tiles with big icons only, the open tab wide, tall and purple with its name
    y0 = 1920 - BAR; s = rr(0, y0, W, BAR, 0, INK) + rr(0, y0 + 7, W, BAR, 0, NAVY); on = st["on"]; top = ""
    for i, x, w in slots(on, 8, W - 8, 330, 8):
        if i == on: top = open_tab(x, y0 - 26, w, BAR + 18, i); continue
        s += rr(x, y0 + 15, w, BAR - 27, 18, TILE)
        s += locked(x + w / 2, y0 + 90, st, TABS[i][0]) if st.get("lock", (9,))[0] == i else icon(TABS[i][0], x + w / 2, y0 + 88, 122) + (dot(x + w - 34, y0 + 36) if i in st["dots"] else "")
    x = next(q for q in slots(on, 8, W - 8, 330, 8) if q[0] == on); return s + top + (dot(x[1] + x[2] - 22, y0 - 16) if on in st["dots"] else "")
def nav_b(st):      # no tiles: icons and small names straight on the bar, only the open tab is a plate
    y0 = 1920 - BAR; s = rr(0, y0, W, BAR, 0, INK) + rr(0, y0 + 7, W, BAR, 0, "#262b58"); on = st["on"]; top = ""; last = None
    for i, x, w in slots(on, 0, W, 330, 0):
        if i == on: top = open_tab(x + 6, y0 - 26, w - 12, BAR + 18, i)
        else:
            if last == i - 1 and i - 1 != on and i: s += rr(x - 2, y0 + 48, 4, BAR - 90, 2, "#454d8c")
            s += locked(x + w / 2, y0 + 88, st, TABS[i][0]) if st.get("lock", (9,))[0] == i else icon(TABS[i][0], x + w / 2, y0 + 67, 104) + txt(x + w / 2, y0 + 141, TABS[i][1], 33, DIM) + (dot(x + w / 2 + 62, y0 + 34) if i in st["dots"] else "")
        last = i
    x = next(q for q in slots(on, 0, W, 330, 0) if q[0] == on); return s + top + (dot(x[1] + x[2] - 28, y0 - 16) if on in st["dots"] else "")
def nav_c(st):      # the bar floats: the ground goes on around and below it
    y0, h = 1920 - 164, 142; s = rr(20, y0 + 6, W - 40, h, 54, INK, .28) + rr(20, y0, W - 40, h, 54, INK) + rr(28, y0 + 8, W - 56, h - 16, 47, "#262b58"); on = st["on"]; top = ""
    for i, x, w in slots(on, 20, W - 20, 320, 0):
        if i == on: top = open_tab(x, y0 - 30, w, h + 38, i, 50, 130, 46) + (dot(x + w - 24, y0 - 18) if i in st["dots"] else ""); continue
        s += locked(x + w / 2, y0 + 72, st, TABS[i][0]) if st.get("lock", (9,))[0] == i else icon(TABS[i][0], x + w / 2, y0 + 70, 112) + (dot(x + w / 2 + 62, y0 + 28) if i in st["dots"] else "")
    return s + top
TAKES = [("A", "Sát ảnh tham khảo nhất", nav_a, btn_a, BAR), ("B", "Thanh trơn, đủ tên 4 tab", nav_b, btn_b, BAR), ("C", "Thanh nổi, Rewards/Patrol không nền", nav_c, btn_c, 0)]

if __name__ == "__main__":      # homenav2_lab.py uses the drawings above
    # ---- the screenshots without the old bar and buttons ----
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
    SHOTS = dict(s1920=("shots_foefix_run/165_home_final.png", ((305, 776, 1384, 1720),), dict(fight="BATTLE", on=2, dots=(1,))),
                 s2400=("shots_home_form1/024_home2400_campaign.png", ((120, 950, 1310, 1720),), dict(fight="BATTLE", on=2, dots=(0, 1, 2, 3), rewards=True)),
                 replay=("shots_pipviews/029_view2400_camp4.png", ((305, 776, 1384, 1720), (868, 1068, 1540, 1700)), dict(fight="REPLAY", on=2, dots=(0, 1, 2, 3), rewards=True, back="Camp 7")))
    def ground(im, spots):
        """the old buttons away (every row in the usual colour of the ground there), then the lowest 330 rows stretched down over the old bar"""
        im = im.copy(); px = im.load(); o = im.height - 1920
        for x0, x1, y0, y1 in spots:
          for y in range(y0 + o, y1 + o):
            c = max((q := [px[x, y] for x in (*range(x0 - 24, x0, 2), *range(230, 300, 3), *range(780, 850, 3))]), key=q.count)
            for x in range(x0, x1): px[x, y] = c
        im.paste(im.crop((0, 1390 + o, W, 1720 + o)).resize((W, 530), Image.LANCZOS), (0, 1390 + o)); return im
    def over(base, layer): o = base.convert("RGBA"); o.alpha_composite(layer, (0, base.height - 600)); return o.convert("RGB")
    now = {k: Image.open(SH / f).convert("RGB") for k, (f, _, _) in SHOTS.items()}; clean = {k: ground(now[k], SHOTS[k][1]) for k in SHOTS}
    STATES = [dict(on=0, dots=(1, 2)), dict(on=1, dots=(0, 3)), dict(on=3, dots=(1,)), dict(on=2, dots=(0, 1), lock=(3, "After Camp 3"))]
    jobs = [(k, n) for k, *_ in TAKES for n in SHOTS] + [(k, i) for k, *_ in TAKES for i in range(4)]; fn = {k: (nav, btn) for k, _, nav, btn, _ in TAKES}
    cells = [(g(fn[k][0](SHOTS[n][2]) + fn[k][1](SHOTS[n][2]) if n in SHOTS else fn[k][0](STATES[n]), 0, -TOP), W, 600) for k, n in jobs]
    im = dict(zip(jobs, render(cells))); full = {(k, n): over(clean[n], im[k, n]) for k, *_ in TAKES for n in SHOTS}
    for k, *_ in TAKES:
        for n in ("1920", "2400"): full[k, "s" + n].save(OUT / f"home_{k}_{n}.png")

    # ---- the sheets ----
    vn = lambda n, b="b": ImageFont.truetype(f"C:/Windows/Fonts/segoeui{b}.ttf", n); BG = "#20233f"; heads = [("Đang có", "")] + [(k, t) for k, t, *_ in TAKES]
    def head(d, x, y, k, t): d.text((x, y), k, "#ffd76e", vn(44)); d.text((x + d.textlength(k, vn(44)) + 18, y + 14), t, "#c9d0f5", vn(28))
    for n in ("1920", "2400"):
        row = [now["s" + n]] + [full[k, "s" + n] for k, *_ in TAKES]; h = round(660 * row[0].height / W); o = Image.new("RGB", (4 * 700 + 40, h + 150), BG); d = ImageDraw.Draw(o)
        for i, q in enumerate(row): head(d, 40 + i * 700, 30, *heads[i]); o.paste(q.resize((660, h), Image.LANCZOS), (40 + i * 700, 110))
        o.save(OUT / f"compare_{n}.png")
    H = 620; o = Image.new("RGB", (2 * (W + 60) + 60, 2 * (H + 130) + 20), BG); d = ImageDraw.Draw(o)      # the lower part in full size
    for i, q in enumerate([now["s1920"]] + [full[k, "s1920"] for k, *_ in TAKES]): x, y = 60 + i % 2 * (W + 60), 20 + i // 2 * (H + 130); head(d, x, y + 14, *heads[i]); o.paste(q.crop((0, 1920 - H, W, 1920)), (x, y + 90))
    o.save(OUT / "closeup.png")
    o = Image.new("RGB", (3 * (W + 40) + 40, 110 + 4 * 280 + 700), BG); d = ImageDraw.Draw(o)      # other tabs open, a locked tab, REPLAY with the way back
    for j, (k, t, *_) in enumerate(TAKES):
        x = 40 + j * (W + 40); head(d, x, 26, k, t)
        for i in range(4): o.paste(over(clean["s1920"], im[k, i]).crop((0, 1670, W, 1920)), (x, 110 + i * 280))
        o.paste(full[k, "replay"].crop((0, 2400 - 660, W, 2400)), (x, 110 + 4 * 280))
    o.save(OUT / "states.png")
