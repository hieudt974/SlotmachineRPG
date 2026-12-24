"""Five starter heroes, four forms each. Every map is placed by hand; x, y are relative to the body map."""
from pal import flip

# ------------------------------------------------------------------ ROWAN
rowan1 = [("""
oo...
oiio.
Ooiio
.Ooii
..Ooo
""", -1, -4), ("""
....ggggg....
..gghhhhhhg..
.Gghhhhwwhhg.
.GghhhhwwhhG.
GGGggggggghhg
.NNnnnnnnnnn.
.NnsnesssenS.
.NnsWesseWss.
.NNsWesseWss.
..NSssssssS..
...Bbbccbb...
..BbbbbccbB..
..BNnnyynnB..
...NN..nn....
""", 0, 0), ("""
.nmm.
nmmmm
nmhmn
nmmmn
.nnn.
""", -4, 8), ("""
.w
hw
hw
hw
yyy
.s
""", 12, 6)]

rowan2 = [("""
...bbbcc.
.bbbbbbcc
bbbBBbbbc
bbB...Bbb
bB.......
bb.......
.b.......
""", -3, -3), ("""
....ggyyh....
..gghhyyhhh..
.GghhhyywwhG.
.GghhhyywwhG.
.GghhhyyhhhG.
.YYyyyyyylly.
.GGkktkktkkG.
.GGkktkktkkG.
.GgghhhhhhhG.
..Gghkhkhhg..
..gGbbbccbgh.
.GgGbbbbcbGgh
..GBYyyllyBG.
..GBbbbbcbBG.
...GG...gh...
..Ggg..ghh...
""", 0, 0), ("""
hhhhhhh
hbbwbbh
hbwwwbh
hbbwbbh
gbbwbbh
.gbbbh.
..ghh..
""", -6, 8), ("""
.w.
hw.
hww
hww
hww
hww
yyy
.g.
""", 12, 4)]

rowan3 = [("""
...RRrr
..RRrrr
..RRrrr
.RRrrrr
.RRrrRr
RRrrrRr
RRrrRrr
EEEEEEE
""", -7, 10), ("""
....rrrqq...
..rrrrrrqqq.
.rrrRRrrrrqq
rrrR...RRrrq
rrR......Rrr
rrR.........
rrR.........
.rr.........
..r.........
""", -4, -5), ("""
....ggyyh....
..gghhyyhhh..
.GghhhyywwhG.
.GghhhyywwhG.
.GghhhyyhhhG.
YYyyyyyyyllly
.GGkktkktkkG.
.GGkktkktkkG.
.GgghhhhhhhG.
..GghkhkhhG..
YyyRrrrrqRyyl
yylyBbbcbyyyl
YyyBbbbbcbYyy
.GGYyyyyllYGh
..GRrbbcrrRG.
..RrrbbbrrqR.
...YY...yy...
..Yyy..yyl...
""", 0, 0), ("""
yyyyyyyyl
ybbbbbbcl
ybybybybl
ybyyyyyby
ybylylyby
ybyyyyyby
YbbbbbbbY
.YbbbbbY.
..YYyyY..
....y....
""", -8, 6), ("""
..w.
.hw.
.hww
.hww
.hww
.hww
.hww
.hww
yyryy
..y.
..g.
""", 12, 2)]

