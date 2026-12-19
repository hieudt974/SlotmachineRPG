"""The 12 Slot Battler heroes, drawn as code (see herolib.py for the engine).

Every humanoid is a spec for herolib.humanoid(): head / body / legs grids plus
back() and front() callbacks that draw capes, arms and weapons per action.
Coordinates are cell pixels of the 32x32 frame; dx/dy are the body offsets of
the current frame (see herolib.MOTION).
"""
import math
from herolib import Cv, G, recolor, transpose, flip, humanoid, LEGS, ROBE, MOTION

HEROES = {}

# casters barely step forward when they attack
MOTION_CAST = MOTION[:6] + [
    (-1, 0, 'stand', 0, 'wind'),
    (1, 0, 'stand', 0, 'strike'),
    (0, 0, 'stand', 0, 'rec'),
]
# throwers lean into it
MOTION_THROW = MOTION[:6] + [
    (-1, 0, 'stand', 0, 'wind'),
    (2, 1, 'w0', 1, 'strike'),
    (1, 0, 'stand', 0, 'rec'),
]


def hero(name):
    def deco(spec_fn):
        spec = spec_fn()
        HEROES[name] = lambda f, S=spec: humanoid(S, f)
        return spec_fn
    return deco


def diag(L, x0, y0, n, sx, sy, ch):
    """n pixels of a perfect 45 degree line."""
    for i in range(n):
        L.px(x0 + i * sx, y0 + i * sy, ch)


def legs(table, **m):
    return {k: recolor(v, m) for k, v in table.items()}


# =====================================================================
# 1. hero_banner_guard  - steel knight, kite shield, blue banner
# =====================================================================
@hero('hero_banner_guard')
def _banner_guard():
    head = G('''
.bbb......
bbbblll...
bBBlwwllg.
.Blwlllllg
.lwllllllg
.llllllggg
.llddddddd
.lgtttttts
.lgsskssks
.lgsskssks
.gdsssssss
..ddtttt..
''')
    body = G('''
gllbbbbb
lwlbbbbb
glgbbybb
.dbbyyyb
.Bbbbybb
.BBbbbbB
.BBBbbBB
''')
    shield = G('''
.lllll.
lbbwbbg
lbbwbbg
lwwwwwg
lbbwbbg
lBbwbBg
.lBwBg.
..lgg..
''')
    banner = G('''
Bbbbbb
Bbbybb
Bbyyyb
Bbbybb
Bbbbbb
Bbbbbb
Bb..bb
B....b
''')
    banner2 = G('''
Bbbbbb
Bbbybb
Bbyyyb
Bbbybb
Bbbbbb
bbbbb.
b..bb.
....b.
''')

    def back(c, f, dx, dy, act):
        L = Cv()
        x = 9 + dx
        L.line(x, 3 + dy, x, 24 + dy, 'm')
        L.px(x, 2 + dy, 'Y')
        L.line(x - 6, 3 + dy, x - 1, 3 + dy, 'M')
        L.stamp(banner2 if f in (3, 5, 7) else banner, x - 6, 4 + dy)
        c.over(L)

    def front(c, f, dx, dy, act):
        L = Cv()
        sdx = sdy = 0
        if act in ('idle', 'walk'):
            x = 24 + dx
            L.px(x, 9 + dy, 'w')
            for y in range(10, 19):
                L.px(x, y + dy, 'w')
                L.px(x + 1, y + dy, 'l')
            L.rect(x - 1, 19 + dy, x + 2, 19 + dy, 'Y')
            L.rect(x, 20 + dy, x + 1, 21 + dy, 'g')
            L.px(x, 22 + dy, 'Y')
        elif act == 'wind':
            x, y = 23 + dx, 18 + dy
            diag(L, x + 1, y - 2, 7, 1, -1, 'w')
            diag(L, x + 2, y - 2, 6, 1, -1, 'l')
            L.px(x, y - 2, 'Y'); L.px(x + 1, y - 1, 'Y'); L.px(x + 2, y, 'Y')
            L.px(x, y - 1, 'g'); L.px(x, y, 'g'); L.px(x - 1, y, 'g'); L.px(x - 1, y + 1, 'g')
            sdx, sdy = 0, -1
        elif act == 'strike':
            x, y = 24, 21 + dy
            L.rect(x, y - 1, x, y + 2, 'Y')
            L.rect(x + 1, y, x + 6, y, 'w')
            L.rect(x + 1, y + 1, x + 5, y + 1, 'l')
            L.rect(x - 2, y, x - 1, y + 1, 'g')
            L.px(x - 3, y, 'Y')
            sdx, sdy = -3, 1
        else:  # recover
            x, y = 24, 22 + dy
            L.rect(x, y - 1, x, y + 2, 'Y')
            L.rect(x + 1, y, x + 4, y, 'w')
            L.rect(x + 1, y + 1, x + 3, y + 1, 'l')
            L.rect(x - 2, y, x - 1, y + 1, 'g')
            sdx = -1
        c.over(L)
        S = Cv()
        S.stamp(shield, 16 + dx + sdx, 19 + dy + sdy)
        c.over(S)

    return dict(head=head, head_off=(0, -2), body=body,
                legs=legs(LEGS, a='g', A='d', f='D', F='N'), back=back, front=front)


