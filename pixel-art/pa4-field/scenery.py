"""Camp-specific battlements, set pieces and quiet combat lanes."""
import build as b
from build import (B, Image, np, ink, shade, coal, steel, sky, ice, lit, gold, amber, bronze,
                   wine, red, pink, blue, sea, mint, pearl, pi, cos, sin, sqrt, random, new,
                   r, line, poly, cut, gem, spark, plate, rail, put, preview, rgb)

camps=[
    ('meadow','#ae293c','#fa7058','#78995e','10001/11011/01110/00100/01110/00100'),
    ('mire','#13676c','#4ad7a8','#4b746a','00100/01110/01010/11011/01110/00100'),
    ('desert','#ac4b28','#ff9954','#c69868','00100/10101/01110/11011/01110/10101'),
    ('redrock','#87303c','#ee6546','#ae654b','11111/01010/00100/01010/10001/00000'),
    ('darkwood','#543688','#b797ff','#494c73','01110/11000/11000/11001/01110/00000'),
    ('hideout','#8b2143','#ff5e63','#6c6259','10001/01010/00100/01110/10101/00000'),
    ('fortress','#2a4889','#59c1ff','#99abc6','10101/11111/01110/01110/00000/01110')
]
def crest(x,y,i):
    for j,row in enumerate(camps[i][4].split('/')):
        for k,bit in enumerate(row):
            if bit=='1':r(x-5+2*k,y+2*j,2,2,lit if j<3 else gold)
