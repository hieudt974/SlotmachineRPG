"""Review images of the style options. python present.py [A B C D] -> sheets per option, plus a comparison of all named ones"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heroes import HEROES
HERE = os.path.dirname(os.path.abspath(__file__)); CON = os.path.join(HERE, '..', '..')
ROOT = os.path.join(CON, '..'); ART = os.path.join(ROOT, 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art')
OPT = {'A': ('BigHead16_v01', 'A. Chibi đầu to, viền đen'), 'B': ('Tiny12_v01', 'B. Tí hon không viền'),
       'C': ('Toon36_v01', 'C. Toon mắt xếch, viền đen'), 'D': ('Stump20_v01', 'D. Thân nón cụt, viền màu')}
BIG = {'A': 8, 'B': 8, 'C': 4, 'D': 7}      # zoom on the sheet of one option
UN = {i['id']: i for i in json.load(open(ART + '/units.json'))['items']}
F = lambda s, b=False: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
INK, DIM, BG, CELL = '#f6ead0', '#c3c6ae', '#4d5344', '#6f7d5c'
LV = [1, 5, 10, 15]

def new(o, k):
    d = os.path.join(CON, OPT[o][0]); im = Image.open(f'{d}/sprites/{k}.png').convert('RGBA')
    p = os.path.join(d, 'sprites/pivots.json')
    if not os.path.exists(p): p = os.path.join(d, 'src/pivots.json')
    v = json.load(open(p))[k]; return im, (v[0] if isinstance(v, list) else v) + .5, 0
def cur(k):
    i = UN[k]; im = Image.open(f'{ART}/Units/{k}.png').convert('RGBA').crop((0, 0, i['fw'], i['fh']))
    return im, i['pivotX'] * i['fw'], round(i['pivotY'] * i['fh'])
def put(W, spr, x, y, z, sil=False, mirror=False):
    im, px, foot = spr
    if mirror: im = im.transpose(0); px = im.width - px
    im = im.resize((im.width * z, im.height * z), 0)
    if sil: im = Image.composite(Image.new('RGBA', im.size, '#1b1624'), Image.new('RGBA', im.size), im.getchannel('A'))
    W.paste(im, (round(x - px * z), y - im.height + foot * z), im)
def centre(W, spr, cx, y, z, sil=False):
    im, px, foot = spr; b = im.getbbox(); put(W, (im, (b[0] + b[2]) / 2, foot), cx, y, z, sil)

def sheet(o):
    cw, ch, L = 430, 378, 150; W = Image.new('RGB', (L + 4 * cw + 20, 90 + 5 * ch + 10), BG); d = ImageDraw.Draw(W)
    d.text((24, 22), OPT[o][1], font=F(38, True), fill=INK)
    for r, (h, name, titles, _) in enumerate(HEROES):
        y = 90 + r * ch; d.text((24, y + 140), name, font=F(32, True), fill=INK)
        for c in range(4):
            x = L + c * cw; d.rectangle((x, y, x + cw - 12, y + ch - 12), fill=CELL)
            k = f'hero_{h}_f{c+1}'; s = new(o, k)
            b = s[0].getbbox(); sx = x + 166 + (s[1] - (b[0] + b[2]) / 2) * BIG[o]
            d.ellipse((sx - 70, y + 307, sx + 70, y + 325), fill='#5b684c')
            centre(W, s, x + 166, y + 316, BIG[o]); centre(W, s, x + 374, y + 316, 1 if o == 'C' else 2, True)
            d.text((x + 14, y + 328), titles[c], font=F(22, True), fill=INK)
            w = d.textlength(titles[c], font=F(22, True)); d.text((x + 24 + w, y + 331), f'từ level {LV[c]}', font=F(18), fill='#dfe3c8')
    return W

def versus(opts, z=2):
    """Today's sprites and every option at the size they have in battle, two groups per row."""
    cw, ch, L = 262, 256, 110; G = ['now'] + opts; gw, gh = 4 * cw + 24, 5 * ch + 76
    W = Image.new('RGB', (L + 2 * gw, (len(G) + 1) // 2 * gh + 10), BG); d = ImageDraw.Draw(W)
    for g, o in enumerate(G):
        X = L + g % 2 * gw; Y = g // 2 * gh; d.text((X + 6, Y + 18), 'Đang có trong game' if o == 'now' else OPT[o][1], font=F(34, True), fill=INK)
        for r, (h, name, _, _) in enumerate(HEROES):
            y = Y + 72 + r * ch; d.rectangle((X, y, X + 4 * cw, y + ch - 10), fill=CELL)
            if g % 2 == 0: d.text((14, y + 100), name, font=F(27, True), fill=INK)
            for c in range(4):
                k = f'hero_{h}_f{c+1}'; s = cur(k) if o == 'now' else new(o, k)
                centre(W, s, X + c * cw + cw // 2, y + ch - 28, z if o == 'now' else z * SC[o])
    return W

SC = {'A': 3, 'B': 3, 'C': 1, 'D': 3}       # art pixels per sprite pixel, so the forms are as tall as today's
SPOT = [('knight', 118, 330), ('axe', 238, 330), ('blade', 66, 440), ('bow', 180, 440), ('mage', 294, 440)]
MON = [('mon_band_looter', 120, 165), ('mon_band_cutthroat', 235, 165)]
def battle(o, form, z=3):
    W = Image.open(CON + '/PixelStyles_v02/src/stage_1080.png').convert('RGB')
    d = ImageDraw.Draw(W, 'RGBA')
    def ring(x, y, r, c):
        d.ellipse(((x-r)*z, (y-r*.32)*z, (x+r)*z, (y+r*.32)*z), fill=c + (70,), outline=c + (255,), width=z)
    for k, x, y in MON:
        ring(x, y, 17, (230, 80, 70)); put(W, cur(k), x * z, y * z, z, mirror=True)
    for h, x, y in SPOT:
        k = f'hero_{h}_f{form}'; ring(x, y, 19 + form, (110, 205, 240))
        s = cur(k) if o == 'now' else new(o, k); put(W, s, x * z, y * z, z if o == 'now' else z * SC[o])
    return W
def battles(o):
    W = Image.new('RGB', (4 * 1104 + 24, 2040), '#17131f'); d = ImageDraw.Draw(W)
    for f in range(4):
        d.text((28 + f * 1104, 18), f'{OPT[o][1] if o != "now" else "Hiện tại"} · dạng {f+1}', font=F(50, True), fill=INK); W.paste(battle(o, f + 1), (24 + f * 1104, 100))
    return W

def maps(opts, z=2):
    """The hardest forms to read on three real camp grounds, one row per option."""
    B = [('bg_meadow', 'Camp 1'), ('bg_darkwood', 'Camp 5'), ('bg_desert', 'Camp 3')]; w, h = 360 * z, 150 * z
    G = ['now'] + opts; W = Image.new('RGB', (len(B) * (w + 16) + 16, len(G) * (h + 60) + 16), BG); d = ImageDraw.Draw(W, 'RGBA')
    for r, o in enumerate(G):
        y = 12 + r * (h + 60); d.text((20, y), 'Đang có trong game' if o == 'now' else OPT[o][1], font=F(30, True), fill=INK)
        for c, (b, t) in enumerate(B):
            x = 16 + c * (w + 16); g = Image.open(f'{ART}/Bg/Field/{b}.png').convert('RGB').crop((0, 330, 360, 480)).resize((w, h), 0); W.paste(g, (x, y + 46))
            for i, (hero, f) in enumerate((('knight', 2), ('blade', 1), ('bow', 2), ('mage', 1), ('blade', 4))):
                k = f'hero_{hero}_f{f}'; s = cur(k) if o == 'now' else new(o, k)
                centre(W, s, x + (62 + i * 59) * z, y + 46 + 122 * z, z if o == 'now' else z * SC[o])
    return W

if __name__ == '__main__':
    os_ = sys.argv[1:] or ['A', 'C', 'D']
    for o in os_:
        D = os.path.join(CON, OPT[o][0]); sheet(o).save(D + '/01_4_cap.png'); battles(o).save(D + '/02_tren_map.png')
    if len(os_) > 1:
        D = os.path.join(CON, 'SoSanh_Style'); os.makedirs(D, exist_ok=True); t = '_'.join(os_)
        versus(os_).save(f'{D}/so_sanh_{t}.png'); maps(os_).save(f'{D}/ba_map_{t}.png')
