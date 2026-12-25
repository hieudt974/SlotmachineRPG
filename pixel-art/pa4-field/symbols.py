"""Draw the in-run icon set with the project's shape recipes and the PA4 material ramps."""
import runpy
import build as b
from build import (HERE, U, Forge, RAMP, ink, shade, coal, steel, sky, ice, lit, gold,
                   amber, bronze, wine, red, pink, blue, sea, mint, pearl, pi, cos, sin,
                   new, r, line, poly, cut, gem, spark, plate, put, preview, rgb, Image, np)

# These recipes build the eight hand-drawn studies without touching the review files.
studies=runpy.run_path(str(HERE.parent/'pa4-review/build.py'))['s'].composite()
def study(i):
    x=i%4*40;y=i//4*40
    return studies.crop((x,y,x+40,y+40))

class Material(Forge):
    def part(self,polys,col,ol=2,sh=2,hi=0,ink=ink):
        # Give large forms a lit plane without shrinking the smallest details.
        return super().part(polys,col,ol,sh,max(hi,1 if sh and ol else 0),ink)

def palette():
    for name,colors in dict(
        gold='af4420 ffae21 fff68f',steel='51517c 9bbbe4 f1fcff',iron='32304f 676e9f badff6',
        coal='24152d 423650 8b799c',red='891339 f03848 ff9960',rose='931544 ee3a73 ff9a91',
        leaf='0e5540 4cb94c cefa69',lime='376019 95df2f effea2',mint='008780 3fffb4 e2fff6',
        blue='242660 3366d7 7ae4ff',sky='2159b0 32c7ff ceffff',navy='151438 393790 8272e7',
        violet='41175c 8e39dc f2a9ff',plum='351339 6b2e87 dc74f5',pink='7c204f f156ad ffc6ed',
        white='8985b3 e2ecff ffffea',cream='ac6342 f6be72 fff5b1',bone='985864 ffdeb5 fffff1',
        orange='aa2836 fd7821 ffd948',magma='ce1740 ff6424 fff273',wood='70312f bf5b27 fdb459',
        brown='522135 8e4330 e98946',bark='421b30 7b3325 c26938',arc='4421ad 9451ff b6fbff'
    ).items():RAMP[name]=tuple('#'+c for c in colors.split())

def shape(f,size=40,rot=0):
    c=Material(size,size,size/2,size/2)
    with c.at(0,0,rot):f(c)
    return c.image()

