"""Power Shot, 4 key moments of Fern (form 2): draw, full charge, release, pierce. python shot.py -> images in the parent folder"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ShieldBash_v01/src'))
from stagekit import *
from bash import limb, field
from heroes1 import fern2
QUIV, TAIL, _, BODY = [cells(p) for p in fern2[:4]]; X, LANE = 24, 9      # the damage lane is 0.7 units = 9 drawn pixels wide
AY = -9                                                                  # height of the arrow over the ground

def bow(r, pull):
    """A bow of radius r, grip at (0, 0); the string is drawn back by `pull` pixels -> bow cells, string cells"""
    b, s = {}, {}
    for k in range(-80, 81):
        a = k / 80; y = a * r; x = (1 - a * a) * r * .42 - r * .42
        for j, c in enumerate('nmi' if abs(a) < .72 else 'dfF'): b[round(x) - 1 + j, round(y)] = c
    for t in (-1, 1): b[round(-r * .42) - 1, t * round(r)] = 'F'; b[round(-r * .42) - 2, t * (round(r) + 1)] = 'f'
    for k in range(41):
        for t in (-1, 1): s[round(-r * .42 - pull * (1 - k / 40)), round(t * r * k / 40)] = 'w'
    return b, s
def pose(i):
    """-> parts; body map coordinates, the feet stand on row 17"""
    lean = (-6, -12, -20)[i]; sq = (1, 2, 1)[i]; back = (0, -2, -7)[i]; r = (9, 11, 9)[i]; pull = (6, 9, -1)[i]; up_ = {}; feet = {}
    for (x, y), c in BODY.items():
        if y >= 16: feet[x + (-2 if x < 6 else 2) + (0 if i < 2 else back + (3 if x < 6 else 0)), y] = c
        elif y < 16 - sq: up_[x, y + sq] = c
    T = lambda p: move(turn(p, lean, 6, 16), back, 0); g = (18 + back + (0, 1, 1)[i], 17 + AY); b, s = bow(r, pull); h = (round(g[0] - r * .42 - pull), g[1])
    P = [(T(move(QUIV, 0, sq)), True), (T(bend(move(TAIL, 0, sq), (1, 2, -4)[i], -1)), True), (feet, True), (T(up_), True), (limb((9 + back, 11 + sq), (g[0] - 1, g[1]), 'dfD'), True), (move(b, *g), True), (move(s, *g), False)]
    if i < 2: P += [(limb((5 + back, 11 + sq), (h[0], h[1]), 'fd'), True), ({(h[0] + a, h[1] + b): 's' for a in (0, 1) for b in (0, 1)}, True)]
    else: P += [(limb((4 + back, 10 + sq), (-5 + back, 7 + sq), 'dfD'), True), ({(-6 + back + a, 6 + sq + b): 's' for a in (0, 1) for b in (0, 1)}, True)]
    return P, g, h
def lance(v, x, L, k=0):
    """the arrow: a head as tall as the damage lane, a core of light and two ribbons that wind around it; x: the tip"""
    y = GY + AY
    for d in range(L):
        t = d / L; w = 2.6 * (1 - t) ** .7
        for j in range(-4, 5):
            if abs(j) <= w: v.p(x - 9 - d, y + j, 'w' if abs(j) <= w * .35 else 'l' if abs(j) <= w * .7 else 'F', round(255 * (1 - t * .75)))
        for q, c in ((0, 'f'), (math.pi, 'y')):
            h = math.sin(d * .32 + q + k) * (LANE / 2) * min(1, d / 6 + .2)
            if t < .92 and (t < .6 or d % 3): v.p(x - 9 - d, y + h, c); v.p(x - 9 - d, y + h + 1, 'd' if c == 'f' else 'Y')
    for d in range(12):
        w = d * .42 if d < 9 else 4.2 - (d - 8) * 1.3
        for j in range(-6, 7):
            if abs(j) <= w + 1: v.p(x - d, y + j, 'k' if abs(j) > w else 'w' if j <= 0 and abs(j) < w * .55 else 'l' if j <= 0 else 'y')
    v.p(x + 1, y, 'k')
def fx(i):
    b, f = canvas(), canvas(); y = GY + AY
    if i < 2:
        _, g, h = pose(i); ox = X - 6; gx, hx = g[0] + ox, h[0] + ox; tip = gx + (7, 9)[i]
        for x in range(hx, tip): f.p(x, y, 'mw'[i]); i and [f.p(x, y + j, 'l' if abs(j) == 1 else 'F', 255 if abs(j) == 1 else 150) for j in (-2, -1, 1, 2)]
        for d in range((4, 7)[i]): [f.p(tip + 1 - d, y + j, 'hw'[i] if j < 1 else 'gl'[i]) for j in range(-(d + 1) // 2, (d + 1) // 2 + 1)]
        if i:
            for q in range(3):      # rings that close on the arrow head, leaves drawn in
                R = 7 + q * 5; [f.p(tip + math.cos(a / 30) * R * .45, y + math.sin(a / 30) * R, 'lFf'[q]) for a in range(0, 189) if (a // 9 + q) % 4]
            for k in range(12):
                a = k * 2.4; d = 13 + k % 4 * 4; px, py = tip + 2 + math.cos(a) * d, y + math.sin(a) * d * .8; f.p(px, py, 'F'); f.p(px + 1, py, 'f'); f.p(px, py + 1, 'd')
            for k in range(5): a = -1.1 + k * .55; b.ray(tip, y, a, 14, 21 + k % 2 * 4, 'l')
            b.ring(X, GY, 17, 5, 2, 'f'); b.ring(X, GY, 17, 5, 1, 'F'); f.star(tip, y, 6, 'Flw')
        for x in range(tip + 6, 148, 5): f.p(x, y, 'l', 150); f.p(x + 1, y, 'l', 150)      # where it is going to fly
    if i == 2:
        x = X + 14
        for R, c in ((15, 'f'), (14, 'F'), (12, 'l'), (11, 'w')): [f.p(x + 4 + math.cos(a / 40) * R * .38, y + math.sin(a / 40) * R, c) for a in range(252)]
        for k, a in enumerate((-.75, -.4, .4, .75, -1.15, 1.15)): f.ray(x + 4, y, a, 8, 22 - k * 1.6, 'l', 1.2); f.ray(x + 4, y, a, 8, 16 - k, 'w')
        lance(f, 78, 34)
        for dx, s in ((-14, 3.4), (-20, 2.6), (-9, 2.2), (-26, 1.8)): b.el(X + dx, GY - 1, s, s * .8, 'L'); b.el(X + dx + 1, GY - 2, s * .6, s * .5, 'E')
    if i == 3:
        lance(f, 146, 96, 1.2)
        for n, x in enumerate(FOES):
            for k in range(8): a = math.tau * k / 8 + .2; L = (9, 12, 14)[n] * (1 if k % 2 else .62); b.ray(x, y, a, 4, L, 'y', 1.4); b.ray(x, y, a, 4, L * .8, 'l', .6)
            b.ring(x, y, 4 + n, 8 + n * 2, 1.4, 'w')
            for k in range(6): a = -2.6 + k * .42; f.p(x + math.cos(a) * 14, y + math.sin(a) * 11, 'Ff'[k % 2]); f.p(x + math.cos(a) * 14 + 1, y + math.sin(a) * 11, 'f')
    return b.im, f.im
FOES = (70, 96, 122)
def frame(i):
    b, f = fx(i); k = min(i, 2); P, _, _ = pose(k); rec = (0, 0, 0, 1)[i]
    u = draw((P, {}), (W, H), (X - 6, GY - 18)) if i < 3 else sprite('hero_bow_f2', 15, X - 5); l = [shadow(X + (0, 0, -5, -5)[i], 9), b]
    for n, x in enumerate(FOES): hit = i == 3; l += [shadow(x + 3 * hit, 6), sprite(('mon_thorn_goblin', 'mon_thorn_archer', 'mon_thorn_goblin')[n], 2 * hit, x + 4 * hit, GY - 2 * hit, True, .45 * hit, -14 * hit)]
    return stack(*l, u, f)
def ingame(i):
    m = field().crop((40, 250, 40 + 2 * W, 250 + 2 * H)); m.alpha_composite(up(frame(i), 2)); return m
T = (('1. GIƯƠNG CUNG  0,15s', 'Ngả người, chân choãi, cung to hơn đòn thường'), ('2. TỤ LỰC  0,35s', 'Kéo căng hết cỡ, vòng sáng khép vào mũi tên, vạch ngắm chỉ hướng bay'), ('3. BẮN  0,08s', 'Giật lùi, vòng xung kích ở miệng cung, tên thành mũi giáo ánh sáng'), ('4. XUYÊN  0,25s', 'Bay qua cả hàng quái, mỗi con một tia nổ. Đầu tên cao đúng bằng làn sát thương mới (0,7 đơn vị)'))
if __name__ == '__main__':
    z = 6; cw, ch = W * z, 56 * z; o = Image.new('RGB', (cw * 2 + 60, 100 + 2 * (ch + 100)), '#17131f'); d = ImageDraw.Draw(o)
    d.text((20, 10), 'Power Shot – concept', font=font(40), fill='#f6ead0'); d.text((20, 60), 'Fern F2, trên bản đồ trận đấu. Chưa đưa vào game.', font=font(22, False), fill='#b9bda6')
    for i in range(4):
        X0, Y0 = 20 + i % 2 * (cw + 20), 100 + i // 2 * (ch + 100); o.paste(ingame(i).crop((0, 2 * 20, 2 * W, 2 * 76)).resize((cw, ch), 0).convert('RGB'), (X0, Y0)); d.text((X0, Y0 + ch + 6), T[i][0], font=font(28), fill='#f6ead0'); d.text((X0, Y0 + ch + 46), T[i][1], font=font(20, False), fill='#b9bda6')
    o.save('../01_power_shot.png'); F = [ingame(i).resize((900, 504), 0).convert('RGB') for i in range(4)]; sh = lambda im, a, b: im.transform(im.size, 0, (1, 0, a, 0, 1, b), 0)
    m = field().crop((40, 250, 40 + 2 * W, 250 + 2 * H)); m.alpha_composite(up(stack(shadow(X, 8), sprite('hero_bow_f2', 0, X), *[sprite(k, 0, x, GY, True) for k, x in zip(('mon_thorn_goblin', 'mon_thorn_archer', 'mon_thorn_goblin'), FOES)]), 2)); I = m.resize((900, 504), 0).convert('RGB')
    q = [(I, 500), (F[0], 150), (F[1], 110), (sh(F[1], 3, 0), 60), (F[1], 110), (sh(F[1], -3, 0), 60), (F[2], 80), (F[3], 60), (sh(F[3], 9, 0), 40), (sh(F[3], -6, 3), 40), (F[3], 120), (I, 700)]; I.save('../02_power_shot.gif', save_all=True, append_images=[a for a, _ in q[1:]], duration=[b for _, b in q], loop=0)
