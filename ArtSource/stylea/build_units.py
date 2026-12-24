"""Unit sheets of the style A cast: python build_units.py [--install]

Per unit: <id>.png, 18 frames (6 idle, 6 walk, 6 attack) plus 3 poses of Shield Bash (Rowan) or Power Shot (Fern) from skills.py at one texel per sprite pixel (2 x 2 pixels of the map, so ppu = 40 / 3; this number alone sets how large the units are in battle);
<id>_icon.png, the six idle frames at 3x without the shadow; <id>_face.png for heroes; units.json. The seven bosses have sheets of their own (bosses.py)."""
import json, os, sys
from PIL import Image, ImageDraw
from pal import compose
from rig import Unit, draw, RIG, BIG
from heroes2 import HEROES
from mon_a import CAMPS_A
from mon_b import CAMPS_B
from mon_v2 import V2
from misc import SUMMONS
import bosses, skills
from effects import V
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art')
OUT = ART if '--install' in sys.argv else os.path.join(HERE, 'out'); S = 200; ORG = (90, 120); PPU = 40 / 3
UNITS = [(f'hero_{h}_f{n + 1}', p) for h, _, _, f in HEROES for n, p in enumerate(f)] + [('mon_' + k, V2.get(k, p)) for c in CAMPS_A + CAMPS_B for k, _, _, p in c[3]] + [(k, p) for k, _, _, p in SUMMONS]
CLIPS = ('idle', 'walk', 'attack')
def union(bs): return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)
def face(parts):
    im, x0 = compose(parts); b = max(parts, key=lambda p: sum(c not in '. \n' for c in p[0])); w = max(len(r) for r in b[0].split('\n')); px = min(max(x0 + b[1] + w / 2, 0), im.width)
    y = im.height - 24 if im.height <= 26 else (im.height - 24) // 3; x = (im.width - 24) // 2 if im.width <= 24 else round(min(max(px - 12, 0), im.width - 24))
    c = Image.new('RGBA', (24, 24)); c.paste(im, (-x, -y)); return c.resize((48, 48), 0)
def build(uid, parts, out):
    u = Unit(uid, parts); fr = [draw(u.frame(c, i), (S, S), ORG) for c in CLIPS for i in range(6)]
    extra = {}
    if uid in skills.CLIPS:
        name, fn = skills.CLIPS[uid]; extra[name] = dict(start=len(fr), count=3, fps=0); fr += fn(uid, V, S, ORG)
    cx, gy = ORG[0] + round(u.cx), ORG[1] + u.ground                       # the feet: middle column, first row under the sprite
    r = max(5, min(15, round((u.bx[2] - u.bx[0]) * (.5 if not u.fly else .42)))); sheets = []
    for f in fr:
        w = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(w); d.ellipse((cx - r, gy - 2, cx + r, gy + 1), fill=(24, 16, 34, 90)); w.alpha_composite(f); sheets.append(w)
    x0, y0, x1, y1 = union([f.getbbox() for f in sheets]); x0 -= 1; y0 -= 1; x1 += 1; y1 += 1; fw, fh = x1 - x0, y1 - y0
    sh = Image.new('RGBA', (fw * 9, fh * ((len(sheets)+8)//9))); [sh.paste(f.crop((x0, y0, x1, y1)), (k % 9 * fw, k // 9 * fh)) for k, f in enumerate(sheets)]; sh.save(f'{out}/{uid}.png')
    b = union([f.getbbox() for f in fr[:6]]); side = max(b[2] - b[0], b[3] - b[1]) + 2; ix, iy = (b[0] + b[2] - side) // 2, b[3] + 1 - side
    ic = Image.new('RGBA', (side * 6, side)); [ic.paste(f.crop((ix, iy, ix + side, iy + side)), (k * side, 0)) for k, f in enumerate(fr[:6])]; ic.resize((side * 18, side * 3), 0).save(f'{out}/{uid}_icon.png')
    if uid.startswith('hero_'): face(parts).save(f'{out}/{uid}_face.png')
    foot = [3 * (cx - ix) + 1.5, 3 * (ORG[1] + u.bx[3] + 2 - iy)]          # under the soles, outline included: a lamp, a cape or a staff may hang lower than that
    ib = [3 * v for v in (b[0] - ix, b[1] - iy, b[2] - ix, b[3] - iy)]; an = lambda s, fps: dict(start=s, count=6, fps=fps)
    return dict(id=uid, big=uid in BIG, fw=fw, fh=fh, cols=9, ppu=PPU, scale=1.0, pivotX=(cx + .5 - x0) / fw, pivotY=(y1 - gy) / fh, topPx=gy - b[1], halfWidthPx=max(4, min(cx - b[0], b[2] - cx)),
                icon=side * 3, iconBox=ib, iconFoot=foot, idle=an(0, 7), walk=an(6, 11), attack=an(12, 0), **extra)
def main():
    os.makedirs(OUT + '/Units', exist_ok=True); assert {u for u, _ in UNITS} == set(RIG); items = [bosses.build(u, OUT + '/Units') if u in bosses.MODS else build(u, p, OUT + '/Units') for u, p in UNITS]
    json.dump(dict(items=items), open(OUT + '/units.json', 'w', newline='\n'), indent=1); print(len(items), 'units, largest frame', max(i['fw'] for i in items), 'x', max(i['fh'] for i in items))
if __name__ == '__main__': main()
