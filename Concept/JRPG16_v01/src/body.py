"""Chibi hero anatomy of the JRPG16 style: 3/4 view to the right, head about 45% of the height."""
from jr import *


def shadow(c, rx=19, x=2):
    s = J(c.w, c.h, c.ox, c.oy)
    s.put(s.raster([s.ell(x, 0, rx, max(3, rx * .2))]), (10, 8, 18), 110)
    c.under(s)


def leg(c, x, side, boot="leather", pants="skin", cuff=None, h=15, knee=None, greave=None, w=6.4):
    """side -1 = near leg (left), 1 = far leg."""
    b = -.12 if side > 0 else 0
    c.st([(x * .72, -h - 2), (x, -8)], w, w - .6, pants, bias=b)
    c.sp([(x - 3.6, -9, 1), (x + 3.4, -9, 1), (x + 3.6, -4), (x + 7.4, -2.4), (x + 7.2, 0, 1), (x - 3.8, 0, 1)], greave or boot, bias=b)
    c.on(None, [[(x - 3.8, -1.2), (x + 7.2, -1.2), (x + 7.2, 0), (x - 3.8, 0)]], tones(boot)[1])
    if cuff:
        c.pg([(x - 4.2, -10.6), (x + 4.0, -10.6), (x + 3.6, -7.6), (x - 3.8, -7.6)], cuff, bias=b)
    if knee:
        c.el(x + .6, -11, 3.3, 3.2, knee, bias=b)


def legs(c, gap=8, **k):
    leg(c, gap, 1, **k)
    leg(c, -gap + 1, -1, **k)


def arm(c, sh, el, ha, sleeve="skin", glove="skin", w=5.6, cuff=None, r=3.4, bias=0):
    c.st([sh, el], w, w - .4, sleeve, bias=bias)
    c.st([el, ha], w - .4, w - 1, sleeve if cuff is None else cuff, bias=bias)
    c.el(ha[0], ha[1], r, r, glove, bias=bias)


def fist(c, x, y, glove="skin", r=3.5, bias=0):
    m = c.el(x, y, r, r, glove, bias=bias)
    c.tone(m, c.stroke_poly([(x - 1, y + .6), (x + r, y + .6)], 1, 1), glove, 2)


def head(c, skin="skin", x=5, y=-43, w=1.0, jaw=0):
    """Face plane; the fringe is drawn over it."""
    m = c.sp([(x - 12 * w, y - 11), (x - 13 * w, y), (x - 10.5 * w, y + 7 + jaw), (x - 3, y + 11.4 + jaw), (x + 4, y + 11.6 + jaw), (x + 9.5 * w, y + 8 + jaw), (x + 11.6 * w, y + 1), (x + 11 * w, y - 9), (x, y - 14)], skin, r=5, grad=.05, bias=.24)
    return m


def eye(c, x, y, w, h, iris, far=False, mood="calm", lash=INK, white="#fdf6ee"):
    """One anime eye. (x, y) = top left pixel of the lash bar."""
    t = tones(iris)
    c.px_(x, y, w, 2, lash)
    if not far:
        c.px_(x - 1, y + 1, 1, 2, lash)
        if mood == "stern":
            c.px_(x + w - 1, y + 2, 1, 1, lash); c.px_(x + w, y + 1, 1, 1, lash)
        if mood == "cute":
            c.px_(x + 1, y - 1, w - 2, 1, lash)
        c.px_(x, y + 2, w, h - 2, white)
        ix = x + 2
        iw = w - 2
    else:
        if mood == "stern":
            c.px_(x, y + 2, 1, 1, lash)
        c.px_(x, y + 2, w, h - 2, white)
        ix = x
        iw = w - 1
    c.px_(ix, y + 2, iw, h - 2, t[2])
    c.px_(ix, y + 2, iw, h - 5, mix(t[0], INK, .5))
    c.px_(ix, y + h - 2, iw, 2, t[3])
    c.px_(ix + 1, y + h - 1, max(1, iw - 2), 1, t[4])
    c.px_(ix + (0 if far else iw - 2), y + 2, 1 if far else 2, 2 if not far else 1, "#ffffff")


