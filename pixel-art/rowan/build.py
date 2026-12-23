"""Rowan the Shield. Run python pixel-art/rowan/build.py to export all four forms."""
from pathlib import Path
import sys
from math import sin, cos, radians
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / '.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite

# Ramps run from shared shadows to top-left highlights.
ink, deep, slate, steel, ice, white = '#191528 #2c2b49 #505579 #8498ba #bfd9e8 #fff9e7'.split()
navy, blue, azure, sky = '#20356b #2855ac #3687e1 #78dcfa'.split()
wine, red, flame, rose = '#711f3c #c32b3c #f84e39 #fa9960'.split()
bark, russet, amber, gold, sun = '#51243a #994529 #db7828 #ffbf39 #ffeb86'.split()
tan, skin, cream = '#c45e42 #fa9960 #ffcf8a'.split()
iron = deep, slate, steel, ice, white
gilt = bark, russet, amber, gold, sun
ocean = deep, navy, blue, azure, sky
cloth = bark, wine, red, flame, rose
snow = slate, steel, ice, white, white
leather = ink, bark, russet, amber, skin
names = ['Squire', 'Iron Knight', 'Royal Guardian', 'Dawn Paladin']
W, H, X, Y = 160, 108, 88, 13

class Pen:
    """Local integer grid. Pairs are corners, four-tuples are quadratic bends."""
    def __init__(self, im, x=0, y=0, angle=0, sx=1, sy=1):
        self.im = im
        self.x, self.y = X+x, Y+y
        self.a, self.b = cos(radians(angle)), sin(radians(angle))
        self.sx, self.sy = sx, sy

    def xy(self, x, y):
        x, y = self.sx*x, self.sy*y
        return round(self.x+x*self.a-y*self.b), round(self.y+x*self.b+y*self.a)

    def path(self, coords):
        points = []
        i = 0
        while i < len(coords):
            if isinstance(coords[i], tuple):
                a,b,x,y = coords[i]
                u,v = prev
                for k in range(1,17):
                    t = k/16
                    s = 1-t
                    points.append(self.xy(u*s*s+2*a*s*t+x*t*t,v*s*s+2*b*s*t+y*t*t))
                i += 1
            else:
                x,y = coords[i:i+2]
                points.append(self.xy(x,y))
                i += 2
            prev = x,y
        return points

    def shape(self, color, *coords, edge=ink):
        self.mask = Image.new('L', self.im.size)
        ImageDraw.Draw(self.mask).polygon(self.path(coords), fill=255)
        if edge:
            self.im.paste(edge, mask=self.mask.filter(ImageFilter.MaxFilter(3)))
        self.im.paste(color, mask=self.mask)

    def shade(self, color, *coords):
        m = Image.new('L', self.im.size)
        ImageDraw.Draw(m).polygon(self.path(coords), fill=255)
        self.im.paste(color, mask=Image.composite(m, Image.new('L',m.size), self.mask))

    def line(self, color, *coords, w=1):
        ImageDraw.Draw(self.im).line(self.path(coords), fill=color, width=w)

    def dot(self, color, x, y, w=1, h=1):
        self.shape(color,x,y,x+w-1,y,x+w-1,y+h-1,x,y+h-1,edge=None)


