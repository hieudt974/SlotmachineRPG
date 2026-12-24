"""Home scenery on a 270 x 480 grid. Distant silhouettes share one vanishing point."""
from PIL import Image,ImageDraw
from math import sin,pi
from random import Random
# sky, horizon, distant & near ridges, hill, verge, shade, trail, shoulder, landmark shadow/mid/light, accent
colors=[
'60bbec fef8c9 97cec5 65afa3 8dc672 a1d570 60ad65 ffe1a0 e8ba77 604252 995454 ce7756 ee4056',
'5753a7 ffaacc 9982c1 756fb0 578996 55878b 426878 d4b5dd a785c2 443668 8356a1 c486df 72ffef',
'61c8e9 fff0bc e8b681 d99868 efb264 f5c777 e5aa60 ffe2a2 f1bf7c 98525a d77b4a ffc15d 32aaa4',
'64bcec fff2ce b0afd0 d58474 df9464 9abe69 779c60 ffdaa0 eeb37a 49405b 78556a a9756f ff5543',
'243370 a4caef 737fc1 5267a2 728fbe 9dbfe0 7fa2ce d8edff b8d5f2 3a4476 5b70a3 a7cdf4 99f5ff',
'c77caa ffe19c d28271 b35e58 c86a43 e99d51 cf7640 ffce87 e7a267 66364a 955051 d87b46 ffca56',
'609cdc ffecce a4b3d2 8298ba a3bccc b8d7d8 92bdd0 fff0cf e2d3bd 515983 948cb2 ffe4c1 3c6bda']
def mix(a,b,t):
 return '#'+''.join('%02x'%round(int(a[j:j+2],16)*(1-t)+int(b[j:j+2],16)*t) for j in (1,3,5))
