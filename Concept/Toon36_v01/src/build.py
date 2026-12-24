"""Export option C: 1x transparent PNGs and pivots.json. python build.py [draft folder]"""
import json, os, sys
from PIL import Image
from heroes import HEROES, FLOAT
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sprites'); os.makedirs(OUT, exist_ok=True); piv = {}; ims = []
for hid, fn in HEROES:
    for f in range(1, 5):
        im, x = fn(f).out(FLOAT.get((hid, f), 0)); k = f'hero_{hid}_f{f}'; im.save(f'{OUT}/{k}.png'); piv[k] = [x]; ims.append(im); print(k, im.size)
json.dump(piv, open(OUT + '/pivots.json', 'w'), indent=1)
if len(sys.argv) > 1:
    for r in range(5):
        W = Image.new('RGB', (4 * 84, 84), (124, 140, 110))
        for c in range(4): im = ims[r * 4 + c]; W.paste(im, (c * 84 + 42 - im.width // 2, 80 - im.height), im)
        W.resize((W.width * 6, W.height * 6), 0).save(f'{sys.argv[1]}/c{r}.png')