def back(im,t):
    p=Pen(im)
    if t==1:
        p.shape(wine,2,44,(-18,42,-21,29),-24,35,-29,32,(-29,43,0,50))
        p.shade(red,-26,28,-9,40,0,46,-21,43,-34,29)
        p.shade(flame,-24,29,-17,38,0,44,-22,40)
        p.line(rose,-28,33,-26,35)
        return
    if t==2:
        p.shape(navy,6,41,(-24,37,-46,61),-39,66,-51,72,(-33,72,-30,79),-16,75,4,76)
        p.shade(blue,-10,39,-36,38,-52,65,-36,55,-23,53)
        p.shade(blue,-32,62,-50,73,-39,71,-30,74)
        p.line(azure,-31,47,-24,44,-17,42)
        return
    if t==3:
        p.shape(wine,7,38,(-9,32,-30,42),(-44,49,-62,43),-53,53,-58,56,
                -50,57,(-59,69,-51,79),(-45,72,-36,77),-39,82,-26,78,5,77)
        p.shade(red,5,37,-7,32,-39,37,-67,42,-52,52,(-30,49,-18,45),-32,69,-18,66)
        p.shade(flame,-5,36,-20,35,-40,46,-65,43,-52,48,-39,48,-22,42)
        p.shade(red,-54,48,-61,60,-43,54,-30,48)
        p.shade(red,-48,62,-56,76,-52,80,-49,74,-42,73)
        p.line(amber,-58,46,-54,50,-51,52,-54,54,-47,55)
        p.line(gold,-58,46,-54,50)
        p.line(amber,-53,70,-51,76,-46,74,-39,75)
        p.shade(red,-41,75,-24,64,-33,78,-39,82)
        p.line(amber,-36,80,-29,76,-24,75)
        return
    p.shape(slate,6,39,(-17,40,-50,58),-42,68,-49,79,(-36,74,-32,84),-18,77,2,77)
    p.shade(steel,-45,68,-43,71,-49,80,-32,77,-28,66)
    p.shade(ice,-46,76,-40,73,-32,75,-30,81)
    p.line(gold,-47,78,-42,77,-37,78,-33,81)
    for x,y,sx,sy in [(12,40,-.84,.92),(-7,44,1.08,1.08)]:
        p=Pen(im,x,y,sx=sx,sy=sy)
        # Primary feathers, wrapped around the shorter coverts
        p.shape(steel,0,5,-20,4,(-34,4,-45,-2),-33,-3,(-50,-4,-58,-15),-43,-15,
                (-56,-21,-62,-34),-43,-28,(-49,-38,-47,-48),
                (-38,-38,-19,-32),(-11,-29,-8,-18))
        p.shade(ice,-54,-54,-12,-33,-4,-19,-8,0,-22,0,-38,4,-46,0,-29,-3,
                -46,-7,-59,-15,-37,-13,-53,-20,-66,-37,-44,-28)
        p.shade(white,-52,-54,-17,-33,-7,-21,-12,-11,-31,-22,-43,-30)
        p.shade(white,-64,-36,-39,-27,-21,-15,(-48,-22,-64,-30))
        p.shade(white,-60,-16,-39,-14,-26,-8,-46,-10)
        p.shade(white,-46,-1,-28,-2,-20,2,-37,2)
        p.line(steel,-43,-28,-35,-22,-24,-17)
        p.line(steel,-43,-15,-32,-11,-21,-9)
        p.shape(steel,-4,4,-19,1,-28,-4,-21,-4,-35,-13,-24,-11,
                (-35,-17,-36,-23),-21,-17,-24,-25,(-14,-21,-10,-13),edge=slate)
        p.shade(ice,-34,-24,-18,-25,-7,-13,-4,0,-19,-3,-29,-12,-22,-8)
        p.shade(white,-35,-24,-19,-19,-27,-27,-15,-24,-10,-10,-23,-15)
        p.shade(white,-37,-13,-25,-12,-16,-6,-25,-8)
        p.shape(ice,-44,-29,-31,-23,-23,-20,-21,-16,-34,-21,edge=None)
        p.line(slate,-43,-28,-35,-22,-24,-17)
        p.shape(ice,-25,-26,-15,-19,-10,-12,-20,-16,edge=None)
        p.line(white,-23,-23,-21,-19,-18,-17,w=2)
        p.line(ice,-24,-25,-28,-19,w=2)

def legs(im,t):
    # The far knee is above the instep. The near foot pushes off to the left.
    k=[0,15,19,15,19][t]
    p=Pen(im,k,70)
    a=leather if t==1 else gilt if t==4 else iron
    b=ocean if t==3 else a
    p.shape(deep,-21,-4,-11,-11,3,-8,7,-2,4,8,-4,7,-8,3,-17,1)
    p.shade(slate,-13,-10,4,-7,6,-1,-8,-2)
    p.shape(a[0],-5,4,5,3,6,8,12,10,14,13,14,15,-5,15,-6,11)
    p.shade(a[1],-6,3,5,6,6,9,13,10,14,13,-1,13,-2,10,-5,10)
    p.shade(a[2],-5,6,4,6,5,9,-3,10)
    p.shade(a[2],5,10,11,10,13,12,3,12)
    p.shade(a[3],6,10,10,10,10,11,5,11)
    if t==1:
        p.shape(bark,-7,0,7,0,6,5,-5,7)
        p.shade(russet,-6,0,6,1,4,4,-6,5)
        p.line(amber,-5,3,-1,3)
    else:
        p.shape(b[1],-7,-1,-4,-6,4,-5,8,-1,6,5,1,7,-6,4)
        p.shade(b[2],-7,-2,-2,-7,5,-4,3,0,-5,3)
        p.shade(b[3],-4,-5,2,-6,0,-3,-6,0)
        p.line(gold if t>=3 else steel,-5,4,1,6,6,4)
    p=Pen(im,[0,-21,-27,-18,-25][t],78, 0)
    p.shape(deep,0,-6,11,-18,22,-12,18,-6,6,3,-5,3)
    p.shade(bark if t==1 else slate,0,-6,11,-18,18,-10,11,-6,4,-1)
    p.shape(a[0],-8,0,5,-1,4,4,11,7,13,9,13,12,-10,12,-11,9)
    p.shade(a[1],-9,-1,5,0,3,5,11,7,12,10,-9,10)
    p.shade(a[2],-9,3,4,0,2,4,-3,8,-10,8)
    p.shade(a[1],-4,8,0,5,3,5,0,9)
    p.shade(a[2],4,6,10,7,12,9,0,9)
    p.shade(a[3],-10,3,-5,3,-7,7,-10,7)
    p.shade(a[3],2,7,6,6,8,7,6,8,1,8)
    p.line(a[0],-9,10,-5,10)
    p.shape(b[0],-9,0,-5,-7,8,-5,6,0,4,5,-3,4)
    p.shade(b[2],-9,0,-6,-7,7,-6,2,1,0,3,-5,2)
    p.shade(b[3],-9,0,-6,-5,-2,-4,-5,1)
    if t>1:
        p.shape(a[1],-7,-4,-3,-10,3,-10,9,-6,6,0,0,2,-7,-1)
        p.shade(a[2],-7,0,-9,-9,1,-12,6,-8,0,-1)
        p.shade(a[3],-7,-4,-2,-11,3,-9,0,-6)
        p.line(a[4],-4,-8,-2,-9,1,-9)
        if t>=3:
            p.line(gold,-6,-2,0,1,5,-1,w=2)
    else:
        p.line(amber,-6,-3,2,-1,6,-1,w=2)