def landscape(i):
 sky,hz,far,near,hill,grass,shade,road,edge,d,m,l,accent=['#'+s for s in colors[i].split()]
 im=Image.new('RGB',(270,480),grass);dr=ImageDraw.Draw(im);rng=Random(i+54)
 def box(x,y,w,h,c):dr.rectangle((x,y,x+w-1,y+h-1),c)
 def oval(x,y,w,h,c):dr.ellipse((x-w,y-h,x+w,y+h),c)
 def poly(c,*points):dr.polygon(points,fill=c)
 for y in range(184):box(0,y,270,1,mix(sky,hz,min(1,(y//6*6)/175)**1.5))
 for x,y in [(35,117),(225,98),(68,67),(202,137)]:
  col=mix(hz,'#ffffff',.4)
  for dx,dy,w in [(-15,0,9),(-4,-3,10),(6,-1,7),(16,1,6)]:
   oval(x+dx,y+dy,w,w//2,col)
  box(x-26,y+1,54,2,col)
 if i in (1,4,5):
  oval(194,123,13,13,'#fff1bb')
  if i==4:oval(199,119,12,12,mix(sky,hz,.54))
  if i!=5:
   for _ in range(20):box(rng.randrange(270),rng.randrange(40,130),1,1,'#fff8d9')
 for j,color in enumerate([far,near]):
  for x in range(-15,315,36):
   y=rng.randint(126,149)+j*22
   if i in (2,5,1):oval(x,y+52,70,47,color)
   elif i==3:
    poly(color,(x-30,205),(x-13,y+22),(x-10,y+20),(x-8,y),(x+8,y),(x+10,y+17),(x+14,y+17),(x+29,205))
    box(x-8,y,15,3,mix(color,hz,.34))
   else:
    poly(color,(x-52,207),(x,y),(x+56,207))
    if i in (4,6):poly(mix(color,'#ffffff',.57),(x-8,y+10),(x,y),(x+9,y+10),(x+2,y+7),(x,y+9),(x-3,y+6))
 box(0,184,270,80,near)
 oval(136,235,144,62,hill)
 def arch(x,y,w,h):
  for r,c in [(w+3,d),(w,l),(w-2,'#ffac60'),(w-4,'#fff3a8')]:
   oval(x,y-h+r//3,r,r,c);box(x-r,y-h+r//3,2*r+1,h-r//3+1,c)
 def flag(x,y):
  box(x,y,2,16,d);poly(accent,(x+2,y),(x+15,y+3),(x+10,y+6),(x+12,y+8),(x+2,y+7))
 if i in (0,1):
  poly(d,(99,177),(121,165),(126,145),(111,131),(136,141),(161,128),(145,149),(150,168),(173,177))
  poly(m,(112,176),(125,165),(129,135),(141,141),(146,166),(160,176))
  leaf=['#327c65','#774699'][i];sun=['#79c655','#d68ae6'][i]
  for x,y,w in [(104,143,19),(119,134,21),(159,138,24),(139,126,23),(140,145,22)]:
   oval(x,y,w,14,leaf);oval(x,y-5,w-1,12,mix(leaf,sun,.56));oval(x-3,y-9,w-6,9,sun)
   if i:
    for a in (-13,-5,6,12):
     length=rng.randint(5,18);box(x+a,y+4,4,length,mix(leaf,sun,.6));box(x+a,y+length+4,2,3,accent)
   else:
    for a in (-10,6):
     oval(x+a,y+3,3,3,accent);box(x+a-1,y+1,2,2,'#ffba94')
  arch(135,177,8,12)
 elif i==2:
  poly(m,(82,177),(132,113),(141,113),(185,177))
  poly(l,(82,177),(132,113),(141,113),(148,177))
  for j in range(6):box(126-j*6,119+j*10,18+j*11,3,m)
  for x in (102,168):
   box(x-3,149,7,29,d);box(x-3,149,4,29,l);poly(l,(x-3,149),(x,142),(x+3,149));box(x-3,154,7,3,accent)
  box(121,150,29,27,d);box(118,148,35,4,l);oval(135,148,4,4,accent);arch(135,177,8,13)
 elif i==4:
  poly(d,(79,178),(100,146),(103,118),(121,133),(150,133),(168,118),(169,147),(191,178))
  poly(m,(88,178),(105,148),(107,131),(123,141),(135,136),(148,141),(164,131),(165,148),(182,178))
  for s in (-1,1):
   poly(l,(135+s*24,143),(135+s*8,149),(135+s*12,154),(135+s*20,153))
   box(132+s*15,149,6,3,accent)
   poly(l,(135+s*19,159),(135+s*12,157),(135+s*15,170))
  arch(135,177,8,12)
 else:
  for x in range(92,180,6):
   y=151+(x%4)
   box(x,y,6,26,d);box(x,y,4,25,m)
   if i==5:poly(m,(x,y),(x+2,y-6),(x+4,y))
  for x,y,w in [(100,139,17),(170,139,17),(135,127,29)]:
   box(x-w//2,y,w,178-y,d);box(x-w//2,y,w*2//3,176-y,l if i==6 else m)
   box(x-w//2-2,y,w+4,5,l);box(x-w//2-1,y+5,w+2,2,d)
   if i==5:poly(d,(x-w//2-5,y),(x,y-11),(x+w//2+5,y))
   else:
    for a in range(x-w//2-2,x+w//2,7):box(a,y-4,5,5,l)
   if x!=135:
    flag(x,y-19);box(x-3,y+7,7,15,accent);poly(accent,(x-3,y+22),(x,y+26),(x+3,y+22))
  if i==6:
   poly('#ffbd46',(122,126),(120,111),(129,117),(135,105),(141,117),(150,111),(148,126))
   oval(135,119,3,4,accent)
  if i==3:
   for s in (-1,1):poly('#ffe1ac',(135+s*13,174),(135+s*23,161),(135+s*25,143),(135+s*29,162),(135+s*22,174))
  arch(135,177,9,15)
 # Small landmarks read at phone size without a busy skyline.
 warm='#ffda83'
 for sign in (-1,1):
  def side(a):return 135+sign*a
  if i in (0,1):
   for a,y in [(34,143),(19,135),(9,126),(25,129),(6,143)]:
    x=side(a);tone=mix(sun,leaf,.27)
    for dx,dy,r in [(-6,0,5),(1,-3,6),(6,0,4)]:
     oval(x+dx,y+dy,r,r-1,tone)
     box(x+dx-2,y+dy-r+1,4,2,mix(sun,hz,.36))
    if i==0:
     oval(x,y,2,2,accent);box(x-1,y-1,2,1,warm)
   for a,y in [(31,166),(19,158)]:
    x=side(a);box(x,147,1,y-147,d)
    box(x-2,y-3,5,6,warm);box(x-1,y-2,3,4,'#fffacf')
    box(x-3,y-4,7,1,d);box(x-1,y+3,3,1,d)
  elif i==2:
   for n in range(4):
    x=side(12+n*5);y=129+n*10
    box(x-2,y+3,5,1,d);box(x-1,y+4,3,2,warm)
   box(side(33)-2,159,4,8,m);box(side(33)-1,161,2,4,d)
   box(side(10)-1,155,3,19,l)
  elif i==4:
   poly(mix(m,l,.55),(side(19),140),(side(25),130),(side(25),145))
   poly(m,(side(19),140),(side(24),135),(side(23),143))
   poly(l,(side(25),154),(side(34),169),(side(21),164),(side(29),166))
   box(side(15)-2,149,5,2,'#ecffff')
   poly(d,(side(7),153),(135,156),(135,151))
  else:
   trim=mix(l,'#fff3c6',.5)
   for x,y in [(side(35),139),(side(7),127)]:
    box(x-6,y+1,13,1,trim)
    for n in (-3,2):
     box(x+n,y+7,3,7,d);box(x+n+1,y+8,1,4,warm)
    for n in range(3):box(x-5+n*4,y+4,2,2,d)
   x=side(35)
   box(x-3,154,7,9,accent);box(x-1,156,3,4,warm)
   box(x-6,168,12,2,mix(d,m,.6))
   box(side(14),134,1,30,trim)
   if i==5:
    poly(m,(side(17),124),(135,116),(135,124))
    for n in range(5):box(side(18+n*3),154,1,22,d)
   else:
    box(side(10)-1,150,3,5,trim)
    box(side(10)-1,162,3,2,trim)
    box(side(10)-1,169,3,2,trim)
  for n in range(3):
   box(side(10)-2,177+n*2,6,1,mix(hill,d,.37))
 if i!=4:
  oval(135,150,4,4,d);oval(135,150,3,3,warm);box(134,148,3,4,accent)
 # Shadow bands and light along the ridge.
 for j in range(3):
  y=183+j*10
  for sign in (-1,1):
   x=135+sign*(43+j*9)
   oval(x,y,20+j*4,3+j,mix(hill,near,.27))
   box(x-6,y-3,11,1,mix(hill,hz,.45))
 # Sparse framing, never behind the party.
 for s in (-1,1):
  oval(135+s*131,256,114,63,shade)
  for j in range(4):
   x=135+s*(61+j*20);y=194+j*10;h=18+j*6+(4 if s==1 and j%2==0 else 0)
   if i==2:
    box(x-1,y-h,3,h,m)
    for a in (-1,1):
     poly('#499786',(x,y-h),(x+a*9,y-h-5),(x+a*14,y-h+3),(x+a*6,y-h))
   elif i in (0,5,1):
    box(x-2,y-h,5,h,d)
    col=['#488c55','#6d549e','','','','#b94e3f'][i]
    oval(x,y-h+6,h//2,h//2,col);oval(x-2,y-h+2,h//2-2,h//2-3,mix(col,accent,.32))
   else:
    for dy in (0,8):
     poly(mix(near,d,.25),(x-h//3,y-dy),(x,y-h-dy),(x+h//3,y-dy))
     if i in (4,6):poly('#cce6f4',(x-h//5,y-dy-h//2),(x,y-h-dy),(x+h//5,y-dy-h//2))
 oval(135,328,215,116,grass)
 box(0,300,270,180,grass)
 # A few stepped patches on the shoulders of the trail.
 for sign in (-1,1):
  for a,y,r in [(82,217,12),(112,226,19),(62,223,8),(128,243,19),(124,326,10),(132,386,9)]:
   if sign==1:
    y+=(-6 if a in (112,62,124) else 4)
    if a==132:continue
   elif a==124:y+=18
   x=135+sign*a+rng.randrange(-4,5)
   oval(x,y,r+4,3,mix(grass,shade,.79))
   base=['#469862','#5778a4','#d79255','#709348','#7595c7','#c66b41','#7fa6ba'][i]
   for dx,k in [(-r//2,5),(0,8),(r//2,4)]:
    if i in (2,4,6):
     poly(base,(x+dx-k,y),(x+dx-k+2,y-k),(x+dx+2,y-k-2),(x+dx+k,y))
     poly(mix(base,hz,.6),(x+dx-k+2,y-k),(x+dx+2,y-k-2),(x+dx+4,y-k+2),(x+dx-3,y-k+3))
    else:
     oval(x+dx,y-k//2,k,k//2+1,base)
     oval(x+dx-1,y-k+1,k-1,k//3+1,mix(base,hz,.32))
   if i in (0,1,5):
    for u,v in [(-6,-5),(2,-9),(5,-4)]:
     box(x+u,y+v,2,2,accent);box(x+u+1,y+v,1,1,'#fff4bf')
   if i==1:
    box(x-4,y-10,2,8,'#9fcfe0');oval(x-3,y-11,5,3,accent);box(x-5,y-13,3,2,'#ffffff')
  for j in range(12):
   x=135+sign*rng.randint(48,122);y=rng.randint(215,237)
   box(x,y,rng.randint(3,9),1,mix(grass,hz,.32))
   box(x+3,y-2,2,2,mix(grass,hz,.32))
 # Two gentle bends, then a quiet flat foreground.
 for y in range(177,480):
  t=min(1,(y-177)/93)
  x=135+round(27*sin(2*pi*t)*sin(pi*t)**.65)
  u=min(1,max(0,(y-229)/58))
  w=round(4+9*t+12*t*t+77*u*u*(3-2*u)+max(0,y-287)*.18)
  box(x-w-3,y,2*w+7,1,edge)
  box(x-w,y,2*w+1,1,road)
  if y<250:
   box(x-w,y,max(1,w//6),1,mix(road,'#ffffff',.28))
   if y%6==0:box(x-w//2,y,max(2,w//2),1,mix(road,edge,.68))
  if y<237 and y%4==0:
   for sign in (-1,1):
    a=x+sign*(w+5)
    box(a,y,3,1,mix(shade,hill,.48))
    box(a+1,y-1,1,1,mix(shade,hill,.48))
  if y>292 and y%13==0:
   for sign in (-1,1):
    a=x+sign*(w-rng.randrange(5,17))
    box(a-3,y,7,2,mix(road,edge,.34));box(a+5,y+3,3,1,mix(road,edge,.42))
 for j in range(26):
  y=rng.randrange(238,420);x=rng.randrange(2,max(4,26-int(max(0,y-287)*.18)))
  if j%2:x=270-x
  box(x,y,7,2,mix(grass,shade,.5));box(x+3,y-2,2,2,mix(grass,shade,.5))
 if i in (0,1,4,5):
  from gates import gate as stronghold
 else:
  from stronghold import stronghold
 stronghold(im,i,mix,(sky,hz,far,near,hill,grass,shade,road,edge,d,m,l,accent))
 return im