# =====================================================================
# 2. hero_whirl_axe  - red-bearded barbarian, horned helm, double axe
# =====================================================================
@hero('hero_whirl_axe')
def _whirl_axe():
    head = G('''
.c.........c..
cc.........cS.
cS..gggggg.cS.
.cSglwllllgS..
..glwlllllgg..
..gllllllggd..
..dddddddddd..
..rsssskssks..
..rsssskssks..
..rrsssssstr..
..rorrrrrrrr..
..RrorrrrrrR..
..RRrrrorrR...
...RRrrrrR....
.....RRrR.....
''')
    body = G('''
.ssssssss.
sssssMssst
tssssMMsst
.tssssMst.
.mmmmmmmM.
.mcmmcmmM.
.MmmMmmMM.
''')
    axe = G('''
.wl.m.lg.
wll.m.llg
wlllmlllg
wllgmgllg
wlllmlllg
wll.m.llg
.wl...lg.
''')
    axe_h = transpose(axe)

    def arm(L, x0, x1, y):
        L.rect(x0, y, x1, y, 's')
        L.rect(x0, y + 1, x1, y + 1, 't')
        L.rect(x1 - 2, y, x1 - 1, y + 1, 'M')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            x = 25 + dx
            W.line(x, 12 + dy, x, 29 if act == 'idle' else 27, 'm')
            W.stamp(axe, x - 4, 11 + dy)
            arm(A, 20 + dx, 23 + dx, 21 + dy)
            A.rect(x - 1, 21 + dy, x, 22 + dy, 's')
        elif act == 'wind':
            diag(W, 13, 7, 9, 1, 1, 'm')
            W.stamp(axe, 6, 2)
            A.rect(20, 15, 21, 20, 's')
            A.rect(21, 15, 21, 20, 't')
            A.rect(20, 16, 21, 17, 'M')
            A.rect(20, 13, 21, 14, 's')
        elif act == 'strike':
            y = 22 + dy
            W.line(20, y, 27, y, 'm')
            W.stamp(axe_h, 24, y - 4)
            arm(A, 20, 23, y - 1)
            A.rect(23, y - 1, 24, y, 's')
        else:
            diag(W, 20, 25, 7, 1, -1, 'm')
            W.stamp(axe, 22, 14)
            arm(A, 19, 22, 22)
            A.rect(22, 22, 23, 23, 's')
        c.over(W)
        c.over(A, ol=act != 'idle' and act != 'walk')

    return dict(head=head, head_off=(-2, -3), body=body, body_off=(-1, 0),
                legs=legs(LEGS, a='s', A='t', f='M', F='u'), front=front)


# =====================================================================
# 3. hero_blastcap  - stout sapper under a red mushroom cap, bomb
# =====================================================================
@hero('hero_blastcap')
def _blastcap():
    head = G('''
....irrrrrrr....
..iirwwrrrrrrr..
.irrrwwrrrrwwrR.
irrrrrrrrrrwwrRR
rwwrrrrrrrrrrrRR
rwwrrrrwwrrrrRRR
RRrrrrrwwrrRRRRR
.cccSccScccSccS.
...csssskssks...
...csssskssks...
...cccsssstcc...
...cccccccccS...
....ScccccSS....
.....SSccSS.....
''')
    body = G('''
dddddddd
gddddddD
gddddddD
.gddddDD
.MMYMMMM
.gddddDD
.gddddDD
''')
    bomb = G('''
.NNN.
NgDNN
NDNNN
NNNNN
.NNN.
''')

    def put_bomb(L, x, y, f):
        L.stamp(bomb, x, y)
        L.px(x + 3, y - 1, 'm')
        L.px(x + 4, y - 2, 'y' if f % 2 == 0 else 'o')
        L.glow(x + 5, y - 3, 'w' if f % 2 == 0 else 'y')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            put_bomb(W, 21 + dx, 21 + dy, f)
            A.rect(19 + dx, 24 + dy, 21 + dx, 25 + dy, 'g')
            A.rect(21 + dx, 25 + dy, 22 + dx, 26 + dy, 's')
        elif act == 'wind':
            put_bomb(W, 7, 5, f)
            A.rect(10, 10, 11, 11, 's')
            A.rect(11, 12, 12, 12, 'g')
        elif act == 'strike':
            put_bomb(W, 26, 11, f)
            diag(A, 20, 23, 4, 1, -1, 'g')
            diag(A, 20, 24, 4, 1, -1, 'd')
            A.rect(24, 19, 25, 20, 's')
        else:
            A.rect(19 + dx, 24, 22 + dx, 24, 'g')
            A.rect(19 + dx, 25, 22 + dx, 25, 'd')
            A.rect(23 + dx, 24, 24 + dx, 25, 's')
        c.over(W)
        c.over(A)

    return dict(head=head, head_off=(-3, 2), body=body, body_off=(0, 2),
                legs=legs(LEGS, a='d', A='D', f='M', F='u'), front=front,
                motion=MOTION_THROW)


