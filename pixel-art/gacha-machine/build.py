"""Jester gacha cabinet for the hero summon concept. 1x master, same grid and palette as Resources/Art/UI."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, '.claude/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite
ART = os.path.join(ROOT, 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/')
INK = '#141728'
RED = ['#4d1a33', '#7a2738', '#a93a42', '#cf4b4b', '#ee7a68']
GOLD = ['#7a4a1c', '#b8742a', '#f2b23a', '#ffd76e', '#fff1b8']
VIO = ['#2a1d4e', '#40296f', '#5a3d8c', '#7f55bd', '#a56be0']
NAVY = ['#0e1020', '#1d223c', '#2c3560', '#3d4870']
STEEL = ['#1d223c', '#3d4870', '#5b6687', '#8b96b8', '#c3cde4']
W, H = 236, 300

def plate(s, x0, y0, x1, y1, r, bevel=2, cut=3):
    """Bevelled plate, lit from the top left, with clipped corners."""
    c = cut
    pts = [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]
    s.polygon(pts, INK)
    s.rect(x0+2, y0+2, x1-2, y1-2, r[2])
    s.rect(x0+2, y0+2, x1-2, y0+1+bevel, r[4]); s.rect(x0+2, y0+2, x0+1+bevel, y1-2, r[3])
    s.rect(x0+2, y1-1-bevel, x1-2, y1-2, r[1]); s.rect(x1-1-bevel, y0+3, x1-2, y1-2, r[1])
    for px, py in ((x0+2, y0+2), (x1-2, y0+2), (x0+2, y1-2), (x1-2, y1-2)): s.px(px, py, INK)

def rail(s, x0, y0, x1, y1):
    s.rect(x0, y0, x1, y1, INK)
    s.rect(x0+1, y0+1, x1-1, y1-1, GOLD[2])
    if x1 - x0 > y1 - y0: s.rect(x0+1, y0+1, x1-1, y0+1, GOLD[4]); s.rect(x0+1, y1-1, x1-1, y1-1, GOLD[1])
    else: s.rect(x0+1, y0+1, x0+1, y1-1, GOLD[4]); s.rect(x1-1, y0+1, x1-1, y1-1, GOLD[1])

def gem(s, cx, cy):
    s.circle(cx, cy, 6, INK, fill=True); s.circle(cx, cy, 5, GOLD[1], fill=True); s.circle(cx, cy, 4, GOLD[3], fill=True)
    s.polygon([(cx, cy-3), (cx+3, cy), (cx, cy+3), (cx-3, cy)], RED[2]); s.px(cx-1, cy-1, RED[4]); s.px(cx, cy-2, RED[4])

s = Sprite(W, H)
# ---- plinth and feet
for x in (34, 176):
    plate(s, x, 280, x+26, 297, GOLD, 2, 4)
plate(s, 6, 262, 229, 286, VIO, 3, 5); rail(s, 10, 270, 225, 275)
# ---- body
plate(s, 13, 66, 222, 266, RED, 3, 5)
# side columns: violet diamonds, the jester's pattern
for x0 in (18, 205):
    s.rect(x0, 84, x0+12, 256, INK); s.rect(x0+1, 85, x0+11, 255, VIO[1])
    for k in range(10):
        y = 93 + k*17
        s.polygon([(x0+6, y-7), (x0+11, y), (x0+6, y+7), (x0+1, y)], VIO[3] if k % 2 else GOLD[2])
        s.polygon([(x0+6, y-7), (x0+6, y+7), (x0+1, y)], VIO[4] if k % 2 else GOLD[3])
# ---- reel window: 3 cells of 52 x 72, first cell at (39, 90)
s.rect(35, 86, 200, 165, INK)
for i in range(3):
    x = 38 + i*54
    s.rect(x, 89, x+51, 162, '#efe0bb'); s.rect(x, 89, x+51, 92, '#b59c74'); s.rect(x, 93, x+51, 95, '#d8c497')
    s.rect(x, 157, x+51, 162, '#c9b288'); s.rect(x, 89, x, 162, '#c9b288'); s.rect(x+51, 89, x+51, 162, '#c9b288')
rail(s, 30, 81, 205, 87); rail(s, 30, 164, 205, 170); rail(s, 30, 81, 36, 170); rail(s, 199, 81, 205, 170)
for x in (33, 202):
    for y in (84, 167): gem(s, x, y)
# ---- pity plate: ten lamp sockets, first centre at (45, 184), step 16
s.rect(37, 175, 198, 193, INK); s.rect(38, 176, 197, 192, NAVY[1]); s.rect(38, 176, 197, 176, NAVY[0])
for k in range(10):
    s.circle(46 + k*16, 184, 6, INK, fill=True); s.circle(46 + k*16, 184, 5, GOLD[1], fill=True)
    s.circle(46 + k*16, 184, 4, NAVY[2], fill=True); s.px(44 + k*16, 182, NAVY[3]); s.px(45 + k*16, 182, NAVY[3])
# ---- mouth where the soul comes out, and the key plate
plate(s, 74, 199, 161, 257, GOLD, 2, 5)
s.polygon([(80, 252), (80, 218), (88, 208), (147, 208), (155, 218), (155, 252)], INK)
s.polygon([(82, 252), (82, 219), (89, 210), (146, 210), (153, 219), (153, 252)], NAVY[0])
s.rect(84, 246, 151, 252, NAVY[1])
for k in range(6): s.polygon([(88 + k*10, 210), (97 + k*10, 210), (92 + k*10, 217)], '#f4e5c0'); 
plate(s, 42, 205, 69, 250, STEEL, 2, 3)
s.circle(55, 222, 5, INK, fill=True); s.polygon([(53, 224), (57, 224), (59, 237), (51, 237)], INK)
plate(s, 166, 205, 193, 250, STEEL, 2, 3)
for y in (214, 221, 228, 235, 241): s.rect(171, y, 188, y+1, INK)
body = s.composite()
# ---- marquee: arched violet sign with a gold rim, cut flat on top of the body
g = Sprite(W, 140)
g.ellipse(20, 18, 215, 138, INK); g.ellipse(22, 20, 213, 136, GOLD[2]); g.ellipse(23, 21, 211, 134, GOLD[3]); g.ellipse(25, 23, 211, 134, GOLD[2])
g.ellipse(29, 27, 206, 129, INK); g.ellipse(31, 29, 204, 127, VIO[1]); g.ellipse(31, 32, 204, 130, VIO[2])
for k in range(-4, 5):
    x = 117 + k*24
    g.polygon([(117, 112), (x-5 + k*3, 24), (x+5 + k*3, 24)], VIO[3], only=VIO[2])
sign = g.composite().crop((0, 0, W, 66))
from PIL import Image
im = Image.new('RGBA', (W, H + 22))
im.alpha_composite(body, (0, 22)); im.alpha_composite(sign, (0, 24))
t = Sprite(W, H + 22); rail(t, 9, 86, 226, 95); gem(t, 11, 90); gem(t, 224, 90)
im.alpha_composite(t.composite())
im.alpha_composite(Image.open(ART + 'UI/slot_joker.png').convert('RGBA'), (94, 0))
im.save(os.path.join(HERE, 'gacha_machine_1x.png'))
im.resize((W*4, (H+22)*4), 0).save(os.path.join(HERE, 'gacha_machine_4x.png'))
print(im.size, len(im.getcolors(9999)), 'colors')
