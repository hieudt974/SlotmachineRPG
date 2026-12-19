"""Slot Battler - icons -> Art/Icons (16x16 unless noted). Run: python gen_icons.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pxlib import *

OUT = 'Icons'
made = []


def rows_of(txt):
    rows = [r.strip() for r in txt.split('\n') if r.strip() != '']
    return rows


def I(name, txt, w=16, h=16, dx=0, dy=0, extra=None, ol=True):
    rows = rows_of(txt)
    L = {len(r) for r in rows}
    if len(L) > 1:
        print('WARN ragged rows in', name, [len(r) for r in rows])
    if max(L) > w - 2 or len(rows) > h - 2:
        print('WARN too big', name, max(L), len(rows))
    a = icon(rows, w, h, dx, dy, extra, ol)
    save(a, OUT, name)
    made.append((name, a))
    return a


def put(name, a):
    save(a, OUT, name)
    made.append((name, a))
    return a


# ------------------------------------------------------------ currencies
I('gold', """
....OOOOOO....
..OOYYYYYYOO..
.OYYWWYYYYYYO.
.OYWYYYYYYYYO.
OYYWYYOOYYYYOo
OYYYYYOOoYYYOo
OYYYYYOOoYYYOo
OYYYYYOOoYYYOo
OYYYYYOOoYYYOo
OYYYYYOOoYYOOo
.OYYYYYooYYOo.
.OYYYYYYYOOOo.
..OOOOOOOOoo..
....oooooo....""")

I('diamond', """
...CCCCCCCC...
..CWWCCCBBBB..
.CWWCCCCBBBBB.
CWCCCCCCBBBBBb
CCCCCCCCBBBBbb
BBBBCBBBBbBbbb
.BBBCCBBbBbbb.
..BBBCBBbbbb..
...BBCBBbbb...
....BBBbbb....
.....BBbb.....
......Bb......""")

I('energy', """
......YYYYYY..
.....WYYYYO...
....WYYYYO....
...WYYYYO.....
..WYYYYO......
.WYYYYYYYYYY..
.YYYYYYYYYYO..
......YYYYO...
.....YYYYO....
....YYYYO.....
....YYYO......
...YYYO.......
...YYO........
..YYO.........""")

I('gem', """
.....GG.....
....GGGe....
...GWGGee...
..GWGGGeee..
.GGWGGGeeed.
.GGWGGGeeed.
.GGGGGGeeed.
.GGGGGGeedd.
.GGGGGGeedd.
.eGGGGeeedd.
..eGGGeedd..
...eGeedd...
....eedd....
.....dd.....""")

I('token_upgrade', """
.BBBBBBBBBBB..
BCCCCCCCCCCBb.
BCBBBBBBBBBBb.
BCBBBBWWBBBBb.
BCBBBWWWWBBBb.
BCBBWWWWWWBBb.
BCBBBBWWBBBBb.
BCBBBBWWBBBBb.
BCBBBBWWBBBBb.
BCBBBBBBBBBBb.
BbbbbbbbbbbBb.
BWWWWWWWWWWlb.
BlllllllllllB.
.bbbbbbbbbbbb.""")

I('token_break', """
....VVVVVV....
..VVppVVVVVV..
.VVpWpVVVKVVv.
.VpWpVVVKKVVv.
VVppVVVVKVVVvv
VVVVVVVKKVVVvv
VVVVVVVVKKVvvv
VVVVVVVVKVVvvv
VVVVVVVKKVvvvv
VVVVVVVKVVvvvv
.VVVVVVVVvvvv.
.VVVVVVvvvvvv.
..vvVVvvvvvv..
....vvvvvv....""")

I('key_summon', """
........YYYY..
.......YYOOYY.
......YYO..OYO
......YO....Yo
......YYO..OYo
.....YYYYOOYo.
....YYYOoooo..
...YYYO.......
..YYYO........
.YYYOYY.......
YYYO.YYO......
YYO.YYO.......
.o...o........""")

# ------------------------------------------------------------ medals
MEDAL = """
....RRWWRR....
....RRWWRr....
....RRWWRr....
....RRWWRr....
...442222r5...
..4422222255..
.442222222255.
.422222222225.
.422222222225.
.422222222225.
.422222222255.
..2222222255..
...22225555...
....555555...."""
EMB = {
    'medal_tanker': """
WWWWWW
WWWWWl
WWWWWl
WWWWll
.WWll.
..ll..""",
    'medal_attacker': """