def body(im,t):
    y=[0,63,65,59,59][t]
    p=Pen(im,0,y)
    r=[None,ocean,iron,ocean,snow][t]
    a=gilt if t>=3 else iron
    # Shield arm
    p.shape(deep,5,-20,17,-21,26,-13,35,-19,38,-6,24,-4,11,-8)
    p.shade(a[1],14,-21,21,-20,25,-10,34,-13,29,-7,23,-5,12,-12)
    p.shade(a[2],14,-23,24,-16,20,-11,15,-13)
    p.shade(a[2],20,-7,26,-13,29,-8,26,-5)
    if t==2:
        p.shape(slate,11,-9,18,-11,22,-8,21,-3,15,-3)
    legs(im,t)
    # Split surcoat
    p.shape(r[0],-13,-2,5,0,-6,14,-14,14,-24,8)
    p.shade(r[2],-12,1,-4,4,-13,13,-24,8)
    p.shade(r[3],-16,1,-12,1,-20,11,-25,9)
    p.line(gold if t>=3 else r[1],-23,8,-14,14,-9,12,w=2)
    f=[None,ocean,ocean,snow,(navy,blue,azure,sky,white)][t]
    p.shape(f[0],-4,1,9,-2,16,10,5,15,-6,12)
    p.shade(f[1],1,3,10,0,15,10,5,16,-4,13)
    p.shade(f[2],5,3,9,1,15,10,6,15,3,13)
    p.shade(f[3],6,4,8,2,12,9,8,12)
    if t>=3:
        p.line(gold,-4,12,5,16,15,10,w=2)
    # Breastplate and belt
    p.shape(r[0],-15,-17,-3,-24,11,-23,19,-14,17,-9,11,-4,10,1,-11,2,-12,-6)
    p.shade(r[1],-12,-15,8,-21,20,-15,16,-8,5,-1,-10,-1)
    p.shade(r[2],-8,-18,12,-16,18,-14,15,-8,9,-7,-6,-11)
    p.shade(r[3],-7,-18,6,-14,10,-9,-3,-11)
    p.shade(r[2],-10,-7,6,-4,0,0,-10,0)
    p.line(r[0],-3,-8,7,-6,15,-8)
    p.shape(bark,-13,-5,0,-2,12,-4,11,1,1,4,-14,1)
    p.shade(russet,-13,-5,3,-2,3,1,-12,-2)
    p.shape(amber,-1,-3,5,-4,8,0,5,4,-1,3,-3,0)
    p.shade(gold,-3,-3,6,-4,3,1,-3,2)
    p.line(sun,-1,-2,3,-3)
    p.dot(bark,1,-1,4,3)
    p.dot(red if t>=3 else russet,2,-1,2,2)
    # Collar
    f=cloth if t in (1,3) else ocean
    p.shape(f[0],-13,-22,-4,-26,12,-23,16,-19,11,-13,3,-12,-11,-16)
    p.shade(f[1],-12,-24,16,-20,13,-15,4,-13,-12,-18)
    p.shade(f[2],-10,-25,14,-21,6,-16,-7,-17)
    p.shade(f[3],-9,-23,1,-19,8,-18,0,-17,-7,-19)
    if t==1:
        p.shape(wine,-6,-21,5,-16,15,-18,11,-12,4,-10,-4,-15)
        p.shade(red,-4,-21,4,-17,16,-18,8,-13,3,-13)
        p.line(flame,-2,-17,4,-15,9,-15)
    if t>=3:
        p.line(amber,-6,-18,5,-13,13,-15,w=2)
        p.line(sun,-4,-17,1,-15)
        p.shape(gold,3,-14,7,-17,11,-13,7,-8,edge=bark)
        p.dot(azure if t==4 else red,6,-15,3,5)
        p.dot(white,6,-15,2,2)
    # Flexed sword arm and cuff
    x,h,_,_=grip[t]
    p=Pen(im)
    a=leather if t==1 else iron
    p.shape(deep,-11,y-14,-17,y-16,-23,y-5,-28,h-4,x-2,h+1,x,h+6,
            -24,h+9,-17,h+7,-9,y-3)
    p.shade(cream if t==1 else slate,-26,h+8,-26,h-6,-15,y-13,-11,y-5,-19,h+6)
    p.shade(tan if t==1 else steel,-24,y,-19,y-8,-13,y-9,-17,y-2)
    p=Pen(im,x+10,h+2,38 if t==1 else -12)
    p.shape(a[0],-5,-6,4,-7,6,4,-1,7,-6,4)
    p.shade(a[2],-5,-6,3,-7,3,2,-5,4)
    p.line(a[3],-5,-5,2,-6,w=2)
    # Raised leading edge of the pauldron
    r=[None,ocean,iron,ocean,gilt][t]
    p=Pen(im,-12,y-15,-7, .82 if t==1 else 1, .79 if t==1 else 1)
    p.shape(r[0],-12,3,(-10,-11,1,-10),(9,-10,12,2),5,8,-5,8)
    p.shade(r[1],-13,2,-9,-10,3,-13,10,-7,8,1,3,5,-6,5)
    p.shade(r[2],-12,1,-10,-10,3,-13,7,-6,3,0,-7,4)
    p.shade(r[3],-11,-1,-8,-9,2,-10,3,-6,-3,-2)
    p.line(r[4],-7,-6,-4,-8,0,-8,w=2)
    b=gilt if t>=3 else r
    p.shape(b[1],-13,1,-5,4,4,4,10,0,12,3,6,8,-5,9,-13,5)
    p.shade(b[3],-13,1,0,4,12,0,8,4,2,6,-6,6,-14,3)
    p.line(b[4],-12,2,-6,4,-3,4)

