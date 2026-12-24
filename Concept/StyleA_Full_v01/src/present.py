"""Review images: python present.py. Battle and slot screens use the game's own maps, UI and font."""
import json, os
from PIL import Image, ImageDraw, ImageFont
from build import HEROES, CAMPS, SUMMONS, SHOTS, SYMBOLS, VFX, FLOAT, FLY
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..'); SP = OUT + '/sprites/'
CON = os.path.join(OUT, '..'); ART = os.path.join(CON, '../SlotBattlerUnity/SlotBattler/Assets/Resources/Art/')
PIV = json.load(open(SP + 'pivots.json')); UN = {i['id']: i for i in json.load(open(ART + 'units.json'))['items']}
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
INK, DIM, BG, CELL = '#f6ead0', '#c3c6ae', '#4d5344', '#6f7d5c'
op = lambda p: Image.open(p).convert('RGBA'); up = lambda im, z: im.resize((im.width * z, im.height * z), 0)
unit = lambda k: op(SP + f'units/{k}.png')

# ---------------------------------------------------------------- game font
GL = {}; _l = open(ART + 'Font/font_pxb_glyphs.txt').read().split('\n'); FT = op(ART + 'Font/font_pxb.png'); FT = FT.resize((FT.width // 4, FT.height // 4), 4)   # the sheet is 4x
for r in _l[1:]:
    v = r.split()
    if len(v) == 8: v = list(map(int, v)); GL[v[0]] = v
def text(W, s, x, y, z=1.0, col='#ffffff', anchor='l', ol='#1b1226'):
    n = sum(GL[ord(c)][7] if ord(c) in GL else 6 for c in s); im = Image.new('RGBA', (n + 6, 34)); cx = 2
    for c in s:
        g = GL.get(ord(c))
        if not g: cx += 6; continue
        t = FT.crop((g[1], g[2], g[1] + g[3], g[2] + g[4])).getchannel('A')
        for dx, dy, cc in ((-1, 0, ol), (1, 0, ol), (0, -1, ol), (0, 1, ol), (0, 2, ol), (0, 0, col)): im.paste(cc, (cx + g[5] + dx, g[6] + dy + 1), t) if cc == ol else None
        cx += g[7]
    cx = 2
    for c in s:
        g = GL.get(ord(c))
        if not g: cx += 6; continue
        im.paste(col, (cx + g[5], g[6] + 1), FT.crop((g[1], g[2], g[1] + g[3], g[2] + g[4])).getchannel('A')); cx += g[7]
    im = im.resize((round(im.width * z), round(im.height * z)), 0 if z == int(z) else 1)
    W.paste(im, (round(x - (im.width / 2 if anchor == 'm' else 0)), round(y - im.height / 2)), im)

# ---------------------------------------------------------------- sheets
def base(w, h, title, sub):
    W = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(W); d.text((28, 16), title, font=F(40, True), fill=INK)
    d.text((30, 68), sub, font=F(22), fill=DIM); return W, d
def cell(W, d, im, x, y, w, h, z, name, tag='', fly=0, sil=False, foot=None):
    d.rectangle((x, y, x + w - 10, y + h - 10), fill=CELL); cx = x + (w - 10) // 2; fy = foot or y + h - 62
    if fly is not None: d.ellipse((cx - im.width * z * .36, fy - 9, cx + im.width * z * .36, fy + 9), fill='#5b684c')
    b = up(im, z); W.paste(b, (cx - b.width // 2, fy - b.height - (fly or 0) * z + 2), b)
    d.text((x + 12, y + h - 46), name, font=F(21, True), fill=INK)
    if tag: d.text((x + w - 20 - d.textlength(tag, font=F(18, True)), y + h - 43), tag, font=F(18, True), fill='#ffd27a')
def heroes():
    cw, ch, L = 330, 296, 150; W, d = base(L + 4 * cw + 20, 116 + 10 * ch, '10 hero, đủ 4 cấp', 'Dạng 1 từ level 1, dạng 2 từ level 5, dạng 3 từ level 10, dạng 4 từ level 15')
    for r, (h, n, ts, _) in enumerate(HEROES):
        y = 110 + r * ch; d.text((24, y + 110), n, font=F(30, True), fill=INK)
        for c in range(4): cell(W, d, unit(f'hero_{h}_f{c+1}'), L + c * cw, y, cw, ch, 6, ts[c], '', FLOAT.get((h, c + 1), 0))
    return W
def monsters():
    cw, ch = 300, 280; W, d = base(8 * cw + 40, 116 + 7 * (ch + 44), '47 quái và boss của 7 camp', 'Vẽ cùng tỉ lệ. Mặt nạ đen, mắt vàng là dấu hiệu chung của phe địch; boss phép có mắt màu riêng')
    for r, (n, title, _, ms) in enumerate(CAMPS):
        y = 110 + r * (ch + 44); d.text((26, y), f'Camp {n}: {title}', font=F(26, True), fill=INK)
        for c, (k, name, tag, _) in enumerate(ms): cell(W, d, unit('mon_' + k), 24 + c * cw, y + 40, cw, ch, 6, name, {'Elite': 'Tinh anh', 'Boss': 'BOSS'}.get(tag, ''), FLY.get(k, 0))
    return W
def props():
    W, d = base(2360, 1700, '7 quân triệu hồi và 41 loại đạn', 'Đạn bay sang phải, khi vào game sẽ xoay theo hướng bắn')
    for c, (k, n, o, _) in enumerate(SUMMONS): cell(W, d, unit(k), 24 + c * 330, 116, 330, 270, 6, n, o)
    y = 420
    for t, l in SHOTS:
        d.text((26, y), 'Đạn của hero và quân triệu hồi' if t == 'Hero' else 'Đạn của quái', font=F(26, True), fill=INK); y += 42
        for c, (k, n, _) in enumerate(l):
            x, yy = 24 + c % 9 * 256, y + c // 9 * 164; im = op(SP + f'props/{k}.png'); d.rectangle((x, yy, x + 246, yy + 154), fill=CELL)
            b = up(im, 8); W.paste(b, (x + 123 - b.width // 2, yy + 60 - b.height // 2), b); d.text((x + 10, yy + 124), n, font=F(19, True), fill=INK)
        y += (len(l) + 8) // 9 * 164 + 16
    return W.crop((0, 0, 2360, y))
def icons():
    W, d = base(2240, 1870, 'Icon slot, chân dung và icon nhỏ', 'Icon slot nằm trên ô thật của máy slot; dòng trên là bản đang có trong game')
    ce = op(ART + 'UI/Field/slot_cell.png')
    for r, (t, p) in enumerate((('Hiện tại', ART + 'Slot/'), ('Style A', SP + 'slot/'))):
        y = 116 + r * 212; d.text((26, y + 78), t, font=F(26, True), fill=INK)
        for c, (h, n, _, _) in enumerate(HEROES):
            x = 170 + c * 204; q = up(ce, 4); W.paste(q, (x, y), q); q = op(p + f'hero_{h}.png').resize((192, 192), 0); W.paste(q, (x, y), q)
            if r: d.text((x + 96 - d.textlength(n, font=F(22, True)) / 2, y + 198), n, font=F(22, True), fill=INK)
    y = 600; d.text((26, y), 'Chân dung hero, 4 cấp (đội hình, triệu hồi, chi tiết hero)', font=F(26, True), fill=INK); y += 44
    for c, (h, n, _, _) in enumerate(HEROES):
        for f in range(4):
            x, yy = 24 + c * 220 + f % 2 * 104, y + f // 2 * 104; d.rectangle((x, yy, x + 98, yy + 98), fill='#3a2f4a'); q = up(op(SP + f'faces/hero_{h}_f{f+1}_face.png'), 2); W.paste(q, (x + 1, yy + 1), q)
    y += 230; d.text((26, y), 'Icon quái theo camp', font=F(26, True), fill=INK); y += 44; x = 24
    for n, _, _, ms in CAMPS:
        for k, *_ in ms:
            if x + 140 > 2230: x = 24; y += 146
            d.rectangle((x, y, x + 132, y + 138), fill='#3a2f4a'); q = op(SP + f'icons/mon_{k}_icon.png'); q = q.crop(q.getbbox()); q = up(q, min(5, 126 // max(q.size))); W.paste(q, (x + 66 - q.width // 2, y + 130 - q.height), q); x += 138
    y += 164; d.text((26, y), 'Icon triệu hồi', font=F(26, True), fill=INK); y += 40; x = 24
    for k, *_ in SUMMONS:
        d.rectangle((x, y, x + 132, y + 138), fill='#3a2f4a'); q = op(SP + f'icons/{k}_icon.png'); q = q.crop(q.getbbox()); q = up(q, min(5, 126 // max(q.size))); W.paste(q, (x + 66 - q.width // 2, y + 130 - q.height), q); x += 138
    return W.crop((0, 0, 2240, y + 160))
def effects():
    W, d = base(2100, 1330, 'Hiệu ứng, khung đỉnh điểm', 'Cùng cỡ pixel với nhân vật. 66 hiệu ứng trong game sẽ dựng từ các kiểu này, đổi màu theo hero hoặc camp'); y = 112; n = 0
    for t, l in VFX:
        d.text((26, y), t, font=F(26, True), fill=INK); y += 40
        for c, (name, _) in enumerate(l):
            n += 1; x = 24 + c * 258; d.rectangle((x, y, x + 248, y + 244), fill=CELL); q = up(op(SP + f'vfx/{n:02d}.png'), 5)
            W.paste(q, (x + 124 - q.width // 2, y + (206 - q.height) // 2 + 4), q); d.text((x + 10, y + 212), name, font=F(20, True), fill=INK)
        y += 260
    return W.crop((0, 0, 2100, y))

# ---------------------------------------------------------------- screens
STAGE = Image.open(CON + '/PixelStyles_v02/src/stage_1080.png').convert('RGB')
def field(bg, z, top, hud=True, title=None):
    """z = screen pixels per map pixel; top = map row at the top of the screen"""
    W = Image.new('RGB', (360 * z, 640 * z)); W.paste(up(Image.open(ART + f'Bg/Field/{bg}.png').convert('RGB'), z), (0, -top * z))
    return W
def hud(W, z, title):
    s = z / 3; g = lambda b: STAGE.crop(b).resize((round((b[2] - b[0]) * s), round((b[3] - b[1]) * s)), 1); W.paste(g((0, 0, 1080, 150)), (0, 0)); W.paste(g((0, 1773, 1080, 1920)), (0, round(1773 * s)))
    d = ImageDraw.Draw(W); d.rectangle((150 * s, 14 * s, 762 * s, 72 * s), fill=(44, 37, 63)); text(W, title, 456 * s, 44 * s, 2 * s, '#f6ead0', 'm')
def ring(d, x, y, r, c, z): d.ellipse(((x - r) * z, (y - r * .32) * z, (x + r) * z, (y + r * .32) * z), fill=c + (80,), outline=c + (255,), width=z)
def put(W, k, x, y, z, mirror=False, fly=0, now=False):
    if now:
        i = UN[k]; im = op(ART + f'Units/{k}.png').crop((0, 0, i['fw'], i['fh'])); px, foot, q = i['pivotX'] * i['fw'], round(i['pivotY'] * i['fh']), z
    else: im, px, foot, q = unit(k), PIV[k], 0, z * 3
    if mirror: im = im.transpose(0); px = im.width - px
    im = up(im, q); W.paste(im, (round(x * z - px * q), round((y + 1) * z - im.height + foot * q - fly * 3 * z)), im)
def battle(camp, title, team, foes, shots=(), fx=(), sums=(), z=2, now=False):
    bg = CAMPS[camp - 1][2]; W = field(bg, z, 123); w = up(op(ART + f'Bg/Field/wall_{bg}.png'), z); W.paste(w, (0, 519 * z), w); hud(W, z, title); d = ImageDraw.Draw(W, 'RGBA'); L = []
    for (k, x, y) in foes: L.append((y, k, x, True, FLY.get(k[4:], 0), (230, 80, 70)))
    for (h, f, x, y) in team: L.append((y, f'hero_{h}_f{f}', x, False, FLOAT.get((h, f), 0), (110, 205, 240)))
    for (k, x, y) in sums: L.append((y, k, x, False, 0, (110, 205, 240)))
    for y, k, x, m, fl, c in sorted(L, key=lambda t: t[0]): ring(d, x, y, min(34, 9 + unit(k).width * .62), c, z)
    ground = {'Băng nổ', 'Dậm đất', 'Vùng mặt trời', 'Cảnh báo đòn boss', 'Độc', 'Làm chậm'}
    names = [n for _, l in VFX for n, _ in l]
    def fxs(sel):
        for n, x, y in fx:
            if (n in ground) == sel: q = up(op(SP + f'vfx/{names.index(n)+1:02d}.png'), 3 * z); W.paste(q, (round(x * z - q.width / 2), round(y * z - q.height / 2)), q)
    fxs(True)
    for y, k, x, m, fl, c in sorted(L, key=lambda t: t[0]): put(W, k, x, y, z, m, 0 if now else fl, now)
    for p, x, y, a in shots: q = up(op(SP + f'props/{p}.png'), 3 * z).rotate(a, 0, True); W.paste(q, (round(x * z - q.width / 2), round(y * z - q.height / 2)), q)
    fxs(False); return W
def slice9(name, w, h, b=9, z=3):
    im = op(ART + f'UI/Field/{name}.png'); W, H = im.size; O = Image.new('RGBA', (w // z, h // z)); w, h = O.size
    xs, ys = ((0, b, 0, b), (b, W - b, b, w - b), (W - b, W, w - b, w)), ((0, b, 0, b), (b, H - b, b, h - b), (H - b, H, h - b, h))
    for a, c, e, f in xs:
        for p, q, r, t in ys: O.paste(im.crop((a, p, c, q)).resize((f - e, t - r), 0), (e, r))
    return up(O, z)
def slot(now=False, team=()):
    W = field('bg_meadow', 3, 123); w = up(op(ART + 'Bg/Field/wall_bg_meadow.png'), 3); W.paste(w, (0, 846), w); hud(W, 3, 'Camp 1 - Wave 4/10'); d = ImageDraw.Draw(W, 'RGBA'); T = 1062
    for h, f, x, y in team: ring(d, x, y, 18, (110, 205, 240), 3)
    for h, f, x, y in team: put(W, f'hero_{h}_f{f}', x, y, 3, now=now)
    P = lambda im, x, y: W.paste(im, (round(x), round(T + y)), im); ic = lambda n, z: up(op(ART + f'Icons/{"Field/" if os.path.exists(ART + f"Icons/Field/{n}.png") else ""}{n}.png'), z)
    W.paste(up(Image.open(ART + 'Bg/Field/bg_slot.png').convert('RGB'), 3), (0, T)); ImageDraw.Draw(W).rectangle((315, T + 102, 765, T + 552), fill='#1b1226')
    names = ['knight', 'heal', 'mage', 'bow', 'tink', 'necro', 'axe', 'luck', 'hook']; ce, wi = up(op(ART + 'UI/Field/slot_cell.png'), 3), up(op(ART + 'UI/Field/slot_win.png'), 3)
    for i, n in enumerate(names):
        x, y = 318 + i % 3 * 150, 105 + i // 3 * 150; P(ce, x, y); P(op((ART + 'Slot/' if now else SP + 'slot/') + f'hero_{n}.png').resize((144, 144), 0), x, y)
    P(up(op(ART + 'UI/Field/slot_frame.png'), 3), 255, 42)
    for i in range(3): P(slice9('btn_blue', 126, 72), 327 + i * 150, 612); P(up(op(ART + 'UI/Field/slot_arrow.png'), 3), 354 + i * 150, 615)
    P(slice9('btn_red', 216, 226), 30, 78); q = ic('bomb', 1); q = up(q, max(1, 112 // q.width)); P(q, 138 - q.width // 2, 158 - q.height // 2); text(W, 'BOMB x1', 138, T + 262, 1.5, anchor='m')
    P(slice9('btn_blue', 216, 120), 30, 326); text(W, 'X2', 138, T + 384, 2, anchor='m'); P(slice9('panel_dark', 222, 104), 834, 78); q = ic('helmet', 1); q = up(q, max(1, 60 // q.width)); P(q, 852, 130 - q.height // 2); text(W, '4/6', 980, T + 132, 2, '#66d8f5', 'm')
    P(up(op(ART + 'UI/Field/slot_lever_up.png'), 3), 860, 204)
    P(slice9('btn_green', 610, 120), 30, 728); text(W, 'SPIN', 210, T + 786, 3, anchor='m'); q = ic('gold', 1); q = up(q, max(1, 72 // q.width)); P(q, 392, 784 - q.height // 2); text(W, '200', 545, T + 786, 2, anchor='m')
    P(slice9('btn_red', 394, 120), 656, 728); text(W, 'BATTLE', 853, T + 786, 2, anchor='m'); return W

S5 = [(118, 345), (240, 345), (62, 450), (180, 455), (298, 450)]
S7 = [(105, 350), (255, 350), (52, 478), (180, 482), (308, 478)]
T = lambda s, S=S5: [(h, f, *S[i]) for i, (h, f) in enumerate(s)]
def foes(n):
    ms = CAMPS[n - 1][3]; out = []; e = 0; s = 0; sp = [(62, 262), (142, 270), (222, 262), (302, 270), (182, 215)]
    for k, _, t, _ in ms:
        if t == 'Boss': out.append(('mon_' + k, 180, 178))
        elif t == 'Elite': out.append(('mon_' + k, (64, 300)[e], 185)); e += 1
        elif s < 4: out.append(('mon_' + k, *sp[s])); s += 1
    return out
SCENES = [
 (1, 'Camp 1 - Wave 10/10', T([('knight', 1), ('axe', 1), ('blade', 1), ('bow', 1), ('mage', 1)]), [('arrow', 196, 330, 70), ('orb_ice', 292, 372, 110)], [('Trúng đòn', 142, 250)]),
 (2, 'Camp 2 - Wave 10/10', T([('hook', 1), ('tink', 1), ('necro', 1), ('luck', 1), ('heal', 1)]), [('harpoon', 160, 305, 70), ('card', 185, 375, 20)], [('Hồi máu', 240, 325)]),
 (3, 'Camp 3 - Wave 15/15', T([('knight', 2), ('axe', 2), ('blade', 2), ('bow', 2), ('mage', 2)]), [('arrow_leaf', 200, 340, 80), ('mon_sand_tyrant', 160, 225, -70)], [('Chém', 78, 262)]),
 (4, 'Camp 4 - Wave 15/15', T([('hook', 2), ('tink', 2), ('necro', 2), ('luck', 2), ('heal', 2)]), [('skull_bolt', 70, 375, 80), ('mon_rock_blaster', 180, 312, -60)], [('Nổ lớn', 222, 240)]),
 (5, 'Camp 5 - Wave 15/15', T([('knight', 3), ('axe', 3), ('blade', 3), ('bow', 3), ('mage', 3)]), [('orb_arcane', 296, 375, 100), ('mon_howl_owl', 180, 320, -80)], [('Sét', 302, 225)]),
 (6, 'Camp 6 - Wave 15/15', T([('hook', 3), ('tink', 3), ('necro', 3), ('luck', 3), ('heal', 3)]), [('card_royal', 190, 350, 0), ('mon_band_crossbow', 180, 312, -80)], [('Khiên', 118, 312)]),
 (7, 'Camp 7 - Wave 8/8', T([('knight', 4), ('axe', 4), ('blade', 4), ('bow', 4), ('mage', 4)], S7), [('arrow_power', 180, 395, 85)], [('Băng nổ', 222, 262)])]
def battles():
    a, b, g = 720, 1280, 24; W = Image.new('RGB', (4 * (a + g) + g, 2 * (b + g) + g), '#17131f')
    P = [battle(n, t, tm, foes(n), sh, fx) for n, t, tm, sh, fx in SCENES]
    P.append(battle(1, 'Camp 1 - Wave 9/10', T([('hook', 4), ('tink', 4), ('necro', 4), ('luck', 4), ('heal', 4)], S7), [('mon_thorn_boar', 180, 170), ('mon_thorn_shroom', 296, 200), ('mon_thorn_sentry', 62, 235), ('mon_thorn_briar', 128, 262)], [('fireball', 200, 285, 90), ('skull_bolt', 90, 380, 80)], [('Cảnh báo đòn boss', 180, 238), ('Chí mạng', 185, 150)], [('sum_turret', 320, 385), ('sum_skeleton', 30, 385), ('sum_tentacle', 180, 330)]))
    for i, p in enumerate(P): W.paste(p, (g + i % 4 * (a + g), g + i // 4 * (b + g)))
    return W
def compare():
    W = Image.new('RGB', (4 * 744 + 24, 1400), '#17131f'); d = ImageDraw.Draw(W); tm = [('axe', 1, 60, 170), ('axe', 1, 130, 170), ('blade', 1, 200, 170), ('mage', 1, 300, 230)]
    n, t, team, sh, fx = SCENES[0]
    for i, (c, p) in enumerate((('Battle hiện tại', battle(n, t, team, foes(1), now=True)), ('Battle style A', battle(n, t, team, foes(1))), ('Slot hiện tại', slot(True, tm)), ('Slot style A', slot(False, tm)))):
        d.text((26 + i * 744, 24), c, font=F(44, True), fill=INK); W.paste(p if p.width == 720 else p.resize((720, 1280), 1), (24 + i * 744, 100))
    return W
if __name__ == '__main__':
    for n, f in (('01_hero_4_cap', heroes), ('02_quai_7_camp', monsters), ('03_trieu_hoi_va_dan', props), ('04_slot_icon_chan_dung', icons), ('05_hieu_ung', effects), ('06_battle_7_camp', battles), ('07_truoc_sau_battle_slot', compare)):
        im = f(); im.save(f'{OUT}/{n}.png'); print(n, im.size)