def face(c, x=5, y=-43, iris="leaf", mood="stern", brow=None, mouth="calm", blush=True, skin="skin", closed=False, white="#fdf6ee"):
    """Eyes, brows, mouth. Near eye left, far eye right, like the reference."""
    s = tones(skin)
    if closed:
        for a, b, w in ((x - 8, y + 2, 7), (x + 5, y + 2, 5)):
            c.px_(a, b, w, 1, INK); c.px_(a - 1, b - 1, 1, 1, INK); c.px_(a + w, b - 1, 1, 1, INK)
    else:
        eye(c, x - 8, y - 3, 7, 8, iris, False, mood, white=white)
        eye(c, x + 5, y - 3, 5, 8, iris, True, mood, white=white)
    if brow:
        d = {"stern": 1, "calm": 0, "cute": 0, "smug": 1}.get(mood, 0)
        c.on(None, c.stroke_poly([(x - 9, y - 6.5 - d), (x - 2, y - 5.5 + d)], 1.8, 1.4), tones(brow)[2])
        c.on(None, c.stroke_poly([(x + 5, y - 5.5 + d), (x + 10, y - 6.5 - d)], 1.6, 1.2), tones(brow)[2])
    if blush:
        c.px_(x - 8, y + 6, 3, 1, mix(s[3], "#ff6a6a", .45)); c.px_(x + 8, y + 6, 2, 1, mix(s[3], "#ff6a6a", .45))
    ml = mix(s[1], "#a02038", .35)
    if mouth == "calm":
        c.px_(x + 1, y + 8, 3, 1, ml)
    elif mouth == "smile":
        c.px_(x, y + 7, 1, 1, ml); c.px_(x + 1, y + 8, 3, 1, ml); c.px_(x + 4, y + 7, 1, 1, ml)
    elif mouth == "grin":
        c.px_(x - 1, y + 7, 7, 1, ml); c.px_(x, y + 8, 5, 1, "#ffffff"); c.px_(x, y + 9, 5, 1, ml)
    elif mouth == "open":
        c.px_(x, y + 7, 5, 1, ml); c.px_(x, y + 8, 5, 2, "#8c1c30"); c.px_(x + 1, y + 9, 3, 1, "#f07878")
    elif mouth == "smirk":
        c.px_(x + 1, y + 8, 3, 1, ml); c.px_(x + 4, y + 7, 2, 1, ml)


def ear(c, x=-7, y=-41, skin="skin", elf=0):
    if elf:
        c.sp([(x + 3, y - 4), (x - elf * .5, y - 7), (x - elf, y - 12, 1), (x - elf * .55, y - 1), (x + 2, y + 5)], skin, bias=.1)
        c.tone(None, [catmull([(x + 1, y - 2), (x - elf * .45, y - 5.4), (x - elf * .8, y - 9.6, 1), (x - elf * .4, y - 1.6), (x, y + 2)])], skin, 1)
    else:
        c.el(x, y, 3, 4, skin)
        c.tone(None, [c.ell(x - .2, y + .4, 1.3, 2)], skin, 1)


def tunic(c, col, belt="leather", trim=None, skirt=True, flare=11, y=-31, hem=-13, chest=8.6):
    """Torso with belt and a split skirt."""
    if skirt:
        c.sp([(-6, -19, 1), (8, -19, 1), (flare + 2, hem, 1), (5, hem - 1.6, 1), (3.4, hem + 2.4, 1), (-2, hem + 2.4, 1), (-4, hem - 1, 1), (-flare, hem, 1)], col, grad=.3)
    m = c.sp([(1 - chest, y + 2), (1 - chest * .5, y - 2), (1 + chest * .5, y - 2), (1 + chest, y + 2), (8.4, -23), (8, -18, 1), (-6, -18, 1), (-6.6, -23)], col, grad=.18)
    if belt:
        c.pg([(-7, -20.6), (9, -20.6), (9, -17.4), (-7, -17.4)], belt)
        c.pg([(-.6, -21), (3.8, -21), (3.8, -17), (-.6, -17)], "gold")
    if trim:
        c.dst(m, [(-3.4, y), (1.4, y + 6.5), (6, y)], 1.6, 1.6, tones(trim)[4])
    return m


def robe(c, col, trim=None, y=-31, w=12, hem=-1, folds=(-6, 0, 6)):
    """Floor length robe."""
    m = c.sp([(-7, y + 1), (-3, y - 2), (5, y - 2), (9, y + 1), (9.6, -18), (w + 3, hem - 1, 1), (w * .5, hem + 1), (0, hem + 1.4), (-w * .5, hem + 1), (-w - 1, hem - 1, 1), (-8, -18)], col, grad=.26)
    for f in folds:
        c.tone(m, c.stroke_poly([(f * .7 + 1, -19), (f * 1.35 + 1, hem)], 1.2, 1.8), col, 2)
        c.tone(m, c.stroke_poly([(f * .7 + 3, -18), (f * 1.35 + 3.4, hem)], .9, 1.2), col, 4)
    if trim:
        c.on(m, c.stroke_poly([(-w - 3, hem - 2.6), (0, hem - .8), (w + 4, hem - 2.6)], 2.6, 2.6), tones(trim)[3])
        c.on(m, c.stroke_poly([(-w - 3, hem - 3.8), (0, hem - 2), (w + 4, hem - 3.8)], .9, .9), tones(trim)[1])
    return m


