"""Concepts for the hero shard, the thing a hero needs to star up (it replaced the blue soul flame). The game uses C: icons.SHARD.
  A  crystal: a splinter of gem in the hero's colour with the head frozen inside
  B  broken card: a corner of the hero's portrait, gold rim on two sides, snapped on the others
  C  puzzle piece: the hero's face on a piece of a puzzle
  D  egg shell: heroes are eggs, so this one is still hatching
python shard_lab.py OUTDIR  -> hero_shard_options.png (the four next to the old one, with the STAR UP button) and all_heroes_true_size.png
"""
import sys
from rig import *
import icons as Q
from icons import head, emblem, rays

NAMES = "knight axe blade bow mage hook necro tink heal luck".split()
COL = {n: Q.HC["H_" + n.upper()] for n in NAMES}; COL[None] = "#5a6ee0"

def chip(x, y, r, c, rot=0): return g(S(P((-r, r * .5), (-r * .2, -r), (r, r * .1), (r * .1, r)), c, INK, 5, (-2, -3)), x, y, 1, rot)

# ------------------------------------------------------------------ A
def A(n):
    c = COL[n]; out = [(13, -49), (35, -25), (42, 8), (12, 48), (-16, 35), (-41, 9), (-35, -27), (-12, -31)]
    inn = [(10, -36), (25, -19), (31, 5), (8, 34), (-11, 25), (-30, 5), (-26, -18), (-7, -22)]
    tone = [lite(c, .35), dark(c, .9), dark(c, .6), dark(c, .5), dark(c, .7), lite(c, .2), lite(c, .55), lite(c, .8)]; q = lambda i: P(out[i], out[(i + 1) % 8], inn[(i + 1) % 8], inn[i])
    s = F(P(*out), c) + "".join(F(q(i), tone[i]) + L(q(i), tone[i], .8) for i in range(8)); win = P(*inn)
    s += clip(win, F(win, lite(c, .45)) + rays(c) + (head(n, 1, 1, .57) if n else emblem(0, 0, .8)) + F(P((-34, 0), (6, -40), (15, -40), (-34, 13)), "#fff", .32)) + L(win, lite(c, .8), 2.4)
    bit = lambda x, y, k, r: g(F(P((-7, 3), (1, -10), (8, 2), (0, 10)), dark(c, .75)) + F(P((-7, 3), (1, -10), (0, 10)), lite(c, .45)) + L(P((-7, 3), (1, -10), (8, 2), (0, 10)), INK, 5), x, y, k, r)
    return s + L(P(*out), INK, 6) + bit(38, 37, 1, 20) + bit(-34, 38, .72, -30) + spark(-31, -39, 11, "#fff")

# ------------------------------------------------------------------ B
def B(n):
    c = COL[n]; edge = [(43, -31), (33, -15), (41, -1), (27, 13), (30, 25), (14, 27), (3, 42), (-14, 33), (-26, 41), (-42, 35)]; e = " L".join(f"{x},{y}" for x, y in edge)
    d = f"M-34,-46 H36 Q44,-46 44,-38 L{e} V-38 Q-42,-46 -34,-46Z"
    s = g(F(d, dark(c, .5)) + L(d, INK, 6), 2, 3.4) + clip(d, F(d, c) + rays(c, -2, 0) + (head(n, -1, 0, .64) if n else emblem(-2, -4, 1.02)))
    rim = "M-37,60 V-34 Q-37,-41 -30,-41 H60"
    s += clip(d, L("M" + e, "#fff6df", 9.5) + L(rim, GOLD_D, 14) + L(rim, GOLD, 9) + L("M-39.5,60 V-34 Q-39.5,-43 -30,-43 H60", GOLD_L, 2.6))
    return s + L(d, INK, 6) + chip(39, 34, 9.5, lite(c, .2), 10) + chip(21, 45, 6.5, GOLD, 60)

# ------------------------------------------------------------------ D
def D(n):
    c = COL[n]; z = [(-40, 10), (-28, 19), (-17, 8), (-5, 20), (7, 9), (18, 20), (28, 8), (40, 13)]; zz = "M" + " L".join(f"{x},{y}" for x, y in z)
    d = zz + " C42,37 24,49 0,49 C-24,49 -42,37 -40,10Z"
    s = S("M-40,10 L-30,-3 L-18,6 L-4,-6 L10,4 L24,-5 L40,13 L30,30 H-30Z", dark(c, .5), INK, 6, (0, 0)) + (head(n, 0, -9, .5) if n else emblem(0, -10, .9))
    s += S(d, c, INK, 6, (-6, -6), inner="".join(F(E(x, y, r), lite(c, .5)) for x, y, r in ((-23, 31, 5), (24, 30, 4), (13, 42, 4), (-9, 42, 3))) + L(zz, "#fff8e4", 9))
    return g(s + L(zz, INK, 5) + (g(S(star(5, 10, 5), GOLD, GOLD_D, 3.4, (-1.5, -2)), 0, 34) if n else ""), 0, 9 if n != "necro" else 12, .82 if n != "necro" else .74)

