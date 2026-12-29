"""Takes for the Shop: packs of diamonds and gold, and the tab bar with five tabs (Shop on the far left).
python shop_lab.py OUTDIR [packs]      packs: only the drawings of the packs and the tab icon. Everything is drawn, no screenshot needed"""
import sys, pathlib, random
from PIL import Image, ImageDraw, ImageFont
from kit import *
import icons as Q
from shop_art import *
from homenav_lab import rr, icon, txt, dot, fat, CREAMY, DIM
W = 1080; BAR = 176; NAVY = "#262c56"
# amount, price; the bonus is counted against the first pack (100 diamonds or 2000 gold for a dollar)
DIA = [(100, "$0.99", 0), (550, "$4.99", 10), (1200, "$9.99", 20), (2500, "$19.99", 25), (6500, "$49.99", 30), (14000, "$99.99", 40)]
GLD = [(2000, "$0.99", 0), (11000, "$4.99", 10), (24000, "$9.99", 20), (50000, "$19.99", 25), (130000, "$49.99", 30), (280000, "$99.99", 40)]
def num(v): return f"{v / 1000:g}K" if v >= 10000 else str(v)      # as UI.Num

# ------------------------------------------------------------------ the packs: they stand on (0, 0), about 230 wide and 210 high
def coin(x, y, r=34, a=0): return g(Q.I["gold"], x, y, r / 42, a)
def gem(x, y, z=.8, a=0): return g(Q.I["diamond"], x, y, z, a)
def sh(w): return F(E(0, 2, w, w * .13), INK, .28)
def stack(x, y, n, r=40, t=17):
    q = r * .36; s = ""
    for i in range(n):
        yy = y - q - i * t; s += S(f"M{x - r},{yy - t} V{yy} A{r},{q} 0 0 0 {x + r},{yy} V{yy - t} A{r},{q} 0 0 0 {x - r},{yy - t}Z", "#ffb52e", GOLD_D, 6.5, (-8, 0))
    yy = y - q - n * t; return s + S(E(x, yy, r, q), GOLD_L, GOLD_D, 6.5, (0, 0)) + F(E(x, yy, r * .62, q * .6), "#ffb52e")
def heap(f, rows, seed):
    """rows from the back to the front: (y, half width, how many)"""
    r = random.Random(seed); return "".join(f(-w + 2 * w * i / max(1, n - 1) if n > 1 else 0, y + r.uniform(-4, 4), a=r.uniform(-24, 24)) for y, w, n in rows for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)))
def pouch(c, f, mark, seed):
    neck = S(C((-62, -112), (-76, -146), (-36, -152), (0, -148), (36, -152), (76, -146), (62, -112), (0, -100)), dark(c, .7), None, 8, (0, 0))
    body = S(C((-74, -4), (-104, -50), (-66, -112), (0, -120), (66, -112), (104, -50), (74, -4), (0, 2)), c, None, 8, (-13, -13))
    return sh(100) + neck + heap(f, [(-164, 22, 2), (-146, 44, 3)], seed) + body + L("M-60,-110 Q0,-96 60,-110", line(c), 19) + L("M-60,-110 Q0,-96 60,-110", GOLD, 8) + mark
def pot(f):
    c = "#5b678f"; body = S(C((-60, -4), (-104, -62), (-80, -118), (0, -126), (80, -118), (104, -62), (60, -4), (0, 2)), c, None, 8, (-14, -13), inner=F(E(-58, -78, 10, 22), "#9aa8d4", .8))
    return sh(104) + "".join(S(R(x - 13, -22, 26, 26, 7), c, None, 7) for x in (-52, 52)) + heap(f, [(-176, 14, 2), (-158, 46, 3), (-136, 66, 4)], 5) + body + S(R(-96, -134, 192, 28, 14), "#7785b3", line(c), 8, (0, -7))
