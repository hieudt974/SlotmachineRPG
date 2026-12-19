"""Slot Battler - backgrounds -> Art/Bg. Run: python gen_bg.py
bg_meadow / bg_desert / bg_darkwood (216x480), wall (216x40), bg_home (216x480), bg_slot (216x240)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from pxlib import *

OUT = 'Bg'
W, Hh = 216, 480
LANE_X0, LANE_X1 = 20, 196          # playable lane (176 px)
COURT_Y = Hh - 56                   # courtyard starts here (wall line)

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def thr_map(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    return (BAYER[yy % 4, xx % 4] + 0.5) / 16.0


def noise(rng, w, h, cx, cy=None):
    cy = cy or cx
    gw, gh = w // cx + 4, h // cy + 4
    g = (rng.rand(gh, gw) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((gw * cx, gh * cy), Image.BICUBIC)
    a = np.asarray(im).astype(np.float32) / 255.0
    a = a[cy:cy + h, cx:cx + w]
    lo, hi = np.percentile(a, 2), np.percentile(a, 98)
    return np.clip((a - lo) / (hi - lo), 0, 1)


def mix(img, c, level, thr=None):
    h, w = img.shape[:2]
    if thr is None:
        thr = thr_map(w, h)
    m = level > thr
    img[m] = col(c)
    return m


def stamp(img, spr, x, y):
    blit(img, spr, int(x), int(y))


def scatter(rng, n, ok, w=W, h=Hh, mind=6, tries=40):
    pts = []
    for _ in range(n * tries):
        if len(pts) >= n:
            break
        x, y = rng.randint(0, w), rng.randint(0, h)
        if not ok(x, y):
            continue
        if any(abs(x - px_) < mind and abs(y - py_) < mind for px_, py_ in pts):
            continue
        pts.append((x, y))
    return pts


def path_center(y, amp=9.0, ph=1.0):
    return 108 + amp * np.sin(y / 61.0 + ph) + amp * 0.5 * np.sin(y / 23.0 + ph * 2)


# ------------------------------------------------------------------ props
def lump_mask(rng, R, n=6, squash=0.8):
    s = 2 * R + 8
    cx, cy = s / 2, s / 2
    yy, xx = np.mgrid[0:s, 0:s]
    lumps = [(cx, cy, R * 0.62)]
    for i in range(n):
        a = i / n * 2 * math.pi + rng.rand() * 0.6
        rr = R * (0.36 + rng.rand() * 0.14)
        lumps.append((cx + math.cos(a) * R * 0.52, cy + math.sin(a) * R * 0.52 * squash, rr))
    m = np.zeros((s, s), bool)
    for (lx, ly, lr) in lumps:
        m |= (xx + 0.5 - lx) ** 2 + ((yy + 0.5 - ly) / squash) ** 2 <= lr ** 2
    return m, lumps


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    xs0, xs1 = max(0, -dx), min(w, w - dx)
    ys0, ys1 = max(0, -dy), min(h, h - dy)
    out[ys0 + dy:ys1 + dy, xs0 + dx:xs1 + dx] = m[ys0:ys1, xs0:xs1]
    return out


def tree(rng, R, cols=('G', 'e', 'd'), ol='t', trunk=('5', '6'), trunk_h=4, squash=0.85):
    """lumpy 3/4-view tree: canopy + short trunk. returns sprite, (anchor_x, anchor_y) = trunk base"""
    m, lumps = lump_mask(rng, R, 6, squash)
    s = m.shape[0]
    a = new(s, s + trunk_h + 2)
    ys = np.where(m.any(axis=1))[0]
    bottom = ys.max()
    cx = s // 2
    if trunk_h > 0:
        rect(a, cx - 2, bottom - 2, cx + 1, bottom + trunk_h, ol)
        rect(a, cx - 1, bottom - 2, cx, bottom + trunk_h - 1, trunk[0])
        vl(a, cx, bottom - 2, bottom + trunk_h - 1, trunk[1])
    hi, mid, lo = (col(c) for c in cols)
    yy, xx = np.mgrid[0:s, 0:s]
    canopy = new(s, s)
    canopy[m] = mid
    # shade: lower-right rim
    sh = m & ~shift(m, -2, -2)
    canopy[sh] = lo
    sh2 = m & ~shift(m, 0, -3) & ~shift(m, -3, 0)
    canopy[sh2] = lo
    # highlight crescents on the upper-left of the lumps
    for (lx, ly, lr) in lumps:
        if ly > s / 2 + R * 0.25 and lx > s / 2:
            continue
        c1 = (xx + 0.5 - lx) ** 2 + ((yy + 0.5 - ly) / squash) ** 2 <= (lr - 0.8) ** 2
        c2 = (xx + 0.5 - lx - 1.6) ** 2 + ((yy + 0.5 - ly - 1.6) / squash) ** 2 <= (lr - 0.4) ** 2
        cres = c1 & ~c2 & m
        canopy[cres] = hi
    # a few dark leaf nicks between lumps
    for (lx, ly, lr) in lumps[1:]:
        x, y = int(lx + lr * 0.5), int(ly + lr * 0.55)
        if 0 <= y < s and 0 <= x < s and m[y, x] and (canopy[y, x] == np.array(mid, np.uint8)).all():
            canopy[y, x] = lo
            if x + 1 < s and m[y, x + 1]:
                canopy[y, x + 1] = lo
    canopy = outline(canopy, col(ol))
    blit(a, canopy, 0, 0)
    return a, (cx, bottom + trunk_h)


def rock(rng, R, cols=('2', '1', 'r'), ol='7', strata=True, squash=0.7):
    m, lumps = lump_mask(rng, R, 5, squash)
    s = m.shape[0]
    hi, mid, lo = (col(c) for c in cols)
    a = new(s, s)
    a[m] = mid
    top = m & ~shift(m, 2, 2)
    top |= m & ~shift(m, 0, 3)
    a[top] = hi
    sh = m & ~shift(m, -2, -2)
    sh |= m & ~shift(m, 0, -3)
    a[sh] = lo
    if strata:
        ys = np.where(m.any(axis=1))[0]
        for y in range(ys.min() + 4, ys.max() - 1, 4):
            xs = np.where(m[y])[0]
            if len(xs) < 6:
                continue
            x0 = xs.min() + 2 + rng.randint(0, 3)
            x1 = xs.max() - 2 - rng.randint(0, 3)
            seg = rng.randint(3, 7)
            for x in range(x0, x1):
                if (x // seg) % 3 != 2 and (a[y, x] == np.array(mid, np.uint8)).all():
                    a[y, x] = lo
    a = outline(a, col(ol))
    ys = np.where(m.any(axis=1))[0]
    return a, (s // 2, ys.max())


def pine(rng, h, cols=('e', 'd', 't'), ol='K'):
    tiers = max(2, h // 6)
    w = 6 + tiers * 3
    if w % 2 == 0:
        w += 1
    a = new(w + 2, h + 5)
    cx = (w + 2) // 2
    hi, mid, lo = cols
    y = 1
    th = (h - 2) // tiers
    for t in range(tiers):
        base = 2 + t * 1.5
        for r in range(th + 1):
            half = int(round(base * 0.35 + r * (base + 2.2) / th * 0.75))
            half = min(half, w // 2)
            yy = y + r
            hl(a, cx - half, cx + half, yy, mid)
            hl(a, cx + max(half - 1 - t, 0), cx + half, yy, lo)
            if half >= 2:
                hl(a, cx + 1, cx + half, yy, lo) if r == th else None
            if r > 0 and half >= 1:
                px(a, cx - half, yy, hi)
        y += th - 1
    # trunk
    rect(a, cx - 1, y + 1, cx, y + 4, '7')
    px(a, cx - 1, y + 1, '6'); px(a, cx - 1, y + 2, '6')
    a = outline(a, col(ol))
    return a, (cx, y + 4)


CACTUS = sprite("""
....GG...
...GGGe..
...GGee..
G..GGee..
Ge.GGee.e
Ge.GGee.e
GeeGGeeee
.eeGGeee.
...GGee..
...GGee..
...GGee..
...Gee...
...Gee...""")
CACTUS_S = sprite("""
..GG..
.GGee.
.GGeeG
GGGeee
GeGee.
.eGee.
..Gee.
..Gee.""")
DEADTREE = sprite("""
......s.....s....
..s...s....ss....
..ss..ss..ss..s..
...ss..s.ss..ss..
....sg.s.s..ss...
.....sgsss.ss....
......gsssss.....
......ggss.......
.....s.gss.......
....ss.gss.......
...ss..gsn.......
..s...ggsn.......
......gssn.......
......gssn.......
.....ggssn.......
.....gsssnn......
....ggssssnn.....
...gg.gss..nn....""")
DEADTREE2 = sprite("""
...s......s..
...ss....ss..
s...ss..ss...
ss...sgss....
.ss..gss..s..
..sssgss.ss..
....ggssss...
....gssn.....
....gssn.....
....gssn.....
...ggssn.....
...gsssnn....
..gg.ss.nn...""")
BONES = sprite("""
.WW....
WKWKW..
WWWWW.l
.WlW.ll
.....l.""")
STUMP = sprite("""
.4444.
455554
655556
665566
.6666.""")


# ------------------------------------------------------------------ courtyard
def courtyard(img, rng, base, seam, light, dark, curb):
    y0 = COURT_Y
    rect(img, 0, y0, W - 1, Hh - 1, base)
    bh, bw = 8, 16
    for r, y in enumerate(range(y0, Hh, bh)):
        off = (bw // 2) if (r % 2) else 0
        hl(img, 0, W - 1, y, seam)
        for x in range(-bw + off + 4, W + bw, bw):
            vl(img, x, max(y, y0), min(y + bh - 1, Hh - 1), seam)
            t = rng.rand()
            x0, x1 = x + 1, x + bw - 1
            if t < 0.16:
                rect(img, x0, y + 1, x1, y + bh - 1, light)
            elif t < 0.30:
                rect(img, x0, y + 1, x1, y + bh - 1, dark)
            # tile bevel: 1px light top-left
            if t >= 0.16:
                hl(img, x0, x1 - 1, y + 1, light)
            if rng.rand() < 0.12:        # crack
                cx = rng.randint(x0 + 2, x1 - 2)
                px(img, cx, y + 3, seam); px(img, cx + 1, y + 4, seam); px(img, cx + 1, y + 5, seam)
    # curb along the top edge
    hl(img, 0, W - 1, y0, col(curb))
    hl(img, 0, W - 1, y0 + 1, col(seam))
    # darken the bottom rows a little with dither
    lvl = np.zeros((Hh, W), np.float32)
    lvl[Hh - 10:] = np.linspace(0.05, 0.45, 10)[:, None]
    mix(img, seam, lvl)


# ------------------------------------------------------------------ meadow
def bg_meadow():
    rng = np.random.RandomState(11)
    img = new(W, Hh, C['G'])
    thr = thr_map(W, Hh)
    yy, xx = np.mgrid[0:Hh, 0:W]
    n1 = noise(rng, W, Hh, 26)
    n2 = noise(rng, W, Hh, 12)
    # soft darker patches
    mix(img, 'e', np.clip((n1 - 0.58) / 0.3, 0, 1) * 0.42, thr)
    # worn dirt path down the middle
    pc = path_center(yy)
    d = np.abs(xx - pc)
    hw = 9 + 5 * (n2 - 0.5)
    lvl = np.clip((hw - d) / 5.0, 0, 1)
    mix(img, 'c', lvl * 0.999, thr)
    core = np.clip((hw - 5 - d) / 4.0, 0, 1) * (0.5 + n1 * 0.5)
    mix(img, '4', np.clip(core - 0.55, 0, 1) * 0.6, thr)
    # forest floor toward the borders
    wob = 5 * (n2 - 0.5) * 2
    dl = xx + wob
    dr = (W - 1 - xx) + wob
    side = np.minimum(dl, dr)
    mix(img, 'e', np.clip((24 - side) / 9.0, 0, 1), thr)
    mix(img, 'd', np.clip((9 - side) / 8.0, 0, 1) * 0.8, thr)
    # tufts / flowers / stones in the lane
    tufts = [sprite(["e.e", ".e."]), sprite(["e..e", ".ee."]), sprite([".e.", "e.e"]), sprite(["e.", "ee"])]
    lane_ok = lambda x, y: 24 < x < 190 and 4 < y < COURT_Y - 6 and abs(x - path_center(y)) > 12
    for (x, y) in scatter(rng, 95, lane_ok, mind=11):
        stamp(img, tufts[rng.randint(len(tufts))], x, y)
    for (x, y) in scatter(rng, 20, lane_ok, mind=30):
        c = ['W', 'Y', 'p', 'W'][rng.randint(4)]
        px(img, x, y, c); px(img, x, y + 1, 'e')
        if rng.rand() < 0.5:
            px(img, x + 2, y + 1, c); px(img, x + 2, y + 2, 'e')
    for (x, y) in scatter(rng, 9, lane_ok, mind=40):
        stamp(img, sprite(["gl.", "sgg", ".ee"]), x, y)
    # pebbles on the path
    for (x, y) in scatter(rng, 26, lambda x, y: abs(x - path_center(y)) < 6 and y < COURT_Y - 4, mind=12):
        px(img, x, y, '5'); px(img, x + 1, y, 'c') if False else None
    courtyard(img, rng, 's', 'n', 'g', 's', 'l')
    # border decoration: trees, bushes
    props = []
    for sidex in (0, 1):
        y = -4
        while y < COURT_Y + 30:
            R = rng.randint(8, 12)
            cx = rng.randint(-4, 8)
            props.append(('tree', R, cx if sidex == 0 else W - 1 - cx, y + R))
            if rng.rand() < 0.45:
                props.append(('bush', rng.randint(4, 6), (rng.randint(12, 19) if sidex == 0 else W - 1 - rng.randint(12, 19)), y + R + rng.randint(4, 9)))
            y += rng.randint(11, 16)
    for (x, y) in ((40, 6), (70, 2), (150, 3), (176, 8)):
        props.append(('bush', rng.randint(4, 6), x, y))
    props = [p for p in props if p[3] <= COURT_Y + 1]
    props.sort(key=lambda p: p[3])
    for kind, R, x, y in props:
        if kind == 'tree':
            spr, (ax, ay) = tree(rng, R)
        else:
            spr, (ax, ay) = tree(rng, R, trunk_h=0)
        # dither ground shadow
        sh = np.zeros((Hh, W), np.float32)
        sm = ((xx - x - 1) / (R * 0.9)) ** 2 + ((yy - y - 1) / (R * 0.35)) ** 2 <= 1
        sh[sm] = 0.5
        sh[COURT_Y:] = 0
        mix(img, 'd' if kind == 'tree' else 'e', sh, thr)
        stamp(img, spr, x - ax, y - ay)
    return img


# ------------------------------------------------------------------ desert
def bg_desert():
    rng = np.random.RandomState(23)
    img = new(W, Hh, C['4'])
    thr = thr_map(W, Hh)
    yy, xx = np.mgrid[0:Hh, 0:W]
    n1 = noise(rng, W, Hh, 30, 18)
    n2 = noise(rng, W, Hh, 12)
    # pale dune patches
    mix(img, 'h', np.clip((n1 - 0.45) / 0.25, 0, 1) * 0.999, thr)
    mix(img, '3', np.clip((n1 - 0.8) / 0.2, 0, 1) * 0.5, thr)
    # worn track
    pc = path_center(yy, 8, 2.3)
    d = np.abs(xx - pc)
    hw = 9 + 7 * (n2 - 0.5)
    mix(img, 'c', np.clip((hw - d) / 6.0, 0, 1) * 0.5, thr)
    # darker sand toward the canyon walls
    wob = 10 * (n2 - 0.5)
    side = np.minimum(xx + wob, (W - 1 - xx) + wob)
    mix(img, 'c', np.clip((26 - side) / 10.0, 0, 1), thr)
    mix(img, '5', np.clip((12 - side) / 9.0, 0, 1) * 0.8, thr)
    # sand ripples
    lane_ok = lambda x, y: 26 < x < 186 and 4 < y < COURT_Y - 6
    for (x, y) in scatter(rng, 70, lane_ok, mind=13):
        ln = rng.randint(3, 7)
        for i in range(ln):
            px(img, x + i, y + (1 if (i in (0, ln - 1)) else 0), 'c')
    # pebbles & dry twigs
    for (x, y) in scatter(rng, 16, lane_ok, mind=34):
        stamp(img, sprite(["c5", "5."]) if rng.rand() < 0.5 else sprite(["5.5", ".5."]), x, y)
    for (x, y) in scatter(rng, 4, lambda x, y: lane_ok(x, y) and abs(x - 108) > 40, mind=90):
        stamp(img, outline(center(BONES, 9, 7), col('c')), x, y)
    courtyard(img, rng, 'c', '5', '4', 'c', '3')
    # borders: red rocks + cacti
    props = []
    for sidex in (0, 1):
        y = -6
        while y < COURT_Y + 34:
            R = rng.randint(8, 13)
            cx = rng.randint(-5, 6)
            props.append(('rock', R, cx if sidex == 0 else W - 1 - cx, y + R))
            r = rng.rand()
            xx2 = rng.randint(13, 20)
            if r < 0.3:
                props.append(('cactus', 0, xx2 if sidex == 0 else W - 1 - xx2, y + R + rng.randint(5, 9)))
            elif r < 0.55:
                props.append(('rock', rng.randint(3, 5), xx2 if sidex == 0 else W - 1 - xx2, y + R + rng.randint(4, 9)))
            elif r < 0.7:
                props.append(('cactus_s', 0, xx2 if sidex == 0 else W - 1 - xx2, y + R + rng.randint(4, 9)))
            y += rng.randint(12, 18)
    props.append(('rock', 4, 52, 9)); props.append(('rock', 3, 160, 6))
    props = [p for p in props if p[3] <= COURT_Y + 1]
    props.sort(key=lambda p: p[3])
    for kind, R, x, y in props:
        if kind == 'rock':
            spr, (ax, ay) = rock(rng, R)
            ay -= 1
        elif kind == 'cactus':
            spr = outline(center(CACTUS, 11, 15), col('d')); ax, ay = 5, 14
        else:
            spr = outline(center(CACTUS_S, 8, 10), col('d')); ax, ay = 4, 9
        rr = max(R, 4)
        sh = np.zeros((Hh, W), np.float32)
        sm = ((xx - x - 2) / (rr * 0.95)) ** 2 + ((yy - y) / (rr * 0.3 + 1)) ** 2 <= 1
        sh[sm] = 0.5
        sh[COURT_Y:] = 0
        mix(img, '5', sh, thr)
        stamp(img, spr, x - ax, y - ay)
    return img


# ------------------------------------------------------------------ darkwood
def bg_darkwood():
    rng = np.random.RandomState(37)
    img = new(W, Hh, C['d'])
    thr = thr_map(W, Hh)
    yy, xx = np.mgrid[0:Hh, 0:W]
    n1 = noise(rng, W, Hh, 26)
    n2 = noise(rng, W, Hh, 12)
    n3 = noise(rng, W, Hh, 48, 10)
    mix(img, 't', np.clip((n1 - 0.52) / 0.3, 0, 1) * 0.55, thr)
    # cold stony path
    pc = path_center(yy, 10, 4.0)
    d = np.abs(xx - pc)
    hw = 9 + 7 * (n2 - 0.5)
    mix(img, 'n', np.clip((hw - d) / 5.0, 0, 1) * 0.5, thr)
    # dark forest floor on the sides
    wob = 10 * (n2 - 0.5)
    side = np.minimum(xx + wob, (W - 1 - xx) + wob)
    mix(img, 't', np.clip((27 - side) / 9.0, 0, 1), thr)
    mix(img, 'K', np.clip((11 - side) / 9.0, 0, 1) * 0.7, thr)
    lane_ok = lambda x, y: 26 < x < 188 and 4 < y < COURT_Y - 6 and abs(x - path_center(y, 10, 4.0)) > 12
    tufts = [sprite(["e.e", ".t."]), sprite(["t..t", ".tt."]), sprite([".e.", "t.t"]), sprite(["t.", "tt"])]
    for (x, y) in scatter(rng, 80, lane_ok, mind=12):
        stamp(img, tufts[rng.randint(len(tufts))], x, y)
    for (x, y) in scatter(rng, 9, lane_ok, mind=44):      # tiny mushrooms
        px(img, x, y, 'V'); px(img, x + 1, y, 'V'); px(img, x, y + 1, 'l')
    for (x, y) in scatter(rng, 8, lane_ok, mind=44):
        stamp(img, sprite(["sg.", "nss", ".tt"]), x, y)
    for (x, y) in scatter(rng, 24, lambda x, y: abs(x - path_center(y, 10, 4.0)) < 6 and y < COURT_Y - 4, mind=12):
        px(img, x, y, 's'); px(img, x + 1, y, 'n'); px(img, x, y + 1, 't')
    courtyard(img, rng, 'n', 'k', 's', 'n', 's')
    props = []
    for sidex in (0, 1):
        y = -4
        while y < COURT_Y + 30:
            r = rng.rand()
            cx = rng.randint(-2, 9)
            X = cx if sidex == 0 else W - 1 - cx
            if r < 0.55:
                props.append(('pine', rng.randint(20, 29), X, y + 20))
            elif r < 0.8:
                props.append(('tree', rng.randint(8, 11), X, y + 12))
            else:
                props.append(('dead', rng.randint(2), X + (6 if sidex == 0 else -6), y + 16))
            if rng.rand() < 0.35:
                x2 = rng.randint(13, 20)
                props.append(('dead' if rng.rand() < 0.45 else 'bush', rng.randint(2), x2 if sidex == 0 else W - 1 - x2, y + 22 + rng.randint(0, 6)))
            y += rng.randint(11, 16)
    props = [p for p in props if p[3] <= COURT_Y + 1]
    props.sort(key=lambda p: p[3])
    for kind, R, x, y in props:
        if kind == 'pine':
            spr, (ax, ay) = pine(rng, R)
        elif kind == 'tree':
            spr, (ax, ay) = tree(rng, R, cols=('e', 'd', 't'), ol='K', trunk=('6', '7'))
        elif kind == 'bush':
            spr, (ax, ay) = tree(rng, 4 + R, cols=('e', 'd', 't'), ol='K', trunk_h=0)
        else:
            s0 = DEADTREE if R == 0 else DEADTREE2
            if rng.rand() < 0.5:
                s0 = flip_h(s0)
            spr = outline(center(s0, s0.shape[1] + 2, s0.shape[0] + 2))
            ax, ay = spr.shape[1] // 2, spr.shape[0] - 1
        sh = np.zeros((Hh, W), np.float32)
        sm = ((xx - x - 1) / 8.0) ** 2 + ((yy - y) / 3.0) ** 2 <= 1
        sh[sm] = 0.5
        sh[COURT_Y:] = 0
        mix(img, 'K', sh, thr)
        stamp(img, spr, x - ax, y - ay)
    # mist: thin dithered wisps
    m = np.clip((n3 - 0.62) / 0.3, 0, 1) * 0.26
    m[COURT_Y - 4:] = 0
    mix(img, 's', m, thr)
    edge = np.clip((n3 - 0.5) / 0.4, 0, 1) * np.clip((30 - side) / 20.0, 0, 1) * 0.4
    edge[COURT_Y - 4:] = 0
    mix(img, 's', edge, thr)
    return img


# ------------------------------------------------------------------ wall
def wall():
    w, h = 216, 40
    a = new(w, h)
    rng = np.random.RandomState(5)
    FACE_Y0 = 12
    # wall face
    rect(a, 0, FACE_Y0, w - 1, 36, 'g')
    # brick courses (8x4, offset)
    for r, y in enumerate(range(FACE_Y0, 37, 4)):
        hl(a, 0, w - 1, y + 3, 's')
        off = 4 if r % 2 else 0
        for x in range(off, w, 8):
            vl(a, x, y, y + 2, 's')
            t = rng.rand()
            if t < 0.14:
                rect(a, x + 1, y, x + 7, y + 2, 'l')
            elif t < 0.26:
                rect(a, x + 1, y, x + 7, y + 2, 's'); hl(a, x + 1, x + 6, y, 'g')
    # base shade
    hl(a, 0, w - 1, 35, 's'); hl(a, 0, w - 1, 36, 'n')
    hl(a, 0, w - 1, 37, K)
    a[38, :] = H('181425', 110); a[39, :] = H('181425', 50)
    # parapet walkway (top surface)
    rect(a, 0, 7, w - 1, FACE_Y0 - 1, 'l')
    hl(a, 0, w - 1, 7, 'W')
    hl(a, 0, w - 1, FACE_Y0 - 1, 'g')
    hl(a, 0, w - 1, FACE_Y0, K)
    for x in range(8, w, 16):
        vl(a, x, 8, FACE_Y0 - 2, 'g')
    hl(a, 0, w - 1, 6, K)
    # merlons
    for x in range(31, 180, 16):
        rect(a, x - 1, 0, x + 9, 7, K)
        rect(a, x, 1, x + 8, 3, 'W')
        rect(a, x, 3, x + 8, 6, 'g')
        hl(a, x, x + 8, 3, 'l')
        vl(a, x + 8, 3, 6, 's'); hl(a, x, x + 8, 6, 's')
        px(a, x + 3, 5, 's'); px(a, x + 4, 5, 's')
    # gate
    gx0, gx1 = 92, 123
    gy0 = 13
    rrect(a, gx0 - 3, gy0 - 2, gx1 + 3, 37, K, 4, bl=False, br=False)
    rrect(a, gx0 - 2, gy0 - 1, gx1 + 2, 37, 'l', 4, bl=False, br=False)
    # arch stone joints
    for x in range(gx0, gx1, 6):
        px(a, x, gy0 - 1, 's')
    for y in range(gy0 + 4, 36, 5):
        hl(a, gx0 - 2, gx0 - 1, y, 's'); hl(a, gx1 + 1, gx1 + 2, y, 's')
    rrect(a, gx0, gy0 + 1, gx1, 37, K, 3, bl=False, br=False)
    rrect(a, gx0 + 1, gy0 + 2, gx1 - 1, 37, '5', 2, bl=False, br=False)
    for x in range(gx0 + 1, gx1, 5):
        vl(a, x, gy0 + 3, 37, '6')
    for x in range(gx0 + 2, gx1, 5):
        vl(a, x, gy0 + 4, 37, 'c')
    vl(a, 107, gy0 + 2, 37, K); vl(a, 108, gy0 + 2, 37, K)
    for y in (gy0 + 7, 31):
        hl(a, gx0 + 1, gx1 - 1, y, 's'); hl(a, gx0 + 1, gx1 - 1, y + 1, 'n')
        for x in range(gx0 + 3, gx1, 5):
            px(a, x, y, 'l')
    rect(a, 104, 24, 105, 26, 'O'); rect(a, 110, 24, 111, 26, 'O'); px(a, 104, 24, 'Y'); px(a, 110, 24, 'Y')
    hl(a, gx0 - 3, gx1 + 3, 37, K)
    # end towers
    for tx in (0, w - 22):
        rect(a, tx, 2, tx + 21, 37, K)
        rect(a, tx + 1, 9, tx + 20, 36, 'g')
        vl(a, tx + 1, 9, 36, 'l'); vl(a, tx + 2, 9, 36, 'l')
        vl(a, tx + 19, 9, 36, 's'); vl(a, tx + 20, 9, 36, 's')
        for r, y in enumerate(range(10, 36, 4)):
            off = 4 if r % 2 else 0
            hl(a, tx + 3, tx + 18, y + 3, 's')
            for x in range(tx + 3 + off, tx + 19, 8):
                vl(a, x, y, y + 2, 's')
        hl(a, tx + 1, tx + 20, 36, 'n')
        # tower top platform + merlons
        rect(a, tx + 1, 5, tx + 20, 8, 'l'); hl(a, tx + 1, tx + 20, 5, 'W'); hl(a, tx + 1, tx + 20, 9, K)
        for mx in (tx, tx + 8, tx + 16):
            rect(a, mx, 0, mx + 5, 5, K)
            rect(a, mx + 1, 1, mx + 4, 2, 'W'); rect(a, mx + 1, 3, mx + 4, 4, 'g'); px(a, mx + 4, 4, 's')
        # arrow slit
        rect(a, tx + 9, 16, tx + 12, 25, K)
        rect(a, tx + 10, 17, tx + 11, 24, 'k')
        hl(a, tx + 9, tx + 12, 26, 'l')
    return a


# ------------------------------------------------------------------ home
def tent(w, h, stripe=('R', 'r'), flag='R'):
    a = new(w + 2, h + 8)
    ox, oy = 1, 7
    cx = w / 2.0
    for y in range(h):
        half = (y + 1) * (w / 2.0) / h
        x0, x1 = int(round(cx - half)), int(round(cx + half)) - 1
        for x in range(x0, x1 + 1):
            c = '3' if x < cx - 1 else '4'
            if x >= x1 - 1 and y > 2:
                c = 'c'
            if y >= h - 4 and y < h - 2:
                c = stripe[0] if x < cx - 1 else stripe[1]
            # seam folds
            px(a, ox + x, oy + y, c)
        if y > 3 and y < h - 4:
            for f in (0.45, ):
                xs = int(round(cx - half * f))
                px(a, ox + xs, oy + y, '4')
    # door flap
    dh = int(h * 0.62)
    for i in range(dh):
        y = h - dh + i
        half = 1 + i * 4.2 / dh
        x0, x1 = int(round(cx - half)), int(round(cx + half)) - 1
        hl(a, ox + x0, ox + x1, oy + y, K)
        px(a, ox + x0, oy + y, '7'); px(a, ox + x1, oy + y, '7')
    # pole + pennant
    vl(a, ox + int(cx) - 0, 1, oy, '6')
    for i in range(3):
        hl(a, ox + int(cx) + 1, ox + int(cx) + 5 - i * 2, 1 + i, flag)
    a = outline(a, C['7'])
    return a


BANNER = sprite("""
YY..........
66RRRRRRRRR.
65RRRRRRRRr.
65RRRYYRRRr.
65RRYYYYRRr.
65RRYOOYRRr.
65RRRYYRRRr.
65RRRRRRRRr.
65RRRRRRRrr.
65RRRrrRRrr.
65RRr..rRrr.
65Rr....rr..
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........
65..........""")
FIRE = sprite("""
.....o......
....oo..o...
....oOo.....
...oOOo.....
...oOYOo....
..oOYYOo....
..oOYWYOo...
..oOYWWYo...
...oYWWYo...
.65.oYYo.56.
.6655oo5566.
..66555566..
.gs.6556.gs.
.ss......ss.""")
BARREL = sprite("""
.5555.
5c5556
OOOOOo
5c5556
5c5556
OOOOOo
.5556.""")
CRATE = sprite("""
c555556
5c55566
55c5656
5556566
5565c66
5655566
6666666""")
STAKES = sprite("""
.c..c..c..c.
c5.c5.c5.c5.
c56c56c56c56
c56c56c56c56
c56c56c56c56
c56c56c56c56
666666666666
c56c56c56c56
c56c56c56c56
c56c56c56c56""")


def bg_home():
    rng = np.random.RandomState(51)
    img = new(W, Hh, C['k'])
    thr = thr_map(W, Hh)
    yy, xx = np.mgrid[0:Hh, 0:W]
    HOR = 252
    # ---- sky gradient (ordered dither between bands)
    stops = [(0, 'k'), (80, 'n'), (120, 'v'), (156, 'V'), (188, 'p'), (216, 'O'), (242, 'Y')]
    for i in range(len(stops) - 1):
        y0, c0 = stops[i]
        y1, c1 = stops[i + 1]
        if i == 0:
            rect(img, 0, 0, W - 1, y1, c0)
        span = y1 - y0
        t0 = y0 + span * 0.35
        lvl = np.clip((yy - t0) / (y1 - t0), 0, 1)
        lvl[yy < t0] = 0
        lvl[yy > y1] = 1.01
        mix(img, c1, lvl, thr)
    # stars (sparse, upper sky)
    for (x, y) in scatter(rng, 26, lambda x, y: y < 120, mind=18):
        px(img, x, y, 'l' if rng.rand() < 0.6 else 'W')
    for (x, y) in ((30, 22), (171, 40), (120, 12)):
        px(img, x, y, 'W'); px(img, x - 1, y, 's'); px(img, x + 1, y, 's'); px(img, x, y - 1, 's'); px(img, x, y + 1, 's')
    # ---- ridge profiles (computed first so the sun can sit in a saddle)
    def profile(base_y, amp, seed, rough=1.0, cell=18):
        r = np.random.RandomState(seed)
        prof = noise(r, W, 4, cell, 4)[0]
        prof2 = noise(r, W, 4, 5, 4)[0]
        return (base_y - amp * prof - 3 * rough * prof2).astype(int)
    t1 = profile(238, 40, 3, 1.5, 22)
    t2 = profile(248, 24, 8, 1.0, 26)
    t3 = profile(262, 12, 21, 1.0, 30)
    # sun, half hidden behind the lowest saddle of the far ridge
    sx = 112 + int(np.argmax(t1[112:196]))
    sy, sr = int(t1[sx]) - 3, 15
    dsun = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
    mix(img, 'Y', np.clip((sr + 9 - dsun) / 9.0, 0, 1) * 0.5, thr)
    img[(dsun <= sr)] = C['Y']
    img[(dsun <= sr - 4)] = C['W']
    mix(img, 'Y', np.clip((dsun - (sr - 8)) / 4.0, 0, 1) * (dsun <= sr - 4), thr)
    # clouds: flat streaks lit from below
    def cloud(cx, cy, ln, th, body, under):
        for i in range(th):
            k = abs(i - (th - 1) / 2.0) / max(th / 2.0, 1)
            half = int(ln / 2 * (1 - k * 0.55)) + rng.randint(-2, 3)
            sh = rng.randint(-3, 4)
            hl(img, cx - half + sh, cx + half + sh, cy + i, body)
        hl(img, cx - ln // 2 + 4, cx + ln // 2 - 6, cy + th - 1, under)
        hl(img, cx - ln // 3, cx + ln // 4, cy + th, under)
    cloud(50, 104, 64, 5, 'n', 'v')
    cloud(170, 128, 56, 4, 'v', 'V')
    cloud(84, 150, 84, 6, 'v', 'V')
    cloud(28, 176, 52, 5, 'V', 'p')
    cloud(190, 170, 60, 5, 'V', 'p')
    cloud(70, 204, 66, 4, 'p', 'O')
    # ---- far mountains
    def ridge(top, colr):
        for x in range(W):
            vl(img, x, top[x], Hh - 1, colr)
    ridge(t1, 'v')
    for x in range(1, W):
        if t1[x] < t1[x - 1]:
            px(img, x, t1[x], 'V'); px(img, x, t1[x] + 1, 'V')
    ridge(t2, 'n')
    # castle silhouette on the mid ridge
    bx, by = 34, int(t2[30:60].min()) + 3
    def tower(x, y, w_, h_):
        rect(img, x, y - h_, x + w_ - 1, y + 20, 'n')
        for i in range(0, w_, 2):
            px(img, x + i, y - h_ - 1, 'n')
        px(img, x + w_ // 2, y - h_ + 3, 'O')
    rect(img, bx, by - 10, bx + 30, by + 14, 'n')
    for i in range(0, 31, 2):
        px(img, bx + i, by - 11, 'n')
    tower(bx - 3, by, 7, 20); tower(bx + 26, by, 7, 17); tower(bx + 11, by, 9, 27)
    # spire + flag
    for i in range(4):
        hl(img, bx + 11 + i, bx + 19 - i, by - 28 - i, 'n')
    vl(img, bx + 15, by - 38, by - 31, 'n'); hl(img, bx + 16, bx + 18, by - 38, 'R'); hl(img, bx + 16, bx + 17, by - 37, 'R')
    px(img, bx + 6, by - 3, 'O'); px(img, bx + 22, by - 5, 'O'); px(img, bx + 15, by - 12, 'Y')
    ridge(t3, 't')
    # tree line on the near ridge
    for x in range(0, W, 3):
        h_ = 2 + (x * 7 % 5)
        vl(img, x + 1, t3[min(x + 1, W - 1)] - h_, t3[min(x + 1, W - 1)], 't')
        px(img, x, t3[x] - h_ + 2, 't'); px(img, x + 2, t3[min(x + 2, W - 1)] - h_ + 2, 't')
    # ---- ground
    G0 = 268
    rect(img, 0, G0, W - 1, Hh - 1, 'd')
    n1 = noise(rng, W, Hh, 28, 14)
    n2 = noise(rng, W, Hh, 12)
    edge = np.clip((G0 + 6 - yy) / 6.0, 0, 1) * (yy >= G0 - 6)
    mix(img, 'd', np.clip((yy - (G0 - 6)) / 6.0, 0, 1) * (yy >= G0 - 6) * (yy < G0), thr)
    gl = np.clip((n1 - 0.55) / 0.3, 0, 1) * 0.45
    gl[:G0] = 0
    mix(img, 't', gl, thr)
    # sunset-lit grass band right under the horizon
    lit = np.clip((G0 + 26 - yy) / 26.0, 0, 1) * 0.5 * (n1 < 0.5)
    lit[:G0] = 0
    mix(img, 'e', lit, thr)
    # darker toward the bottom (calm area for UI)
    dk = np.clip((yy - 380) / 110.0, 0, 1) * 0.6
    mix(img, 't', dk, thr)
    # path from the bottom up to the camp
    pc = 108 + 14 * np.sin((yy - 300) / 50.0)
    wid = 5 + (yy - 300) * 0.06 + 4 * (n2 - 0.5)
    lvl = np.clip((wid - np.abs(xx - pc)) / 4.0, 0, 1)
    lvl[:340] = 0
    mix(img, '6', lvl * 0.5, thr)
    # camp clearing (trodden earth)
    cl = ((xx - 108) / 92.0) ** 2 + ((yy - 338) / 34.0) ** 2
    mix(img, '6', np.clip((1.0 - cl) / 0.5, 0, 1) * 0.5, thr)
    # fire glow
    fx, fy = 108, 356
    dg = np.sqrt(((xx - fx)) ** 2 + ((yy - fy) * 2.0) ** 2)
    mix(img, '5', np.clip((30 - dg) / 22.0, 0, 1) * 0.75, thr)
    mix(img, 'o', np.clip((15 - dg) / 12.0, 0, 1) * 0.6, thr)
    # tufts
    tufts = [sprite(["e.e", ".e."]), sprite(["t..t", ".tt."]), sprite([".e.", "t.t"])]
    for (x, y) in scatter(rng, 70, lambda x, y: y > G0 + 4 and ((x - 108) / 96.0) ** 2 + ((y - 338) / 38.0) ** 2 > 1 and abs(x - (108 + 14 * math.sin((y - 300) / 50.0))) > 14, mind=13):
        stamp(img, tufts[rng.randint(3)] if y < 400 else tufts[1], x, y)
    # ---- camp props (sorted by base y)
    props = []
    t_big = tent(58, 44)
    t_mid = tent(42, 32, ('B', 'b'), 'B')
    t_sm = tent(36, 28, ('O', 'o'), 'O')
    props.append((t_big, 108 - 30, 334))
    props.append((t_mid, 10, 346))
    props.append((t_sm, 166, 342))
    ban = outline(center(BANNER, 14, 34), C['7'])
    props.append((ban, 58, 346)); props.append((flip_h(ban), 144, 346))
    fire = outline(center(FIRE, 14, 16), C['7'])
    props.append((fire, fx - 7, 364))
    brl = outline(center(BARREL, 8, 9), C['7'])
    crt = outline(center(CRATE, 9, 9), C['7'])
    props.append((brl, 76, 350)); props.append((crt, 132, 352)); props.append((brl, 141, 356)); props.append((crt, 66, 356))
    stk = outline(center(STAKES, 14, 12), C['7'])
    for i in range(4):
        props.append((stk, -2 + i * 12, 304 + (i % 2)))
        props.append((stk, W - 12 - i * 12, 304 + (i % 2)))
    for i in range(2):
        props.append((stk, 2 + i * 12, 372)); props.append((stk, W - 16 - i * 12, 372))
    props.sort(key=lambda p: p[2])
    for spr, x, basey in props:
        # dithered contact shadow
        sh = np.zeros((Hh, W), np.float32)
        sm = ((xx - (x + spr.shape[1] / 2.0 + 2)) / (spr.shape[1] * 0.55)) ** 2 + ((yy - basey) / 2.5) ** 2 <= 1
        sh[sm] = 0.5
        mix(img, 't', sh, thr)
        stamp(img, spr, x, basey - spr.shape[0] + 1)
    # fire sparks
    for (dx, dy) in ((-3, -18), (4, -22), (1, -27), (-6, -24)):
        px(img, fx + dx, 364 + dy, 'O')
    return img


# ------------------------------------------------------------------ slot back wall
def bg_slot():
    w, h = 216, 240
    a = new(w, h, C['k'])
    thr = thr_map(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    P = 24
    u = (xx + yy) % P
    v = (xx - yy) % P
    lines = (u == 0) | (v == 0)
    a[lines] = C['K']
    # soft highlight under each line (emboss)
    hi = ((xx + yy - 1) % P == 0) | ((xx - yy + 1) % P == 0)
    lvl = np.where(hi & ~lines, 0.3, 0.0)
    mix(a, 'n', lvl, thr)
    # studs where the lattice crosses
    for cy in range(0, h + P, P // 2):
        for cx in range(0, w + P, P // 2):
            if ((cx + cy) // (P // 2)) % 2 == 0:
                rect(a, cx - 1, cy - 1, cx + 1, cy + 1, K)
                px(a, cx, cy, 'n'); px(a, cx - 1, cy - 1, 'n') if False else None
    # little diamond in each cell centre
    for cy in range(P // 2, h + P, P // 2):
        for cx in range(0, w + P, P // 2):
            if ((cx + cy) // (P // 2)) % 2 == 1:
                px(a, cx, cy - 1, 'n'); px(a, cx - 1, cy, K); px(a, cx + 1, cy, K); px(a, cx, cy + 1, K); px(a, cx, cy, 'k')
    # vignette
    d = np.maximum(np.abs(xx - w / 2.0) / (w / 2.0), np.abs(yy - h / 2.0) / (h / 2.0))
    mix(a, 'K', np.clip((d - 0.72) / 0.28, 0, 1) * 0.75, thr)
    top = np.clip((14 - yy) / 14.0, 0, 1) * 0.6
    mix(a, 'K', top, thr)
    return a


def x2(a, path, s=2):
    im = Image.fromarray(a, 'RGBA').resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)
    bg = Image.new('RGBA', im.size, H('3a4466'))
    bg.alpha_composite(im)
    bg.convert('RGB').save(path)


if __name__ == '__main__':
    only = sys.argv[1:] or ['meadow', 'desert', 'darkwood', 'wall', 'home', 'slot']
    res = {}
    if 'wall' in only or True:
        res['wall'] = save(wall(), OUT, 'wall')
        x2(res['wall'], os.path.join(PREV, 'bg_wall.png'), 4)
    for nm, fn in (('meadow', bg_meadow), ('desert', bg_desert), ('darkwood', bg_darkwood)):
        if nm in only:
            a = save(fn(), OUT, 'bg_' + nm)
            x2(a, os.path.join(PREV, 'bg_%s.png' % nm))
            # in-situ preview with the wall drawn at the 56px line (wall bottom on the line)
            b = a.copy()
            blit(b, res['wall'], 0, COURT_Y - 40 + 4)
            x2(b, os.path.join(PREV, 'bg_%s_with_wall.png' % nm))
            bad = check_palette(a)
            if bad: print('off-palette', nm, bad[:5])
    if 'home' in only:
        a = save(bg_home(), OUT, 'bg_home')
        x2(a, os.path.join(PREV, 'bg_home.png'))
        bad = check_palette(a)
        if bad: print('off-palette home', bad[:5])
    if 'slot' in only:
        a = save(bg_slot(), OUT, 'bg_slot')
        x2(a, os.path.join(PREV, 'bg_slot.png'))
    print('done', only)
