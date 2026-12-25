"""March terrain atlases. Rows 0..767 loop in depth. Three 96px prop cells follow."""
from pathlib import Path
from math import sin,tau
from random import Random
from PIL import Image,ImageDraw
from scenery import colors,mix

target=Path(__file__).resolve().parents[2]/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/Home/March'
target.mkdir(exist_ok=True)
for i,name in enumerate('meadow mire desert redrock darkwood hideout fortress'.split()):
 sky,hz,far,near,hill,grass,shade,road,edge,d,m,l,accent=['#'+x for x in colors[i].split()]
 rng=Random(i+31)
 im=Image.new('RGBA',(384,864))
 dr=ImageDraw.Draw(im)
 def box(x,y,w,h,c):dr.rectangle((x,y,x+w-1,y+h-1),c)
 def oval(x,y,w,h,c):dr.ellipse((x-w,y-h,x+w,y+h),c)
 box(0,0,384,768,grass)
 for j in range(700):
  oval(rng.randrange(384),rng.randrange(760),rng.randrange(4,20),rng.randrange(1,7),mix(grass,shade if j%2 else hz,.33))
 for y in range(768):
  a=tau*y/768
  def bank(side):
   return round(192+side*(91+6*sin(6*a+side)+3*sin(13*a)+1.5*sin(29*a+side))+6*sin(a*4))
  x,r=bank(-1),bank(1)
  for k,col in [(-6,mix(grass,shade,.55)),(-3,shade),(-1,mix(edge,d,.36)),(1,edge),(5,mix(edge,road,.5)),(8,road)]:
   box(x+k,y,r-x-2*k,1,col)
  if rng.random()<.8:
   u=rng.randrange(x+11,r-18)
   box(u,y,rng.randrange(2,8),1,mix(road,edge if y%2 else '#ffffff',.54))
   if y%6==0:box(u+2,y+1,3,1,mix(road,edge,.9))
 for x,w in [(48,24),(144,13),(240,12)]:oval(x,852,w,4,'#2d163c55')
 bark=mix(d,m,.5)
 dark=mix(shade,d,.38);leaf=mix(grass,shade,.46);light=mix(grass,hz,.52)
 box(44,801,9,52,bark);box(45,801,4,50,m)
 if i in (0,5):
  for x,y,w in [(34,822,16),(60,818,18),(48,804,20)]:
   oval(x,y,w,w,dark);oval(x,y-4,w-1,w-3,leaf);oval(x-4,y-9,w-7,w-9,light)
   for a in (0,6,-7):box(x+a,y+3-a//2,3,3,accent)
 elif i==1:
  box(45,804,6,46,'#ad98ce')
  for x,y,w in [(48,803,28),(35,830,14)]:
   oval(x,y,w,w//2,dark);oval(x,y-4,w-1,w//2,accent);oval(x,y+1,w,4,'#5881a3')
   oval(x-4,y-10,4,2,'#e0fff9');oval(x+8,y-6,2,2,hz)
 elif i==2:
  for x,y,w,h in [(41,792,15,60),(25,812,10,21),(61,805,10,20),(31,824,15,9),(54,816,12,9)]:
   box(x,y,w,h,'#28605c');box(x+2,y+1,w-4,h-3,'#519963');box(x+2,y+2,2,h-5,'#bfd569')
  oval(49,791,6,4,'#e74649');box(48,787,3,4,hz)
 else:
  for j in range(3):
   for a in range(12):
    w=round((26-j*4)*(12-a)/12);y=839-j*17-a*3
    box(48-w,y,w*2,3,dark if a<2 else shade)
    if a>1:box(48-w,y,round(1.5*w),3,leaf if a<6 else grass)
    if a>3:box(48-w,y,w,3,light)
 for x,y,w in [(139,847,9),(149,849,8),(145,842,7)]:
  oval(x,y,w,6,dark);oval(x,y-2,w-1,5,leaf);oval(x-2,y-4,4,2,light)
 if i in (0,1,5):
  for x,y in [(137,843),(145,839),(150,846)]:box(x,y,3,3,accent)
 oval(240,848,12,6,d);oval(239,846,10,6,m);oval(236,844,6,3,l)
 if i in (4,6):oval(239,842,8,3,'#eff6ff')
 im.save(target/f'bg_{name}.png')

