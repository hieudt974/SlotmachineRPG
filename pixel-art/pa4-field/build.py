"""PA4 field art. Draw everything from source. No writes to the shared sprite libraries."""
from pathlib import Path
from math import sin, cos, pi, sqrt, ceil
import sys, random, re
from PIL import Image, ImageDraw
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/'.agents/skills/pixel-art-studio/scripts'),str(ROOT/'ArtSource/redthorn')]
from pixelstudio import Sprite
import build_ui as U, build_bg as B
from forge import Forge, rgb, RAMP
ART = ROOT/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art'
OUTPUT = ART if '--install' in sys.argv else HERE/'out'
sheets={}
ink,shade,plum,coal,steel,sky,ice,lit,gold,amber,bronze,wine,red,pink,blue,sea,mint,pearl = (
 '#'+k for k in '190f25 2b192f 46233a 393157 666489 acc1dc d6edff fff6c9 ffc33c ff8b26 aa4927 831937 de2946 ff8062 3276d8 1d3e7b 3ff6c0 fffbf0'.split())

def put(group,name,im):
    path=OUTPUT/group/'Field'/(name+'.png')
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path)
    sheets.setdefault(group,{})[name]=im

def preview(group,images,cols,side,scale=1):
    w,h=side
    out=Image.new('RGB',(w*cols,h*ceil(len(images)/cols)),'#292639')
    for i,im in enumerate(images):
        x=i%cols*w+(w-im.width)//2
        y=i//cols*h+(h-im.height)//2
        out.paste(im,(x,y),im if im.mode=='RGBA' else None)
    out.resize((out.width*scale,out.height*scale),Image.Resampling.NEAREST).save(HERE/(group+'.png'))

def new(w,h,color=None):
    global im,d
    im=Image.new('RGBA',(w,h),color)
    d=ImageDraw.Draw(im)
def r(x,y,w,h,c):
    if w>0 and h>0:d.rectangle((x,y,x+w-1,y+h-1),c)
def line(c,*pts,width=1):d.line(pts,c,width=width)
def poly(c,*pts):d.polygon(pts,c)
def cut(x,y,w,h,c,k=2):
    a=x+w-1;b=y+h-1
    poly(c,x+k,y,a-k,y,a,y+k,a,b-k,a-k,b,x+k,b,x,b-k,x,y+k)
def gem(x,y,a=gold,b=bronze):
    cut(x-3,y-3,7,7,ink)
    cut(x-2,y-2,5,5,b,1)
    cut(x-2,y-2,5,4,a,1)
    r(x-1,y-2,2,1,lit)
def spark(x,y,c=lit):
    r(x-2,y,5,1,c);r(x,y-3,1,7,c)
def plate(x,y,w,h,c,edge):
    cut(x,y,w,h,ink,3);cut(x+2,y+2,w-4,h-4,edge);cut(x+3,y+3,w-6,h-6,c)
    r(x+5,y+h-5,w-10,2,shade)
def rail(x,y,w):
    for j,c in enumerate([ink,gold,amber,bronze,ink]):r(x,y+j,w,1,c)
    r(x+5,y+1,9,1,lit)
def ui(n):put('UI',n,im)

