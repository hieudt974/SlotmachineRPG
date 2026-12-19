"""Slot Battler - 9-slice UI kit + slot machine pieces -> Art/UI
Run: python gen_ui_kit.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pxlib import *

OUT = 'UI'
made = []


def out(name, a):
    save(a, OUT, name)
    made.append((name, a))
    return a


# ---------------------------------------------------------------- panels
def panel_dark():
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, K, 2)
    rrect(a, 1, 1, 22, 22, 'n', 1)
    hl(a, 2, 21, 1, 's'); vl(a, 1, 2, 21, 's')          # lit edges
    hl(a, 2, 21, 22, 'k'); vl(a, 22, 2, 21, 'k')        # shaded edges
    px(a, 2, 2, 's')
    rrect(a, 3, 3, 20, 20, K, 1)
    rect(a, 4, 4, 19, 19, 'k')
    return a


def panel_parchment():
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, K, 2)
    rrect(a, 1, 1, 22, 22, 'c', 1)
    rrect(a, 2, 2, 21, 21, '4', 1)
    rect(a, 3, 3, 20, 20, '3')
    hl(a, 3, 20, 2, '3'); vl(a, 2, 3, 20, '3')          # lighter top/left
    hl(a, 2, 21, 22, '5'); vl(a, 22, 2, 21, '5')        # darker bottom/right edge
    px(a, 2, 2, '4'); px(a, 21, 21, 'c'); px(a, 3, 3, '4'); px(a, 20, 20, '4')
    # little nicks in the paper corners
    px(a, 21, 2, 'c'); px(a, 2, 21, 'c')
    return a


def panel_wood():
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, K, 2)
    rrect(a, 1, 1, 22, 22, '6', 1)
    hl(a, 2, 21, 1, '5'); vl(a, 1, 2, 21, '5')          # frame highlight
    hl(a, 2, 21, 22, '7'); vl(a, 22, 2, 21, '7')        # frame shade
    rect(a, 4, 4, 19, 19, '7')                          # inner dark line
    rect(a, 5, 5, 18, 18, '5')                          # plank fill
    hl(a, 5, 18, 5, '6'); vl(a, 5, 5, 18, '6')          # recessed shadow (inside border px 5)
    px(a, 5, 5, '7')
    # gold corner studs
    for (x, y) in ((1, 1), (20, 1), (1, 20), (20, 20)):
        rect(a, x, y, x + 2, y + 2, K)
    for (x, y) in ((2, 2), (20, 2), (2, 20), (20, 20)):
        px(a, x, y, 'Y'); px(a, x + 1, y, 'O'); px(a, x, y + 1, 'O'); px(a, x + 1, y + 1, 'o')
    # clean stud outlines
    for (x, y) in ((1, 1), (19, 1), (1, 19), (19, 19)):
        rect(a, x, y, x + 3, y + 3, K)
    for (x, y) in ((2, 2), (20, 2), (2, 20), (20, 20)):
        px(a, x, y, 'Y'); px(a, x + 1, y, 'O'); px(a, x, y + 1, 'O'); px(a, x + 1, y + 1, 'o')
    # restore rounded outer silhouette
    for (x, y) in ((0, 0), (1, 0), (0, 1), (23, 0), (22, 0), (23, 1), (0, 23), (1, 23), (0, 22), (23, 23), (22, 23), (23, 22)):
        a[y, x] = 0
    return a


def panel_inset():
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, 'n', 1)                      # lit lower-right lip
    rrect(a, 0, 0, 22, 22, K, 1)
    px(a, 23, 0, (0, 0, 0, 0)); px(a, 0, 23, (0, 0, 0, 0))
    px(a, 22, 0, K); px(a, 0, 22, K)
    rect(a, 1, 1, 22, 22, K)
    hl(a, 2, 22, 22, 'k'); vl(a, 22, 2, 22, 'k')
    return a


def button(hi, face, lip, gleam='W'):
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, K, 2)
    rrect(a, 1, 1, 22, 22, lip, 1)
    rrect(a, 1, 1, 22, 20, face, 1)
    hl(a, 2, 21, 1, hi)
    px(a, 1, 2, hi); px(a, 22, 2, hi)
    hl(a, 3, 4, 3, gleam); px(a, 3, 4, gleam)            # gleam (inside the 6px border)
    hl(a, 2, 21, 20, lip)                                # soft lower edge of the face
    px(a, 1, 20, lip); px(a, 22, 20, lip)
    return a


def tab(on):
    a = new(24, 24)
    if on:
        rrect(a, 0, 0, 23, 23, K, 3, bl=False, br=False)
        rrect(a, 1, 1, 22, 23, 'n', 2, bl=False, br=False)
        hl(a, 3, 20, 1, 'O'); hl(a, 2, 21, 2, 'O'); hl(a, 3, 20, 1, 'Y')   # gold cap
        hl(a, 1, 22, 3, 's')
        vl(a, 1, 4, 23, 's'); vl(a, 22, 4, 23, 'k')
        rect(a, 3, 5, 20, 23, 'k')
        hl(a, 3, 20, 4, K); vl(a, 2, 5, 23, K); vl(a, 21, 5, 23, K)
        px(a, 2, 4, 'n'); px(a, 21, 4, 'n')
    else:
        rrect(a, 0, 3, 23, 23, K, 3, bl=False, br=False)
        rrect(a, 1, 4, 22, 22, 'k', 2, bl=False, br=False)
        hl(a, 3, 20, 4, 'n')
        rect(a, 3, 6, 20, 22, K)
        hl(a, 0, 23, 23, K)
    return a


def bar_bg():
    a = new(8, 8)
    rrect(a, 0, 0, 7, 7, K, 1)
    rect(a, 1, 1, 6, 6, 'k')
    hl(a, 1, 6, 1, K)
    hl(a, 1, 6, 6, 'n')
    return a


def bar_fill_white():
    a = new(4, 4, (224, 229, 238, 255))   # tint mask (multiplied in game) - intentionally off-palette
    a[0, :] = (255, 255, 255, 255)
    return a


def slot_cell(hit=False):
    a = new(24, 24)
    rect(a, 0, 0, 23, 23, '3')
    hl(a, 0, 23, 0, 'c'); hl(a, 0, 23, 1, '4')
    hl(a, 0, 23, 23, 'c'); hl(a, 0, 23, 22, '4')
    vl(a, 0, 1, 22, '4'); vl(a, 23, 1, 22, '4')
    px(a, 0, 0, '5'); px(a, 23, 0, '5'); px(a, 0, 23, '5'); px(a, 23, 23, '5')
    hl(a, 2, 21, 2, 'W') if False else None
    if hit:
        rect(a, 0, 0, 23, 23, 'O')
        rect(a, 1, 1, 22, 22, 'Y')
        rect(a, 2, 2, 21, 21, 'W')
        rect(a, 3, 3, 20, 20, 'Y')
        rect(a, 4, 4, 19, 19, '3')
        for (x, y) in ((0, 0), (23, 0), (0, 23), (23, 23)):
            px(a, x, y, 'o')
        hl(a, 1, 22, 23, 'o'); vl(a, 23, 1, 22, 'o')
        for (x, y) in ((1, 1), (22, 1), (1, 22), (22, 22)):
            px(a, x, y, 'W')
    return a


def dashed_slot(n, r, fill, border, on=2, off=2):
    a = new(n, n)
    shape = new(n, n)
    rrect(shape, 0, 0, n - 1, n - 1, (255, 255, 255, 255), r)
    inner = new(n, n)
    rrect(inner, 1, 1, n - 2, n - 2, (255, 255, 255, 255), max(r - 1, 0))
    sm = shape[:, :, 3] > 0
    im = inner[:, :, 3] > 0
    a[sm] = fill
    edge = sm & ~im
    per = on + off
    for y in range(n):
        for x in range(n):
            if not edge[y, x]:
                continue
            straight_h = (y in (0, n - 1)) and r <= x <= n - 1 - r
            straight_v = (x in (0, n - 1)) and r <= y <= n - 1 - r
            t = x if straight_h else y
            if (straight_h or straight_v) and ((t - r) % per) >= on:
                continue
            a[y, x] = border
    return a


def card(hi, mid, lo, gems=False):
    a = new(32, 44)
    rrect(a, 0, 0, 31, 43, K, 2)
    rrect(a, 1, 1, 30, 42, mid, 1)
    # frame bevel
    hl(a, 2, 29, 1, hi); vl(a, 1, 2, 41, hi)
    hl(a, 2, 29, 42, lo); vl(a, 30, 2, 41, lo)
    # header band (rows 2..6) and footer band (rows 37..41) in the dark rarity tone
    rect(a, 3, 2, 28, 6, lo)
    rect(a, 3, 37, 28, 41, lo)
    hl(a, 3, 28, 2, mid) if False else None
    # picture well
    rect(a, 3, 7, 28, 36, K)
    rect(a, 4, 8, 27, 35, 'k')
    hl(a, 4, 27, 35, 'n'); vl(a, 27, 8, 35, 'n')        # lit lower-right inner wall
    # band end studs
    for y in (4, 39):
        px(a, 4, y, hi); px(a, 27, y, hi)
    if gems:
        for (x, y) in ((1, 1), (29, 1), (1, 41), (29, 41)):
            px(a, x, y, 'W'); px(a, x + 1, y, 'Y'); px(a, x, y + 1, 'Y'); px(a, x + 1, y + 1, 'W')
        for (x, y) in ((0, 0), (31, 0), (0, 43), (31, 43)):
            a[y, x] = 0
        px(a, 1, 1, K); px(a, 30, 1, K); px(a, 1, 42, K); px(a, 30, 42, K)
        px(a, 2, 2, 'W'); px(a, 29, 2, 'W'); px(a, 2, 41, 'W'); px(a, 29, 41, 'W')
    return a


def badge_red():
    return sprite("""
        ..KKKKKK..
        .KRRRRRRK.
        KRRWWRRRRK
        KRWWRRRRRK
        KRRRRRRRRK
        KRRRRRRRRK
        KRRRRRRRrK
        KRRRRRRrrK
        .KRRRRrrK.
        ..KKKKKK..""")


def tooltip():
    a = new(24, 24)
    rrect(a, 0, 0, 23, 23, K, 2)
    rrect(a, 1, 1, 22, 22, 'g', 1)
    hl(a, 2, 21, 1, 'l'); vl(a, 1, 2, 21, 'l')
    rrect(a, 2, 2, 21, 21, K, 1)
    px(a, 2, 2, 'g'); px(a, 21, 2, 'g'); px(a, 2, 21, 'g'); px(a, 21, 21, 'g')
    return a


# ---------------------------------------------------------------- slot machine
WIN_X0, WIN_Y0, WIN_W = 14, 12, 90      # window rect x=14..104, y=12..102 (exclusive end)
CELL, GAP = 28, 2


def slot_frame():
    W, Hh = 120, 112
    a = new(W, Hh)
    rrect(a, 0, 0, W - 1, Hh - 1, K, 3)
    rrect(a, 1, 1, W - 2, Hh - 2, '6', 2)
    rect(a, 2, 2, 117, 108, '5')
    hl(a, 3, 116, 2, 'c'); vl(a, 2, 3, 107, 'c')            # lit wood edges
    vl(a, 117, 3, 108, '6')
    hl(a, 2, 117, 109, '6'); hl(a, 3, 116, 110, '7')
    px(a, 2, 110, '7'); px(a, 117, 110, '7')
    # plank seams on the stiles + grain ticks
    for y in (24, 44, 64, 84):
        for (x0, x1) in ((2, 8), (109, 117)):
            hl(a, x0, x1, y, '6'); hl(a, x0 + 1, x1, y + 1, 'c')
    # deliberate grain ticks: two per plank
    seams = (10, 24, 44, 64, 84, 104)
    for i in range(len(seams) - 1):
        y0, y1 = seams[i], seams[i + 1]
        ya = y0 + (y1 - y0) // 3 + (i % 2)
        yb = y0 + 2 * (y1 - y0) // 3 + 1
        hl(a, 4 + (i % 2), 6 + (i % 2), ya, '6'); hl(a, 5 - (i % 2), 6 - (i % 2), yb, 'c')
        hl(a, 112 + (i % 2) * 2, 114 + (i % 2) * 2, ya + 1, '6'); hl(a, 111 + (i % 2), 112 + (i % 2), yb - 1, 'c')
    # top rail seams
    for x in (30, 89):
        vl(a, x, 3, 6, '6'); vl(a, x + 1, 3, 6, 'c')
    hl(a, 14, 18, 4, '6'); hl(a, 40, 43, 5, '6'); hl(a, 76, 79, 4, '6'); hl(a, 99, 103, 5, '6')
    # ---- gold bezel around the window
    bx0, by0, bx1, by1 = WIN_X0 - 5, WIN_Y0 - 5, WIN_X0 + WIN_W + 4, WIN_Y0 + WIN_W + 4   # 9,7,108,106
    rect(a, bx0, by0, bx1, by1, K)
    rect(a, bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, 'O')
    hl(a, bx0 + 1, bx1 - 1, by0 + 1, 'Y'); vl(a, bx0 + 1, by0 + 1, by1 - 1, 'Y')
    hl(a, bx0 + 1, bx1 - 1, by1 - 1, 'o'); vl(a, bx1 - 1, by0 + 1, by1 - 1, 'o')
    hl(a, bx0 + 3, bx1 - 3, by0 + 3, 'o'); vl(a, bx0 + 3, by0 + 3, by1 - 3, 'o')
    hl(a, bx0 + 3, bx1 - 3, by1 - 3, 'Y'); vl(a, bx1 - 3, by0 + 3, by1 - 3, 'Y')
    px(a, bx0 + 1, by1 - 1, 'O'); px(a, bx1 - 1, by0 + 1, 'O')
    # bezel rivets
    for i in range(1, 6):
        x = bx0 + 2 + i * 16
        for y in (by0 + 2, by1 - 2):
            px(a, x, y, 'o'); px(a, x + 1, y, 'Y')
        y = by0 + 2 + i * 16
        for x2 in (bx0 + 2, bx1 - 2):
            px(a, x2, y, 'o'); px(a, x2, y + 1, 'Y')
    # window lattice (dark) with nine transparent 28px holes
    rect(a, WIN_X0 - 1, WIN_Y0 - 1, WIN_X0 + WIN_W, WIN_Y0 + WIN_W, K)
    for r in range(3):
        for c in range(3):
            x = WIN_X0 + 1 + c * (CELL + GAP)
            y = WIN_Y0 + 1 + r * (CELL + GAP)
            a[y:y + CELL, x:x + CELL] = 0
    # corner studs with ruby
    stud = sprite("""
        .KKKKK.
        KYYYOOK
        KYRRrOK
        KYRWrOK
        KOrrroK
        KOOoooK
        .KKKKK.""")
    for (cx, cy) in ((bx0 + 2, by0 + 2), (bx1 - 2, by0 + 2), (bx0 + 2, by1 - 2), (bx1 - 2, by1 - 2)):
        blit(a, stud, cx - 3, cy - 3)
    # top crest with ruby
    crest = sprite("""
        ...KKKKKKKKKKKKKKKK...
        .KKYYYYYYYYYYYYYYYYKK.
        KYYOOOOOKKKKKKOOOOOOoK
        KYOOoOOKRRRRRrKOOoOOoK
        KYOOOOKRRWWRRRrKOOOOoK
        KYOOoOKRRWRRRrrKOoOOoK
        KYOOOOOKRRRRrrKOOOOOoK
        .KKOOOOOKrrrrKOOOOooK.
        ...KKKooOKKKKOoooKKK..
        ......KKKKKKKKKKK.....""")
    blit(a, crest, 59 - 11, 0)
    # outer gold corner brackets
    br = sprite("""
        KKKKKKK
        KYYOOoK
        KYOKKKK
        KOKK...
        KOK....
        KoK....
        KKK....""")
    blit(a, br, 0, 0)
    blit(a, flip_h(br), W - 7, 0)
    blit(a, flip_v(br), 0, Hh - 7)
    blit(a, flip_v(flip_h(br)), W - 7, Hh - 7)
    for (x, y) in ((0, 0), (W - 1, 0), (0, Hh - 1), (W - 1, Hh - 1)):
        a[y, x] = 0
    # lever mount plate on the right stile
    rrect(a, 110, 46, 119, 66, K, 1)
    rect(a, 111, 47, 118, 65, 's')
    hl(a, 111, 118, 47, 'g'); vl(a, 111, 47, 65, 'g')
    hl(a, 111, 118, 65, 'n')
    rect(a, 114, 51, 119, 61, K)
    rect(a, 115, 52, 119, 60, 'k')
    px(a, 112, 49, 'l'); px(a, 112, 63, 'l'); px(a, 117, 49, 'l'); px(a, 117, 63, 'l')
    return a


KNOB = """
    ....KKKK....
    ..KKRRRRKK..
    .KRRpRRRRRK.
    .KRpWpRRRRK.
    KRRpppRRRRrK
    KRRRRRRRRRrK
    KRRRRRRRRrrK
    KRRRRRRRRrrK
    .KRRRRRRrrK.
    .KRRRRrrrrK.
    ..KKrrrrKK..
    ....KKKK...."""


def lever(up):
    a = new(24, 64)
    ky = 2 if up else 30                 # knob top
    # shaft
    y0 = ky + 10
    rect(a, 9, y0, 14, 56, K)
    vl(a, 10, y0, 56, 'l'); vl(a, 11, y0, 56, 'g'); vl(a, 12, y0, 56, 'g'); vl(a, 13, y0, 56, 's')
    for y in range(y0 + 4, 52, 8):       # shaft rings
        hl(a, 10, 13, y, 's'); px(a, 10, y, 'g')
    blit(a, sprite(KNOB), 6, ky)
    # collar under the knob
    rect(a, 8, ky + 11, 15, ky + 14, K)
    hl(a, 9, 14, ky + 12, 'O'); hl(a, 9, 14, ky + 13, 'o'); px(a, 9, ky + 12, 'Y')
    # housing
    rrect(a, 0, 49, 22, 63, K, 2, tl=False, bl=False)
    rrect(a, 0, 50, 21, 62, 's', 1, tl=False, bl=False)
    hl(a, 0, 20, 50, 'g'); hl(a, 0, 20, 62, 'n'); vl(a, 21, 52, 60, 'n')
    rrect(a, 6, 52, 17, 57, K, 1)
    rect(a, 9, 52, 14, 56, K)
    vl(a, 10, 52, 55, 'l'); vl(a, 11, 52, 55, 'g'); vl(a, 12, 52, 55, 'g'); vl(a, 13, 52, 55, 's')
    hl(a, 7, 16, 57, 'k')
    # gold plate + bolts
    hl(a, 3, 18, 60, 'O'); hl(a, 3, 18, 59, 'Y'); hl(a, 2, 19, 61, K) if False else None
    rect(a, 2, 58, 19, 61, K); hl(a, 3, 18, 59, 'Y'); hl(a, 3, 18, 60, 'o')
    px(a, 2, 53, 'l'); px(a, 19, 53, 'l')
    return a


def slot_joker():
    s = sprite("""
        ..........YY..........
        .........YOOY.........
        ..YY.....YOOo.....YY..
        .YOOo....vVVv....YOOo.
        .YOoo...vVVVVv...YOoo.
        ..RR....VVVVVV....BB..
        ..RRR..vVVpVVVv..BBB..
        ..RRRR.VVpVVVVV.BBBB..
        ..rRRRRVVVVVVVVBBBBb..
        ...rRRRRVVVVVVBBBBb...
        ...rrRRRRVVVVBBBBbb...
        ....OYOYOYOYOYOYOY....
        ....oOoOoOoOoOoOoO....
        ....WWWWWWWWWWWWWl....
        ...WWWWWWWWWWWWWWll...
        ...WWKKWWWWWWKKWWll...
        ...WWKKWWWWWWKKWWll...
        ...WpWWWWWWWWWWpWll...
        ...WWRWWWWWWWWRWlll...
        ....WWRRRRRRRRWlll....
        .....WWrrrrrrWlll.....
        ......llllllllll......""")
    return outline(center(s, 24, 24))


def slot_lock():
    return icon("""
        ....gggg....
        ...gllllg...
        ..gl....gs..
        ..gl....gs..
        ..gl....gs..
        .YYYYYYYYYO.
        YYOOOOOOOOOo
        YOOOOKKOOOOo
        YOOOOKKOOOOo
        YOOOOOKOOOOo
        YOOOOOKOOOoo
        YOOOOOOOOOoo
        .oooooooooo.""")


def slot_arrow():
    return icon("""
        .....W....
        .....WW...
        WWWWWWWW..
        WWWWWWWWW.
        WWWWWWWWWW
        WWWWWWWWWW
        WWWWWWWWW.
        WWWWWWWW..
        .....WW...
        .....W....""", 12, 12)


def slot_line():
    a = new(8, 4)
    a[0, :] = H('feae34', 150); a[1, :] = H('fee761'); a[2, :] = H('fee761'); a[3, :] = H('feae34', 150)
    return a


def build():
    out('panel_dark', panel_dark())
    out('panel_parchment', panel_parchment())
    out('panel_wood', panel_wood())
    out('panel_inset', panel_inset())
    out('btn_green', button('Y', 'G', 'e', 'W'))
    out('btn_blue', button('C', 'B', 'b', 'W'))
    out('btn_red', button('p', 'R', 'r', 'W'))
    out('btn_yellow', button('Y', 'O', 'o', 'W'))
    out('btn_grey', button('l', 'g', 's', 'W'))
    out('tab_on', tab(True))
    out('tab_off', tab(False))
    out('bar_bg', bar_bg())
    out('bar_fill_white', bar_fill_white())
    out('slot_cell', slot_cell())
    out('slot_cell_hit', slot_cell(True))
    out('field_slot', dashed_slot(24, 3, (255, 255, 255, 60), (255, 255, 255, 150)))
    out('bench_slot', dashed_slot(20, 3, H('181425', 120), H('c0cbdc', 150)))
    out('card_rare', card('C', 'B', 'b'))
    out('card_epic', card('p', 'V', 'v'))
    out('card_legendary', card('Y', 'O', 'o', gems=True))
    out('badge_red', badge_red())
    out('tooltip', tooltip())
    out('slot_frame', slot_frame())
    out('slot_lever_up', lever(True))
    out('slot_lever_down', lever(False))
    out('slot_joker', slot_joker())
    out('slot_lock', slot_lock())
    out('slot_arrow', slot_arrow())
    out('slot_line', slot_line())


def preview():
    items = list(made)
    d = dict(made)
    # stretched 9-slice samples
    samples = [
        ('9s panel_dark', nine(d['panel_dark'], 6, 64, 40)),
        ('9s parchment', nine(d['panel_parchment'], 6, 64, 40)),
        ('9s wood', nine(d['panel_wood'], 6, 64, 40)),
        ('9s inset', nine(d['panel_inset'], 6, 48, 20)),
        ('9s btn_green', nine(d['btn_green'], 6, 56, 22)),
        ('9s btn_yellow', nine(d['btn_yellow'], 6, 56, 22)),
        ('9s tab_on', nine(d['tab_on'], 6, 40, 18)),
        ('9s tab_off', nine(d['tab_off'], 6, 40, 18)),
        ('9s bar', nine(d['bar_bg'], 2, 60, 8)),
        ('9s card', nine(d['card_legendary'], 8, 44, 60)),
        ('9s tooltip', nine(d['tooltip'], 6, 60, 26)),
    ]
    small = [(n, a) for n, a in items if a.shape[0] <= 24 and a.shape[1] <= 24]
    big = [(n, a) for n, a in items if not (a.shape[0] <= 24 and a.shape[1] <= 24)]
    sheet(small, os.path.join(PREV, 'ui_kit.png'), scale=5, cols=9)
    sheet(big + samples, os.path.join(PREV, 'ui_kit_big.png'), scale=4, cols=5)
    # machine mock: cells behind frame
    m = new(150, 120, C['k'])
    for r in range(3):
        for c in range(3):
            cell = nine(d['slot_cell_hit' if (r == 1) else 'slot_cell'], 6, 28, 28)
            blit(m, cell, 4 + 15 + c * 30, 4 + 13 + r * 30)
    blit(m, d['slot_joker'], 4 + 15 + 30 + 2, 4 + 13 + 30 + 2)
    blit(m, d['slot_frame'], 4, 4)
    blit(m, d['slot_lever_up'], 4 + 118, 4 + 0)
    sheet([('machine mock', m)], os.path.join(PREV, 'ui_machine_mock.png'), scale=5, cols=1)


if __name__ == '__main__':
    build()
    preview()
    for n, a in made:
        bad = check_palette(a)
        if bad:
            print('off-palette', n, bad[:4])
    print('wrote', len(made), 'UI files')
