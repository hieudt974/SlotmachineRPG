"""Slot Battler - slot machine extension art: special reel symbols (Art/UI, 24x24) and the slot roguelike
card icons (Art/Cards, 20x20). Run: python gen_slot_ext.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pxlib import *

made = []

# ---------------------------------------------------------------- motifs (ASCII, ENDESGA-32 keys)
COIN = """
....OOOOOO....
..OOYYYYYYOO..
.OYYOOOOOOYYo.
.OYOOYYYYOOYo.
OYOOYOOOOYOOYo
OYOYOOYYOOYOYo
OYOYOYOOYOYOYo
OYOYOYOOYOYOYo
OYOYOOYYOOYOYo
OYOOYOOOOYOOYo
.OYOOYYYYOOYo.
.oYYOOOOOOYYo.
..ooYYYYYYoo..
....oooooo....
"""

BOMB = """
...........Y.
..........YOY.
.........o.Y..
........o.....
.......5......
.....kkkk.....
...kkkkkkkk...
..kkssskkkkk..
.kkslskkkkkkk.
.kkssskkkkkkk.
.kkkkkkkkkkkk.
.kkkkkkkkkkkK.
.kkkkkkkkkkKK.
..kkkkkkkkKK..
...kkkkkKKK...
.....KKKK.....
"""

SHIELD = """
..BBBBBBBBBB..
.BCCCCCCCCCCb.
BCCBBBBBBBBBbb
BCBBBBWWBBBBbb
BCBBBBWWBBBBbb
BCBBWWWWWWBBbb
BCBBWWWWWWBBbb
BCBBBBWWBBBBbb
.BCBBBWWBBBbb.
.BCBBBBBBBBbb.
..BCBBBBBBbb..
...BCBBBBbb...
....BCBBbb....
.....bbbb.....
"""

STAR = """
......YY......
......YY......
.....YOOY.....
.....YOOY.....
YYYYYYOOYYYYYY
.YOOOOOOOOOOo.
..YOOOOOOOOo..
...YOOOOOOo...
...YOOOOOOo...
..YOOOooOOOo..
..YOOo..oOOo..
.YOo......oOo.
.Yo........oo.
"""

PIN = """
....RRRRRR....
...RpRRRRRr...
...RRRRRRRr...
....rRRRRr....
.....RRRR.....
....RRRRRR....
...RpRRRRRrr..
...rrrrrrrrr..
.......l......
.......l......
.......g......
.......g......
.......s......
"""

GEAR = """
......ll......
...g.llll.g...
..glglllllgg..
...glllllgg...
.glll....ggg..
lllg......ggl.
lllg......ggl.
.ggl......ggs.
.gggs....ggs..
...gggggggs...
..gsgggggsss..
...s.gggs.s...
......ss......
"""

DROP = """
..k..
.kBk.
kBCBk
kBBBk
.kkk.
"""

POUCH = """
.....5555.....
....5....5....
.....6666.....
....666666....
...65555556...
..6555555556..
.655kkkk5556..
.65kkkkkk556..
.65kskkkk556..
.65kkkkkk556..
.655kkkk5556..
.65555555556..
..666666666...
"""

MEDAL = """
..RR....BB..
..RRR..BBB..
...RRRBBB...
....RRBB....
....OOOO....
..OOYYYYOO..
.OYYOOOOYYo.
.OYOOYYOOYo.
.OYOYOOYOYo.
.OYOOYYOOYo.
.oYYOOOOYYo.
..ooYYYYoo..
....oooo....
"""

JOKER_HAT = """
..YY......YY..
.YOOo....YOOo.
..RR..YY..BB..
..RRR.YO.BBB..
..RRRRVVBBBB..
...RRRVVBBB...
...OYOYOYOYO..
...WWWWWWWWl..
...WKWWWWKWl..
...WWRRRRWWl..
....WWWWWWl...
"""

PIG = """
..pp.......pp...
..ppp.....ppp...
...pppppppppp...
..ppppppppppppp.
.ppKpppppppKppp.
.pppppppppppppp.
pppppVVVVppppppp
pppppVKKVppppppp
pppppVVVVppppppV
.pppppppppppppVV
..ppVVppppVVpp..
..VV.......VV...
"""

GOO = """
.GGGGGG.
GeGGGGGG
.GGeGGG.
..G..G..
..G.....
"""

HEART = """
..RRRR..RRRR..
.RppRRRRRRRRr.
RpWpRRRRRRRRrr
RpppRRRRRRRRrr
RRRRRRRRRRRRrr
.RRRRRRRRRRrr.
..RRRRRRRRrr..
...RRRRRRrr...
....RRRRrr....
.....RRrr.....
......rr......
"""

RETICLE = """
.....kk.....
...kkkkkk...
..kk.kk.kk..
.kk..kk..kk.
.k...kk...k.
kkkkkRRkkkkk
kkkkkRRkkkkk
.k...kk...k.
.kk..kk..kk.
..kk.kk.kk..
...kkkkkk...
.....kk.....
"""

REEL = """
.kkkkkkkkkkkk.
k333333333333k
k3RRR3RRR3RR3k
k333333333333k
kOOOOOOOOOOOOk
kOYYYOYYYOYYOk
kOOOOOOOOOOOOk
k333333333333k
k3GGG3BBB3VV3k
k333333333333k
.kkkkkkkkkkkk.
"""

BURST = """
O......O......O
.O.....O.....O.
..O....Y....O..
...O..YYY..O...
....YYYYYYY....
.....YYWYY.....
OOOYYYWWWYYYOOO
.....YYWYY.....
....YYYYYYY....
...O..YYY..O...
..O....Y....O..
.O.....O.....O.
O......O......O
"""

HAND = """
.....hh.......
....hcch.hh...
....hcch.hch..
.hh.hcch.hch..
.hch.hcchhch..
.hch.hcchhch..
..hchhhcchcchh
..hcchhhhchcch
...hcccccccch.
...hhhhhhhhch.
....hhhhhhhh..
.....hhhhhh...
.....444444...
.....555555...
"""

GRID = """
kkkkkkkkkkkkk
k333k333k333k
k333k333k333k
k333k333k333k
kkkkkkkkkkkkk
k333kYYYk333k
k333kYOYk333k
k333kYYYk333k
kkkkkkkkkkkkk
k333k333k333k
k333k333k333k
k333k333k333k
kkkkkkkkkkkkk
"""

CROSS = """
YY.........YY
YOY.......YOY
.YOY.....YOY.
..YOY...YOY..
...YOY.YOY...
....YOYOY....
.....YOY.....
....YOYOY....
...YOY.YOY...
..YOY...YOY..
.YOY.....YOY.
YOY.......YOY
YY.........YY
"""

BAN = """
....RRRRR....
..RRR...RRR..
.RR.......rR.
.R.......rr..
RR......rr.RR
R......rr...R
R.....rr....R
R....rr.....R
RR..rr.....RR
.R.rr......R.
.RRr......RR.
..RRR...RRR..
....RRRRR....
"""

KEY = """
..OOOO........
.OYYYYO.......
OYO..OYO......
OY....YO......
OY....YO......
OYO..OYO......
.OYYYYOO......
..OOOOYOO.....
.......YOO....
........YOOO..
.........YOYO.
..........YOO.
.........YO...
"""

SEVENS = """
RRRR.RRRR.RRRR
rrrR.rrrR.rrrR
..Rr...Rr...Rr
.Rr...Rr...Rr.
.Rr...Rr...Rr.
Rr...Rr...Rr..
Rr...Rr...Rr..
"""

DYNAMITE = """
...Y...Y...Y..
..YO..YO..YO..
...5...5...5..
..RRR.RRR.RRR.
..RpR.RpR.RpR.
..RRR.RRR.RRR.
..RRR.RRR.RRR.
.kkkkkkkkkkkk.
.k3333333333k.
.kkkkkkkkkkkk.
..RRR.RRR.RRR.
..RRR.RRR.RRR.
..rrr.rrr.rrr.
"""

WAVES = """
..V.........V..
.V...V...V...V.
V...V..C..V...V
V..V..CCC..V..V
V..V..CWC..V..V
V..V..CCC..V..V
V...V..C..V...V
.V...V...V...V.
..V.........V..
"""


def S(txt):
    return sprite(txt)


def tint(a, mapping):
    return recolor(a, {col(k): col(v) for k, v in mapping.items()})


def scaled(a, f=2):
    return a.repeat(f, axis=0).repeat(f, axis=1)


def sym(name, a):
    a = outline(center(a, 24, 24))
    save(a, 'UI', name)
    made.append((name, a))


def card(name, *layers):
    """layers: (motif array, dx, dy) blitted on a 20x20 canvas, then outlined."""
    out = new(20, 20)
    for m, dx, dy in layers:
        sh, sw = m.shape[:2]
        blit(out, m, (20 - sw) // 2 + dx, (20 - sh) // 2 + dy)
    out = outline(out)
    save(out, 'Cards', name)
    made.append((name, out))


# ---------------------------------------------------------------- reel symbols
sym('slot_coin', S(COIN))
sym('slot_bomb', S(BOMB))
sym('slot_shield', S(SHIELD))
sym('slot_star', S(STAR))
sym('slot_pin', S(PIN))

# ---------------------------------------------------------------- cards
pin, gold_pin = S(PIN), tint(S(PIN), {'R': 'O', 'p': 'Y', 'r': 'o'})
small_bomb = S(BOMB)
card('rlt_spare_pin', (pin, -3, 0), (pin, 3, 1))
card('rlt_oiled_gears', (S(GEAR), -1, 0), (S(DROP), 5, 5))
card('rlt_powder_pouch', (S(POUCH), 0, 1))
card('rlt_consolation_prize', (S(MEDAL), 0, 0))
card('rlt_lucky_joker', (S(JOKER_HAT), 0, 0))
card('rlt_piggy_bank', (S(PIG), 0, 1), (S("""
.OOO.
OYYYo
.ooo.
"""), 0, -6))
card('rlt_sticky_pin', (pin, 0, -1), (S(GOO), 0, 6))
card('rlt_heart_lock', (S(HEART), 0, 2), (S("""
.gggg.
gl..gs
gl..gs
"""), 0, -6))
card('rlt_gilded_pin', (gold_pin, 0, 0))
card('rlt_precision_reels', (S(REEL), 0, -2), (S(RETICLE), 3, 3))
card('rlt_chain_reaction', (small_bomb, -3, -1), (S("""
O.O.O
.Y.Y.
"""), 4, 6))
card('rlt_shrapnel', (S(BURST), 0, 0), (small_bomb, 0, 1))
card('rlt_steady_hand', (S(HAND), 0, 0))
card('rlt_center_stage', (S(GRID), 0, 0))
card('rlt_crossroads', (S(CROSS), 0, 0))
card('rlt_favored_hero', (S(HEART), 0, 1), (S(STAR), 4, -4))
card('rlt_narrow_reels', (S(REEL), 0, 0), (S(BAN), 0, 0))
card('rlt_master_locksmith', (S(KEY), 0, 0))
card('rlt_wild_heart', (S(HEART), 0, 2), (S(JOKER_HAT), 0, -3))
card('rlt_jackpot_engine', (S(SEVENS), 0, 0))
card('rlt_demolition_kit', (S(DYNAMITE), 0, 0))
card('rlt_reel_resonance', (S(WAVES), 0, 0))

if __name__ == '__main__':
    sheet(made, os.path.join(PREV, 'slot_ext.png'), scale=6, cols=9)
    for n, a in made:
        bad = check_palette(a)
        if bad:
            print('off-palette', n, bad[:4])
    print('wrote', len(made))