def panels():
    # Tinted by the wave HUD. The dark rim keeps adjacent pins separate.
    new(12,12)
    cut(0,0,12,12,ink,4)
    cut(1,1,10,10,'#89899c',3)
    cut(1,1,10,8,'#ffffff',3)
    r(3,8,6,1,'#d0d0da')
    ui('wave_pin')
    for name,colors in dict(green='184046 21654f 30975f 94ea84',red='6e153c a1233e d9384d ff8e60',
        blue='212349 274580 3b70bd 80d5ff',yellow='773023 a84a25 e48c2a ffda63',grey='201929 382f4c 55506d 938ea9').items():
        foot,low,base,top=['#'+v for v in colors.split()]
        new(28,28)
        cut(0,0,28,28,ink,4);cut(2,2,24,24,foot,3);cut(2,2,24,21,low,3)
        cut(2,2,24,18,base,3);r(5,2,18,2,top);r(3,4,2,15,top);r(5,2,4,1,lit)
        line(low,24,6,24,18,22,20,6,20)
        for x in (6,21):
            r(x,18,2,2,foot);r(x,17,2,1,top)
        ui('btn_'+name)
    for name,mid,edge in [('panel_inset','#20192e','#4e4566'),('panel_dark','#2c253f','#76698d'),
        ('tooltip','#2a243e','#c98949'),('panel_wood','#733348','#b85334'),('tab_off','#221d32','#463853'),('tab_on','#3c3459','#c57138'),
        ('card_common','#272137','#92869b'),('card_rare','#22223b','#44beee'),('card_epic','#2f1e3c','#ba63df'),
        ('card_legendary','#371d30','#ffb12c'),('skill_row','#25233b','#8179a6')]:
        new(32,32);plate(0,0,32,32,mid,edge)
        r(5,3,22,1,shade if name=='panel_inset' else edge)
        if name in ('panel_wood','panel_dark','tab_on'):
            if name=='panel_wood':
                r(4,5,24,2,'#a04b39');r(4,24,24,2,'#572439');rail(2,1,28);rail(2,26,28)
            if name=='tab_on':rail(2,0,28)
            for x in (5,26):
                for y in (6,25):gem(x,y)
        if name.startswith('card_') or name=='skill_row':
            for x in [5,26]:
                for y in [5,26]:gem(x,y,edge,coal)
        ui(name)
    new(32,32)
    for off,c in enumerate([ink,ink,'#935237','#dc8647','#ffe39e','#e2af72','#e9c689','#f6d9a0']):
        cut(off,off,32-2*off,32-2*off,c,max(1,6-off))
    for i in range(4):
        poly('#b87848',2,5,8,5,5,9,3,9);line(lit,3,5,7,5,5,7)
        im.paste(im.transpose(Image.Transpose.ROTATE_90))
    ui('panel_parchment')
    offers()
    new(16,16);cut(0,0,16,16,ink);cut(1,1,14,14,'#785772');cut(2,2,12,12,'#21182e');ui('bar_bg')
    new(16,16);cut(0,0,16,16,ink,5);cut(2,2,12,12,wine,4);cut(2,2,11,10,red,3);r(5,3,5,2,pink);r(4,5,2,2,lit);ui('badge_red')
    for name,c in [('victory','#a32c40'),('defeat','#444161')]:
        new(254,46)
        for x,sign in [(0,1),(253,-1)]:
            poly(ink,x,7,x+sign*32,7,x+sign*32,45,x,45,x+sign*9,25)
            poly(c,x+sign*4,9,x+sign*30,9,x+sign*30,42,x+sign*4,42,x+sign*12,25)
        plate(20,0,214,40,c,gold if name=='victory' else sky)
        for x in (30,223):
            for y in (9,29):gem(x,y)
        ui(name)

def offers():
    """Roguelike cards: paper, with the rarity in the column behind icon and price, on a tag and as 1 to 4 gems. 3 canvas units a pixel."""
    paper,paper_low,paper_lit='#f3dfb4','#d9bd8b','#fff3d2'
    for name,edge,c,low,hi in [('common','#8f8398','#7d748c','#5b5367','#aaa1b8'),('uncommon','#2f93d6','#2a86c8','#1c639a','#72cbf5'),
        ('rare','#9a45c8','#8c3fbe','#662a8f','#cf8cf2'),('legendary','#e88a1a','#e08a16','#ab5d0c','#ffd460')]:
        new(32,32);cut(0,0,32,32,ink,3);cut(2,2,28,28,edge);cut(4,4,24,24,paper)
        r(6,4,20,1,paper_lit);r(5,26,22,2,paper_low)
        for x in (5,26):
            for y in (5,26):gem(x,y,edge,coal)
        ui('offer_'+name)
        # Lies 4 pixels inside the frame and repeats the part of the studs it covers.
        new(32,32,c);r(0,0,32,1,hi);r(0,30,32,2,low);r(29,0,2,32,low);r(31,0,1,32,ink)
        for y in (1,30):gem(1,y,edge,coal)
        ui('offer_col_'+name)
        new(24,24);cut(0,0,24,24,ink,3);cut(1,1,22,22,low);cut(1,1,22,19,c);r(4,1,16,1,hi);ui('offer_tag_'+name)
        new(11,11);poly(ink,5,0,10,5,5,10,0,5);poly(low,5,1,9,5,5,9,1,5);poly(c,5,1,9,5,5,7,1,5);poly(hi,5,1,5,5,1,5);r(4,3,1,1,pearl)
        ui('offer_gem_'+name)
        new(32,32);cut(0,0,32,32,ink,3);cut(2,2,28,28,low);cut(2,2,28,26,c);r(5,2,22,1,hi);cut(4,4,24,24,'#20192e',1);ui('offer_tile_'+name)
    new(11,11);poly(ink,5,0,10,5,5,10,0,5);poly('#4e4566',5,1,9,5,5,9,1,5);poly('#2c253f',5,2,8,5,5,8,2,5);ui('offer_gem_none')

