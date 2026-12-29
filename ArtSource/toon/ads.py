"""Static ads for CPI tests, drawn with the same heroes, bosses and reels as the game. Nothing here goes into the game.
python ads.py OUTDIR [1x1,4x5,9x16,land] [filter]      every scene is laid out again for every format, nothing is cropped
Texts are in TXT. No 777, no coins, no "jackpot": ad networks sort such pictures under gambling."""
import sys
from brand_lab import *
import build_bg as BG
from dataclasses import replace

SIZE = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "land": (1920, 1005)}      # land is saved as 1200 x 628
SAVE = {"land": (1200, 628)}
TXT = dict(summon=("MATCH 3.", "SUMMON A HERO!"), nudge=("SO CLOSE!", "1 TAP = 1 WIZARD"), evolve=("FROM SQUIRE", "TO LEGEND"), dragon=("1 SPIN LEFT...", "MAKE IT COUNT!"), squad=("WHICH HERO", "ARE YOU?"), versus=("SPIN 1", "SPIN 100"))
ALL = "knight axe blade bow mage hook necro tink heal luck".split()
GOLDS, REDS, WHITES, BLUES = (("#fff6b0", .4), ("#ffd23f", .74), ("#ff9f22", 1)), (("#ff9a86", .4), ("#f5414a", .74), ("#cf2036", 1)), (("#ffffff", .5), ("#e4edff", .76), ("#bcd0f5", 1)), (("#d8f6ff", .4), ("#6fd0ff", .74), ("#2f93f0", 1))


