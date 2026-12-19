"""Build all hero strips + contact sheet.

    python build_heroes.py            -> writes Unity PNGs + previews/heroes.png
    python build_heroes.py --review hero_a hero_b  -> only a x8 review sheet in previews/_review.png
"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import herolib as hl      # noqa: E402
import heroes             # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'SlotBattlerUnity', 'SlotBattler', 'Assets', 'Resources', 'Art', 'Units')
PREV = os.path.join(ROOT, 'ArtSource', 'previews')
BG = (0x5a, 0x8a, 0x4a, 255)


def sheet(strips, scale, path, grid=True):
    w = hl.CELL * hl.FRAMES * scale
    h = hl.CELL * scale * len(strips)
    im = Image.new('RGBA', (w, h), BG)
    for i, s in enumerate(strips):
        big = s.resize((s.width * scale, s.height * scale), Image.NEAREST)
        im.alpha_composite(big, (0, i * hl.CELL * scale))
    if grid:
        px = im.load()
        for i in range(1, hl.FRAMES):
            x = i * hl.CELL * scale
            for y in range(0, h, 2):
                px[x, y] = (0x4a, 0x76, 0x3c, 255)
    im.convert('RGB').save(path)


def verify(name, im):
    assert im.mode == 'RGBA' and im.size == (288, 32), (name, im.mode, im.size)
    px = im.load()
    pal = set(hl.RGB.values())
    for f in range(hl.FRAMES):
        rows = [y for y in range(32) for x in range(32) if px[f * 32 + x, y][3]]
        cols = [x for y in range(32) for x in range(32) if px[f * 32 + x, y][3]]
        assert rows, (name, f, 'empty')
        lo = max(rows)
        assert lo == 30, (name, f, 'baseline', lo)
        assert min(cols) >= 0 and max(cols) <= 31
        for y in range(32):
            for x in range(32):
                p = px[f * 32 + x, y]
                assert p[3] in (0, 255), (name, f, 'alpha')
                if p[3]:
                    assert p[:3] in pal, (name, f, 'off palette', p)
    return True


def render(n, f):
    try:
        return heroes.HEROES[n](f)
    except Exception as e:
        raise RuntimeError('%s frame %d: %s' % (n, f, e))


def main():
    args = sys.argv[1:]
    review = None
    if args and args[0] == '--review':
        review = args[1:] or list(heroes.HEROES)
    names = review or list(heroes.HEROES)
    strips = []
    for n in names:
        frames = [render(n, f) for f in range(hl.FRAMES)]
        im = hl.strip(frames)
        verify(n, im)
        strips.append(im)
        if not review:
            os.makedirs(OUT, exist_ok=True)
            im.save(os.path.join(OUT, n + '.png'))
    os.makedirs(PREV, exist_ok=True)
    if review:
        scale = 6
        for i in range(0, len(strips), 3):
            sheet(strips[i:i + 3], scale, os.path.join(PREV, '_review%d.png' % (i // 3)))
    else:
        sheet(strips, 6, os.path.join(PREV, 'heroes.png'))
    print('ok', len(strips), 'heroes', 'review' if review else 'written')


if __name__ == '__main__':
    main()
