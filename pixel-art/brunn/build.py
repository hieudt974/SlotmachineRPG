"""Brunn the Axe, Raider. Run: python pixel-art/brunn/build.py
Writes the 1x sheets with pivots, the previews and the checks into this folder."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
from brunn import draw, Pose, W, H, OX, OY
from moves import MOVES

OUT = Path(__file__).resolve().parent
BG, FLOOR = '#6f7f86', '#5d6b74'


def big(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def check(name, im):
    px = im.load()
    assert {a for _, a in im.getchannel('A').getcolors()} <= {0, 255}, f'{name}: soft alpha'
    x0, y0, x1, y1 = im.getbbox()
    assert x0 >= 2 and y0 >= 2 and x1 <= W - 2 and y1 <= H - 2, f'{name}: touches the canvas edge'
    lone = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = px[x, y]
            if c[3] and all(px[x + i, y + j] != c for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j):
                lone += 1
    return lone


def main():
    (OUT / 'sprites').mkdir(exist_ok=True)
    meta = {'id': 'hero_axe_f2', 'animations': {}}
    clips, colors = {}, set()
    for name, fn in MOVES.items():
        keys = fn()
        fr = [draw(q) for q, _ in keys]
        ms = [t for _, t in keys]
        lone = [check(f'{name} {i}', f) for i, f in enumerate(fr)]
        for f in fr:
            colors |= {c for _, c in f.getcolors(999) if c[3]}
        b = [f.getbbox() for f in fr]
        x0, y0 = min(v[0] for v in b) - 2, min(v[1] for v in b) - 2
        x1, y1 = max(v[2] for v in b) + 2, max(v[3] for v in b) + 2
        w, h = x1 - x0, y1 - y0
        sheet = Image.new('RGBA', (w * len(fr), h))
        for i, f in enumerate(fr):
            sheet.paste(f.crop((x0, y0, x1, y1)), (i * w, 0))
        sheet.save(OUT / 'sprites' / f'brunn_{name}.png')
        meta['animations'][name] = {'file': f'brunn_{name}.png', 'fw': w, 'fh': h, 'count': len(fr), 'ms': ms,
                                    'loop': name in ('idle', 'walk'),
                                    'pivotX': round((OX - x0) / w, 4), 'pivotY': round((y1 - OY) / h, 4)}
        clips[name] = fr, ms
        print(f'{name}: {len(fr)} frames, {w}x{h}, {sum(ms)} ms, stray pixels {lone}')
    meta['animations']['attack']['hitFrame'] = 5
    (OUT / 'sprites' / 'brunn.json').write_text(json.dumps(meta, indent=1))
    print(len(colors), 'colours in total')

    hero = draw(Pose())
    x0, y0, x1, y1 = hero.getbbox()
    hero.crop((x0 - 2, y0 - 2, x1 + 2, y1 + 2)).save(OUT / 'sprites' / 'brunn_pose.png')

    # Moving previews on a flat stage, one per clip plus one reel
    def stage(f):
        im = Image.new('RGBA', (W, H + 8), BG)
        d = ImageDraw.Draw(im)
        d.rectangle((0, OY - 6, W, H + 8), fill=FLOOR)
        im.alpha_composite(f)
        return big(im, 3).convert('RGB').quantize(64, dither=0)

    def gif(path, seq):
        fr = [stage(f) for f, _ in seq]
        fr[0].save(path, save_all=True, append_images=fr[1:], duration=[t for _, t in seq], loop=0, optimize=False)
    for n, (fr, ms) in clips.items():
        rest = [] if n in ('idle', 'walk') else [(clips['idle'][0][0], 500)]
        gif(OUT / f'brunn_{n}.gif', list(zip(fr, ms)) + rest)
    seq = lambda n: list(zip(*clips[n]))
    gif(OUT / 'brunn_reel.gif', seq('idle') * 2 + seq('walk') * 2 + seq('idle')[:2] + seq('attack') + seq('idle') + seq('hurt') + seq('idle'))

    # Still board: the pose, its silhouette, a true-size check and the attack keys
    sw = Image.new('RGB', (1900, 1060), BG)
    d = ImageDraw.Draw(sw)
    d.rectangle((0, 640, 1900, 1060), fill=FLOOR)
    c = hero.crop(hero.getbbox())
    b5 = big(c, 5)
    sw.paste(b5, (30, 612 - b5.height + 16), b5)
    sil = Image.new('RGBA', c.size, '#191528')
    s2 = big(c, 2)
    sw.paste(big(sil, 2), (960, 60), s2)
    sw.paste(s2, (960, 340), s2)
    sw.paste(c, (1310, 340 + s2.height - c.height), c)
    rowan = OUT.parent / 'rowan/sprites/hero_knight_f2.png'
    if rowan.exists():
        r = Image.open(rowan).convert('RGBA')
        r = r.crop(r.getbbox())
        sw.paste(big(r, 2), (1510, 340 + s2.height - r.height * 2), big(r, 2))
    fr = clips['attack'][0]
    x = 24
    for k in (2, 3, 4, 5, 6):
        b = fr[k].getbbox()
        f = big(fr[k].crop((b[0], b[1], b[2], OY + 5)), 2)
        sw.paste(f, (x, 1040 - f.height), f)
        x += f.width + 18
    sw.save(OUT / 'brunn_board.png')


if __name__ == '__main__':
    main()