def slot():
    new(360,300,ink)
    for j in range(0,300,24):
        r(0,j,360,23,'#452037' if j%48 else '#51273b')
        r(0,j,360,1,'#723841');r(0,j+21,360,2,'#32172b')
        for i in range(12):
            r((j*7+i*71)%332,j+4+(i*7+j)%15,5+i*2,1,'#622e3b' if i%2 else '#371932')
    rail(0,0,360);rail(0,237,360)
    plate(5,217,350,21,'#2b1b2c','#793944')
    for x in [8,351]:
        for y in [10,209,235,281]:gem(x,y)
    put('Bg','bg_slot',im)
    new(190,190)
    plate(1,3,188,185,'#8b4138',bronze);plate(5,6,180,178,'#582437',gold)
    plate(14,14,162,162,'#231830','#d28342')
    for a in [10,179]:
        for b in [13,54,95,136,177]:gem(a,b)
    for b in [9,176]:rail(15,b,160)
    for a in range(20,170,50):
        for b in [20,70,120]:r(a,b,50,50,(0,0,0,0))
    plate(78,0,34,18,'#a64a31',gold)
    for k,c in enumerate([ink,amber,wine,red]):
        poly(c,95,1+k,104-k,8,95,16-k,86+k,8)
    r(92,5,4,2,pink);r(92,5,2,1,lit)
    ui('slot_frame')
    for n,edge,base,hi in [('','#bc7851','#eed4a4','#ffeabe'),('_hit',gold,'#ffdc5c',lit),('_bomb',red,'#df7257','#ffc179')]:
        new(48,48);cut(0,0,48,48,edge);cut(2,2,44,44,base)
        r(3,4,42,2,hi);r(3,6,1,35,hi);r(4,42,40,2,edge)
        ui('slot_cell'+n)
    for name,c in [('target',pink),('win',gold),('swap',mint)]:
        new(48,48)
        for i in range(4):
            line(ink,0,12,0,0,12,0,width=5);line(c,1,11,1,1,11,1,width=3);r(2,2,4,1,lit)
            im.paste(im.transpose(Image.Transpose.ROTATE_90))
        if name=='target':
            for a in [0,43]:
                r(a,23,5,2,red);r(23,a,2,5,red)
        ui('slot_'+name)
    for down in (False,True):
        new(44,110);plate(4,26,36,58,'#565271',gold);plate(13,31,18,47,ink,steel)
        y=86 if down else 1
        r(18,13 if not down else 54,8,42,steel);r(19,13 if not down else 54,2,42,ice)
        rail(7,52,30)
        for off,c in enumerate([ink,ink,wine,wine,red]):
            cut(9+off,y+off,26-2*off,23-2*off,c,7-off)
        r(15,y+5,10,4,pink);r(15,y+5,5,2,lit)
        ui('slot_lever_down' if down else 'slot_lever_up')
    new(24,20)
    poly(ink,1,5,8,5,8,1,16,1,16,5,23,5,12,19)
    poly(bronze,4,7,20,7,12,17);poly(gold,5,7,19,7,12,14)
    r(10,3,4,5,gold);r(6,7,12,2,lit);ui('slot_arrow')

if __name__=='__main__':
    sys.modules['build']=sys.modules[__name__]
    from symbols import symbols
    from scenery import scenery
    panels();slot();symbols();scenery()
    print({key:len(group) for key,group in sheets.items()})

