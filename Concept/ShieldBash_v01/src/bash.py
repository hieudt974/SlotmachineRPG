"""Shield Bash, 3 key poses of Rowan (form 2): coil, launch, slam. python bash.py -> images in the parent folder"""
from stagekit import *
from heroes1 import rowan2
PL, BODY, SH, SW = [cells(p) for p in rowan2]; X = 40      # the body map is 14 wide, its feet stand on row 15

def shield(w, h):
    """The same shield drawn large: steel rim, blue field, white cross, lit from the upper right"""
    o = {}
    half = lambda y: w / 2 * (1 if y < h * .5 else max(.0, 1 - ((y - h * .5) / (h * .52)) ** 2.1)); m = (w - 1) / 2; rim = 1.6 if w < 12 else 2.3
    for y in range(h):
        for x in range(w):
            d = min(half(y) - abs(x - m), y + .9, (h - y) * .9)
            if abs(x - m) > half(y) - .1: continue
            c = ('w' if x > m and y < h * .3 else 'h' if x > m or y < 2 else 'g') if d < rim else 'c' if x > m + w * .12 and y < h * .5 else 'B' if x < m - w * .22 or y > h * .72 else 'b'
            if d >= rim and (abs(x - m) < max(1, w * .1) and h * .16 < y < h * .74 or abs(y - h * .36) < max(1, h * .06) and abs(x - m) < w * .3): c = 'w' if x >= m - .5 else 'a'
            o[x, y] = c
    return o
def limb(a, b, cols='cbB'):
    o = {}
    for k in range(41):
        x, y = a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40
        for j, c in enumerate(cols): o[round(x), round(y) + j - 1] = c
    return o
def torso(sq, spread, foot=0):
    """body with the feet apart and the rest pressed down; foot: how far the front foot steps out"""
    o = {}
    for (x, y), c in BODY.items():
        if y >= 14: o[(x + (spread + foot if x >= 7 else -spread)), y] = c
    for (x, y), c in BODY.items():      # the knees bend: rows of the skirt go, the feet stay on the ground
        if y < 14 - sq: o[x, y + sq] = c
    for x in range(3 - spread, 11 + spread + foot): o.setdefault((x, 13), 'G' if x < 7 else 'g')
    return o
def pose(i):
    """-> parts back to front, body map coordinates"""
    r = lambda p, d, c=(7, 15): turn(p, d, *c)
    if i == 0:      # coil: low, leaning away, the shield pulled back behind the hip
        s = shield(11, 14); b = torso(2, 2); a = -14
        return [(r(move(bend(PL, 3, -1), 0, 3), a), True), (move(turn(SW, 62, 13, 10), 2, 3), True), (limb((9, 11), (14, 13), 'hgG'), True), (r({q: c for q, c in b.items() if q[1] < 13}, a) | {q: c for q, c in b.items() if q[1] >= 13}, True),
                (limb((5, 11), (-3, 12), 'hgG'), True), (move(turn(s, -24, 5, 7), -14, 4), True)]
    if i == 1:      # launch: the whole body is an arrow behind the shield
        a = 38; c = (7, 9); L = (0, -5)
        body = {q: k for q, k in BODY.items() if q[1] < 14}
        def leg(p, q): o = limb(p, q, 'hgG'); x, y = q; o.update({(x - 1 + a, y - 2 + b): k for a, col in enumerate(('hgG', 'hggG', 'ghgG')) for b, k in enumerate(col)}); return o
        return [(move(r(bend(PL, -4, -1), a - 14, c), *L), True), (move(turn(SW, -112, 13, 10), -17, -5), True), (limb((3, 5), (-2, 5), 'hgG'), True), (leg((2, 8), (-7, 11)), True), (leg((5, 10), (-2, 15)), True), (move(r(body, a, c), *L), True), (limb((13, 6), (20, 6), 'hgG'), True), (move(turn(shield(12, 17), 9, 6, 8), 18, -4), True)]
    b = torso(2, 2, 3); a = 20      # slam: weight on the front foot, the shield fills the picture
    top = r({q: c for q, c in b.items() if q[1] < 13}, a, (7, 13)); return [(r(move(bend(PL, -3, -1), 0, 2), a - 10, (7, 14)), True), (move(turn(SW, -105, 13, 10), -14, 2), True), (top | {q: c for q, c in b.items() if q[1] >= 13}, True),
            (limb((13, 9), (22, 8), 'hgG'), True), (move(turn(shield(18, 25), 6, 9, 12), 19, -8), True)]
