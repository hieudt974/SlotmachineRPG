"""Front-view bosses on the game's own maps, wall, HUD and cast: python battle.py -> the review images and the animation in the parent folder"""
import json, os
from PIL import Image, ImageDraw, ImageFont
import boar, gnash, moonfang, fx
from kit import draw, ORG
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/../'; ROOT = HERE + '/../../../'; ART = ROOT + 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/'
SHOT = ROOT + 'Tools/dev/shots_stylea_run/'
U = {u['id']: u for u in json.load(open(ART + 'units.json'))['items']}; SH = {}
op = lambda p: Image.open(p).convert('RGBA'); up = lambda im, z: im.resize((im.width * z, im.height * z), 0)
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s); INK, DIM, BG = '#f6ead0', '#c3c6ae', '#17131f'
def unit(k, f):
    if k not in SH: SH[k] = op(ART + f'Units/{k}.png')
    u = U[k]; w, h = u['fw'], u['fh']; return SH[k].crop((f % 9 * w, f // 9 * h, f % 9 * w + w, f // 9 * h + h)), u['pivotX'] * w, h - round(u['pivotY'] * h)
def put(W, k, f, x, y, z, mir=False):
    im, px, fy = unit(k, f)
    if mir: im = im.transpose(0); px = im.width - px
    im = up(im, 3 * z); W.paste(im, (round(x * z - px * 3 * z), round(y * z - fy * 3 * z)), im)
def ring(W, x, y, r, c, z):
    o = Image.new('RGBA', W.size); ImageDraw.Draw(o).ellipse(((x - r) * z, (y - r * .32) * z, (x + r) * z, (y + r * .32) * z), fill=c + (70,), outline=c + (255,), width=z); W.alpha_composite(o)
def bar(W, x, y, w, k, c, z):
    d = ImageDraw.Draw(W); x -= w / 2; d.rectangle((x * z, y * z, (x + w) * z, (y + 4) * z), fill='#0b0712'); d.rectangle(((x + 1) * z, (y + 1) * z, (x + 1 + (w - 2) * k) * z, (y + 3) * z), fill=c)
def stage(bg, shot, z):
    W = Image.new('RGBA', (360 * z, 640 * z)); W.paste(up(Image.open(ART + f'Bg/Field/{bg}.png').convert('RGB'), z), (0, -123 * z)); w = up(op(ART + f'Bg/Field/wall_{bg}.png'), z); W.paste(w, (0, 519 * z), w)
    s = Image.open(SHOT + shot).convert('RGB')
    for a, b in ((0, 150), (1773, 1920)): q = s.crop((0, a, 1080, b)); W.paste(q.resize((360 * z, round((b - a) / 3 * z)), 0 if z == 3 else 1), (0, round(a / 3 * z)))
    return W
# boss, camp map, HUD, minions (id, x, y, mirrored), team (hero form, x, y): the first hero is the one being hit
SC = [(boar, 'mon_thorn_boar', 'Redthorn Boar', 'bg_meadow', '063_run1_w10_battle1.png', [('mon_thorn_goblin', 56, 232, 1), ('mon_thorn_sentry', 310, 236, 0), ('mon_thorn_briar', 306, 156, 0), ('mon_thorn_archer', 58, 150, 1)],
       [('hero_knight_f2', 112, 308), ('hero_axe_f2', 248, 308), ('hero_blade_f2', 180, 384), ('hero_bow_f2', 104, 450), ('hero_mage_f2', 256, 450)]),
      (gnash, 'mon_mire_gnash', 'Gnash the Maw', 'bg_mire', '107_run2_w10_battle1.png', [('mon_mire_tadling', 48, 236, 1), ('mon_mire_eel', 318, 236, 0), ('mon_mire_shellback', 306, 150, 0), ('mon_mire_dartfly', 60, 150, 1)],
       [('hero_axe_f2', 112, 308), ('hero_hook_f2', 248, 308), ('hero_tink_f2', 180, 384), ('hero_necro_f2', 104, 450), ('hero_heal_f2', 256, 450)]),
      (moonfang, 'mon_howl_moonfang', 'Moonfang', 'bg_darkwood', '234_run5_w15_battle1.png', [('mon_howl_wolf', 48, 240, 1), ('mon_howl_stump', 318, 244, 0), ('mon_howl_owl', 316, 150, 0), ('mon_howl_wisp', 48, 150, 1)],
       [('hero_knight_f3', 106, 312), ('hero_axe_f3', 256, 312), ('hero_blade_f3', 180, 388), ('hero_bow_f3', 104, 454), ('hero_mage_f3', 256, 454)])]
FX = {boar: fx.boar, gnash: fx.gnash, moonfang: fx.moonfang}
def sprite(m, pose, i=0):
    """pose: walk i, windup, strike i (frame of the effect, 9 = none)"""
    if pose == 'walk': return draw(m.walk(i), (0, 0, 19, 4))
    if pose == 'windup': return draw(m.windup(), (0, 0, 21, 4))
    return draw(m.strike() + FX[m](i), (0, 1, 24, 6))
TOP = {m: ORG[1] - sprite(m, 'walk', 1).getbbox()[1] for m in FX}
def boss(W, im, y, z):
    im = up(im, 3 * z); oy = round((y - ORG[1] * 3) * z); W.alpha_composite(im, (round((180 - ORG[0] * 3 - 1.5) * z), max(0, oy)), (0, max(0, -oy)))
def scene(s, by, pose, i=0, z=2, base=None, old=None, t=0, hurt=False, shake=0):
    m, old_id, _, bg, shot, foes, team = s; W = (base or stage(bg, shot, z)).copy(); L = []
    for k, x, y, mi in foes: L.append((y, 'u', k, (t + x) % 6 + (6 if t is not None else 0), x, bool(mi), (230, 80, 70)))
    for n, (k, x, y) in enumerate(team): L.append((y, 'u', k, (t // 2 + x) % 6, x, False, (110, 205, 240)))
    L.append((by, 'b', None, 0, 180, False, (230, 80, 70))); L.sort(key=lambda a: a[0])
    for y, q, k, f, x, mi, c in L: ring(W, x, y, (56 if old is None else 34) if q == 'b' else 19, c, z)
    for y, q, k, f, x, mi, c in L:
        if q == 'u':
            if hurt and (k, x, y) in team[:2]:
                T = Image.new('RGBA', W.size); put(T, k, f, x, y + 3, z, mi); a = T.getchannel('A'); W.paste(Image.composite(Image.new('RGBA', W.size, '#ffffff'), T, a.point(lambda v: v // 2)), (0, 0), a)
            else: put(W, k, f, x, y, z, mi)
            bar(W, x, y - U[k]['topPx'] * 3 - 9, 34, .62 if (k, x, y) in team[:2] else 1, '#63b34a' if k[0] == 'h' else '#cb2a35', z)
        elif old is not None: put(W, old_id, old, x, y, z); bar(W, x, y - U[old_id]['topPx'] * 3 - 10, 58, .8, '#cb2a35', z)
        else: bar(W, x, max(54, y - TOP[m] * 3 - (9 if pose == 'walk' else 0)), 70, .8, '#cb2a35', z); boss(W, sprite(m, pose, i), y, z)
    if pose == 'strike' and old is None and i < 4: boss(W, draw(FX[m](i)), by, z)      # the blow lies in front of whoever it hits
    if shake: q = W.copy(); W.paste(q.crop((0, 50 * z, W.width, 591 * z)), (0, (50 + shake) * z)); W.paste(q.crop((0, 0, W.width, 50 * z)), (0, 0)); W.paste(q.crop((0, 591 * z, W.width, W.height)), (0, 591 * z))
    W.paste((base or stage(bg, shot, z)).crop((0, 0, 360 * z, 50 * z)), (0, 0)); return W.convert('RGB')
def fields():
    W = Image.new('RGB', (3 * 744 + 24, 2 * 1370 + 24), BG); d = ImageDraw.Draw(W)
    for r, (t, a) in enumerate((('tiến thẳng xuống', (214, 'walk', 0)), ('giáng đòn xuống trước mặt', (244, 'strike', 1)))):
        for c, s in enumerate(SC): x, y = 24 + c * 744, 24 + r * 1370; d.text((x, y), f'{s[2]}: {t}', font=F(34), fill=INK); W.paste(scene(s, *a, t=3), (x, y + 62))
    return W
def before():
    W = Image.new('RGB', (3 * 744 + 24, 2 * 890 + 24), BG); d = ImageDraw.Draw(W)
    for r, (t, o) in enumerate((('Hiện tại, nhìn ngang', 0), ('Mới, chính diện nhìn từ trên', None))):
        for c, s in enumerate(SC): x, y = 24 + c * 744, 24 + r * 890; d.text((x, y), f'{s[2]}  ·  {t}', font=F(32), fill=INK); W.paste(scene(s, 226, 'walk', 0, t=3, old=o).crop((0, 100, 720, 900)), (x, y + 62))
    return W
def sheet():
    z = 7; cw, ch = 94 * z, 112 * z; W = Image.new('RGB', (4 * (cw + 14) + 14, 3 * (ch + 14) + 90), '#4d5344'); d = ImageDraw.Draw(W)
    for c, t in enumerate(('Đi: chân trái bước tới', 'Đi: chân phải bước tới', 'Vung', 'Giáng xuống')): d.text((22 + c * (cw + 14), 24), t, font=F(32), fill=INK)
    for r, s in enumerate(SC):
        for c, a in enumerate((('walk', 0), ('walk', 2), ('windup',), ('strike', 1))):
            x, y = 14 + c * (cw + 14), 84 + r * (ch + 14); d.rectangle((x, y, x + cw, y + ch), fill='#7fa05a'); q = up(sprite(s[0], *a).crop((8, 2, 102, 114)), z); W.paste(q, (x, y), q)
        d.text((24, 84 + r * (ch + 14) + 8), s[2], font=F(30), fill='#1b1226')
    return W
def anim():
    z = 2; B = [stage(s[3], s[4], z) for s in SC]; fr, du = [], []; T = 0
    def add(by, pose, i, ms, **k):
        nonlocal T; W = Image.new('RGB', (3 * 720 + 32, 860), BG)
        for c, s in enumerate(SC): W.paste(scene(s, by, pose, i, z, B[c], t=T, **k).crop((0, 100, 720, 960)), (c * 736, 0))
        fr.append(W); du.append(ms); T += 1
    y = 162
    for k in range(14):
        add(y, 'walk', k % 4, 120)
        if y < 240: y += 6
    add(240, 'windup', 0, 260); add(240, 'windup', 0, 260)
    add(240, 'strike', 0, 60, hurt=True, shake=3); add(240, 'strike', 1, 90, hurt=True, shake=-2); add(240, 'strike', 2, 90, shake=1); add(240, 'strike', 3, 100); add(240, 'strike', 9, 320); add(240, 'walk', 1, 180)
    add(240, 'windup', 0, 420); add(240, 'strike', 0, 60, hurt=True, shake=3); add(240, 'strike', 1, 90, hurt=True, shake=-2); add(240, 'strike', 2, 90, shake=1); add(240, 'strike', 3, 100); add(240, 'strike', 9, 420)
    pal = Image.new('RGB', (fr[0].width, fr[0].height * 3)); [pal.paste(fr[k], (0, n * fr[0].height)) for n, k in enumerate((0, 14, 17))]; pal = pal.quantize(255, dither=0)
    q = [f.quantize(palette=pal, dither=0) for f in fr]; q[0].save(OUT + '04_di_chuyen_va_tan_cong.gif', save_all=True, append_images=q[1:], duration=du, loop=0); print('gif', len(q), os.path.getsize(OUT + '04_di_chuyen_va_tan_cong.gif') // 1024, 'KB')
if __name__ == '__main__':
    for n, f in (('01_ba_boss_4_pose', sheet), ('02_tren_battlefield', fields), ('03_truoc_sau', before)): im = f(); im.save(OUT + n + '.png'); print(n, im.size)
    os.makedirs(OUT + 'sprites', exist_ok=True)
    for s in SC:
        for n, a in (('walk1', ('walk', 0)), ('walk2', ('walk', 1)), ('walk3', ('walk', 2)), ('windup', ('windup',)), ('strike', ('strike', 9))): sprite(s[0], *a).save(OUT + f'sprites/{s[1]}_{n}.png')
    anim()
