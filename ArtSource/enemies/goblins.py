"""Normal enemies (32px cell): goblin warband + wolf, facing right.  Code-drawn, no image model."""
from pxl import L, Sprite, ray, perp

CELL = 32
GY = 29          # lowest fill row of the feet (outline lands on row 30)


# ---------------------------------------------------------------- weapons
def w_sword(l, hx, hy, d, blade=7, cols=('c', 's'), rust='t', guard='B'):
    ox, oy = perp(d)
    l.pts(ray(hx, hy, d, -1, 1), 'k')                      # grip
    g = ray(hx, hy, d, 2, 2)[0]
    for k in (-1, 0, 1, 2):                                # cross guard
        l.px(g[0] + ox * k, g[1] + oy * k, guard)
    b = ray(hx, hy, d, 3, 2 + blade)
    l.pts(b, cols[0])
    l.pts([(x + ox, y + oy) for (x, y) in b[:-1]], cols[1])
    if rust:
        l.px(b[1][0] + ox, b[1][1] + oy, rust)
        l.px(b[-3][0], b[-3][1], rust)


def w_dagger(l, hx, hy, d, cols=('w', 's')):
    ox, oy = perp(d)
    l.pts(ray(hx, hy, d, -1, 0), 'k')
    g = ray(hx, hy, d, 1, 1)[0]
    for k in (-1, 0, 1):
        l.px(g[0] + ox * k, g[1] + oy * k, 'Y')
    b = ray(hx, hy, d, 2, 5)
    l.pts(b, cols[0])
    l.pts([(x + ox, y + oy) for (x, y) in b[:-2]], cols[1])


def w_mace(l, hx, hy, d):
    l.pts(ray(hx, hy, d, -1, 4), 'B')
    mx, my = ray(hx, hy, d, 6, 6)[0]
    l.rect(mx - 1, my - 1, mx + 1, my + 1, 's')
    l.px(mx - 1, my - 1, 'c').px(mx, my - 1, 'c').px(mx - 1, my, 'c')
    l.px(mx + 1, my + 1, 'S')
    for (sx, sy) in ((0, -2), (2, 0), (0, 2), (-2, 0)):     # spikes
        l.px(mx + sx, my + sy, 'c')


def w_spear(l, hx, hy, d, back=6, fwd=8):
    ox, oy = perp(d)
    l.pts(ray(hx, hy, d, -back, fwd), 'b')
    l.pts(ray(hx, hy, d, fwd - 1, fwd), 'R')               # binding
    t = ray(hx, hy, d, fwd + 1, fwd + 4)
    l.pts(t, 'c')
    l.pts([(x + ox, y + oy) for (x, y) in t[:2]], 's')
    l.pts([(x - ox, y - oy) for (x, y) in t[:2]], 'w')


# ---------------------------------------------------------------- body parts
EAR = ["GG....",
       ".gGG..",
       "..gGGG",
       "...ggg"]

FACE = [".gGGGkGGGGkG..",          # rows 4.. of a 14x11 head (nose pokes out right)
        ".ggGGykGGkyG..",
        ".ggGGyyGGyyGG.",
        "..ggGGGGGGGGGG",
        "..dgGwkkkwkg..",
        "...dgGGGGGg...",
        ".....dggg....."]

HEAD_BARE = ["...GGGGGG.....",
             "..GGGGGGGG....",
             ".gGGGGGGGGG...",
             ".gGGGGGGGGGG.."] + FACE

HEAD_HELM = ["....cccss.....",
             "..ccwccssS....",
             ".ccwcccsssS...",
             ".ccccccsssSS..",
             "sssssssssSSSS."] + FACE[1:]

HEAD_HOOD = ["....bbbbb.....",
             "..bbbbbbbbb...",
             ".BbbbbbbbbbB..",
             "BBbbbBBBBBBBB.",
             "BBbBdkgggkgB..",
             "BBbBgykGGkyG..",
             "BBBkgyyGGyyGG.",
             ".BBkgGGGGGGGGG",
             ".kBBgwkkkwkg..",
             "..kBBGGGGGg...",
             "...kkBBgg....."]

