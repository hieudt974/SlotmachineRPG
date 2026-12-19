"""Elite + boss enemies (48px cell): orc warband, facing right.  Code-drawn, no image model.

Stamps use pseudo palette keys so one drawing serves the elite and its boss ("warlord") variant:
  x/z = trim light/dark, h/H/i = cloth mid/dark/highlight, m/M = accent light/dark.
Elites map them to iron / navy cloth / dark red; bosses map steel -> crimson, leather -> black,
trim -> gold.
"""
import math
from pxl import L, Sprite, rnd, perp

CELL = 48
GY = 45          # lowest fill row of the feet (outline lands on row 46)

ELITE = {'x': 's', 'z': 'S', 'h': 'n', 'H': 'N', 'i': 'S', 'm': 'R', 'M': 'B'}
BOSS = {'c': 'r', 's': 'R', 'S': 'B', 'n': 'k',          # steel   -> crimson
        'b': 'n', 'B': 'N', 't': 'S', 'k': 'N',          # leather -> black
        'x': 'y', 'z': 'Y',                               # trim    -> gold
        'h': 'R', 'H': 'B', 'i': 'r', 'm': 'N', 'M': 'o'}
WELITE = {'x': 's', 'z': 'S'}
WBOSS = {'x': 'y', 'z': 'Y'}


# ---------------------------------------------------------------- weapon stamps (pointing right)
def wstamp(l, rows, grip, axis, hx, hy, d, flip=False, sub=None, ymax=None):
    """Draw a right-pointing weapon stamp along direction d with its (grip, axis) cell on the hand."""
    dx, dy = d
    n = math.hypot(dx, dy)
    m = max(abs(dx), abs(dy))
    ox, oy = perp(d)
    w = len(rows[0])
    i0, i1 = int(math.floor(-grip * m / n)), int(math.ceil((w - 1 - grip) * m / n))
    for i in range(i0, i1 + 1):
        col = grip + rnd(i * n / m)
        if not 0 <= col < w:
            continue
        px, py = hx + rnd(i * dx / m), hy + rnd(i * dy / m)
        for r, row in enumerate(rows):
            ch = row[col]
            if ch in '. ':
                continue
            k = (r - axis) * (-1 if flip else 1)
            y = py + k * oy
            if ymax is not None and y > ymax:
                continue
            l.px(px + k * ox, y, (sub or {}).get(ch, ch))


def pad(rows):
    w = max(len(r) for r in rows)
    return [r + '.' * (w - len(r)) for r in rows]


def halberd_rows(shaft=28):
    head = [".ccccccc...",
            "cwccccccc..",
            ".sccccccc..",
            "..sscccc...",
            "...ssccc...",
            "...sscc....",
            "bbxxssscccw",
            "BBzzSsss...",
            "..SSSs.....",
            "..SSs......",
            "...S......."]
    out = []
    for r, h in enumerate(head):
        pre = ('b' if r == 6 else 'B' if r == 7 else '.') * shaft
        out.append(pre + h)
    out[6] = 'z' + out[6][1:]
    out[7] = 'z' + out[7][1:]
    return out, 6


def greatsword_rows(blade=16):
    rows = ["......x",
            ".....xx" + "c" * (blade - 2),
            ".....xz" + "w" * (blade - 1) + "c",
            "zkkkkxz" + "c" * blade + "c",
            "zBBBBxz" + "s" * (blade - 1) + "s",
            ".....xz" + "S" * (blade - 2),
            "......z"]
    return pad(rows), 3


def club_rows():
    rows = ["..............c....c....",
            ".............ccb..ccb...",
            "...........BbbxbbbbxbB..",
            "........bbbbttxttttxtbB.",
            ".....bbbbbbbttxbbbbxbbBc",
            "kBbbbbbbbbbbbbxbbbbxbbBc",
            "kBBBBBBbbbbbbbzbbbbzbBB.",
            ".....BBBBBBBBbzbbbbzBBk.",
            "...........kBBzBBBBzBk..",
            ".............ccS..ccS...",
            "..............c....c...."]
    return rows, 5


def hammer_rows():
    rows = ["........xsssSSz.",
            "........xcssSSz.",
            "........xsssSnz.",
            "kBbbbbbbxssSSnz.",
            "kBBBBBBBxsSSnnz.",
            "........xsSSnnz.",
            "........xSSnnnz.",
            "........xSSnnnz."]
    return rows, 3


def scimitar_rows():
    rows = ["..........ccc..",
            "...x....cccwcc.",
            "kBBxccccwwwccs.",
            "kBBzsssssscs...",
            "...z..........."]
    return rows, 2