wing = """
..........vv.
.......vvvww.
....vvvvwww..
..vvvvvvvv...
vvvvvvvvv.vv.
.VVvvvvvvvv..
vvvvvvvvv....
.VVvvvvvvvv..
.vvvvvvvv....
..VVvvvvv....
...VVVVv.....
"""
rowan4 = [(flip(wing), -13, -3), (wing, 12, -3), ("""
...ttttaa...
.ttttttttaa.
tttTTTtttttа
ttT....TTtta
tT........tt
tt..........
.t..........
""".replace('а', 'a'), -4, -5), ("""
....yyvvl....
..YyyyvvlllY.
.YyyyyvvwwlY.
.YyyyyvvwwlY.
.YyyyyvvylyY.
VVvvvvvvvwwwv
.YYkkakkakkY.
.YYkkakkakkY.
.YyyyylllylY.
..YykykylyY..
YyyVvvvvwvyyl
yylyvvyvvyyyl
YyyVvyoyvvYyy
.YYYyyyyllYYl
..Vvvvyvvwv..
.VvvvyyyvvwV.
.VV.YY.vyyVV.
...Yyy..yyl..
""", 0, 0), ("""
yyyyyyyyl
ytttttttl
yttylytty
ytylwlyty
yttylytty
YtttytttY
.Yttttty.
..YYtyy..
....y....
""", -8, 8), ("""
..l..
.lw..
.lwl.
.lwl.
.lwl.
.lwl.
.lwl.
.lwl.
.lwl.
yytyy
..Y..
..y..
""", 13, 1), ("l", 11, -5, False), ("l", -12, 9, False), ("l", 21, 13, False)]

# ------------------------------------------------------------------ BRUNN
brunn1 = [("""
.....vw......
.....Vv......
...JJdddf....
..JddddddfJ..
.JdddddddffJ.
.VvEvEvEvEvV.
.VEvEvEvEvEv.
.OOsooooooso.
.OSsWesseWso.
.OSsWesseWso.
.OoooSssoooo.
.OooooRRooio.
.ROooooooooR.
.RrOooooooRr.
.RNNOooooNNr.
...NN..nn....
""".replace('J', 'D'), 0, 0), ("ss\nSs", -1, 11), ("""
n.hh
nghw
nghw
n.gh
n...
n...
ss..
nS..
n...
""", 13, 6)]

brunn2 = [("""
E......
EE.....
EEE....
LEEE...
.LEEEL.
..LLLL.
""", -4, -1), (flip("""
E......
EE.....
EEE....
EEEE...
.EEEEL.
..LLLL.
"""), 10, -1), ("""
....ZZyyb....
..zZZZyybbZ..
.zzZZZyyccZz.
.zZZZZyyccbz.
.YYyyyyyyllY.
.YyYyyYyylyl.
.OSsWesseWso.
.OSsWesseWso.
.OoooSssoooo.
LOoooORRoioiE
LLOoooooooiEE
LEOOoooooooEE
SLLOOooiooLLs
.NnNyOooyNnm.
.NnnnyyynnnN.
...NN...nn...
..NNn..nnn...
""", 0, 0), ("ss\nSs", -2, 13), ("""
...m.hh.
...mghhw
..ghghhw
..Ghghhw
...mghhw
...m.hh.
...m....
...m....
..sss...
...S....
...m....
...m....
""", 12, 4)]

brunn3 = [("""
.NNnnn
NNnnnn
NNnnnn
NNNnnn
NNNnnn
NNnnnn
N.NN.N
""", -4, 9), ("""
.nn.......nn..
nmmn.....nmmn.
nmSnnnnnnnmmn.
.nnnnnmmmmnnn.
Nnnnnnmmmmmnn.
Nnnnennnnemmn.
NnnnnnkkknmmnN
NnnEnnnnnnEnmN
NnRREoooooERnN
NnOsWessseWonN
NnOsWessseWonN
NnOooSsssooonN
NnOoooRRRoionN
NNOooooooooioN
.NOOooooooooo.
sNNOOooooooNNs
.NYyOOoooOyyN.
.NNnnyOoynnnN.
...NN....nn...
..NNn...nnm...
""", -1, -5+2), ("ss\nSs", -4, 13), ("""
.hh.m.hh.
whhgmghhw
whhhlhhhw
whhhlhhhw
whhgmghhw
.hh.m.hh.
....m....
....m....
....m....
...sss...
....S....
....m....
....m....
""", 12, 2)]

