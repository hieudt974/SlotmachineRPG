"""Exports the art of the hero and summon screens to the game: Assets/Resources/Art/Meta + meta_art.json.
Frames are trimmed and packed per sheet; the manifest keeps each frame's offset inside its original cell (y from the top).
Usage: python export_unity.py [output Art folder]   (run build_atlas.py first when the concept art changed)"""
import os, sys, json, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
ART = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art')
OUT = os.path.join(ART, 'Meta'); os.makedirs(OUT, exist_ok=True)
A = json.load(open(HERE + '/atlas.json')); AT = Image.open(HERE + '/atlas.png').convert('RGBA')
def cell(n):
    """(trimmed image, offset x, offset y, cell width, cell height) of an atlas sprite"""
    x, y, w, h, ox, oy, cw, ch = A['f'][n]; return AT.crop((x, y, x + w, y + h)), ox, oy, cw, ch
def clear_hidden(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] == 0: px[x, y] = (0, 0, 0, 0)
    return im
sheets = []
def pack(file, entries, maxw=2048):
    """entries: (name, [cells], fps, loop, pivot x, pivot y). All of them share one texture."""
    uniq = {}
    for _, cells, *_r in entries:
        for c in cells: uniq.setdefault((c[0].size, c[0].tobytes()), c[0])
    area = sum((i.width + 2) * (i.height + 2) for i in uniq.values()); wmax = max(i.width for i in uniq.values()) + 2
    W = min(maxw, max(wmax, int(area ** .5 * 1.08))); W += -W % 4; x = y = sh = 0; pos = {}; H = 0
    for k, im in sorted(uniq.items(), key=lambda t: (-t[1].height, -t[1].width)):
        if x + im.width + 2 > W: x, y, sh = 0, y + sh, 0
        pos[k] = (x + 1, y + 1); x += im.width + 2; sh = max(sh, im.height + 2); H = max(H, y + sh)
    H += -H % 4; tex = Image.new('RGBA', (W, H))
    for k, im in uniq.items(): tex.paste(im, pos[k])
    tex = clear_hidden(tex)
    tex.save(f'{OUT}/{file}.png', optimize=True)
    for name, cells, fps, loop, px, py in entries:
        fr = []
        for im, ox, oy, cw, ch in cells:
            p = pos[(im.size, im.tobytes())]; fr.append(dict(x=p[0], y=p[1], w=im.width, h=im.height, ox=ox, oy=oy))
        sheets.append(dict(name=name, file=file, fw=cells[0][3], fh=cells[0][4], fps=fps, loop=loop, px=px, py=py, frames=fr))
    print(f'{file:22s} {W}x{H}  {os.path.getsize(f"{OUT}/{file}.png")//1024} KB')
heroes = [h['id'] for h in A['heroes']]
for h in heroes:
    p = A['pose'][f'idle128_{h}']; pack('idle_' + h, [('idle/' + h, [cell(f'idle128_{h}/{i}') for i in range(p['n'])], 7, True, p['px'], p['py'])])
    sheets[-1]['tipX'], sheets[-1]['tipY'] = p['tip'][0]
    pack('hi_' + h, [(f'hi/{h}_{f}', [cell(f'hi/{h}_{f}')], 0, False, 0, 0) for f in range(1, 5)])
pack('busts', [('bust/' + h, [cell('bust/' + h)], 0, False, 0, 0) for h in heroes])
small = 'gold diamond energy soul key_summon token_upgrade token_break medal_tanker medal_attacker medal_support role_tanker role_attacker role_support star_silver star_gold star_plat swords arrow_up close helmet'.split()
pack('small', [('s/' + n, [cell('s/' + n)], 0, False, 0, 0) for n in small])
pack('gacha_machine', [('machine', [cell('machine')], 0, False, 0, 0)])
for k in ('summon_circle_blue', 'summon_circle_purple', 'summon_circle_gold', 'jackpot_pillar', 'jackpot_firework'):
    m = A['fx'][k]; pack(k, [(k, [cell(f'fx/{k}/{i}') for i in range(m['n'])], m['fps'], m['loop'], m['px'], m['py'])])
json.dump({'sheets': sheets}, open(ART + '/meta_art.json', 'w', newline='\n'), separators=(',', ':'))
# every packed frame must give the atlas picture back, pixel for pixel
bad = 0
for s in sheets:
    t = Image.open(f"{OUT}/{s['file']}.png").convert('RGBA')
    n = s['name']; n = {'idle': 'idle128_' + n[5:]}.get(n.split('/')[0], ('fx/' + n) if n in A['fx'] else n)
    for i, f in enumerate(s['frames']):
        ref = cell(f'{n}/{i}' if f'{n}/{i}' in A['f'] else n)[0]; a = clear_hidden(ref.copy())
        if a.tobytes() != t.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h'])).tobytes(): bad += 1
print(len(sheets), 'sheets,', sum(len(s['frames']) for s in sheets), 'frames, mismatches:', bad)
