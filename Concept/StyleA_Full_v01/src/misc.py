"""Summons, projectiles and slot symbols. Projectiles fly right. Slot symbols: front view, 16x16 with the outline."""
from pal import flip
from heroes2 import *

turret = [("..g...g..\n.gG..Ggg.\ngG..G..gg", 1, 8), ("""
....a......
...aat.....
.Rrrrrrq...
Rrrrrrrrq..
RryyrrrrrR.
RryyrrrrrR.
RRrrrrrrRR.
.RRRRRRRR..
""", 0, 0), ("ggghhyw\nGggghyy", 8, 2), ("ggghhyw\nGggghyy", 8, 5)]
flamer = [("..g...g..\n.gG..Ggg.\ngG..G..gg", 1, 8), ("..o\n.oi\nOoi\nOoo\nOOo\n.OO", -3, 1), ("""
...gggg...
.ggghhhhg.
GgggghhhhG
GggrrgghhG
GggrrggghG
GGgggggggG
.GGGGGGGG.
""", 0, 1), ("mmmyy\nmmmyy\nNnnYY", 9, 3), ("..o.\n.oyo\noylw\n.oyo\n..o.", 14, 2)]
barricade = [("..w..\n.hw..\n.hhw.\nghhw.\nghhhw", 0, -4), ("..w..\n.hw..\n.hhw.\nghhw.\nghhhw", 5, -4), ("..w..\n.hw..\n.hhw.\nghhw.\nghhhw", 10, -4), ("..w..\n.hw..\n.hhw.\nghhw.\nghhhw", 15, -4), ("""
nmmmmmmmmmmmmmmmmmmn
nnnnnnnmmyymmnnnnnnn
NNNNNNnnyllynnNNNNNN
nmmmmmmmyllymmmmmmmn
nnnnnnnnmyymnnnnnnnn
NNnnNNNNNNNNNNNnnnNN
.GGG............GGG.
""", 0, 1)]
titan = [("GgghH\n.Ggh.\n.Ggh.\n.Ggh.\n.Ggh.\n.Ggh.".replace("H","h"), -4, 0), ("vw\nVv", -3, -4), ("v", -4, -7), ("""
......rq......
.....rrqq.....
....RrrrqR....
...gggghhhg...
..GggggghhhG..
..GzzzzzzzzG..
..GzyyzzyyzG..
..GzyyzzyyzG..
..GGggggghGG..
..YyyyyyyylY..
.Yyyyyyyyyylly
YyyyyGGGyyyylly
YyyyGryrGyyyylY
YyyyGyryGyyyyyY
YyyyGryrGyyyyyY
YYyyyGGGyyyyyYY
.YYyyyyyyyyyYY.
..YYYyyyyyYYY..
..Yyyyy.yyyyy..
.YYyyyy.yyyyll.
""", 0, -4), ("gg..\nggh.\nGggy\n.yyy\nyyyl\nYyyy\nYYyy\n.YY.", -6, 6), (".ggh\n.ggh\nyggg\nyyyl.\nyyyll\nYyyyy\nYYyyY\n.YYY.", 14, 6)]
skeleton = [("""
....zzzZZ....
..zzzzzzZZZ..
.zzzzzzzzZZZ.
.zzzzzzzzzZZ.
zzzzzzzzzzzZZ
.EEEEEEEEwwE.
.LEkkEEkkEEE.
.LEkjEEkjEEE.
.LEkkEEkkEE..
..LEEkEEEE...
...LkEkEk....
..EVvvvvvE...
..EVkvkvvE...
...VvvvvV....
...LL..EE....
""", 0, 0), ("..w\n.hw\n.hw\n.hw\nyyy\n.EE", 11, 5)]
colossus = [("E...\nEE..\nLEE.\n.LEE\n..LE", -3, -6), (flip("E...\nEE..\nLEE.\n.LEE\n..LE"), 13, -6), ("""
...EEEEEEEww...
..EEEEEEEEEww..
.LEkkkEEEkkkEE.
.LEkjkEEEkjkEE.
.LEkkkEEEkkkEE.
.LLEEEkkEEEEEL.
..LEkEkEkEkEL..
.zLLEEEEEEELLz.
EEzzzzzzzzzzzEE
EEEEEEjjEEEEEEE
zzzzzjHHjzzzzzz
LEEEEjHwjEEEEEL
.zzzzjjjjzzzzz.
.LLEEEjjEEEELL.
..zzzzzzzzzzz..
...LEEEEEEEL...
...LLEE.EEEE...
..LLEEE.EEEEE..
""", 0, -4), (".EE.\nEEEE\nLEEE\nLLEE\n.EE.\nLEEE\nLEEE\n.LL.", -6, 3), (".EE.\nEEEE\nLEEE\nLLEE\n.EEE\nLEEE\nLEEE\n.LL.", 16, 3), ("..EE.\n..EEE\nEE.EE\nEEEEE\n.LEE.\n.LE..\n.LE..\n.LE..\n.LE..", 19, -2)]
tentacle = [("""
....ppuu...
..PppuUuu..
.PppuA.Puu.
.PpuA...uu.
.PppuA.....
..PppuA....
...PppuA...
....PppuA..
....PppuA..
...PppuA...
..PppuA....
..PppuuA...
.PPpppuuA..
.PPpppuuA..
""", 0, 0), ("""
j..........j
jj.JHaaH..jj
.JjjHHHHjjJ.
..JJjjjjJJ..
""", 0, 11)]
SUMMONS = [("sum_turret", "Turret", "Otto", turret), ("sum_flamer", "Flamer", "Otto", flamer), ("sum_barricade", "Barricade", "Otto", barricade), ("sum_titan", "Steam Titan", "Otto", titan),
           ("sum_skeleton", "Skeleton", "Morrow", skeleton), ("sum_colossus", "Bone Colossus", "Morrow", colossus), ("sum_tentacle", "Tentacle", "Bo", tentacle)]