# =====================================================================
# 4. hero_prism_caster  - purple robe, pointed hat, prism staff
# =====================================================================
@hero('hero_prism_caster')
def _prism_caster():
    head = G('''
....pP........
....ppP.......
...ippPP......
...ipppPP.....
..ippppPPP....
..ipppppPPP...
.iippppppPPP..
.yyyyyYYYYYY..
ipppppppppPPPP
.PPPPPPPPPPPN.
..DDDtttttts..
..DDssssssss..
..DDsssksskS..
..DNsssksskS..
..DNssssssss..
..DNtssssss...
..D..tttttt...
''')
    body = G('''
pppppppP
ipppppPP
ippYppPP
.ppppppP
.YYyYYYY
.ppppPPP
.ppppPPP
''')
    crystal = G('''
..C..
.CwC.
CwCCb
.CCb.
..b..
''')

    def sleeve(A, x0, x1, y):
        A.rect(x0, y, x1, y + 1, 'p')
        A.rect(x0, y + 2, x1, y + 2, 'P')
        A.rect(x1 + 1, y, x1 + 2, y + 1, 's')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            x = 23 + dx
            W.line(x, 11 + dy, x, 29 if act == 'idle' else 28, 'm')
            W.rect(x - 1, 10 + dy, x + 1, 10 + dy, 'Y')
            W.stamp(crystal, x - 2, 5 + dy)
            sleeve(A, x - 4, x - 2, 21 + dy)
        elif act == 'wind':
            x = 22 + dx
            W.line(x, 8, x, 25, 'm')
            W.rect(x - 1, 7, x + 1, 7, 'Y')
            W.stamp(crystal, x - 2, 2)
            A.rect(x - 3, 17, x - 2, 20, 'p')
            A.rect(x - 3, 21, x - 2, 21, 'P')
            A.rect(x - 1, 17, x, 18, 's')
        elif act == 'strike':
            y = 21 + dy
            W.line(16 + dx, y, 24 + dx, y, 'm')
            W.rect(25, y - 1, 25, y + 1, 'Y')
            W.stamp(recolor(crystal, {'b': 'C', 'C': 'w'}), 26, y - 2)
            sleeve(A, 17 + dx, 19 + dx, y - 1)
            for q in ((28, y - 4), (30, y - 3), (30, y + 3), (27, y + 4), (24, y - 3)):
                W.glow(q[0], q[1], 'C')
            W.glow(31, y, 'w'); W.glow(28, y - 5, 'w')
        else:
            diag(W, 18, 26, 8, 1, -1, 'm')
            W.px(26, 18, 'Y'); W.px(25, 18, 'Y'); W.px(26, 19, 'Y')
            W.stamp(crystal, 25, 13)
            A.rect(18, 21, 20, 22, 'p')
            A.rect(18, 23, 19, 23, 'P')
            A.rect(21, 22, 22, 23, 's')
        c.over(W)
        c.over(A, ol=False)

    return dict(head=head, head_off=(-2, -7), body=body,
                legs=legs(ROBE, a='p', A='P', x='P', f='N'), front=front,
                motion=MOTION_CAST)


# =====================================================================
# 5. hero_dawn_mystic  - blonde priestess, white/gold robe, sun staff
# =====================================================================
@hero('hero_dawn_mystic')
def _dawn_mystic():
    head = G('''
...yyyyyy..
..yywyyyyy.
.yywyyyyyyY
.yyyyyyyyys
.yyyYYsssss
.yyYsskssks
.yyYsskssks
.yyYsssssss
yyyYtssssst
yyYY.tttt..
yyY........
yyY........
yYY........
.yY........
.Y.........
''')
    body = G('''
wwwwwwwl
wwwwYwwl
wwwwYwll
.wwwYwll
.YYyYYYY
.wwwYwlg
.wwwYwlg
''')
    sun = G('''
...y...
..yyy..
.ywyyY.
yyyyyYy
.yyyYY.
..YYY..
''')
    sun_lit = recolor(sun, {'y': 'w', 'Y': 'y'})

    def back(c, f, dx, dy, act):
        L = Cv()
        for x in range(13, 19):
            L.glow(x + dx, 6 + dy, 'y')
        L.glow(12 + dx, 7 + dy, 'Y'); L.glow(19 + dx, 7 + dy, 'Y')
        L.glow(15 + dx, 6 + dy, 'w')
        c.over(L)

    def sleeve(A, x0, x1, y):
        A.rect(x0, y, x1, y + 1, 'w')
        A.rect(x0, y + 2, x1, y + 2, 'l')
        A.rect(x1, y, x1, y + 2, 'Y')
        A.rect(x1 + 1, y, x1 + 2, y + 1, 's')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        x = 24 + dx
        if act in ('idle', 'walk'):
            W.line(x, 10 + dy, x, 29 if act == 'idle' else 28, 'm')
            W.stamp(sun, x - 3, 4 + dy)
            tw = ((-3, 4), (3, 4), (-3, 10), (3, 10)) if f % 2 == 0 else ((-4, 7), (4, 7), (0, 2))
            for q in tw:
                W.glow(x + q[0], q[1] + dy, 'y')
            sleeve(A, x - 5, x - 2, 21 + dy)
        elif act == 'wind':
            W.line(x, 14, x, 29, 'm')
            W.stamp(sun, x - 3, 7)
            sleeve(A, x - 4, x - 2, 22)
        elif act == 'strike':
            W.line(x, 8, x, 24, 'm')
            W.stamp(sun_lit, x - 3, 1)
            A.rect(x - 3, 15 + dy, x - 2, 20 + dy, 'w')
            A.rect(x - 2, 16 + dy, x - 2, 20 + dy, 'l')
            A.rect(x - 3, 15 + dy, x - 2, 15 + dy, 'Y')
            A.rect(x - 1, 14 + dy, x, 15 + dy, 's')
            for q in ((x - 5, 4), (x + 5, 4), (x - 4, 8), (x + 4, 8), (x - 4, 0), (x + 4, 0), (x, 0)):
                W.glow(q[0], q[1], 'y')
            W.glow(x - 6, 2, 'w'); W.glow(x + 6, 6, 'w')
        else:
            W.line(x, 10, x, 27, 'm')
            W.stamp(sun, x - 3, 3)
            sleeve(A, x - 4, x - 2, 20)
            W.glow(x - 5, 3, 'y'); W.glow(x + 5, 8, 'y')
        c.over(W)
        c.over(A, ol=False)

    return dict(head=head, head_off=(-1, 0), body=body,
                legs=legs(ROBE, a='w', A='l', x='Y', f='m'), back=back, front=front,
                motion=MOTION_CAST)