brunn4 = [("""
...PPppppppppppppppuu..
..PPPppppppppppppppuuu.
..PPpppppppppppppppuuu.
.PPPpppppppppppppppuuuu
.PPpppppppppppppppppuuu
PPPpppPPpppppppPPpppuuu
PP.PP..PPpppppPP..pp.uu
P...P...P...P......p..u
""", -5, 10), ("""
y....y....
yy..yy....
.yy.y.....
..yyy..yy.
yy.yyyyy..
.yyyyy....
....yyy...
.....yy...
""", -5, -7), (flip("""
y....y....
yy..yy....
.yy.y.....
..yyy..yy.
yy.yyyyy..
.yyyyy....
....yyy...
.....yy...
"""), 9, -7), ("""
.....ZooZ.....
...zZZolZZz...
..zzZZooZZZz..
..zZZZZZZZZz..
.YYyyyyyyyllY.
.zzyzzyyzzyzz.
.zSsteSstesSz.
.zSsteSstesSz.
.ooiilssliioo.
Yooiillwllioyy
yyoiillwwlioyl
YyooiillwlioYy
YzooiiillliozY
.zzooiiliiozz.
.zYyooiiioyYz.
.zzzYyoioyzzz.
...zz....zZ...
..YYy...yyl...
""", -1, 0), ("zZ\nyy", -3, 13), ("""
..o...o..
.oi.m.io.
oilomolio
oillylwio
oillylwio
oilomolio
.oi.m.io.
..o.m.o..
....m....
....m....
...yyz...
....m....
....m....
....y....
""", 13, 3), ("l", 9, -5, False), ("l", 21, 0, False), ("i", -5, 6, False), ("l", 22, 15, False)]

# ------------------------------------------------------------------ NYX
nyx1 = [("""
PPp..
.PPpp
...PP
""", -2, 1), ("""
.....pppp....
...Ppppppu...
..PppppuuuuP.
.PPpppppuupp.
.PPppppppppu.
.PpzzzzzzzpuP
.PpzzszzszzpP
.PpzsWesseWpP
.PpzsWesseWp.
..PPSsssssp..
..PPppppppP..
..zzPppppzZ..
..zzzYyzzzZ..
...zz..zZ....
""", 0, 0), ("ss\nSs", 0, 10), ("""
.w
hw
hw
yy
s.
""", 13, 7)]

nyx2 = [("""
.....xx.
xx.xxxxx
.xxxxXXx
...xxX..
.xxX....
xx......
""", -7, 6), ("""
PP...
PPp..
.PPp.
..PPp
...PP
""", -3, -2), ("""
.....pppp....
...Ppppppu...
..PppppuuuuP.
.PPpppppuuupP
.PPppppppppuP
.PpzzzzzzzpuP
.PpzzzszzszpP
.PpzsuesseupP
.PpzsWesseWpP
.PPXxxxxxAxP.
..XXxxxxxxxA.
..PXXxxxxAxP.
.Zzzzzzzzzz Z
.Zz.YyyyzzZ..
...zzzzzZZ...
...PP..pp....
..PPp..ppu...
""".replace(' ', 'z'), 0, 0), ("""
.....y..
whhhhyzZ
.....y..
""", -5, 12), ("""
..w
.hw
.hw
hw.
hw.
yy.
Z..
""", 13, 6)]

nyx3 = [("""
......xx.
xx..xxxxx
xxxxxxXXx
.xXXxxX..
..xxxX...
xxxX.....
xX.......
""", -8, 9), ("""
.zZ......zZ..
.zXZ....zXxZ.
.zXZZZZZZXxZ.
.zzZZZZZZZZz.
zzZZZZZZZZZZz
zzZzZzZzZzZZz
zZVvvvvvvvwZz
zzvvxvvvxvwzz
zzvXkkvkkXwzz
zzvvkkvkkvwz.
.zVvvvxvvvw..
..zVvvxvvw...
.XXxVvvwxxA..
.zXXxxxxxxAz.
zZzPppxxpuzZz
zZ.YyyyyllzZ.
..PPppzpppu..
..PPpzzzpuu..
...zz...zZ...
..zzZ..zzZ...
""", 0, -4), ("""
......w
.....hw
....hw.
....hw.
...hw..
...hw..
..hw...
..hw...
yyy....
.x.....
.zZ....
""", 12, 2)]