AT = [X - 4, X + 14, X + 20]; FOE = 88
def unit(i): return draw((pose(i), {}), (W, H), (AT[i] - 7, GY - 16))
def fx(i):
    b, f = canvas(), canvas(); x = AT[i]
    if i == 0:
        for k in range(7):      # force is drawn into the shield
            a = -2.7 + k * .52; r0 = 13 + k % 3 * 3; f.ray(x - 15, GY - 6, a, r0, r0 + 5 + k % 2 * 3, 'ta'[k % 2])
        b.ring(x, GY, 19, 5, 2, 'c'); b.ring(x, GY, 19, 5, 1, 'a')
        f.star(x - 10, GY - 17, 5, 'taw')
        for dx, s in ((14, 3), (18, 2), (-12, 2)): b.el(x + dx, GY - 1, s, s * .8, 'L'); b.el(x + dx + .5, GY - 1.6, s * .6, s * .5, 'E')
    if i == 1:
        for y, l, c in ((-21, 26, 't'), (-17, 40, 'a'), (-13, 34, 'w'), (-9, 46, 't'), (-5, 30, 'a'), (-1, 38, 'c')):
            for k in range(l): (k > 5 or k % 2) and b.p(x - 12 - k - abs(y + 11) * .5, GY + y, c); k = 0
        for r, c in ((14, 'c'), (13, 't'), (12, 'a'), (11, 'w')):      # the bow wave in front of the shield
            for a in range(-62, 63): q = math.radians(a); f.p(x + 13 + math.cos(q) * r, GY - 10 + math.sin(q) * r * 1.15, c)
        for dx, s in ((-28, 4), (-34, 3), (-22, 2.4), (-40, 2)): b.el(x + dx, GY - 2, s, s * .8, 'L'); b.el(x + dx + 1, GY - 3, s * .6, s * .5, 'E')
    if i == 2:
        hx, hy = x + 31, GY - 12
        for k in range(16):
            a = math.tau * k / 16 + .1; L = 31 if k % 2 == 0 else 20
            for w, c, m in ((3.4, 'Y', 1), (2.6, 'y', .92), (1.7, 'l', .82), (.9, 'w', .7)): b.ray(hx, hy, a, 5, L * m, c, w, .82)
        b.el(hx, hy, 16, 14, 'l'); b.el(hx, hy, 13, 11, 'w')
        for r, c in ((23, 'T'), (22, 't'), (21, 'a'), (20, 'w')):
            for a in range(-66, 67): q = math.radians(a); f.p(hx + 1 + math.cos(q) * r, hy + math.sin(q) * r * 1.02, c)
        for k in range(9):      # stones and the broken ground
            a = (-1.45, -1.05, -.7, -.35, .15, .5, .85, -1.75, 1.2)[k]; d = 23 + k % 3 * 5; sx, sy = hx + math.cos(a) * d, GY + 1 + math.sin(a) * d * .55; s = 1 + k % 2; f.el(sx, sy, s + .8, s + .8, 'k'); f.el(sx, sy, s, s, '4'); f.p(sx + .5, sy - .8, 'h')
        for k in range(7):
            u, w = hx - 2, GY + 1; a = -.25 + k * .55
            for j in range(20): u += math.cos(a) * 1.1; w += math.sin(a) * .38 + (-.4, .4)[(j // 3 + k) % 2] * .6; b.p(u, w, 'k'); b.p(u, w + 1, 'N')
    return b.im, f.im
def frame(i, foe='mon_thorn_goblin', with_foe=True):
    b, f = fx(i); u = unit(i); l = [shadow(AT[i] + (0, 0, 3)[i], (11, 9, 12)[i])]
    e = sprite(foe, (0, 0, 2)[i], FOE + (0, 0, 10)[i], GY - (0, 0, 8)[i], True, (0, 0, .35)[i], (0, 0, -28)[i]) if with_foe else None
    if with_foe and i == 2: l.append(shadow(FOE + 10, 7))
    if i == 1: l += [b, ghost(u, -22, 'T', 70), ghost(u, -12, 't', 110), e, u, f]
    elif i == 2: l += [b, e, f, u]
    else: l += [b, e, u, f]
    return stack(*l)
HOLD = (.22, .1, .28)      # seconds: 0.6 s in all, now the three poses take 0.2 s
def field(z=1):
    return Image.open(ART + 'Bg/Field/bg_meadow.png').convert('RGBA')
def ingame():
    """the three moments on the battle map at the size of the game: one drawn pixel is 2 x 2 map pixels"""
    bg = field(); out = []
    for i in range(3):
        m = bg.crop((60, 250, 60 + 2 * 120, 250 + 2 * H)); m.alpha_composite(up(frame(i), 2).crop((20, 0, 20 + 240, 2 * H))); out.append(m)
    return out
def sheet():
    INK, DIM = '#f6ead0', '#b9bda6'; z = 6; cw = 110 * z; o = Image.new('RGB', (cw * 3 + 80, 1290), '#17131f'); d = ImageDraw.Draw(o)
    d.text((20, 14), 'Shield Bash – concept 3 frame', font=font(40), fill=INK); d.text((20, 66), 'Rowan F2. Đúng pixel, palette và viền đen của bộ hiện tại. Chưa đưa vào game.', font=font(22, False), fill=DIM)
    T = (('1. LẤY ĐÀ  0,22s', 'Hạ thấp người, kéo khiên ra sau hông, lực dồn vào khiên'), ('2. LAO TỚI  0,10s', 'Cả người thành mũi tên sau tấm khiên, chân rời đất, bóng mờ phía sau'), ('3. NỆN  0,28s', 'Khiên phóng to gấp đôi, đất nứt, quái bị hất lên và choáng'))
    for i, x in enumerate((6, 10, 25)):
        c = Image.new('RGBA', (110, 74), '#5f8052'); c.alpha_composite(frame(i).crop((x, 6, x + 110, 80))); X0 = 20 + i * (cw + 20); o.paste(up(c, z).convert('RGB'), (X0, 110)); d.text((X0, 566), T[i][0], font=font(28), fill=INK); d.text((X0, 604), T[i][1], font=font(19, False), fill=DIM)
    d.text((20, 660), 'Trên bản đồ trận đấu', font=font(28), fill=INK)
    for i, m in enumerate(ingame()): o.paste(m.resize((cw, cw * m.height // m.width), 0).convert('RGB'), (20 + i * (cw + 20), 704))
    d.text((20, 704 + cw * 168 // 240 + 14), 'Hiện tại: 3 tư thế gần giống nhau và hiện tổng cộng khoảng 0,2s, nên nhìn như đòn thường:', font=font(24), fill=INK); y = 704 + cw * 168 // 240 + 56
    c = Image.new('RGBA', (330, 26), '#5f8052')
    for i in range(3): c.alpha_composite(sprite('hero_knight_f2', 18 + i, 40).crop((10, 38, 90, 64)), (i * 90, 0))
    return o, c, y
if __name__ == '__main__':
    o, c, y = sheet(); q = up(c, 3).convert('RGB'); n = Image.new('RGB', (o.width, y + q.height + 20), '#17131f'); n.paste(o.crop((0, 0, o.width, min(o.height, n.height))), (0, 0)); n.paste(q, (20, y)); n.save('../01_shield_bash_3_frame.png')
    F = [m.resize((720, 720 * m.height // m.width), 0).convert('RGB') for m in ingame()]; idle = field().crop((60, 250, 300, 250 + 2 * H)); idle.alpha_composite(up(stack(shadow(X, 8), sprite('hero_knight_f2', 0, X), sprite('mon_thorn_goblin', 0, FOE, GY, True)), 2).crop((20, 0, 260, 2 * H))); I = idle.resize(F[0].size, 0).convert('RGB')
    sh = lambda im, a, b: im.transform(im.size, 0, (1, 0, a, 0, 1, b), 0)
    seq = [(I, 500), (F[0], 220), (F[1], 100), (F[2], 60), (sh(F[2], 9, 0), 40), (sh(F[2], -6, 3), 40), (F[2], 140), (I, 700)]; seq[0][0].save('../02_shield_bash.gif', save_all=True, append_images=[a for a, _ in seq[1:]], duration=[b for _, b in seq], loop=0)