# =====================================================================
# 6. hero_frost_matron  - ice witch, cyan robe, icy crown, snowflake staff
# =====================================================================
@hero('hero_frost_matron')
def _frost_matron():
    head = G('''
...w..w..w.
...C..C..C.
..CCwCCwCCb
..lwwwwwwl.
.lwwwwwwwwl
.lwwwwwwsss
.lwwlssssss
.lwlssBssBs
.lwlssBssBs
.lwlsssssss
llwltssssst
lwwl.tttt..
lwl........
lwl........
lwl........
.ll........
.l.........
''')
    body = G('''
wwwwwwww
CwwwwwwC
CCCwCCCb
.CCCCCCb
.CCCCCbb
.wCCCCbb
.CCCCCbb
''')
    flake = G('''
...C...
.C.w.C.
..CwC..
CwwwwwC
..CwC..
.C.w.C.
...C...
''')

    def sleeve(A, x0, x1, y):
        A.rect(x0, y, x1, y + 1, 'C')
        A.rect(x0, y + 2, x1, y + 2, 'b')
        A.rect(x1, y, x1, y + 2, 'w')
        A.rect(x1 + 1, y, x1 + 2, y + 1, 's')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        x = 24 + dx
        if act in ('idle', 'walk'):
            W.line(x, 11 + dy, x, 29 if act == 'idle' else 28, 'g')
            W.stamp(flake, x - 3, 4 + dy)
            sleeve(A, x - 5, x - 2, 21 + dy)
        elif act == 'wind':
            W.line(x, 8, x, 25, 'g')
            W.stamp(flake, x - 3, 1)
            A.rect(x - 3, 17, x - 2, 20, 'C')
            A.rect(x - 3, 21, x - 2, 21, 'b')
            A.rect(x - 3, 17, x - 2, 17, 'w')
            A.rect(x - 1, 16, x, 17, 's')
        elif act == 'strike':
            diag(W, 18, 25, 8, 1, -1, 'g')
            W.stamp(recolor(flake, {'C': 'w'}), 24, 12)
            A.rect(18, 21, 20, 22, 'C')
            A.rect(18, 23, 19, 23, 'b')
            A.rect(20, 21, 20, 22, 'w')
            A.rect(21, 21, 22, 22, 's')
            for q in ((31, 13), (30, 20), (26, 21), (29, 23), (23, 11)):
                W.glow(q[0], q[1], 'C')
            W.glow(31, 17, 'w'); W.glow(28, 22, 'w'); W.glow(27, 10, 'w')
        else:
            diag(W, 19, 27, 5, 1, -1, 'g')
            W.line(23, 13, 23, 22, 'g')
            W.stamp(flake, 20, 7)
            sleeve(A, 19, 21, 21)
            W.glow(27, 12, 'C'); W.glow(26, 15, 'w')
        c.over(W)
        c.over(A, ol=False)

    return dict(head=head, head_off=(-1, -3), body=body,
                legs=legs(ROBE, a='C', A='b', x='w', f='B'), front=front,
                motion=MOTION_CAST)


# =====================================================================
# 7. hero_gulp_ooze  - big green slime with a huge mouth (not a humanoid)
# =====================================================================
def _dome(w, h):
    k = int(h * 0.5)
    out = []
    for i in range(h):
        if i < k:
            t = (k - i - 0.5) / k
            ww = w * math.sqrt(1 - t * t)
        else:
            ww = w
        out.append(max(4, int(ww / 2 + 0.5) * 2))
    out[-1] = w - 2
    return out


OOZE_GRIN = G('''
uwwuwwuwwuwwuwu
uuuuuuuuuuuuuuu
.uuurrrrrruuuu.
..uuuirrrruuu..
....uuuuuuu....
''')
OOZE_SHUT = G('''
u.............u
uuwwuwwuwwuwwuu
..uuuuuuuuuuu..
''')
OOZE_OPEN = G('''
.uuuuuuuuuuuuu.
uwwuwwuwwuwwuwu
uwuuwuuwuuwuuwu
uuuuuuuuuuuuuuu
uuuuuuuuuuuuuuu
uuuurrrrrrruuuu
uuurrirrrrrruuu
uwurrrrrrrrruwu
uwwuwwuwwuwwuwu
.uuuuuuuuuuuuu.
''')
OOZE_EYE = G('''
www
wwk
wwk
''')
OOZE_SQUINT = G('''
k..
.kk
k..
''')