def crossbow_rows(loaded=True):
    if loaded:
        rows = ["............ss.....",
                "...........sscS....",
                "..........e.scS....",
                ".........e..scS....",
                "........e...scS....",
                "......ee....scS....",
                "....ee......scS....",
                "BbbbbbbbbbbbbxScccw",
                "BBBBkBBBBBBBBzS....",
                "BBB.ee......scS....",
                "......ee....scS....",
                "........e...scS....",
                ".........e..scS....",
                "..........e.scS....",
                "...........sscS....",
                "............ss....."]
    else:
        rows = ["............ss.....",
                "...........sscS....",
                "...........escS....",
                "...........escS....",
                "...........escS....",
                "...........escS....",
                "...........escS....",
                "BbbbbbbbbbbbbxS....",
                "BBBBkBBBBBBBBzS....",
                "BBB........escS....",
                "...........escS....",
                "...........escS....",
                "...........escS....",
                "...........escS....",
                "...........sscS....",
                "............ss....."]
    return rows, 7


# ---------------------------------------------------------------- shared parts
ORC_FACE = ["ggGGGGkkkGGGGkkG",
            "ggGGGGrrkGGGkrrG",
            "gggGGGyrGGGGGyrG",
            ".ggGGGGGGgGGGGGG",
            ".ggGGGGGgGGdGGGG",
            ".dggGwGGGGGGGwGg",
            ".dggGwkkkkkkkwg.",
            "..dggGGGGGGGGGg.",
            "....ddgggggggg.."]

HEAD_BARE = ["....GGGGGGGG....",
             "..GGGGGGGGGGG...",
             ".gGGGGGGGGGGGG..",
             ".gGGGGGGGGGGGGG."] + ORC_FACE

EAR = ["GG....",
       "gGGG..",
       ".gGGGG",
       "..gggg"]

PAULDRON = ["..xxxxx..",
            ".ccccccs.",
            "cwcccccsS",
            "ccccccssS",
            "cccccsssS",
            "zzzzzzzzz",
            ".ssssSSS."]

SPIKE_PAULDRON = ["...c.c...",
                  "..cc.cs..",
                  ".cccccss.",
                  "cwccccssS",
                  "ccccsssSS",
                  "zzzzzzzzz"]

HORN_NEAR = ["e....",
             "ee...",
             ".ea..",
             ".eaa.",
             "..aaq",
             "..aqq"]

HORN_FAR = ["....a",
            "...aa",
            "..aq.",
            ".aqq.",
            "aqq..",
            "qq..."]

CROWN = ["y..y..y..y.",
         "yy.yy.yy.yY",
         "yyyyyyyyyYY",
         "YrYYyYYrYYY"]


def ik(S, H, l1, l2, bend):
    dx, dy = H[0] - S[0], H[1] - S[1]
    d = math.hypot(dx, dy)
    if d < 0.01:
        return (S[0], S[1] + l1)
    dd = min(d, l1 + l2 - 0.01)
    a = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    ux, uy = dx / d, dy / d
    mx, my = S[0] + ux * a, S[1] + uy * a
    return (rnd(mx - uy * h * bend), rnd(my + ux * h * bend))


def arm(sp, S, H, cols, sub, inner='d', bend=1, l1=5, l2=6, w=3):
    up, fore, hand = [[sub.get(c, c) for c in pair] for pair in cols]
    E = ik(S, H, l1, l2, bend)
    l = L()
    l.line(S[0], S[1], E[0], E[1], up[0], up[1], w=w)
    l.line(E[0], E[1], H[0], H[1], fore[0], fore[1], w=w)
    l.rect(H[0] - 1, H[1] - 1, H[0] + 1, H[1] + 1, hand[0])
    l.px(H[0] + 1, H[1] + 1, hand[1]).px(H[0], H[1] + 1, hand[1]).px(H[0] + 1, H[1], hand[1])
    sp.add(l, inner)


def leg(sp, hipx, dx, lift, n, cols, boot, sub, inner='o', w=5):
    cols = [sub.get(c, c) for c in cols]
    boot = [sub.get(c, c) for c in boot]
    l = L()
    top = GY - 1 - n - 2
    for i in range(0, n + 2):
        t = max(0, i - 1) / float(n)
        x = hipx + rnd(dx * t)
        y = top + i - lift
        for k in range(w):
            l.px(x + k, y, cols[1] if k >= w - 2 else cols[0])
    fx = hipx + dx
    l.rect(fx, GY - 1 - lift, fx + w, GY - lift, boot[0])
    l.rect(fx, GY - lift, fx + w, GY - lift, boot[1])
    l.px(fx + w, GY - 1 - lift, boot[1])
    sp.add(l, inner)


SKIN_FAR = (('g', 'd'), ('g', 'd'), ('g', 'd'))
SKIN = (('G', 'g'), ('G', 'g'), ('G', 'g'))