def jar(f):
    d = "M-54,-146 C-54,-130 -94,-126 -94,-92 V-28 Q-94,0 -66,0 H66 Q94,0 94,-28 V-92 C94,-126 54,-130 54,-146Z"
    fill = clip(d, F(d, "#d7f1ff", .5) + heap(f, [(-104, 52, 4), (-72, 66, 4), (-34, 70, 4)], 11))
    return sh(100) + fill + L("M-74,-88 V-40", "#ffffff", 11, .85) + L(d, "#1d3568", 8) + S(R(-62, -170, 124, 32, 9), "#c98a4c", WOOD_D, 8, (-6, -8)) + S(R(-42, -190, 84, 26, 9), "#dba264", WOOD_D, 8, (-6, -7))
def chest(wood, band, f, rows, k=1.0, big=False, seed=3):
    w = 100; st = line(wood)
    lid = S(f"M{-w + 6},-88 L{-w + 14},-150 Q{-w + 18},-178 {-w + 46},-178 H{w - 46} Q{w - 18},-178 {w - 14},-150 L{w - 6},-88Z", wood, st, 8, (0, 12), inner=F(R(-w + 26, -158, 2 * w - 52, 90, 14), dark(wood, .42)) + "".join(F(R(x - 9, -182, 18, 26, 0), band) for x in (-52, 52)))
    body = S(R(-w, -96, 2 * w, 96, 14), wood, st, 8, (-10, -12), inner="".join(F(R(x - 12, -100, 24, 104, 0), band) + F(R(x + 4, -100, 8, 104, 0), dark(band, .8)) for x in (-60, 60)) + F(R(-w, -98, 2 * w, 17, 0), band))
    lock = S(R(-21, -108, 42, 46, 10), GOLD_L, GOLD_D, 7, (-4, -5)) + F(E(0, -88, 6), GOLD_D) + L("M0,-86 V-76", GOLD_D, 6)
    return g(lid + heap(f, rows, seed) + body + lock, 0, 0, k)
R5 = [(-134, 40, 3), (-112, 68, 4)]; R6 = [(-166, 18, 2), (-144, 48, 3), (-116, 70, 4)]
def tw(*p): return "".join(spark(x, y, r, "#fff", "#7a5a2a" if 0 else None) for x, y, r in p)
c30, g30 = (lambda x, y, a=0: coin(x, y, 30, a)), (lambda x, y, a=0: gem(x, y, .74, a))
PG = [lambda: sh(94) + coin(-46, -42, 44, -12) + coin(48, -42, 44, 14) + coin(2, -106, 46, 0),
      lambda: sh(112) + stack(-64, -16, 5, 44, 19) + stack(66, -16, 3, 44, 19) + stack(0, 0, 7, 46, 19) + coin(84, -34, 34, 16),
      lambda: pouch("#d9a35a", c30, g(Q.star5(GOLD, GOLD_D), 0, -52, .74), 2),
      lambda: pot(c30) + coin(-84, -28, 29, -14) + coin(92, -26, 27, 12),
      lambda: sh(112) + chest("#c8794a", GOLD, c30, R5) + coin(98, -26, 28, 14),
      lambda: sh(136) + stack(-112, -10, 4, 32, 15) + stack(112, -10, 5, 32, 15) + chest("#e0444c", GOLD, c30, R6, 1.06) + coin(-84, -26, 30, -12) + coin(84, -24, 28, 16) + tw((-96, -186, 19), (-62, -222, 11), (112, -128, 14))]
PD = [lambda: sh(92) + gem(-46, -42, .98, -10) + gem(48, -40, .92, 12) + gem(2, -108, 1.16),
      lambda: sh(112) + "".join(gem(x, y, z, a) for x, y, z, a in ((0, -154, .92, 6), (-40, -98, .96, -10), (42, -96, .94, 12), (-76, -40, .94, -12), (78, -40, .92, 14), (0, -42, 1.02, 0))),
      lambda: pouch("#4f7fe0", g30, gem(0, -54, .86), 4),
      lambda: jar(g30) + gem(94, -26, .62, 14),
      lambda: sh(112) + chest("#6a5ad8", "#c3d2e4", g30, R5) + gem(98, -28, .68, 14),
      lambda: sh(136) + gem(-118, -34, .84, -14) + gem(120, -32, .8, 14) + chest("#a04ae0", GOLD, g30, R6, 1.06) + gem(-82, -28, .7, 10) + gem(84, -26, .66, -10) + tw((-96, -186, 19), (-62, -222, 11), (112, -128, 14))]
