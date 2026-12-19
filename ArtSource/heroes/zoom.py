"""zoom.py hero frames... -> previews/_zoom.png (x14) for close inspection"""
import sys, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import herolib as hl, heroes
names = [a for a in sys.argv[1:] if not a.isdigit()]
fr = [int(a) for a in sys.argv[1:] if a.isdigit()] or [0, 3, 6, 7]
S = 14
im = Image.new('RGBA', (32 * S * len(fr), 32 * S * len(names)), (0x5a, 0x8a, 0x4a, 255))
for j, n in enumerate(names):
    for i, f in enumerate(fr):
        t = heroes.HEROES[n](f).image().resize((32 * S, 32 * S), Image.NEAREST)
        im.alpha_composite(t, (i * 32 * S, j * 32 * S))
im.convert('RGB').save(os.path.join(HERE, '..', 'previews', '_zoom.png'))