# ------------------------------------------------------------------ light
_i = [0]
def rad(x, y, r, *stops, ry=None):
    """soft light: stops are (offset, colour, opacity)"""
    _i[0] += 1; i = f"rg{_i[0]}"; return f'<radialGradient id="{i}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + f'</radialGradient><ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" fill="url(#{i})"/>'
def halo(x, y, r, c, a=.9, ry=None): return rad(x, y, r, (0, c, a), (.45, c, a * .45), (1, c, 0), ry=ry)
def lin(W, H, *stops, y=0):
    _i[0] += 1; i = f"ln{_i[0]}"; return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + f'</linearGradient><rect x="0" y="{y}" width="{W}" height="{H}" fill="url(#{i})"/>'
def vignette(W, H, c="#12062e", a=.6): return rad(W / 2, H / 2, W * .78, (0, c, 0), (.62, c, 0), (1, c, a), ry=H * .74)
def blur(s, b): return f'<filter id="bl{b}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{b}"/></filter><g filter="url(#bl{b})">{s}</g>'
def rays(x, y, W, H, a, b, n=18, a0=.1): return burst(x, y, a, b, n, 2600, .5, a0, R(0, 0, W, H, 0))
def beams(x, y, r, c, n=14, a=.5, w=.36, a0=.13):
    """rays of light that melt away"""
    _i[0] += 1; i = f"bm{_i[0]}"; q = math.tau / n
    return f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset=".5" stop-color="{c}" stop-opacity="{a * .5}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>' + "".join(F(P((x, y), (x + r * math.cos(a0 + k * q), y + r * math.sin(a0 + k * q)), (x + r * math.cos(a0 + (k + w) * q), y + r * math.sin(a0 + (k + w) * q))), f"url(#{i})") for k in range(n))
def stars(pts, c="#fff6c0"): return "".join(spark(x, y, r, c) for x, y, r in pts)
def confetti(W, H, n, seed, y0=0, y1=1, cs=("#ffd23f", "#ff6a7a", "#6fd0ff", "#8dff9a", "#d9b0ff")):
    r = random.Random(seed); return "".join(g(F(R(-13, -7, 26, 14, 4), r.choice(cs)), r.uniform(0, W), H * r.uniform(y0, y1), r.uniform(.6, 1.4), r.uniform(0, 180)) for _ in range(n))


# ------------------------------------------------------------------ words
_f = ImageFont.truetype(str(FONT), 400)
def wide(s, size): return _f.getlength(s) * size / 400
def title(s, x, y, size, bands=GOLDS, edge="#8a3a08", rot=0, mw=None, arc=0, white=True, anchor="middle"):
    """a headline like the logo: white rim, ink, flat bands of colour. mw: it never gets wider than that"""
    if mw: size = min(size, size * (mw - size * .3) / wide(s, size))
    d, fill = grad(*bands); w = wide(s, size); ox = {"middle": 0, "start": w / 2 + size * .15, "end": -w / 2 - size * .15}[anchor]; ls = word(s, size, ox, 0, arc, 0, 0); o = d
    for c, sw, dys in ([("#ffffff", .47, (0, .07))] if white else []) + [(INK, .345, (0, .045, .09)), (edge, .1, (0,))]:
        for dy in dys: o += "".join(glyph(ch, px, py, r_, size, c, c, size * sw, size * dy) for ch, px, py, r_, _ in ls if ch != " ")
    o += "".join(glyph(ch, px, py, r_, size, fill, fill, size * .025) for ch, px, py, r_, _ in ls if ch != " ")
    return g(o, x, y, 1, rot)
def two(a, b, x, y, sa, sb, ba=WHITES, ea="#3a4f9a", bb=GOLDS, eb="#8a3a08", rot=-2, mw=1010):
    """two lines, y is the baseline of the first one; the gap follows the sizes"""
    fit_ = lambda t, z: min(z, z * (mw - z * .3) / wide(t, z)); sa, sb = fit_(a, sa), fit_(b, sb)
    return g(title(a, 0, 0, sa, ba, ea) + title(b, 0, sa * .2 + sb * .9, sb, bb, eb), x, y, 1, rot)
def corner(w, H, W=None): return brand(w * .56 + 18 if W is None else W - w * .56 - 18, H - w * .34, w)
def tag(s, x, y, size, c="#4a2298", rot=0, col="#fff", mw=None):
    if mw: size = min(size, size * mw / (wide(s, size) + size * 1.1))
    w, h = wide(s, size) + size * 1.1, size * 1.62; b = R(-w / 2, -h / 2, w, h, h * .3)
    return g(L(b, "#fff", size * .5) + g(F(R(-w / 2 - size * .13, -h / 2 - size * .13, w + size * .26, h + size * .42, h * .35), INK)) + S(b, c, None, 0, (0, -size * .13), dark(c, .7), inner=F(R(-w / 2 + h * .2, -h / 2 + size * .1, w - h * .4, size * .13, 8), "#fff", .5)) + T(0, size * .36, s, size, col, sw=size * .2), x, y, 1, rot)
def brand(x, y, w, rot=-3): return logo(x, y, w / 940, rot)


# ------------------------------------------------------------------ units and reels
def hero(n, x, y, k, p=None, flip=False, rot=0, light=None, **o):
    s = unit(n, p, x, y, k, flip, rot, **o); return (halo(x, y - 80 * k, 150 * k, light) if light else "") + s
def fly(l=0, **k): return Pose(**{**dict(lean=l, eye="mad", mouth=1, lag=-14, R=(8, -44, 6), L=(-8, -30, -10), fL=(-12, -10, 40), fR=(14, -16, -30)), **k})
def scared(l=0, **k): return Pose(**{**dict(lean=l, eye="wow", mouth=1, lag=-10, R=(4, -50, 12), L=(-4, -50, -12), sx=.97, sy=1.05), **k})
def proud(l=0, **k): return Pose(**{**dict(lean=l, eye="mad", mouth=.8, lag=6, sx=.98, sy=1.03), **k})
def boss(n, key, x, y, k, flip=False, **o): u = foes.H["mon_" + n if "mon_" + n in foes.H else n]; return g(draw(u, replace(foes.skill_clip(u)[key], **o)), x, y, k, 0, flip)
def head_unit(n):
    u = heroes.H[n + "_f1"]; u = u.get("ui", u); return {**{k: v for k, v in u.items() if k not in ("R", "L", "hc", "over", "tail", "feet")}, "noshadow": 1, "behind": u.get("bustback"), "under": None}
HEAD = {}
def measure():
    """where every head really is, so that it sits in the middle of its cell like in the game (build_units.symbol)"""
    for n, im in zip(ALL, render([(g(draw(head_unit(n), Pose()), 200, 300, 1), 400, 340) for n in ALL])): b = im.getbbox(); HEAD[n] = (b[0] - 200, b[1] - 300, b[2] - 200, b[3] - 300)
def face_(n, size=42):
    if n == "joker": return g(Q.JOKERFACE("n", True), 0, 4, size / 160)
    l, t, r, b = HEAD[n]; k = min(size / (b - t), size / 2 / max(-l + 3, r - 3) * 1.12); return g(draw(head_unit(n), Pose()), -3 * k, -(t + b) / 2 * k, k)
def cell_(c, edge): return F(R(.8, .8, 46.4, 46.4, 7), dark(c, .62)) + F(R(2.2, 2.2, 43.6, 43.6, 6), edge) + F(R(3.8, 3.8, 40.4, 38.6, 5), c) + F(E(24, 23, 15.5), lite(c, .5), .75)
def reels(rows, x, y, w, win=(), dim=False, over="", star_=True, blurred=()):
    """the slot frame of the game, w wide, middle at (x, y); rows of any number. win: cells that shine"""
    nr, nc = len(rows), len(rows[0]); WW, HH = 40 + 50 * nc, 40 + 50 * nr; k = w / WW
    ring = lambda d0, r0, d1, r1, c: f'<path fill-rule="evenodd" fill="{c}" d="{R(d0, d0, WW - 2 * d0, HH - 2 * d0, r0)} {R(d1, d1, WW - 2 * d1, HH - 2 * d1, r1)}"/>'
    s = F(R(4, 5, WW - 8, HH - 1, 15), "#12062e", .35) + F(R(16, 16, WW - 32, HH - 32, 6), "#1d2146")
    for j, row in enumerate(rows):
        for i, n in enumerate(row):
            hit = (j, i) in win; c = cell_("#ffe15a", "#fffbd8") if hit else cell_("#fff0cf", "#ffffff"); q = g(c, 20 + 50 * i + 1, 20 + 50 * j + 1)
            if n: q += g(('<filter id="spin" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="0.3 7"/></filter><g filter="url(#spin)">' + face_(n, 44) + "</g>") if (j, i) in blurred else face_(n, 45 if hit else 40), 45 + 50 * i, 45 + 50 * j)
            s += q + (F(R(21 + 50 * i, 21 + 50 * j, 48, 48, 7), "#1d1448", .42) if dim and not hit else "")
    s += clip(R(18, 18, WW - 36, HH - 36, 7), F(R(18, 18, WW - 36, 6, 0), "#0d1030", .45)) + ring(1, 15, 20, 8, INK) + ring(3.6, 13, 17.6, 9, "#e2303c") + ring(3.6, 13, 6.4, 11, "#ff8a7a") + ring(15.4, 9, 18, 8, GOLD)
    nx, ny = round((WW - 54) / 17), round((HH - 54) / 17); pts = [(27 + (WW - 54) * a / nx, q) for a in range(nx + 1) for q in (10.6, HH - 10.6)] + [(q, 27 + (HH - 54) * a / ny) for a in range(ny + 1) for q in (10.6, WW - 10.6)]
    s += "".join(F(E(a, b, 6.2), "#ffe173", .28) + F(E(a, b, 3.9), GOLD_D) + F(E(a, b, 2.8), ("#fffbe0", "#ffcf3f")[(i // 2) % 2]) + F(E(a - .8, b - .9, .9), "#fff") for i, (a, b) in enumerate(pts))
    if star_: s += S(star(5, 17, 8, cx=WW / 2, cy=11), GOLD, GOLD_D, 3, (-2, -2.6))
    if win and len({j for j, _ in win}) == 1 and len(win) == nc: yy = 45 + 50 * win[0][0]; s += L(R(19.5, yy - 25.5, WW - 39, 51, 8), "#fff", 6.5) + L(R(19.5, yy - 25.5, WW - 39, 51, 8), "#ff9f22", 3)
    return g(s + over, x - WW * k / 2, y - HH * k / 2, k)
def cell_at(x, y, w, nr, nc, j, i): k = w / (40 + 50 * nc); return x - w / 2 + (45 + 50 * i) * k, y - (40 + 50 * nr) * k / 2 + (45 + 50 * j) * k
def lever_(x, y, k): return g(lever_big().replace("#ffd23f", "#ff4a4a").replace("#e2952a", "#c4232c"), x, y, k)
def fire(x0, y0, x1, y1, w0, w1, seed=3, n=30):
    """a stream of fire, one piece: outlines first, then the colours"""
    r = random.Random(seed); b = []; L_ = math.dist((x0, y0), (x1, y1)); ux, uy = (x1 - x0) / L_, (y1 - y0) / L_
    for i in range(n): t = i / (n - 1); z = w0 + (w1 - w0) * t; q = r.uniform(-.55, .55) * z; b.append((x0 + ux * L_ * t - uy * q, y0 + uy * L_ * t + ux * q, z * r.uniform(.72, 1), t))
    s = "".join(L(cloud(z, z * .92, 8, x, y), "#7a1a0c", 26) for x, y, z, t in b)
    for c, m, till in (("#f0451c", 1, 1), ("#ff8a2b", .82, 1), ("#ffc23d", .6, .97), ("#fff3b0", .34, .9)): s += "".join(F(cloud(z * m, z * m * .92, 8, x - ux * z * (1 - m) * .5, y - uy * z * (1 - m) * .5), c) for x, y, z, t in b if t <= till)
    return s
def flames(x, y, w, h, n=5, seed=1):
    r = random.Random(seed); return "".join(g(heroes.flame("#ff8a2b", "#ffe173", "#7a1a0c", r.uniform(.8, 1.2)), x + w * (i + .5) / n, y, h / 60 * r.uniform(.8, 1.2)) for i in range(n))


# ------------------------------------------------------------------ 1. the machine: three in a row and heroes jump out
def summon(W, H, m):
    gx, gy, gw = dict([("9x16", (518, 1290, 680)), ("4x5", (540, 985, 600)), ("1x1", (540, 805, 470)), ("land", (1330, 665, 560))])[m]
    cx, cy, k = dict([("9x16", (530, 1005, 2.2)), ("4x5", (540, 765, 2.12)), ("1x1", (540, 632, 1.8)), ("land", (1330, 470, 2.1))])[m]
    s = rays(gx, gy - gw * .3, W, H, "#4a1fa8", "#6a35d4", 20) + halo(gx, gy - gw * .55, max(W, H) * .62, "#ff6ad0", .75) + halo(gx, gy - gw * .5, gw * .95, "#ffe173", .95) + beams(gx, gy - gw * .42, gw * 1.6, "#fff6c0", 16, .8)
    s += S(C((-200, gy + gw * .47), (gx, gy + gw * .4), (W + 200, gy + gw * .47), (W + 200, H + 300), (-200, H + 300), t=.5), "#3a1a88", "#1c0c48", 12, (0, 16), "#7a50e0")
    b = gw / 2; s += F(E(gx, gy + b + gw * .1, gw * .72, gw * .07), "#12062e", .5)
    s += confetti(W, H, 44, 5, .02, .8)
    # the cabinet behind the frame
    s += S(R(gx - b * 1.2, gy + b * .82, b * 2.4, b * .36, 40), "#8f1c2c", INK, 16, (0, -14)) + S(C((gx - b * 1.08, gy + b), (gx - b * 1.12, gy - b * .8), (gx - b * .7, gy - b * 1.3), (gx, gy - b * 1.42), (gx + b * .7, gy - b * 1.3), (gx + b * 1.12, gy - b * .8), (gx + b * 1.08, gy + b), t=.6), "#e2303c", INK, 18, (-18, -10))
    s += lever_(gx + b * 1.14, gy + b * .62, gw / 640)
    # light that comes out of the winning row
    s += reels([["bow", "mage", "axe"], ["knight"] * 3, ["blade", "axe", "mage"]], gx, gy, gw, [(1, 0), (1, 1), (1, 2)], True)
    y = cell_at(gx, gy, gw, 3, 3, 1, 1)[1]; s += halo(gx, y, gw * .75, "#fff0a0", .22, gw * .2) + stars([(gx - b * .8, y - gw * .15, gw * .06), (gx + b * .8, y + gw * .14, gw * .07), (gx + b * .3, y - gw * .16, gw * .035)], "#fff")
    r = k / 2.9; q = lambda n, dx, dy, kk, l, flip=False, **o: hero(n, cx + dx * r, cy + dy * r, kk * r, fly(l, **o), flip)
    s += q("blade_f1", -330, -335, 1.9, 12, True) + q("bow_f1", 390, -270, 1.85, 10, R=(6, -8, -10)) + q("mage_f1", -350, 40, 2.15, -9, True, R=(20, -4, 34) if m in ("1x1", "land") else (8, -26, 12)) + q("axe_f1", 350, 45, 2.15, 11, R=(4, -36, 0))
    s += halo(cx, cy + 25 * r, 190 * r, "#fff6c0", .95, 60 * r) + q("knight_f1", -10, 0, 2.9, 6, R=(10, -46, 14), L=(-6, -14, 0))
    s += vignette(W, H)
    a, c = TXT["summon"]
    if m == "9x16": return s + two(a, c, 540, 380, 120, 130) + brand(540, 1775, 330)
    if m == "4x5": return s + two(a, c, 540, 118, 112, 124) + corner(235, H)
    if m == "1x1": return s + two(a, c, 540, 100, 96, 112) + corner(235, H)
    return s + brand(440, 250, 470) + title("MATCH 3.", 440, 600, 142, WHITES, "#3a4f9a", -3) + title("SUMMON", 440, 748, 146, rot=-3) + title("A HERO!", 440, 900, 146, rot=-3)


# ------------------------------------------------------------------ 2. the near miss: one nudge and the wizard comes
def arrow_btn(on=True): c = "#5bc93f" if on else "#3f9bf5"; return F(R(-62, -28, 124, 64, 18), INK) + F(R(-54, -20, 108, 48, 13), dark(c, .66)) + F(R(-54, -20, 108, 40, 13), c) + F(R(-44, -15, 88, 7, 3), lite(c, .6)) + S(P((-20, -34), (20, -34), (20, -6), (44, -6), (0, 34), (-44, -6), (-20, -6)), "#fff", INK, 9, (0, -5), "#c9d6f2")
def nudge(W, H, m):
    gx, gy, gw, fy = {"9x16": (540, 1330, 640, 960), "4x5": (540, 925, 490, 630), "1x1": (735, 716, 400, 480), "land": (1480, 490, 640, 0)}[m]; land = m == "land"
    fw = 1050 if land else W; k = fw / 1080; wy = (H - 235) if land else fy - 150 * k
    clipf = R(0, 0, fw, H if land else fy, 0); f = g(BG.field("meadow"), 0, wy - 1950 * k, k)
    bx = fw * .5; by, bk = {"9x16": (775, 1.12), "4x5": (492, .9), "1x1": (372, .68), "land": (610, 1.22)}[m]; u = bk / 1.2
    f += halo(bx, by - 180 * bk, 420 * bk, "#ff4a3a", .55)
    mob = lambda n, x, y, kk, flip=False: unit(n, Pose(eye="mad", mouth=1, lean=-4), bx + x * u, by + y * u, kk * u, flip)
    v = 1 if land else .76; f += mob("thorn_archer", -330 * v, -150, .95) + mob("thorn_archer", 330 * v, -155, .95, True) + mob("thorn_shroom", -400 * v, -15, 1.05) + mob("thorn_shroom", 400 * v, -10, 1.05, True) + boss("thorn_boar", 0, bx, by, bk)
    f += mob("thorn_goblin", -270, 35, 1.05) + mob("thorn_briar", 285, 45, 1.05, True) + mob("thorn_goblin", 105, 60, 1.05, True) + mob("thorn_sentry", -100, 65, 1.05)
    f += g(BG.wall("meadow"), 0, wy, k, sy=k)
    hx = {"land": .23, "9x16": .165}.get(m, .135); kk = {"9x16": 1.3, "4x5": 1.05, "1x1": .88, "land": 1.35}[m]; f += hero("knight_f1", fw * hx, wy + 50 * k, kk, scared(-6)) + hero("bow_f1", fw * (1 - hx), wy + 50 * k, kk, scared(6, R=(6, -10, -14)))
    f += sweat(fw * hx - 80 * kk, wy - 130 * kk, kk * .9, -50) + sweat(fw * hx + 84 * kk, wy - 150 * kk, kk * .8, 45) + sweat(fw * (1 - hx) - 84 * kk, wy - 150 * kk, kk * .8, -45) + sweat(fw * (1 - hx) + 84 * kk, wy - 130 * kk, kk * .9, 50)
    s = clip(clipf, f)
    if land: s += F(R(fw, 0, W, H, 0), "#5b3fb0") + clip(R(fw, 0, W, H, 0), g(BG.slotbg(), W + 40, -30, 1.2, 90)) + F(R(fw + 70, 0, W, H, 0), "#4a2fa0", .6) + clip(R(fw + 50, 0, W, H, 0), halo(gx, gy, gw * .95, "#c58aff", .6))
    else: s += clip(R(0, fy, W, H, 0), F(R(0, fy, W, H, 0), "#5b3fb0") + g(BG.slotbg(), 0, fy, W / 1080, sy=1.3) + F(R(0, fy + 60, W, H, 0), "#4a2fa0", .45) + halo(gx, gy, gw * .95, "#c58aff", .6)) + F(R(0, fy, W, 0, 0), INK)
    rows = [["axe", "knight", "mage"], ["mage", "mage", None], ["knight", "blade", "axe"]]; c0, c1, c2 = (cell_at(gx, gy, gw, 3, 3, 1, i) for i in range(3)); t = cell_at(gx, gy, gw, 3, 3, 0, 2); q = gw / 190
    s += reels(rows, gx, gy, gw, [(1, 0), (1, 1), (0, 2)], True)
    # the way down for the third one
    s += L(R(c2[0] - 24 * q, c2[1] - 24 * q, 48 * q, 48 * q, 7 * q), INK, 5.4 * q) + f'<path d="{R(c2[0] - 24 * q, c2[1] - 24 * q, 48 * q, 48 * q, 7 * q)}" fill="none" stroke="#8dff6a" stroke-width="{2.8 * q:.1f}" stroke-dasharray="{8 * q:.0f} {5 * q:.0f}"/>'
    s += g(S(P((-13, -20), (13, -20), (13, 2), (27, 2), (0, 27), (-27, 2), (-13, 2)), "#8dff6a", "#14432b", 7, (-3, -4)), c2[0], c2[1] + 1 * q, q * .82)
    ay = gy + gw / 2 + 19 * q
    for i, c in enumerate((c0, c1, c2)): s += (halo(c[0], ay, 40 * q, "#8dff6a", .95) if i == 2 else "") + g(arrow_btn(i == 2), c[0], ay, q * (.5 if i == 2 else .36), op=None if i == 2 else .6)
    s += g("".join(L(d, "#fff", 10) for d in ("M-60,-20 L-88,-34", "M-28,-48 L-40,-76", "M62,-20 L88,-34")), c2[0], ay, q * .38) + g(Q.I["hand"], c2[0] + 19 * q, ay + 33 * q, q * .56, -22)
    s += vignette(W, H, a=.45); a, b = TXT["nudge"]
    if m == "9x16": return s + title(a, 540, 330, 172, mw=1000, rot=-3) + tag(b, 540, fy + 12, 56, "#2f8df0", -2) + corner(270, H)
    if m == "4x5": return s + title(a, 540, 142, 150, mw=1000, rot=-3) + tag(b, 540, fy + 8, 46, "#2f8df0", -2) + corner(220, H)
    if m == "1x1": return s + title(a, 540, 122, 126, rot=-3) + tag("1 TAP =", 255, 640, 60, "#2f8df0", -3) + tag("1 WIZARD", 255, 748, 60, "#2f8df0", -3) + brand(255, 935, 300)
    return s + title(a, 525, 165, 170, rot=-3) + tag(b, 1480, 92, 56, "#2f8df0", -2) + corner(250, H)


# ------------------------------------------------------------------ 3. one hero, four forms
def evolve(W, H, m):
    bg = (("#6f86a8", "#8499b8"), ("#2f7fe0", "#4a97f2"), ("#c42840", "#dc3f52")); lv = ("LV 1", "LV 5", "LV 10")
    a, b = TXT["evolve"]
    if m == "land": x0, y0, y1, big, kf, ks = 0, 0, H, (1420, 850, 2.95), 900, 1.4
    else: x0, (y0, y1, big, ks) = 0, {"9x16": (535, 860, (540, 1565, 2.6), 1.25), "4x5": (305, 625, (540, 1215, 2.25), 1.22), "1x1": (0, 370, (745, 965, 2.15), 1.35)}[m]; kf = W
    X, Y, K_ = big; s = rays(X, Y - 90 * K_, W, H, "#f08a1a", "#ffab2e", 20) + halo(X, Y - 90 * K_, 230 * K_, "#fff6c0", 1) + beams(X, Y - 90 * K_, 330 * K_, "#ffffff", 18, .9)
    s += confetti(W, H, 34, 8, .3, 1, ("#fff6c0", "#ffffff", "#6fd0ff")); n = 3; pw = kf / n; sl = 46
    for i in reversed(range(n)):
        l, r = (-80 if i == 0 else i * pw), (i + 1) * pw + (0 if i < 2 or m == "land" else 120); d = P((l + sl, y0 - 5), (r + sl, y0 - 5), (r - sl, y1), (l - sl if i else -80, y1)); cx, fy = i * pw + pw / 2 + ((0 if i else -4) if m != "land" else 34 - i * 6), y1 - (62 if m != "land" else 300)
        s += L(d, INK, 34) + clip(d, F(R(-100, y0 - 10, W + 200, y1 - y0 + 20, 0), bg[i][0]) + "".join(F(P((cx, fy - 80 * ks), (cx + 1200 * math.cos(q * .5236), fy - 80 * ks + 1200 * math.sin(q * .5236)), (cx + 1200 * math.cos((q + .5) * .5236), fy - 80 * ks + 1200 * math.sin((q + .5) * .5236))), bg[i][1]) for q in range(12)) + halo(cx, fy - 80 * ks, 150 * ks, "#fff", .55)) + L(d, "#fff", 11)
        s += F(E(cx, fy, 62 * ks, 15 * ks), INK, .35) + hero(f"knight_f{i + 1}", cx, fy, ks * (1, 1.06, 1.12)[i], (scared(-3, mouth=.6), Pose(eye="mad", R=(4, -10, 6)), proud(3, R=(8, -30, 4)))[i])
        s += tag(lv[i], cx - (18 if m != "land" else 40), y1 - (14 if m != "land" else 190), 42 if m != "land" else 60, ("#5b6f92", "#2468c4", "#b01e36")[i], -3)
    # the last form in all its glory
    wing = Pose(eye="mad", mouth=1, lean=4, lag=-8, wing=1, R=(12, -58, 10), L=(-10, -2, 0), sx=.98, sy=1.04, fL=(-8, 0, 0), fR=(8, 0, 0))
    s += F(E(X, Y + 5, 75 * K_, 15 * K_), "#7a3208", .45) + halo(X + 66 * K_, Y - 190 * K_, 90 * K_, "#fff", .9) + hero("knight_f4", X - 8 * K_, Y, K_, wing)
    s += stars([(X - 105 * K_, Y - 170 * K_, 11 * K_), (X + 125 * K_, Y - 60 * K_, 9 * K_), (X + 108 * K_, Y - 188 * K_, 15 * K_), (X - 120 * K_, Y - 40 * K_, 7 * K_)], "#fff") 
    s += vignette(W, H, "#5a1a00", .5); lt = lambda x, y, z, r=-4: tag("LV 15", x, y, z, "#e8590c", r)
    if m == "9x16": return s + two(a, b, 540, 350, 112, 134) + lt(540, 1585, 78) + brand(540, 1770, 290)
    if m == "4x5": return s + two(a, b, 540, 116, 104, 128) + lt(540, 1235, 66) + corner(235, H)
    if m == "1x1": return s + two("FROM", "SQUIRE", 235, 495, 76, 98, WHITES, "#3a4f9a", WHITES, "#3a4f9a", -4, 390) + two("TO", "LEGEND", 240, 715, 76, 108, GOLDS, "#8a3a08", rot=-4, mw=420) + lt(745, 1005, 62) + corner(240, H)
    return s + two(a, b, 445, 125, 108, 126, mw=800) + lt(1420, 905, 80) + corner(240, H, W)


# ------------------------------------------------------------------ 4. the dragon and the last spin
def dragon(W, H, m):
    dx, dy, dk = {"9x16": (540, 1040, 1.85), "4x5": (540, 755, 1.6), "1x1": (540, 590, 1.25), "land": (1330, 600, 1.4)}[m]; hx, hy, hk = {"9x16": (540, 1465, 2.1), "4x5": (540, 1110, 1.7), "1x1": (540, 880, 1.36), "land": (1330, 960, 1.65)}[m]
    s = rays(dx, dy - 130 * dk, W, H, "#4a0f3a", "#661648", 20) + halo(dx, dy - 130 * dk, 620 * dk, "#ff3a1a", .85) + halo(dx, dy - 100 * dk, 330 * dk, "#ffc23d", .9)
    r = random.Random(4); g0 = dy - 10 * dk
    s += "".join(S(P((x - w, g0 + 60), (x - w * .3, g0 - h), (x + w * .2, g0 - h * .8), (x + w, g0 + 60)), "#4a1238", "#24061f", 9, (-14, 0), "#380c2c") for x, w, h in [(dx + d * dk, 95 * dk, h * dk) for d, h in ((-300, 260), (300, 280), (-430, 330), (440, 340), (-600, 260), (610, 250), (-760, 330))])
    s += S(C((-200, g0 + 20), (W * .3, g0 - 14), (W * .7, g0 - 14), (W + 200, g0 + 20), (W + 200, H + 400), (-200, H + 400), t=.5), "#a8452e", "#4a1210", 11, (0, 14), "#e07a48") + halo(hx, hy - 60 * hk, 420 * hk, "#ffb03f", .85, 230 * hk)
    s += "".join(g(rock("#7a2f28"), x, y, k) for x, y, k in ((60, g0 + 90, 1.3), (W - 60, g0 + 80, 1.3), (30, hy + 40, 1.6), (W - 30, hy + 60, 1.7)))
    s += "".join(F(E(r.uniform(0, W), r.uniform(0, H), r.uniform(4, 12)), r.choice(["#ffd23f", "#ff8a2b", "#fff0a0"]), .9) for _ in range(60))
    s += boss("rock_cinderjaw", 5, dx, dy, dk)
    # fire down to the shield, there it splits
    mx, my = dx, dy - 62 * dk; tx, ty = hx + 6 * hk, hy - 205 * hk
    s += halo(mx, my, 150 * dk, "#fff3b0", .8) + fire(mx, my, tx, ty + 6 * hk, 34 * dk, 60 * hk, 3, 26)
    s += "".join(fire(tx + q * 34 * hk, ty + 2 * hk, tx + q * 190 * hk, ty + 88 * hk, 38 * hk, 24 * hk, 5 + q, 14) for q in (-1, 1)) + halo(tx, ty + 10 * hk, 120 * hk, "#fffbe0", .9)
    # the team behind the shield
    t = lambda n, x, y, k, l, flip=False, **o: hero(n, hx + x * hk, hy + y * hk, k * hk, scared(l, **o), flip)
    s += t("mage_f1", -108, 8, .82, -6, True, R=(4, -20, 10)) + t("axe_f1", 112, 8, .82, 6, R=(4, -20, 10)) + F(E(hx, hy + 4 * hk, 62 * hk, 13 * hk), INK, .35)
    s += hero("knight_f1", hx, hy, hk, Pose(eye="mad", mouth=1, lean=-2, sx=1.05, sy=.95, lag=10, R=(8, 6, 40), L=(63, -140, 0), big=1.55, fL=(-10, 0, 0), fR=(10, 0, 0)), R=None)
    s += stars([(tx - 50 * hk, ty + 10 * hk, 16 * hk), (tx + 56 * hk, ty - 4 * hk, 20 * hk), (tx, ty + 34 * hk, 12 * hk)], "#fff") + "".join(sweat(hx + x * hk, hy + y * hk, k * hk * .55, q) for x, y, k, q in ((-175, -120, 1, -60), (-165, -88, .8, -75), (180, -110, 1, 55), (172, -80, .8, 70)))
    s += vignette(W, H, "#1c0420", .75)
    def strip(x, y, w): return halo(x, y, w * .7, "#ffe173", .7, w * .34) + reels([["knight", "knight", "mage"]], x, y, w, [(0, 0), (0, 1)], blurred=[(0, 2)], star_=False) + T(*[v + o for v, o in zip(cell_at(x, y, w, 1, 3, 0, 2), (0, w * .062))], "?", w * .19, "#ffe173", sw=w * .04)
    a, b = TXT["dragon"]
    if m == "9x16": return s + title(a, 540, 340, 160, mw=1010, rot=-3) + strip(540, 1610, 560) + brand(540, 1800, 250)
    if m == "4x5": return s + title(a, 540, 138, 146, mw=1010, rot=-3) + strip(540, 1240, 440) + corner(225, H)
    if m == "1x1": return s + title(a, 540, 122, 132, mw=1000, rot=-3) + strip(540, 988, 370) + corner(225, H)
    return s + title("1 SPIN", 440, 200, 188, rot=-4) + title("LEFT...", 440, 388, 180, WHITES, "#3a4f9a", -4) + strip(440, 590, 600) + brand(440, 845, 330)


# ------------------------------------------------------------------ 5. everybody on the reels
def squad(W, H, m):
    col = dict(blade=("#6a35c0", "#8a55e0"), axe=("#c8472c", "#e8694a"), heal=("#e0a020", "#ffc84a"), mage=("#1f6fd8", "#4a9af5"), necro=("#157a58", "#2aa87c"), hook=("#138a98", "#30b4c0"), luck=("#a83a8a", "#d05cb0"), bow=("#3f9438", "#66bc52"), knight=("#e87a18", "#ffa63a"), tink=("#b8642a", "#dc8a48"))
    if m == "land": order, nc, (gx, gy, gw) = ["blade_f3", "axe_f3", "mage_f3", "necro_f4", "luck_f4", "bow_f3", "knight_f4", "hook_f3"], 4, (1215, 502, 1330)
    else: order, nc, (gx, gy, gw) = ["blade_f3", "axe_f3", "mage_f3", "necro_f4", "knight_f4", "luck_f4", "bow_f3", "hook_f3", "heal_f4"], 3, {"9x16": (540, 1070, 980), "4x5": (540, 795, 930), "1x1": (540, 610, 850)}[m]
    nr = len(order) // nc; s = rays(gx, gy, W, H, "#3a1a9a", "#5a30c8", 20) + halo(gx, gy, gw * .95, "#ff7ad8", .8) + beams(gx, gy, gw * 1.15, "#ffffff", 20, .55)
    s += confetti(W, H, 44, 12) + reels([[None] * nc for _ in range(nr)], gx, gy, gw, star_=m != "land"); q = gw / (40 + 50 * nc); top = ""
    ps = dict(blade_f3=Pose(eye="mad", lean=8, R=(6, -26, 20), lag=-10), axe_f3=Pose(eye="mad", mouth=1, R=(0, -30, -4), lean=-3), mage_f3=Pose(eye="mad", mouth=.8, R=(2, -16, 6), L=(-2, -10, 0)), necro_f4=Pose(eye="mad", R=(4, -20, -4), L=(-4, -14, 0)), luck_f4=Pose(eye="mad", mouth=1, lean=5, R=(4, -20, 0), L=(-4, -26, 0)), bow_f3=Pose(eye="mad", mouth=.6, lean=-4, R=(6, -8, -8)), hook_f3=Pose(eye="mad", mouth=1, R=(0, -20, 0)), heal_f4=Pose(eye="joy", mouth=.8, R=(4, -20, 0), L=(-4, -20, 0), wing=1), knight_f4=Pose(eye="mad", mouth=1, lean=4, wing=1, R=(10, -46, 6), L=(-6, -4, 0)))
    for z in (0, 1):
        for i, n in enumerate(order):
            star_one = n == "knight_f4"
            if star_one != bool(z): continue
            x, y = cell_at(gx, gy, gw, nr, nc, i // nc, i % nc); c = col[n[:-3]]; h = 24 * q; box = R(x - h + q, y - h + q, 2 * h - 2 * q, 2 * h - 2 * q, 6 * q)
            s += F(R(x - h, y - h, 2 * h, 2 * h, 7 * q), INK) + clip(box, F(box, c[0]) + "".join(F(P((x, y), (x + 60 * q * math.cos(a * .6283), y + 60 * q * math.sin(a * .6283)), (x + 60 * q * math.cos((a + .5) * .6283), y + 60 * q * math.sin((a + .5) * .6283))), c[1]) for a in range(10)) + halo(x, y, 24 * q, "#fff", .75)) + L(box, "#fff", 1.3 * q)
            k = q * (.248 if star_one else .21); fy = y + (25 if star_one else 21.5) * q; top += (halo(x, y, 42 * q, "#fff6c0", .9) if star_one else "") + F(E(x, fy, 58 * k, 13 * k), INK, .35) + hero(n, x - (1.5 if star_one else 2) * q, fy, k, ps[n])
    s += top + vignette(W, H, a=.5); a, b = TXT["squad"]
    if m == "9x16": return s + two(a, b, 540, 350, 122, 146) + brand(540, 1735, 340)
    if m == "4x5": return s + two(a, b, 540, 118, 108, 130) + brand(540, 1265, 235)
    if m == "1x1": return s + title("WHICH HERO ARE YOU?", 540, 122, 120, mw=1040, rot=-2) + corner(230, H)
    return s + title("WHICH", 285, 210, 122, WHITES, "#3a4f9a", -3) + title("HERO", 285, 350, 146, rot=-3) + title("ARE YOU?", 285, 486, 120, WHITES, "#3a4f9a", mw=480, rot=-3) + brand(285, 770, 400)


# ------------------------------------------------------------------ 6. before and after
def versus(W, H, m):
    tall = m in ("9x16", "4x5"); a, b = TXT["versus"]
    if tall:
        z = [(-60, H * .5), (W * .22, H * .455), (W * .38, H * .50), (W * .62, H * .44), (W * .78, H * .48), (W + 60, H * .425)]; A = P((-60, -60), (W + 60, -60), *z[::-1]); B = P(*z, (W + 60, H + 60), (-60, H + 60))
        c1, c2, k1, k2 = {"9x16": ((540, 775, 1.75), (540, 1490, 2.2), 1.45, .95), "4x5": ((540, 520, 1.45), (540, 1190, 1.9), 1.2, .8)}[m]
    else:
        z = [(W * .47, -60), (W * .405, H * .24), (W * .47, H * .36), (W * .39, H * .62), (W * .45, H * .74), (W * .38, H + 60)]; A = P((-60, -60), *z, (-60, H + 60)); B = P(*z, (W + 60, H + 60), (W + 60, -60))
        c1, c2, k1, k2 = {"1x1": ((225, 760, 1.35), (785, 830, 1.8), 1.05, .59), "land": ((390, 760, 1.75), (1385, 830, 2.4), 1.35, .95)}[m]
    x, y, k = c1; s1 = rays(x, y - 80 * k, W, H, "#3a4568", "#465379", 18) + halo(x, y - 80 * k, 330 * k, "#a8b8e8", .55) + S(C((-300, y - 20), (x, y - 50), (W + 300, y - 20), (W + 300, H + 300), (-300, H + 300), t=.5), "#4d5a80", "#232b45", 10, (0, 12), "#6d7ba6")
    mob = lambda n, dx, dy, kk, f=False, **o: unit(n, Pose(**{**dict(eye="mad", mouth=1, lean=-5), **o}), x + dx * k1 * (.72 if m == "1x1" else 1), y + dy * k1 * (1.5 if m == "1x1" and dy < 0 else 1), kk * k1, f)
    s1 += mob("howl_werewolf", -215, -70, 1.15) + mob("rock_geode", 235, -70, 1.05, True) + mob("howl_stump", 0, -150, 1.2) + F(R(-60, -60, W + 120, H + 120, 0), "#2a3355", .32) + mob("thorn_goblin", -240, 60, 1.25) + mob("band_barrel", 245, 65, 1.25, True) + F(E(x, y + 20 * k, 60 * k, 13 * k), INK, .4)
    s1 += hero("knight_f1", x, y + 20 * k, k, scared(0, L=(-4, -20, 0), R=(4, -34, 30))) + "".join(sweat(x + dx * k, y + dy * k, kk * k * .5, r) for dx, dy, kk, r in ((-82, -110, 1, -50), (-90, -78, .8, -70), (84, -120, 1, 45), (94, -86, .8, 65)))
    k3 = {"9x16": .98, "4x5": .98, "1x1": .63, "land": 1.12}[m]; x2, y2, q = c2; s2 = rays(x2, y2 - 100 * q, W, H, "#e8590c", "#ff8a1f", 22) + halo(x2, y2 - 100 * q, 380 * q, "#fff0a0", 1) + beams(x2, y2 - 100 * q, 480 * q, "#fff", 20, .75) + S(C((-300, y2 - 10), (x2, y2 - 45), (W + 300, y2 - 10), (W + 300, H + 400), (-300, H + 400), t=.5), "#ffb02e", "#8a3a08", 11, (0, 14), "#ffe173")
    h = lambda n, dx, dy, kk, p, f=False: F(E(x2 + dx * k3, y2 + dy * k2, 62 * kk * k2, 13 * kk * k2), "#7a2a08", .4) + hero(n, x2 + dx * k3, y2 + dy * k2, kk * k2, p, f)
    s2 += (h("bow_f4", -225, -215, 1.75, proud(-3, R=(6, -8, -8)), True) + h("necro_f4", 215, -215, 1.75, proud(3, R=(4, -26, 0))) if m == "1x1" else "") + h("mage_f4", -345, 60, 1.95, proud(-4, R=(2, -30, 0)), True) + h("axe_f4", 345, 60, 2.0, proud(4, R=(2, -30, -4)))
    s2 += h("knight_f4", -6, 100, 2.35, Pose(eye="mad", mouth=1, lean=4, wing=1, lag=-8, R=(12, -56, 10), L=(-8, -4, 0)))
    s = clip(A, s1) + clip(B, s2); d = "M" + " L".join(f"{p:.0f},{r:.0f}" for p, r in z); w = 1 if tall or m == "land" else .75; s += L(d, INK, 62 * w) + L(d, "#ffc21f", 38 * w) + L(d, "#fffbe0", 15 * w)
    s += stars([(x2 + 210 * k2, y2 - 380 * k2, 34), (x2 - 180 * k2, y2 - 330 * k2, 26), (x2 + 400 * k2, y2 - 200 * k2, 30)], "#fff") + vignette(W, H, a=.45); G = (("#eef3ff", .4), ("#b9c6e6", .74), ("#8493bd", 1))
    if m == "9x16": return s + title(a, 540, 345, 150, G, "#36415f", -3) + title(b, 540, 1050, 165, rot=-3) + brand(540, 1765, 290)
    if m == "4x5": return s + title(a, 540, 145, 135, G, "#36415f", -3) + title(b, 540, 770, 145, rot=-3) + corner(225, H)
    if m == "1x1": return s + title(a, 225, 150, 112, G, "#36415f", -4) + title(b, 765, 160, 120, mw=560, rot=-4) + corner(240, H)
    return s + title(a, 400, 180, 165, G, "#36415f", -4) + title(b, 1385, 195, 170, rot=-4) + brand(190, 880, 300)

SCENES = {"01_summon": summon, "02_nudge": nudge, "03_evolve": evolve, "04_dragon": dragon, "05_squad": squad, "06_versus": versus}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); fm = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SIZE); flt = sys.argv[3].split(",") if len(sys.argv) > 3 else [""]
    measure(); todo = [(n, m) for n in SCENES for m in fm if any(q in n for q in flt)]; cells = [(SCENES[n](*SIZE[m], m), *SIZE[m]) for n, m in todo]
    with ThreadPoolExecutor(6) as ex:
        for (n, m), (im,) in zip(todo, ex.map(lambda c: render([c]), cells)):
            im = im.convert("RGB"); w, h = SAVE.get(m, im.size); im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im; im.save(out / f"{n}_{m}_{w}x{h}.png"); print(n, m, flush=True)