Q.I["shop"] = stall()      # packs of the second round and this icon: shop_art.py

# ------------------------------------------------------------------ frame of the home screen
TABS = [("shop", "Shop"), ("helmet", "Heroes"), ("swords", "Campaign"), ("key_summon", "Summon"), ("scroll", "Quests")]
OPEN, TAB = 296, (W - 296) / 4
def nav(H, on, dots=()):      # bar B of homenav_lab.py, five tabs
    y0 = H - BAR; s = rr(0, y0, W, BAR, 0, INK) + rr(0, y0 + 7, W, BAR, 0, "#262b58"); top = ""; x = 0
    for i, (ic, t) in enumerate(TABS):
        w = OPEN if i == on else TAB; m = x + w / 2
        if i == on: top = fat("purple", x + 5, y0 - 26, w - 10, BAR + 18, 40, 18) + icon(ic, m, y0 - 26 + (36 if ic == "swords" else 50), 134) + txt(m, y0 + BAR - 63, t, 42 if len(t) > 7 else 46, "#fff") + (dot(x + w - 24, y0 - 14) if i in dots else "")
        else:
            if i and i - 1 != on: s += rr(x - 2, y0 + 48, 4, BAR - 90, 2, "#454d8c")
            s += icon(ic, m, y0 + 67, 98) + txt(m, y0 + 141, t, 31, DIM) + (dot(m + 56, y0 + 34, 48) if i in dots else "")
        x += w
    return s + top
def pill(x, w, ic, v, z): return rr(x, 28, w, 62, 20, INK) + rr(x + 6, 34, w - 12, 50, 15, NAVY) + icon(ic, x, 59, z * .93) + T(x + w - 18, 59 + 13, v, 38, CREAMY, sw=7, anchor="end")
def bar(gold="48.2K", dia="3270"): return pill(62, 238, "energy", "30/30", 104) + pill(384, 212, "gold", gold, 90) + pill(680, 212, "diamond", dia, 98) + F(E(1018, 59, 40), INK) + F(E(1018, 59, 34), NAVY) + icon("gear", 1018, 59, 58)
def buy(m, y, w, h, price, free=False):
    """green plate; free: the old price struck through beside FREE"""
    s = rr(m - w / 2, y, w, h, h * .34, INK) + rr(m - w / 2 + 6, y + 6, w - 12, h - 12, h * .28, "#33862a") + rr(m - w / 2 + 6, y + 6, w - 12, h - 21, h * .28, "#a5f08a") + rr(m - w / 2 + 11, y + 11, w - 22, h - 31, h * .22, "#5ccb3f"); c = y + h / 2 - 4
    if not free: return s + txt(m, c, price, h * .52, "#fff", .2)
    return s + txt(m - w * .2, c, "FREE", h * .47, "#fff", .2) + txt(m + w * .24, c, price, h * .34, "#d9f5cf", .2) + L(f"M{m + w * .24 - len(price) * h * .115:.0f},{c + 3:.0f} L{m + w * .24 + len(price) * h * .115:.0f},{c - 3:.0f}", "#e8343c", 5)
def bonus(x, y, p): return g(rr(-52, -24, 104, 48, 17, INK) + rr(-46, -18, 92, 36, 12, "#f0423f") + txt(0, 0, f"+{p}%", 31, "#fff"), x, y, 1, 7) if p else ""
def rays(x, y, r, c, op, n=12): return "".join(F(P((x, y), (x + math.cos(a) * r, y + math.sin(a) * r), (x + math.cos(a + math.pi / n) * r, y + math.sin(a + math.pi / n) * r)), c, op) for a in (2 * math.pi * i / n + .13 for i in range(n)))