HEAD_THIEF = ["...RRRRRR.....",
              "..RrrrrrRR....",
              ".RrrrrrrrRR...",
              "RRRRRRRRRRRR..",
              ".gGGGkGGGGkG..",
              ".ggGGykGGkyG..",
              ".ggGGyyGGyyGG.",
              "..NNnnnnnnnnnG",
              "..NNnnnnnnnN..",
              "...NNnnnnnN...",
              ".....NNNN....."]

HEAD_LANKY = ["....B.........",
              "...BbB........",
              "...GGGGGG.....",
              "..GGGGGGGGG...",
              ".gGGGkGGGGkG..",
              ".ggGGykGGkyG..",
              ".ggGGyyGGyyGG.",
              "..ggGGGGGGGGGG",
              "..dgGwkkkwkg..",
              "....dgggGg...."]

TORSO_VEST = ["tbbbbbbB",
              "tbbbbbbB",
              "bbbbbbBB",
              "kkkkYkkk",
              "BBBBBBBk"]

TORSO_IRON = ["cssssssS",
              "csssssSS",
              "BBBBBBBB",
              "kkkkkkkk",
              "BBBBBBBk"]

TORSO_HOOD = ["BbbbbbBB",
              "BbbbbbBk",
              "BBbbbBBk",
              "kkkkkkkk",
              "dgggggdd"]

TORSO_THIEF = ["NnnnnnNN",
               "NnnnnnNN",
               "RRRRRRRR",
               "NnnnnnNN",
               ".NNNNNN."]

TORSO_LANKY = ["GGGGgg",
               "tGGGgB",
               "btGGBB",
               "kkkYkk",
               "BbbbBk"]


def leg(sp, hipx, dx, lift, n, col, col2, foot, inner):
    l = L()
    for i in range(1, n + 1):
        x = hipx + int(round(dx * i / float(n)))
        y = GY - n - 1 + i - lift
        l.px(x, y, col).px(x + 1, y, col2)
    fx = hipx + dx
    l.rect(fx, GY - lift, fx + 2, GY - lift, foot)
    sp.add(l, inner)


def arm(sp, sx, sy, hx, hy, col='G', col2='g', inner='d', hand='G'):
    l = L()
    l.line(sx, sy, hx, hy, col, col2, w=2)
    l.rect(hx, hy, hx + 1, hy + 1, hand)
    sp.add(l, inner)


