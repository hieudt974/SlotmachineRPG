from pathlib import Path
import sys,json
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite
p=dict(zip('xdbslwogr',['#111324','#28304e','#495980','#8499b8','#c5d7e4','#ffffff','#ed9639','#ffe385','#fa3847']))
s=Sprite(32,32)
def draw(x,y,rows):
 for j,row in enumerate(rows.split()):
  for i,c in enumerate(row):
   if c!='.':s.px(x+i,y+j,p[c])
draw(5,19,"""
..xxxxxxxxxxxxxx
.xbbssssssbbdddbx
.xdddbbbbbbdddddxx
..xddxxxxxxddbbbsx
..xxxxxxxxxxxxxxxx
..xbsllsx..xbsssbx
.xbslllsbx.xbbsssbx
.xbbbbbbdx.xddddddx
.xxxxxxxx...xxxxxx
""")
draw(4,12,"""
....xxxxxxxxxxxxxx..xx
..xxslllllllllllsxxxwx
.xbssbbbbbbbbbbbsxlwsx
.xddxxxxxxxxxxxxsllsbx
.xdblwwwlllllllsbbbxx
.xdbssllsslllssdxsssx
.xdddblwddblwddxlllsbx
.xbbddssdddldddxssbbbx
.xssbdddddddddbbxxxxxx
.xbbbxbbbgggbbbx
..xxxxdddooodddx
""")
draw(2,0,"""
.....xxxxxxx
...xxsllllssxx
..xslwwssbbssbx
.xslsbbxxxxxbbx
.xsbxxx
.xbx
xxbx
xsbx
.xdx
..x
""")
draw(6,2,"""
.....xxxxxxxx
...xxsllllllsxx
..xslwwwwwllllsx
.xslwwwllllllllsx
.xslwllllllllllsx
xbslllllllllllssbx
xbsslllllllsssssbx
xbbssssssssssbbbdx
xbbsbbbbbbbbbbdddx
xdbslxxxxxxxxxxxx
xdbslxxrrrxxxrrxx
.xdbslxxrrxxxrxx
..xdbslxxxxxxxxx
...xdbsssgxgxgxx
.....xxbbgxgxgx
.......xxxxxxx
""")
draw(10,7,"""
x..............x
xgx...........xgx
xggxxx.......xggx
.xogggxxxxxxxgox
..xxoogggrrggox
....xxxxoroxxx
........xxx
""")
draw(1,11,"""
..xx
..xwx
x.xwlxx
xlxlllsxx
xwlslllsbx
.xsbslwwlsx
..xxsllllsx
...xbsssssx
...xdbbbbx
..xsxxxxx
..xlllsbx
..xsssbbx
...xbbdx
....xxx
""")
draw(20,10,"""
..........xx
.........xwx
........xwlx
.......xwllx
......xwllsx
.....xwllsbx
....xwllsbx
...xwllsbx
..xwllsbx
.xxllsbx
.xgxsbx
.xogxxx
..xgrgggx
.xsxooox
xlsbxxx
xsbx
.xx
""")
draw(13,11,'ggggrrgggg xxxxroxxxx xrrrxxxrrx xxrrxxxrxx')
s.save_png('B.png')
s.save_png('B-12x.png',scale=12)
im=Image.open('B.png').convert('RGBA')
art=root/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art'
units={a['id']:a for a in json.loads((art/'units.json').read_text())['items']}
def frame(name):
 a=units['hero_'+name]
 return Image.open(art/'Units'/('hero_'+name+'.png')).convert('RGBA').crop((0,0,a['fw'],a['fh']))
out=Image.new('RGB',(600,164),'#94c96c')
for i,u in enumerate([frame('whirl_axe'),frame('banner_guard'),im.resize((96,96),0),frame('prism_caster'),frame('spark_sage')]):
 u=u.crop(u.getbbox())
 x=60+120*i
 if i==2:ImageDraw.Draw(out).ellipse((x-29,115,x+29,130),'#689852')
 out.paste(u,(x-u.width//2,130-u.height-(6 if i==2 else 0)),u)
out.resize((1200,328),0).save('current.png')
old=Image.open(root/'ArtSource/previews/heroes.png')
out=Image.new('RGB',(160,32),'#5a8a4a')
for i,n in enumerate([1,0,None,3,4]):
 if n is None:out.paste(im,(64,3),im)
 else:out.paste(old.crop((0,n*192,192,n*192+192)).resize((32,32),0),(32*i,0))
out.resize((1120,224),0).save('classic.png')