def wdraw(sp, look, key, pos, d, grip, flip, wsub, ymax=None):
    rows, axis = look[key] if not isinstance(look[key], dict) else look[key]['rows']
    wl = L()
    wstamp(wl, rows, grip, axis, pos[0], pos[1], d, flip, wsub, ymax)
    sp.add(wl, 'o')


def orc(look, pose):
    """look: head, torso, sub, wsub, legs, arms, far_arm, pauldron, weapon(s), hooks back/hat/front
    pose: bob, lean, hd, hy, nl, fl, hand (weapon anchor rel. near shoulder), wd, grip, flip,
          nhand / ngrip (near hand elsewhere), fhand / fgrip (far hand), wbehind, wkey,
          w2 = dict(d, grip, flip) -> second weapon in the far hand"""
    sp = Sprite(CELL)
    sub = look.get('sub', ELITE)
    wsub = look.get('wsub', WELITE)
    bob, lean = pose.get('bob', 0), pose.get('lean', 0)
    n = look.get('leglen', 6)
    torso, head = look['torso'], look['head']
    th, tw = len(torso), len(torso[0])
    ox = look.get('ox', 0)
    tx0 = 23 - tw // 2 + ox
    tx, ty = tx0 + lean, GY - 1 - n - th + bob
    hx = tx + (tw - 16) // 2 + look.get('head_dx', 1) + pose.get('hd', 0)
    hy = ty - len(head) + look.get('neck', 2) + pose.get('hy', 0)
    S = (tx + 5, ty + 3)                               # near shoulder
    F = (tx + tw - 5, ty + 3)                          # far shoulder
    hd = pose.get('hand', (4, 7))
    W = (S[0] + hd[0], S[1] + hd[1])                   # weapon anchor
    d = pose.get('wd', (0, -1))
    grip = pose.get('grip', look.get('grip', 2))
    nn = math.hypot(*d)

    def wpoint(t):
        return (W[0] + rnd(t * d[0] / nn), W[1] + rnd(t * d[1] / nn))

    if 'nhand' in pose:
        NH = (S[0] + pose['nhand'][0], S[1] + pose['nhand'][1])
    else:
        NH = wpoint(pose.get('ngrip', 0))
    FH = None
    if pose.get('fgrip') is not None:
        FH = wpoint(pose['fgrip'])
    elif pose.get('fhand'):
        FH = (F[0] + pose['fhand'][0], F[1] + pose['fhand'][1])
    A = dict(tx=tx, ty=ty, hx=hx, hy=hy, S=S, F=F, W=W, NH=NH, FH=FH, pose=pose, sub=sub,
             tw=tw, th=th, head=head)
    wkey = pose.get('wkey', 'weapon')

    if look.get('back'):
        look['back'](sp, A)
    if pose.get('w2') and FH:
        w2 = pose['w2']
        wdraw(sp, look, 'weapon2', FH, w2['d'], w2.get('grip', 2), w2.get('flip', False), wsub)
    if FH:
        arm(sp, F, FH, look.get('far_arm', SKIN_FAR), sub, 'o', pose.get('fbend', 1))
    fl, nl = pose.get('fl', (0, 0)), pose.get('nl', (0, 0))
    lc = look['legs']
    leg(sp, tx0 + tw - 9, fl[0], fl[1], n, lc[2], lc[3], sub)
    leg(sp, tx0 + 3, nl[0], nl[1], n, lc[0], lc[1], sub)
    sp.add(L().stamp(torso, tx, ty, sub), 'o')
    if look.get('mid'):
        look['mid'](sp, A)

    def weapon():
        if look.get(wkey):
            wdraw(sp, look, wkey, W, d, grip, pose.get('flip', False), wsub, pose.get('ymax'))
            if pose.get('fgrip') is not None:          # far hand on the shaft
                sp.add(L().rect(FH[0] - 1, FH[1] - 1, FH[0] + 1, FH[1] + 1, 'g')
                       .px(FH[0] + 1, FH[1] + 1, 'd').px(FH[0], FH[1] + 1, 'd'), 'o')
    if pose.get('wbehind'):
        weapon()
    sp.add(L().stamp(head, hx, hy, sub), 'o')
    if look.get('ear', True):
        sp.add(L().stamp(EAR, hx - 3, hy + len(head) - 9), 'd')
    if look.get('hat'):
        look['hat'](sp, A)
    early = pose.get('front_early') and look.get('front')
    if early:
        look['front'](sp, A)
    if not pose.get('wbehind'):
        weapon()
    arm(sp, S, NH, look.get('arms', SKIN), sub, sub.get(look.get('arm_inner', 'd'), look.get('arm_inner', 'd')), pose.get('bend', 1))
    if look.get('pauldron'):
        sp.add(L().stamp(look['pauldron'], S[0] - 5, S[1] - 5, sub), 'o')
    if look.get('front') and not early:
        look['front'](sp, A)
    return sp


