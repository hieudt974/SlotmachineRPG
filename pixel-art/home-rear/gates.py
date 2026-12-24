"""Four hero-scale pixel landmarks with the actual Style A boss crests."""
from PIL import ImageDraw
from math import sin,pi
from random import Random
import bosses

def crest(i):
 b={0:bosses.boar,1:bosses.gnash,4:bosses.moonfang,5:bosses.raven}[i]
 layers=[]
 if i in (0,4):layers=[b.mane(0,10)]
 if i==5:layers=b.wing(-1,16,.42)+b.wing(1,16,.42)
 # The pirate hat sits under the HUD, so omit the tall plume.
 parts=b.head(0,0)
 if i==1:parts=[parts[0],parts[-1]]
 img=bosses.paint(b,layers+parts)
 return img.crop(img.getbbox())

def gate(im,i,mix,p):
 sky,hz,far,near,hill,grass,shade,road,edge,d,m,l,accent=p
 rng=Random(160+i)
 ink=['#301b2b','#211934',None,None,'#211d48','#321729'][i]
 mid=['#90412e','#5a3972',None,None,'#545494','#884031'][i]
 hi=['#db8542','#a36ac0',None,None,'#908ddd','#d87b3c'][i]
 spark=['#ff6033','#4dffe4',None,None,'#69edff','#ffa12c'][i]
 light=['#ffe59a','#d5fff6',None,None,'#edfaff','#ffe890'][i]
 draw=ImageDraw.Draw(im)
 def box(x,y,w,h,c):draw.rectangle((x,y,x+w-1,y+h-1),c)
 def oval(x,y,w,h,c):draw.ellipse((x-w,y-h,x+w,y+h),fill=c)
 def poly(c,*a):draw.polygon(a,c)
 def line(c,w,*a):draw.line(a,c,w,joint='curve')
 def sprite(x,y,rows,cols):
  for j,row in enumerate(rows.split('/')):
   for a,v in enumerate(row):
    if v!='.':box(x+a,y+j,1,1,cols[v])
 def lantern(x,y):
  sprite(x-4,y-6,'...kkk.../..kgagk../.kgggggk./kkkkkkkkk/.khlhlhk./.khlhlhk./.khlhlhk./.khlhlhk./.khlhlhk./.kgggggk./..kkkkk../....k....',dict(k=ink,g=mid,a=hi,h=spark,l=light))
 # Distant haze, backlit mountain silhouettes and a pine line
 for y in range(102,215):
  box(0,y,270,1,mix(sky,hz,min(1,(y-102)//4*4/63)) if y<174 else hill)
 if i in (1,4,5):
  oval(193,124,15,15,mix(hz,light,.4));oval(193,124,12,12,light)
  if i==4:oval(198,119,11,11,mix(sky,hz,.22))
 for k in range(2):
  for x in range(-10,300,31):
   y=rng.randint(121,147)+k*24
   col=far if k==0 else near
   poly(col,(x-40,188),(x-9,y+12),(x-7,y+12),(x,y),(x+11,y+15),(x+14,y+15),(x+43,188))
   poly(mix(col,hz,.26),(x,y),(x+11,y+15),(x+14,y+15),(x+25,y+32),(x+7,y+21))
   if i==4:poly('#bcc9fa',(x-9,y+12),(x,y),(x+13,y+16),(x+4,y+11),(x+1,y+14),(x-2,y+9))
 for x in range(-3,280,5):
  h=rng.randrange(8,31)
  for j in range(3):
   y=182-h+j*6;w=4+j*2
   poly(mix(near,ink,.37),(x-w,y+14),(x,y),(x+w,y+14))
 for a,y in [(63,116),(72,122),(83,114),(207,130)]:
  line(d,1,(a-4,y-1),(a-2,y-1),(a,y+1),(a+2,y-1),(a+4,y-1))
 # A curved ridge, broken into light-facing and shaded facets
 water={1:'#35618b',4:'#536ba9'}.get(i,mix(shade,hill,.48))
 box(0,186,270,29,water)
 for y in range(203,216):
  w=round(45*((y-202)**.5))
  box(135-w,y,w*2,1,grass)
 for _ in range(54):
  x=rng.randrange(270);y=rng.randrange(189,211)
  box(x,y,rng.randrange(3,15),1,mix(water,hz,.34))
 for x in range(58,213,8):
  y=175+max(0,(abs(135-x)-39)//4)
  bottom=193+rng.randrange(-2,4)
  poly(mix(ink,mid,.56),(x,y),(x+10,y),(x+10,bottom),(x-3,bottom))
  poly(mid,(x,y),(x+6,y),(x+3,bottom-3),(x-2,bottom))
  box(x,y,9,4,hi);box(x,y,9,2,light if i==4 else mix(grass,hi,.6))
  box(x+1,y+5,2,5,hi)
 for sign in (-1,1):
  def X(a):return 135+sign*a
  def P(c,*pts):poly(c,*[(X(a),b) for a,b in pts])
  def L(c,w,*pts):line(c,w,*[(X(a),b) for a,b in pts])
  # Ground the structures on the rock shelf.
  P(ink,(10,170),(54,171),(64,180),(36,177),(10,177))
  if i==0:
   # A thorn-wrapped oak with a red canopy.
   for a,y,w in [(19,132,20),(39,139,18),(55,150,12),(31,120,14)]:
    x=X(a)
    for dx,dy,r in [(0,0,w),(-8,3,w-4),(7,5,w-5)]:
     oval(x+dx,y+dy,r,r-4,'#23423b')
     oval(x+dx,y+dy-3,r-1,r-5,'#337348')
     oval(x+dx,y+dy-6,r-3,r-7,'#63a648')
    for dx in (-8,0,8):
     box(x+dx,y-8,5,2,'#b6d956');box(x+dx+2,y-10,3,2,'#b6d956')
     oval(x+dx,y+3,3,3,'#751f34');oval(x+dx+1,y+2,2,2,'#f64c44')
   for col,w in [(ink,15),(mid,11),(hi,3)]:
    L(col,w,(54,176),(35,171),(23,162),(22,152),(35,140),(38,125))
    L(col,w,(13,174),(16,137),(7,120))
   L(ink,4,(31,142),(46,139),(49,133))
   L(mid,2,(30,142),(45,138),(49,133))
   for a,y in [(37,128),(33,134),(29,126),(20,117),(52,144)]:
    oval(X(a),y,6,4,'#23423b');oval(X(a),y-2,5,3,'#388945')
    box(X(a)-2,y-5,5,2,'#96d546')
   for a,y in [(29,166),(41,170),(53,175)]:
    P(ink,(a-7,y+3),(a-1,y-4),(a,y-15),(a+5,y-3),(a+3,y+3))
    P('#f2493c',(a-3,y),(a,y-11),(a+2,y-2))
   L(ink,1,(45,145),(45,156));lantern(X(45),159)
  elif i==1:
   # Shipwreck with curved ribs, torn sails and two mooring chains.
   P(ink,(0,175),(0,142),(43,150),(66,135),(60,158),(43,175))
   for j in range(4):
    L(mid,4,(10,151+j*6),(41-j*2,155+j*6),(55-j*4,147+j*6))
    L(hi,1,(10,149+j*6),(41-j*2,153+j*6),(55-j*4,145+j*6))
   L(ink,4,(36,154),(42,112));L(hi,1,(35,154),(41,112))
   L(ink,3,(22,123),(57,123))
   P(ink,(26,124),(54,124),(58,144),(49,139),(45,144),(40,139),(25,142))
   P('#3752ad',(27,125),(53,125),(55,140),(47,136),(45,140),(39,136),(26,140))
   L('#65b1ee',2,(28,126),(51,126))
   L(light,1,(36,130),(44,136));L(light,1,(44,130),(36,136));oval(X(40),130,3,2,light)
   for a in (23,35,47):
    x=X(a);y=165-(a-23)//3;oval(x,y,5,5,ink);oval(x,y,3,3,hi);oval(x,y,2,2,spark)
   for a in (28,40,51):
    x=X(a);box(x-2,168,5,10,ink);box(x-1,169,2,7,hi)
   L(hi,2,(13,174),(39,174),(57,157))
   L(ink,2,(42,115),(61,137),(75,154));lantern(X(72),158)
  elif i==4:
   # Split ice crags, snow shelves and paired crescent shrines.
   for a,y,w in [(60,147,10),(49,120,12),(31,132,14),(18,140,12)]:
    P(ink,(a-w,176),(a+3,y),(a+w,151),(a+w+3,176))
    P(mid,(a-w+2,174),(a+3,y+4),(a+w-1,152),(a+w,174))
    P(hi,(a-w+2,174),(a+3,y+4),(a,156))
    P('#80cffc',(a-5,y+21),(a+3,y+2),(a+7,y+19),(a+2,y+15),(a,y+20))
    P(light,(a-3,y+15),(a+3,y),(a+7,y+15),(a+2,y+10))
   L(light,3,(10,164),(28,148),(33,157),(47,145))
   for a in (25,38,55):
    P('#94dffc',(a-3,156),(a,170),(a+3,156))
   x=X(46);box(x-5,161,11,15,ink);box(x-3,164,7,11,mid)
   oval(x,158,7,7,ink);oval(x,158,6,6,'#ffbe40');oval(x,155,4,5,mid)
  else:
   # Raven roost: two timber watchtowers behind a spiked stockade.
   for a in range(18,66,6):
    x=X(a)
    poly(ink,(x-4,174),(x-4,153),(x,144),(x+4,153),(x+4,174))
    box(x-2,154,5,19,mid);box(x+1,153,1,18,hi)
   x=X(47)
   box(x-11,130,23,46,ink);box(x-9,133,19,40,mid)
   for n in (-8,-4,0,4,8):box(x+n,134,1,38,hi)
   box(x-12,132,25,14,ink)
   for n in (-7,0,7):box(x+n-2,135,4,7,spark);box(x+n-1,137,2,5,light)
   box(x-14,145,29,4,ink);box(x-13,145,27,1,hi)
   for dy,w,col in [(0,17,ink),(-2,13,'#852344'),(-5,9,'#dc4340')]:
    poly(col,(x-w,132+dy),(x,114),(x+w,132+dy))
   box(x,106,2,12,ink);poly('#c42839',(x+1,106),(x+16,108),(x+11,111),(x+15,114),(x+1,112))
   for n in (1,-1):line(ink,3,(x-9,162+n*10),(x+9,162-n*10))
   for n in (-10,7):
    box(x+n,170,5,9,ink);box(x+n+1,170,2,6,hi)
   box(x-13,172,27,3,ink);box(x-12,172,25,1,hi)
   lantern(X(30),163)
  for a in (24,45,61):
   x=X(a);y=176+max(0,(a-39)//4)
   for dx,j in [(-4,3),(1,5),(6,2)]:
    col=('#387848','#65ae47') if i==0 else (mid,hi)
    oval(x+dx,y-j//2,j,j//2+1,col[0])
    box(x+dx-j//2,y-j,j,2,light if i==4 else col[1])
 # Portal surround, threshold and hot central light
 for w,col in [(18,ink),(16,hi),(14,mid),(12,ink),(9,mix(ink,spark,.45)),(6,spark),(3,light)]:
  oval(135,164,w,w-1,col);box(135-w,164,w*2+1,13,col)
 for x in (116,148):
  box(x,159,7,4,ink);box(x+1,159,5,2,hi)
  box(x,173,7,4,ink);box(x+1,173,5,2,hi)
 for a in (-8,-4,0,4,8):
  poly(ink,(133+a,154),(137+a,154),(135+a,160+abs(a)//2))
 head=crest(i)
 im.paste(head,(135-head.width//2,156-head.height),head)
 # Small silhouettes at the waterline
 for sign in (-1,1):
  for a,y in [(116,177),(87,190),(104,201),(128,203)]:
   x=135+a*sign
   if i==1:
    for dx,dy in [(0,0),(-8,5),(6,7)]:
     box(x+dx-1,y+dy,3,8,'#9988da');oval(x+dx,y+dy,6,4,ink);oval(x+dx,y+dy-1,5,3,'#28a9ba');box(x+dx-2,y+dy-3,5,2,spark)
   elif i==4:
    for j in range(3):
     w=7+j*3;v=y-31+j*9
     poly(ink,(x-w,v+17),(x,v),(x+w,v+17))
     poly(hi,(x-w+2,v+14),(x,v),(x+w-2,v+14))
     poly(light,(x-w+2,v+12),(x,v),(x+w-2,v+12),(x,v+9))
   else:
    c1,c2,c3=('#20554b','#44884a','#9ecb50') if i==0 else ('#862839','#dc5c2c','#ffaf36')
    for dx,dy in [(0,-12),(-6,0),(8,1)]:
     oval(x+dx,y+dy,12,11,c1);oval(x+dx,y+dy-2,11,8,c2);oval(x+dx+3,y+dy-6,7,4,c3)
 for y in range(177,215):
  t=(y-177)/93
  x=135+round(27*sin(2*pi*t)*sin(pi*t)**.65);w=round(4+9*t+12*t*t)
  col=mix('#bc774d',road,max(0,(y-205)/9)) if i==1 else road
  box(x-w-3,y,w*2+7,1,mid if y<203 else edge)
  box(x-w,y,w*2+1,1,col)
  if y in (180,183,187,191,196,201):box(x-w,y,w*2+1,1,mix(col,ink,.36))

 for sign in (-1,1):
  posts=[]
  for y in (182,191,202,211):
   t=(y-177)/93
   x=135+round(27*sin(2*pi*t)*sin(pi*t)**.65)+sign*(round(4+9*t+12*t*t)+3)
   posts.append((x,y))
  for (x,y),(u,v) in zip(posts,posts[1:]):
   line(mid,1,(x,y-3),((x+u)//2,(y+v)//2-1),(u,v-3))
  for x,y in posts:
   box(x-1,y-5,3,7,ink);box(x,y-4,1,5,hi);box(x-1,y-5,3,2,light)
  for j in range(12):
   x=135+sign*rng.randrange(38,98);y=rng.randrange(196,214)
   box(x,y,7,1,mix(water,hz,.42))
   if i in (0,5):
    box(x+1,y-2,3,2,mix(water,shade,.56))
