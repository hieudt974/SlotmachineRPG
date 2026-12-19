"""Tiny code-art engine for the Slot Battler hero strips.

Sprites are composed from text-row layers on a 32x32 cell, every layer can get a
dark separation ring where it overlaps what is below, and the whole silhouette gets
a 1px outline at the end.  Colours are ENDESGA-32 only.
"""
from PIL import Image

CELL = 32
FRAMES = 9

PAL = {
    'k': '181425', 'w': 'ffffff', 'l': 'c0cbdc', 'g': '8b9bb4', 'd': '5a6988',
    'D': '3a4466', 'N': '262b44',
    's': 'e8b796', 'S': 'e4a672', 't': 'c28569', 'c': 'ead4aa',
    'r': 'e43b44', 'R': 'a22633', 'h': 'ff0044',
    'o': 'f77622', 'O': 'be4a2f', 'n': 'd77643',
    'y': 'fee761', 'Y': 'feae34',
    'b': '0099db', 'B': '124e89', 'C': '2ce8f5',
    'e': '63c74d', 'E': '3e8948', 'G': '265c42', 'T': '193c3e',
    'p': 'b55088', 'P': '68386c', 'i': 'f6757a',
    'm': 'b86f50', 'M': '733e39', 'u': '3e2731',
}
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in PAL.items()}
OUTLINE = 'k'


def G(text):
    """Text block -> list of rows (blank first/last lines dropped)."""
    rows = text.split('\n')
    while rows and not rows[0].strip():
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()
    return [r.strip(' ') for r in rows]


def recolor(rows, mapping):
    return [''.join(mapping.get(ch, ch) for ch in r) for r in rows]


def transpose(rows):
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, '.') for r in rows]
    return [''.join(rows[y][x] for y in range(len(rows))) for x in range(w)]


def flip(rows):
    w = max(len(r) for r in rows)
    return [r.ljust(w, '.')[::-1] for r in rows]


class Cv:
    def __init__(self):
        self.p = {}
        self.fx = {}  # glow pixels: drawn last, never outlined

    def px(self, x, y, ch):
        if ch in '. ':
            return
        if ch == '_':
            self.p.pop((x, y), None)
            return
        if ch not in PAL:
            raise ValueError('unknown palette char %r' % ch)
        self.p[(x, y)] = ch

    def glow(self, x, y, ch):
        self.fx[(x, y)] = ch

    def stamp(self, rows, x, y, m=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if m:
                    ch = m.get(ch, ch)
                self.px(x + i, y + j, ch)

    def rect(self, x0, y0, x1, y1, ch):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, ch)

    def line(self, x0, y0, x1, y1, ch):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, ch)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ring(self):
        out = set()
        for (x, y) in self.p:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in self.p:
                    out.add(q)
        return out

    def over(self, layer, ol=True):
        """Composite a layer on top; ol=True darkens the pixels just around it."""
        if ol:
            for q in layer.ring():
                if q in self.p:
                    self.p[q] = OUTLINE
        self.p.update(layer.p)
        self.fx.update(layer.fx)
        return self

    def finish(self):
        for q in self.ring():
            self.p[q] = OUTLINE
        for q, ch in self.fx.items():
            self.p[q] = ch
        for (x, y) in self.p:
            if not (0 <= x < CELL and 0 <= y < CELL):
                raise ValueError('pixel out of cell at %s' % ((x, y),))
        return self

    def image(self):
        im = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
        for (x, y), ch in self.p.items():
            im.putpixel((x, y), RGB[ch] + (255,))
        return im


def layer(fn, *a, **k):
    L = Cv()
    fn(L, *a, **k)
    return L


def strip(frames):
    im = Image.new('RGBA', (CELL * len(frames), CELL), (0, 0, 0, 0))
    for i, c in enumerate(frames):
        im.paste(c.image(), (i * CELL, 0))
    return im


# ---------------------------------------------------------------- shared rig
# base positions of the humanoid template (idle frame 0)
HEAD_X, HEAD_Y = 11, 9      # 10x10 head fill -> x 11..20, y 9..18
BODY_X, BODY_Y = 12, 19     # 8x7 torso fill  -> x 12..19, y 19..25
LEGS_X, LEGS_Y = 11, 25     # 5 rows -> y 25..29 (row 25 normally under the torso)

# dx, dy, legs pose, legs dx, action
MOTION = [
    (0, 0, 'stand', 0, 'idle'),
    (0, 1, 'stand', 0, 'idle'),
    (0, 1, 'w0', 0, 'walk'),
    (0, 0, 'w1', 0, 'walk'),
    (0, 1, 'w2', 0, 'walk'),
    (0, 0, 'w3', 0, 'walk'),
    (-1, 0, 'stand', 0, 'wind'),
    (2, 1, 'w0', 1, 'strike'),
    (1, 0, 'stand', 0, 'rec'),
]

# a/A = near/far trouser, f/F = near/far boot
LEGS = {
    'stand': G('''
..aaaaaa
..aaaaAA
..aa..AA
..ff..FF
..fff.FFF
'''),
    'w0': G('''
..aaaaaa
..AAaaaa
.AA...aa
FF.....ff
FFF....fff
'''),
    'w1': G('''
..aaaaaa
...aaaA
...aaAA
...ffFFF
...fff
'''),
    'w2': G('''
..aaaaaa
..aaaaAA
.aa...AA
ff.....FF
fff....FFF
'''),
    'w3': G('''
..aaaaaa
...AAaa
...AAaa
...FFfff
...FFF
'''),
}

# long robe: a = cloth, A = cloth shadow, x = hem trim, f = shoe
ROBE = {
    'stand': G('''
..aaaaaaa
.Aaaaaaaa
.Aaaaaaaaa
.Axxxxxxxx
...ff..ff
'''),
    'w0': G('''
..aaaaaaa
.Aaaaaaaa
AAaaaaaaaa
Axxxxxxxxx
.ff.....ff
'''),
    'w1': G('''
..aaaaaaa
..Aaaaaaa
..Aaaaaaa
..Axxxxxx
....fff
'''),
    'w2': G('''
..aaaaaaa
.Aaaaaaaa
.Aaaaaaaaa
.Axxxxxxxxx
..ff....ff
'''),
    'w3': G('''
..aaaaaaa
..Aaaaaaa
..Aaaaaaa
..Axxxxxx
.....fff
'''),
}


def humanoid(S, f):
    """Render frame f of a humanoid spec S -> finished Cv."""
    dx, dy, lg, ldx, act = S.get('motion', MOTION)[f]
    c = Cv()
    ctx = dict(f=f, dx=dx, dy=dy, act=act)
    if 'back' in S:
        S['back'](c, **ctx)
    L = Cv()
    lx, ly = S.get('legs_off', (0, 0))
    L.stamp(S['legs'][lg], LEGS_X + lx + ldx, LEGS_Y + ly)
    c.over(L, ol=False)
    L = Cv()
    bx, by = S.get('body_off', (0, 0))
    body = S['body'][act] if isinstance(S['body'], dict) else S['body']
    L.stamp(body, BODY_X + bx + dx, BODY_Y + by + dy)
    c.over(L, ol=S.get('body_ol', False))
    if 'mid' in S:
        S['mid'](c, **ctx)
    L = Cv()
    hx, hy = S.get('head_off', (0, 0))
    head = S['head'][act] if isinstance(S['head'], dict) else S['head']
    hdx = S.get('head_lead', {}).get(act, 0)
    L.stamp(head, HEAD_X + hx + dx + hdx, HEAD_Y + hy + dy)
    c.over(L)
    if 'front' in S:
        S['front'](c, **ctx)
    return c.finish()
