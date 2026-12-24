"""python build.py            -> ../sprites/*.png + pivots.json
   python build.py <folder>   -> also enlarged drafts b_*.png there"""
import sys, os, json
from PIL import Image
from pal import compose
from heroes import HEROES
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'sprites')
os.makedirs(out, exist_ok=True)
piv, ims = {}, []
for hid, name, titles, forms in HEROES:
    row = []
    for n, parts in enumerate(forms, 1):
        im, ax = compose(parts); stem = f'hero_{hid}_f{n}'
        im.save(os.path.join(out, stem + '.png')); piv[stem] = [ax]; row.append((im, ax))
        print(stem, im.size, 'colours', len(im.getcolors()) - 1)
    ims.append(row)
json.dump(piv, open(os.path.join(out, 'pivots.json'), 'w'), indent=1)
if len(sys.argv) > 1:
    S = sys.argv[1]; CW, CH = 36, 34
    for r, row in enumerate(ims):
        W = Image.new('RGB', (4 * CW, CH), (124, 134, 140))
        for c, (im, ax) in enumerate(row): W.paste(im, (int(c * CW + CW / 2 - ax), CH - 2 - im.height), im)
        W.resize((W.width * 12, W.height * 12), 0).save(f'{S}/b_{r}.png')
    # silhouettes, then 1x 2x 3x on a green and a dark map colour
    W = Image.new('RGB', (4 * CW * 6, 5 * CH * 2), (230, 230, 230)); x0 = 0
    W = Image.new('RGB', (4 * CW, 5 * CH), (230, 230, 230))
    for r, row in enumerate(ims):
        for c, (im, ax) in enumerate(row):
            W.paste((20, 16, 28), (int(c * CW + CW / 2 - ax), r * CH + CH - 2 - im.height), im)
    W.resize((W.width * 6, W.height * 6), 0).save(f'{S}/b_sil.png')
    T = Image.new('RGB', (4 * CW * 6, 5 * CH * 6), (0, 0, 0)); k = 3
    for i, bg in enumerate([(122, 163, 84), (74, 76, 128), (108, 106, 84), (201, 160, 98)]):
        P = Image.new('RGB', (4 * CW, 5 * CH), bg)
        for r, row in enumerate(ims):
            for c, (im, ax) in enumerate(row): P.paste(im, (int(c * CW + CW / 2 - ax), r * CH + CH - 2 - im.height), im)
        T.paste(P.resize((P.width * 3, P.height * 3), 0), (i % 2 * 4 * CW * 3, i // 2 * 5 * CH * 3))
    T.save(f'{S}/b_maps.png')
