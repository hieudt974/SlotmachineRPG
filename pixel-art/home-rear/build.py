from rear import *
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
