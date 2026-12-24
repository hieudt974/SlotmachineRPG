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
def render(h,i,parts,f):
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
  y+=arm if role in 'OWKF' else bob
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
   for y in [bot-1,bot]:cloth[cx+3*j+x,y]='z' if y==bot else 'G'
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
frames={}
def gif(fs,path):
 fs[0].save(path,save_all=True,append_images=fs[1:],duration=[140,150,140,140,150,140],loop=0,disposal=2)
preview=[Image.new('RGB',(1800,640),'#688996') for _ in range(6)]
for j,(h,_,_,forms) in enumerate(HEROES):
 for i,parts in enumerate(forms,1):
  uid=f'hero_{h}_f{i}'
  strip=Image.new('RGBA',(336,48))
  frames[uid]=[]
  for f in range(6):
   im=render(h,i,parts,f)
   frames[uid].append(im);strip.paste(im,(56*f,0))
   p=preview[f];big=im.resize((224,192),0)
   p.paste(big,(180*j-22,160*i-178),big)
  strip.save(out/'idle'/f'{uid}.png')
for im in preview:
 for j,name in enumerate(['Rowan','Brunn','Nyx','Fern','Pip','Bo','Morrow','Otto','Mira','Jinx']):
  ImageDraw.Draw(im).text((90+j*180,15),name,font=ImageFont.truetype(str(root/"Pixelta.ttf"),22),anchor="mm",fill="#fff3bc",stroke_width=2,stroke_fill="#181124")
preview[0].save(out/'Roster.png')
gif(preview,out/'Roster.gif')
print('distinct',[(k,len(set(i.tobytes() for i in v))) for k,v in frames.items() if len(set(i.tobytes() for i in v))<3])

camps=['meadow','mire','desert','redrock','darkwood','hideout','fortress']
names=['Redthorn Glade','Glowmire','Sunken Sands','Red Rock Hills','Howling Woods','Bandit Hideout',"Giant's Fortress"]
from scenery import landscape
for j,key in enumerate(camps):
 scene=landscape(j)
 scene.resize((1080,1920),0).save(out/'bg'/('bg_'+key+'.png'))
