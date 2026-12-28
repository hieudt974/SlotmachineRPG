"""The Joker's mask and his bar: the reel symbol, the bar and everything of the show when he jumps into the machine.
python build_joker.py [sheet OUT.png]     Art/Joker/joker.png (one atlas), Art/joker.json, Art/UI/slot_mask.png, 5 s
JokerBar.cs and JokerShow.cs draw them; the concept page (jokermask_lab.py) uses the same drawings."""
import json, sys
from PIL import Image
import icons as Q
from kit import *

def cap(x0, y0, x1, y1, w):
    """a finger: a line with round ends as a closed path"""
    a = math.atan2(y1 - y0, x1 - x0); s, c = math.sin(a) * w / 2, math.cos(a) * w / 2; r = w / 2
    return f"M{x0 + s:.1f},{y0 - c:.1f} L{x1 + s:.1f},{y1 - c:.1f} A{r},{r} 0 0 1 {x1 - s:.1f},{y1 + c:.1f} L{x0 - s:.1f},{y0 + c:.1f} A{r},{r} 0 0 1 {x0 + s:.1f},{y0 - c:.1f}Z"

def mask():
    """the empty face of the Joker: half white, half purple, black holes for eyes, two ribbons. No hat, or it reads as the wild Joker"""
    rib = lambda c: S(C((-6, -6), (-34, -20), (-62, -10), (-50, 2), (-64, 18), (-34, 10), (-6, 8)), c, RED_D, 7, (-3, -4))
    s = g(rib("#ff4f7d"), -38, -14, .82, 14) + g(rib("#ff4f7d"), 38, -14, .82, -14, True)
    d = C((0, -50), (32, -50), (50, -30), (46, 8), (26, 42), (0, 58), (-26, 42), (-46, 8), (-50, -30), (-32, -50))
    s += S(d, "#fffaf4", "#2a1048", 9, (-6, -7), "#d8d4ec", inner=F(P((0, -80), (80, -80), (80, 80), (0, 80)), "#6f3cc0") + g(F(d, "#9a5cf0"), -7, -8).replace("<path", '<path clip-path="url(#half)"') + L("M0,-60 V70", "#2a1048", 5))
    for q in (-1, 1): s += F(C((q * 9, -6), (q * 20, -20), (q * 38, -18), (q * 35, -2), (q * 20, 4)), "#1b1033")
    s += F(P((-23, 8), (-17, 17), (-23, 28), (-29, 17)), "#ff4f7d") + F(P((23, 8), (29, 17), (23, 28), (17, 17)), GOLD)
    s += L("M-19,30 Q0,48 19,30", "#1b1033", 7) + S(P((0, -46), (9, -35), (0, -22), (-9, -35)), GOLD, GOLD_D, 5, (-2, -3))
    return '<clipPath id="half"><rect x="7" y="-80" width="90" height="180"/></clipPath>' + s

def glove():
    """right hand, open, seen from the palm; origin in the palm"""
    s = union([E(0, 4, 21, 20), cap(-14, -6, -27, -30, 15), cap(-4, -10, -8, -42, 15), cap(8, -8, 12, -39, 15), cap(14, 6, 36, -10, 15)], "#ffffff", "#2a1048", 7, (-3, -4), "#cfc8ec")
    return s + S(R(-19, 18, 38, 16, 8), GOLD, GOLD_D, 6, (0, -4)) + L("M-7,2 Q0,8 8,3", "#b9b0de", 4)

def puff(c="#fff4dc", st="#6e5236"): return S(cloud(30, 27, 7), c, st, 7, (-6, -7))
SUIT = dict(heart="M0,26 C-34,2 -26,-24 -10,-22 C-3,-21 0,-14 0,-11 C0,-14 3,-21 10,-22 C26,-24 34,2 0,26Z", diamond=P((0, -28), (20, 0), (0, 28), (-20, 0)))
def card(k): return S(R(-24, -34, 48, 68, 8), "#fffaf4", "#2a1048", 7, (-4, -5), "#d8d4ec") + g(F(SUIT[k], RED if k == "heart" else "#8b52d6"), 0, 0, .62)
def word(s, size, fill, st=INK): return T(0, size * .35, s, size, fill, st=st, sw=size * .28)

