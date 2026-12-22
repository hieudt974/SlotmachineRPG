import sys
from PIL import Image
A='../../SlotBattlerUnity/SlotBattler/Assets/Resources/Art/'
o=Image.new('RGB',(360*len(sys.argv[2:])+10*len(sys.argv[2:]),800));x=0
import json
it={i['id']:i for i in json.load(open(A+'units.json'))['items']}
us={'bg_meadow':['hero_knight_f1','hero_axe_f2','hero_bow_f3','mon_thorn_goblin','mon_thorn_boar'],'bg_mire':['hero_mage_f2','hero_blade_f1','hero_knight_f3','mon_mire_tadling','mon_mire_gnash'],'bg_desert':['hero_bow_f1','hero_axe_f4','hero_mage_f4','mon_sand_cactling','mon_sand_tyrant'],'bg_darkwood':['hero_bow_f4','hero_blade_f4','hero_mage_f1','mon_sand_mummy','mon_mire_hexer']}
w=Image.open(A+'Bg/wall.png')
for n in sys.argv[2:]:
    b=Image.open(A+'Bg/'+n+'.png').convert('RGB');
    if n in us:
        b.paste(w,(0,800-72-93+7),w)
        for k,u in enumerate(us[n]):
            i=it[u];s=Image.open(A+'Units/'+u+'.png').crop((0,0,i['fw'],i['fh']))
            if u[0]=='m':s=s.transpose(0)
            X,Y=[(110,560),(230,590),(170,630),(120,300),(230,260)][k];b.paste(s,(X-i['fw']//2,Y-i['fh']),s)
    o.paste(b,(x,0));x+=370
o.save(sys.argv[1])
