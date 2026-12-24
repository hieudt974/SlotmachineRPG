"""Shared by the two skill concepts: a pose is a list of parts in the pixels, palette and black line of ArtSource/stylea."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'); sys.path.insert(0, os.path.join(ROOT, 'ArtSource/stylea'))
from rig import cells, box, move, turn, bend, draw
from effects import V
from pal import C
import json
ART = os.path.join(ROOT, 'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/'); UN = {u['id']: u for u in json.load(open(ART + 'units.json'))['items']}
W, H, GY = 150, 84, 62                    # canvas in drawn pixels, GY: the ground line
font = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
up = lambda im, z: im.resize((im.width * z, im.height * z), 0)

def sprite(uid, f, x, y=GY, mir=False, flash=0., tilt=0):
    """a cell of the installed sheet with its feet at (x, y)"""
    u = UN[uid]; w, h = u['fw'], u['fh']; im = Image.open(ART + f'Units/{uid}.png').convert('RGBA').crop((f % 9 * w, f // 9 * h, f % 9 * w + w, f // 9 * h + h)); px = round(u['pivotX'] * w - .5)
    if mir: im = im.transpose(0); px = w - 1 - px
    if flash: im = Image.composite(Image.blend(im, Image.new('RGBA', im.size, '#ffffff'), flash), im, im.getchannel('A').point(lambda v: 255 if v > 200 else 0))
    if tilt: im = im.rotate(tilt, 0, center=(px, h - 4))
    o = Image.new('RGBA', (W, H)); o.paste(im, (x - px, y - h + round(u['pivotY'] * h))); return o
def shadow(x, r, y=GY, a=90): o = Image.new('RGBA', (W, H)); ImageDraw.Draw(o).ellipse((x - r, y - 2, x + r, y + 1), fill=(24, 16, 34, a)); return o
def ghost(im, dx, col, a):
    o = Image.new('RGBA', (W, H)); o.paste(Image.new('RGBA', im.size, C[col][:3] + (a,)), (dx, 0), im.getchannel('A').point(lambda v: 255 if v > 200 else 0)); r = Image.new('RGBA', (W, H)); r.alpha_composite(o); r.putalpha(r.getchannel('A').point(lambda v: min(v, a))); return r
def stack(*l): o = Image.new('RGBA', (W, H)); [o.alpha_composite(i) for i in l if i]; return o
def canvas(): return V(W, H, W // 2, GY)