def cape(cols=('R', 'r', 'B'), hem='Y', length=17):
    def back(sp, A):
        f = A['pose'].get('flut', 0)
        l = L()
        x0, y0 = A['tx'] + 2, A['ty'] + 1
        for i in range(length):
            sway = rnd((1 + f) * i / 6.0)
            xa = x0 - 3 - sway
            for x in range(xa, x0 + 8):
                l.px(x, y0 + i, cols[1] if x <= xa + 1 else cols[0])
            l.px(xa + 3 + (i // 3) % 2, y0 + i, cols[2])
            if i == length - 1 and hem:
                for x in range(xa, x0 + 8):
                    l.px(x, y0 + i, hem)
        sp.add(l, 'o')
    return back


def poses(idle, wind, strike, recover, walk=None, stride=3):
    wk = walk or idle
    s = stride
    return [
        dict(idle),
        dict(idle, bob=1),
        dict(wk, nl=(s, 0), fl=(-s, 0), flut=1),
        dict(wk, nl=(0, 0), fl=(0, 2), bob=-1, flut=2),
        dict(wk, nl=(-s, 0), fl=(s, 0), flut=1),
        dict(wk, nl=(0, 2), fl=(0, 0), bob=-1, flut=2),
        dict(dict(lean=-2, nl=(-1, 0), fl=(2, 0)), **wind),
        dict(dict(lean=3, hd=1, nl=(-3, 0), fl=(4, 0), bob=1, flut=3), **strike),
        dict(dict(lean=1, nl=(-2, 0), fl=(2, 0), flut=1), **recover),
    ]


def frames(look, P):
    return [orc(look, p).image() for p in P]


def stamp_hook(rows, dx, dy, inner='o'):
    def hook(sp, A):
        sp.add(L().stamp(rows, A['hx'] + dx, A['hy'] + dy, A['sub']), inner)
    return hook


def hooks(*fs):
    def hook(sp, A):
        for f in fs:
            f(sp, A)
    return hook


# ---------------------------------------------------------------- shared armour stamps
TORSO_PLATE = ["....xxxxxxxxxxxx....",
               "..ccccccccsssssssS..",
               ".ccwccccccssssssssS.",
               "ccwcccccccsssssssSSS",
               "ccccccccccsssssssSSS",
               "cccccccccssssssssSSS",
               ".cccccccssssssssSSS.",
               ".zzzzzzzzzzzzzzzzzz.",
               "..kkkkkkkxxkkkkkkk..",
               "..ssssSssssSssssSS..",
               "..ssssSssssSssssSS..",
               "..sssSSsssSSsssSSS.."]

TORSO_BARE = ["....GGGGGGGGGGGG....",
              "..GGGGGGGGGGGGGGgg..",
              ".GGGGGGGGGGGGbbGGgg.",
              "GGGGGGGGGGGGbbGGgggg",
              "GGGGGGGgGGGbbGGggggg",
              "GGGGGGggggbbgggggggd",
              ".GGGGGGGGbbGgGGgggd.",
              ".gGGGGGGbbGGgGGggdd.",
              "..kkkkkkkxxkkkkkkk..",
              "..BbbbBbbbbBbbbbBk..",
              "..BbbbBbbbbBbbbBBk..",
              "..BBbbBBbbbBBbbBkk.."]

TORSO_LEATHER = ["....bbbbbbbbbbbb....",
                 "..tbbbbbbbbbbbbbBB..",
                 ".tbbbbbbbbbbbbbbBBB.",
                 "tbbbsbbbbsbbbbsbBBBB",
                 "bbbbbbbbbbbbbbbbBBBB",
                 "bbbbbbbbbbbbbbbBBBBB",
                 ".bbbsbbbbsbbbbsBBBB.",
                 ".bbbbbbbbbbbbbBBBBB.",
                 "..kkkkkkkxxkkkkkkk..",
                 "..BBBBBkBBBBBkBBBB..",
                 "..BbbbBkBbbbBkBbBB..",
                 "..BbbbBkBbbbBkBbBB.."]

TORSO_CLOTH = ["...hhhhhhhhhh...",
               ".hhihhhhhhhhHHH.",
               "hhihhhhhhmmhhHHH",
               "hhhhhhhhmmhhHHHH",
               "hhhhhhhmmhhhHHHH",
               ".hhhhhmmhhhHHHH.",
               ".hhhhmmhhhhHHHH.",
               ".kkkkkkxxkkkkkk.",
               ".mmmmmmmmmmmMMM.",
               ".HhhhHhhhHhhHHH.",
               ".HhhhHhhhHhhHHH."]

LEGS_PLATE = (('s', 'S'), ('S', 'n'), ('S', 'n'), ('n', 'N'))
LEGS_BARE = (('G', 'g'), ('B', 'k'), ('d', 'D'), ('k', 'N'))
LEGS_LEATHER = (('b', 'B'), ('B', 'k'), ('B', 'k'), ('k', 'N'))
LEGS_CLOTH = (('h', 'H'), ('H', 'N'), ('H', 'N'), ('N', 'o'))
ARMS_PLATE = (('G', 'g'), ('s', 'S'), ('G', 'g'))
ARMS_BRACER = (('G', 'g'), ('B', 'k'), ('G', 'g'))
ARMS_CLOTH = (('h', 'H'), ('h', 'H'), ('G', 'g'))
ARMS_CLOTH_FAR = (('H', 'N'), ('H', 'N'), ('g', 'd'))


# ---------------------------------------------------------------- champion (halberd)
HEAD_CHAMP = ["......xx........",
              "....cccccss.....",
              "..cccwccccssS...",
              ".cccwccccccssSS.",
              ".ccccccccccssSS.",
              "zzzzzzzzzzzzzzzz",
              "sSGGGGrrkGGGkrrz",
              "sSgGGGyrGGGGGyrz",
              "sSgGGGGGGgGGGGGG",
              "sSgGGGGGgGGdGGGG",
              ".SdgGwGGGGGGGwGg",
              ".SdgGwkkkkkkkwg.",
              "..SdgGGGGGGGGGg.",
              "....Sdgggggggg.."]


def champion(boss=False):
    look = dict(head=HEAD_CHAMP, torso=TORSO_PLATE, legs=LEGS_PLATE, arms=ARMS_PLATE,
                pauldron=PAULDRON, weapon=halberd_rows(), ear=False, arm_inner='n')
    if boss:
        look.update(sub=BOSS, wsub=WBOSS, back=cape(('N', 'n', 'o'), 'Y'),
                    hat=hooks(stamp_hook(HORN_NEAR, -2, -4), stamp_hook(HORN_FAR, 12, -4)))
    up = dict(hand=(16, 8), wd=(0, -1), grip=6, flip=True, fgrip=0, nhand=(1, 9))
    P = poses(up,
              wind=dict(hand=(3, 5), wd=(1, 0), grip=17, fgrip=9),
              strike=dict(hand=(10, 4), wd=(1, 0), grip=24, fgrip=-7, fbend=-1),
              recover=dict(hand=(7, 5), wd=(1, 0), grip=22, fgrip=7))
    return frames(look, P)


# ---------------------------------------------------------------- berserker (greatsword)
HEAD_BERSERK = ["....R.R.R.R.....",
                "...RrRrRrRrR....",
                "...RrrrrrrrRR...",
                "..GGRRRRRRRRGG..",
                ".gGGGGGGGGGGGG..",
                ".gGGGGGGGGGGGGG.",
                "ggGGGGkkkGGGGkkG",
                "ggGGGGrrkGGGkrrG",
                "gggGGGyrGGGGGyrG",
                ".ggGGGGGGgGGGGGG",
                ".ggGGGGGgGGdGGGG",
                ".dggGwGGGGGGGwGg",
                ".dggGwkkkkkkkwg.",
                "..dggGGGGGGGGGg.",
                "....ddgggggggg.."]

HEAD_WARLORD = ["...y..y..y..y...",
                "...yy.yy.yy.yY..",
                "...yyyyyyyyyyY..",
                "..GYrYYyYYYrYYG.",
                ".gGGGGGGGGGGGG..",
                ".gGGGGGGGGGGGGG."] + HEAD_BERSERK[6:]


def berserker(boss=False):
    look = dict(head=HEAD_BERSERK, torso=TORSO_BARE, legs=LEGS_BARE, arms=ARMS_BRACER,
                pauldron=SPIKE_PAULDRON, weapon=greatsword_rows())
    if boss:
        look.update(sub=BOSS, wsub=WBOSS, head=HEAD_WARLORD, back=cape(('R', 'r', 'B'), 'Y'))
    ready = dict(hand=(9, 8), wd=(1, -2), fgrip=2)
    P = poses(ready,
              wind=dict(hand=(1, 1), wd=(-1, -1), fgrip=2, lean=-1),
              strike=dict(hand=(6, 6), wd=(1, 0), fgrip=2, lean=1, hd=1),
              recover=dict(hand=(5, 3), wd=(2, 1), fgrip=2))
    return frames(look, P)


# ---------------------------------------------------------------- crossbow orc
HEAD_CAP = ["....bbbbbbbb....",
            "..bbtbbbbbbbBB..",
            ".bbtbbbbbbbbBBB.",
            ".bbbbbbbbbbBBBB.",
            "zxxxxxxxxxxxxzzz"] + ORC_FACE

QUIVER = ["r..w..r",
          "rr.ww.r",
          ".e.e.e.",
          "kBBBBBk",
          "kBBBBkk",
          ".kBBBk.",
          ".kBBkk.",
          "..kkk.."]


def crossbow(boss=False):
    def back(sp, A):
        sp.add(L().stamp(QUIVER, A['tx'] - 4, A['ty'] - 4), 'o')

    def front(sp, A):
        if A['pose'].get('flash'):
            x, y = A['W'][0] + 15, A['W'][1]
            l = L()
            l.rect(x, y, x + 3, y, 'w').px(x + 1, y - 2, 'y').px(x + 2, y + 2, 'y')
            l.px(x - 1, y - 1, 'w').px(x - 1, y + 1, 'w')
            sp.add(l, None)
    look = dict(head=HEAD_CAP, torso=TORSO_LEATHER, legs=LEGS_LEATHER, arms=ARMS_BRACER,
                weapon=crossbow_rows(True), fired=crossbow_rows(False), front=front,
                grip=3, arm_inner='k')
    if boss:
        look.update(sub=BOSS, wsub=WBOSS)
    carry = dict(hand=(6, 6), wd=(1, 0), fgrip=7)
    P = poses(carry,
              wind=dict(hand=(7, 4), wd=(1, 0), fgrip=7, lean=-1),
              strike=dict(hand=(5, 4), wd=(1, 0), fgrip=7, lean=-2, hd=0, bob=0, nl=(-2, 0), fl=(2, 0),
                          wkey='fired', flash=True),
              recover=dict(hand=(6, 7), wd=(2, -1), fgrip=7, lean=-1, wkey='fired'))
    return frames(look, P)


# ---------------------------------------------------------------- guardian (tower shield + hammer)
HEAD_GUARD = ["....xxxxxxxx....",
              "..cccccccssss...",
              ".ccwcccccsssssS.",
              ".cwccccccssssSS.",
              ".ccccccccssssSS.",
              "zzzzzzzzzzzzzzzz",
              ".csNNNNNNNNNNNNz",
              ".csNNNrrNNNNrrNz",
              ".ccccccccxsssSSz",
              ".ccccScScxSsSsS.",
              ".cccccccsxsssSS.",
              "..ccccccssssSS..",
              "...sssssSSSSS..."]

TOWER = ["..xxxxxxxx..",
         ".xccccccssx.",
         "xccwccccsssz",
         "xcwcccccsssz",
         "xcccccccsssz",
         "xcccccccssSz",
         "xcccmmmmssSz",
         "xccmmMMmmsSz",
         "xccmMMMMmsSz",
         "xccmmMMmmsSz",
         "xcccmmmmssSz",
         "xcccccccssSz",
         "xccccccsssSz",
         "xccccccsssSz",
         "xcccccssssSz",
         "xcccccsssSSz",
         "xccccssssSSz",
         ".xcccsssSSz.",
         ".xccssssSSz.",
         "..zzzzzzzz.."]


def guardian(boss=False):
    def front(sp, A):
        o = A['pose'].get('sh', (0, 0))
        sp.add(L().stamp(TOWER, A['tx'] + 13 + o[0], GY - 20 + o[1], A['sub']), 'o')
    look = dict(head=HEAD_GUARD, torso=TORSO_PLATE, legs=LEGS_PLATE, arms=ARMS_PLATE,
                pauldron=PAULDRON, weapon=hammer_rows(), front=front, ear=False, arm_inner='n')
    if boss:
        look.update(sub=BOSS, wsub=WBOSS)
    rest = dict(hand=(-4, 4), wd=(0, -1))
    P = poses(rest,
              wind=dict(hand=(-3, -3), wd=(0, -1), sh=(1, 0)),
              strike=dict(hand=(9, -2), wd=(1, 0), sh=(-3, 0), front_early=True, lean=3),
              recover=dict(hand=(8, 4), wd=(2, 1), sh=(-2, 0), front_early=True))
    for i in (3, 5):
        P[i]['sh'] = (0, -1)
    return frames(look, P)


# ---------------------------------------------------------------- assassin (twin blades)
HEAD_HOOD = ["......hhhhh.....",
             "....hhihhhhhH...",
             "..hhiihhhhhhhH..",
             ".HhhihhhhhhhhhH.",
             ".HhhhhHHHHHHHHHH",
             "HHhhHHdkkdddkkdH",
             "HHhhHdyykdddyydH",
             "HHhHHdddddddddd.",
             "HHhHmmmmmmmmmmmm",
             ".HHHMmmmmmmmmmm.",
             ".HHHHMMmmmmmmM..",
             "..HHHHHMMMMMM...",
             "....HHHHHHH....."]

HOOD_HORNS_N = ["e...",
                "ea..",
                ".eaq",
                "..aq"]
HOOD_HORNS_F = ["...a",
                "..aq",
                "aaq.",
                "aq.."]


def assassin(boss=False):
    def back(sp, A):                              # scarf tails
        f = A['pose'].get('flut', 0)
        l = L()
        x, y = A['hx'] + 1, A['hy'] + 9
        l.line(x, y, x - 6, y + 1 - f, A['sub']['m'], A['sub']['M'], w=2)
        l.line(x, y + 2, x - 5, y + 5 - f, A['sub']['m'], A['sub']['M'], w=2)
        sp.add(l, 'o')
    look = dict(head=HEAD_HOOD, torso=TORSO_CLOTH, legs=LEGS_CLOTH, arms=ARMS_CLOTH,
                far_arm=ARMS_CLOTH_FAR, weapon=scimitar_rows(), weapon2=scimitar_rows(),
                back=back, ear=False, grip=1, arm_inner='o', neck=2)
    if boss:
        look.update(sub=BOSS, wsub=WBOSS,
                    hat=hooks(stamp_hook(HOOD_HORNS_N, 0, -2), stamp_hook(HOOD_HORNS_F, 11, -2)))
    c = dict(hd=2, hy=2, lean=1)
    stance = dict(c, hand=(-4, 7), wd=(-2, -1), flip=True, fhand=(7, 5), w2=dict(d=(1, -1), grip=1))
    run = dict(c, lean=2, hand=(-5, 5), wd=(-2, -1), flip=True, fhand=(7, 6), w2=dict(d=(2, -1), grip=1))
    P = poses(stance,
              wind=dict(c, lean=0, hand=(-3, -1), wd=(-1, -2), flip=True, fhand=(7, 3), w2=dict(d=(1, -1), grip=1)),
              strike=dict(c, lean=3, hand=(7, 5), wd=(1, 0), fhand=(5, 0), w2=dict(d=(2, -1), grip=1)),
              recover=dict(c, lean=2, hand=(7, 8), wd=(2, 1), fhand=(4, 4), w2=dict(d=(1, 0), grip=1)),
              walk=run, stride=4)
    return frames(look, P)


# ---------------------------------------------------------------- ogre (giant)
OGRE_HEAD = ["....GGGGGGG.....",
             "..GGGGGGGGGGG...",
             ".gGGGGGGGGGGGG..",
             ".gGGGGGGGGGGGGG.",
             "ggGGGkkkkGGGkkkk",
             "ggGGGGyrkGGGkyrG",
             "gggGGGGGGGgGGGGG",
             ".ggGGGGGGgGGdGGG",
             ".ggGwGGGGGGGGGwG",
             ".dgGwwGGGGGGGwwg",
             ".dggGwkkkkkkkwGg",
             ".ddggGGGGGGGGGGg",
             "..ddgggGGGGGGgg.",
             "....ddddggggg..."]

OGRE_CROWN = ["y..y..y..y..",
              "yy.yy.yy.yY.",
              "yyyyyyyyyyYY",
              "YrYYyYYrYYYY"]


def ogre(pose, boss=False):
    sp = Sprite(CELL)
    sub = BOSS if boss else ELITE
    wsub = WBOSS if boss else WELITE
    bob, lean = pose.get('bob', 0), pose.get('lean', 0)
    cx = 22 + lean
    S = (cx - 4, 23 + bob)
    F = (cx + 6, 23 + bob)
    hd = pose['hand']
    W = (S[0] + hd[0], S[1] + hd[1])
    d = pose['wd']
    grip = pose.get('grip', 3)
    nn = math.hypot(*d)
    FH = None
    if pose.get('fgrip') is not None:
        t = pose['fgrip']
        FH = (W[0] + rnd(t * d[0] / nn), W[1] + rnd(t * d[1] / nn))
    A = dict(tx=cx - 9, ty=20 + bob, pose=pose, sub=sub)
    if boss:
        cape(('N', 'n', 'o'), 'Y', 21)(sp, A)
    if FH:
        arm(sp, F, FH, SKIN_FAR, sub, 'o', pose.get('fbend', 1), 6, 7, 4)
    fl, nl = pose.get('fl', (0, 0)), pose.get('nl', (0, 0))
    leg(sp, 24, fl[0], fl[1], 4, ('d', 'D'), ('k', 'N'), sub, w=6)
    leg(sp, 13, nl[0], nl[1], 4, ('G', 'g'), ('B', 'k'), sub, w=6)
    b = L()
    skin = ('G', 'g', 'd')
    b.blob(cx + 0.5, 24 + bob, 10.5, 6.5, skin, hi=0.45)
    b.blob(cx + 1.5, 31.5 + bob, 11.5, 7.6, skin, hi=0.5, lo=-0.42)
    b.px(cx + 8, 32 + bob, 'd')                                     # navel
    for x in range(cx + 2, cx + 9):                                 # pec shadow
        b.px(x, 26 + bob, 'g')
    by = 36 + bob                                                   # belt + loincloth
    for (x, y) in list(b.p):
        if y in (by, by + 1):
            b.p[(x, y)] = sub.get('k', 'k') if y == by else sub.get('B', 'B')
    b.rect(cx + 3, by, cx + 6, by + 1, sub['x']).px(cx + 6, by + 1, sub['z']).px(cx + 5, by + 1, sub['z'])
    for y in range(by + 2, by + 7):
        for x in range(cx - 5, cx + 11):
            b.px(x, y, sub['M'] if (x >= cx + 8 or (x - cx) % 5 == 0) else sub['m'])
    for x in range(cx - 5, cx + 11):
        if (x - cx) % 5 in (2, 3):
            b.p.pop((x, by + 6), None)
    sp.add(b, 'o')

    def weapon():
        wl = L()
        wstamp(wl, club_rows()[0], grip, 5, W[0], W[1], d, pose.get('flip', False), wsub, pose.get('ymax'))
        sp.add(wl, 'o')
        if FH:
            sp.add(L().rect(FH[0] - 1, FH[1] - 1, FH[0] + 2, FH[1] + 2, 'g'), 'o')
    if pose.get('wbehind'):
        weapon()
    hx, hy = cx - 5 + pose.get('hd', 0), 8 + bob + pose.get('hy', 0)
    sp.add(L().stamp(OGRE_HEAD, hx, hy, sub), 'o')
    sp.add(L().stamp(EAR, hx - 3, hy + 5), 'd')
    if boss:
        sp.add(L().stamp(OGRE_CROWN, hx + 2, hy - 3), 'o')
    if not pose.get('wbehind'):
        weapon()
    arm(sp, S, W, (('G', 'g'), ('G', 'g'), ('G', 'g')), sub, 'd', pose.get('bend', 1), 6, 7, 4)
    sp.add(L().stamp(SPIKE_PAULDRON, S[0] - 6, S[1] - 5, sub), 'o')
    if pose.get('dust'):
        l = L()
        gx = 39
        for (x, y, c) in ((0, 0, 'e'), (1, 0, 'e'), (2, 0, 'a'), (5, 0, 'e'), (6, 0, 'a'), (1, -1, 'e'),
                          (5, -1, 'e'), (6, -1, 'e'), (-2, 0, 'a'), (-3, 0, 'e'), (-3, -1, 'e'),
                          (-5, -4, 'c'), (4, -6, 'c'), (7, -4, 's'), (-1, -7, 's')):
            l.px(gx + x, GY + y, c)
        sp.add(l, None)
    return sp.image()


def giant(boss=False):
    carry = dict(hand=(10, 8), wd=(1, -1), grip=3)
    s = 3
    P = [
        dict(carry),
        dict(carry, bob=1),
        dict(carry, nl=(s, 0), fl=(-s, 0), flut=1),
        dict(carry, nl=(0, 0), fl=(0, 2), bob=-1, flut=2),
        dict(carry, nl=(-s, 0), fl=(s, 0), flut=1),
        dict(carry, nl=(0, 2), fl=(0, 0), bob=-1, flut=2),
        dict(hand=(8, -7), wd=(-2, -1), grip=3, lean=-1, nl=(-1, 0), fl=(2, 0)),
        dict(hand=(6, 9), wd=(2, 1), grip=5, lean=4, bob=3, hd=1, nl=(-3, 0), fl=(4, 0), ymax=GY,
             dust=True, flut=3),
        dict(hand=(6, 9), wd=(1, 0), grip=5, lean=2, bob=1, nl=(-2, 0), fl=(3, 0), flut=1),
    ]
    return [ogre(p, boss) for p in P]


ROSTER = {
    'mon_elite_giant': giant,
    'mon_elite_spear': champion,
    'mon_elite_crossbow': crossbow,
    'mon_elite_knockback': berserker,
    'mon_elite_shield1': guardian,
    'mon_elite_thief': assassin,
    'mon_boss_spear': lambda: champion(True),
    'mon_boss_knockback': lambda: berserker(True),
    'mon_boss_thief': lambda: assassin(True),
    'mon_boss_giant': lambda: giant(True),
}