def cape(c, col, x=-4, y=-31, w=15, h=27, sway=0, tatter=0, lining=None):
    pts = [(x + 12, y), (x - 1, y - 2), (x - w * .6 - sway, y + h * .45), (x - w * .95 - sway * 2, y + h, 1)]
    if tatter:
        n = 4
        for i in range(1, n):
            u = i / n
            pts.append((x - w * .95 * (1 - u) + 10 * u - sway * 2 * (1 - u), y + h - (tatter if i % 2 else -1), 1))
    pts += [(x + 14, y + h - 1, 1)]
    m = c.sp(pts, col, grad=.3)
    for u in (.25, .55):
        c.tone(m, c.stroke_poly([(x + 1 - u * 3, y + 5), (x - w * .9 * (1 - u) - sway + 3, y + h - 2)], 1, 1.8), col, 1)
    if lining:
        c.on(m, c.stroke_poly([(x - w - sway * 2, y + h - 1.4), (x + 14, y + h - 1.6)], 2.4, 2.4), tones(lining)[3])
    return m


def pauldron(c, x, y, r=5.4, col="steel", trim="gold", bias=0):
    m = c.sp([(x - r, y + r * .55, 1), (x - r * .9, y - r * .4), (x, y - r), (x + r * .9, y - r * .4), (x + r, y + r * .55, 1), (x, y + r * .8)], col, bias=bias)
    if trim:
        c.on(m, c.stroke_poly([(x - r, y + r * .5), (x, y + r * .75), (x + r, y + r * .5)], 1.5, 1.5), tones(trim)[3])


def gem(c, x, y, r, col="red", frame="gold"):
    if frame:
        c.pg([(x, y - r - 1.8), (x + r + 1, y), (x, y + r + 2.4), (x - r - 1, y)], frame)
    m = c.pg([(x, y - r), (x + r * .85, y), (x, y + r * 1.15), (x - r * .85, y)], col, ol=0 if frame else 1)
    X, Y = x - r * .3, y - r * .4
    c.px_(X, Y, 1 if r < 3 else 2, 1 if r < 3 else 2, "#ffffff")


# ------------------------------------------------------------------ weapons, grip at (0, 0), along +x
def sword(c, L=30, w=5.4, blade="steel", hilt="gold", grip="leather", jewel=None, wide=0):
    t = tones(blade)
    c.st([(-6, 0), (2, 0)], 2.6, 2.6, grip)
    c.el(-7, 0, 2, 2, hilt)
    m = c.pg([(3, -w / 2), (L * .7, -w / 2 - wide), (L - 4, -w / 2), (L + 3, 0), (L - 4, w / 2), (L * .7, w / 2 + wide), (3, w / 2)], blade, flat=True)
    c.on(m, [[(2, .2), (L + 4, .2), (L, w + 3), (2, w + 3)]], t[2])
    c.on(m, c.stroke_poly([(4, -w * .3), (L - 4, -w * .3)], 1.2, 1.2), t[5])
    c.on(m, c.stroke_poly([(4, 0), (L * .75, 0)], 1, 1), t[1])
    c.sp([(1.4, -w * .5 - 4, 1), (4.6, -w * .5 - 3), (4, 0), (4.6, w * .5 + 3), (1.4, w * .5 + 4, 1), (1, 0)], hilt)
    if jewel:
        c.el(2.6, 0, 1.8, 1.8, jewel)


def axe(c, L=26, s=1.0, head="steel", haft="wood", double=False, edge=None, collar="gold", back=10):
    t = tones(head)
    c.st([(-back, 0), (L + 2, 0)], 3, 3, haft)
    for f in ((1, -1) if double else (1,)):
        m = c.sp([(L - 4 * s, f, 1), (L - 5 * s, f * 6 * s), (L - 10 * s, f * 11 * s, 1), (L, f * 13.5 * s), (L + 9 * s, f * 10 * s, 1), (L + 4.4 * s, f * 5 * s), (L + 3 * s, f, 1)], head, r=5)
        e = tones(edge) if edge else t
        c.on(m, [catmull([(L - 10 * s, f * 11 * s, 1), (L, f * 13.6 * s), (L + 9 * s, f * 10 * s, 1), (L, f * 10.6 * s)])], e[4])
        c.on(m, c.stroke_poly([(L - 8 * s, f * 11 * s), (L, f * 12.8 * s), (L + 8 * s, f * 10 * s)], .9, .9), e[5])
        c.on(m, c.stroke_poly([(L - 3 * s, f * 4 * s), (L + 2 * s, f * 4 * s)], 1.2, 1.2), t[1])
    if not double:
        c.pg([(L - 3, -1), (L - 2, -5 * s), (L + 2, -5 * s), (L + 3, -1)], head)
    c.el(L - .6, 0, 2.8 * s, 2.8 * s, collar)