....WW
...WWl
W.WWl.
.WWl..
.WWW..
W..l..""",
    'medal_support': """
..WW..
..WW..
WWWWWW
WWWWll
..Wl..
..ll..""",
}
for nm, e in EMB.items():
    a = center(sprite(MEDAL), 16, 16)
    blit(a, sprite(e), 5, 7)
    put(nm, outline(a))

I('soul', """
......C.......
.....CC.......
.....CCC......
....CCWC..C...
...CCWWCC.C...
..CCWWWCCCC...
..CCWWWWCCCB..
.CCWWWWWWCCB..
.CCWKWWKWCCB..
.CCWKWWKWCCB..
.CCCWWWWWCBB..
..CCCWWWCBB...
...BCCCBBB....
....BBBB......""")

# ------------------------------------------------------------ roles
I('role_tanker', """
gllllllllllg
lCCCCWWBBBBs
lCCCCWWBBBBs
lCCCCWWBBBBs
lWWWWWWlllls
lWWWWWlllls.
lBBBBWlbbbbs
gBBBBWlbbbbs
.gBBBWlbbbs.
.gBBBWlbbbs.
..gBBWlbbs..
...gsWlss...
.....ss.....""")

I('role_attacker', """
...........lWW
..........lWWl
.........lWWg.
........lWWg..
.......lWWg...
......lWWg....
.O...lWWg.....
.OO.lWWg......
..OOWWg.......
...OOo........
..5OOOO.......
.55..OOo......
O5....o.......
OO............""")

I('role_support', """
........GGGG..
.......GWGGGe.
.......GWGGGe.
......OGGGGee.
......OOGeeeO.
.....55OOOOO..
....555..O....
...555........
..555.....G...
.555.....GGG..
555.......G...
55............""")

# ------------------------------------------------------------ stars 8x8 (with outline)
STAR = """
...KK...
..KYYK..
KKKYYKKK
KYYYYYOK
.KYYYOK.
.KYYOOK.
KYOKKOOK
KKK..KKK"""
put('star_gold', recolor(sprite(STAR), {}))
put('star_silver', recolor(sprite(STAR), {'Y': 'l', 'O': 'g'}))
put('star_plat', recolor(sprite(STAR), {'Y': 'W', 'O': 'C'}))

# ------------------------------------------------------------ misc UI
I('lock', """
....ssss....
...sggggs...
..sg....sn..
..sg....sn..
..sg....sn..
.llllllllll.
llggggggggls
lggggKKgggss
lggggKKgggss
lgggggKgggss
lgggggKggsss
lggggggggsss
.ssssssssss.""")

I('check', """
............GG
...........GGG
..........GGGe
.........GGGe.
........GGGe..
GG.....GGGe...
GGG...GGGe....
eGGG.GGGe.....
.eGGGGGe......
..eGGGe.......
...eGe........
....e.........""")

I('clock', """
....BBBBBB....
..BBWWWWWWBB..
.BWWWWWKWWWWB.
.BWWWWWKWWWWb.
BWWWWWWKWWWWlb
BWWWWWWKWWWWlb
BWWWWWWKKKKWlb
BWWWWWWWWWWWlb
BWWWWWWWWWWllb
BWWWWWWWWWWllb
.BWWWWWWWWllb.
.BWWWWWWllllb.
..BBlllllbbb..
....bbbbbb....""")

I('gift', """
...YY....YY...
..YOOY..YOOY..
..YO.OYYO.OY..
...YOOYYOOY...
.RRRRRYYRRRRR.
RRRRRRYYRRRRRr
RpRRRRYORRRRRr
rrrrrrOorrrrrr
.RRRRRYYRRRRr.
.RpRRRYORRRRr.
.RRRRRYORRRRr.
.RRRRRYORRRrr.
.RRRRRYORRrrr.
.rrrrrOorrrrr.""")

I('scroll', """
.cccccccccccc.
c333333333334c
c4cccccccccc4c
.c3333333334c.
..3355555334..
..3333333334..
..3355553334..
..3333333334..
..3355555334..
..33333RR334..
.c33333RRr34c.
c4cccccccccc4c
c333333333334c
.cccccccccccc.""")

I('calendar', """
..s...s...s...
.RsRRRsRRRsRR.
RRRRRRRRRRRRRr
RRRRRRRRRRRRRr
WWWWWWWWWWWWWl
WWbbWbbWbbWWWl
WWbbWbbWbbWWWl
WWWWWWWWWWWWWl
WWbbWbbWRRWWWl
WWbbWbbWRRWWWl
WWWWWWWWWWWWWl
WWbbWbbWWWWWll
WWWWWWWWWWllll
.lllllllllll..""")


def chest(open_):
    a = new(24, 24)
    w = 22
    x0 = 1
    if not open_:
        top = 4
        # lid
        rrect(a, x0, top, x0 + w - 1, top + 7, '5', 2, bl=False, br=False)
        hl(a, x0 + 3, x0 + w - 4, top, 'c'); hl(a, x0 + 2, x0 + w - 3, top + 1, 'c')
        hl(a, x0, x0 + w - 1, top + 6, '6')
        for x in (7, 12, 17):
            vl(a, x, top + 1, top + 5, '6')
        ytrim = top + 7
    else:
        top = 1
        # inside of the raised lid (seen from the front)
        rrect(a, x0 + 1, top, x0 + w - 2, top + 8, 'o', 2, bl=False, br=False)
        rrect(a, x0 + 2, top + 1, x0 + w - 3, top + 8, '6', 1, bl=False, br=False)
        rect(a, x0 + 3, top + 2, x0 + w - 4, top + 8, '7')
        hl(a, x0 + 3, x0 + w - 4, top + 2, '6')
        # treasure
        rect(a, x0 + 1, top + 8, x0 + w - 2, top + 10, 'O')
        for x in range(x0 + 2, x0 + w - 2, 4):
            rect(a, x, top + 7, x + 2, top + 8, 'Y'); px(a, x, top + 7, 'W')
            px(a, x + 2, top + 9, 'o'); px(a, x + 1, top + 9, 'Y')
        px(a, 6, top + 5, 'W'); px(a, 5, top + 5, 'Y'); px(a, 7, top + 5, 'Y'); px(a, 6, top + 4, 'Y'); px(a, 6, top + 6, 'Y')
        px(a, 16, top + 4, 'W'); px(a, 16, top + 3, 'Y'); px(a, 15, top + 4, 'Y'); px(a, 17, top + 4, 'Y')
        px(a, 12, top + 6, 'C'); px(a, 13, top + 6, 'B'); px(a, 12, top + 7, 'B')
        ytrim = top + 10
    # body
    by0 = ytrim + 1
    by1 = 21
    rect(a, x0, by0, x0 + w - 1, by1, '5')
    for x in (7, 12, 17):
        vl(a, x, by0, by1, '6')
    hl(a, x0, x0 + w - 1, by1, '6')
    hl(a, x0, x0 + w - 1, by0 + 1, 'c') if False else None
    # gold trim: rim band + corner straps
    hl(a, x0, x0 + w - 1, ytrim, 'Y'); hl(a, x0, x0 + w - 1, ytrim + 1, 'o')
    top_s = (4 if not open_ else ytrim)
    for x in (x0, x0 + 1, x0 + w - 2, x0 + w - 1):
        vl(a, x, top_s + (2 if not open_ else 0), by1, 'O')
    vl(a, x0, top_s + 2, by1, 'Y'); vl(a, x0 + w - 1, top_s + 2, by1, 'o')
    hl(a, x0, x0 + w - 1, by1 + 1, 'o') if False else None
    hl(a, x0, x0 + w - 1, ytrim, 'Y')
    # lock plate
    lx = 10
    rect(a, lx, ytrim - 1, lx + 3, ytrim + 4, 'Y')
    vl(a, lx + 3, ytrim, ytrim + 4, 'O'); hl(a, lx, lx + 3, ytrim + 4, 'o')
    rect(a, lx + 1, ytrim + 1, lx + 2, ytrim + 2, K)
    if not open_:
        px(a, x0 + 3, 6, '4')
    return outline(a)


put('chest_closed', chest(False))
put('chest_open', chest(True))

I('skull', """
...WWWWWWWW...
..WWWWWWWWWl..
.WWWWWWWWWWWl.
.WWWWWWWWWWWl.
.WKKKWWWKKKWl.
.WKKKWWWKKKWl.
.WWKKWWWKKWWl.
.WWWWWKWWWWll.
..WWWWKWWWll..
...WWWWWWWl...
...WKWKWKWl...
...WlWlWlll...""")

I('skull_elite', """
O............O
OO..........Oo
OOO.WWWWWW.OOo
.oOWWWWWWWWOo.
..WWWWWWWWWWl.
..WKKWWWWKKWl.
..WRKWWWWRKWl.
..WKKWWWWKKWl.
..WWWWKKWWWWl.
...WWWKKWWll..
...WWWWWWWl...
...WKWKWKWl...
...WlWlWlll...""")

I('skull_boss', """
.Y...YY...Y..
.YY.YYYY.YY..
.YYYYYYYYYO..
.YCYYPYYCYO..
.OOOOOOOOOo..
RRRRRRRRRRRr.
RRRRRRRRRRRr.
RKKKRRRKKKRr.
RKYKRRRKYKRr.
RRKKRRRKKRrr.
.RRRRKRRRRr..
..RRRRRRRr...
..RKRKRKRr...
..rrrrrrrr...""")


def tri(a, x0, y0, n, c='W', s='l'):
    """right-pointing chunky triangle, height 2n, width n"""
    for i in range(n):
        vl(a, x0 + i, y0 + i, y0 + 2 * n - 1 - i, c)
        px(a, x0 + i, y0 + 2 * n - 1 - i, s)
    return a


a = new(16, 16); tri(a, 4, 2, 6); vl(a, 4, 2, 13, 'W'); rect(a, 4, 2, 5, 13, 'W'); px(a, 4, 13, 'l'); px(a, 5, 13, 'l')
a = new(16, 16)
for i in range(6):
    rect(a, 4 + i * 1, 2 + i, 5 + i * 1, 13 - i, 'W')
    px(a, 4 + i, 13 - i, 'l'); px(a, 5 + i, 13 - i, 'l')
rect(a, 10, 7, 11, 8, 'W'); px(a, 11, 8, 'l'); px(a, 10, 8, 'l')
put('speed1', outline(a))

a = new(16, 16)
for bx in (1, 8):
    for i in range(6):
        vl(a, bx + i, 2 + i, 13 - i, 'W')
        px(a, bx + i, 13 - i, 'l')
    vl(a, bx + 6, 7, 8, 'W'); px(a, bx + 6, 8, 'l')
put('speed2', outline(a))

a = new(16, 16)
for bx in (3, 9):
    rect(a, bx, 2, bx + 3, 13, 'W'); hl(a, bx, bx + 3, 13, 'l'); vl(a, bx + 3, 3, 13, 'l')
put('pause', outline(a))

I('gear', """
.....gllg.....
.ll..gllg..ll.
.lllglllsgllg.
..llllllllls..
..gllgKKglls..
gglllK..Klllgs
lllllK..Klllls
lllllK..Klllss
ggsllK..Kllsss
..glllKKllls..
..gllllllsss..
.glsgllsgslss.
.ss..glss..ss.
.....gsss.....""")

I('home', """
......RR......
.....RRRR..66.
....RRRRRR.66.
...RRRpRRRR66.
..RRRpRRRRRRr.
.RRRpRRRRRRRRr
RRRRRRRRRRRRRr
.r3333333333r.
..333333333c..
..3365533BB3c.
..3356533BB3c.
..33565333334.
..33565333344.
..ccccccccccc.""")

I('helmet', """
.......RR.....
......RRRr....
....ggRRRr....
...glllgRRr...
..gllllllgr...
..glWlllllgs..
.gllllllllgs..
.gKKKKlKKKKs..
.gllllglllgs..
.glKlKgKlKgs..
.gllllglllss..
..glllglgss...
...ggggsss....""")

I('bag', """
....55..55....
.....5555.....
....Y5555O....
.....5555.....
...55555555...
..55c5555555..
.55c555555556.
.5c5555YY5556.
555555YYOY5566
555555YOOY5566
555555YYOY5566
.555555OO5566.
.55555555566..
..666666666...""")

I('swords', """
Wl..........lW
WWl........lWW
.WWl......lWW.
..WWl....lWW..
...WWl..lWW...
....WWllWW....
.....WWWW.....
.....lWWl.....
....lWWWWl....
.O.lWW..WWl.O.
.OOWW....WWOO.
..OOO....OOO..
.5OOO....OOO5.
55..O....O..55""")

I('hand', """
WW....................
WWWW..................
.WWWW.................
.WWWWW................
..WWWWW...............
...WWWWW..............
....WWWWW.............
.....WWWWW.WWW........
......WWWWWWWlW.WW....
......WWWWWWlWWWWlW...
.....WWWWWWWlWWWlWWW..
....WWWWWWWWWWWWlWWl..
...WWlWWWWWWWWWWWWWl..
...WWWlWWWWWWWWWWWWl..
....WWWlWWWWWWWWWWll..
.....WWWWWWWWWWWWll...
......WWWWWWWWWWlll...
.......WWWWWWWWlll....
........WWWWWWlllBB...
.........lllllBBBBBb..
..........BBBBBBBBb...
............BBBBbb....""", 24, 24)

I('heart', """
..RRR....RRR..
.RRRRR..RRRRR.
RRpWRRRRRRRRRr
RRWpRRRRRRRRRr
RRpRRRRRRRRRRr
RRRRRRRRRRRRrr
RRRRRRRRRRRRrr
.RRRRRRRRRRrr.
..RRRRRRRRrr..
...RRRRRRrr...
....RRRRrr....
.....RRrr.....
......rr......""")

I('wall', """
lll..llll..lll
lgg..lggg..lgs
lgg..lggg..lgs
llllllllllllls
lggggsgggggsgs
lggggsgggggsgs
lsssssssssssss
lgsgggKKKgsggs
lgsggK656Kgggs
lssssK656Kssss
lggggK656Kgggs
lgsggK656Kgsgs
ssssssssssssss""")

I('arrow_up', """
......GG......
.....GGGG.....
....GGWGGG....
...GGWGGGGe...
..GGWGGGGGGe..
.GGGGGGGGGGGe.
GGGGGGGGGGGGGe
eeeeGGGGGeeeee
....GGGGGe....
....GGGGGe....
....GGGGGe....
....GGGGGe....
....GGGGGe....
....eeeeee....""")

I('plus', """
....GGGG....
....GWGe....
....GWGe....
....GGGe....
GGGGGGGGGGGG
GWWGGGGGGGGe
GGGGGGGGGGGe
eeeeGGGeeeee
....GGGe....
....GGGe....
....GGGe....
....eeee....""")

I('close', """
RR........RR
RpR......RRR
RRRR....RRRr
.RRRR..RRRr.
..RRRRRRRr..
...RRRRRr...
...RRRRRR...
..RRRRRRRR..
.RRRRrrRRRR.
RRRRr..rRRRR
RRRr....rRRr
rrr......rrr""")

I('refresh', """
....WWWWWW..W.
..WWWWWWWWWWW.
.WWWl...WWWWW.
.WWl.....WWWW.
WWl.....WWWWW.
WW............
ll............
............WW
.WWWWW......WW
.WWWW......WWl
.WWWWW....WWl.
.WWWWWWWWWWl..
.W..WWWWWll...""")

I('info', """
....BBBBBB....
..BBCCBBBBBB..
.BCCBBWWBBBBB.
.BCBBBWWBBBBb.
BCBBBBBBBBBBBb
BBBBBWWWBBBBBb
BBBBBBWWBBBBBb
BBBBBBWWBBBBbb
BBBBBBWWBBBBbb
BBBBBBWWBBBbbb
.BBBBWWWWBBbb.
.BBBBBBBBbbbb.
..BBbbbbbbbb..
....bbbbbb....""")

I('patrol', """
.........o............
.........oo...........
........ooo...o.......
........oOOo..........
.......ooOOoo.........
.......oOOOOo...o.....
......ooOYYOoo........
......oOOYYOOo........
.....ooOYYYYOoo.......
.....oOOYYYYOOo.......
.....oOYYWWYYOo.......
.....oOYWWWWYOo.......
.....oOYYWWYYOo.......
...55.oOYYYYOo.55.....
..5555.oOOOOo.5555....
...65555oooo55556.....
..g..6555555556..g....
.ggs.555566555..ggs...
.gss5555....5555gss...
..s.665......566.s....
.....6........6.......""", 24, 24)

I('mail', """
WWWWWWWWWWWWWW
WsWWWWWWWWWWsl
WWsWWWWWWWWsWl
WWWsWWWWWWsWWl
WWWWsWRRWsWWWl
WWWWWsRrsWWWWl
WWWWWWssWWWWWl
WWWWWWWWWWWWWl
WWWWWWWWWWWWll
Wlllllllllllll""")


if __name__ == '__main__':
    sheet(made, os.path.join(PREV, 'icons.png'), scale=5, cols=10)
    for n, a in made:
        bad = check_palette(a)
        if bad:
            print('off-palette', n, bad[:4])
    print('wrote', len(made), 'icons')
