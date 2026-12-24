from random import Random
from math import sin,pi
from PIL import ImageDraw

def stronghold(im,i,mix,pal):
 sky,hz,far,near,hill,grass,shade,road,edge,d,m,l,accent=pal
 dr=ImageDraw.Draw(im);r=Random(117+i)
 def rect(x,y,w,h,c):dr.rectangle((x,y,x+w-1,y+h-1),fill=c)
 def dot(x,y,w,h,c):dr.ellipse((x-w,y-h,x+w,y+h),fill=c)
 def poly(c,*p):dr.polygon(p,c)
 dark=['#392837','#292046','#71343b','#302539','#202955','#402137','#3c4267'][i]
 glow=['#ff4c37','#41ffe4','#ff4522','#ff5929','#46ecff','#ff6c1b','#42caff'][i]
 ivory='#ffe4aa' if i not in (1,4,6) else '#d8f6ff'
 # Flame-lit gateway
 def fire(x,y):
  rect(x-1,y,3,7,dark);rect(x-3,y-1,7,2,dark)
  poly(glow,(x-2,y-2),(x-3,y-7),(x-1,y-5),(x+1,y-11),(x+3,y-4),(x+2,y-2))
  poly(ivory,(x-1,y-2),(x+1,y-6),(x+1,y-2))
  rect(x-2,y-12,1,2,glow)
 def stroke(c,w,*pts):dr.line(pts,fill=c,width=w,joint='curve')
 # Layered, broken rock shelf below the keep.
 stone=['#705055','#483e71','#b4553f','#953f41','#465589','#774049','#707999'][i]
 cap=['#548b52','#8357a7','#ffb75c','#f3914e','#c6eeff','#ea8b44','#dcecff'][i]
 for s in (-1,1):
  def X(k):return 135+s*k
  def shape(c,*pts):poly(c,*[(X(x),y) for x,y in pts])
  def path(c,w,*pts):stroke(c,w,*[(X(x),y) for x,y in pts])
  for a in range(51,96,8):
   y=r.randint(130,156)
   x=X(a)
   if i in (0,1,4,5):
    for j in range(3):
     w=4+j*3
     poly(mix(near,dark,.39),(x-w,y+16+9*j),(x,y+6*j),(x+w,y+16+9*j))
   else:
    shape(mix(near,dark,.29),(a-10,182),(a,y),(a+4,y+7),(a+7,182))
    shape(mix(near,hz,.28),(a,y),(a-6,174),(a+2,y+14))
  for a,y in [(56,113),(64,120),(76,116)]:
   y+=r.randint(-4,4)
   path(mix(dark,far,.3),1,(a-3,y-2),(a,y),(a+2,y-1),(a+4,y-1))
  for a in range(74,3,-7):
   y=175+max(0,(a-39)//4)+r.randint(0,2)
   b=y+r.randint(9,17)
   shape(stone,(a-6,y),(a+5,y),(a+7,b-1),(a-5,b))
   shape(mix(stone,dark,.38),(a,y),(a+4,y),(a+6,b-2),(a+2,b))
   shape(mix(cap,stone,.46),(a-6,y),(a-1,y),(a-4,b-4),(a-5,b))
   path(cap,3,(a-6,y),(a+6,y))
   path(mix(cap,ivory,.45),1,(a-5,y-1),(a,y-1))
  # Side bastions, thorns, obelisks or ice spires
  if i in (3,5,6):
   for a,y in [(59,151),(48,157)]:
    x=X(a);wall=l if i==6 else m
    rect(x-6,y,13,177-y,dark);rect(x-5,y+3,8,173-y,wall)
    rect(x-8,y,17,4,d);rect(x-8,y,17,1,l)
    for n in (-5,0,5):rect(x+n-1,y-4,3,5,dark)
    rect(x-2,y+7,4,8,dark);rect(x-1,y+8,2,5,glow)
    if i==5:poly(dark,(x-9,y),(x,y-13),(x+9,y))
    if a==59:fire(x,y-4)
   for a in range(16,48,5):
    shape(dark,(a-2,176),(a-2,170),(a,164),(a+2,176))
    path(l,1,(a-2,171),(a,164))
   if i==6:
    # Massive flanking stone hammers
    x=X(49)
    rect(x-2,131,5,42,dark);rect(x-1,131,2,41,'#eec365')
    rect(x-9,126,19,12,dark);rect(x-8,127,17,8,l)
    rect(x-5,128,11,6,m);rect(x-2,126,5,11,'#ffbc42');rect(x-1,128,3,5,accent)
   if i==3:
    shape(dark,(16,173),(23,151),(22,128),(31,144),(32,161),(23,175))
    shape('#c79a77',(16,172),(25,151),(23,132),(30,146),(30,158),(22,172))
    shape(ivory,(16,172),(25,151),(23,132),(28,148),(26,159))
   if i==5:
    path(dark,2,(35,129),(45,136),(59,139))
    for a in (39,45,51):
     y=130+(a-35)//2
     shape('#bb3241',(a-2,y),(a+2,y+1),(a-1,y+8))
  elif i in (0,1):
   for a,y in [(63,133),(44,151)]:
    path(dark,6,(a-11,178),(a,162),(a-2,y+9),(a+7,y))
    path(m,2,(a-12,177),(a-2,161),(a-4,y+8),(a+7,y))
    path(dark,3,(a,160),(a+9,153),(a+12,143))
    shape(dark,(a-3,y+15),(a-13,y+6),(a-3,y+21))
    for n in range(3):
     x=X(a-6+n*5)
     dot(x,171-n*3,5,4,dark);dot(x,169-n*3,4,3,accent)
     rect(x-1,167-n*3,2,2,ivory)
   path(dark,5,(39,179),(17,171),(12,151),(22,140),(18,129))
   path(m,2,(39,177),(18,170),(13,151),(23,140))
   if i==1:
    for a in (28,37,47):
     x=X(a);y=r.randint(146,160)
     rect(x,y-16,2,18,d);rect(x,y,1,4,glow);rect(x-1,y+7,2,2,glow)
  elif i==2:
   for a,y in [(51,129),(65,146)]:
    x=X(a);shape(dark,(a-6,177),(a-4,y+8),(a,y),(a+4,y+8),(a+6,177))
    rect(x-3,y+8,3,168-y,l)
    for t in range(y+14,173,7):rect(x-2,t,5,2,'#ffd46c')
    rect(x-2,y+8,5,4,accent)
   for t in range(5):
    a=10+t*7;y=119+t*10
    path(d,2,(0,y+2),(a,y+2),(a,y+8));path('#ffe08a',1,(0,y),(a,y))
  else:
   for a,y in [(46,136),(54,154),(62,141)]:
    shape(dark,(a-11,179),(a+4,y),(a+7,178))
    shape(l,(a-9,177),(a+4,y),(a,163))
    shape(ivory,(a-3,y+15),(a+4,y),(a+1,y+13))
   shape(dark,(8,146),(25,137),(22,152),(11,154))
   shape(glow,(9,151),(23,143),(19,150),(12,153))
   path(ivory,2,(12,151),(19,147))
   shape(dark,(10,158),(23,155),(13,177))
   shape(ivory,(12,159),(20,157),(14,173))
   path(ivory,2,(16,132),(30,117),(31,137))
  fire(X(41 if i in (2,5) else 34),171)
 # Recessed doors, portcullis and glowing threshold
 for radius,col in [(12,dark),(10,m),(9,dark),(7,mix(glow,dark,.46)),(5,glow)]:
  dot(135,165,radius,radius,col);rect(135-radius,165,2*radius+1,13,col)
 for a in range(-6,7,3):
  poly(dark,(134+a,159),(136+a,159),(135+a,165-abs(a)//2))
 for a in (-3,0,3):
  poly(ivory,(131+a,177),(135+a,169+r.randint(-1,4)),(138+a,177))
 # Boss emblems. Each map describes one half mirrored at the centre.
 masks=[
 ['.......dd....','...d..dbb....','..dbddbrbdd..','.dbbbbbbbbd..','dbbmmmbbbbd..','dbdddbbbbd..w','.drrrdbbbd.ww','..ddddbbbdbww','....dbmmmbww.','...dbdmbmbw..','...dbdmmmbd..','....ddddddd..'],
 ['.......d.....','..d...dbd....','..bdddbbd...d','.dbbbblbbddbd','dbmmmmmbbbbd.','dbdddmmbbd...','.drrrdmbd..d.','..dddbbbddbd.','...dbmbbmbbd.','..dbmbd.bbd..','.dbd.bd..bd..'],
 ['.....dd......','..dddllldd...','.dllbbbblld..','dlbbmmmmmbld.','dbmdmmmdmbbd.','dbmmdrrdmbld.','dlbmmddmbbld.','.dlbmmmmbld..','..dbmwwmbd...','...dbwmbd....','....dwwd.....'],
 ['.........d...','..ddd....wd..','.dmmmbd..wwd.','dmmllmbddwwd.','dmmmmmmbwwd..','dddddmmmbd...','.drrrdmmbd...','..ddddmbd....','...dmbmbd....','...dwdwwd....','....w..w.....'],
 [],['.........d...','.....ddddbd..','..dddbbbmd...','.dbbmmmbd....','dbmmdrrddd...','dblmbddbbbd..','.dbmbbddd....','..dlbd.......','...dld.......','....dd.......'],
 ['...l....l....','...ll..ll....','...lblblld...','..dllrllld...','..dbbbbbbd...','..drrrdbbd...','...dddbbd....','..dmmmbbd....','..dbmbmbd....','...dbmbd.....','....dbd......']]
 if i!=4:
  for y,line in enumerate(masks[i]):
   for a,v in enumerate(line):
    if v=='.':continue
    c={'d':dark,'b':m,'m':l,'l':'#ffc14a','w':ivory,'r':glow}[v]
    for s in (-1,1):rect(135+s*a,137+y*2,1,2,c)
 # Carved lintels over the entrance.
 if i!=4:
  for sign in (-1,1):
   for y,row in enumerate(['mmmbbbbd','mmbdddddd','mbdrrrdd','mbbdddb','mmmmmb','dbbdbb','bbbbbb','bdbdb']):
    for a,key in enumerate(row):
     col={'b':m,'m':l,'d':dark,'r':glow}[key]
     if i==5 and a<2 and y>3:col='#ffb843'
     rect(135+a*sign,145+y,1,1,col)
   if i==0:
    dot(135,152,5,3,m);rect(135+sign*2,151,1,3,dark)
    poly(ivory,(135+sign*6,154),(135+sign*10,148),(135+sign*9,154))
   elif i==2:
    poly(ivory,(135+sign*4,152),(135+sign*7,152),(135+sign*5,158))
   elif i==5:
    poly('#ffb843',(135,149),(135+sign*3,151),(135,157))
 # Rock debris and cast shadows at the foot of the cliff.
 for sign in (-1,1):
  for n in range(14):
   a=r.randint(26,71) if sign<0 else r.randint(44,71)
   x=135+sign*a;y=189+a//7+r.randrange(8)
   dot(x,y,r.randint(3,7),2,mix(hill,stone,.38))
   poly(mix(stone,hill,.4),(x-4,y),(x-1,y-5),(x+2,y-4),(x+5,y))
   rect(x-1,y-5,3,1,cap)
 # Chasm edge below the causeway
 for y in range(178,218):
  t=(y-177)/93
  mid=135+round(27*sin(2*pi*t)*sin(pi*t)**.65)
  w=round(4+9*t+12*t*t)
  rect(mid-w,y,w*2+1,1,road)
  for sign in [-1,1]:
   x=mid+sign*(w+3)
   fade=max(0,(y-204)/14)
   rect(x-1,y,3,1,mix(stone,edge,fade));rect(x,y,1,1,mix(cap,edge,fade))
   if y in (184,193,206):
    rect(x-1,y-5,3,7,dark);rect(x-1,y-5,3,2,ivory)
  if y in (181,184,188,193,199,206):rect(mid-w,y,2*w+1,1,mix(edge,stone,.48))