def dagger(c, L=17, w=4.6, blade="steel", hilt="gold", grip="raven", edge=None):
    t = tones(blade)
    c.st([(-5, 0), (1, 0)], 2.4, 2.4, grip)
    m = c.sp([(2, -w / 2, 1), (L * .6, -w * .7), (L + 2, w * .1, 1), (L * .6, w * .5), (2, w / 2, 1)], blade, flat=True)
    c.on(m, [[(2, .4), (L + 4, .4), (L, w + 1), (2, w + 1)]], t[2])
    c.on(m, c.stroke_poly([(3, -w * .3), (L * .7, -w * .42)], 1.1, 1), tones(edge)[4] if edge else t[5])
    c.pg([(1, -w * .5 - 1.8), (3.2, -w * .5 - 1.8), (3.2, w * .5 + 1.8), (1, w * .5 + 1.8)], hilt)


def spear(c, L=32, back=16, head="steel", haft="wood", s=1.0, tassel=None):
    t = tones(head)
    c.st([(-back, 0), (L, 0)], 2.8, 2.8, haft)
    if tassel:
        c.lock([(L - 3, 1), (L - 5, 6), (L - 9, 10)], 4, tassel); c.lock([(L - 4, 1), (L - 8, 4), (L - 12, 6)], 4, tassel)
    m = c.pg([(L - 1, -2.4 * s), (L + 4 * s, -4.4 * s), (L + 15 * s, 0), (L + 4 * s, 4.4 * s), (L - 1, 2.4 * s)], head, flat=True)
    c.on(m, [[(L - 3, .3), (L + 18 * s, .3), (L, 9 * s)]], t[2]); c.on(m, c.stroke_poly([(L + 3, -2.2 * s), (L + 10 * s, -.9 * s)], 1.2, 1), t[5])
    c.pg([(L - 3, -2.6), (L, -2.6), (L, 2.6), (L - 3, 2.6)], "gold")


def bow(c, H=22, wood="wood", tip="gold", pull=9, curve=9, w=3.6, grip="red", arrow="steel", orn=None, string="#e8dcc0"):
    """Drawn bow shooting along +x; the bow hand is at (0, 0)."""
    top, bot = (-7, -H), (-7, H)
    c.on(None, c.stroke_poly([top, (-pull - 7, 0), bot], 1, 1, smooth=False), string)
    c.st([(-pull - 8, 0), (13, 0)], 1.8, 1.8, "wood")
    c.pg([(12, -3), (20, 0), (12, 3)], arrow)
    for s in (-1, 1):
        c.lock([(1, s * 1), (curve * .55, s * H * .45), (1, s * H * .8), (-8, s * H * 1.02)], w * 1.35, wood, tip=1.6, soft=False)
        c.el(-7, s * H, 1.6, 1.6, tip)
        if orn:
            c.leaf(3, s * H * .6, H * .5, 50 if s < 0 else -50, orn, .28)
    c.st([(1.2, -4), (1.6, 0), (1.2, 4)], w + 1, w + 1, grip)


def staff(c, up=30, down=22, wood="wood", w=3):
    c.st([(0, down), (0, -up)], w, w, wood)


def orb(c, x, y, r, col="sky", glow=True):
    c.el(x, y, r, r, col, r=r)
    c.px_(x - r * .5, y - r * .5, 2, 2, "#ffffff")


def shield_round(c, x, y, r, col="wood", rim="iron", boss="iron"):
    c.el(x, y, r, r, rim, r=3)
    m = c.el(x, y, r - 2.4, r - 2.4, col, r=9)
    for k in (-.45, .1, .6):
        c.tone(m, c.stroke_poly([(x + r * k, y - r), (x + r * k, y + r)], 1, 1), col, 1)
    c.el(x, y, r * .3, r * .3, boss)


def shield_kite(c, x, y, s=1.0, col="blue", rim="steel", rot=0):
    with c.at(x, y, rot):
        P = lambda k: [(-10 * s * k, -11 * s * k, 1), (0, -13 * s * k), (10 * s * k, -11 * s * k, 1), (9.4 * s * k, 3 * s * k), (0, 15 * s * k, 1), (-9.4 * s * k, 3 * s * k)]
        c.sp(P(1), rim, r=3)
        m = c.sp(P(.76), col, r=9, ol=1)
    return m


# ------------------------------------------------------------------ hair
def scalp(c, col, x=5, y=-43, top=23, back=17, front=16.5):
    """Skull cap of hair behind the fringe (drawn before the face)."""
    return c.sp([(x - back, y + 3), (x - back - .6, y - 9), (x - 9, y - top + 1.6), (x + 3, y - top), (x + 13, y - top + 4), (x + front, y - 8), (x + front - 1, y + 2), (x + 4, y + 7)], col, r=12, grad=.3)


