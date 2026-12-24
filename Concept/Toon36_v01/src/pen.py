"""Flat-shape pixel pen: a sprite is a stack of parts, every part gets one black line. x = 0 is the middle, y = 0 the ground."""
import math
from PIL import Image, ImageDraw
OX, OY, W, H = 60, 84, 124, 92
def h(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) + (255,)
M = {k: tuple(map(h, v.split())) for k, v in dict(          # light, mid, dark
 steel='#dcefff #9cb2ea #5560b4', blue='#5cc4ff #2070f0 #2c2c9c', red='#ff6a48 #da2832 #861446',
 orange='#ffb63e #f27a22 #b43a1e', gold='#fff25e #ffc222 #d87412', green='#a2e022 #2ea424 #0c6450',
 brown='#d4903e #9e5626 #5c2428', purple='#cc80ff #7c36dc #42208e', pink='#ff80ba #d8326e #8c1652',
 cream='#fff4d2 #f2d2a2 #c28a7a', skin='#ffd6a4 #f2a270 #b85650', teal='#54f0d8 #18a8b2 #0e5a86',
 cyan='#d0faff #5adaff #2088da', white='#ffffff #d8e0ff #969ee2', dark='#62549a #322a5a #1a1436',
 mint='#b6ffd2 #52dea2 #1c9088', night='#4a62d8 #26309e #1a1a5c', fire='#fff6a0 #ffb02a #f0601c').items()}
K = h('#0a0812')
G = {'k': K, 'w': h('#ffffff'), 'a': h('#a4dcff'), 'y': M['gold'][1], 'Y': M['gold'][0]}

class Part:
    def __init__(s, line=True): s.im = Image.new('RGBA', (W, H)); s.line = line
    def _on(s, fn, clip):
        t = Image.new('L', (W, H)); fn(ImageDraw.Draw(t)); return t if not clip else Image.composite(t, Image.new('L', (W, H)), s.im.getchannel('A'))
    def _fill(s, fn, c, clip): s.im.paste(c or (0, 0, 0, 0), (0, 0), s._on(fn, clip)); return s
    def poly(s, pts, c, clip=False): return s._fill(lambda d: d.polygon([(round(x) + OX, round(y) + OY) for x, y in pts], fill=255, outline=255), c, clip)
    def ell(s, x0, y0, x1, y1, c, clip=False): return s._fill(lambda d: d.ellipse((x0 + OX, y0 + OY, x1 + OX, y1 + OY), fill=255), c, clip)
    def rect(s, x0, y0, x1, y1, c, clip=False): return s._fill(lambda d: d.rectangle((x0 + OX, y0 + OY, x1 + OX, y1 + OY), fill=255), c, clip)
    def seg(s, pts, w, c, clip=False): return s._fill(lambda d: d.line([(round(x) + OX, round(y) + OY) for x, y in pts], fill=255, width=w), c, clip)
    def map(s, t, x, y, mat=None):
        for j, r in enumerate(t.strip('\n').split('\n')):
            for i, ch in enumerate(r):
                if ch in '. ': continue
                s.im.putpixel((x + i + OX, y + j + OY), mat['lmd'.index(ch)] if mat and ch in 'lmd' else G[ch])
        return s
    def turn(s, pts, at, deg):
        a = math.radians(deg); return [(at[0] + x * math.cos(a) + y * math.sin(a), at[1] - x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    def mirror(s, ax=0):
        o = Image.new('RGBA', (W, H)); f = s.im.transpose(0); o.paste(f, (2 * (ax + OX) - (W - 1), 0)); s.im = o; return s

class Sprite:
    def __init__(s): s.im = Image.new('RGBA', (W, H))
    def add(s, *parts):
        for p in parts:
            if p.line:
                a = p.im.load()        # one-pixel spurs left by the polygon fill
                sp = [(x, y) for y in range(1, H - 1) for x in range(1, W - 1) if a[x, y][3] and sum(a[i, j][3] > 0 for i, j in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))) < 2]
                for x, y in sp: p.im.putpixel((x, y), (0, 0, 0, 0))
                a = p.im.load(); b = s.im.load()
                for y in range(1, H - 1):
                    for x in range(1, W - 1):
                        if not a[x, y][3] and (a[x-1, y][3] or a[x+1, y][3] or a[x, y-1][3] or a[x, y+1][3]): b[x, y] = K
            s.im.alpha_composite(p.im)
        return s
    def out(s, gap=0):
        b = s.im.getbbox(); bottom = max(b[3], OY + 1 if not gap else b[3])
        o = Image.new('RGBA', (b[2] - b[0], bottom - b[1] + gap)); o.paste(s.im.crop((b[0], b[1], b[2], bottom)), (0, 0)); return o, OX - b[0]
