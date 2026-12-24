"""Export option A: 1x transparent PNGs, bottom row = ground, plus pivots.json (column of the feet)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from pal import compose
from heroes import HEROES, FLOAT
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'sprites')
os.makedirs(OUT, exist_ok=True); piv = {}
for hid, _, _, forms in HEROES:
    for f, parts in enumerate(forms, 1):
        im, x0 = compose(parts); gap = FLOAT.get((hid, f), 0)
        o = Image.new('RGBA', (im.width, im.height + gap)); o.paste(im, (0, 0))
        k = f'hero_{hid}_f{f}'; o.save(os.path.join(OUT, k + '.png')); piv[k] = [x0 + 6]
json.dump(piv, open(os.path.join(HERE, 'pivots.json'), 'w'), indent=1)
