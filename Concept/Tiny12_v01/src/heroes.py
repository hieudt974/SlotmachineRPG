"""Five starter heroes, four forms each, hand placed. x, y are relative to the body map."""
from pal import flip, bar

# ------------------------------------------------------------------ ROWAN
rowan1 = [("""
.ooo.........
OoooighhG....
Oo.gghhhwwG..
...Ggghhhwh..
.GGGGggggggh.
..NNnnnnnnm..
..NnnSnsnsn..
..NnseSssesS.
..NSssSssss..
...MSSssss...
....Bbbcc....
..B.Bbbbc.b..
..S.YyylyS...
...NN..nn....
..NN....nn...
""", 0, 0), ("""
.NNN.
NmmmN
NmhmN
NnmmN
.NNN.
""", -2, 9), ("""
...w
..hw
.hh.
Yy..
.S..
""", 10, 8), bar(1, 12, 15)]

rowan2 = [("""
...bbbcc.
.bbbbbbbc
BbbB.....
Bb.......
Bb.......
.B.......
""", -2, -2), ("""
....GgyyhG...
...GggyyhhG..
..GgggyyhwwG.
..GgggyyhhwG.
..YyyyyyylllY
..GkkakkkakG.
..GGkkkkkkkG.
..GgghghghhG.
...GggghhhG..
....BbwwcB...
..G.BbbbcB.g.
..g.YyyylY.g.
...GBbbbcG...
...Gg...gh...
..Ggg...ghh..
""", 0, 0), ("""
GhhhhG
hbbwbh
hbwwwh
hbbwbh
GbbwbG
.GbbG.
..GG..
""", -4, 7), ("""
....w
...hw
..hw.
.hw..
Yw...
gY...
""", 11, 5), bar(1, 12, 15)]

rowan3 = [("""
.RR...
RRr...
RRrr..
RRrrr.
RRRrr.
.EEE..
""", -3, 11), ("""
...rrrqq..
.rrrrrrqqq
RrrrRRrrqq
RrrR...RRr
RrR.......
Rrr.......
.Rr.......
..R.......
""", -4, -4), ("""
....GgyyhG...
...GggyyhhG..
..GgggyyhwwG.
..GgggyyhhwG.
.YYyyyyyylllY
..GkkakkkakG.
..GGkkkkkkkG.
..GgghghghhG.
...GggghhhG..
.YyyRrrrqYyl.
.YyyBbbccyyyl
..Y.BbbbcB.Yg
..g.YyyylY.g.
..GRrbbcrrG..
..Rrr...rrq..
..Yy.....yl..
.Yyy.....yll.
""", 0, 0), ("""
YyyyyyyY
ybbbbbcy
ybybybyy
ybyyyyby
ybylylby
YbbyybbY
.YbbbbY.
..YyyY..
...YY...
""", -6, 7), ("""
......w
.....hw
....hhw
....hw.
...hw..
..hw...
Yyw....
.yY....
g..Y...
""", 11, 2), bar(0, 14, 17)]

wing = """
v..........
vv.........
.vvv.......
v.Vvvv.....
vvv.Vvvvv..
.vvvvVvvvv.
...VVvvvvvv
.vvv.VVvvvV
..vvvvvvvV.
....VVvvV..
......VV...
"""
rowan4 = [(wing, -9, -2), ("""
vv..
Vvv.
VVvv
.VVv
..VV
""", -3, 13), ("""
...tttaa..
.tttttttaa
TtttTTttta
TttT...TTt
TtT.......
Ttt.......
.Tt.......
""", -4, -5), ("""
....YyvvlY...
...YyyvvllY..
..YyyyvvlllY.
..YyyyvvylwY.
.VVvvvvvvvwwV
..YkkakkkakY.
..YYkkkkkkkY.
..YyyylylllY.
...YyyyyllY..
.YyyVvvvwYyl.
.YyyVvyvvyyyl
..Y.VyoyvV.Yy
..y.YyyylY.y.
..YVvvyvvwY..
..Vvv.y.vvw..
.VVYy...ylvV.
..Yyy...yll..
""", 0, 0), ("""
YyyyyyyY
ytttttay
yttyttty
ytylyttY
yttyttty
YttttttY
.YttttY.
..YyyY..
...YY...
""", -6, 7), ("""
.......l
......lw
.....lwl
.....lw.
....lwl.
...lwl..
..lwl...
Yyll....
.yY.....
Y..Y....
""", 11, 0), bar(0, 14, 17)]

