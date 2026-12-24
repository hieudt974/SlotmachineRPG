from pathlib import Path
import sys,random,math,json,shutil
from PIL import Image,ImageDraw,ImageOps
base=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(base.parent/'.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite
assets=base.parent/'SlotBattlerUnity/SlotBattler/Assets'
tiny=assets/'3rdPartyAsset/Tiny Swords (Free Pack)'
src=assets/'Resources/Art'
out=base/'art'
units=json.loads((src/'units.json').read_text())['items']
for n,m in enumerate(units):
 sheet=Image.open(src/'Units'/(m['id']+'.png')).convert('RGBA')
 sheet.save(out/f'u{n}.png')
 i=sheet.crop((0,0,m['fw'],m['fh']))
 i.crop(i.getbbox()).save(out/f'p{n}.png')
(base/'units.json').write_text(json.dumps(units,indent=1))
for name in 'gold diamond helmet swords gear scroll chest_closed chest_open key_summon lock refresh heart skull_boss star_gold energy gem role_tanker role_attacker role_support arrow_up patrol info soul gift speed2'.split():
 shutil.copy(src/'Icons'/(name+'.png'),out)
flower=Sprite(5,6)
flower.line(2,2,2,5,'#337c44')
flower.line(2,5,4,4,'#51983d')
flower.rect(1,0,2,2,'#fffbd8')
flower.rect(0,1,3,1,'#fffbd8')
flower.px(2,1,'#ffab38')
flower.save_png(str(out/'flower.png'))
def piece(name,width,frame):
 i=Image.open(next(tiny.rglob(name+'.png'))).convert('RGBA')
 i=i.crop((0,0,i.width//frame,i.height))
 i=i.crop(i.getbbox())
 return i.resize((width,round(width*i.height/i.width)),0)
for k,(dark,light) in enumerate([('#134558','#ecff85'),('#863946','#ffe68b'),('#133c77','#d5ffff'),('#24204c','#c699ff'),('#481e41','#ff974f')]):
 rng=random.Random(700+k)
 r=rng.randint
 bg=Image.new('RGBA',(240,228),'#96d857')
 d=ImageDraw.Draw(bg)
 for j in range(720):
  x,y=r(-10,240),r(-5,228)
  d.rounded_rectangle((x,y,x+r(4,19),y+r(2,8)),2,rng.choice(['#90d450','#9ddd56','#a4df5a']))
 for y in range(228):
  x=120+int(9*math.sin(y/37+k))
  w=30+int(5*math.sin(y/13))+r(0,4)
  d.line((x-w,y,x+w,y),'#e8c179')
 for j in range(1150):
  x,y=r(0,238),r(0,227)
  if abs(x-120-int(9*math.sin(y/37+k)))<30+int(5*math.sin(y/13)):
   d.rounded_rectangle((x,y,x+r(2,10),y+r(1,4)),1,rng.choice(['#efcd87','#ddb571','#f4d18a']))
  else:
   d.line((x,y,x+1,y+2,x+3,y-1),rng.choice(['#77bf47','#c6ed6b']))
   if j%11==0: bg.alpha_composite(Image.open(out/'flower.png'),(x,y))
 for side in [0,1]:
  for y in range(-15,250,19):
   x=r(-10,12)
   if side:x=240-x
   i=piece('Tree'+str(r(1,4)),r(47,64),8)
   d.ellipse((x-33,y-6,x+33,y+14),'#589847')
   bg.alpha_composite(i,(x-i.width//2,y-i.height+6))
   i=piece('Bushe'+str(r(1,4)),r(16,28),8)
   bg.alpha_composite(i,(x+(10 if not side else -33),y-16))
 if k: bg=ImageOps.colorize(bg.convert('L'),dark,light,blackpoint=45,whitepoint=222).convert('RGBA')
 for y,col in [(39,'Red'),(204,'Blue')]:
  i=Image.open(tiny/f'Buildings/{col} Buildings/Tower.png').convert('RGBA')
  i=i.crop(i.getbbox()).resize((40,62),0)
  for x in [1,199]:bg.alpha_composite(i,(x,y-47))
 bg.convert('RGB').quantize(128).save(out/f'map{k}.png')