def ooze(f):
    # w, h, cx, lean, mouth, eyes, bottom taper
    P = [
        (22, 18, 16, 0, 'grin', 'open', None),
        (24, 17, 16, 0, 'grin', 'open', None),
        (24, 16, 16, 0, 'shut', 'open', None),
        (20, 20, 16, 1, 'grin', 'open', None),
        (18, 22, 17, 1, 'grin', 'open', (16, 14, 12)),
        (26, 15, 16, 0, 'shut', 'squint', None),
        (24, 16, 15, -1, 'shut', 'squint', None),
        (22, 20, 19, 2, 'open', 'open', None),
        (22, 18, 17, 0, 'grin', 'open', None),
    ][f]
    w, h, cx, lean, mouth, eyes, taper = P
    widths = _dome(w, h)
    if taper:
        widths[-len(taper):] = taper
    top = 30 - h
    c = Cv()
    shift = lambda i: int(round(lean * (h - 1 - i) / float(h)))
    for i, ww in enumerate(widths):
        y = top + i
        x0 = cx - ww // 2 + shift(i)
        for x in range(x0, x0 + ww):
            s = (x - x0) / float(ww)
            t = i / float(h)
            v = s + t * 0.55
            ch = 'e'
            if v > 1.32:
                ch = 'G'
            elif v > 1.08 or i >= h - 2:
                ch = 'E'
            if i >= h - 1 and s > 0.6:
                ch = 'G'
            c.px(x, y, ch)
    # specular highlights, top-left
    for i, off, n in ((2, 2, 2), (3, 2, 1), (5, 1, 1)):
        ww = widths[i]
        x0 = cx - ww // 2 + shift(i)
        for j in range(n):
            c.px(x0 + off + j, top + i, 'w')
    # face
    ei = max(3, int(round(h * 0.22)))
    ey = top + ei
    fs = shift(ei)
    E = Cv()
    eye = OOZE_EYE if eyes == 'open' else OOZE_SQUINT
    E.stamp(eye, cx - 2 + fs, ey)
    E.stamp(eye, cx + 5 + fs, ey)
    c.over(E, ol=eyes == 'open')
    M = Cv()
    if mouth == 'grin':
        M.stamp(OOZE_GRIN, cx - 6 + fs, ey + 5)
    elif mouth == 'shut':
        M.stamp(OOZE_SHUT, cx - 6 + fs, ey + 5)
    else:
        M.stamp(OOZE_OPEN, cx - 6 + fs, ey + 4)
        for q in ((cx + 12, ey + 6), (cx + 12, ey + 11)):
            pass
    c.over(M, ol=False)
    return c.finish()


HEROES['hero_gulp_ooze'] = ooze


# =====================================================================
# 8. hero_storm_colossus  - burly white-bearded titan, toga, lightning
# =====================================================================
@hero('hero_storm_colossus')
def _storm_colossus():
    head = G('''
..wwwwww..
.wwwwwwwwl
wwYyYYyYYY
wwlSSSSSSS
wwSSwwSwwS
wtSSSkSSkS
wlSSSkSSkS
wwwSSSSStS
wwwwwwwwww
lwwwwwwwwl
.lwwwwwwl.
..lllll...
''')
    body = G('''
bbYSSSSSSS
bbbYSSSSSS
BbbbYSSSSt
BbbbbYSttt
.BbbbbYSSt
.YYyYYYYYY
.bbbbbbbbB
.bbbbbbbBB
.bbBbbbbBB
.BbBbbbbBB
''')
    bolt = G('''
...yy
..yw.
.yw..
ywyyy
..wy.
.yy..
yY...
Y....
''')
    bolt_h = G('''
Y...y....
Yy.yw....
.yyywwyy.
...y.yywy
.......yy
''')

    def L2(table):
        out = {}
        for k, rows in table.items():
            top = recolor(rows[:2], {'a': 'b', 'A': 'B'})
            low = recolor(rows[2:], {'a': 'S', 'A': 't', 'f': 'Y', 'F': 'n'})
            out[k] = top + low
        return out

    def back(c, f, dx, dy, act):
        # far arm hanging behind the torso makes him read broad-shouldered
        L = Cv()
        sw = 1 if f in (2, 6) else (-1 if f == 4 else 0)
        x, y = 9 + dx, 18 + dy
        L.rect(x, y, x + 1, y + 3, 'S')
        L.rect(x + 1, y + 1, x + 1, y + 3, 't')
        L.rect(x - sw, y + 4, x + 1 - sw, y + 5, 'S')
        L.px(x - sw, y + 3, 'Y'); L.px(x + 1 - sw, y + 3, 'Y')
        c.over(L)

    def arm_h(A, x0, x1, y):
        A.rect(x0, y, x1, y + 1, 'S')
        A.rect(x0, y + 2, x1, y + 2, 't')
        A.rect(x1 - 1, y, x1 - 1, y + 2, 'Y')
        A.rect(x1 + 1, y, x1 + 2, y + 2, 'S')
        A.rect(x1 + 1, y + 2, x1 + 2, y + 2, 't')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            W.stamp(bolt, 22 + dx, 10 + dy)
            arm_h(A, 20 + dx, 21 + dx, 18 + dy)
        elif act == 'wind':
            W.stamp(bolt_h, 16, 4)
            A.rect(20, 12, 22, 17, 'S')
            A.rect(22, 12, 22, 17, 't')
            A.rect(20, 12, 22, 12, 'Y')
            A.rect(20, 9, 22, 11, 'S')
            A.rect(22, 10, 22, 11, 't')
        elif act == 'strike':
            W.stamp(bolt_h, 22, 10)
            arm_h(A, 21, 25, 17 + dy)
            for q in ((21, 9), (25, 16), (30, 15), (27, 8)):
                W.glow(q[0], q[1], 'y')
            W.glow(31, 11, 'w'); W.glow(20, 12, 'w')
        else:
            arm_h(A, 20, 23, 19)
            W.glow(27, 18, 'y'); W.glow(28, 21, 'y'); W.glow(26, 16, 'w')
        c.over(W)
        c.over(A)

    return dict(head=head, head_off=(0, -3), body=body, body_off=(-1, -3),
                legs=L2(LEGS), back=back, front=front, motion=MOTION_THROW)