def arrow(f, F, h='hw', s='m'):
    a, b = h
    return [(f"""
{F}{f}.....{a}.
.{f}{f}{s}{s}{s}{s}{b}{b}
{F}{f}.....{a}.
""", 0, 0)]
def orb(d, m, l):
    return [(f"""
......{d}{m}{m}{d}.
...{d}.{d}{m}{l}w{l}{d}
{d}.{d}{d}{m}{m}{l}ww{m}
.{d}.{d}{m}{m}{l}{l}{l}{m}
...{d}.{d}{m}{m}{m}{d}
......{d}{d}{d}{d}.
""", 0, 0)]
def bomb(a, b, mark=None):
    m = mark or a
    return [("..l\n.oy\nn..", 5, -3), (f"""
..{a}{a}{a}..
.{a}w{a}{a}{b}.
{a}{a}{a}{m}{a}{a}{b}
{a}{a}{m}{m}{m}{a}{b}
{a}{a}{a}{m}{a}{a}{b}
.{a}{a}{a}{a}{a}.
..{a}{a}{a}..
""", 0, 0)]
def rock(a, b, c, v=None):
    v = v or b
    return [(f"""
..{b}{b}{c}..
.{b}{b}{c}w{c}.
{a}{b}{b}{b}{c}{c}{b}
{a}{b}{v}{b}{b}{c}{b}
{a}{a}{b}{v}{b}{b}{b}
.{a}{a}{b}{v}{b}.
..{a}{a}{a}..
""", 0, 0)]
def pot(m, d, s):
    return [(f"""
.yyyyy.
..{d}{m}{m}..
.{d}{m}{m}{m}{m}.
{d}{s}{s}{s}{s}{s}{m}
{d}{d}{m}{m}{m}{m}{m}
.{d}{d}{m}{m}{m}.
..{d}{d}{d}..
""", 0, 0)]
def feather(d, m, l):
    return [(f"""
..{m}{m}{l}{l}..
{d}{m}{m}{m}{l}{l}{l}w
.{d}{d}{m}{m}{m}..
""", 0, 0)]
def comet(d, m, l):
    return [(f"""
{d}{m}{m}{m}{m}{l}{l}.
.{d}{d}{m}{l}ww{l}
{d}{m}{m}{l}wwww
.{d}{d}{m}{l}ww{l}
{d}{m}{m}{m}{m}{l}{l}.
""", 0, 0)]
SHOTS = [
 ("Hero", [
  ("arrow", "Tên thường", arrow('r', 'R')), ("arrow_frost", "Tên băng", arrow('b', 'B', 'ta')), ("arrow_leaf", "Tên lá", arrow('f', 'd', 'hf')), ("arrow_thorn", "Tên gai", arrow('F', 'd', 'fF', 'd')),
  ("arrow_power", "Tên nạp lực", [("RRr......yy..\n.Rrr.....Yyy.\nyyymmmmmmyyyl\n.Rrr.....Yyy.\nRRr......yy..", 0, 0)]),
  ("knife", "Dao ném", [("..y....\nnnyhhww\n..ygg..", 0, 0)]), ("knife_venom", "Dao độc", [("..y....\nnnyFFfw\n..ydd..", 0, 0)]),
  ("harpoon", "Lao móc", [("yy.......ww..\n.ymmmmmmghhww\nyy.......gg..", 0, 0)]),
  ("fireball", "Cầu lửa", [(".r.r..roooo..\n...rrooyyyyo.\nr.rrooyyllyyo\n.r.rooylwwlyo\nr.rrooyylwlyo\n...rrooyyyyo.\n.r.r..roooo..", 0, 0)]),
  ("orb_arcane", "Cầu phép", orb('P', 'u', 'U')), ("orb_ice", "Cầu băng", orb('B', 't', 'a')), ("orb_fire", "Cầu than", orb('R', 'o', 'y')), ("orb_holy", "Cầu thánh", orb('Y', 'y', 'l')), ("orb_sun", "Cầu mặt trời", orb('J', 'j', 'l')), ("orb_poison", "Cầu độc", orb('D', 'f', 'F')),
  ("skull_bolt", "Đầu lâu", [("J..j.jEEEE.\n.jjjjEEEEwE\nj.jjjEkEEkE\n.J.jjEkEEkE\nj.jjjLEEkEE\n.J..j.EkEk.", 0, 0)]),
  ("bolt", "Đinh tán", [("nn...g.\n.nmmhhw\nnn...g.", 0, 0)]), ("shell", "Đạn pháo", [("Ryyyy.\nryyyll\nryyyyl\nRYYYY.", 0, 0)]), ("dynamite", "Thuốc nổ", [("..l\n.oy\nn..", 8, -3), ("Rrryrrq\nrrrlrrw\nrrryrrr\nRRRYRRR", 1, 0)]),
  ("bomb", "Bom", bomb('z', 'Z')), ("boulder", "Đá tảng", rock('4', '5', 'h')), ("pot", "Bình gốm", pot('i', 'O', 't')),
  ("card", "Lá bài", [("wwwwww\nwrwwrw\nwrrrrw\nwwrrww\nvvvvvv", 0, 0)]), ("card_royal", "Bài hoàng gia", [("ll...\n.lll.\n..lll", -4, -1), (flip("ll...\n.lll.\n..lll"), 6, -1), ("yyyyyy\nyrllry\nyrllry\nyRllRy\nYYYYYY", 0, 0)]), ("die", "Xúc xắc", [(".rrrrq.\nrwrrrwq\nrrrrrrq\nrrrwrrr\nRrrrrrr\nRwrrrwr\n.RRRRR.", 0, 0)]),
  ("feather", "Lông vũ", feather('V', 'v', 'v')), ("stinger", "Ngòi độc", [("dd....\nDfffll\ndd....", 0, 0)]), ("spark", "Tia sáng", [("..y..\n..l..\nylwly\n..l..\n..y..", 0, 0, False)])]),
 ("Quái", [
  ("mon_thorn_archer", "Thorn Archer", arrow('f', 'D', 'hw', 'n')), ("mon_mire_dartfly", "Dartfly", [("dd.....\n.fzhhhw\ndd.....", 0, 0)]), ("mon_mire_hexer", "Mire Hexer", [("PPuuuuFF.\n.PPuuFffF\nPuuuFfkkF\n.PPuuFffF\nPPuuuuFF.", 0, 0)]),
  ("mon_sand_mummy", "Pot Mummy", [("..f\n.fF\n.F.", 2, -4), pot('r', 'R', 't')[0]]), ("mon_sand_tyrant", "Sun Tyrant", comet('R', 'o', 'y')), ("mon_rock_blaster", "Kobold Blaster", [("..l\n.oy\nn..", 8, -3), ("RrrNrrq\nrrryrrw\nrrryrrr\nRRRNRRR", 1, 0)]),
  ("mon_howl_owl", "Owl Witch", feather('N', 'n', 'm')), ("mon_howl_banshee", "Banshee", feather('P', 'u', 'a')), ("mon_band_crossbow", "Crossbow Fox", arrow('p', 'P', 'gw', 'n')), ("mon_band_powder", "Powder Baron", bomb('z', 'Z', 'r')), ("mon_band_raven", "Raven Queen", feather('z', 'p', 'u')),
  ("mon_fort_thrower", "Rock Thrower", rock('B', '4', '5', 't')), ("mon_fort_shaman", "Rune Shaman", comet('B', 'b', 'a'))]),
]