SOUL = F(C((0, -48), (36, 0), (26, 40), (0, 48), (-26, 40), (-36, 0)), "#7fe9ff", .3) + S("M2,-46 C34,-12 40,42 0,43 C-40,42 -34,2 -20,-10 C-18,2 -10,4 -8,-4 C-6,-18 -10,-30 2,-46Z", "#55d0ff", "#10407c", 8, (-5, -6)) + F("M0,-4 C18,14 18,34 0,35 C-18,34 -16,16 0,-4Z", "#e4fbff") + F(E(-6, 22, 3, 5), "#10407c") + F(E(6, 22, 3, 5), "#10407c")
def NOW(n):
    """what the game had: the soul flame (40 px) with the slot symbol of the hero on top, as MetaArt drew it"""
    if not n: return g(SOUL, 0, 0, .93)
    im = ART / f"Slot/hero_{n}.png"; k = 100 / 84
    return g(SOUL, 0, 0, .93) + f'<image href="{im.as_uri()}" x="{-27 * k:.1f}" y="{(12 - 27) * k:.1f}" width="{54 * k:.1f}" height="{54 * k:.1f}"/>'
OPT = dict(NOW=NOW, A=A, B=B, C=Q.SHARD, D=D)
LABEL = dict(NOW="NOW", A="A  CRYSTAL", B="B  BROKEN CARD", C="C  PUZZLE", D="D  EGG SHELL")

def star_button(f, n, text):
    """the STAR UP button at the size it has on a phone 1080 wide: 176 x 62 logical pixels, icon of 84 as in MetaArt.ShardChip"""
    c = "#ffb52e"; w, h = 176, 62; rr = lambda x, y, w, h, r, c: F(R(x, y, w, h, r), c)
    b = rr(0, 0, w, h, 10, INK) + rr(2.6, 2.6, w - 5.2, h - 5.2, 7.6, dark(c, .66)) + rr(2.6, 2.6, w - 5.2, h - 9.6, 7.6, c) + rr(5.4, 4.8, w - 10.8, 3, 1.5, lite(c, .6))
    return g(b, 0, 0, 3) + T(264, 76, "STAR UP", 56, sw=13) + g(f(n), 218, 134, .84) + T(268, 150, text, 44, anchor="start", sw=11)

BG = "#3a468c"
ROWS = [("NOW", "HIỆN TẠI", "Ngọn lửa Soul, mọi hero cùng màu xanh"), ("A", "A. PHA LÊ VỠ", "Mảnh đá quý màu của hero, mặt nằm bên trong"), ("B", "B. THẺ BÀI VỠ", "Góc thẻ chân dung viền vàng bị vỡ"),
        ("C", "C. MẢNH GHÉP", "Mảnh puzzle, ghép đủ thì lên sao"), ("D", "D. VỎ TRỨNG", "Hero là quả trứng, đang nở ra")]
SHOW = ["knight", "blade", "hook", "necro", "tink", "heal"]
def V(x, y, t, size, fill, anchor="middle", sw=0): return f'<text x="{x}" y="{y}" font-family="Segoe UI" font-weight="800" font-size="{size}" text-anchor="{anchor}" fill="{fill}">{t}</text>'     # the game's font has no Vietnamese
def sheet():
    W, RH, TOP = 2060, 270, 70; s = F(R(0, 0, W, TOP + RH * len(ROWS), 0), BG)
    s += V(1340, 46, "Bản chung", 26, "#c9d3ff", sw=6) + V(1756, 46, "Cỡ thật trên máy 1080px", 26, "#c9d3ff", sw=6)
    for i, (k, t, sub) in enumerate(ROWS):
        y = TOP + i * RH
        if i % 2 == 0: s += F(R(0, y, W, RH, 0), "#333e80")
        s += V(28, y + 42, t, 32, GOLD if k != "NOW" else "#ffffff", anchor="start", sw=8) + V(330, y + 41, sub, 21, "#dbe2ff", anchor="start", sw=5)
        for j, n in enumerate(SHOW + [None]): s += g(OPT[k](n), 122 + j * 203, y + 158, 1.78)
        s += star_button(OPT[k], "blade", "2/2").join((f'<g transform="translate(1492 {y + 42})">', "</g>"))
    return s, W, TOP + RH * len(ROWS)
def strip():
    """every hero at the size of the button, 84 px"""
    s = F(R(0, 0, 1240, 520, 0), BG)
    for i, k in enumerate(OPT): s += T(20, i * 104 + 62, "NOW" if k == "NOW" else k, 28, GOLD, anchor="start", sw=7) + "".join(g(OPT[k](n), 150 + j * 100, i * 104 + 52, .84) for j, n in enumerate(NAMES + [None]))
    return s, 1240, 520

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    a, b = render([sheet(), strip()]); a.convert("RGB").save(out / "hero_shard_options.png"); b.convert("RGB").save(out / "all_heroes_true_size.png")