def goblin(look, pose):
    """look: head, torso, weapon(l,hx,hy,d,**wk), back/far_item/mid/front(sp, A) hooks
    pose: bob, lean, hd, hy, nl=(dx,lift), fl=(dx,lift), hand=(dx,dy), wd=(dx,dy), wk"""
    sp = Sprite(CELL)
    bob, lean = pose.get('bob', 0), pose.get('lean', 0)
    n = look.get('leglen', 3)
    torso, head = look['torso'], look['head']
    tw = len(torso[0])
    ox = look.get('ox', 0)
    tx, ty = 16 - tw // 2 + lean + ox, GY - n - len(torso) + bob
    hx, hy = 10 + ox + lean + pose.get('hd', 0), ty - len(head) + pose.get('hy', 0)
    sx, sy = tx + tw // 2, ty + 1                # near shoulder
    hd = pose.get('hand', (2, 3))
    A = dict(tx=tx, ty=ty, hx=hx, hy=hy, sx=sx, sy=sy, pose=pose,
             hpx=sx + hd[0], hpy=sy + hd[1])

    if look.get('back'):
        look['back'](sp, A)
    fh = pose.get('fhand')                       # far arm (optional)
    if fh:
        arm(sp, tx + tw - 2, ty + 1, tx + tw - 2 + fh[0], ty + 1 + fh[1], 'g', 'd', 'o', 'g')
    if look.get('far_item'):
        look['far_item'](sp, A)
    fl, nl = pose.get('fl', (0, 0)), pose.get('nl', (0, 0))
    lc = look.get('legs', ('G', 'g', 'B', 'd', 'd', 'k'))
    leg(sp, 16 + (tw - 6) // 2 + ox, fl[0], fl[1], n, lc[3], lc[4], lc[5], 'o')
    leg(sp, 16 - tw // 2 + 1 + ox, nl[0], nl[1], n, lc[0], lc[1], lc[2], 'o')
    sp.add(L().stamp(torso, tx, ty), 'o')
    if look.get('mid'):
        look['mid'](sp, A)
    def weapon():
        if look.get('weapon'):
            wl = L()
            look['weapon'](wl, A['hpx'], A['hpy'], pose.get('wd', (1, -1)), **pose.get('wk', {}))
            sp.add(wl, 'o')
    if pose.get('wbehind'):
        weapon()
    sp.add(L().stamp(head, hx, hy), 'o')
    if look.get('ear', True):
        sp.add(L().stamp(EAR, hx - 3, hy + len(head) - 8), 'd')
    if not pose.get('wbehind'):
        weapon()
    arm(sp, sx, sy, A['hpx'], A['hpy'], *look.get('arm', ('G', 'g', 'd', 'G')))
    if look.get('front'):
        look['front'](sp, A)
    return sp.image()


# ---------------------------------------------------------------- pose tables
def poses(idle, wind, strike, recover, walk=None, stride=2):
    """idle/walk/wind/strike/recover are dicts with at least hand + wd."""
    wk = walk or idle

    def up(p, dy):
        q = dict(p)
        q['hand'] = (p['hand'][0], p['hand'][1] + dy)
        return q
    s = stride
    return [
        dict(idle),
        dict(up(idle, 0), bob=1),
        dict(wk, nl=(s, 0), fl=(-s, 0)),
        dict(up(wk, 0), nl=(0, 0), fl=(0, 1), bob=-1),
        dict(wk, nl=(-s, 0), fl=(s, 0)),
        dict(up(wk, 0), nl=(0, 1), fl=(0, 0), bob=-1),
        dict(dict(lean=-1, nl=(-1, 0), fl=(1, 0)), **wind),
        dict(dict(lean=2, hd=1, nl=(-2, 0), fl=(3, 0), bob=1), **strike),
        dict(dict(lean=1, nl=(-1, 0), fl=(2, 0)), **recover),
    ]


# ---------------------------------------------------------------- roster
def mon_melee_basic():
    look = dict(head=HEAD_BARE, torso=TORSO_VEST, weapon=w_sword)
    P = poses(dict(hand=(4, 3), wd=(2, -1)),
              wind=dict(hand=(-4, 1), wd=(-2, -1)),
              strike=dict(hand=(3, 1), wd=(1, 0)),
              recover=dict(hand=(3, 1), wd=(2, 1)))
    return [goblin(look, p) for p in P]


SHIELD = ["..sss..",
          ".sbbbs.",
          "sbtbbBs",
          "sbbcbBs",
          "sbbbBBS",
          ".sBBBS.",
          "..SSS.."]


def mon_melee_shield():
    def front(sp, A):
        o = A['pose'].get('sh', (0, 0))
        sp.add(L().stamp(SHIELD, A['tx'] + 5 + o[0], A['ty'] + o[1]), 'o')
    look = dict(head=HEAD_HELM, torso=TORSO_IRON, weapon=w_mace, front=front)
    P = poses(dict(hand=(-3, 2), wd=(-2, -1)),
              wind=dict(hand=(-4, 0), wd=(-1, -1), sh=(1, 0)),
              strike=dict(hand=(4, 0), wd=(1, 0), sh=(-3, 1)),
              recover=dict(hand=(4, 0), wd=(2, 1), sh=(-1, 0)))
    return [goblin(look, p) for p in P]


def mon_melee_spear():
    look = dict(head=HEAD_LANKY, torso=TORSO_LANKY, weapon=w_spear, leglen=5)
    P = poses(dict(hand=(4, 3), wd=(1, -2), wbehind=True, wk=dict(back=4, fwd=9)),
              wind=dict(hand=(-2, 1), wd=(1, 0), wk=dict(back=3, fwd=10)),
              strike=dict(hand=(5, 1), wd=(1, 0), wk=dict(back=10, fwd=3)),
              recover=dict(hand=(3, 2), wd=(2, -1), wk=dict(back=7, fwd=6)),
              walk=dict(hand=(4, 3), wd=(1, -2), wbehind=True, wk=dict(back=4, fwd=9)))
    return [goblin(look, p) for p in P]


def bow(sp, A):
    """Bow held in the far hand in front of the body.  pull: 0 relaxed, n = string drawn n px."""
    pose = A['pose']
    cx, cy = A['tx'] + 14 + pose.get('bowx', 0), A['ty'] + 1 + pose.get('bowy', 0)
    pull = pose.get('pull', 0)
    l = L()
    top, bot = (cx - 1, cy - 6), (cx - 1, cy + 6)
    nock = (cx - 1 - pull, cy)
    l.line(top[0], top[1], nock[0], nock[1], 'e')          # string
    l.line(nock[0], nock[1], bot[0], bot[1], 'e')
    arc = [(-1, -6), (0, -5), (1, -4), (1, -3), (2, -2), (2, -1), (2, 0),
           (2, 1), (2, 2), (1, 3), (1, 4), (0, 5), (-1, 6)]
    for (dx, dy) in arc:
        l.px(cx + dx, cy + dy, 'B' if abs(dy) > 4 else 'b')
    l.px(cx + 2, cy, 'k')
    if pose.get('arrow'):
        l.line(nock[0], cy, cx + 4, cy, 'e')
        l.px(cx + 5, cy, 'c').px(cx + 4, cy, 'c')
        l.px(nock[0], cy, 'r')
    sp.add(l, 'o')


def mon_ranger_bow():
    look = dict(head=HEAD_HOOD, torso=TORSO_HOOD, ear=False, front=bow, ox=-2,
                arm=('G', 'g', 'k', 'G'))
    idle = dict(hand=(3, 2), fhand=(6, 1), bowx=-1, bowy=1)
    P = poses(idle,
              wind=dict(hand=(1, 0), fhand=(7, 0), pull=7, arrow=True, lean=-1, bowx=1),
              strike=dict(hand=(-3, -1), fhand=(8, 0), lean=0, hd=0, bob=0, nl=(-1, 0), fl=(1, 0), bowx=1),
              recover=dict(hand=(1, 1), fhand=(7, 0), lean=0, bowx=0, bowy=1))
    P[1]['bowy'] = 0
    return [goblin(look, p) for p in P]


def mon_thief_dagger():
    def back(sp, A):                          # bandana tails fluttering behind the head
        f = A['pose'].get('flut', 0)
        l = L()
        l.line(A['hx'] + 1, A['hy'] + 3, A['hx'] - 3, A['hy'] + 4 + f, 'R')
        l.line(A['hx'] + 1, A['hy'] + 4, A['hx'] - 2, A['hy'] + 6 - f, 'r')
        sp.add(l, 'o')
    look = dict(head=HEAD_THIEF, torso=TORSO_THIEF, weapon=w_dagger, back=back,
                legs=('n', 'N', 'k', 'N', 'N', 'k'))
    c = dict(hd=2, hy=2, lean=1)              # crouched: head low and forward
    P = poses(dict(c, hand=(4, 2), wd=(1, -1)),
              wind=dict(c, hand=(-3, 0), wd=(-1, -1), lean=0, flut=1),
              strike=dict(c, hand=(6, 1), wd=(1, 0), lean=3, hd=2, flut=-1),
              recover=dict(c, hand=(4, 3), wd=(2, 1), lean=2),
              walk=dict(c, hand=(-3, 2), wd=(-2, 1), lean=2, flut=1),
              stride=3)
    for i, p in enumerate(P):
        if i in (3, 5):
            p['flut'] = 0
    return [goblin(look, p) for p in P]


# ---------------------------------------------------------------- wolf
WOLF_HEAD = [".c...c.....",
             ".sS..sS....",
             ".sSSsSS....",
             ".cccsssss..",
             "csssrksscc.",
             "sssssssccco",
             "SssssscwcwS",
             ".SSSSSSSS..",
             "..SSn......"]

WOLF_HEAD_OPEN = [".c...c.....",
                  ".sS..sS....",
                  ".sSSsSScc..",
                  ".cccssscccc",
                  "csssrksscco",
                  "ssssswcwcw.",
                  "SsssRRRR...",
                  ".SSSSwSwS..",
                  "..SSnSSSS.."]


def wleg(sp, pts, cols, inner='o'):
    l = L()
    for (a, b) in zip(pts, pts[1:]):
        l.line(a[0], a[1], b[0], b[1], cols[0], cols[1], w=2)
    fx, fy = pts[-1]
    l.rect(fx, fy, fx + 2, fy, cols[2])
    sp.add(l, inner)


def wolf(p):
    sp = Sprite(CELL)
    bx, by = p.get('bx', 0), p.get('by', 0)
    near, far = ('s', 'S', 'c'), ('n', 'N', 'n')
    # tail
    t = L()
    tx, ty = 6 + bx, 19 + by
    tdy = p.get('tail', 0)
    t.line(tx + 1, ty, tx - 3, ty + 2 + tdy, 's', 'S', w=3)
    t.line(tx, ty + 2, tx - 3, ty + 4 + tdy, 'n')
    t.px(tx - 4, ty + 2 + tdy, 'c').px(tx - 4, ty + 3 + tdy, 's')
    sp.add(t, 'o')
    fh, hh = (19 + bx, 22 + by), (8 + bx, 22 + by)     # front / hind hip
    L4 = p['legs']                                       # FN, FF, HN, HF: [(knee),(foot)] absolute
    wleg(sp, [(fh[0] + 2, fh[1])] + L4[1], far)
    wleg(sp, [(hh[0] + 2, hh[1])] + L4[3], far)
    b = L()
    W = ('c', 's', 'S')
    b.blob(13 + bx, 20.5 + by, 7.2, 3.6, W, hi=0.62)
    b.blob(18.5 + bx, 20 + by, 4.2, 4.4, W, hi=0.62)
    b.blob(8.5 + bx, 20.5 + by, 3.6, 3.6, W, hi=0.62)
    for x in (10, 13, 16):                               # back fur tufts
        b.px(x + bx, 16 + by, 's')
    sp.add(b, 'o')
    wleg(sp, [hh] + L4[2], near, 'n')
    wleg(sp, [fh] + L4[0], near, 'n')
    hx, hy = 18 + bx + p.get('hx', 0), 11 + by + p.get('hy', 0)
    sp.add(L().stamp(WOLF_HEAD_OPEN if p.get('open') else WOLF_HEAD, hx, hy), 'n')
    return sp.image()


def mon_wolf_basic():
    G = GY
    stand = [[(19, 26), (19, G)], [(22, 26), (22, G)], [(7, 25), (8, G)], [(11, 25), (11, G)]]
    P = [
        dict(legs=stand),
        dict(legs=stand, hy=1, tail=1),
        # run: 0 stretched, 1 landing on forelegs, 2 gathered, 3 pushing off
        dict(legs=[[(23, 25), (25, G - 1)], [(24, 26), (26, G)], [(5, 26), (2, G)], [(8, 26), (5, G - 1)]],
             by=-1, hy=0, tail=-2),
        dict(legs=[[(20, 26), (21, G)], [(22, 26), (19, G - 1)], [(8, 25), (6, G - 2)], [(11, 25), (9, G - 2)]],
             hy=1, tail=0),
        dict(legs=[[(18, 26), (15, G - 1)], [(20, 26), (17, G - 1)], [(10, 26), (12, G)], [(12, 26), (15, G)]],
             by=-1, hy=1, tail=1),
        dict(legs=[[(21, 25), (22, G - 2)], [(23, 25), (25, G - 2)], [(8, 26), (7, G)], [(10, 26), (10, G)]],
             hy=-1, tail=-1),
        dict(legs=[[(18, 26), (18, G)], [(21, 26), (21, G)], [(6, 26), (7, G)], [(10, 26), (10, G)]],
             bx=-1, hy=-1, open=True, tail=-2),
        dict(legs=[[(23, 26), (24, G)], [(25, 26), (27, G)], [(7, 26), (5, G)], [(10, 26), (8, G)]],
             bx=2, hx=0, hy=2, tail=-1, open=True),
        dict(legs=[[(21, 26), (21, G)], [(23, 26), (24, G)], [(7, 26), (7, G)], [(11, 26), (10, G)]],
             bx=1, hy=1),
    ]
    return [wolf(p) for p in P]


ROSTER = {
    'mon_melee_basic': mon_melee_basic,
    'mon_melee_shield': mon_melee_shield,
    'mon_melee_spear': mon_melee_spear,
    'mon_ranger_bow': mon_ranger_bow,
    'mon_wolf_basic': mon_wolf_basic,
    'mon_thief_dagger': mon_thief_dagger,
}
