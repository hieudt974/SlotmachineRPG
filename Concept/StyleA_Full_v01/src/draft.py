"""python draft.py <out.png> <cols> <cell> <zoom> name:list ... ; quick look at any list of part stacks"""
import sys, importlib
from PIL import Image, ImageDraw, ImageFont
from pal import compose, C, rows
def grid(items, out, cols, cell, z):
    W = Image.new('RGB', (cols * cell, -(-len(items) // cols) * (cell + 3)), (112, 128, 96)); lab = []
    for n, (k, p) in enumerate(items):
        for q in p:
            bad = {c for r in rows(q[0]) for c in r if c not in C and c not in '. '}
            if bad: print('BAD', k, bad)
        im = compose(p)[0]; x, y = n % cols * cell, n // cols * (cell + 3); W.paste(im, (x + cell // 2 - im.width // 2, y + cell - 1 - im.height), im); lab.append((x, y + cell, f'{k} {im.width}x{im.height}'))
    W = W.resize((W.width * z, W.height * z), 0); d = ImageDraw.Draw(W); f = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
    for x, y, t in lab: d.text((x * z + 3, y * z + 1), t, font=f, fill='white')
    W.save(out)