grip=[None,(-30,52,48,36),(-33,61,31,47),(-35,57,-24,50),(-36,57,-12,51)]

def sword(im,t):
    x,y,ang,L=grip[t]
    p=Pen(im,x,y,ang)
    a=leather if t==1 else gilt
    b=leather if t==1 else gilt if t==4 else iron
    h=t+3
    # Long bevel and reflected edge
    p.shape(b[1],-L,0,-L+10,-h,-10,-h+1,-10,h-1,-L+10,h)
    p.shade(b[2],-L,0,-L+9,-h,-9,-h,-9,h-2,-L+11,h-2)
    p.shade(b[3],-L,0,-L+9,-h,-10,-h,-10,0)
    p.shade(b[4],-L,0,-L+9,-h,-16,-h,-L+12,-h+2)
    p.shade(b[4],-L+12,-h,-L+19,-h,-L+15,0,-L+21,0,-L+23,-h,-L+25,-h,
            -L+22,0,-L+8,0)
    p.line(b[3],-L+9,h-1,-16,h-2)
    if t==1:
        p.line(russet,-L+9,0,-15,1)
        p.line(cream,-L+10,-h,-L+4,-1)
    if t==3:
        p.shape(deep,-27,0,-12,-2,-9,0,-12,2,edge=None)
        p.line(sky,-19,0,-10,0)
    if t==4:
        p.shape(amber,-L+8,0,-21,-3,-18,-6,-10,-2,-10,2,-18,6,-21,3,edge=None)
        p.shape(white,-L+9,0,-22,-1,-18,-4,-17,-2,-12,0,-17,2,-18,4,-22,1,edge=None)
        p.line(white,-L+10,-h,-L+21,-h)
    # Crossguard and pommel
    p.shape(bark,-10,-2,11,-2,11,2,-10,2)
    p.line(russet,-9,-1,11,-1)
    p.shape(a[1],8,-2,11,-4,14,-1,14,2,11,4,8,2)
    p.shade(a[3],8,-3,13,-5,12,0,9,2)
    p.line(a[4],10,-2,11,-2)
    z=8+t
    p.shape(a[1],-16,-z,-12,-z,-7,-5,-7,5,-12,z,-16,z,-13,4,-13,-4)
    p.shade(a[2],-16,-z,-11,-z,-7,-4,-10,4,-14,z,-11,2,-13,-5)
    p.shade(a[3],-16,-z,-11,-z,-7,-3,-12,-3)
    p.line(a[4],-15,-z,-13,-z,-10,-z+4)
    p.line(a[3],-11,4,-14,z-1)
    if t>=3:
        jewel(p,-11,0,red if t==3 else blue,rose if t==3 else sky)
    # Thumb curls back over the top of the grip.
    p=Pen(im,x,y, [0,-14,-10,14,6][t])
    a=[None,(bark,tan,skin,cream,white),iron,gilt,gilt][t]
    p.shape(a[0],-7,-4,-4,-7,2,-7,6,-5,7,3,3,7,-4,6,-7,3)
    p.shade(a[1],-7,-4,-4,-7,5,-7,5,3,2,5,-6,4)
    p.shade(a[2],-7,-5,4,-7,3,1,-4,3,-7,1)
    p.shade(a[3],-7,-5,1,-8,1,-2,-5,0)
    p.line(a[0],-7,0,-4,0,-3,2)
    p.line(a[1],-6,3,-2,3)
    p.line(a[1],-4,-4,-2,-2,-2,0)
    p.line(a[4],-5,-4,-4,-5,-3,-5)
    p.shape(a[2],-1,-5,3,-8,6,-6,6,-2,3,0,2,-4,-1,-3,edge=a[0])
    p.line(a[3],0,-5,3,-7,5,-6,w=2)
    p.line(a[4],2,-6,3,-7)