# =====================================================================
# 9. hero_veilknife  - hooded assassin, red scarf, twin daggers
# =====================================================================
@hero('hero_veilknife')
def _veilknife():
    head = G('''
....PPPP...
..PPpPPPPP.
.PPpPPPPPPP
.PpPPPPPPNN
.PPPNNNNNNN
.PPNttkttkt
.PPNsskssks
.PPrrrrrrrr
PPrrrRrrrrR
.NRrrRRRRR.
''')
    body = G('''
RrrrrrRR
DDNNNNNN
DNNDNNNN
.DNNNNNN
.mmmYmmm
.DNNNNNN
.DNNNNNN
''')
    cloak = G('''
.PPP
PPPP
PPPN
PPPN
PPNN
PPNN
PNN.
.N..
''')
    cloak2 = G('''
..PPP
.PPPP
PPPPN
PPPN.
PPNN.
PNN..
PN...
''')
    cloak_fly = G('''
....PPPPP
.PPPPPPPP
PPPPPPNNN
.PPNNNN..
...NN....
''')

    def back(c, f, dx, dy, act):
        L = Cv()
        bx, by = 12 + dx, 19 + dy
        if act == 'strike':
            L.stamp(cloak_fly, bx - 8, by + 1)
            L.rect(bx - 4, by - 1, bx, by - 1, 'r')
            L.rect(bx - 7, by - 2, bx - 4, by - 2, 'r')
            L.rect(bx - 6, by - 1, bx - 4, by - 1, 'R')
            L.px(bx - 8, by - 3, 'r')
            for x in range(2, 8):
                L.glow(x, 14 + dy, 'w')
            for x in range(1, 6):
                L.glow(x, 27, 'l')
        else:
            flut = f in (3, 5, 8)
            L.stamp(cloak2 if flut else cloak, bx - (3 if flut else 2), by + 1)
            # scarf tail
            L.rect(bx - 2, by, bx, by, 'r')
            if flut:
                L.px(bx - 3, by - 1, 'r'); L.px(bx - 4, by - 1, 'r'); L.px(bx - 5, by - 2, 'R')
            else:
                L.px(bx - 3, by + 1, 'r'); L.px(bx - 4, by + 1, 'R'); L.px(bx - 4, by + 2, 'R')
            # back-hand dagger (reverse grip)
            if act == 'wind':
                L.rect(bx - 2, by - 6, bx - 1, by - 5, 's')
                diag(L, bx - 3, by - 7, 4, -1, -1, 'w')
            else:
                pass
        c.over(L)

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        sx, sy = 18 + dx, 21 + dy
        if act in ('idle', 'walk', 'rec'):
            # far hand: second dagger held low, pointing forward
            B = Cv()
            B.rect(sx + 2, sy + 3, sx + 3, sy + 4, 't')
            B.px(sx + 4, sy + 3, 'Y'); B.px(sx + 4, sy + 4, 'Y')
            B.rect(sx + 5, sy + 4, sx + 7, sy + 4, 'l')
            B.px(sx + 8, sy + 4, 'w')
            c.over(B)
        if act in ('idle', 'walk'):
            A.rect(sx, sy, sx + 2, sy + 1, 'D')
            A.rect(sx, sy + 1, sx + 2, sy + 1, 'N')
            A.rect(sx + 3, sy, sx + 4, sy + 1, 's')
            W.px(sx + 5, sy - 1, 'Y'); W.px(sx + 4, sy - 1, 'Y')
            diag(W, sx + 5, sy - 2, 4, 1, -1, 'w')
            diag(W, sx + 6, sy - 2, 3, 1, -1, 'l')
        elif act == 'wind':
            A.rect(sx, sy, sx + 1, sy + 1, 'D')
            A.rect(sx + 2, sy, sx + 3, sy + 1, 's')
            W.px(sx + 4, sy, 'Y'); W.px(sx + 4, sy + 1, 'Y')
            W.rect(sx + 5, sy, sx + 8, sy, 'w')
            W.rect(sx + 5, sy + 1, sx + 7, sy + 1, 'l')
        elif act == 'strike':
            A.rect(sx, sy, sx + 3, sy + 1, 'D')
            A.rect(sx, sy + 1, sx + 3, sy + 1, 'N')
            A.rect(sx + 4, sy, sx + 5, sy + 1, 's')
            W.rect(sx + 6, sy - 1, sx + 6, sy + 2, 'Y')
            W.rect(sx + 7, sy, 30, sy, 'w')
            W.rect(sx + 7, sy + 1, 29, sy + 1, 'l')
        else:
            A.rect(sx, sy, sx + 2, sy + 1, 'D')
            A.rect(sx + 3, sy, sx + 4, sy + 1, 's')
            W.px(sx + 5, sy, 'Y'); W.px(sx + 5, sy + 1, 'Y')
            W.rect(sx + 6, sy, sx + 9, sy, 'w')
            W.rect(sx + 6, sy + 1, sx + 8, sy + 1, 'l')
        c.over(W)
        c.over(A)

    motion = MOTION[:6] + [
        (-2, 1, 'stand', 0, 'wind'),
        (3, 1, 'w0', 2, 'strike'),
        (1, 0, 'stand', 0, 'rec'),
    ]
    return dict(head=head, head_off=(-1, -1), body=body,
                legs=legs(LEGS, a='D', A='N', f='P', F='N'), back=back, front=front,
                motion=motion)