# name: svg, reach (left, up, right, down in units), texels per unit
L_ = dict(joker=(Q.JOKERFACE(), (125, 125, 125, 80), 2.2), laugh=(Q.JOKERFACE("n", True), (125, 125, 125, 80), 2.2), blink=(Q.JOKERFACE("blink"), (125, 125, 125, 80), 2.2),
          mask=(mask(), (115, 72, 115, 75), 1.9), glove=(glove(), (50, 65, 60, 50), 2.2), puff=(puff(), (45, 42, 45, 42), 2), star=(S(star(5, 40, 19), GOLD, GOLD_D, 8, (-4, -5)), (52, 52, 52, 52), 1.6),
          boom=(S(star(11, 100, 66), GOLD, "#a8480c", 9, (0, 0)) + F(star(11, 72, 46, -82), "#fff6cf"), (115, 115, 115, 115), 3), spark=(F(star(4, 40, 11), "#ffffff"), (42, 42, 42, 42), 1.5),
          cardA=(card("heart"), (34, 44, 34, 44), 1.8), cardB=(card("diamond"), (34, 44, 34, 44), 1.8), title=(T(0, 52, "JOKER!", 150, "#ffd23f", st="#2a1048", sw=40) + T(0, 52, "JOKER!", 150, "#ffd23f", st="#fffaf4", sw=20, drop=False) + T(0, 52, "JOKER!", 150, "#ffd23f", st="#c9561c", sw=7, drop=False), (360, 130, 360, 130), 1.3), zed=(word("Z", 40, "#cdd4ff"), (34, 34, 34, 34), 1.4),
          plate=(F(R(0, 0, 216, 70, 26), INK) + F(R(7, 7, 202, 56, 20), "#6a77cc") + F(R(7, 11, 202, 52, 19), "#4a55a4") + F(R(12, 12, 192, 46, 15), INK) + F(R(16, 16, 184, 38, 11), "#232855"), (0, 0, 216, 70), 1.5))

def asleep(im):
    """a navy shadow of himself, for the empty bar"""
    f = im.convert("L").convert("RGB"); f = Image.blend(Image.new("RGB", im.size, "#39418a"), Image.blend(f, Image.new("RGB", im.size, "#4a55a4"), .35), .6); f.putalpha(im.getchannel("A")); return f

if __name__ == "__main__":
    ims = render([(g(s, r[0] * k, r[1] * k, k), (r[0] + r[2]) * k, (r[1] + r[3]) * k) for s, r, k in L_.values()], workers=3); names = list(L_); info = [L_[n] for n in names]
    names.append("sleep"); i = names.index("blink"); ims.append(asleep(ims[i])); info.append(info[i])
    for n, im in zip(names, ims):
        b = im.getchannel("A").point(lambda a: 255 if a > 2 else 0).getbbox()
        if n != "plate": assert b[0] > 0 and b[1] > 0 and b[2] < im.width and b[3] < im.height, ("cut off", n, b, im.size)
    sheet, r = pack(ims, margin=2)
    rects = []
    for i, (_, re, k) in enumerate(info): q = r[i * 6:i * 6 + 6]; rects += [*q[:4], round(q[4] - re[0] * k), round(q[5] - re[1] * k)]
    save(pad4(sheet), ART / "Joker/joker.png"); (ART / "joker.json").write_text(json.dumps(dict(names=names, units=[i[2] for i in info], rects=rects)), encoding="utf8")
    m = render([(g(mask(), 72, 69, .8), 144, 144)])[0]
    for p in ("UI/slot_mask.png", "UI/Field/slot_mask.png"): save(pad4(m), ART / p)
    print(len(names), "parts", sheet.size, "mask", m.getchannel("A").getbbox())
    if "sheet" in sys.argv: contact(ims + [m], 7, 250, 220, sys.argv[-1], (95, 63, 180), names + ["slot_mask"])