def face(p,t):
    # The leading cheek, jutting chin and nose project past the far eye.
    p.shape(bark,-12,-8,13,-9,15,-4,15,7,13,13,10,15,1,15,-9,8)
    p.shade(tan,-10,-8,16,-8,16,8,12,14,4,14,-5,7)
    p.shade(skin,-5,-5,15,-6,15,7,12,12,5,12,-2,6)
    p.shade(cream,-1,1,8,2,7,6,2,7,-2,4)
    p.shade(cream,5,10,13,9,11,12,6,12)
    p.shade(cream,13,1,15,1,15,6,13,6)
    p.shape(tan,-5,-4,14,-6,14,0,9,3,1,0,0,3,edge=None)
    # Sight line
    p.shape(ink,0,-1,8,1,8,4,3,4,1,2,edge=None)
    p.dot(white,1,1,6,3)
    p.dot(ink,4,1,3,3)
    p.dot(blue if t<4 else sky,4,3,2)
    p.dot(white,11,1,4,3)
    p.dot(ink,13,1,2,3)
    p.dot(blue if t<4 else sky,13,3)
    p.shape(ink,-2,-3,1,-4,8,-1,9,1,7,1,0,-1,edge=None)
    p.line(skin,0,0,3,0)
    p.shape(ink,11,0,15,-3,16,-2,15,0,11,1,edge=None)
    p.shape(bark,10,2,14,5,13,6,10,6,edge=None)
    p.shape(skin,9,1,13,4,12,5,9,5,edge=None)
    p.line(cream,10,2,12,4)
    if t in (1,4):
        p.shape(bark,2,6,5,8,12,8,8,10,5,10,3,9,edge=None)
        p.line(white,4,8,6,9,9,9)
        p.line(bark,6,10,9,10)
    else:
        p.line(bark,4,9 if t==2 else 8,6,9,12,9)
        p.line(tan,7,10,10,10)

def plume(p,t):
    if t==1:
        p.shape(wine,-3,-16,(-16,-32,-32,-14),-25,-16,-27,-12,(-17,-17,-11,-10))
        p.shade(flame,-4,-19,(-20,-31,-34,-13),(-19,-22,-12,-15))
        p.line(rose,-24,-19,-20,-21,-16,-21)
        return
    if t==2:
        p.shape(navy,4,-18,(-2,-32,-18,-27),(-27,-24,-35,-24),-28,-20,
                (-31,-17,-36,-14),(-24,-14,-19,-18),-23,-10,(-11,-19,-4,-14))
        p.shade(blue,3,-19,(-3,-33,-23,-29),-39,-24,-25,-21,-32,-16,
                (-16,-23,-7,-22),-19,-15,-7,-18)
        p.shade(azure,2,-20,(-11,-38,-31,-24),-17,-23,-24,-20,(-4,-27,2,-20))
        p.line(sky,-22,-25,-15,-27,-10,-27)
    else:
        p.shape(wine,5,-17,(0,-39,-25,-32),(-38,-27,-48,-29),-40,-23,-34,-22,
                (-38,-17,-49,-13),(-40,-11,-32,-14),(-34,-9,-40,-5),
                (-27,-5,-20,-13),-23,-6,(-14,-16,-6,-14))
        p.shade(red,5,-20,(-6,-40,-36,-35),-51,-31,-35,-23,-27,-24,-43,-15,
                (-24,-17,-18,-22),-31,-10,(-14,-22,-1,-19))
        p.shade(flame,3,-21,(-13,-42,-48,-29),-36,-26,(-20,-28,-17,-30),-30,-24,
                (-9,-31,3,-21))
        p.shade(flame,-10,-26,-24,-24,-35,-18,-22,-21)
        p.line(rose,-33,-29,-22,-32,-15,-32)
        p.line(rose,-36,-29,-34,-29)
    p.shape(russet,-8,-18,-5,-23,1,-25,5,-20)
    p.shade(gold,-5,-22,0,-25,1,-19,-4,-18)