def iconset():
    special={'key_summon':1,'chest_closed':2,'soul':3,'bag':1}
    for n,(f,size) in U.ICONS.items():
        if n in {'clock','gem','heart','home','mail','plus','speed1'}:continue
        new(size,size)
        if n in special:
            put('Icons',n,study(special[n]));continue
        if n=='chest_open':
            new(40,40)
            plate(6,2,28,14,wine,amber)
            r(9,5,22,8,shade)
            for x in (9,28):r(x,4,3,11,bronze)
            for x,y in [(10,15),(22,12),(28,15),(16,13),(20,17),(13,19)]:
                gem(x,y,gold,bronze)
            r(6,16,28,5,lit)
            b.im.alpha_composite(study(2).crop((0,18,40,40)),(0,18))
            for x,y in [(5,12),(30,8),(15,8)]:spark(x,y)
        else:
            b.im.alpha_composite(shape(f,size))
            if n=='helmet':
                poly(ink,10,5,13,1,23,1,26,5,22,4,16,9)
                line(red,12,5,16,2,22,2,19,4,16,7,width=2)
                line(pink,13,4,16,2,20,2)
            if n=='scroll':gem(size-8,size-8,red,wine)
            if n=='swords':gem(size//2,size//2)
            if n=='wall':r(size//2-1,8,3,5,wine);r(size//2,9,1,2,gold)
            if n=='skull_boss':spark(7,6)
            if n.startswith('medal_'):
                x=size//2;y=size//2+3
                cut(x-5,y-5,11,11,bronze,3)
                if n=='medal_tanker':poly(lit,x-3,y-3,x+3,y-3,x+2,y+1,x,y+4,x-2,y+1)
                elif n=='medal_support':spark(x,y,lit);r(x-1,y-1,3,3,lit)
                else:line(lit,x-3,y+3,x+3,y-3,width=2);line(lit,x-3,y-1,x+1,y+3)
        put('Icons',n,b.im)
    new(48,48);b.im.alpha_composite(study(0),(4,4));b.ui('slot_joker')
    for i,edge in enumerate(['#d77445',sky,gold,'#b489ff'],1):
        new(24,16)
        cut(0,1,24,14,ink,3);cut(1,2,22,12,edge);cut(2,3,20,10,'#241e39')
        for j in range(i):r(11-(i-1)*2+4*j,13,2,2,edge)
        r(4,2,4,1,lit);put('Props','lv_'+str(i),b.im)
    for kind,stroke in [('active','#52e6ff'),('passive','#87e366'),('attack','#ff9a43')]:
        new(16,16)
        if kind=='active':poly(stroke,9,1,14,1,9,6,13,6,4,15,6,9,2,9)
        if kind=='passive':poly(stroke,2,3,8,1,13,3,13,9,8,15,2,9);poly('#367262',8,3,12,4,11,9,8,12)
        if kind=='attack':poly(stroke,3,12,9,6,5,6,14,1,13,10,10,8,5,14)
        put('Icons','kind_'+kind,b.im)

def cards():
    def coins(c):
        U.coin(c,-5,4,11);U.coin(c,5,-5,11)
        U.txt(c,'X2','white',3)
    def lantern(c):
        c.st([(-6,-9),(0,-16),(6,-9)],2,2,'gold',sh=1)
        c.pg(U.P(-10,-9,10,-9,9,10,-9,10),'navy',sh=2)
        for y in (-10,11):c.st([(-10,y),(10,y)],4,4,'gold',sh=1)
        for x in (-4,4):U.flame(c,x,1,.44,'sky','mint','#ffffff')
    def crest(c):
        for side in (-1,1):
            for j in range(3):
                c.pg([(side*6,j*5),(side*(17-j*2),j*5-8),(side*(16-j*2),j*5-2),(side*5,j*5+5)],'gold',sh=1,ol=1)
        U.shield(c,0,0,1,'red','gold')
        c.pg(U.P(-5,-1,-2,-1,-2,-7,2,-7,2,-1,5,-1,0,6),'gold',ol=1,sh=1)
    def wildcard(c):
        c.pg(U.P(-13,-16,13,-16,13,16,-13,16),'gold',sh=2)
        c.pg(U.P(-10,-13,10,-13,10,13,-10,13),'plum',ol=1)
    def fuse(c):
        for radius in [15,12]:
            c.st([(radius*cos(a*.25),radius*sin(a*.25)) for a in range(-4,18)],2.6,2.6,'cream',sh=1,ol=1)
        U.bomb(c,0,-2,.85)
    recipes=dict(U.CARDS)
    recipes.update(slot_x2=coins,slot_echo_lantern=lantern,slot_golden_crest=crest,slot_wildcard=wildcard,slot_long_fuse=fuse)
    for n,f in recipes.items():
        if n=='card_generic':continue
        name=n[5:]
        new(40,40)
        if name in ['twisted_bell','powder_keg']:
            b.im.alpha_composite(study(6 if name=='twisted_bell' else 7))
        else:
            b.im.alpha_composite(shape(f,rot={'ban_stamp':-7,'double_ledger':8,'old_crown':-9,'echo_mirror':-12,'witch_torch':-9,'magic_lamp':6,'golden_lever':-10}.get(name,0)))
        if name=='black_note':
            plate(7,4,26,32,'#271a36',sky)
        if name in ('wildcard','black_note'):
            b.im.alpha_composite(study(0).resize((24,24),0),(8,8))
        if name=='ban_stamp':
            gem(20,15,red,wine);line(lit,18,13,22,17);line(lit,18,17,22,13)
        if name=='double_ledger':
            for x,y in [(29,22),(33,28),(26,32)]:cut(x,y,5,5,ink,1);r(x+1,y+1,3,3,gold)
        if name in ('old_crown','echo_mirror'):gem(20,20,'#61f2ff',blue)
        if name=='echo_mirror':
            for x in (11,27):
                for y in (10,24):spark(x,y)
        if name=='spare_battery':
            for y in (15,20,25):r(12,y,4,2,lit)
        if name=='copycap':
            for x in (4,31):line(ice,x,19,x+2,13,x+4,11,width=2)
        if name=='greedy_tail':line(lit,22,11,27,7,32,8,width=2)
        if name=='rewind_clock':gem(31,29)
        if name=='chalice':
            for y in (14,17,20):r(12,y,4,1,bronze)
        if name=='crooked_fang':
            for x,y,a in [(7,20,1),(32,27,-1)]:
                line(mint,x-4*a,y,x+4*a,y,width=2);poly(mint,x+6*a,y,x+a,y-4,x+a,y+4)
        if name=='witch_torch':line(mint,8,23,3,17,8,10);line(mint,31,9,36,15,31,21)
        if name=='clover':spark(6,27);spark(30,31)
        if name=='golden_lever':
            for x in (15,18,21):r(x,10,1,4,lit)
        if name=='resonant_anvil':spark(8,11)
        if name=='long_fuse':spark(12,5,amber)
        if name in ('joker_seed','torn_note','twin_cherries','rebound_axis','magic_lamp'):spark(32,8)
        if name in ('copycap','echo_lantern','chalice','joker_seed'):      # drawn too high for the middle of the cell
            high=b.im;b.im=Image.new('RGBA',(40,40));b.im.paste(high,(0,2))
        put('Cards',n,b.im)
        # Preserve contrast on the tiny strip using the strongest opaque colour per cell.
        a=np.array(b.im).reshape(20,2,20,2,4).transpose(0,2,1,3,4).reshape(20,20,4,4)
        score=a[...,3].astype(int)*3+a[...,:3].astype(int).sum(-1)//8
        score[:,:,0]+=64
        y,x=np.indices((20,20))
        tiny=a[y,x,score.argmax(2)].copy()
        tiny[a[...,3].sum(-1)<380]=0
        put('Cards','small_'+n,Image.fromarray(tiny))

def skills():
    for n,(f,tint) in U.SKILLS.items():
        new(40,40)
        top=tuple(min(255,int(v*1.42+34)) for v in rgb(tint))
        mid=tuple(int(v*.74) for v in rgb(tint))
        low=tuple(int(v*.36+6) for v in rgb(tint))
        cut(0,0,40,40,ink,6);cut(2,2,36,36,top,4);cut(3,3,34,34,low,3)
        poly(mid,4,26,28,4,35,4,35,14,12,35,4,35)
        line(mid,5,19,21,4,width=2);line(mid,20,35,35,21)
        r(6,2,7,1,ice)
        if n in ('shield_bash','fireball'):
            pic=study(4 if n=='shield_bash' else 5)
        else:
            pic=shape(f)
        # Clip long rays and weapons inside the bezel.
        mask=U.rr(40,40,3,3,37,37,3)
        pixels=np.array(pic)
        pixels[~mask]=0
        b.im.alpha_composite(Image.fromarray(pixels))
        if n in ('iron_skin','guard','guardian_banner','frost_arrows','twin_axes','grave_guard','bone_colossus','wild_card','power_shot','full_house'):
            spark(31,8)
        if n in ('chain_light','sanctuary','second_dawn'):spark(8,25,mint)
        if n in ('execute','whirlwind','shadowstep','reel_in','anchor_smash'):
            for i in range(2):line(top,5,31-i*5,12,25-i*5)
        put('Skills',n,b.im)

def symbols():
    saved=dict(RAMP)
    try:
        palette();iconset();cards();skills()
    finally:RAMP.update(saved)
    preview('skills',list(b.sheets['Skills'].values()),10,(42,42),3)
    preview('icons',list(b.sheets['Icons'].values()),10,(42,42),3)
    preview('cards',list(b.sheets['Cards'].values()),8,(42,42),3)