# ------------------------------------------------------------------ BRUNN
brunn1 = [("""
...vw........
...Vv........
...DDddf.....
..DDdddff....
.DDddddddf...
.LEEEEEEEEE..
.LLELELELEE..
..OSssssssO..
..OSeSssseo..
..OoSSSsoio..
..OooooooioO.
..ROooooioR..
.R.RoooiorRr.
.r.RRooirR.s.
.S.kYyylkk...
...NN..nn....
..NN....nn...
""", 0, 0), ("""
m.hh
mghw
mghw
m.hh
m...
m...
m...
""", 12, 7), bar(1, 12, 17)]

brunn2 = [("""
E.........E
EE.......EE
LEE.....EEL
.LE.....EL.
""", 1, -1), ("""
....ZZyyb....
...ZZbyycb...
..ZZbbyyccb..
..YYyyyyyll..
..YOSsssssO..
..OSseSsseo..
..OoSSSssio..
..OooooooioO.
.LOooORRoiiE.
LLEOoooooiEE.
LEE.OooiioEEm
.L.NOoooiN...
.S.NnyynnN...
...ZZ...ZZ...
..NNn...nnm..
""", 0, 0), ("""
g.m.hg
ghmhhw
ghmhhw
g.m.hg
..m...
..m...
..m...
..m...
.ss...
..m...
..m...
""", 12, 2), bar(1, 12, 15)]

brunn3 = [("""
...NNn.......
..NNnnn....N.
.NNnnnn...nN.
..NNnnn...nn.
NNNnnn...nnn.
.NNNnn...nn..
.N..Nn....n..
""", -3, 10), ("""
..nm......nm..
.nNNmnnnmmNNm.
..Nnnnnmmmmn..
.NnnnnnmmmmmN.
.NnnennnnemkkN
.NnnnnnnmmmmmN
.NNEnEnEnEnEn.
.NNOSsssssON..
.NNSseSsseoN..
.NNoqSSsqioN..
.NNOooooooiN..
.NnOooORRoio..
.NNOooooooii..
NNn.OoooooiNnm
NS..OYooiYi...
...NnnyynnmN..
...NN....nn...
..NNn....nnm..
""", -1, -3), ("""
.g.m.hg.
ghhmhhhw
ghhlhhhw
ghhlhhhw
ghhmhhhw
.g.m.hg.
...m....
...m....
...m....
...m....
...m....
.ssm....
...m....
...m....
""", 12, -2), bar(0, 14, 15)]

antler = """
i...i...
ii.ii...
.io.i...
..oo..ii
i..oooi.
ii.ooo..
.ioooo..
....ooO.
......OO
"""
brunn4 = [("""
...PP........P...
..PPX.......XPP..
.PPXXX......XXP..
.PXXXX......XXXP.
PPXXX........XXP.
PXXPX........XPXP
.P..P........P..P
""", -3, 10), (antler, -4, -7), (flip(antler), 9, -7), ("""
....zZooZ....
...zZZolZZ...
..zzZZooZZZ..
..zZZZZZZZZz.
..YYyyyyylll.
..zkkkkkkkkz.
..zkklkkklkz.
.zoiilliliioz
.zoiilwwliioz
zZoiillwwlioZ
zZYoiilllioZZ
ZY.oiillii.YY
.z.YoiiiioY..
.y.zoyyiozz..
...zZzoozZz..
...zz....zZ..
..YYy....yyl.
""", 0, -1), ("""
.i.m.io.
oZlmliZo
oZlwlZZo
iZlwlZZi
oZlmliZo
.i.m.io.
...m....
...m....
...m....
zZZm....
...z....
...m....
...m....
...y....
""", 13, 0), bar(0, 14, 16)]