def head(im,t):
    p=Pen(im,[0,8,10,3,5][t],[0,32,32,25,23][t])
    if t<4:
        plume(p,t)
    if t in (2,3):
        p.shape(deep,-14,10,-15,-8,12,-13,18,-4,18,6,15,10,12,4,3,11)
    else:
        p.shape(russet,-10,10,-20,5,-15,4,-21,-3,-12,-11,12,-13,18,-7,17,3,13,5)
    face(p,t)
    if t in (1,4):
        p.shape(russet,-2,6,-6,3,-8,10,-15,7,-12,4,-18,3,-14,0,-19,-7,-12,-14,
                -4,-11,8,-14,16,-10,17,-4,12,-6,10,-3,7,-6,3,-4,4,-8,-3,-3)
        p.shade(amber,-18,-8,11,-13,18,-5,10,-8,9,-5,6,-7,0,-6,-4,1,-6,-4,
                -10,2,-10,-1,-17,1,-14,-2)
        p.shade(gold,-18,-8,12,-11,9,-7,0,-8,-5,-4,-5,-7,-13,-2,-11,-6)
        p.shape(tan,-7,2,-9,1,-11,2,-10,6,-6,7,edge=bark)
        p.line(cream,-10,4,-10,2,-8,2)
        p.dot(bark,-8,4,2,2)
        p.shape(amber,-7,-4,-2,-7,-3,0,-1,6,-5,4,edge=bark)
        p.line(gold,-6,-4,-5,1)
    if t==1:
        p.shape(slate,-16,-7,(-14,-22,0,-22),(13,-22,16,-7))
        p.shade(steel,-15,-10,-14,-21,5,-25,14,-12,6,-12,-8,-10)
        p.shade(ice,-14,-12,-12,-20,4,-24,0,-19,-1,-14)
        p.shade(white,-13,-14,-6,-21,0,-21,-6,-16)
        p.line(deep,4,-21,7,-16,8,-10)
        p.line(ice,3,-21,6,-16,7,-10)
        p.shape(deep,-22,-3,-18,-8,(-1,-14,18,-9),22,-5,(5,-8,-22,-3))
        p.shade(steel,-23,-4,-19,-9,11,-13,20,-8,3,-9,-16,-5)
        p.line(white,-18,-8,-10,-10,-3,-10)
        p.dot(gold,-13,-7,2,2)
    elif t in (2,3):
        p.shape(slate,-15,10,-17,-3,(-18,-20,-1,-21),(15,-22,18,-6),18,1,15,-6,
                10,-4,1,-7,-6,-5,-5,1,-2,7,-9,12)
        p.shade(steel,-17,6,-18,-21,11,-23,18,-10,10,-12,-10,-7,-11,1,-8,7)
        p.shade(ice,-16,-3,-16,-19,7,-24,11,-15,3,-14,-8,-11)
        p.shade(white,-14,-8,-10,-19,3,-22,-5,-15,-6,-12)
        p.shade(deep,-15,12,-11,7,-8,7,-11,-5,0,-13,19,-7,20,9,-2,12)
        p.shade(steel,-9,1,-6,-1,-2,7,-7,10)
        p.shade(ice,-7,2,-2,6,-5,7)
        p.shape(russet,2,-21,6,-21,(11,-17,12,-7),8,-6,(7,-16,2,-21),edge=bark)
        p.shade(gold,2,-22,5,-22,10,-13,10,-7,6,-8)
        p.line(sun,3,-21,6,-17,8,-12)
        r=gilt if t==3 else iron
        p.shape(r[1],-16,-2,-12,-9,(0,-15,10,-9),16,-11,19,-6,16,-7,10,-3,1,-7,-7,-5,-11,-1)
        p.shade(r[3],-19,-3,-10,-12,6,-16,11,-9,19,-12,18,-9,10,-6,1,-9,-8,-7)
        p.line(r[4],-12,-8,-6,-10,0,-11,4,-11)
        p.shape(russet,-14,0,-12,-3,-9,-3,-7,0,-9,3,-12,3)
        p.dot(gold,-12,-2,4,4)
        p.dot(sun,-12,-2,2,2)
        if t==3:
            jewel(p,10,-9,blue,sky)
    else:
        p.shape(russet,-10,0,-20,-3,-16,-5,-25,-10,-16,-10,-22,-19,-10,-16,
                (-13,-20,-10,-25),(-6,-20,3,-22),(16,-26,19,-14),15,-17,17,-8,
                10,-11,5,-6,4,-11,-5,-5)
        p.shade(amber,-13,0,-24,-4,-16,-5,-23,-11,-12,-9,-24,-20,-12,-17,
                -6,-17,-11,-25,13,-25,19,-15,11,-18,15,-11,6,-14,6,-10,-8,-7)
        p.shade(gold,-23,-20,-9,-16,-14,-26,17,-26,20,-16,12,-19,3,-15,5,-18,-9,-12)
        p.shade(sun,-11,-25,12,-23,-4,-18)
        p.shape(amber,-10,-5,-19,-14,-8,-11,4,-15,11,-18,16,-15,18,-10,
                12,-11,8,-6,1,-11,-5,-9,edge=bark)
        p.shade(sun,-18,-14,-9,-12,11,-19,17,-15,17,-13,11,-15,7,-10,2,-13,-9,-9)
        jewel(p,10,-13,azure,sky)

def jewel(p,x,y,base,light):
    p.shape(gold,x-5,y,x,y-6,x+4,y,x,y+6,edge=bark)
    p.shape(base,x-3,y,x,y-4,x+2,y,x,y+4,edge=None)
    p.line(light,x-2,y,x,y-2,x,y+2,w=2)
    p.dot(white,x-1,y-2,2,2)