nyx4 = [("""
.xx........
xxxx......
xXxxx.....
XxxxxX....
.XxxX.....
xxxX......
xX.x......
""", -5, 11), ("""
......U......
..U..uUu..U..
.uUu.uUu.uUu.
.puUupUuupuu.
.ppuupuuppuu.
""", 0, -4), ("""
....pppppp....
..Pppppppuup..
.PPpppppuuuup.
PPppppppppuupP
PPpyyyyyyyyuuP
PPyzkkkkkkkypP
PyzkkkkkkkkkyP
PyzkUwkkkUwkyP
PyzkuUkkkuUkyP
PyzkkkkkkkkkyP
PPyzkkkkkkkypP
.PPyyzkkkyyPP.
.zXXxxylxxAZz.
zZPpXxxxxxpuZz
zZPPpppppuuuZz
zz.YyyyyylluzZ
..PPppppppuuu.
..PPppPppPpuu.
.PPp.Ppp.Ppuu.
.PP...pp..puu.
..P....p....u.
""", 0, 0), ("""
..uuUUUU......
.uuuUUwwwww...
yyuuU...UwwwU.
yYyu.......wwU
.m...........w
.m............
.m............
.m............
.m............
.m............
.m............
.m............
.m............
zZz...........
.Z............
.m............
.m............
.m............
.m............
.y............
""", 14, -4)]

# ------------------------------------------------------------------ FERN
fern1 = [("""
.oo.
ooio
Ooio
OooO
.OO.
""", -3, 6), ("""
......r
....rrq
..rrrq.
.Rrrr..
RRr....
""", 0, -4), ("""
.....dddf....
...DddddffF..
..DdddddfffF.
.DdddddddfffD
DDddddddddddfD
.OOoooooooio.
.OosoosooosO.
.OosWesseWs..
.OOsWesseWs..
..OSssssss...
..DDddfffd...
..DdDdddfdD..
..DNnyynnnD..
...NN..nn....
""", 0, 0), ("""
yy...
..y..
...y.
....y
..ssm
....y
...y.
..y..
yy...
""", 13, 5), ("h\n"*7, 13, 6, False)]

fern2 = [("""
DDdd..
DDddd.
DDddd.
DDDdd.
.DDdd.
.yDyy.
""", -3, 11), ("""
DD....
.DDd..
..DDdd
""", -3, 0), ("""
.
""", 3, 7), ("""
.....dddf....
...DddddffF..
..DdddddffFF.
.DDddddddfffD
.DDdddddddffD
.DyyyyyyyyylD
.DyOoooooioyD
.DyosoosooyfD
.DyosWesseWyD
.DyosWesseWyD
..DySsssssyD.
..DDyyyfyyDD.
..DdNndffnnD.
.sDdNnnmnnNDs
..DYyyylyyYD.
..DNNnnnnnDD.
...NN..nn....
..NNn..nnm...
""", 0, 0), ("""
.f....
ff....
..mm..
...mm.
....m.
....mm
..ssmf
....mm
....m.
...mm.
..mm..
ff....
.f....
""", 12, 3), ("h\n"*9, 13, 5, False)]

fern_ear = """
s..
ss.
Sss
.Ss
"""
fern3 = [("""
.iiyy...
iiyyyy..
Yiyyyy..
YYiyyy..
.YYiyy..
YYiiy...
.YYi....
..Y.....
""".replace('i', 'y'), -5, 7), ("""
......F......
..F..fff..F..
.fff.dfF.fff.
.dfFdffFdffF.
.DdfDdffDdff.
""", 0, -4), ("""
....yyyyyl...
..YyyyyylllY.
.YyyyyyyyllyY
.YdYyyyryylyd
YYyyllyyyyllyY
YyyysyysyyysyY
YyysseesseesyY
.YysWdssdWssY.
.YysWdssdWssY.
YYyySsssssSyY.
YyYDddfyffDyyY
YyDddffyyffdDy
.sDDdddyyfffDs
.SYYyyylyyllYs
..DddddffdfF..
.DdDddfdffdfF.
...YY...yy....
..YYy..yyl....
""", 0, 0), ("""
.f.....
fFf....
.yy....
..yy...
...yl..
....yl.
.....y.
.....y.
..sslxF
.....y.
.....y.
....yy.
...yy..
..yy...
.yy....
fFf....
.f.....
""", 12, 0), ("l\n"*11, 13, 3, False), (fern_ear, -1, 5)]