# ------------------------------------------------------------------ NYX
nyx1 = [("""
.PP..........
PPpppppp.....
..PPpppppu...
..PPppppuuu..
..Pppppppuu..
..PzzzzzzpuP.
..PzzSszsspP.
..PzSesssesP.
..PpMSssssP..
...XXxxxxX...
..xXPpppuX...
..z.zpppu.z..
..S.zyyzz.S..
...zz..zZ....
..nn....nn...
""", 0, 0), ("""
..w
.hw
yh.
.y.
""", 11, 9), bar(1, 12, 15)]

nyx2 = [("""
....xx
xxxxxA
.XXxx.
...xxx
xxxxX.
.XX...
""", -5, 7), ("""
P............
PPP..........
.PPPpppppp...
...PPppppuu..
..PPpppppuuu.
..PPppppppuuP
..PpzzzzzzpuP
..PzzSSssszpP
..PzSeSssezpP
..PXXxxxxxAP.
...XXxxxxxA..
..zPXxxxxAPz.
.zz.zpppu.zZ.
.S..yyylz..S.
...zzPpuzZ...
..zzz...zZZ..
..nn.....nn..
""", 0, -2), ("""
w...
hw..
.hw.
..yy
""", -3, 11), ("""
...w
..hw
..hw
.hw.
yh..
.y..
""", 11, 5), bar(1, 12, 15)]

nyx3 = [("""
.....xxA
xxxxxxx.
.XXxxxxx
...XXx..
xxxxx...
.XX.....
""", -7, 8), ("""
..zz......zz.
..zXz....zXZ.
..zXxZZZZxXZ.
..zzZZZZZZZZ.
.zzZZZZZZZZZz
.zzzZVvxvvZZz
.zzZvvvxvwwZz
.zzVvkkvkkwwz
.zzVvxvvvxwz.
..zzVvvXvvw..
...XXxVvxxA..
..zXXxxxxxAz.
.zz.zzxZZ.zZ.
.S..Yyylz..S.
...zzPzuZz...
..zzz...zZZ..
..zz.....zZ..
""", 0, -2), ("""
......w
.....hw
.....hw
....hw.
....hw.
...hw..
..hw...
yyy....
.xz....
""", 11, 2), bar(0, 14, 15)]

nyx4 = [("""
...xx
xxxxx
XXxxx
xxxX.
.XX..
""", -5, 9), ("""
.....U.....
.U...U...U.
.u.U.u.U.u.
.uuu.u.uuu.
.puupuupuu.
""", 1, -7), ("""
PP..ppppppu...
.PPpppppuuuu..
.PPPpppppuuuu.
.PPyyyyyyyyuu.
.PykkkkkkkkyuP
.PykkkkkkkkyuP
.PykUwkkkUwyuP
.PykkukkkkuyuP
.PPykkkkkkkyP.
..PPyykkkyyP..
..XXxxxylxxA..
.PXPxxxxxxpuu.
zP.PPppppu..Zz
zZ.Pyyyylyu...
..PPppppuuu...
..PPppppppuu..
.PPpPppuPpuuu.
.Pp..Ppu..puu.
.P....P....pu.
""", -1, -3), ("""
..UUUUu...
UwwwwwwUu.
yyuuuUwwUu
.m....uuwU
.m......uU
.m.......U
.m.......u
.m........
.m........
.m........
.m........
.m........
.m........
.m........
Zz........
.y........
""", 13, -5), bar(1, 12, 18)]

# ------------------------------------------------------------------ FERN
fern1 = [("""
..rrq........
...rrq.......
...RrDdff....
..DDddddffF..
.DDdddddddff.
.oDDDDDddddDD
oo.OooooooiO.
Ooo.SsosssoO.
OosSSesssesO.
.Oo.MSsssss..
.O..DddfD....
..D.Ddddf.ss.
..S.NnynN....
...NN..nn....
..NN....nn...
""", 0, 0), ("""
Yy..
v.y.
v..y
v..m
v..m
v..y
v.y.
Yy..
""", 12, 6), bar(1, 12, 15)]