def fringe(c, col, x=5, y=-43, top=22, style="sweep"):
    """Hair in front of the face: crown plus single locks."""
    t = tones(col)
    crown = c.sp([(x - 16.6, y - 3), (x - 16.4, y - 11), (x - 9, y - top + 1), (x + 3, y - top - .6), (x + 13, y - top + 4.4), (x + 16.4, y - 7), (x + 13, y - 8.4), (x + 6, y - 8.6), (x - 4, y - 8), (x - 11, y - 6)], col, r=12, grad=.28)
    if style == "sweep":
        L = [([(x + 9, y - 17), (x + 14.6, y - 9), (x + 14, y + 5)], 6.4), ([(x + 6, y - 18), (x + 12, y - 11), (x + 10, y - 3.6)], 6.6),
             ([(x + 3, y - 18), (x + 6, y - 11), (x + 3.4, y - 3)], 7), ([(x - 1, y - 19), (x - 1, y - 11), (x - 5.4, y - 4)], 8),
             ([(x - 6, y - 18), (x - 9.6, y - 10), (x - 9.4, y - 1)], 7.4), ([(x - 9, y - 16), (x - 14.4, y - 6), (x - 12.6, y + 9)], 7.6)]
    elif style == "spiky":
        L = [([(x + 8, y - 17), (x + 15, y - 11), (x + 17, y - 1)], 7), ([(x + 6, y - 18), (x + 11, y - 11), (x + 13, y - 3.4)], 7), ([(x + 1, y - 18), (x + 5, y - 11), (x + 7, y - 2.6)], 7.6),
             ([(x - 4, y - 18), (x - 3, y - 11), (x - 1, y - 4)], 7.6), ([(x - 8, y - 17), (x - 10, y - 10), (x - 8, y - 2)], 7.4), ([(x - 11, y - 15), (x - 15, y - 7), (x - 14, y + 5)], 7)]
    elif style == "part":
        L = [([(x + 4, y - 18), (x + 14, y - 13), (x + 15, y + 4)], 8), ([(x + 4, y - 18), (x + 10, y - 13), (x + 13, y - 4)], 6),
             ([(x + 3, y - 18), (x - 6, y - 13), (x - 11, y - 3)], 8.6), ([(x - 2, y - 18), (x - 13, y - 11), (x - 13, y + 10)], 8)]
    elif style == "short":
        L = [([(x + 8, y - 16), (x + 14, y - 10), (x + 14.6, y - 2)], 6.4), ([(x + 2, y - 17), (x + 7, y - 11), (x + 8, y - 5.6)], 7), ([(x - 5, y - 17), (x - 3, y - 11), (x - 2, y - 5.6)], 7.4),
             ([(x - 9, y - 15), (x - 11.6, y - 8), (x - 9.6, y - 3)], 7), ([(x - 11, y - 13), (x - 15, y - 6), (x - 13, y + 2)], 6)]
    else:
        L = []
    for p, w in L:
        m = c.lock(p, w, col, grad=.26, bias=.08)
        (ax, ay), (bx, by), (cx, cy) = p
        c.on(m, c.stroke_poly([(bx - w * .1, by - 2), ((bx + cx) / 2 - w * .1, (by + cy) / 2 + 1)], 1, .8), t[2])
    # shine band
    c.on(crown, c.stroke_poly([(x - 12, y - 13), (x - 6, y - top + 5), (x + 2, y - top + 3.6)], 2, 1.2), t[4])
    c.on(crown, c.stroke_poly([(x - 9, y - 15.4), (x - 5, y - top + 4.6)], 1.2, 1), t[5])
    for a, b in ((-9, -3), (-2, 0), (5, 3), (10, 7)):
        c.on(crown, c.stroke_poly([(x + a * .5 + 1, y - top + 1), (x + a, y - 9)], .9, .9), t[2])
    return crown


def tail(c, col, x, y, pts, w=15, strands=3):
    """Big bundle of hair: overlapping locks fanned around one path."""
    for i in range(strands):
        k = i - (strands - 1) / 2
        q = [(x + px + k * (1.2 + j * 2.4), y + py + abs(k) * -1.6 * j + (k * 1.8 if j else 0)) for j, (px, py) in enumerate(pts)]
        c.lock(q, w * (.72 if strands > 1 else 1), col, grad=.3, bias=.05 * -k)


# ------------------------------------------------------------------ shared costume pieces
def near(c, ha, el=(-12, -21), sh=(-7, -28), **k): arm(c, sh, el, ha, **k)


def far(c, ha, el=(16, -24), sh=(9, -28), **k):
    k.setdefault("bias", -.1); arm(c, sh, el, ha, **k)