# =====================================================================
# 10. hero_vial_tosser  - alchemist, goggles, green coat, satchel, flask
# =====================================================================
@hero('hero_vial_tosser')
def _vial_tosser():
    head = G('''
..n.nn.n..
.nnnnnnnn.
nnonnnnnnn
nnnMgCCgCC
nnOMgCwgCw
nOOsssssss
nOssskssks
.Ossskssks
.Otsssssss
..ttsssst.
...ttttt..
''')
    body = G('''
eeeewwEE
eeeMewEE
eeEEMEEG
.eEEEMEG
.mmEEEMG
.mMmEEEG
.mmmEEGG
''')
    flask = G('''
..m..
.lwl.
.lCl.
.rrr.
rirrR
rrrrR
.RRR.
''')
    flask_h = G('''
.rr....
rrir.l.
rrrrCwm
RrrR.l.
.RR....
''')

    def bubbles(L, x, y, f):
        if f % 2 == 0:
            L.glow(x, y, 'i'); L.glow(x + 2, y - 2, 'w')
        else:
            L.glow(x + 1, y - 1, 'i'); L.glow(x - 1, y - 3, 'w')

    def back(c, f, dx, dy, act):
        if act != 'wind':
            return
        L = Cv()
        L.stamp(flask, 5, 5)
        bubbles(L, 7, 3, f)
        L.rect(8, 12, 9, 13, 's')
        L.rect(9, 14, 10, 17, 'e')
        L.rect(10, 18, 11, 20, 'e')
        c.over(L)

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            W.stamp(flask, 22 + dx, 14 + dy)
            bubbles(W, 24 + dx, 12 + dy, f)
            A.rect(19 + dx, 21 + dy, 21 + dx, 22 + dy, 'e')
            A.rect(19 + dx, 23 + dy, 21 + dx, 23 + dy, 'E')
            A.rect(22 + dx, 21 + dy, 23 + dx, 22 + dy, 's')
        elif act == 'wind':
            return
        elif act == 'strike':
            W.stamp(flask_h, 24, 9)
            W.glow(23, 13, 'i'); W.glow(22, 15, 'r'); W.glow(31, 8, 'w')
            diag(A, 20, 22, 4, 1, -1, 'e')
            diag(A, 20, 23, 4, 1, -1, 'E')
            A.rect(24, 18, 25, 19, 's')
        else:
            A.rect(19 + dx, 22, 22 + dx, 23, 'e')
            A.rect(19 + dx, 24, 22 + dx, 24, 'E')
            A.rect(23 + dx, 22, 24 + dx, 23, 's')
        c.over(W)
        c.over(A, ol=act == 'strike')

    return dict(head=head, head_off=(0, -1), body=body,
                legs=legs(LEGS, a='d', A='D', f='M', F='u'), back=back, front=front,
                motion=MOTION_THROW)


