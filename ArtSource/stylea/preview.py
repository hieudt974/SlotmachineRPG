"""python preview.py OUT.png ZOOM id... : all 18 frames of some units, one row each"""
import json, sys, os
from PIL import Image, ImageDraw
from build_units import OUT
U = {i['id']: i for i in json.load(open(OUT + '/units.json'))['items']}
def sheet(ids, z):
    R = []
    for k in ids:
        u = U[k]; s = Image.open(f'{OUT}/Units/{k}.png'); w, h = u['fw'], u['fh']; r = Image.new('RGB', (w * 18 + 12, h + 2), '#77866a')
        for i in range(18): f = s.crop((i % 9 * w, i // 9 * h, i % 9 * w + w, i // 9 * h + h)); r.paste(f, (i * w + i // 6 * 6, 1), f)
        r = r.resize((r.width * z, r.height * z), 0); ImageDraw.Draw(r).text((3, 1), k, fill='white'); R.append(r)
    W = Image.new('RGB', (max(r.width for r in R), sum(r.height + 3 for r in R)), '#333'); y = 0
    for r in R: W.paste(r, (0, y)); y += r.height + 3
    return W
if __name__ == '__main__': i = sheet(sys.argv[3:], int(sys.argv[2])); i.save(sys.argv[1]); print(i.size)
