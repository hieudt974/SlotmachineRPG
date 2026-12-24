"""Exports every concept at true pixel size: units, props, slot symbols (54x54: 18x18 with a margin, so a 144 px cell shows 8 px per pixel), portraits (48x48), icons (square, true size), effects."""
import json, os
from PIL import Image
from pal import compose
from heroes2 import HEROES, FLOAT
from mon_a import CAMPS_A
from mon_b import CAMPS_B
from misc import SUMMONS, SHOTS, SYMBOLS
from vfx import VFX
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
from mon_v2 import V2      # second pass after review 1
CAMPS = [(n, t, bg, [(k, nm, tag, V2.get(k, p)) for k, nm, tag, p in ms]) for n, t, bg, ms in CAMPS_A + CAMPS_B]
FLY = {'mire_dartfly': 5, 'sand_tyrant': 5, 'rock_bat': 7, 'howl_owl': 5, 'howl_wisp': 3, 'howl_banshee': 4, 'band_raven': 3}
def body(parts):   # biggest map = the body; its middle is the pivot
    return max(parts, key=lambda p: sum(c not in '. \n' for c in p[0]))
def face(im, px):  # 24x24 window on the head, doubled
    y = im.height - 24 if im.height <= 26 else (im.height - 24) // 3
    x = (im.width - 24) // 2 if im.width <= 24 else round(min(max(px - 12, 0), im.width - 24))
    c = Image.new('RGBA', (24, 24)); c.paste(im, (-x, -y)); return c.resize((48, 48), 0)
def icon(im):      # the whole unit in a square cell at true pixel size; units.json holds the cell size of each unit
    im = im.crop(im.getbbox()); n = max(im.size); c = Image.new('RGBA', (n, n)); c.paste(im, ((n - im.width) // 2, n - im.height)); return c
def main():
    piv = {}
    for d in ('units', 'faces', 'icons', 'slot', 'props', 'vfx'): os.makedirs(f'{OUT}/sprites/{d}', exist_ok=True)
    def unit(k, parts):
        im, x0 = compose(parts); b = body(parts); w = max(len(r) for r in b[0].split('\n')); px = min(max(x0 + b[1] + w / 2, 0), im.width)
        im.save(f'{OUT}/sprites/units/{k}.png'); piv[k] = px; face(im, px).save(f'{OUT}/sprites/faces/{k}_face.png'); icon(im).save(f'{OUT}/sprites/icons/{k}_icon.png')
    for h, _, _, forms in HEROES:
        for n, p in enumerate(forms): unit(f'hero_{h}_f{n+1}', p)
    for c in CAMPS:
        for k, _, _, p in c[3]: unit('mon_' + k, p)
    for k, _, _, p in SUMMONS: unit(k, p)
    for _, l in SHOTS:
        for k, _, p in l: compose(p)[0].save(f'{OUT}/sprites/props/{k}.png')
    for k, p in SYMBOLS:
        im = compose(p)[0]; assert im.width <= 16 and im.height <= 16, (k, im.size)
        c = Image.new('RGBA', (18, 18)); c.paste(im, ((18 - im.width) // 2, (18 - im.height + 1) // 2)); c.resize((54, 54), 0).save(f'{OUT}/sprites/slot/{k}.png')
    n = 0
    for _, l in VFX:
        for _, im in l: n += 1; im.save(f'{OUT}/sprites/vfx/{n:02d}.png')
    json.dump(piv, open(f'{OUT}/sprites/pivots.json', 'w'), indent=1)
    print(len(piv), 'units', sum(len(l) for _, l in SHOTS), 'props', len(SYMBOLS), 'symbols', n, 'effects')
if __name__ == '__main__': main()