leafw = """
.......FFF.
.....ffFFF.
...ffffFFf.
..ffffFfff.
.ffffFfff..
.dffFffd...
ddfFffd....
.ddddd.....
..dfffFFF..
.ddffffFFF.
...ddfffff.
.....dddd..
"""
fern4 = [(flip(leafw), -10, 1), (leafw, 13, 1), ("""
jjj....
Jjjj...
JJjjj..
.Jjjjj.
JjJjjj.
JJ.Jjj.
.J.JJj.
....J..
""", -5, 8), ("""
.A....A...
AxA..AxA..
.m.A..m...
.mAxA.m...
.mmm.mm...
A..mmm....
xAmmm.....
...mm.....
....mm....
""", -4, -8), (flip("""
.A....A...
AxA..AxA..
.m.A..m...
.mAxA.m...
.mmm.mm...
A..mmm....
xAmmm.....
...mm.....
....mm....
"""), 8, -8), ("""
....jjjjjH...
..JjjjjjHHHj.
.JjjjjjjjHHjJ
.Yyyyylxylyyy
JjjjHjjjjjHjjJ
JjjjsjjsjjjsjJ
JjjssesssesjjJ
JjjsWdssdWsjjJ
JjjsWdssdWsjJ.
JJjjSssAsssjJ.
JjJDyyfFyyDjjJ
JjDddffFFffDjJ
.sYyyylxlyyyYs
.SXxxxxxxxxAAS
.XXxxxXxxxXxAA
XXxxxXXxxxXxxAA
Xxx.Xxx.xxA.xAA
....ss..ss....
....yy..yl....
""", 0, 0), ("""
.A.....
AxA....
.yy....
..yy...
...yl..
....yl.
.....y.
.....y.
.....A.
..ssAxA
.....A.
.....y.
.....y.
....yy.
...yy..
..yy...
.yy....
AxA....
.A.....
""", 14, -1), ("l\n"*13, 15, 2, False), (fern_ear, -1, 5), ("F", -9, -2, False), ("F", 24, 15, False), ("A", 6, -7, False)]

# ------------------------------------------------------------------ PIP
pip1 = [("""
..bb.........
.bccbb.......
.bB.bbbcc....
.y..Bbbbccb..
...BbbbbcccB.
...BbbbbbccB.
...YyyyyyllY.
BBbbbbbbbbcccb
.BNNnnnnnnnnB.
..NnsnsssnsN..
..NnsWesseWs..
..NnsWesseWs..
...NSssssss...
...BbbyybbB...
..BbbbyybccB..
..BBbbbbbbcB..
....NN..nn....
""", 0, -3), ("ss\nSs", 0, 11), ("""
.tt.
taat
taat
.tt.
.m..
.m..
ss..
.m..
""", 14, 5)]

pip2 = [("""
...bbb........
..bbbbbb......
.bB.Bbbbb.....
yy...Bbbbcb...
yy..BbbyycccB.
...BbbyllyccB.
...BbbbyybccB.
...YyyyyyyllY.
BBbbbbbbbbbcccb
.BNNnnnnnnnnnB.
..NnnsnsssnsN..
..NnsWesseWsN..
..NnsWesseWsN..
...NSsssssssN..
..tTyyyyyyyTa..
.Ttttvvvvvtaa..
.TttTvvyvvTta..
..YYYyyllyyY...
..TtttvvvvtaT..
..TTttvvvvtta..
...TNN.vvnnT...
""", 0, -5), ("ss\nSs", 0, 11), ("""
..tt..
.taat.
mtaatm
mmttmm
.mmmm.
..mm..
..m...
..m...
.ss...
.Sm...
..m...
..m...
..m...
""", 13, 1)]

