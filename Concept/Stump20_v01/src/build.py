"""python build.py [draft folder]: 1x PNGs, pivots.json and optional review drafts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from pal import compose
from heroes import HEROES, FLOAT
OUT = os.path.join(HERE, '..', 'sprites'); piv = {}; S = {}
for hid, name, _, forms in HEROES:
    for f, parts in enumerate(forms, 1):
        im, x0 = compose(parts); o = Image.new('RGBA', (im.width, im.height + FLOAT.get((hid, f), 0))); o.paste(im, (0, 0))
        k = f'hero_{hid}_f{f}'; o.save(f'{OUT}/{k}.png'); piv[k] = [x0 + 7]; S[k] = (o, x0 + 7); print(k, o.size)
json.dump(piv, open(OUT + '/pivots.json', 'w'), indent=1)
if len(sys.argv) > 1:
    D = sys.argv[1]; Z = 9; c = 46
    def grid(bg, sil=False):
        W = Image.new('RGB', (4 * c, 5 * c), bg); d = ImageDraw.Draw(W)
        for r, h in enumerate(HEROES):
            for f in range(4):
                im, p = S[f'hero_{h[0]}_f{f+1}']; x = f * c + 21; y = r * c + 42
                if not sil: d.ellipse((x - 11, y - 4, x + 11, y + 3), fill=tuple(int(v * .82) for v in bg))
                src = Image.new('RGBA', im.size, '#1b1624') if sil else im
                W.paste(src, (x - p, y - im.height), im)
        return W
    G = grid((143, 158, 104))
    for r in range(5): G.crop((0, r * c, 4 * c, r * c + c)).resize((4 * c * Z, c * Z), 0).save(f'{D}/d_{r}.png')
    grid((200, 200, 190), True).resize((4 * c * 4, 5 * c * 4), 0).save(D + '/d_sil.png')
    R = os.path.join(HERE, '../../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art/Bg/Field/'); W = Image.new('RGB', (1080, 1500))
    for i, b in enumerate(('bg_meadow', 'bg_darkwood', 'bg_desert')):
        g = Image.open(R + b + '.png').convert('RGB').crop((0, 100, 360, 600))
        for r, h in enumerate(HEROES):
            for f in range(4):
                im, p = S[f'hero_{h[0]}_f{f+1}']; im = im.resize((im.width * 3, im.height * 3), 0)
                g.paste(im, (48 + f * 88 - p * 3, 98 + r * 98 - im.height), im)
        W.paste(g.resize((360, 500)), (i * 360, 0)); W.paste(g.crop((0, 0, 360, 500)), (i * 360, 500))
    W.crop((0, 0, 1080, 500)).resize((2160, 1000), 0).save(D + '/d_maps.png')