def beard(c, col, L=14, w=1.0, x=5, y=-43, stache=True, braids=0, mouth=True):
    c.sp([(x - 12 * w, y + 1, 1), (x - 11 * w, y + 9), (x - 7 * w, y + 8 + L * .6), (x - 2, y + 8 + L * .8), (x + 2, y + 9 + L, 1), (x + 6 * w, y + 8 + L * .7), (x + 10 * w, y + 9), (x + 11.6 * w, y + 1, 1), (x + 8.6, y + 5), (x + 2, y + 4), (x - 6, y + 5)], col, grad=.3, r=9)
    for i, (a, b) in enumerate(((-7, -4), (-3, -1), (1, 2), (5, 5), (8, 7))):
        c.on(None, c.stroke_poly([(x + a * w, y + 8), (x + b * w, y + 7 + L * (.5 + .3 * (i in (1, 2, 3))))], 1, .9), tones(col)[1 + i % 2])
    if mouth: c.px_(x, y + 9, 4, 1, mix(tones(col)[0], "#801828", .5))
    if stache:
        c.lock([(x + 2, y + 5.4), (x - 4, y + 5), (x - 10 * w, y + 9)], 5, col, bias=.18); c.lock([(x + 2, y + 5.4), (x + 7, y + 5), (x + 11 * w, y + 8)], 5, col, bias=.1)
    for s in ((-1, 1) if braids else ()):
        for i in range(3): c.el(x + 1 + s * 6, y + 8 + L * .55 + i * 4, 2.6, 2.6, col)
        c.pg([(x - 1.6 + s * 6, y + 18 + L * .55), (x + 3.6 + s * 6, y + 18 + L * .55), (x + 3.6 + s * 6, y + 21 + L * .55), (x - 1.6 + s * 6, y + 21 + L * .55)], "gold")


def wizhat(c, col, band="gold", H=28, bend=-12, x=5, y=-52, w=23, orn=None):
    t = tones(col)
    m = c.sp([(x - 15, y - 1, 1), (x - 11, y - H * .45), (x - 5 + bend * .3, y - H * .8), (x + bend, y - H - 2, 1), (x + 4 + bend * .2, y - H * .72), (x + 11, y - H * .4), (x + 16, y - 1, 1)], col, grad=.34)
    c.on(m, c.stroke_poly([(x - 8, y - H * .3), (x - 1, y - H * .42), (x + 6, y - H * .36)], 1.2, 1), t[1]); c.on(m, c.stroke_poly([(x - 5, y - H * .56), (x + 3, y - H * .6)], 1.2, .8), t[1])
    c.on(m, c.stroke_poly([(x - 15, y - 4), (x, y - 7), (x + 17, y - 4)], 4.4, 4.4), tones(band)[2]); c.on(m, c.stroke_poly([(x - 15, y - 5), (x, y - 8), (x + 17, y - 5)], 1.6, 1.6), tones(band)[4])
    b = c.sp([(x - w, y + 3, 1), (x - w * .5, y - 3), (x, y - 5), (x + w * .5, y - 3), (x + w, y + 2, 1), (x + w * .5, y + 2.6), (x, y + 1), (x - w * .5, y + 3)], col, r=4)
    if orn: star(c, x + 1, y - 7, 5, orn)


def star(c, x, y, r, col="gold", n=5, rot=0):
    P = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n - 90); q = r if i % 2 == 0 else r * .45
        P.append((x + q * math.cos(a), y + q * math.sin(a)))
    c.pg(P, col, bias=.1)


def wing(c, x, y, L, a0=165, a1=225, n=5, col="white", s=1, w=9):
    """Feather fan; s = -1 mirrors to the right."""
    for i in range(n):
        u = i / (n - 1); a = math.radians(a0 + (a1 - a0) * u); q = L * (1 - .45 * u)
        dx, dy = math.cos(a) * q * s, -math.sin(a) * q
        c.lock([(x, y), (x + dx * .55 + dy * .10 * s, y + dy * .55 - abs(dx) * .10), (x + dx, y + dy)], w * (1 - .3 * u), col, soft=True, grad=.3, bias=.12)


