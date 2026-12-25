from pathlib import Path
import sys,json
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'ArtSource/stylea'))
from heroes2 import HEROES
from pal import compose,rows,C
from rig import RIG,FLY
out=root/'Concept/Home_v02'
art=root/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art'
# retained headgear rows, nape, mantle, hem and insignia
design={
'knight':'5NnmBbcg 6GghBbcy 5GghRrqy 6YylVvwy',
'axe':'7OoiRrqn 6OoiZgbY 4NnmNmmy 5zZgRrqy',
'blade':'4PpuzZpx 4PpuPpux 5zZZzZpx 4PpuPpuy',
'bow':'5OoiDdfm 6DdfDdfy 3YylDfFy 4JjHDdjx',
'mage':'8NnmBbcy 9VvwBbcy 11VvwPpuy 13TtaBBby',
'hook':'5NNnBcvv 6NNnYyln 5NNnBbcy 3JjHPpuy',
'necro':'7zzZzzZd 3zzZzZgd 4PpuPpuj 4RrqRrqy',
'tink':'5OoiDdfm 6OoiNnmy 9OoiPpuy 4OoiGghy',
'heal':'4VvwVvwb 7NnmVvwy 3NnmVvwy 4YylVvwy',
'luck':'5PpuDdfy 6PpuzZgr 9PpuPpuy 6PpuRrqy'}
def piece(pixels):
 x0=min(x for x,y in pixels);y0=min(y for x,y in pixels)
 return ('\n'.join(''.join(pixels.get((x,y),'.') for x in range(x0,max(x for x,y in pixels)+1)) for y in range(y0,max(y for x,y in pixels)+1)),x0,y0)