pip3 = [("""
....ppp........
..ppppppp......
.ppPPpppppp....
.pP...Ppppup...
yy...Ppppppuu..
yy...PppllppuP.
....PpplyppuuP.
....PpplypppuP.
....PppplllpuP.
...YYyyyyyylllY
PPppppppppppuuup
.PPVvvvvvvvvvPP.
..VvvsvvssvvwV..
..VvsWesseWsvV..
..VvsWesseWsvV..
..VvvvSssvvvwV..
..PVvvvvvvvvwP..
.PppVvvvvvvwpuP.
.PpppVvvvvwpuuP.
.PpYyyVvvwyylpP.
.PPppppVvppppuP.
..PpppylyppppuP.
..YYyyyyyyyyylY.
""", 0, -9), ("""
mm.mm
EEmEE
EEmEE
mmmmm
.ss..
""", -5, 9), ("""
..yyy..
.yuuuy.
yuUwUuy
yuUUUuy
.yuuuy.
..yyy..
...y...
..yyy..
...m...
...m...
..sss..
...S...
...m...
...m...
...y...
""", 14, -2)]

pip4 = [("""
...yyyyyyyyyyyyyyyyy...
.yy.................yy.
y.....................y
""", -5, 9), ("""
.....zBBB.........
...BBBBBBBB.......
..BBzzBBBBBBB.....
.Bz.....BBBBbB....
.B.......BBBbbB...
........BBBBBbB...
.......BBBllBBbB..
......BBByllyBbB..
......BBlllllllbB.
......BBByllyBbbB.
.....BBBByByyBbbbB
.....YYyyyyyyyyllY
.BBBBBBBBBBBBBBbbbbB
..zBBTtttttttttaBBz.
....TtttsttsssttaT..
....TtaasssssaasaT..
....TtsWessseWsttT..
....TtsWessseWsttT..
....TttttSsssttaaT..
...zBTtttttttttaBz..
..zBBBTtttttttaBBBb.
..zBYBBTttttaaBByBb.
.zBBBBBBTttaaBBBBBbB
.zBYyyyyyTayyyylllBb
.zzBBBBlBBaBBBBBbbbb
..zBBBlylBBBByBBBbb.
..zzBBBlBBByllyBbb..
...YYyyyyyyyyyylll..
""", -3, -13), ("""
y.....................y
yy...................yl
.Yyy...............yll.
...YYyyyyyyyyyyyylll...
......YYYyyyyyy........
""", -5, 12), ("""
.uu.
uuUU
puuU
.pu.
""", -7, 10), ("""
.t.
taa
.t.
""", 9, 14), ("""
....l....
..yyyyy..
.yy.t.yy.
yy..t..yy
y..tat..y
yttawatty
y..tat..y
yy..t..yy
.yy.t.yy.
..yyyyy..
...ylY...
....y....
....y....
...sss...
....S....
....y....
....y....
....y....
""", 16, -5), ("""
..l..
.lyl.
lyyyl
.lyl.
..l..
""", -5, -10), ("a", 13, -12, False), ("l", 22, -9, False), ("a", -8, 5, False)]

HEROES = [
 ("knight", "Rowan", ["Squire", "Iron Knight", "Royal Guardian", "Dawn Paladin"], [rowan1, rowan2, rowan3, rowan4]),
 ("axe", "Brunn", ["Woodcutter", "Raider", "Bear Chief", "Storm Jarl"], [brunn1, brunn2, brunn3, brunn4]),
 ("blade", "Nyx", ["Cutpurse", "Duelist", "Shadow Stalker", "Void Reaper"], [nyx1, nyx2, nyx3, nyx4]),
 ("bow", "Fern", ["Hunter", "Ranger", "Leaf Marksman", "Sylvan Queen"], [fern1, fern2, fern3, fern4]),
 ("mage", "Pip", ["Apprentice", "Wizard", "Archmage", "Astral Sage"], [pip1, pip2, pip3, pip4]),
]

FLOAT = {("blade", 4): 3, ("mage", 4): 3}      # forms that hover: gap to the ground
