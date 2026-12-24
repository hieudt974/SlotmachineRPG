from pathlib import Path
import sys
root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import hex2rgba
from PIL import Image,ImageDraw
im=Image.new('RGBA',(24,24))
d=ImageDraw.Draw(im)
ink,wood,dark,light,straw,red,cream,shade=map(hex2rgba,'#281a29 #a25836 #603036 #ffe184 #e69b42 #c3363d #fff0c0 #832332'.split())
def box(x,y,w,h,c):
    d.rectangle((x,y,x+w-1,y+h-1),c)
box(5,21,14,3,ink);box(6,22,12,1,wood)
box(9,3,6,19,ink);box(10,4,4,18,dark);box(10,4,2,18,wood)
box(1,9,22,5,ink);box(2,10,20,3,wood);box(2,10,20,1,straw)
for x in (3,19):
    box(x,8,2,7,ink);box(x,9,1,5,light)
box(8,1,8,7,ink);box(7,2,10,5,ink);box(8,2,8,5,straw);box(9,2,6,2,light)
for x in (9,13):box(x,4,2,2,ink)
box(7,7,10,3,ink);box(8,8,8,1,red)
for r,c in enumerate([ink,shade,red,cream,cream,red]):
    d.ellipse((5+r,8+r,17-r,20-r),fill=c)
im.resize((48,48),Image.Resampling.NEAREST).save(root/'SlotBattlerUnity/SlotBattler/Assets/Resources/Art/Props/training_dummy.png')
im.resize((192,192),Image.Resampling.NEAREST).save(Path(__file__).with_name('preview.png'))
