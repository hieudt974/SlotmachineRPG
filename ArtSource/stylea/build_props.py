"""Projectiles (2x, flying right) and slot symbols (18 x 18 at 3x) of the style A set: python build_props.py [--install]"""
import os, sys
from PIL import Image
from pal import compose
from misc import SHOTS, SYMBOLS
from effects import V
import skills
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art') if '--install' in sys.argv else os.path.join(HERE, 'out')
def main():
    [os.makedirs(f'{OUT}/{d}', exist_ok=True) for d in ('Props', 'Slot')]; n = 0
    for _, l in SHOTS:
        for k, _, p in l: im = compose(p)[0]; im.resize((im.width * 2, im.height * 2), 0).save(f'{OUT}/Props/{k}.png'); n += 1
    for k, L in skills.PROPS.items(): im = skills.lance(V, L); im.resize((im.width * 2, im.height * 2), 0).save(f'{OUT}/Props/{k}.png'); n += 1      # Power Shot, the trail grows in flight
    for k, p in SYMBOLS:
        im = compose(p)[0]; assert im.width <= 16 and im.height <= 16, (k, im.size)
        c = Image.new('RGBA', (18, 18)); c.paste(im, ((18 - im.width) // 2, (18 - im.height + 1) // 2)); c.resize((54, 54), 0).save(f'{OUT}/Slot/{k}.png')
    print(n, 'projectiles,', len(SYMBOLS), 'slot symbols')
if __name__ == '__main__': main()