ink='#120f25'
def label(im,x,y,s,sz,col='white',stroke=2):
 font=ImageFont.truetype(str(root/'Pixelta.ttf'),sz)
 if ' ' in s:
  words=s.split()
  widths=[font.getlength(w) for w in words]
  gap=round(sz*.32)
  start=x-(sum(widths)+gap*(len(words)-1))/2
  for w,width in zip(words,widths):
   label(im,round(start+width/2),y,w,sz,col,stroke)
   start+=width+gap
  return
 if "'" in s:
  a,b=s.split("'")
  w1,w2=font.getlength(a),font.getlength(b)
  px=round(x+(w1-w2)/2)
  label(im,round(px-w1/2-4),y,a,sz,col,stroke)
  label(im,round(px+w2/2+4),y,b,sz,col,stroke)
  ImageDraw.Draw(im).rectangle((px-2,y-15,px+2,y-8),col)
  return
 dr=ImageDraw.Draw(im);dr.fontmode='1'
 l,t,r,b=dr.textbbox((0,0),s,font=font)
 dr.text((x-(r+l)//2,y-(b+t)//2),s,font=font,fill=col,stroke_width=stroke,stroke_fill=ink)
def panel(im,x,y,w,h,fill='#27243f',rim='#637499',shine='#42496c'):
 dr=ImageDraw.Draw(im)
 for n,color in [(0,ink),(3,rim),(5,fill)]:
  l,t,r,b=x+n,y+n,x+w-n,y+h-n
  dr.polygon([(l+5,t),(r-5,t),(r,t+5),(r,b-5),(r-5,b),(l+5,b),(l,b-5),(l,t+5)],fill=color)
 dr.rectangle((x+9,y+5,x+w-9,y+8),shine)
def icon(im,key,x,y,size):
 p=art/'Icons'/f'{key}.png' if '/' not in key else art/(key+'.png')
 o=Image.open(p).convert('RGBA');o=o.crop(o.getbbox());k=size/max(o.size)
 o=o.resize((round(o.width*k),round(o.height*k)),0);im.alpha_composite(o,(x-o.width//2,y-o.height//2))
slots=[(270,575),(130,596),(410,596),(202,678),(338,678)]
def home(i,f,team_on=True):
 b=Image.open(out/'bg'/('bg_'+camps[i]+'.png')).convert('RGB').resize((270,480),Image.Resampling.BOX).resize((540,960),0).convert('RGBA')
 dr=ImageDraw.Draw(b)
 panel(b,0,0,540,68)
 icon(b,'Units/hero_knight_f3_face',34,33,51)
 label(b,93,22,'Lv 9',22,'#ffdc66')
 icon(b,'swords',73,46,19);label(b,103,46,'189',18)
 for n,(key,value) in enumerate([('energy','25/30'),('gold','696'),('diamond','100')]):
  x=138+n*117;panel(b,x,13,111,43,ink,'#484968','#252842')
  icon(b,key,x+20,34,31);label(b,x+71,34,value,22)
 icon(b,'gear',512,34,38)
 panel(b,198,78,144,34,'#723926','#ffc461','#ac5a34')
 label(b,270,95,'CAMP '+str(i+1),22,'#ffe499')
 label(b,270,136,names[i],39,'white',4)
 panel(b,143,161,254,40,'#133353','#ffce64','#176481')
 dr.rectangle((154,171,295,191),'#109ca8');dr.rectangle((154,171,295,175),'#5df7de')
 label(b,256,181,['Wave 6/10','Wave 6/10','Wave 10/15','Wave 10/15','Wave 10/15','Wave 10/15','Wave 5/8'][i],22)
 icon(b,'chest_closed',373,180,47)
 for n,(key,s) in enumerate([('gift','Offers'),('calendar','Check-in'),('star_gold','Pass'),('bag','Bag'),('mail','Mail'),('skull_boss','Bestiary')]):
  x=44 if n<3 else 496;y=174+90*(n%3)
  panel(b,x-39,y-36,78,78)
  icon(b,key,x,y-5,43);label(b,x,y+26,s,17)
  if n in (0,4):
   dr.ellipse((x+19,y-42,x+41,y-20),'#ef3d46',ink,2);label(b,x+30,y-31,'!',16,stroke=0)
 team=['knight_f3','bow_f2','axe_f2','mage_f2','heal_f2'] if i%2 else ['hook_f3','blade_f2','tink_f3','necro_f2','luck_f2']
 for j,(x,y) in enumerate(slots if team_on else []):
  unit=frames['hero_'+team[j]][(f+2*j+j//3)%6]
  sh=Image.new('RGBA',b.size);ImageDraw.Draw(sh).ellipse((x-37,y-9,x+36,y+7),(33,14,46,110))
  b.alpha_composite(sh);b.alpha_composite(unit.resize((224,192),0),(x-112,y-168))
 for x,key,s in [(199,'chest_closed','Rewards'),(341,'patrol','Patrol')]:
  panel(b,x-64,719,128,49,'#302443','#ffce69','#594469');icon(b,key,x,714,46);label(b,x,750,s,22)
 panel(b,113,781,314,86,'#ffb01d','#ce5b14','#fff88c')
 dr.rectangle((120,795,420,841),'#ffcf36')
 label(b,270,811,'BATTLE',42,'white',4);icon(b,'energy',254,845,26);label(b,283,845,'5',23)
 dr.rectangle((0,886,540,960),ink)
 for n,(key,s) in enumerate([('key_summon','Summon'),('helmet','Heroes'),('swords','Campaign'),('scroll','Quests')]):
  x=67+135*n
  if n==2:panel(b,x-66,874,132,84,'#7534c5','#f4c75c','#b878fd')
  else:panel(b,x-66,887,132,71)
  icon(b,key,x,902 if n==2 else 914,50 if n==2 else 35);label(b,x,943,s,22,'#ffea81' if n==2 else 'white')
 return b.convert('RGB')
screens=[home(3,f) for f in range(6)]
screens[0].resize((1080,1920),0).save(out/'Home.png')
gif(screens,out/'Home.gif')
grid=Image.new('RGB',(4*270,2*480),ink)
for i in range(7):grid.paste(home(i,0).resize((270,480),Image.Resampling.LANCZOS),((i%4)*270,i//4*480))
for y,s in enumerate(['STYLE A','HOME','7 CAMPAIGNS']):label(grid,945,665+y*48,s,34 if y!=2 else 22,'#ffdf85' if y!=1 else 'white')
grid.save(out/'Campaigns.png')
import base64,io
def url(im):
 stream=io.BytesIO();im.save(stream,'PNG')
 return 'data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
plates=[url(home(i,0,False)) for i in range(7)]
sprites={}
for uid in frames:
 path=out/'idle'/f'{uid}.png'
 sprites[uid]='data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
(out/'pixel_bg').mkdir(exist_ok=True)
for k in camps:
 name='bg_'+k+'.png'
 Image.open(out/'bg'/name).convert('RGB').resize((270,480),Image.Resampling.BOX).save(out/'pixel_bg'/name)
manifest=dict(fw=56,fh=48,cols=6,rows=1,pivotX=0.5,pivotY=0.125,fps=7,loop=True,shadow=False,items=list(frames),backgrounds=['pixel_bg/bg_'+k+'.png' for k in camps],positions540x960=slots)
(out/'home.json').write_text(json.dumps(manifest,indent=2))
page="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Style A · Home</title>
<style>*{box-sizing:border-box}body{background:#101122;color:#ebe9ff;font:16px system-ui;margin:0;display:flex;align-items:center;justify-content:center;min-height:100vh;gap:36px;flex-wrap:wrap;padding:14px}canvas{width:min(94vw,52vh,540px);image-rendering:pixelated;border-radius:12px}section{width:275px}small{letter-spacing:3px;color:#fdd273}select,button{display:block;width:100%;margin:8px 0 20px;padding:12px;border:1px solid #65618a;border-radius:9px;background:#272643;color:white;font:inherit}button{cursor:pointer;background:#ffcf4a;color:#191629;font-weight:bold}p{color:#bcbad9;line-height:1.6}</style>
<canvas id="game" width="540" height="960"></canvas><section><small>STYLE A / HOME</small><h1>Đội hình</h1>
<label>Campaign<select id="camp"></select></label><label>Nhóm hero<select id="party"><option>Rowan · Fern · Brunn · Pip · Mira</option><option>Bo · Nyx · Otto · Morrow · Jinx</option></select></label><label>Cấp tiến hóa<select id="tier"><option value="0">Phối hợp</option><option>1</option><option>2</option><option>3</option><option>4</option></select></label>
<button id="play">Tạm dừng idle</button><p>6 khung hình · 7 FPS<br>Chọn nền và cấp để kiểm tra từng đội hình. Các nút trong ảnh chỉ để minh họa.</p></section>
<script>
const names=NAMES,plates=PLATES,sprites=SPRITES,slots=SLOTS;
const get=id=>document.getElementById(id),ctx=get('game').getContext('2d'),camp=get('camp'),tier=get('tier'),party=get('party');
ctx.imageSmoothingEnabled=false;
names.forEach((v,i)=>camp.add(new Option((i+1)+' · '+v,i)));camp.value=3;
function load(s){let img=new Image;img.src=s;return img}
const scenes=plates.map(load);for(let k in sprites)sprites[k]=load(sprites[k]);
let tick=0,paused=false;
function paint(){
 const t=+tier.value,k=t===4?3:4;
 ctx.drawImage(scenes[+camp.value],0,0);
 const ids=+party.value?['hook','blade','tink','necro','luck']:['knight','bow','axe','mage','heal'];
 slots.forEach(([x,y],j)=>{
 let img=sprites['hero_'+ids[j]+'_f'+(t||[3,2,+party.value?3:2,2,2][j])];
 ctx.fillStyle='#21102e70';ctx.beginPath();ctx.ellipse(x,y,9*k,2*k,0,0,7);ctx.fill();
 ctx.drawImage(img,56*((tick+2*j+Math.floor(j/3))%6),0,56,48,x-28*k,y-42*k,56*k,48*k)
 });
}
get('play').onclick=()=>{paused=!paused;get('play').textContent=paused?'Tiếp tục idle':'Tạm dừng idle'};
window.onload=()=>{paint();setInterval(()=>{if(!paused){tick++;paint()}},1000/7);camp.onchange=tier.onchange=party.onchange=paint};
</script></html>"""
for key,val in [('NAMES',names),('PLATES',plates),('SPRITES',sprites),('SLOTS',slots)]:page=page.replace(key,json.dumps(val))
(out/'Preview.html').write_text(page,encoding='utf8')

row=Image.new('RGB',(176,44),'#ffdaa0')
for i in range(4):
 unit=frames[f'hero_knight_f{i+1}'][0]
 row.paste(unit,(i*44-6,-4),unit)
row.resize((1232,308),0).save(out/'Rowan.png')
