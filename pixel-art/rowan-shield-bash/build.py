from pathlib import Path
import sys
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite
from PIL import Image, ImageDraw

colors = dict(zip('ABCDEFGHIJKLMNOPQRUVWXYZ', ['#'+v for v in
    '0b0712 f07a22 ffb850 a8380f 7e8cb4 b9c6e0 46507a ffffff 43211f 7a4027 ffc794 1b1226 d9875a b06f3a 1d2f86 2c5fd6 5fa8f8 f6c232 245dda 43ceff b9fcff ffe28e 192039 35496c'.split()]))
def stamp(x,y,*rows):
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c!='.': s.px(x+i,y+j,colors[c])
def poly(c,*pts): s.polygon(list(zip(pts[::2],pts[1::2])),colors[c])
def line(c,*pts): s.line(*pts,colors[c])
def oval(c,*pts): s.ellipse(*pts,colors[c])

def knight(f,x,y):
    # Boots, tunic, sword held low behind the shoulder
    rear=[13,11,18][f]
    lift=3 if f==1 else 0
    fore=[23,27,34][f]
    poly('A',rear,29-lift,x,22,fore,26,fore+2,30,fore-3,30,x,27,rear+2,30-lift)
    if f: poly('O',rear+1,28-lift,x-4,24,x-3,26,rear+3,28-lift)
    stamp(rear-2,27-lift,'AAAAA','ANJJA','AIIIA','AAAAA')
    stamp(fore-2,27,'AAAA.','ANNJA','AJJIA','AAAAA')
    stamp(x-7,y+9,'...AAAAAAAAAA','..AOPPPQQQPPA','.AOPPPPQQPPOA','AOOOPPPPPPOA','AIJJJRRJJJA','.AAAAAAAAA')
    stamp(x-16,y+10-lift,'........A....','AAAAAAAAFAAAA','AHHHHHHHRAJJA','.AEFFFFFRAIIA','..AAAAAARAAA','........A')
    stamp(x-8,y+9-lift,'..AAAAA','.AEFFEA','AGEFFGA','.AIIJA','..AAA')
    plume = [
        ('..AAAA','.ABBCCA','ABCCBBA','ADBAABBA','.AA..ADA'),
        ('AAAAAAA','ABCCCBBAA','.ADDBCCCBA','..AAAAADDA'),
        ('..AAAAAAAA','AAABCCCCBBAA','ADDBBBBBCCBBA','..AAAAAAADDDA')][f]
    stamp(x-6+f,y-2,'AAA','ABA','ADA')
    stamp(x-len(plume[-1])-1+f,y-(4 if f==0 else 3),*plume)
    stamp(x-7+min(f,1),y,'....AAAAAAA','..AAEEEFEEEAA','.AGEFFFFHHFFEA','.AGEFFFFHHFFFA',
          'AGGGEEEEEEEFFEA','.AIIJJJJJJJJAAA','.AIJKMKKKKMKA','.AIJKKLKKLHKA',
          '.AIIKHLKKLHKA','..AIMKKKKKKMA','...AAAAAAAAA')
    stamp(x+4,y+10,'AAAAAAA','AEFFFGA','AGGEJJA','AAAAAAA')

def buckler(x,y,r,h,f):
    for i,c in enumerate(['A','J','N']):
        oval(c,x-r+i,y-h+i,x+r-i,y+h-i)
    line('C',x-2,y-h+1,x+1,y-h+1)
    for dx in [-2,2]:
        line('J',x+dx,y-h+3,x+dx,y+h-3)
    stamp(x-2,y-2,'.AAA.','AEHFA','AFFEA','AEGGA','.AAA.')
    if f:
        for i,c in enumerate(('U','V','W')):
            line(c,x+1,y-h-1+i,x+r+1-i,y-h+3)
            line(c,x+r+1-i,y-h+3,x+r+1-i,y+h-3)
            line(c,x+r+1-i,y+h-3,x+1,y+h+1-i)

strip=Image.new('RGBA',(168,36))
board=Image.new('RGB',(172,38),'#101528')
d=ImageDraw.Draw(board)
for f in range(3):
    s=Sprite(56,36)
    oval('Y',10,29,36,32)
    if f:
        for a,b,c in [(4,17,28),(8,21,29),(1,25,24),(6,29,19)]:
            line('U',a,b,c,b)
            line('V',a+6,b-1,c,b-1)
        poly('Z',4,27,12,29,9,25,19,30,7,30)
    if f==0:
        knight(f,17,15)
        buckler(26,25,5,5,f)
        stamp(29,17,'..W..','..H..','WHHHW','..H..','..W..')
    if f==1:
        knight(f,24,12)
        buckler(33,20,4,7,f)
    if f==2:
        poly('U',30,3,42,10,46,17,45,25,33,34,39,24,39,13)
        poly('V',32,4,43,13,44,23,36,31,41,21,40,13)
        poly('W',36,8,43,14,44,21,39,27,41,18)
        poly('X',41,17,50,9,46,16,53,17,47,20,52,26,41,22)
        poly('H',42,11,44,17,49,14,46,18,51,18,46,19,48,22,44,21,42,26)
        for a,b in [(44,6),(50,27),(53,12),(33,31)]:
            stamp(a,b,'.R','X.')
        knight(f,28,13)
        buckler(37,19,5,8,f)
    art=s.composite()
    strip.paste(art,(56*f,0))
    left=1+57*f
    d.rectangle((left,1,left+55,36),'#252e4a')
    d.line((left,32,left+55,32),'#303c5b')
    board.paste(art,(left,1),art)
strip.save(here/'poses.png')
board.resize((1376,304),Image.Resampling.NEAREST).save(here/'concept.png')