fern2 = [("""
DDd..
DDdd.
DDddd
DDddd
.DDd.
""", -1, 9), ("""
DD...........
.DDDdddd.....
...DDdddff...
..DDddddfff..
..DDdddddffD.
..DyyyyyyyyD.
..DyOooooiyD.
sSDyoSsssoyD.
.SSyseSsseyD.
..DDySSssyD..
...DDyyyfD...
..D.Dnnmf.d..
.DS.Nnnmn.ds.
...DYyylyD...
...NN...nn...
..NNn...nnm..
""", 0, -1), ("""
F...
fm..
v.m.
v..m
v..m
v..f
v..m
v..m
v.m.
fm..
F...
""", 12, 3), bar(1, 12, 15)]

fern3 = [("""
...Yyy
..Yyyy
.YYyyy
YYyyyy
.YYyyy
YYyyyy
YYYyy.
.YYyy.
..YY..
""", -3, 3), ("""
......F......
...F.ff..F...
.F.ff.fF.fF..
.ffdffdffdf..
..YyyyrylllY.
..Yyyyyyyyll.
..YysyyyssylY
sSYysssssssyY
.SSyseSssesyY
.YYySSssssylY
..YYdyyyfy.Y.
..DDdddffd...
.Ds.Dddff.dfs
.D..Yyyly....
..DdEvrvEfd..
..Dd.....fd..
..YYy...yyl..
""", 0, -2), ("""
.F..
ff..
vy..
v.y.
v.yl
v..y
v..f
v..y
v.yl
v.y.
vy..
ff..
.F..
""", 12, 1), bar(0, 14, 15)]

leafw = """
Ff.......
fFFf.....
.fFFff...
..dfFFfd.
...ddfff.
fFFFffdd.
.ffFFFffd
...dddff.
..fFFfdd.
.fFffd...
.dd......
"""
branch = """
.A..A..
AxAAxA.
.m..m..
xmm.m..
.x.mm..
....mm.
"""
fern4 = [(leafw, -7, -1), ("""
.JJj.
JJjjj
JJjj.
.JJjj
JJjj.
JJ.jj
.J.J.
""", -3, 6), (branch, -2, -6), (flip(branch), 9, -6), ("""
....jjjjH....
...JjjjjHHH..
..JjjjjjjHHj.
..YyyylylllY.
..JjjjjjjjHj.
sSJjsjjssjHjJ
.SSjsssssssjJ
.JJjseSssesjJ
.JJjsSsssssjJ
.JJjMSSsssjj.
..JJ.dyyf.jJ.
.J.DddffF..J.
.Ss.YyylY.ss.
..XxxxxxAA...
.XXxxAxxxAA..
XXxXxxxAxxAA.
.X..Xx.xA..A.
....s...s....
""", 0, -1), ("""
..xA
.lyx
vy..
v.y.
v.yl
v..y
v..y
v..x
v..y
v..y
v.yl
v.y.
vy..
.lyx
..xA
""", 12, 0), bar(1, 12, 18)]

# ------------------------------------------------------------------ PIP
pip1 = [("""
..BBbbb......
.BB.Bbbbc....
.B..Bbbbcc...
...BBbbbbcc..
...YyyyrryyY.
.BBbbbbbbbccc
..NNnnnnnnnN.
..NnSsnsssn..
..NnseSssesS.
..NSssSssss..
...MSSsss....
...BBbyybc...
..B.Bbyybc.B.
..S.Bbbbbc.S.
...NN..nn....
..NN....nn...
""", 0, -1), ("""
.tt.
taat
.tt.
.m..
.m..
""", 11, 7), bar(1, 12, 15)]