def shield(im,t):
    p=Pen(im,[0,37,45,42,45][t],[0,58,57,55,52][t],[0,12,12,3,3][t],
          [0,1,1,1.1,1.2][t],[0,1,1,1.09,1.2][t])
    if t==1:
        # A turned wooden buckler with a thick iron rim
        def oval(x,w,h,color,edge):
            p.shape(color,x-w,0,(x-w,-h*.78,x-w*.56,-h*.91),(x,-h*1.16,x+w*.56,-h*.91),
                    (x+w,-h*.78,x+w,0),(x+w,h*.78,x+w*.56,h*.91),
                    (x,h*1.16,x-w*.56,h*.91),(x-w,h*.78,x-w,0),edge=edge)
        oval(-2,14,17,deep,ink)
        p.shade(slate,-20,-15,1,-20,-8,0,-21,4)
        oval(1,13,17,slate,ink)
        p.shade(steel,-15,-19,19,-19,11,-1,-13,9)
        p.shade(ice,-13,-18,17,-20,10,-11,-15,2)
        p.shade(white,-12,-18,4,-19,-13,-1)
        oval(1,10,14,russet,bark)
        p.shade(amber,-13,-18,14,-16,7,-4,-10,7)
        p.shade(skin,-9,-17,8,-15,-4,-5,-12,-1)
        p.shade(bark,-3,-16,-2,16,-4,16,-4,-16)
        p.shade(bark,4,-16,6,16,4,16)
        p.shade(amber,-1,4,1,7,1,11,-1,12)
        oval(2,5,7,slate,ink)
        p.shade(steel,-6,-9,8,-7,5,0,-1,4)
        p.shade(ice,-6,-9,6,-8,2,-2,-4,0)
        p.line(white,-1,-4,1,-5,3,-5)
        return
    a=iron if t==2 else gilt
    p.shape(a[0],-18,-15,-13,-18,2,-21,16,-16,14,4,1,23,-5,21,(-18,12,-18,-1))
    p.shade(a[1],-18,-16,-10,-20,-9,18,-19,4)
    p.shade(a[2],-19,-16,-12,-19,-13,-1,-19,0)
    p.shape(a[2],-14,-16,2,-21,16,-16,16,-3,(16,11,1,23),(-14,13,-14,0))
    p.shade(a[1],2,-20,17,-16,17,17,1,25)
    p.shade(a[3],-16,-19,2,-23,19,-17,17,-12,3,-14,-15,5)
    p.shade(a[4],-18,-20,4,-23,1,-19,-16,-12)
    p.shade(a[3],17,-8,17,12,3,22,0,20)
    p.shade(a[4],17,-6,17,2,10,13)
    p.shade(a[3],-11,0,2,18,1,24,-12,10)
    p.shade(a[4],-14,5,-4,14,0,20,-7,15)
    if t==4:
        field=navy,blue,azure,sky,white
    else:
        field=ocean
    p.shape(field[1],-10,-13,2,-17,12,-13,12,-2,(12,8,1,17),(-10,8,-10,-1),edge=a[0])
    p.shade(field[2],-11,-14,14,-20,13,-6,2,0,1,17,-12,8)
    p.shade(field[3],-12,-14,2,-19,1,1,-12,10)
    p.shade(field[4],-10,-14,2,-18,-11,-4)
    p.shade(field[0],3,8,12,0,5,15,1,17)
    if t==2:
        p.shape(ice,-10,-6,0,-7,0,-16,4,-16,4,-7,12,-6,12,-1,4,-2,4,13,1,16,-1,13,0,-2,-10,-1,edge=None)
        p.shade(white,-11,-16,2,-18,2,6,-11,1)
    if t==3:
        # Three-point royal crown
        p.shape(russet,-8,-7,-3,-3,2,-10,6,-3,10,-7,8,3,2,6,-5,4,edge=bark)
        p.shade(gold,-9,-8,-2,-4,2,-11,6,-4,11,-9,8,0,2,2,-6,1)
        p.shade(sun,-7,-8,-1,-3,2,-11,2,-2,-5,0)
        p.line(gold,-4,3,2,4,7,2)
        p.shape(gold,-1,9,2,6,5,9,2,12,edge=bark)
        p.dot(sun,1,8,2,2)
    if t==4:
        p.shape(amber,2,-16,5,-8,10,-10,8,-5,13,-2,8,0,10,5,5,4,1,16,-2,4,-7,6,
                -5,1,-11,-2,-5,-5,-7,-10,-2,-8,edge=bark)
        p.shade(gold,-11,-11,4,-16,14,-10,2,2,-9,9)
        p.shade(sun,-12,-10,3,-17,-1,-4,-11,0)
        p.shape(sun,-5,-2,-3,-7,2,-9,7,-6,8,-1,5,4,0,5,-4,2,edge=russet)
        p.shade(white,-4,-7,6,-9,3,0,-5,2)
        p.line(white,1,-12,1,-8)

