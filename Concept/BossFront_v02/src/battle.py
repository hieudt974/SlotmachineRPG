"""All seven front-view bosses on the game's own maps, wall, HUD and cast: python battle.py -> review images and animations in the parent folder"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
import boar, gnash, tyrant, cinderjaw, moonfang, raven, gorrum
from kit import draw, ORG, S
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/../'; ROOT = HERE + '/../../../'; ART = ROOT + 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/'; SHOT = ROOT + 'Tools/dev/shots_stylea_run/'
UN = {u['id']: u for u in json.load(open(ART + 'units.json'))['items']}; SH = {}
op = lambda p: Image.open(p).convert('RGBA'); up = lambda im, z: im.resize((im.width * z, im.height * z), 0)
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s); INK, DIM, BG, CELL = '#f6ead0', '#c3c6ae', '#17131f', '#7fa05a'
T1 = [('hero_knight_f2', 100, 316), ('hero_axe_f2', 260, 316), ('hero_blade_f2', 180, 388), ('hero_bow_f2', 98, 446), ('hero_mage_f2', 262, 446)]; T2 = [('hero_axe_f2', 100, 316), ('hero_hook_f2', 260, 316), ('hero_tink_f2', 180, 388), ('hero_necro_f2', 98, 446), ('hero_heal_f2', 262, 446)]
T3 = [('hero_knight_f3', 98, 320), ('hero_axe_f3', 262, 320), ('hero_blade_f3', 180, 392), ('hero_bow_f3', 98, 452), ('hero_mage_f3', 262, 452)]; T4 = [('hero_knight_f3', 98, 320), ('hero_hook_f3', 262, 320), ('hero_tink_f3', 180, 392), ('hero_luck_f3', 98, 452), ('hero_heal_f3', 262, 452)]
T5 = [('hero_knight_f4', 96, 326), ('hero_axe_f4', 268, 326), ('hero_blade_f4', 180, 402), ('hero_bow_f4', 92, 470), ('hero_mage_f4', 268, 470)]
M = lambda a, b, c, d: [(a, 48, 236, 1), (b, 314, 236, 0), (c, 50, 150, 1), (d, 312, 150, 0)]
B = [(boar, 'mon_thorn_boar', 'Redthorn Boar', 'Húc theo làn', 'bg_meadow', '063_run1_w10_battle1', M('mon_thorn_goblin', 'mon_thorn_sentry', 'mon_thorn_archer', 'mon_thorn_briar'), T1),
     (gnash, 'mon_mire_gnash', 'Gnash the Maw', 'Quét neo vòng cung', 'bg_mire', '107_run2_w10_battle1', M('mon_mire_tadling', 'mon_mire_eel', 'mon_mire_dartfly', 'mon_mire_shellback'), T2),
     (tyrant, 'mon_sand_tyrant', 'Sun Tyrant', 'Dội cột nắng', 'bg_desert', '154_run3_w15_battle1', M('mon_sand_scarab', 'mon_sand_jackal', 'mon_sand_cactling', 'mon_sand_mummy'), T2),
     (cinderjaw, 'mon_rock_cinderjaw', 'Cinderjaw', 'Phun nón lửa', 'bg_redrock', '197_run4_w15_battle1', M('mon_rock_miner', 'mon_rock_blaster', 'mon_rock_bat', 'mon_rock_boulderback'), T3),
     (moonfang, 'mon_howl_moonfang', 'Moonfang', 'Hú trăng, cào chéo hai tay', 'bg_darkwood', '234_run5_w15_battle1', M('mon_howl_wolf', 'mon_howl_stump', 'mon_howl_wisp', 'mon_howl_owl'), T3),
     (raven, 'mon_band_raven', 'Raven Queen', 'Khép cánh, phóng 5 lông vũ', 'bg_hideout', '275_run6_w15_battle1', M('mon_band_cutthroat', 'mon_band_crossbow', 'mon_band_barrel', 'mon_band_looter'), T4),
     (gorrum, 'mon_fort_king', 'King Gorrum', 'Nện búa, ba hàng băng', 'bg_fortress', '301_run7_w8_battle1', M('mon_fort_guard', 'mon_fort_hammer', 'mon_fort_thrower', 'mon_fort_sapper'), T5)]
def D(m, parts, sh=None): dk = getattr(m, 'DK', None); return draw(parts, sh, dk) if dk else draw(parts, sh)
A = {b[0]: b[0].attack() for b in B}; low = lambda l: getattr(l, 'low', False)
W0 = {m: [D(m, m.walk(i), getattr(m, 'SHW', m.SH)) for i in range(4)] for m in A}
FR = {m: [(D(m, f['parts'], f['shadow']), D(m, [l for l in f['fx'] if low(l)]), D(m, [l for l in f['fx'] if not low(l)])) for f in a] for m, a in A.items()}
TOP = {m: ORG[1] - min(i.getbbox()[1] for i in w) for m, w in W0.items()}
def put(W, k, f, x, y, z, mir=False, hurt=False):
    if k not in SH: SH[k] = op(ART + f'Units/{k}.png')
    u = UN[k]; w, h = u['fw'], u['fh']; im = SH[k].crop((f % 9 * w, f // 9 * h, f % 9 * w + w, f // 9 * h + h)); px, fy = u['pivotX'] * w, h - round(u['pivotY'] * h)
    if mir: im = im.transpose(0); px = w - px
    if hurt: im = Image.composite(Image.blend(im, Image.new('RGBA', im.size, '#ffffff'), .7), im, im.getchannel('A').point(lambda v: 255 if v > 200 else 0))
    im = up(im, 3 * z); W.alpha_composite(im, (max(0, round(x * z - px * 3 * z)), max(0, round(y * z - fy * 3 * z))))
def ring(W, x, y, r, c, z):
    o = Image.new('RGBA', (int(2 * r * z) + 4, int(r * .64 * z) + 4)); ImageDraw.Draw(o).ellipse((1, 1, 2 * r * z, r * .64 * z), fill=c + (70,), outline=c + (255,), width=z); W.alpha_composite(o, (max(0, round((x - r) * z)), round((y - r * .32) * z)))
def bar(W, x, y, w, k, c, z): d = ImageDraw.Draw(W); x -= w / 2; d.rectangle((x * z, y * z, (x + w) * z, (y + 4) * z), fill='#0b0712'); d.rectangle(((x + 1) * z, (y + 1) * z, (x + 1 + (w - 2) * k) * z, (y + 3) * z), fill=c)
def boss(W, im, y, z): im = up(im, 3 * z); ox, oy = round((180 - ORG[0] * 3 - 1.5) * z), round((y - ORG[1] * 3) * z); W.alpha_composite(im, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
ST = {}
def stage(b, z):
    if (b[4], z) in ST: return ST[b[4], z]
    W = Image.new('RGBA', (360 * z, 640 * z)); W.paste(up(Image.open(ART + f'Bg/Field/{b[4]}.png').convert('RGB'), z), (0, -123 * z)); w = up(op(ART + f'Bg/Field/wall_{b[4]}.png'), z); W.paste(w, (0, 519 * z), w); s = Image.open(SHOT + b[5] + '.png').convert('RGB')
    for a, e in ((0, 150), (1773, 1920)): q = s.crop((0, a, 1080, e)); W.paste(q.resize((360 * z, round((e - a) / 3 * z)), 1), (0, round(a / 3 * z)))
    ST[b[4], z] = W; return W
HOME = {boar: 206, gnash: 234, tyrant: 246, cinderjaw: 242, moonfang: 250, raven: 248, gorrum: 270}        # where each boss stops to strike: tall ones further down, clear of the HUD
PICK = {boar: (0, 4, 6, 8, 9, 10), gnash: (0, 1, 2, 3, 4, 5), tyrant: (0, 2, 3, 4, 5, 7), cinderjaw: (0, 2, 3, 5, 7, 8), moonfang: (0, 2, 4, 5, 6, 7), raven: (0, 1, 3, 5, 6, 7), gorrum: (0, 1, 2, 4, 5, 7)}
def scene(b, y, w=None, a=None, z=2, t=0, old=None, flash=True):
    """w: walk frame or a: attack frame, with the boss' feet at map row y"""
    m = b[0]; W = stage(b, z).copy(); f = A[m][a] if a is not None else None; y += (f['dy'] * 3 if f else 0); hit = bool(f and f['hit']); U = []
    for k, x, uy, mi in b[6]: U.append((uy, k, 6 + (t // 2 + x) % 6, x, bool(mi), (230, 80, 70)))
    for n, (k, x, uy) in enumerate(b[7]): U.append((uy + (24 if b[0] is not boar else 0), k, (t // 3 + x) % 6, x, False, (110, 205, 240)))
    U.append((y, None, 0, 180, False, (230, 80, 70))); U.sort(key=lambda q: q[0])
    for uy, k, fr, x, mi, c in U: ring(W, x, uy, (54 if old is None else 34) if k is None else 19, c, z)
    if f: boss(W, FR[m][a][1], y, z)
    for uy, k, fr, x, mi, c in U:
        if k is None:
            if old is not None: put(W, b[1], old, x, uy, z); bar(W, x, uy - UN[b[1]]['topPx'] * 3 - 10, 58, .8, '#cb2a35', z)
            else: bar(W, x, max(53, uy - TOP[m] * 3 - 7), 70, .8, '#cb2a35', z); boss(W, FR[m][a][0] if f else W0[m][w], uy, z)
        else: front = k[0] == 'h' and k in [q[0] for q in b[7][:3]]; put(W, k, fr, x, uy, z, mi, hit and front and flash); bar(W, x, uy - UN[k]['topPx'] * 3 - 9, 34, .62 if front else 1, '#63b34a' if k[0] == 'h' else '#cb2a35', z)
    if f: boss(W, FR[m][a][2], y, z)
    if hit and flash: s = (3, -2)[a % 2] * z; q = W.crop((0, 50 * z, W.width, 519 * z)); W.paste(q, (0, 50 * z + s))
    q = stage(b, z); W.paste(q.crop((0, 0, 360 * z, 50 * z)), (0, 0)); W.paste(q.crop((0, 590 * z, 360 * z, 640 * z)), (0, 590 * z)); return W.convert('RGB')
def timeline(b):
    """[(ms, keyword arguments of scene)]: walks in, attacks, walks on, attacks again"""
    L, y = [], HOME[b[0]] - 60
    for i in range(10): L.append((120, dict(y=y, w=i % 4))); y += 6
    y = HOME[b[0]]
    for i, f in enumerate(A[b[0]]): L.append((f['ms'], dict(y=y, a=i)))
    end = y + 3 * A[b[0]][-1]['dy']; L += [(130, dict(y=end, w=i % 4)) for i in (1, 2, 3)]; return L
def lineup():
    z = 7; cw, ch = 104 * z, 98 * z; W = Image.new('RGB', (4 * (cw + 14) + 14, 2 * (ch + 76) + 20), '#4d5344'); d = ImageDraw.Draw(W)
    for n, b in enumerate(B): x, y = 14 + n % 4 * (cw + 14), 14 + n // 4 * (ch + 76); d.rectangle((x, y, x + cw, y + ch), fill=CELL); q = up(W0[b[0]][0].crop((ORG[0] - 50, ORG[1] - 80, ORG[0] + 54, ORG[1] + 18)), z); W.paste(q, (x, y), q); d.text((x + 6, y + ch + 8), b[2], font=F(34), fill=INK)
    return W
def attacks():
    z = 4; w, h = 110, 146
    W = Image.new('RGB', (6 * (w * z + 12) + 12, 7 * (h * z + 66) + 12), '#4d5344'); d = ImageDraw.Draw(W)
    for r, b in enumerate(B):
        y = 12 + r * (h * z + 66); d.text((16, y), f'{b[2]}: {b[3]}', font=F(34), fill=INK)
        for c, i in enumerate(PICK[b[0]]):
            x = 12 + c * (w * z + 12); im = Image.new('RGBA', S); [im.alpha_composite(q) for q in (FR[b[0]][i][1], FR[b[0]][i][0], FR[b[0]][i][2])]; d.rectangle((x, y + 48, x + w * z, y + 48 + h * z), fill=CELL)
            q = up(im.crop((ORG[0] - 55, ORG[1] - 88, ORG[0] + 55, ORG[1] + 58)), z); W.paste(q, (x, y + 48), q); d.text((x + 10, y + 52), str(c + 1), font=F(26), fill='#1b1226')
    return W
BEST = {boar: 8, gnash: 4, tyrant: 5, cinderjaw: 5, moonfang: 7, raven: 6, gorrum: 5}
def fields():
    W = Image.new('RGB', (4 * 744 + 24, 2 * 1360 + 24), BG); d = ImageDraw.Draw(W); L = [(b, BEST[b[0]]) for b in B] + [(B[4], 3)]
    for n, (b, a) in enumerate(L): x, y = 24 + n % 4 * 744, 16 + n // 4 * 1360; d.text((x, y), b[2] + ': ' + (b[3] if n < 7 else 'lúc hú'), font=F(32), fill=INK); W.paste(scene(b, HOME[b[0]], a=a, t=n, flash=False), (x, y + 56))
    return W
def before():
    W = Image.new('RGB', (7 * 372 + 12, 2 * 520 + 12), BG); d = ImageDraw.Draw(W)
    for r in (0, 1):
        for n, b in enumerate(B): x, y = 12 + n * 372, 8 + r * 520; d.text((x, y), b[2] + ('  (hiện tại)' if not r else '  (mới)'), font=F(22), fill=INK); W.paste(scene(b, 236, w=0, z=1, t=n, old=None if r else 0).crop((0, 40, 360, 518)), (x, y + 34))
    return W
def save_gif(fr, du, path, keyf):
    p = Image.new('RGB', (fr[0].width, fr[0].height * len(keyf))); [p.paste(fr[k], (0, i * fr[0].height)) for i, k in enumerate(keyf)]; p = p.quantize(255, dither=0); q = [f.quantize(palette=p, dither=0) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=du, loop=0); print(os.path.basename(path), fr[0].size, len(fr), os.path.getsize(path) // 1024, 'KB')
def clip(b): return [(ms, scene(b, z=2, t=i, **k).crop((0, 60, 720, 1040))) for i, (ms, k) in enumerate(timeline(b))]
def gif(n):
    b = B[n]; c = clip(b); os.makedirs(OUT + 'anim', exist_ok=True); save_gif([f for _, f in c], [ms for ms, _ in c], OUT + f'anim/{n + 1}_{b[2].replace(" ", "_")}.gif', (0, 10 + BEST[b[0]], len(c) - 1))
def allgif():
    C_ = [[(ms, f.resize((360, 490), 0)) for ms, f in clip(b)] for b in B]; tot = max(sum(ms for ms, _ in c) for c in C_); fr = []; st = 60
    for t in range(0, tot, st):
        W = Image.new('RGB', (4 * 368 + 8, 2 * 498 + 8), BG)
        for n, c in enumerate(C_):
            q = t % sum(ms for ms, _ in c)
            for ms, f in c:
                if q < ms: break
                q -= ms
            W.paste(f, (8 + n % 4 * 368 + (184 if n > 3 else 0), 8 + n // 4 * 498))
        fr.append(W)
    save_gif(fr, st, OUT + '00_tat_ca_boss.gif', (5, len(fr) // 3, len(fr) // 2, len(fr) * 2 // 3))
def sprites():
    os.makedirs(OUT + 'sprites', exist_ok=True)
    for b in B:
        fs = W0[b[0]] + [q[0] for q in FR[b[0]]]; bx = [f.getbbox() for f in fs]; x0, y0, x1, y1 = min(q[0] for q in bx), min(q[1] for q in bx), max(q[2] for q in bx), max(q[3] for q in bx); W = Image.new('RGBA', ((x1 - x0) * len(fs), y1 - y0))
        [W.paste(f.crop((x0, y0, x1, y1)), (i * (x1 - x0), 0)) for i, f in enumerate(fs)]; W.save(OUT + f'sprites/{b[1]}.png'); print(b[1], len(fs), 'frames', x1 - x0, 'x', y1 - y0)
JOBS = dict(lineup=('01_bo_7_boss', lineup), attacks=('02_don_danh_tung_boss', attacks), fields=('03_tren_battlefield', fields), before=('04_truoc_sau', before))
if __name__ == '__main__':
    for a in sys.argv[1:] or [*JOBS, 'sprites', 'all', *'0123456']:
        if a in JOBS: n, f = JOBS[a]; im = f(); im.save(OUT + n + '.png'); print(n, im.size)
        elif a == 'all': allgif()
        elif a == 'sprites': sprites()
        else: gif(int(a))