# =====================================================================
# 11. hero_tidebreaker  - teal scale armour, fin helm, trident
# =====================================================================
@hero('hero_tidebreaker')
def _tidebreaker():
    head = G('''
.C........
CCb.C.....
CCbCCb.C..
CCbCCbCCb.
.EEEEGGGG.
EeEEEEGGGG
EEEEEGGGGT
EEGbbbbbbb
EGTtttttts
.EGsskssks
.EGsskssks
.EGtssssss
..GGtssst.
...TTttt..
''')
    body = G('''
EEEGGGGT
EECGCGGT
EGGCGCGT
.GCGCGTT
.YYyYYYY
.EGGGGTT
.EGGGGTT
''')
    tri = G('''
w.w.w
y.y.y
y.y.y
yyyyY
..Y..
''')
    tri_h = G('''
.yyyw
.y...
Yyyyw
.y...
.Yyyw
''')

    def gaunt(A, x0, x1, y):
        A.rect(x0, y, x1, y, 'E')
        A.rect(x0, y + 1, x1, y + 1, 'G')
        A.rect(x1 + 1, y, x1 + 2, y + 1, 's')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            x = 23 + dx
            W.line(x, 9 + dy, x, 29 if act == 'idle' else 28, 'Y')
            W.stamp(tri, x - 2, 4 + dy)
            gaunt(A, x - 4, x - 2, 21 + dy)
        elif act == 'wind':
            y = 21
            W.line(6, y, 20, y, 'Y')
            W.stamp(tri_h, 21, y - 2)
            gaunt(A, 14, 15, y - 1)
        elif act == 'strike':
            y = 21 + dy
            W.line(13, y, 25, y, 'Y')
            W.stamp(tri_h, 26, y - 2)
            gaunt(A, 20, 22, y - 1)
            W.glow(31, y - 3, 'w'); W.glow(31, y + 3, 'w')
        else:
            y = 22
            W.line(10, y, 23, y, 'Y')
            W.stamp(tri_h, 24, y - 2)
            gaunt(A, 18, 20, y - 1)
        c.over(W)
        c.over(A)

    return dict(head=head, head_off=(0, -4), body=body,
                legs=legs(LEGS, a='G', A='T', f='d', F='D'), front=front)


# =====================================================================
# 12. hero_spark_sage  - old sage, orange robe, long beard, spark wand
# =====================================================================
@hero('hero_spark_sage')
def _spark_sage():
    head = G('''
...ssss...
..scsssss.
.lssssssss
wlsswwswws
wwssskssks
wwlsskssks
wwwssssstt
wwwwwwwwww
lwwwwwwwww
.lwwwwwwwl
.lwwwwwwl.
..lwwwwwl.
..lwwwwl..
...lwwl...
....ll....
''')
    body = G('''
oooooooO
YooooooO
ooooooOO
.oooooOO
.YYYYYYY
.oooooOO
.oooooOO
''')

    def spark(L, x, y, big, f):
        if big:
            L.px(x, y, 'w')
            for d in (1, 2):
                for q in ((d, 0), (-d, 0), (0, d), (0, -d)):
                    L.px(x + q[0], y + q[1], 'y' if d == 1 else 'Y')
            for q in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                L.px(x + q[0], y + q[1], 'y')
        else:
            L.px(x, y, 'w')
            pts = ((1, 0), (-1, 0), (0, 1), (0, -1)) if f % 2 == 0 else ((1, 1), (-1, -1), (1, -1), (-1, 1))
            for q in pts:
                L.glow(x + q[0], y + q[1], 'y')

    def sleeve(A, x0, x1, y):
        A.rect(x0, y, x1, y + 1, 'o')
        A.rect(x0, y + 2, x1, y + 2, 'O')
        A.rect(x1 + 1, y, x1 + 2, y + 1, 's')

    def front(c, f, dx, dy, act):
        W, A = Cv(), Cv()
        if act in ('idle', 'walk'):
            x, y = 19 + dx, 21 + dy
            sleeve(A, x, x + 2, y)
            diag(W, x + 5, y - 1, 3, 1, -1, 'm')
            spark(W, x + 8, y - 4, False, f)
        elif act == 'wind':
            A.rect(19, 15, 20, 20, 'o')
            A.rect(20, 15, 20, 20, 'O')
            A.rect(20, 13, 21, 14, 's')
            diag(W, 22, 12, 3, 1, -1, 'm')
            spark(W, 25, 9, False, f)
            W.glow(27, 7, 'y')
        elif act == 'strike':
            y = 20 + dy
            sleeve(A, 19 + dx, 22 + dx, y)
            W.rect(25 + dx, y, 26 + dx, y, 'm')
            spark(W, 28, y, True, f)
            for q in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, -2), (2, -2), (-2, 2)):
                W.glow(28 + q[0], y + q[1], 'y')
            for q in ((25, y - 5), (31, y - 4), (31, y + 3), (26, y + 5), (23, y - 3)):
                W.glow(q[0], q[1], 'y')
            W.glow(29, y - 6, 'o'); W.glow(30, y + 5, 'o'); W.glow(31, y, 'w')
        else:
            sleeve(A, 19, 21, 22)
            diag(W, 24, 24, 3, 1, 1, 'm')
            W.glow(28, 25, 'y'); W.glow(29, 22, 'o'); W.glow(27, 20, 'y')
        c.over(W)
        c.over(A, ol=False)

    return dict(head=head, head_off=(0, 1), body=body,
                legs=legs(ROBE, a='o', A='O', x='Y', f='M'), front=front,
                motion=MOTION_CAST)


# canonical order (matches the GDD roster order used by the game)
ORDER = [
    'hero_banner_guard', 'hero_whirl_axe', 'hero_blastcap', 'hero_prism_caster',
    'hero_dawn_mystic', 'hero_frost_matron', 'hero_gulp_ooze', 'hero_storm_colossus',
    'hero_veilknife', 'hero_vial_tosser', 'hero_tidebreaker', 'hero_spark_sage',
]
HEROES = {k: HEROES[k] for k in ORDER}