def render(t):
    im=Image.new('RGBA',(W,H))
    for fn in (back,body,sword,head,shield):
        fn(im,t)
    # Close single-pixel seams between the overlapping outlines.
    seams = {1:[(-20,65),(-19,64),(-18,63),(-16,61),(24,42),(24,43)],
             2:[(-13,18),(-8,21),(25,63),(26,64)],4:[(-11,32)]}
    p=Pen(im)
    for x,y in seams.get(t,[]):
        p.dot(ink,x,y)
    # Each form has its own 16-color bank.
    merge = {1:{tan:russet, wine:bark, sun:cream, sky:ice, navy:deep},
             2:{sun:cream, sky:ice},
             3:{tan:russet, wine:bark, cream:sun, sky:ice, navy:deep},
             4:{tan:russet, red:azure, navy:deep}}
    s=Sprite(W,H)
    s.frames[0].cels['main']=im
    for a,b in merge[t].items():
        s.replace(a,b)
    return s.composite()

def gallery(heroes):
    # Preview only. The sprites themselves have transparent backgrounds.
    w,h=1920,606
    pic=Image.new('RGB',(w,h),'#202036')
    d=ImageDraw.Draw(pic)
    base=457
    for y in range(h):
        f=max(0,1-((y-307)/255)**2)
        d.line((0,y,w,y),fill=(31+int(28*f),32+int(31*f),51+int(36*f)))
    def label(x,y,text,font,size,color):
        face=ImageFont.truetype(font,size)
        d.text((x,y),text,font=face,fill=color,anchor='mm')
    def lozenge(x,y,r,c):
        d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill=c)
    ivory='#fff0cf'
    brass='#eaba6c'
    line='#866751'
    label(w//2,60,'Rowan the Shield','georgiab.ttf',52,ivory)
    for sign in (-1,1):
        d.line((960+sign*280,64,960+sign*485,64),fill=line,width=2)
        lozenge(960+sign*278,64,6,brass)
    for i,im in enumerate(heroes):
        cx=[216,651,1136,1631][i]
        top=base-105*3
        left=cx-[87,83,78,78][i]*3
        mid=left+X*3
        r=106+i*6
        d.ellipse((mid-r,base-17,mid+r,base+9),fill='#282738')
        d.ellipse((mid-r+12,base-11,mid+r-12,base+4),fill='#1c1b2d')
        big=im.resize((W*3,H*3),0)
        pic.paste(big,(left,top),big)
        y=506
        d.line((cx-92,y,cx-30,y),fill=line,width=2)
        d.line((cx+30,y,cx+92,y),fill=line,width=2)
        for x in [cx-93,cx+93]:
            lozenge(x,y,4,brass)
        label(cx,y,['I','II','III','IV'][i],'georgiab.ttf',21,brass)
        label(cx,548,names[i],'georgiab.ttf',32,ivory)
    pic.save(OUT/'rowan.png')

    # Optional design review against the earlier battle-idle study.
    prior=ROOT/'Concept/JRPG16_v02_pose/sprites'
    originals=[prior/f'hero_knight_f{i}.png' for i in range(1,5)]
    if not all(file.exists() for file in originals):
        return
    pic=Image.new('RGB',(1580,698),'#252638')
    d=ImageDraw.Draw(pic)
    d.rectangle((0,315,1580,612),fill='#dcd6c7')
    label(107,166,'Previous','georgiab.ttf',25,ivory)
    label(107,462,'Redesign','georgiab.ttf',25,ink)
    for i,file in enumerate(originals):
        cx=365+i*340
        for tile,floor in [(Image.open(file).convert('RGBA'),263),(heroes[i],561)]:
            tile=tile.crop(tile.getbbox())
            big=tile.resize((tile.width*2,tile.height*2),0)
            pic.paste(big,(cx-tile.width,floor-big.height),big)
        label(cx,654,names[i],'georgiab.ttf',24,ivory)
    pic.save(OUT/'rowan_compare.png')

def main():
    (OUT/'sprites').mkdir(exist_ok=True)
    strip=Image.new('RGBA',(W*4,H))
    heroes=[]
    for t in range(1,5):
        im=render(t)
        s=Sprite(W,H)
        s.frames[0].cels['main']=im
        info=s.stats(False)
        print(names[t-1],im.getbbox(),info['colors_used'],'colors')
        assert info['colors_used']<=16 and not info['near_duplicate_colors']
        assert not info['semi_alpha_px'] and not info['isolated_px']
        x,y,r,b=im.getbbox()
        assert x>0 and y>0 and r<W and b<H and b==105
        s.save_png(str(OUT/'sprites'/f'hero_knight_f{t}.png'))
        strip.paste(im,((t-1)*W,0))
        heroes.append(im)
    s=Sprite(strip.width,H)
    s.frames[0].cels['main']=strip
    s.save_png(str(OUT/'rowan_1x.png'))
    s.save_png(str(OUT/'rowan_4x.png'),scale=4)
    s.save_silhouette(str(OUT/'sil.png'),scale=2)
    gallery(heroes)

if __name__=='__main__':
    main()
