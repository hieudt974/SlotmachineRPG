"""Check the output contract of every enemy strip (size, RGBA, baseline, palette, clipping)."""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
from pxl import RGB  # noqa: E402

PALETTE = set(v[:3] for v in RGB.values())
ok = True
ids = list(build.roster())
for k in ids:
    p = os.path.join(build.OUT, k + '.png')
    im = Image.open(p)
    cell = 32 if (k.startswith('mon_melee') or k.startswith('mon_ranger') or k.startswith('mon_wolf')
                  or k == 'mon_thief_dagger') else 48
    errs = []
    if im.mode != 'RGBA' or im.size != (cell * 9, cell):
        errs.append('bad size/mode %s %s' % (im.mode, im.size))
    px = im.load()
    centres = []
    for f in range(9):
        rows = [y for y in range(cell) for x in range(cell) if px[f * cell + x, y][3]]
        xs = [x for y in range(cell) for x in range(cell) if px[f * cell + x, y][3]]
        if max(rows) != cell - 2:
            errs.append('frame %d lowest row %d (want %d)' % (f, max(rows), cell - 2))
        if f < 6:
            centres.append((min(xs) + max(xs)) / 2.0)
        for y in range(cell):
            for x in range(cell):
                r, g, b, a = px[f * cell + x, y]
                if a not in (0, 255) or (a and (r, g, b) not in PALETTE):
                    errs.append('frame %d off-palette/alpha pixel' % f)
                    break
            else:
                continue
            break
    print('%-22s %s cell=%d idle/walk bbox centre x=%.1f..%.1f  %s' % (
        k, im.size, cell, min(centres), max(centres), 'OK' if not errs else 'FAIL ' + '; '.join(errs)))
    ok = ok and not errs
print('files:', len(ids), 'ALL OK' if ok else 'FAILURES')
sys.exit(0 if ok else 1)