# ------------------------------------------------------------------ take A: cards on the dark ground of the Heroes screen
def back_a(H): return F(R(0, 0, W, H, 0), "#3c3866") + "".join(g(F(star(5, 46, 22) if (i + j) % 2 else star(4, 44, 13), "#fff", .035), i * 190 + (j % 2) * 95, j * 190, .62, 14) for j in range(H // 190 + 1) for i in range(7))
def strip(y, ic, t): return rr(24, y, W - 48, 78, 39, "#1b1a34", .55) + icon(ic, 72, y + 39, 92) + T(134, y + 53, t, 42, CREAMY, sw=8, anchor="start")
def card(x, y, w, h, c, art, p, free):
    v, price, b = p; d = R(x + 8, y + 8, w - 16, h - 16, 22); m = x + w / 2; fl = y + h - 148; k = min(1, (h - 162) / 212)
    s = rr(x, y, w, h, 29, INK) + clip(d, F(d, c) + F(E(m, fl - 66, 118), "#ffffff", .1) + F(R(x, fl - 14, w, 200, 0), dark(c, .62)) + F(R(x, fl - 14, w, 7, 0), dark(c, .5)))
    return s + g(art(), m, fl + 6, k) + txt(m, y + h - 116, num(v), 52, "#fff", .2) + buy(m, y + h - 88, w - 36, 72, price, free) + bonus(x + w - 48, y + 20, b)
def take_a(H, free=False, PD=PD2, PG=PG2):
    m, gap = 26, 16; w = (W - 2 * m - 2 * gap) / 3; y = 148; room = H - BAR - 40 - y; h = min(408, (room - 2 * 92 - 3 * gap - 22) / 4); s = back_a(H)
    for ic, t, arts, ps, c in (("diamond", "Diamonds", PD, DIA, "#8d5fe6"), ("gold", "Gold", PG, GLD, "#3f8fee")):
        s += strip(y, ic, t); y += 92
        for i in range(6): s += card(m + i % 3 * (w + gap), y + i // 3 * (h + gap), w, h, c, arts[i], ps[i], free)
        y += 2 * h + gap + 22 + gap
    return s

# ------------------------------------------------------------------ take B: a market stall, the packs stand on shelves
def awning():
    n = 9; q = W / n; cs = ("#e23b45", "#fff0cf"); s = ""
    for i in range(n):
        d = f"M{i * q:.0f},-10 H{(i + 1) * q:.0f} V104 A{q / 2:.0f},38 0 0 1 {i * q:.0f},104Z"; s += g(F(d, INK, .3), 0, 14) + F(d, cs[i % 2]) + F(R(i * q, 88, q, 9, 0), dark(cs[i % 2], .84)) + L(d, INK, 7)
    return s
def sign(y, t, ic):
    w = 420; s = "".join(L(f"M{x},{y - 44} V{y + 10}", INK, 13) + L(f"M{x},{y - 44} V{y + 10}", GOLD, 5) for x in (W / 2 - 150, W / 2 + 150))
    return s + S(R(W / 2 - w / 2, y, w, 74, 18), "#c98a4c", WOOD_D, 8, (0, -9), inner=L(f"M{W / 2 - 170},{y + 20} h60 M{W / 2 + 110},{y + 52} h50", "#b0743a", 5)) + icon(ic, W / 2 - w / 2 + 14, y + 36, 100) + txt(W / 2 + 18, y + 34, t, 44)
def shelf(y, h, arts, ps, i0, free, glow_c):
    bh = 54; by = y + h - bh - 74; k = min(1.08, (by - y - 6) / 212); s = F(R(34, y + 4, W - 68, by - y, 20), INK, .2) + F(E(W / 2, by - 40, 470, 96), glow_c, .16)
    for j in range(3): s += g(arts[i0 + j](), 196 + j * 344, by + 4, k)
    s += F(R(30, by + bh, W - 60, 18, 0), INK, .25) + S(R(14, by, W - 28, bh, 12), "#c98a4c", WOOD_D, 8, (0, -9), inner=L(f"M80,{by + 16} h120 M430,{by + 34} h90 M820,{by + 18} h110", "#b0743a", 5))
    for j in range(3): v, price, b = ps[i0 + j]; m = 196 + j * 344; s += txt(m, by + 23, num(v), 46, "#fff", .2) + buy(m, by + bh - 6, 252, 72, price, free) + bonus(m + 132, y + 26, b)
    return s
def take_b(H, free=False):
    s = F(R(0, 0, W, H, 0), "#2c6175") + "".join(F(R(x, 0, 6, H, 0), "#24536a") for x in range(134, W, 135)); y = 172; room = H - BAR - 34 - y; h = min(470, (room - 2 * 78 - 20) / 4)
    for ic, t, arts, ps, c in (("diamond", "Diamonds", PD, DIA, "#8fe0ff"), ("gold", "Gold", PG, GLD, "#ffe08a")):
        q = y; y += 78
        for r in range(2): s += shelf(y, h, arts, ps, r * 3, free, c); y += h
        s += sign(q, t, ic); y += 20
    return s + awning()
TAKES = [("A", "Thẻ trên nền tối, cùng kiểu màn Heroes", take_a), ("B", "Sạp hàng: gói đứng trên kệ, mái che", take_b)]

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); vn = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n); BG = "#20233f"
    CW, CH = 330, 290; s = F(R(0, 0, 6 * CW, 2 * CH + 200, 0), "#454a7c")
    for j, q in enumerate((PD2, PG2)):
        for i, f in enumerate(q): s += g(f(), i * CW + CW / 2, j * CH + 262, 1)
    s += g(Q.I["shop"], 140, 2 * CH + 100, 1.7) + g(Q.I["shop"], 320, 2 * CH + 100, .93)
    render([(s, 6 * CW, 2 * CH + 200)])[0].convert("RGB").save(OUT / "packs.png")
    if "packs" in sys.argv: sys.exit()
    SIZES = (1920, 2400); jobs = [(k, h, fr) for k, *_ in TAKES for h in SIZES for fr in (False, True)]; fn = {k: f for k, _, f in TAKES}
    ims = dict(zip(jobs, render([(fn[k](h, fr) + bar() + nav(h, 0, (1, 3)), W, h) for k, h, fr in jobs])))
    for (k, h, fr), im in ims.items():
        if not fr: im.convert("RGB").save(OUT / f"shop_{k}_{h}.png")
    def head(d, x, y, k, t): d.text((x, y), k, "#ffd76e", vn(46)); d.text((x + d.textlength(k, vn(46)) + 18, y + 14), t, "#c9d0f5", vn(29))
    for h in SIZES:
        w = 860; q = round(w * h / W); o = Image.new("RGB", (len(TAKES) * (w + 40) + 40, q + 150), BG); d = ImageDraw.Draw(o)
        for i, (k, t, _) in enumerate(TAKES): head(d, 40 + i * (w + 40), 30, k, t); o.paste(ims[k, h, False].convert("RGB").resize((w, q), Image.LANCZOS), (40 + i * (w + 40), 110))
        o.save(OUT / f"compare_{h}.png")
    old = HERE / "_tmp/shop_A_before.png"      # the round before, kept by hand
    if old.exists():
        o = Image.new("RGB", (2 * (W + 40) + 40, 1920 + 150), BG); d = ImageDraw.Draw(o)
        for i, (t, im) in enumerate((("Trước", Image.open(old)), ("Sau", ims["A", 1920, False]))): head(d, 40 + i * (W + 40), 30, t, ""); o.paste(im.convert("RGB"), (40 + i * (W + 40), 110))
        o.save(OUT / "packs_before_after.png")
    navs = render([(g(back_a(1920) + nav(1920, i, (1, 3)), 0, -1690), W, 230) for i in range(5)]); o = Image.new("RGB", (2 * (W + 40) + 40, 3 * 270 + 30), BG)      # the tab bar with every tab open
    for i, im in enumerate(navs): o.paste(im.convert("RGB"), (40 + i % 2 * (W + 40), 30 + i // 2 * 270))
    o.save(OUT / "tabs.png")
    o = Image.new("RGB", (2 * (W + 40) + 40, 2 * 560 + 20), BG); d = ImageDraw.Draw(o)      # what the button says
    for j, (k, *_) in enumerate(TAKES):
        for i, (fr, t) in enumerate(((False, "nút ghi giá giả"), (True, "nút ghi FREE, giá gạch đi"))): head(d, 40 + i * (W + 40), 20 + j * 560, f"{k}{i + 1}", t); o.paste(ims[k, 1920, fr].convert("RGB").crop((0, 140, W, 600)), (40 + i * (W + 40), 90 + j * 560))
    o.save(OUT / "button.png")