pip2 = [("""
...bbb.......
..bBBbbb.....
..b..Bbbb....
..yy.Bbbbc...
..yy.Bbyycc..
....BbyllyccB
....BbbyybccB
...YyyyyyllY.
.BBbbbbbbbbccB
...NnnnnnnnN.
..NnSsnsssnN.
..NnseSsses..
..NnssSssss..
...NnnNnnn...
..tTvvyvvtT..
.Tt.Tvvvt.tT.
.S..Yyyly..s.
..TttvBvtta..
.TTtt.B.vtta.
...NN..nn....
""", 0, -5), ("""
.mmm.
mtaam
mttam
.mmm.
..m..
..m..
.m...
.m...
.m...
.m...
""", 11, 4), bar(1, 12, 15)]

pip3 = [("""
....ppp......
..ppPppp.....
.pp..Pppp....
.p...Ppppu...
....PpppppuP.
....PpppllpuP
....PpppplppP
....PpppllpuP
...YYyyyyylllY
PPPpppppppppuuP
...VVvvvvvvvV.
..VVSsvsssvvV.
..VvseSssevwV.
..VvvSSssvvwV.
...VvvvvvvwwP.
..PPVvvvvwwPP.
.Pp.PvvvwwuppP
.S..Ypvwpyu.ss
..PPpYylYpuu..
..Ppppplpppuu.
..YYyyyylyyll.
....NN..nn....
""", 0, -7), ("""
vvv.vvv
nEvvvEn
nvEvEvn
.nnnnn.
""", -7, 9), ("""
.yyyy.
yuUU.y
yuuwUy
ypuuUy
.yyyy.
...y..
..yy..
..m...
..m...
..m...
..m...
.m....
.m....
.y....
""", 13, 0), bar(0, 14, 15)]

pip4 = [("""
.Ttt..
Ttttt.
TTttt.
.TTttt
TTttt.
T.TT..
""", -2, 2), ("""
.....BBBbbb........
...BBBBBBbbbb......
..BB....BBbbbb.....
.y.......BBbbbb....
yly......BBblbbb...
.y......BBblllbb...
........BBBblbbbb..
.......YYyyyyylllY.
...BBBBBBBBBBbbbbbbb
..BBBBBBbbbbbbbbbcc.
.....TtttttttttaT...
.....TtSstsssttaT...
....TTtseSssestaT...
....TTttSSssttaaT...
.....TttttttttaT....
...YBBTtttttaaBBY...
..BBBBTttttaaaBBbb..
..BB.BBTtttaaBb.bbs.
..S..ByTtttaByb.....
....BBBBTtaBBbbb....
...BBBylBtBBylbbb...
...BBBBBBBBBBbbbb...
..YYyyYYyyyyylYyll..
....NNN....nnn......
""", -3, -10), ("""
.AA..............tt.
AxxuU..........Uutat
.Xx.uuUUUuuuuUUu.tt.
""", -5, 9), ("""
...yl...
.yyyyyl.
yy.aa.yl
y.taat.y
ytawwaty
y.taat.y
yy.aa.yl
.yyyyyl.
...yl...
...y....
...y....
..yy....
..y.....
..y.....
..y.....
.y......
.y......
""", 14, -5), bar(0, 14, 16)]

HEROES = [
 ("knight", "Rowan", ["Squire", "Iron Knight", "Royal Guardian", "Dawn Paladin"], [rowan1, rowan2, rowan3, rowan4]),
 ("axe", "Brunn", ["Woodcutter", "Raider", "Bear Chief", "Storm Jarl"], [brunn1, brunn2, brunn3, brunn4]),
 ("blade", "Nyx", ["Cutpurse", "Duelist", "Shadow Stalker", "Void Reaper"], [nyx1, nyx2, nyx3, nyx4]),
 ("bow", "Fern", ["Hunter", "Ranger", "Leaf Marksman", "Sylvan Queen"], [fern1, fern2, fern3, fern4]),
 ("mage", "Pip", ["Apprentice", "Wizard", "Archmage", "Astral Sage"], [pip1, pip2, pip3, pip4]),
]
