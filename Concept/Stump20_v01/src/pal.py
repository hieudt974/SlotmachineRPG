"""Palette and compositor of the stump style. Each material has 3-4 hue-shifted tones and two outline shades:
a mid-dark one for the lit side (top, left) and a near-black tinted one for the right and bottom."""
from PIL import Image
#        tones                                                             lit edge    dark edge
MAT = [
 (dict(G='#3f6cae', g='#86bfe2', h='#c4f4fb'),                            '#2d4a8c', '#141437'),   # steel
 (dict(B='#2b2c96', b='#2c68ea', c='#4fc8fa'),                            '#22227a', '#120e36'),   # blue
 (dict(M='#94432c', S='#cf8450', s='#ffdc90'),                            '#6e2430', '#1d0a1c'),   # skin
 (dict(N='#59152a', n='#8f321c', m='#c0602c'),                            '#4a1028', '#1e0818'),   # brown
 (dict(Y='#c45a18', y='#ffb61e', l='#fff07c'),                            '#8c2f22', '#2a0c20'),   # gold
 (dict(R='#7c0a4e', r='#dc1630', q='#ff6440'),                            '#5c084a', '#22062a'),   # red
 (dict(D='#0b5f58', d='#12a840', f='#62ee1c', F='#ccff46'),               '#0a5450', '#052024'),   # green
 (dict(P='#40208a', p='#7e38dc', u='#c67cff', U='#f2ccff'),               '#321872', '#150a36'),   # purple
 (dict(X='#8c1070', x='#f2347e', A='#ffa09c'),                            '#6a0c60', '#260630'),   # magenta
 (dict(O='#c62c14', o='#ff7c14', i='#ffc238'),                            '#8c1626', '#2c081e'),   # orange
 (dict(T='#167ab8', t='#2ed6f2', a='#c6fff2'),                            '#145a98', '#0c1c40'),   # cyan
 (dict(V='#84a8da', v='#dcf2f6', w='#ffffff'),                            '#4c68a8', '#1c1c48'),   # white
 (dict(z='#1e1b48', Z='#3a387e', C='#5c62b4'),                            '#17143c', '#0a0822'),   # dark cloth
 (dict(J='#0e8a8c', j='#3ee6aa', H='#c8ffb4'),                            '#0c6474', '#062433'),   # mint
 (dict(L='#c8965e', E='#ffeeb4'),                                         '#7c4632', '#220c1c'),   # bone
 (dict(k='#0b0718'),                                                      '#0b0718', '#0b0718'),
]
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)
C, LIT, DARK = {}, {}, {}
for tones, lit, dark in MAT:
    for k, v in tones.items(): C[k], LIT[k], DARK[k] = rgb(v), rgb(lit), rgb(dark)

def rows(t): return t.strip('\n').split('\n')
def flip(t):
    r = rows(t); w = max(map(len, r)); return '\n'.join(x.ljust(w, '.')[::-1] for x in r)

def compose(parts):
    """parts: (map, x, y[, outline]) back to front. The outline takes the tint of the pixel it hugs."""
    px = {}
    for part in parts:
        t, ox, oy = part[:3]; line = part[3] if len(part) > 3 else True
        own = {(x + ox, y + oy): c for y, r in enumerate(rows(t)) for x, c in enumerate(r) if c not in '. '}
        if line:
            for (x, y) in own:
                for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                    q = (x + dx, y + dy)
                    if q in own: continue
                    dark = (x, y + 0) and ((q[0] - 1, q[1]) in own or (q[0], q[1] - 1) in own)
                    n = next(own[p] for p in ((q[0]-1, q[1]), (q[0], q[1]-1), (q[0], q[1]+1), (q[0]+1, q[1])) if p in own)
                    px[q] = (DARK if dark else LIT)[n]
        px.update({p: C[c] for p, c in own.items()})
    x0 = min(x for x, _ in px); y0 = min(y for _, y in px)
    im = Image.new('RGBA', (max(x for x, _ in px) - x0 + 1, max(y for _, y in px) - y0 + 1))
    for (x, y), c in px.items(): im.putpixel((x - x0, y - y0), c)
    return im, -x0
