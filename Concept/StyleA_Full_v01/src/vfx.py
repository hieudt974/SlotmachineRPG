"""Key looks of the battle effects at the units' pixel size: flat clusters of 3 or 4 tones, white core, no black outline.
Each entry is one peak frame; motion comes after the concept is approved."""
import math, random
from PIL import Image, ImageDraw
from pal import C
H = lambda c: tuple(C[c][:3]) + (255,)
class V:
    def __init__(s, w, h): s.im = Image.new('RGBA', (w, h)); s.d = ImageDraw.Draw(s.im); s.w, s.h = w, h
    def p(s, x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((x, y), H(c))
    def el(s, x, y, rx, ry, c, keep=lambda x, y: True):
        for j in range(s.h):
            for i in range(s.w):
                if ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2 <= 1 and keep(i, j): s.p(i, j, c)
    def ring(s, x, y, rx, ry, t, c, keep=lambda x, y: True):
        for j in range(s.h):
            for i in range(s.w):
                if ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2 <= 1 < ((i - x) / max(.1, rx - t)) ** 2 + ((j - y) / max(.1, ry - t)) ** 2 and keep(i, j): s.p(i, j, c)
    def ray(s, x, y, a, r0, r1, c, w=0):
        for k in range(int((r1 - r0) * 2) + 1):
            r = r0 + k / 2; q = w * (1 - (r - r0) / max(.1, r1 - r0))
            for t in range(-round(q), round(q) + 1): s.p(x + math.cos(a) * r - math.sin(a) * t, y + math.sin(a) * r + math.cos(a) * t, c)
    def map(s, m, x=0, y=0):
        for j, r in enumerate([r for r in m.split('\n') if r.strip()]):
            for i, c in enumerate(r):
                if c not in '. ': s.p(x + i, y + j, c)

def burst(n, w, cols, r0, r1, squash=1, off=0):
    v = V(w, w); c = w / 2 - .5
    for i in range(n):
        a = math.tau * i / n + off; L = r1 if i % 2 == 0 else r1 * .66
        for k, col in enumerate(cols): v.ray(c, c, a, r0, r0 + (L - r0) * (1 - k * .24), col, 1.6 - k * .5)
    v.el(c, c, r0 + 1.6, r0 + 1.6, cols[-2]); v.el(c, c, r0 + .2, r0 + .2, cols[-1]); return v.im
def arc(w, cols, a0=-2.0, a1=.9, r=None, thick=5):
    v = V(w, w); r = r or w / 2 - 1; c = w / 2 - .5
    for k, col in enumerate(cols):
        for s in range(0, 220):
            t = s / 219; a = a0 + (a1 - a0) * t; th = thick * math.sin(math.pi * min(1, .12 + t * .88)) * (1 - k * .32)
            for q in range(int(th * 2) + 1): v.ray(c, c, a, r - k * .3 - q / 2, r - k * .3 - q / 2, col)
    return v.im
def fire():
    v = V(15, 19); v.map("""
.......r.......
.......r....o..
......rr.......
..o..rrro......
.....roor..r...
....rroor.rr...
.r..rooorrrr...
.rr.rooooror...
.rrrroyooooor..
rrorooyyoooorr.
roooooyyyoyoor.
rooyooyyyyyyorr
rooyyyylyyyyoor
rooyylllllyyoor
rroyllllwllyoor
.rooylwwwllyor.
.rrooylwwlyoor.
..rrooyylyoorr.
....rrroorrr...
"""); return v.im
def boom(w, cols, seed=3, n=9):
    v = V(w, w); c = w / 2 - .5; rnd = random.Random(seed)
    P = [(math.tau * i / n + rnd.random() * .4, rnd.uniform(.40, .56), rnd.uniform(.24, .34)) for i in range(n)]
    for k, col in enumerate(cols):
        f = 1 - k * .2
        for a, r, q in P: v.el(c + math.cos(a) * r * w / 2 * f, c + math.sin(a) * r * w / 2 * f, q * w / 2 * f + .5, q * w / 2 * f + .5, col)
        v.el(c, c, w * .3 * f, w * .3 * f, col)
    for i in range(7): a = i * .93; v.p(c + math.cos(a) * w * .48, c + math.sin(a) * w * .48, cols[1])
    return v.im
def ice():
    v = V(33, 22)
    for x, hh, w, tilt in ((5, 9, 2, -3), (27, 10, 2, 3), (10, 14, 3, -2), (22, 15, 3, 2), (16, 20, 3, 0)):
        for j in range(hh):
            u = 1 - j / hh; ww = max(0, round(w * min(1, u * 1.7)))
            for i in range(-ww, ww + 1): v.p(x + i + tilt * j / hh, 20 - j, 'T' if i < -ww / 2 else 't' if i < ww / 2 else 'a')
            v.p(x + tilt * j / hh, 20 - j, 'w' if j > hh * .5 else 'a')
    for i in range(2, 31): v.p(i, 21, 'a' if i % 3 else 'w')
    return v.im
def lightning():
    v = V(17, 34); pts = [(9, 0), (6, 8), (11, 10), (5, 20), (10, 21), (7, 31)]
    for w, col in ((1, 'b'), (0, 'w')):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(40):
                t = k / 39; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                for i in range(-w, w + 1): v.p(x + i, y, 'a' if w and i == 0 else col)
    v.el(7, 31, 8, 2, 't'); v.el(7, 31, 5, 1.2, 'a'); v.el(7, 31, 2.6, .8, 'w'); return v.im
def poison():
    v = V(33, 15)
    for x, y, r in ((6, 9, 5), (13, 6, 6), (21, 7, 6), (27, 10, 4.5), (16, 10, 6)): v.el(x, y, r, r * .8, 'D')
    for x, y, r in ((7, 8, 4), (14, 5.5, 5), (21, 6.5, 5), (27, 9.5, 3.2)): v.el(x, y, r, r * .75, 'd')
    for x, y, r in ((8, 7, 2.2), (15, 4.5, 3), (22, 5.5, 2.8)): v.el(x, y, r, r * .7, 'f')
    for x, y in ((9, 6), (16, 3), (23, 4), (4, 1), (28, 3), (12, 0)): v.p(x, y, 'F')
    return v.im
def wave():
    v = V(40, 16)
    for i in range(40):
        t = (i % 13) / 13; hh = 5 + round(8 * math.sin(math.pi * t) ** 1.2)
        for j in range(hh): v.p(i, 15 - j, 'B' if j < 3 else 'b' if j < hh * .6 else 't')
        v.p(i, 15 - hh, 'w'); v.p(i, 16 - hh, 'a')
    return v.im
def heal():
    v = V(19, 25); v.ring(9, 21, 9, 3.4, 1.6, 'd'); v.ring(9, 21, 7, 2.4, 1.2, 'F')
    plus = ".F.\nFwF\n.F."; [v.map(plus, *q) for q in ((1, 9), (13, 6), (7, 1))]; [v.p(*q, 'f') for q in ((5, 14), (15, 15), (11, 10), (3, 4))]; return v.im
def shield():
    v = V(27, 29); v.el(13, 14, 13, 14, 'b'); v.el(13, 14, 12, 13, 't')
    for j in range(29):
        for i in range(27):
            if ((i - 13) / 11) ** 2 + ((j - 14) / 12) ** 2 <= 1: v.im.putpixel((i, j), H('t')[:3] + (90,))
    v.ring(13, 14, 10, 11, 1.6, 'a', lambda x, y: x > 14 and y < 14); v.map("ww\nww", 17, 6); return v.im
def buff(a, b, c):
    v = V(17, 24)
    for x, y in ((0, 9), (11, 12), (5, 0)): v.map(f"..{c}..\n.{b}{c}{b}.\n{b}{b}{c}{b}{b}\n{a}.{b}.{a}\n..{b}..\n..{a}..".replace('..' + b + '..', '..' + b + '..'), x, y)
    return v.im
def stars():
    v = V(23, 13); v.ring(11, 6, 11, 4.4, 1.1, 'Y', lambda x, y: y < 8); s = "..y..\nyyly.\n.ylyy\n.y.y."; [v.map(s, *q) for q in ((0, 4), (9, 0), (18, 4), (9, 8))]; return v.im
def zone(cols, spikes=0):
    v = V(41, 19); v.el(20, 9, 20, 9, cols[0]); [v.im.putpixel((i, j), H(cols[0])[:3] + (90,)) for j in range(19) for i in range(41) if ((i - 20) / 18) ** 2 + ((j - 9) / 7.6) ** 2 <= 1]
    v.ring(20, 9, 20, 9, 1.5, cols[1]); v.ring(20, 9, 14, 6, 1.1, cols[1], lambda x, y: (x + y) % 6 < 4); v.ring(20, 9, 7, 3, 1.1, cols[2]); return v.im
def beam(cols):
    v = V(27, 40)
    for k, c in enumerate(cols):
        w = 9 - k * 3
        for j in range(36):
            for i in range(-w, w + 1):
                if k or (j * 3 + i) % 5: v.p(13 + i, j, c)
    v.el(13, 36, 13, 3.4, cols[0]); v.el(13, 36, 9, 2.2, cols[1]); v.el(13, 36, 5, 1.2, cols[2]); [v.p(x, y, cols[2]) for x, y in ((1, 20), (25, 12), (2, 30), (24, 27), (1, 8))]; return v.im
def tornado():
    v = V(27, 34)
    for j in range(34):
        w = 13 - j * .32; x = 13 + 2 * math.sin(j * .5)
        for i in range(round(x - w), round(x + w) + 1): v.p(i, j, 'V' if j % 5 == 0 else 'h' if i < x - w * .3 else 'v' if i < x + w * .5 else 'w')
    return v.im
def smoke():
    v = V(23, 17)
    for x, y, r in ((6, 11, 5), (16, 11, 5.4), (11, 7, 6)): v.el(x, y, r, r, 'V')
    for x, y, r in ((7, 10, 3.6), (17, 9.6, 4), (12, 5.6, 4.6)): v.el(x, y, r, r, 'v')
    for x, y, r in ((18, 8, 1.8), (13, 4, 2.2)): v.el(x, y, r, r, 'w')
    return v.im
def coins():
    v = V(27, 24); c = ".yy.\nylly\nyyYy\n.YY."; [v.map(c, *q) for q in ((11, 0), (3, 6), (20, 5), (8, 11), (16, 12))]; [v.p(*q, 'l') for q in ((8, 3), (18, 2), (1, 13), (25, 13), (13, 20), (9, 18), (17, 19))]; return v.im
def claw(a, b):
    v = V(24, 24)
    for k in (-6, 0, 6):
        for t in range(60):
            u = t / 59; x = 4 + u * 15 + k * .6; y = 3 + u * 17 - k * .5 - 4 * math.sin(math.pi * u); w = 1.6 * math.sin(math.pi * u)
            for q in range(-round(w), round(w) + 1): v.p(x + q, y, a if q < 0 else b)
            v.p(x, y, 'w')
    return v.im
def portal():
    v = V(25, 33)
    for r, c in ((1, 'P'), (.86, 'p'), (.68, 'u'), (.5, 'P'), (.36, 'z')): v.el(12, 16, 12 * r, 16 * r, c)
    v.ring(12, 16, 9, 12, 1.2, 'U', lambda x, y: (x * 2 + y) % 9 < 5); [v.p(*q, 'U') for q in ((2, 2), (23, 5), (1, 28), (22, 30))]; return v.im
def slam():
    v = V(41, 19); v.ring(20, 12, 20, 6, 1.6, 'm'); v.ring(20, 12, 15, 4.2, 1.2, 'l')
    for x, h, w in ((5, 6, 3), (34, 7, 3), (12, 10, 3), (28, 11, 3), (20, 12, 4)):
        for j in range(h):
            q = round(w * (1 - j / h))
            for t in range(-q, q + 1): v.p(x + t, 13 - j, 'N' if t < -q / 2 else 'n' if t < q / 2 else 'm')
        v.p(x, 13 - h, 'i')
    for q in ((2, 3), (38, 2), (9, 0), (31, 0), (24, 0)): v.map("nm\nNn", *q)
    return v.im
def slow():
    v = V(19, 15); v.ring(9, 11, 9, 3.4, 1.4, 't'); [v.map("..a..\na.a.a\n.awa.\na.a.a\n..a..", *q) for q in ((0, 1), (13, 3), (6, 0))]; return v.im

VFX = [
 ("Đòn đánh", [("Trúng đòn", burst(8, 21, 'oylw', 2, 10)), ("Chém", arc(25, 'oyw')), ("Chí mạng", burst(10, 33, 'royw', 3, 16, off=.2)), ("Vuốt cào", claw('R', 'q')), ("Rìu xoay", arc(33, 'gaw', -3.0, 2.0, thick=6)), ("Dậm đất", slam()), ("Nổ lớn", boom(33, 'Royw')), ("Khói", smoke())]),
 ("Phép", [("Lửa cháy", fire()), ("Băng nổ", ice()), ("Sét", lightning()), ("Độc", poison()), ("Sóng nước", wave()), ("Lốc", tornado()), ("Cổng hư không", portal()), ("Tia phép", beam('puw'))]),
 ("Trạng thái", [("Hồi máu", heal()), ("Khiên", shield()), ("Tăng sức", buff('R', 'o', 'l')), ("Tăng tốc", buff('T', 't', 'w')), ("Choáng", stars()), ("Làm chậm", slow()), ("Vùng mặt trời", zone('Yyl')), ("Cảnh báo đòn boss", zone('Rrq'))]),
 ("Triệu hồi, lên cấp", [("Triệu hồi hero", beam('taw')), ("Lên cấp", beam('ylw')), ("Ghép hero", burst(12, 37, 'pUaw', 4, 18)), ("Rơi vàng", coins())]),
]