# ------------------------------------------------------------- slot symbols
s_knight = [("""
.ooi...
Ooooi..
.OOoo..
""", 0, -3), ("""
....hhhhww....
...ghhhhhww...
..gghhhhwwhh..
..gghhhhhhhh..
GgggggggggghhG
.NnnnnnnnnnnN.
.NnSssssssSnN.
.NnskssssksnN.
..Sskssssks...
..Sssssssss...
...SSssssS....
""", 0, 0)]
s_axe = [("wv\nvV", 6, -2), ("""
....Dddffd....
..DDdddfffdd..
..DDddddddfd..
.VvwvwvwvwvvV.
.VvvvvvvvvvvV.
.OOoSssssSooO.
.OoskkssksooO.
.OoSkssssksoO.
.OooossssoooO.
.OoooRRRRoooO.
..OooooooooO..
...OOooooOO...
""".replace('skkssks', 'sksssks').replace('oSkssssksoO', 'oksssskooO'), 0, 0)]
s_axe = [("wv\nvV", 6, -2), ("""
....Dddffd....
..DDdddfffdd..
..DDddddddfd..
.VvwvwvwvwvvV.
.VvvvvvvvvvvV.
.OosssssssssO.
.OoskssssksoO.
.OoskssssksoO.
.OooosSSsoooO.
.OoooRRRRooiO.
..OoooooooiO..
...OOooooOO...
""", 0, 0)]
s_blade = [("P.\nPP", 0, 1), ("""
....pppuuu....
..PpppppuuUp..
.PppppppppuuP.
.PpzzzzzzzzpP.
PPpzZzzzzZzppP
PPpsssssssspuP
PPpskssssksppP
PPpskssssksppP
PPpSsssssSsppP
.PxxxxxxxxxxP.
.PXxxxxxxxxXP.
..PXXXxxXXXP..
""", 0, 0)]
s_bow = [("""
...rr
.Rrr.
Rrr..
RR...
""", 8, -3), ("""
.....ddff.....
...Ddddfff....
..DddddddffF..
.DdddddddddfD.
DDDDDdddddDDDD
..Ooooooooio..
s.OosssssSoo.s
ssOssssssssOss
.SOskssssksOS.
...skssssks...
...SSssssSS...
""", 0, 0)]
s_mage = [("""
...bbbbc......
..Bb..bbcc....
.yy..Bbbbcc...
.yY.Bbbbbbcc..
....Bbbbbbbc..
...YyyyyyyylY.
BBBBbbbbbbbbcc
.BBBBBBBBBBBB.
..NnnnnnnnnN..
..NskssssksN..
..Nskssssks...
..Sssssssss...
...SSssssS....
""", 0, 0)]
s_hook = [("rr\nRr\n.R", 12, 6), ("""
....rrrrqq....
..RrrrrrrrqqR.
.RrrwrrrrwrrrR
.RrrrrrwrrrrrR
.RRRRRRRRRRRRR
..N888888888N.
..N8k8888k88N.
..88k8888k887.
..78888888887.
...788888877..
....777777....
""", 0, 0), ("yy\nyY", 0, 8)]
s_necro = [("""
...zzzz.......
..zz.zzzZ.....
.....zzzzZ....
....zzzzzzZ...
....zzzzzzzZ..
...DDdddddfD..
zzzzzzzzzzzZZZ
.zzzzzzzzzzzz.
..z0999999.z..
.zz9k9999k9zz.
.zz9j9999j9zz.
.zz09999990zz.
..z.000000.z..
""".replace('999999.z', '9999999z').replace('z.0', 'z00').replace('0.z', '00z'), 0, 0)]
s_tink = [("""
...o..oo..o...
o.oo.oooi.oi.o
oooooooooooiio
.OooooooooooO.
OOyyyooooyyyOo
OytawyyyytawyO
OyttaynnyttayO
.OyyyssssyyyO.
.OSssssssssSO.
..Sskssssks...
..Sskssssks...
...SSssssS....
""".replace('0', 'O'), 0, 0)]
s_heal = [("""
....vvvvww....
..VvvvyyvwwV..
.VvvvyllyvwwV.
.VvbbbyybbbwV.
VvbbNnnnnNbbwV
VvbNnnnnnnNbwV
VvbN888888NbvV
VvbN8k88k8NbvV
VvbN8k88k8NbvV
VVvb788887bvvV
VVvvbbbbbbvvvV
.VV.VvvvvV.VV.
""", 0, 0)]
s_luck = [("yy", 6, -1), ("""
....dddfff....
..DddddDfffF..
.DdddDddDdffd.
DDddDddddDdddD
.DDDDDDDDDDDDD
..DDDDDDDDDDD.
.PppppppppuuP.
.PpPssspssPuP.
.PpskssssksuP.
.PpskssssksuP.
..PsssssssSP..
...SSsssSS....
""", 0, 0)]
SYMBOLS = [("hero_knight", s_knight), ("hero_axe", s_axe), ("hero_blade", s_blade), ("hero_bow", s_bow), ("hero_mage", s_mage),
           ("hero_hook", s_hook), ("hero_necro", s_necro), ("hero_tink", s_tink), ("hero_heal", s_heal), ("hero_luck", s_luck)]
