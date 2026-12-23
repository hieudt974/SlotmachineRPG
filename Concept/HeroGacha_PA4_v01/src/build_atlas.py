"""Packs the concept's sprites into atlas.png + atlas.json, and hero data out of Db.cs."""
import os, re, json, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
RES = os.path.join(ROOT, 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/')
items, meta = [], {'fx': {}, 'icon': {}}
def add(name, im):
    im = im.convert('RGBA'); box = im.getchannel('A').getbbox() or (0, 0, 1, 1)
    items.append((name, im.crop(box), box, im.size))
def half(im):
    """Half-size icon that keeps the source's own colours and hard edges."""
    im = im.convert('RGBA'); w, h = (im.width + 1)//2, (im.height + 1)//2
    small = im.resize((w, h), Image.BOX); src = [c for n, c in im.getcolors(9999) if c[3] > 200]; out = Image.new('RGBA', (w, h))
    for y in range(h):
        for x in range(w):
            r, g, b, a = small.getpixel((x, y))
            if a >= 120: out.putpixel((x, y), min(src, key=lambda c: (c[0]-r)**2 + (c[1]-g)**2 + (c[2]-b)**2))
    return out
for f in glob.glob(RES + 'UI/*.png'): add('ui/' + os.path.basename(f)[:-4], Image.open(f))
for f in glob.glob(RES + 'Icons/*.png'):
    n = os.path.basename(f)[:-4]; im = Image.open(f); add('i/' + n, im); add('s/' + n, half(im))
for f in glob.glob(RES + 'Skills/*.png'): add('sk/' + os.path.basename(f)[:-4], Image.open(f))
for f in glob.glob(RES + 'Units/hero_*_face.png'): add('face/' + os.path.basename(f)[5:-9], Image.open(f))
for f in glob.glob(RES + 'Units/hero_*_icon.png'):
    n = os.path.basename(f)[5:-9]; im = Image.open(f); s = im.height; meta['icon'][n] = s
    for k in range(6): add(f'u/{n}/{k}', im.crop((k*s, 0, k*s + s, s)))
def fill_holes(im, ref, face=False):
    """The source sheets sit on black, so black faces and visors were keyed out. Put them back wherever the game sprite is solid."""
    from PIL import ImageDraw
    im = im.convert('RGBA'); a = Image.new('L', (im.width + 2, im.height + 2)); a.paste(im.getchannel('A').point(lambda v: 255 if v else 0), (1, 1)); ImageDraw.floodfill(a, (0, 0), 128)
    B, C = im.getchannel('A').getbbox(), ref.convert('RGBA').getchannel('A').getbbox(); ra = ref.convert('RGBA').getchannel('A')
    seen = set()
    for y in range(im.height):
        for x in range(im.width):
            if a.getpixel((x + 1, y + 1)) or (x, y) in seen: continue
            st, reg = [(x, y)], []; seen.add((x, y))
            while st:
                p = st.pop(); reg.append(p)
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (p[0] + d[0], p[1] + d[1])
                    if q not in seen and a.getpixel((q[0] + 1, q[1] + 1)) == 0: seen.add(q); st.append(q)
            solid = sum(ra.getpixel((min(C[2]-1, int(C[0] + (u - B[0] + .5)/(B[2]-B[0])*(C[2]-C[0]))), min(C[3]-1, int(C[1] + (v - B[1] + .5)/(B[3]-B[1])*(C[3]-C[1]))))) > 0 for u, v in reg)
            head = face and all(v < im.height*.62 for u, v in reg) and sum(u for u, v in reg)/len(reg) < im.width*.6
            if solid*2 >= len(reg) or head:
                for p in reg: im.putpixel(p, (18, 12, 28, 255))
    return im
for f in glob.glob(HERE + '/hero_hi/*.png'):
    n = os.path.basename(f)[:-4]; h, k = n.split('_'); ic = Image.open(RES + f'Units/hero_{h}_f{k}_icon.png'); add('hi/' + n, fill_holes(Image.open(f), ic.crop((0, 0, ic.height, ic.height)), n == 'blade_4'))
add('machine', Image.open(ROOT + '/pixel-art/gacha-machine/gacha_machine_1x.png'))
add('bg_home', Image.open(RES + 'Bg/bg_home.png')); add('shadow', Image.open(RES + 'Props/shadow.png'))
# ---- roster options: posed heroes and wide busts from poses.mjs, the hedge row cut out of the camp background
pj = json.load(open(HERE + '/roster_art/poses.json')); meta['pose'] = pj
for k, v in pj.items():
    im = Image.open(HERE + f'/roster_art/{k}.png')
    for i in range(v['n']): add(f'{k}/{i}', im.crop((i*v['w'], 0, i*v['w'] + v['w'], v['h'])))
for f in glob.glob(HERE + '/roster_art/bust_*.png'): add('bust/' + os.path.basename(f)[5:-4], Image.open(f))
hg = Image.open(RES + 'Bg/bg_home.png').convert('RGBA').crop((14, 352, 164, 396)); st = [(x, 0) for x in range(hg.width)]; seen_ = set(st)
while st:
    x, y = st.pop(); c = hg.getpixel((x, y))
    if sum(c[:3]) < 110: continue
    hg.putpixel((x, y), (0, 0, 0, 0))
    for q_ in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
        if 0 <= q_[0] < hg.width and 0 <= q_[1] < 30 and q_ not in seen_: seen_.add(q_); st.append(q_)
add('hedge', hg)
vfx = {v['key']: v for v in list(json.load(open(RES + 'vfx.json')).values())[0]}
for k in 'level_up merge_burst confetti coin_burst smoke_poof star_fall buff_up hit_spark'.split():
    v = vfx[k]; im = Image.open(RES + f'Vfx/{k}.png'); meta['fx'][k] = dict(n=v['frames'], fps=v['fps'], loop=v['loop'], px=round(v['pivotX']*v['fw']), py=round((1 - v['pivotY'])*v['fh']))
    for i in range(v['frames']):
        x, y = i % v['cols']*v['fw'], i // v['cols']*v['fh']; add(f'fx/{k}/{i}', im.crop((x, y, x + v['fw'], y + v['fh'])))
for f in glob.glob(HERE + '/fx/*.json'):
    k = os.path.basename(f)[:-5]; j = json.load(open(f)); p = j['meta']['pixelfx']; im = Image.open(f[:-5] + '.png'); fr = j['frames']; fr = list(fr.values()) if isinstance(fr, dict) else fr
    pv = p['pivot']; pv = pv if isinstance(pv, dict) else {'x': pv[0], 'y': pv[1]}
    w0, h0 = fr[0]['frame']['w'], fr[0]['frame']['h']
    meta['fx'][k] = dict(n=len(fr), fps=p['fps'], loop=p['loop'], px=pv['x'] if pv['x'] > 1 else pv['x']*w0, py=pv['y'] if pv['y'] > 1 else pv['y']*h0)
    for i, a in enumerate(fr): b = a['frame']; add(f'fx/{k}/{i}', im.crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'])))
# shelf packing, tallest first, identical images stored once
items.sort(key=lambda t: (-t[1].height, -t[1].width)); W = 4096; x = y = sh = 0; pos, seen, H = {}, {}, 0
for n, im, box, size in items:
    key = (im.size, im.tobytes())
    if key not in seen:
        if x + im.width > W: x, y, sh = 0, y + sh + 1, 0
        seen[key] = (x, y); x += im.width + 1; sh = max(sh, im.height); H = max(H, y + im.height)
    pos[n] = [*seen[key], im.width, im.height, box[0], box[1], *size]
at = Image.new('RGBA', (W, H))
for n, im, box, size in items: at.paste(im, tuple(pos[n][:2]))
at.save(HERE + '/atlas.png', optimize=True); meta['f'] = pos
# ---- hero data straight from the game's Db.cs
src = open(ROOT + '/SlotBattlerUnity/SlotBattler/Assets/Scripts/Core/Db.cs', encoding='utf8').read(); heroes = []
q = r'"((?:[^"\\]|\\.)*)"'
for m in re.finditer(r'\n            H\("H_(\w+)", ' + q + ', ' + q + r', "hero_(\w+)", Role\.(\w+), (true|false), ([\d.]+)f?, ([\d.]+)f?, ([\d.]+)f?,(.*?)\n\s+\.Trait\(' + q + ', ' + q + r'\)(?:\.After\((\d)\))?', src, re.S):
    body = m[10]; forms = re.findall(q, re.search(r'new\[\] \{(.*?)\}', body)[1])
    sk = [dict(kind=k, id=i, name=n, desc=d) for k, i, n, d in re.findall(r'\b(Act|Pas|Atk)\(' + q + ', ' + q + r'(?:, [\d.]+f)?, ' + q + r'\)', body)]
    heroes.append(dict(id=m[4], name=m[2], title=m[3], role=m[5], melee=m[6] == 'true', atk=float(m[7]), hp=float(m[8]), amr=float(m[9]), forms=forms, sk=sk, trait=m[11], tdesc=m[12], unlock=int(m[13] or 0)))
assert len(heroes) == 10 and all(len(h['sk']) == 6 and len(h['forms']) == 4 for h in heroes), [(h['id'], len(h['sk'])) for h in heroes]
meta['heroes'] = heroes
json.dump(meta, open(HERE + '/atlas.json', 'w'), separators=(',', ':'))
print(at.size, os.path.getsize(HERE + '/atlas.png')//1024, 'KB', len(items), 'sprites', {k: v for k, v in meta['fx'].items() if 'circle' in k or 'jack' in k})
