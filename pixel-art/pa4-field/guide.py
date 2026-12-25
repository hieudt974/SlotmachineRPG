"""The tutorial guide: the reel Joker drawn at twice the detail (idle, blink, talk), his speech bubble and its tail.
Usage: python pixel-art/pa4-field/guide.py [--install]"""
from pathlib import Path
import sys
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1]/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/UI/Field'
OUT = ART if '--install' in sys.argv else HERE/'out/UI/Field'
INK, SHADE, CREAM, EDGE, LIT = [tuple(bytes.fromhex(c)) + (255,) for c in ('190f25', 'd9a066', 'fbe6b8', 'f0cd90', 'fff6dc')]
NONE = (0, 0, 0, 0)

def scale2x(im):
    """EPX: doubles the pixels and keeps the diagonals clean, without any new colour."""
    w, h = im.size; p = im.load(); out = Image.new('RGBA', (w*2, h*2)); o = out.load()
    at = lambda x, y: p[min(max(x, 0), w-1), min(max(y, 0), h-1)]
    for y in range(h):
        for x in range(w):
            e, b, d, f, k = at(x, y), at(x, y-1), at(x-1, y), at(x+1, y), at(x, y+1)
            q = [e]*4
            if b != k and d != f: q = [d if d == b else e, f if b == f else e, d if d == k else e, f if k == f else e]
            for i in range(4): o[x*2+i % 2, y*2+i//2] = q[i]
    return out

def faces(src):
    """Idle, blink and talk, edited on the small head so they share every other pixel."""
    ink, white, lip = INK, src.getpixel((16, 20)), src.getpixel((18, 28))
    def edit(rows):
        im = src.copy()
        for y, a, b, c in rows:
            for x in range(a, b+1): im.putpixel((x, y), c)
        return im
    blink = edit([(21, 11, 16, white), (22, 12, 16, white), (23, 12, 15, white), (24, 13, 15, white), (21, 22, 25, white),
                  (20, 10, 10, white), (20, 23, 25, white), (25, 15, 15, white), (25, 21, 21, white),
                  (22, 20, 24, white), (23, 20, 24, white), (24, 21, 22, white), (23, 11, 15, ink), (23, 21, 24, ink)])
    talk = edit([(28, 17, 20, ink), (29, 17, 20, ink), (30, 17, 20, lip), (31, 18, 19, lip)])
    return {'guide_joker': src, 'guide_joker_blink': blink, 'guide_joker_talk': talk}

def bubble():
    im = Image.new('RGBA', (32, 32)); p = im.load()
    step = [6, 4, 3, 2, 1, 1]                     # inset of each row at the rounded corners
    ins = lambda i: step[i] if i < 6 else 0
    def inside(x, y, m):
        x, y, n = x-m, y-m, 32-2*m
        if not (0 <= x < n and 0 <= y < n): return False
        return min(x, n-1-x) >= ins(min(y, n-1-y))
    for y in range(32):
        for x in range(32):
            if inside(x, y, 2):
                p[x, y] = CREAM
                if not inside(x, y+1, 2) or not inside(x, y+2, 2): p[x, y] = SHADE
                elif not inside(x, y-1, 2): p[x, y] = LIT
                elif not inside(x+1, y, 2) or not inside(x-1, y, 2): p[x, y] = EDGE
            elif inside(x, y, 0): p[x, y] = INK
    return im

def tail():
    """Points down and to the left; its first rows cover the bubble's lower rim."""
    im = Image.new('RGBA', (20, 18)); p = im.load()
    for y in range(18):
        a = max(0, 8 - int(y*.6)); b = 18 - int(y*.95)
        for x in range(a, b+1):
            edge = x < a+2 or x > b-2 or y > 14
            p[x, y] = INK if edge else CREAM
    return im

def ticks():
    """Three little attention strokes."""
    im = Image.new('RGBA', (28, 24)); p = im.load()
    for (x0, y0), (x1, y1) in (((3, 17), (10, 21)), ((8, 7), (15, 15)), ((20, 3), (22, 12))):
        n = 24
        for r, c in ((2, INK), (1, (255, 195, 60, 255))):
            for i in range(n+1):
                x, y = round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n)
                for dx in range(-r, r+1):
                    for dy in range(-r, r+1):
                        if 0 <= x+dx < 28 and 0 <= y+dy < 24 and (c != INK or p[x+dx, y+dy] == NONE) and abs(dx)+abs(dy) <= r+(r > 1): p[x+dx, y+dy] = c
    return im

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    src = Image.open(ART/'slot_joker.png').convert('RGBA'); src = src.crop(src.getbbox())
    art = {**{n: scale2x(f) for n, f in faces(src).items()}, 'guide_bubble': bubble(), 'guide_tail': tail(), 'guide_ticks': ticks()}
    for n, im in art.items(): im.save(OUT/(n+'.png'))
    k = 5; sheet = Image.new('RGBA', (1650, 380), '#5a8f4a'); x = 10
    for im in art.values(): b = im.resize((im.width*k, im.height*k), 0); sheet.alpha_composite(b, (x, 10)); x += b.width+20
    sheet.save(HERE/'out/guide_preview.png')
    print({n: i.size for n, i in art.items()})
