"""Palette and canvas check of every boss frame"""
import battle
from kit import C
rgb = lambda v: tuple(int(v.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(v, str) else tuple(v[:3])
ok = {rgb(v) for v in C.values() if v}; bad = 0
for b in battle.B:
    ims = [(f'walk{i}', im) for i, im in enumerate(battle.W0[b[0]])] + [(f'atk{i}.{j}', im) for i, q in enumerate(battle.FR[b[0]]) for j, im in enumerate(q)]
    for n, im in ims:
        off = {p[:3] for _, p in im.getcolors(1 << 20) if p[3] == 255} - ok; bb = im.getbbox(); cut = bb and (bb[0] <= 0 or bb[1] <= 0 or bb[2] >= im.width or bb[3] >= im.height)
        if off or cut: bad += 1; print(b[2], n, 'off palette', off, 'cut' if cut else '', bb)
    print(b[2], len(ims), 'layers checked')
print('problems:', bad)
