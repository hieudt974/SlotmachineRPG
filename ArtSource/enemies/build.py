"""Build every enemy strip + contact sheet.  Code-drawn pixel art, no image model.

  python build.py            -> writes all strips into the Unity Resources folder + contact sheet
  python build.py <id> ...   -> only renders the named ids into a scratch preview (--peek PATH)
"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxl  # noqa: E402
from pxl import strip  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'SlotBattlerUnity', 'SlotBattler', 'Assets', 'Resources', 'Art', 'Units')
PREVIEW = os.path.join(ROOT, 'ArtSource', 'previews', 'enemies.png')
BG = (0x5a, 0x8a, 0x4a, 255)


def roster():
    r = {}
    import goblins
    r.update(goblins.ROSTER)
    try:
        import orcs
        r.update(orcs.ROSTER)
    except ImportError:
        pass
    return r


def sheet(strips, scale, path):
    w = max(s.size[0] for s in strips) * scale
    h = sum(s.size[1] for s in strips) * scale + 4 * (len(strips) + 1)
    im = Image.new('RGBA', (w + 8, h), BG)
    y = 4
    for s in strips:
        big = s.resize((s.size[0] * scale, s.size[1] * scale), Image.NEAREST)
        im.alpha_composite(big, (4, y))
        y += big.size[1] + 4
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.convert('RGB').save(path)


def main():
    args = sys.argv[1:]
    peek = None
    if '--peek' in args:
        i = args.index('--peek')
        peek = args[i + 1]
        del args[i:i + 2]
    scale = 6
    if '--scale' in args:
        i = args.index('--scale')
        scale = int(args[i + 1])
        del args[i:i + 2]
    r = roster()
    ids = args or list(r)
    strips = []
    for k in ids:
        del pxl.CLIPS[:]
        frames = r[k]()
        assert len(frames) == 9, k
        if any(pxl.CLIPS):
            print('WARNING clipped pixels in', k, 'per frame:', pxl.CLIPS)
        strips.append(strip(frames))
    if peek:
        sheet(strips, scale, peek)
        return
    os.makedirs(OUT, exist_ok=True)
    for k, s in zip(ids, strips):
        s.save(os.path.join(OUT, k + '.png'))
    if not args:
        sheet(strips, 6, PREVIEW)
    print('wrote', len(strips), 'strips')


if __name__ == '__main__':
    main()
