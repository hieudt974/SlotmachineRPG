"""Shared palette and compositor of the big-head 16px style. One letter = one colour."""
from PIL import Image
C = dict(
 k='#0b0712', e='#1b1226', w='#ffffff', W='#ffffff',
 s='#ffc794', S='#d9875a', M='#a55a3c',                # skin
 G='#46507a', g='#7e8cb4', h='#b9c6e0',                # steel
 B='#1d2f86', b='#2c5fd6', c='#5fa8f8',                # blue
 N='#43211f', n='#7a4027', m='#b06f3a',                # brown
 Y='#b56a18', y='#f6c232', l='#fff3a6',                # gold
 R='#78162e', r='#cb2a35', q='#f5705a',                # red
 D='#12493a', d='#1f8746', f='#62c93e', F='#c0ee6a',   # green
 P='#3a1a5c', p='#7432a6', u='#b862ea', U='#e8b4ff',   # purple
 X='#861a5e', x='#dc3c8c', A='#ff9ab8',                # magenta
 O='#a8380f', o='#f07a22', i='#ffb850',                # orange
 T='#1c74b4', t='#55ccf2', a='#ccf8ff',                # cyan
 V='#97a2cc', v='#e6e9f8',                             # white cloth
 z='#282440', Z='#484470',                             # dark cloth
 J='#2f8f86', j='#6fdcae', H='#c4f7d0',                # mint
 L='#cdb98c', E='#f3e8c4',                             # bone, fur
 **{'1': '#28506e', '2': '#4684a6', '3': '#7cbcd6',    # blue ogre skin
    '4': '#565468', '5': '#8e8ca2',                    # grey fur
    '7': '#7c4429', '8': '#b8744a',                    # dark skin
    '0': '#63806a', '9': '#a9c394',                    # grave skin
    '6': '#5c1f22', 'K': '#6f5cab', 'Q': '#ab95e2'},                                   # dried red
)
C = {a: tuple(int(b[i:i+2], 16) for i in (1, 3, 5)) + (255,) for a, b in C.items()}
OUT = C['k']

def rows(t):
    return [r for r in t.strip('\n').split('\n')]

def flip(t):
    r = rows(t); w = max(map(len, r))
    return '\n'.join(x.ljust(w, '.')[::-1] for x in r)

def weld(*parts):
    """Joins (map, x, y) pieces into one part, later over earlier: one outline around the whole, no line at the joint."""
    px = {(x + ox, y + oy): c for t, ox, oy in parts for y, r in enumerate(rows(t)) for x, c in enumerate(r) if c not in '. '}
    x0, x1 = min(x for x, _ in px), max(x for x, _ in px); y0, y1 = min(y for _, y in px), max(y for _, y in px)
    return ('\n'.join(''.join(px.get((x, y), '.') for x in range(x0, x1 + 1)) for y in range(y0, y1 + 1)), x0, y0)

def compose(parts):
    """parts: (map, x, y[, outline]) from back to front; every part gets its own black line."""
    P = 24; px = {}
    for part in parts:
        t, ox, oy = part[:3]; line = part[3] if len(part) > 3 else True
        own = {(x + ox, y + oy): C[c] for y, r in enumerate(rows(t)) for x, c in enumerate(r) if c not in '. '}
        if line:
            for (x, y) in own:
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + d[0], y + d[1])
                    if q not in own: px[q] = OUT
        px.update(own)
    x0 = min(x for x, _ in px); y0 = min(y for _, y in px)
    im = Image.new('RGBA', (max(x for x, _ in px) - x0 + 1, max(y for _, y in px) - y0 + 1))
    for (x, y), c in px.items(): im.putpixel((x - x0, y - y0), c)
    return im, -x0            # image, column of the main map's x = 0