def crown(c, x, y, w=12, h=9, col="gold", jewel="red", n=3, tilt=0):
    with c.at(x, y, tilt):
        P = [(-w, 2, 1), (-w - 2.4, -h * .8, 1)]
        for i in range(n):
            u = -w + 2 * w * (i + .5) / n; P += [(u - w / n * .92, -h * .32, 1), (u, -h * (1.3 if i == n // 2 else 1.05), 1), (u + w / n * .92, -h * .32, 1)]
        P += [(w + 2.4, -h * .8, 1), (w, 2, 1), (0, 4)]
        m = c.sp(P, col, grad=.3, r=5); c.on(m, c.stroke_poly([(-w, .8), (0, 2.8), (w, .8)], 1.1, 1.1), tones(col)[1])
        if jewel: gem(c, 0, -.8, 2.4, jewel, None)


def plate(c, col="steel", trim="gold", tasset=True, belt="leather"):
    if tasset:
        for s, x in ((1, 8), (-1, -5)): c.sp([(x - 5, -19, 1), (x + 5, -19, 1), (x + 6, -12), (x, -9.6, 1), (x - 6, -12)], col, grad=.3)
    m = c.sp([(-8, -29), (-3, -33), (5, -33), (10, -29), (9, -22), (7.6, -17, 1), (-5.6, -17, 1), (-7, -22)], col, r=8, grad=.24)
    c.dst(m, [(-7, -25), (1, -22), (9, -25)], 1.1, 1.1, tones(col)[1])
    if trim: c.dst(m, [(-6, -32), (1, -28.6), (8, -32)], 1.8, 1.8, tones(trim)[4])
    if belt: c.pg([(-6.6, -19.6), (8.6, -19.6), (8.6, -16.8), (-6.6, -16.8)], belt); c.pg([(-.8, -20), (3.6, -20), (3.6, -16.4), (-.8, -16.4)], "gold")
    return m


def hood(c, col, peak=(-20, -66), x=5, y=-43, inner=None, front=True):
    """Call before the head with front=False, then again after face and hair with front=True."""
    if not front:
        c.sp([(x - 19, y + 13, 1), (x - 20, y - 2), (x - 15, y - 17), (peak[0], peak[1], 1), (x - 2, y - 25), (x + 9, y - 21), (x + 18, y - 9), (x + 18, y + 4), (x + 13, y + 14, 1), (x - 2, y + 17)], col, grad=.32)
        c.on(None, [catmull([(x - 14, y + 7), (x - 14, y - 9), (x - 2, y - 17), (x + 12, y - 11), (x + 14.6, y + 6), (x + 3, y + 14)])], tones(inner or col)[0 if inner is None else 1])
    else:
        h = c.sp([(x - 18, y + 3), (x - 17, y - 13), (peak[0], peak[1], 1), (x - 3, y - 26), (x + 8, y - 22), (x + 17, y - 10), (x + 19, y + 3, 1), (x + 13.6, y - 9), (x + 4, y - 16), (x - 6, y - 16), (x - 13, y - 8), (x - 14, y + 8, 1)], col, grad=.3)
        c.on(h, c.stroke_poly([(x - 14, y - 14), (x - 7, y - 21), (x + 2, y - 21)], 1.5, 1), tones(col)[4]); return h


def scarf(c, col, x=2, y=-30, tails=((-16, -34), (-19, -26))):
    for tx, ty in tails: c.lock([(x - 6, y), (x - 12, (y + ty) / 2 - 1), (tx - 4, ty)], 7, col, tip=2)
    c.sp([(x - 10, y - 1), (x - 4, y - 3.6), (x + 6, y - 3.6), (x + 11, y - 1), (x + 8, y + 4), (x - 1, y + 5), (x - 8, y + 3.4)], col, r=5)


def card(c, x, y, rot, suit="red", s=1.0):
    with c.at(x, y, rot):
        c.pg([(-4 * s, -6 * s), (4 * s, -6 * s), (4 * s, 6 * s), (-4 * s, 6 * s)], "white", bias=.3, r=1)
        c.on(None, [[(0, -2.4 * s), (1.9 * s, 0), (0, 2.8 * s), (-1.9 * s, 0)]], tones(suit)[2])


def cards(c, x, y, n=4, a0=70, a1=-20, R=9, s=1.0):
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1); r = math.radians(a)
        card(c, x + math.cos(r) * R, y - math.sin(r) * R, a - 90, ("red", "coal")[i % 2], s)


def flame(c, x, y, h, col="magma", w=.42):
    c.sp([(x - h * w, y - h * .28), (x - h * w * .7, y - h * .66), (x - h * .06, y - h * 1.1, 1), (x + h * w * .4, y - h * .62), (x + h * w * .9, y - h * .74, 1), (x + h * w, y - h * .26), (x, y)], col, grad=-.35, bias=.12)
    c.on(None, [catmull([(x - h * .16, y - h * .2), (x - h * .02, y - h * .58, 1), (x + h * .18, y - h * .2), (x, y - 1)])], tones(col)[5])


def skull(c, x, y, r, eyes="#7dffa0", col="bone", jaw=True):
    m = c.sp([(x - r, y - r * .1), (x - r * .7, y - r * .85), (x + r * .1, y - r * 1.05), (x + r * .9, y - r * .75), (x + r, y), (x + r * .72, y + r * .5), (x + r * .6, y + r, 1), (x - r * .45, y + r, 1), (x - r * .6, y + r * .5)], col, r=r * .8, bias=.05)
    d = tones(col)[0]
    c.on(m, [c.ell(x - r * .32, y + r * .08, r * .3, r * .34)], d); c.on(m, [c.ell(x + r * .5, y + r * .08, r * .24, r * .32)], d)
    c.on(m, [[(x + r * .02, y + r * .5), (x + r * .16, y + r * .22), (x + r * .28, y + r * .5)]], d)
    for i in range(4): c.on(m, c.stroke_poly([(x - r * .3 + i * r * .26, y + r * .72), (x - r * .3 + i * r * .26, y + r)], 1, 1), d)
    if eyes:
        q = max(1, round(r * .24)); c.px_(x - r * .32 - q / 2, y + r * .08 - q / 2, q, q, eyes); c.px_(x + r * .5 - q / 2, y + r * .08 - q / 2, q, q, eyes)
    return m


def horn(c, pts, w=6, col="bone"):
    m = c.lock(pts, w, col, soft=False); P = catmull(pts, False, 6)
    for i in range(2, len(P) - 4, 3):
        (x0, y0), (x1, y1) = P[i], P[i + 1]; q = math.hypot(x1 - x0, y1 - y0) or 1
        c.on(m, c.stroke_poly([(x0 - (y1 - y0) / q * w, y0 + (x1 - x0) / q * w), (x0 + (y1 - y0) / q * w, y0 - (x1 - x0) / q * w)], .9, .9), tones(col)[2])


def gear(c, x, y, r, col="gold", n=8):
    c.part([c.ell(x, y, r * .78)] + [[(x + math.cos(a - .22) * r * .6, y + math.sin(a - .22) * r * .6), (x + math.cos(a - .17) * r, y + math.sin(a - .17) * r), (x + math.cos(a + .17) * r, y + math.sin(a + .17) * r), (x + math.cos(a + .22) * r * .6, y + math.sin(a + .22) * r * .6)] for a in [2 * math.pi * i / n for i in range(n)]], col, r=2)
    c.on(None, [c.ell(x, y, r * .32)], tones(col)[0])


def wrench(c, L=26, s=1.0, col="steel"):
    c.st([(-9, 0), (L, 0)], 3.4, 4, col)
    m = c.sp([(L - 3, -3, 1), (L + 2 * s, -8 * s), (L + 9 * s, -8.6 * s, 1), (L + 11 * s, -4 * s, 1), (L + 5 * s, -2.6 * s, 1), (L + 5 * s, 2.6 * s, 1), (L + 11 * s, 4 * s, 1), (L + 9 * s, 8.6 * s, 1), (L + 2 * s, 8 * s), (L - 3, 3, 1)], col, r=4)


def anchor(c, L=20, s=1.0, col="steel"):
    c.st([(-10, 0), (L, 0)], 3.6, 3.6, col); c.st([(L * .15, -5 * s), (L * .15, 5 * s)], 3, 3, col)
    c.st([(L - 7 * s, -13 * s), (L + 1, -9 * s), (L + 4 * s, 0), (L + 1, 9 * s), (L - 7 * s, 13 * s)], 4 * s, 4 * s, col)
    for f in (-1, 1): c.pg([(L - 12 * s, f * 15 * s), (L - 2 * s, f * 14 * s), (L - 6 * s, f * 8 * s)], col)
    c.el(-12, 0, 3.4, 3.4, col); c.on(None, [c.ell(-12, 0, 1.4)], INK)


def scythe(c, up=34, down=22, blade="arc", haft="wood", s=1.0):
    c.st([(0, down), (0, -up)], 3.2, 3.2, haft)
    t = tones(blade)
    m = c.sp([(-3, -up - 3, 1), (8 * s, -up - 7 * s), (20 * s, -up + 1), (27 * s, -up + 17 * s, 1), (17 * s, -up + 7 * s), (7 * s, -up + 4 * s), (-3, -up + 5, 1)], blade, r=4)
    c.on(m, c.stroke_poly([(6 * s, -up + 4.4 * s), (17 * s, -up + 7.6 * s), (26 * s, -up + 16 * s)], 2, 1), t[5]); c.el(0, -up + 1, 3.2, 3.2, "gold")


# ------------------------------------------------------------------ monsters
def meye(c, x, y, r=4, col="gold", mad=1, far=False, slit=True):
    """Fierce monster eye centred on (x, y): dark socket, glowing iris, slit, slanted lid."""
    t = tones(col); w = r * (.78 if far else 1)
    c.on(None, [c.ell(x, y, w + .8, r + .8)], INK); m = c.on(None, [c.ell(x, y, w, r)], t[3]); c.on(m, [c.ell(x, y + r * .7, w, r * .6)], t[4])
    if slit: c.on(m, [c.ell(x + .4, y + .3, max(.9, w * .3), r * .8)], INK)
    c.px_(x - w * .6, y - r * .5, 1, 1, "#ffffff")
    if mad:
        s = -1 if far else 1
        d = s * r * .5 * mad
        c.on(None, c.stroke_poly([(x - w - .6, y - r * .72 - d), (x + w + .4, y - r * .72 + d)], 1.9, 1.9), INK)


def teeth(c, xs, y, h=4, w=1.7, col="bone", up=False):
    for x in xs: c.pg([(x - w, y), (x + w, y), (x, y + (-h if up else h))], col, bias=.3)


def quad(c, xs, col, h=12, w=6, paw=None, claw=False):
    """Four legs of a beast; far pair first."""
    for i, x in enumerate(xs):
        f = i < 2; c.st([(x, -h), (x + (1 if i % 2 else -1), -3)], w, w - 1, col, bias=-.2 if f else 0); c.el(x + 1.6, -2.4, w * .72, 2.8, paw or col, bias=-.15 if f else .05)
        if claw and not f: teeth(c, (x + 1, x + 4), -2, 2.4, 1)