def wall(i):
    new(360,72)
    flag,hi=camps[i][1:3]
    base=['#615572','#395264','#97633c','#774153','#484772','#64434a','#596895'][i]
    ridge=['#a9a0ac','#7fafa7','#efc183','#d39275','#968fc0','#c18168','#badaee'][i]
    r(0,19,360,53,ink)
    for j in range(4):
        for x in range(-(j%2)*16,360,32):
            y=21+j*13
            r(x,y,32,12,coal);r(x+1,y,30,10,base)
            if (x//16+j)%3==0:r(x+1,y,30,10,tuple(v+13 for v in rgb(base)))
            r(x+1,y,30,2,ridge);r(x+2,y,7,1,ice if i==6 else '#c8ae96')
            r(x+2,y+2,2,6,ridge);r(x+24,y+8,6,2,coal)
            if (x//16+j)%5==1:line(coal,x+17,y,x+15,y+2,x+16,y+3,x+13,y+5)
    r(0,20,360,5,coal);r(0,25,360,1,ink)
    for x in range(-4,360,26):
        plate(x,8,16,15,base,ridge);r(x+2,10,12,2,ice if i==6 else ridge)
    for x in (14,318):
        plate(x,3,28,69,base,ridge)
        r(x+9,25,9,24,ink);r(x+11,26,2,20,ridge)
        rail(x-2,15,32);rail(x-2,56,32)
        r(x+5,22,2,30,ridge)
    for x in (83,277):
        for j in range(43):
            w=13-max(j-30,0)
            r(x-w-2,8+j,2*w+4,1,ink);r(x-w,8+j,2*w,1,flag)
            r(x-w+1,8+j,2,1,hi);r(x+w-3,8+j,2,1,shade)
        rail(x-16,8,32);crest(x,22,i)
        for a in (x-13,x+13):gem(a,10)
    for j in range(24):
        w=int(sqrt(576-j*j))
        r(175-w,34-j,2*w+10,1,ink);r(177-w,36-j,2*w+6,1,ridge);r(179-w,39-j,2*w+2,1,base)
    plate(153,29,54,44,'#392034',ridge)
    for a in range(6):
        r(157+a*8,32,7,37,'#804136');r(157+a*8,32,1,36,'#c47343')
    for j in (35,56):
        rail(155,j,50);gem(160,j+2);gem(199,j+2)
    r(179,31,2,40,ink);plate(169,12,22,22,shade,gold);crest(180,17,i)
    put('Bg','wall_bg_'+camps[i][0],b.im)
    new(20,24)
    poly(ink,0,0,19,0,19,17,10,23,0,17)
    poly(flag,2,2,17,2,17,16,10,21,2,16)
    rail(0,0,20);crest(10,5,i)
    put('Icons','flag_bg_'+camps[i][0],b.im)

def post(i,side,variant):
    new(42,66);_,flag,hi,_,_=camps[i]
    # Perspective faces of a timber, standing stone or ice slab.
    def beam(x,y,w,h,base,edge,shadow):
        cut(x,y,w,h,ink);r(x+2,y+2,w-4,h-4,base);r(x+2,y+2,w-4,2,edge)
        r(x+2,y+4,2,h-7,edge);r(x+w-5,y+4,3,h-6,shadow)
    def timber(x,y,h):
        beam(x,y,12,h,'#854133','#ca7043','#562536')
        for j in (y+5,y+h-9):
            r(x-1,j,14,4,ink);r(x,j,12,2,steel);r(x+2,j,3,1,sky)
    def braid(x,y):
        for j in range(3):line('#eaa65c',x,y+j*3,x+9,y-2+j*3,width=2)
    if i in (0,4):
        a='#542743' if i==0 else '#262240'
        for w,c in [(9,ink),(6,a),(2,'#974552' if i==0 else '#53456e')]:
            line(c,3,57,14,42,14,27,26,17,23,6,width=w)
            line(c,14,42,28,33,31,25,width=w//2+1)
        for x,y in [(15,36),(25,14),(28,32),(8,48)]:
            poly(ink,x-2,y,x+7,y-9,x+5,y+1);poly(flag,x,y,x+5,y-6,x+3,y)
        if i==0:
            for x,y in [(6,29),(12,21),(12,52),(26,43),(2,19)]:
                poly('#274345',x-5,y,x,y-12,x+4,y-4,x+11,y-7,x+4,y+3)
                line('#8ab951',x-3,y-1,x,y-9,x+2,y-4,width=3)
                line('#43814b',x+1,y,x+8,y-5,width=3)
        else:
            b.d.ellipse((6,9,21,24),'#b2b8ed');b.d.ellipse((10,8,23,21),'#47406f')
            for a in (10,26,32):r(a,56-a,2,2,'#80a8dc')
    elif i==1:
        timber(8,20,42);braid(9,38)
        for x,y in [(21,44),(5,27),(14,12)]:
            r(x-2,y,5,12,'#302644');r(x-1,y,2,9,'#6cbeaa')
            cut(x-9,y-6,19,10,ink,4);cut(x-8,y-5,17,7,'#206978',3)
            r(x-6,y,13,2,mint);r(x-4,y-4,5,2,hi)
    elif i in (2,6):
        m,t,h=('#c88649','#ffda82','#82433a') if i==2 else ('#6275ab','#c7efff','#3b4172')
        beam(5,12,22,46,m,t,h);beam(1,47,31,12,m,t,h);beam(2,6,28,11,m,t,h)
        line(h,16,15,12,20,17,24,13,29,width=2)
        cut(8,28,16,17,coal,3);crest(16,30,i)
        if i==6:
            poly(hi,22,51,34,26,37,44,30,55);line(ice,23,49,34,26,31,40,width=2)
            cut(1,4,28,8,ice);r(6,10,3,6,ice)
        else:line(t,2,58,19,54,37,59,width=3)
    else:
        timber(7,11,52);timber(21,32,28)
        if i==3:
            line(ink,2,45,29,15,width=9);line('#ac6438',2,45,29,15,width=6)
            for x,y in [(13,50),(21,56),(29,49)]:
                poly('#41274d',x-6,y,x+1,y-19,x+6,y-9,x+4,y+3)
                poly('#9555d6',x-4,y,x+1,y-16,x+3,y-9,x+2,y)
                line('#f1baff',x-3,y-5,x+1,y-16)
        else:
            braid(8,42);line(ink,3,9,33,19,width=4)
            poly(flag,12,13,32,19,28,34,24,28,21,37,14,30);line(hi,12,14,30,20,width=2)
            crest(21,18,i)
    return b.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if side else b.im

def scenery():
    for i,(name,flag,hi,ambient,_) in enumerate(camps):
        wall(i)
        # Draw the project's terrain primitives, balancing ground and border values separately.
        a=B.ALL['bg_'+name]()
        y,x=np.indices(a.shape[:2])
        k=.05+np.clip((np.minimum(x,359-x)-28)/36,0,1)*[.07,.21,.11,.26,.07,.13,.29][i]
        if i==6:
            for row in range(110,B.WALL-60,190):
                k[np.hypot(x-180,(y-row)*1.5)<48]=.70
        if i==3:k[abs(x-180)<39]=.5
        if i==2:
            drift=(abs(x-180)<54)&(np.sin(y*.073+x*.02)>.5)
            k[drift]=.67
        if i==0:k[(a[:,:,0]>155)&(a[:,:,1]<110)&(x>44)&(x<316)]=.65
        a=(a*(1-k[...,None])+np.array(rgb(ambient))*k[...,None]).astype('uint8')
        out=Image.fromarray(a).convert('RGBA')
        for side in range(2):
            for j,y0 in enumerate((76,278,512)):
                dx=(j+i+side)%3*5
                out.alpha_composite(post(i,side,j),(318+dx if side else -dx,y0+side*82+i*4))
        put('Bg','bg_'+name,out)
    # Dusk camp. The canopy stays above the campaign board on taller phones.
    back=Image.fromarray(B.home()).convert('RGBA')
    new(360,800)
    for x in range(360):
        y=94+int(28*abs(sin(x*pi/180)))
        r(x,y,1,2,shade)
        if x%24==12:
            r(x,y+1,1,7,ink)
            cut(x-5,y+5,11,14,ink)
            cut(x-4,y+7,9,10,amber)
            r(x-2,y+8,5,7,lit);r(x-3,y+18,7,1,bronze)
        elif x%24==0:
            poly(wine,x-6,y+2,x+6,y+2,x,y+18)
            line(gold,x-6,y+2,x,y+18,x+6,y+2)
    for x,s in [(0,1),(359,-1)]:
        for y in (235,478,620):
            poly('#692039',x,y,x+s*36,y+120,x,y+113)
            line(gold,x,y,x+s*36,y+120,width=2)
            line('#e45332',x,y+12,x+s*8,y+94,width=4)
    back.alpha_composite(b.im);put('Bg','bg_home',back)
    preview('walls',[a for n,a in b.sheets['Bg'].items() if n.startswith('wall_')],1,(360,74),2)
    preview('grounds',[a for n,a in b.sheets['Bg'].items() if n.startswith('bg_') and n!='bg_slot'],4,(364,804))

