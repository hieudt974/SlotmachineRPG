"""Palette and compositor of the tiny 12px style: no outline, every material ends in its own dark shade."""
from PIL import Image
C = dict(
 k='#14101c', e='#1c1020', w='#ffffff',
 M='#8c4438', S='#cf7f58', s='#f3b588', W='#ffd8ac',   # skin
 G='#3f4670', g='#7883ac', h='#b4c0de',                # steel
 B='#1c2766', b='#2b55c4', c='#5b9bf0',                # blue
 N='#3c1d26', n='#74402c', m='#ae6e3e',                # brown
 Y='#a3561c', y='#efb230', l='#ffec90',                # gold
 R='#621530', r='#c02c38', q='#f26a52',                # red
 D='#143f3a', d='#217a40', f='#5cba3e', F='#bfe868',   # green
 P='#331858', p='#66309c', u='#a45ce0', U='#e4bcff',   # purple
 X='#741856', x='#d03888', A='#ff98bc',                # magenta
 O='#962c18', o='#e46a22', i='#ffae46',                # orange
 T='#1c62a6', t='#4cc6f0', a='#ccfbff',                # cyan
 V='#7f8aba', v='#dbe1f4',                             # white cloth
 z='#26223e', Z='#454168',                             # dark cloth
 J='#24766e', j='#5ccaa0', H='#b8f6d0',                # mint
 L='#b49c78', E='#efe3be',                             # bone, fur
)
C = {a: tuple(int(b[i:i+2], 16) for i in (1, 3, 5)) + (255,) for a, b in C.items()}

def rows(t): return t.strip('\n').split('\n')

def flip(t):
    r = rows(t); w = max(map(len, r))
    return '\n'.join(x.ljust(w, '.')[::-1] for x in r)

def bar(x, w, y):
    """The flat ground line. It is the bottom row of every sprite and its middle is the pivot."""
    return ('k' * w, x, y)

def compose(parts):
    """parts: (map, x, y) from back to front, the last one is the ground bar. Returns image, pivot column."""
    px = {}
    for t, ox, oy in parts:
        for y, r in enumerate(rows(t)):
            for x, c in enumerate(r):
                if c not in '. ' and y + oy <= parts[-1][2]: px[(x + ox, y + oy)] = C[c]
    xs = [p[0] for p in px]; ys = [p[1] for p in px]; x0, y0 = min(xs), min(ys)
    im = Image.new('RGBA', (max(xs) - x0 + 1, max(ys) - y0 + 1))
    for (x, y), c in px.items(): im.putpixel((x - x0, y - y0), c)
    t, bx, by = parts[-1]
    return im, bx - x0 + len(t) / 2