def render(h,i,parts,f,walk=False):
 cycle=f
 if walk:f=[0,1,2,3,4,5,4,1][cycle]
 uid=f'hero_{h}_f{i}'
 roles=RIG[uid][0]
 t,bx,by=parts[roles.index('B')][:3]
 body=rows(t);cx=bx+max(map(len,body))//2
 bot=by+len(body)
 data=design[h].split()[i-1];cut=int(data[:-7]);hair=data[-7:-4];coat=data[-4:-1];trim=data[-1]
 a,b,c=hair;d,e,g=coat
 bob=[0,0,-1,-1,-1,0][f];arm=[0,0,0,-1,-1,-1][f];sway=[0,-1,-1,0,1,1][f]
 fly=FLY.get(uid,0)
 if fly: fly+=[0,1,1,1,0,0][f]
 step=0
 if walk:
  bob=[0,0,-1,0][cycle%4]
  step=[-1,0,1,2,1,0,-1,-2][cycle]
  sway=[-1,-1,0,1,1,1,0,-1][cycle]
  arm=bob+step//2
  if uid in FLY:
   fly=FLY[uid]+[0,1,1,2,2,1,1,0][cycle]
   bob=0;step=0;arm=sway
 mech=h=='tink' and i==4
 neck= (2 if mech else bot-(6 if bot>=16 else 5))+bob
 back=[];front=[];top=[]
 for role,p in zip(roles,parts):
  if role in 'BD' or not p[0].strip('.\n '):continue
  m,x,y=p[:3]
  if role=='S' and (f+x)%4:continue
  if role in 'LR':y+=[0,-1,-2,-1,0,1][f]
  if role=='C':x+=sway if y>3 else 0
  if role in 'N':y+=[0,-1,-1,0,1,1][(f+x)%6]
  y+=(bob-step//2 if walk and role in 'WKF' else arm) if role in 'OWKF' else bob
  if role in 'WKF' and x>=10 and h!='bow':
   x+=max(0,cx+7-x)
   if role=='W' and h in ('knight','blade','axe','tink'): y-=2
  if role=='O' and h=='knight':
   # Foreshortened inner wall, leather strap, gauntlet and bent forearm.
   shield=['.gG./gNnG/gmGG/Gnhg/GNnG/.GG.',
           'ghhgG/gGznG/gzYmG/gzGhg/GzGgg/GzYnG/.GzG./..G..',
           'blyyyY/bYnnNG/bYnYmG/bYNggg/bYNhhG/bYNggG/BYnYmG/.YNnG./.BYG../..Y...',
           'tlwlyyY/tyGGzzG/tyzYmnG/tyzNghg/tyzNwhh/tyzNghg/TYzYmnG/.YGGzG./..YzG../...Y...'][i-1].replace('/',chr(10))
   width=len(shield.splitlines()[0])
   front.append((shield,cx-6-width,bot-5-len(shield.splitlines())//2+arm))
   glove=['mnn/nnB','hgG/gGB','hgGY/gGGR','whhY/hgGV'][i-1]
   top.append((glove.replace('/',chr(10)),cx-9,bot-5+arm,False))
   continue
  if role=='O' and h in ('blade','hook','tink'):x-=1
  if role=='O' and h=='axe' and i>=2:x+=2
  dest=front if role in 'OWKFNS' else back
  if role=='H' and h in ('heal','necro','hook'):dest=top
  dest.append((m,x,y,*p[3:]))
 # planted boots and sleeves
 cloth={}
 for y in range(neck-1,bot-1):
  w=4 if y<bot-3 else 5
  dx=sway if y>=bot-3 else 0
  for x in range(-w,w+1):
   col=d if x<=-w+1 else g if x==w-1 else e
   if y==bot-2:col=trim
   if y==bot-3 and x in [-2,2]:col=d
   cloth[cx+x+dx,y]=col
 for j in [-1,1]:
  for x in range(-1,2):
   sole=bot+step*j
   for y in range(min(bot-1,sole),sole+1):cloth[cx+3*j+x,y]='z' if y==sole else 'G'
  for y in range(neck-1,neck+3):
   for x in [5,6]:cloth[cx+x*j,y]=('n' if y==neck+2 else g if j==1 else d)
 for x,y in [(0,0),(1,1),(-1,1),(0,2)]:
  if neck+y<bot-1:cloth[cx+x,neck+y]=trim
 if h=='heal':cloth[cx,neck+1]=trim
 if mech:
  for y,s in enumerate(['.GggghhhhhhhhggG.','GggggggggggghhhhG','GgYYYYYYYYYYYYYhG','GgynnnnnnnnnnnyhG','GgyNgggggggggNyhG','GgyNzzzzzzzzzNyhG','GgyNgggggggggNyhG','GgyNzzzzzzzzzNyhG','GgyNgggggggggNyhG','.GyNNNNNNNNNNNyG.','..GyyyyyyyyyyyG..','...GGgg...ggGG...']):
   for x,v in enumerate(s):
    if v!='.':cloth[cx+x-8,y+neck]=v
 head={(bx+x,by+y+bob):v for y,s in enumerate(body[:cut]) for x,v in enumerate(s) if v not in '. '}
 start=by+cut+bob
 for y in range(start,neck):
  w=(4 if mech else 6 if h in ('blade','heal','necro') or i>=3 else 5)-int(y==neck-1)
  for x in range(-w,w+1):
   v=a if x<=-w+1 or y==neck-1 else c if x>=w-2 and y<=start+2 else b
   if hair in ['Ooi','Nnm','Yyl','JjH','Ppu'] and y>=neck-2 and x%3==1:v=a if y==neck-2 else b
   if h=='knight' and i>1:
    v='Y' if abs(x)==w else 'g' if y==neck-1 else 'h' if x>1 else 'G' if x<-2 else 'g'
    if x==0:v='y'
   if h=='tink' and i==1 and y==start+1:v='n'
   if h=='luck' and i==4 and x>=0:v='Y' if x<2 else 'y'
   if y>=neck-2 and abs(x)>=w-1:v=a
   if y==start and h not in ('knight','axe','blade','heal','necro'):v=a
   if h in ('mage','heal','hook','tink','luck','bow','axe') and not mech:
    if y==neck-2 and x in (-3,0,3):v=a
    if y==neck-3 and x in (-4,2):v=a
    if y==start+2 and x in (-2,-1,1):v=c
    if y==neck-1 and x in (-3,2):continue
   if h in ('blade','necro') and y>start+1 and x==-(y-start)//2:v=a
   if h=='knight' and i>1 and y==neck-2:v='G' if i<4 else 'Y'
   head[cx+x,y]=v
 if h=='mage' and i>1:top.append(('.'+b+c+b+'.'+chr(10)+a+b*3+c+chr(10)+'.yyy.'+chr(10)+'.'+a+b+c+'.'+chr(10)+'.'+a+b+'.'+'.',cx-2,neck-3))
 if h=='hook' and i in (2,3):top.append(('.Bbb..'+chr(10)+'BBbbcc'+chr(10)+'b..Bb.',cx-2,neck-3))
 if h=='knight' and i>=2:top.append(('.'+trim+'.'+chr(10)+trim+'l'+trim+chr(10)+'.'+trim+'.',cx-1,neck))
 if h=='bow':
  top.append(('w.w.w\nVmVmV\n.m.m.\n.YYYy\n.Nnnm\n.Nnnm\n..Nnm\n..NnY',cx-6,neck-4))
 if h=='hook' and i==1:top.append(('.rq.\nRrrr\n.rR.\nR..r',cx-2,start))
 if h=='tink' and i<4:top.append(('nyyyn\nmnnnm\nnyyyn\nNnynN',cx-2,neck))
 if h=='blade':top.append(('XxxxxxxxA\n..XXXxx..',cx-4,neck-1))
 if h=='heal' and i>=2:top.append(('.y.\nyly\n.y.',cx-1,neck-3))
 if h=='necro':top.append(('.j.\njJj\n.j.',cx-1,neck-3))
 if h=='axe' and i==3:top.append(('..nmm\n.nmmn\nnmmn.\nNnn..',cx-2,neck))
 # preserve relative origin vertically
 stack=back+front+[piece(cloth),piece(head)]+top
 im,x0=compose(stack)
 y0=min(y+min(j for j,s in enumerate(rows(m)) if s.strip('. '))-(1 if not opts or opts[0] else 0) for m,x,y,*opts in stack)
 frame=Image.new('RGBA',(56,48))
 pos=28-cx-x0,42-bot-2+y0-fly
 assert min(pos)>=0 and pos[0]+im.width<=56 and pos[1]+im.height<=48,(uid,pos,im.size)
 frame.paste(im,pos)
 return frame
