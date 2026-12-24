"""Animated overview of the installed unit sheets: python preview_gif.py OUT.gif PREFIX... (idle, walk, attack in turn, each unit on a cell)"""
import json, sys
from PIL import Image
A = '../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art/'; Z = 3
U = [u for u in json.load(open(A + 'units.json'))['items'] if u['id'].startswith(tuple(sys.argv[2:]))]
C = 10 if len(U) > 30 else 8; cw = max(int(max(u['pivotX'], 1 - u['pivotX']) * u['fw'] * 2) for u in U); cw = min(cw, 74); ch = max(u['fh'] for u in U) + 1; R = -(-len(U) // C); S = {u['id']: Image.open(f"{A}Units/{u['id']}.png") for u in U}
F, D = [], []
for clip, n, ms in (('idle', 2, 140), ('walk', 2, 90), ('attack', 2, 0)):
    for r in range(n):
        for i in range(6):
            im = Image.new('RGBA', (C * cw, R * ch), '#77866a')
            for k, u in enumerate(U):
                f = u[clip]['start'] + i; w, h = u['fw'], u['fh']; c = S[u['id']].crop((f % 9 * w, f // 9 * h, f % 9 * w + w, f // 9 * h + h))
                x = k % C * cw + cw // 2 - round(u['pivotX'] * w); y = (k // C + 1) * ch - 1 - h + round((u['pivotY']) * h) - 4; im.alpha_composite(c, (max(0, x), max(0, y)))
            F.append(im.resize((im.width * Z, im.height * Z), 0).convert('RGB').quantize(128, dither=0)); D.append(ms or (160, 110, 60, 90, 90, 110)[i])
F[0].save(sys.argv[1], save_all=True, append_images=F[1:], duration=D, loop=0); print(F[0].size, len(F))
