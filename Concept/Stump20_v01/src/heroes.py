"""Five heroes, four forms, stump style: huge head turned right, legless body. x, y relative to the head map."""
from pal import flip

# ------------------------------------------------------------------ ROWAN
rowan1 = [("""
....hh
...hhw
..ghw.
.yhw..
.Yy...
n.....
""", 13, 7), ("""
.bbbbbbcc.
BbbbbbbbccB
BByyyyyylBB
BBbbbbbbbBB
""", 2, 10), ("""
oo....
ooii..
Oooii.
.Oooi.
..OOo.
""", 0, -4), ("""
....gghhhh....
..ggghhhhhhh..
.Ggghhhhhhhhh.
.Gggggghhhhhhg
GGGGgggggggghhh
..NnnnSssssss..
..NnnskktsskkS.
..NnnskktssktS.
..NNnsssssSss..
....SSsssss....
""", 0, 0), ("""
.nmm.
nmmmm
nmlmn
nnmmn
.nnn.
""", -2, 9)]

rowan2 = [("""
.....hh
....hhw
...hhw.
..ghw..
.yhw...
.yyy...
n......
""", 14, 7), ("""
.bbbbbbccc.
BbbbbbbbbccB
BbyyyyyylbbB
BBbbbbbbbcbB
BBbbbbbbbbBB
""", 2, 11), ("""
..bbbcc...
.bbbbbbcc.
bbbBbbbbcc
BbbbBBbbbc
.BBB..Bbbb
.......BBb
""", -1, -5), ("""
.....hhhhhh....
...gghhhhhhhh..
..ggghhhhhhhhh.
.Ggggghhhhhhhhg
.YYyyyyyyyyllll
.Ggghkkkkkkkkkk
.Ggghkktakkkkta
.Ggghhkkkkhkkkk
.GGgggghhhkhhhh
..GGgghkhkhkhg.
...GGgggghhhg..
""", 0, 0), ("""
ghhhhhh
hbbwwbh
hbwwwwh
hbbwwbh
gBbwwbg
.gBwbg.
..ggg..
""", -4, 9)]

rowan3 = [("""
.......RRRr......
.....RRRRrrr.....
....RRRrrrrrr....
...RRRrrrrrrrr...
...RRrrrRrrrrr...
..RRRrrRrrrrrr...
..RRrrRRrrrrrrr..
.RRrrrRrrrrrrrr..
.RRrrRRrrrrrrrr..
YYYyyyyyyyyyyyl..
""", -10, 7), ("""
......hh
.....hhw
....hhw.
...hhw..
..ghw...
yyhw....
.Yyy....
.r.Y....
n.......
""", 15, 5), ("""
.yyyrrryyl.
YyyyrrryyylY
RRbbbbbbccRR
RrYyyyyyylrR
RrbbbbbbbbrR
RrbbbyybbbrR
""", 2, 11), ("""
.......rrrrrqq....
....rrrrrrrrqqqq..
..rrrrrrrrrrrrqqq.
.rrrrRRRRRRrrrrqqq
rrrrRR.....RRrrrqq
rrrR.........RRrr.
rrRR..............
rrR...............
rrR...............
Rr................
""", -3, -4), ("""
.....yyyyyl....
...gghhyyhhhh..
..ggghhhyyhhhh.
.Gggghhhyyhhhhg
YYyyyyyyyylllll
.Gggyykkkkkkkkk
.Gggyykktakkkta
.Gggyyykkkykkky
.GGggyyyyyykyyy
..GGggyyylykyl.
....GGyyyyyyl..
""", 0, 0), ("""
yyyyyyl
ybbbbcl
ybbybcy
ybyyycy
ybylyby
ybyyyby
ybbybby
ybbybby
YbbbbbY
.YYyYY.
""", -5, 7)]

wingL = """
vww..........
vvvvww.......
.vvvvvvww....
..VVvvvvvvw..
.vv.VVvvvvvv.
.vvvvvVvvvvvv
..VVvvvvvvvvv
....VVVvvvvvv
...vvvvvvvvv.
...VVvvvvvvv.
.....VVvvvv..
.......VVV...
"""
wingR = """
......vw
....vvw.
..vvvvw.
vvvvvv..
vvvvvvvw
vvvvvvV.
vvvvvv..
.vvVV...
"""
rowan4 = [(wingL, -12, -4), (wingR, 14, -4), ("""
.......l
......ll
.....llw
....yllw
...yllw.
..yylw..
.yylw...
ttyw....
.ytt....
.y.t....
Y.......
""", 16, 2), ("""
.yyyvvvyyl.
YyyvvvvvyylY
VvvvvlvvvwwV
VvYyyyyyylvV
VVvvvyyvvvvV
VvvvvyyvvvwV
Yyyyyyyyylly
""", 2, 11), ("""
...tttttaa...
.tttttttttaa.
tttTTTTttttaa
ttT....TTttta
tT.......TTtt
t............
""", -1, -5), ("""
.....yyvvll....
...yyyyvvllll..
..Yyyyyvvwllll.
.YYyyyyvvwlllly
VVvvvvvvvvwwwww
.YYyykkkkkkkkkk
.YYyykktakkkkta
.YYyyykkkkykkkk
.YYyyyyyyyYyyll
..YYyyyYyYyYyl.
....YYyyyyyyl..
""", 0, 0), ("""
.yyyyyl.
yttttttl
yttlltty
ytlwwlty
ytlwwlty
yttlltty
YTttttTY
.YTttTY.
..YYyy..
""", -6, 8)]

# ------------------------------------------------------------------ BRUNN
brunn1 = [("""
.m..hw
.mghhw
.mghhw
.m..hw
n.....
n.....
n.....
""", 15, 4), ("""
RrrrrrrqqR
RRrrrrrrqR
NNnnnnnnnN
""", 2, 12), ("""
....vw........
...Vvvw.......
....ddffff....
..ddddffffff..
.Dddddddffff..
.DdddddddfffF.
VvvVvvVvvVvvwv
VVvVVvVVvVVvVv
.OooSSsssssss.
.OoosskktsskkS
.OooosktkssktS
.OOooooSSSsoo.
.OOoooooRRooo.
..OOoooooooio.
...OOooooiio..
.....OOooo....
""".replace('ktk', 'kkt'), 0, -3)]

brunn2 = [("""
.m...hw.
.m..hhhw
.mgghhhw
.mgghhhw
.m..hhhw
.m...hw.
.n......
n.......
n.......
n.......
""", 16, 3), ("""
LEEEEEEEEEEL
EEELEEELEEEE
LLnnnyynnnLL
NnnnnnnnnnmN
""", 1, 12), ("""
E.......
EE......
EEE.....
LEEE....
.LEEEEE.
..LLEEEE
...LLLLL
""", -5, -3), ("""
.....E
....EE
...EEE
..EEE.
EEEEL.
ELLL..
""", 12, -4), ("""
.....ZCyyCC....
...ZZZCyylCCC..
..zZZZZyylCCCC.
.zzZZZZyyyZCCCC
.YYyyyyyyyyllll
.YYyYYyyYYyylyy
.OooSsssssssss.
.OooskkfsssskkS
.OooskkfssssfkS
.OOoooSSSSSsoo.
.OOooooRRRRooio
.OOooooooooooio
..OOooooooooio.
...OOYyyooiio..
.....OOyoio....
""".replace('fk', 'kf'), 0, -1)]

brunn3 = [("""
.gh..m..hw.
gghh.m.hhhw
gghhhlhhhhw
gghhhlhhhhw
gghh.m.hhhw
.gh..m..hw.
.....m.....
.....m.....
....n......
....n......
....n......
....n......
""", 14, 1), ("""
..NNnnnnnnnnn..
.NNnnNnnnnnnnn.
.NNnNnnnnnnnnm.
NNnnNnnnnnnnnnm
NNnNNnnNnnnnnnm
NNnnNnnNnnnNnnm
N.NN.NNN.NN.nNn
""", -1, 10), ("""
..nnn......nnn...
.nmmmn....nmmmn..
.nmSmnnnnnnmSmn..
.nnmnnnnmmmmnnn..
.NnnnnnnmmmmmmnnS
NNnnnnkknnnnkkSSSS
NNnnnnkinnnnkiSkkS
NNnnnnnnnnnnnnSSSS
NNnnEEnEnnEnnEnE.
NNnnnEoSssssssEs.
NNnnoooskkfssskkS
NNnnoooskkfssskfS
NNnnoooooSSSSsoo.
.NNoooooooRRRoooi
.NNoooooooooooii.
..NOooooooooooi..
...OOoooooooii...
.....OOooooi.....
.......OOo.......
""", -2, -6)]

antL = """
y.....y.....
yy...yy.....
.yy..yy..y..
.yyyyy..yy..
..Yyyy.yy...
y..Yyyyy....
yyyyyyy.....
.YYYyyyy....
....YYyyy...
.....YYyyy..
"""
brunn4 = [("""
...PPPpppppppp....
..PPpppppppppppp..
.PPPppPpppppppppu.
.PPppPPpppppppppu.
PPPppPpppppppppppu
PPpppPpppppPpppppu
PPppPPppPppPPppppu
P.PP.PPpP.PP.PPp.u
""", -3, 9), (antL, -5, -11), (flip(antL), 10, -11), ("""
..o..m..o..
.oi..m..io.
ooil.m.liio
oillllllwio
oillllllwio
ooil.m.liio
.oi..m..io.
..o..m..o..
.....m.....
.....y.....
....m......
....m......
....y......
""", 16, 1), ("""
YZZZZZZZCCCY
zZZZZZZZZCCz
zzYyyyyyylzz
zZZZZZZZZZCz
""", 1, 13), ("""
.....ZZooZC....
...ZZZooiiCCC..
..zZZZooiiCCCC.
.zzZZZZooZZCCCC
.YYyyyyyyyyllll
.zzZZyyZZZyyZZZ
.oozkkkkkkkkkkk
.oookktakkkktak
.oooiikkkikkkii
YooiiiiillliiiY
YoooiiillwwliiY
.oooiiillwwlio.
..ooiiillwlio..
...ooiiillio...
....ooiiiio....
......ooi......
""", 0, -2)]

# ------------------------------------------------------------------ NYX
nyx1 = [("""
...hh
..hhw
.ghw.
yyw..
Zy...
""", 13, 8), ("""
.ZZZCCCC.
zZZZZZZCCz
zzyyyyylzz
zzZZZZZZCz
""", 3, 10), ("""
PPPp....
.PPppp..
..PPPppp
""", -3, 0), ("""
......pppu....
....pppppuuu..
...pppppppuuu.
..Pppppppppuuu
.PPppppppppppu
.PPppPzzzzzzzp
.PPpPzzssszssz
.PPpPzskkusskk
.PPppPskkusskk
..PPppSssssss.
...PPppSssss..
""", 0, -1)]

nyx2 = [("""
.xx....xx.
xxxx.xxxxx
.Xxxxxxxxx
..XXxxXXxx
.xxxXX....
xxxX......
.XX.......
""", -8, 8), ("""
.....w
....hw
...hhw
..hhw.
..hw..
.yw...
yyy...
Z.....
""", 14, 5), ("""
w.....
hw....
ghw...
.ghw..
..yyy.
...Z..
""", -5, 11), ("""
.ZZZZCCCC.
zZZZZZZZCCz
zZXxxxxxAZz
zzZZZZZZZCz
zZZZZZZZZCz
""", 2, 11), ("""
PP.......
.Ppp.....
.PPppp...
..PPpppp.
...PPpppp
""", -4, -4), ("""
......pppuu....
....ppppppuuu..
...ppppppppuuu.
..Ppppppppppuuu
.PPpppppppppppu
.PPppPzzzzzzzzp
.PPppzskkusskku
.PPppzskkusskku
.PPpXxxxxxxxxAx
..PXxxxxxxxxxAA
..PXXxxxxxxxxA.
...PXXXxxxxxx..
""", 0, -1)]

nyx3 = [("""
.xx.....xxx.
xxxxx.xxxxxx
XxxxxxxxxxXx
..XXxxxxXXXx
...xxxxXX...
xxxxxXX.....
XxxxX.......
.XX.........
""", -9, 8), ("""
.......w
......hw
.....hhw
.....hw.
....hhw.
...hhw..
...hw...
..hhw...
yyhw....
.yyy....
.x......
Z.......
""", 14, 1), ("""
.PpppppuuP.
PPppppppuuP
zzYyyyyylzz
zZZZZZZZZCz
zZZZZZZZZCz
""", 2, 12), ("""
.ZC.......ZC...
.ZXC.....ZZxC..
ZZXxC....ZXxC..
ZZXxZZZZZZXxxC.
zZZZZZZZZZZZCCC
zZZZZZZZZZCCCCC
zZZZZZZZZZZCCCC
zzZZZVvvvvvvvvw
zZZZVvvxvvvvxvv
zzZVvvkkkvvvkkk
zZZVvvkkxvvvkkx
zzZVvvvkvvvvvkv
.zZVVvvvvvxvvv.
.zzZVVvvvvkvvw.
...XXxVvvvvwA..
....XXxxxxxA...
""", 0, -4)]

nyx4 = [("""
.xx.....
xxxxx...
Xxxxxxx.
.XxxxxxX
..XxxxX.
xxxxXX..
Xxx.....
.X......
""", -6, 12), ("""
...uuUUUUU....
.uuuUUwwwwwU..
yyuuu...UUwwU.
yyYu......UwwU
.m..........Uw
.m...........U
.m............
.m............
.m............
.m............
.m............
.m............
.y............
.m............
.m............
.m............
.m............
.m............
.m............
.y............
""", 16, -7), ("""
.XXxxxxxxxA.
PXxxxxxxxAAu
PPYyyyyyylpu
PPpPpppppuuu
.PpPppPppuu.
.PPp.pPp.uu.
.P.p..Pp..u.
......P...u.
""", 2, 12), ("""
.......w.......
......UUu......
..U...UUu...U..
.UUu..UUu..UUu.
.UUu.pUUuu.UUu.
.puupppUupppuu.
..pppppppppppu.
""", 0, -9), ("""
......ppppuu....
....ppppppuuuu..
..Ppppppppppuuu.
.PPppppppppppuuu
.PPppyyyyyyylllu
PPppykkkkkkkkkkl
PPpYkkkkkkkkkkky
PPpYkkUwkkkkUwky
PPpYkkuUkkkkuUky
PPpYkkkkkkkkkkky
PPppYkkkkkkkkkky
.PPppYYkkkkkkyy.
..PPppYYyyyyyu..
""", 0, -3)]

# ------------------------------------------------------------------ FERN
bow1 = """
yy...
..m..
...m.
...mm
....y
...mm
...m.
..m..
yy...
"""
fern1 = [(bow1, 16, 4), ("w\n"*7, 16, 5, False), ("""
.oo..
oooi.
ooooi
Ooooi
.Oooo
.OOo.
..O..
""", -4, 5), ("""
.dddfffff.
DdddddfffD
NNyyyyylNN
NnnnnnnnmN
""", 2, 10), ("""
.....rq
...rrrq
..rrrq.
.Rrrr..
RRrr...
""", 1, -6), ("""
.....ddffff....
...ddddffffff..
..dddddddfffff.
.Dddddddddfffff
DDDddddddddddffF
..OooooooooooiO.
..OoossoosssosS.
..OooskkfssskkS.
..OooskkfssskfS.
..OOosssssSsss..
....SSsssssss...
""", 0, -1)]

fern2 = [("""
...mmff.
.....mmm
......mm
.......mm
.......mm
........m
.......ff
........m
.......mm
.......mm
......mm
.....mmm
...mmff.
""", 13, 1), ("w\n"*11, 16, 2, False), ("""
....DDDd.....
...DDdddd....
..DDDddddd...
..DDddddddd..
.DDDddDdddd..
.DDddDDddddf.
DDDddDdddddf.
DDddDDddddddf
YyyYyyyyYyyyl
""", -5, 7), ("""
.nnnnmmmmn.
NnnnynnnmmN
NNynnnnnnmN
NDDddddddfN
DDddddddddf
""", 2, 11), ("""
DDD......
.DDdd....
..DDddd..
...DDdddd
....DDddd
""", -5, -3), ("""
......dddff....
....dddddffff..
..Dddddddddfff.
.DDdddddddddfff
.DDdddddddddddf
.DdddyyyyyyyyyL
.DddyoooooooooY
.DddyosskkfsskY
.DddyosskkfsskY
.DddyMMMMMMMMMY
.DDdyDDddddddfY
..DDdyDddddddY.
...DDDDdddddD..
""".replace('K', 'k').replace('L', 'l'), 0, -1), ("""
s..
ss.
MSs
.MS
""", 0, 5)]

fern3 = [("""
......F..
..yyFFfF.
....yy...
.....yy..
......yl.
......yl.
.......yl
.......yl
......xxl
.......yl
.......yl
......yl.
......yl.
.....yy..
....yy...
..yyFFfF.
......F..
""", 13, -1), ("l\n"*13, 17, 1, False), ("""
....yyyy...
..yyyyyyy..
.yyyYyyyyy.
yyyYyyyyyyy
yyYyyyyYyyy
YyYyyyYyyyy
YyYyyyYyyy.
.YYyyYyyy..
.YyyYYyy...
..YyyYy....
...YYy.....
....Y......
""", -7, 4), ("""
.ffffFFFFf.
dfffyyyFFFd
ddyyylyyyfd
wvvvvvvvwww
VvvvvvvvvwV
""", 2, 12), ("""
.......F.......
..F...FfF...F..
.FfF..fff..FfF.
.ffF.dffF.dffF.
.dffFdfffdfffF.
..dffdffFdffF..
""", 0, -5), ("""
.....yyylll....
...yyyyyyllll..
..yyyyyyyyllll.
.Yyyyyyyyyyylll
.ddffdffxffdfff
.YyyyyyyyyyyyyL
.YyyyssyyssssyS
.YyyyskkfssskkS
.YyyyskkfssskfS
.YYyyssssssSss.
..YYysAsssssA..
...YYySSssss...
""".replace('L', 'l'), 0, -1), ("""
s..
ss.
MSs
.MS
""", 0, 5)]

leafL = """
fff........
dffFF......
.dfffFF....
.dffdfffF..
..dffdfffF.
..ddffdfffF
...ddffdfff
.....ddddff
...fffFFff.
.ffffffddf.
ffdddfffd..
.dddddd....
"""
blossomL = """
.A......A...
AxA....AxA..
.m..A...m...
.mmAxA.mm...
..mmm..mm...
A..mmmmm....
xA..mmm.....
Ammmmm......
...nnmm.....
.....nmm....
"""
fern4 = [(leafL, -11, 0), (flip(leafL), 18, 0), (blossomL, -3, -11), (flip(blossomL), 8, -11), ("""
....jjjj..
..jjjjjjj.
.jjjJjjjjj
jjjJjjjjjj
jjJJjjjjjj
JjJjjjjjjj
JjJjjJjjj.
.JJjjJjjj.
.JjjJJjj..
..JjJjj...
..JJ.jj...
...J..j...
""", -5, 5), ("""
......xA..
..yyyAxxA.
....yyxA..
.....yy...
......yl..
......yl..
.......yl.
.......yl.
......xA..
.....xxxA.
......xA..
.......yl.
.......yl.
......yl..
......yl..
.....yy...
....yyxA..
..yyyAxxA.
......xA..
""", 13, -1), ("l\n"*15, 17, 1, False), ("""
..ddffffFf..
.yyyylxlyyy.
.XxxxxxxxxA.
XXxxxXxxxxAA
XxxxXXxxxxxAA
XxxXXxxXxxxxA
.XX.Xxx.XxA..
""", 1, 12), ("""
.....jjjjHH....
...jjjjjjjHHH..
..jjjjjjjjjHHH.
.JjjjjjjjjjjHHH
.YyyyyylxAlyyyl
.Jjjjjjjjjjjjjj
.JjjjssjjssssjS
.JjjjskkfssskkS
.JjjjskkfssskfS
.JJjjssssssSss.
..JJjsAsssssA..
...JJjSSssss...
""", 0, -1), ("""
s..
ss.
MSs
.MS
""", 0, 5)]

# ------------------------------------------------------------------ PIP
pip1 = [("""
.tt.
taat
taat
Ttt.
.m..
n...
n...
n...
""", 16, 5), ("""
.bbbyylcc.
BbbbbyybccB
BBbbbyybbcB
BBBbbbbbbbB
""", 2, 10), ("""
...bbb..........
..bbbbbc........
.bBBbbbbcc......
.bB.Bbbbbccc....
.y...Bbbbbccc...
......bbbbbccc..
.....bbbbbbbccc.
.....yyyyyyyylll
.BBbbbbbbbbbbcccc
""", -3, -7), ("""
.NnnnnNnnnnnm.
.NnnnsssnnsssS
.NnnskkcssskkS
.NnnskkcssskcS
.NNnsssssSsss.
...SSsssssss..
""", 0, 3)]
pip1 = [(pip1[0]), pip1[1], pip1[3], pip1[2]]

pip2 = [("""
..ttt..
.tttaa.
mtttaam
mTttttm
mm.t.mm
.mmmmm.
..mm...
..m....
..m....
.n.....
.n.....
.n.....
.n.....
""", 16, 2), ("""
.yyyyyyyll.
TttvvvvvtaaT
TttvvyvvvtaT
TTyyyylyyltT
TttvvvvvvtaT
TTttvvvvttaT
""", 2, 11), ("""
.NnnnnNnnnnnmm.
.NnnnsssnnssssS
.NnnnskkcssskkS
.NnnnskkcssskcS
.NNnnsssssSsss.
...NSSssssssS..
""", 0, 5), ("""
....tttt..........
...ttttttt........
..tTTTttttta......
.yyy..Ttttttaa....
.yly...ttttttaa...
.yyy...tttylttaa..
......tttyllltaa..
......ttttyltttaa.
......yyyyyyyyylll
.TTtttttttttttttaaaa
...TTTtttttttttttt..
""", -3, -7)]

pip3 = [("""
...yyy...
..yuuuy..
.yuuUUuy.
.yuUwUuy.
.yuuUUuy.
..yuuuy..
.y.yyy.y.
..yyyyy..
....y....
...m.....
...m.....
...n.....
..n......
..n......
..n......
..n......
..y......
""", 15, -1), ("""
.PPppppppuuP.
PPppppppppuuP
PPpppyyyppuuP
PPppyyyyyppuP
PpppPppppPpuP
PpppPppppPppu
YyyyyyyyyyylL
""".replace('L', 'l'), 1, 11), ("""
.VvvvvVvvvvvvw.
.VvvvsssssssssS
.VvvvskkusssskkS
.VvvvskkusssskuS
.VVvvvsssSSssvv.
.VVvvvvvvvvvvvw.
..VvvvvvVvvvvw..
..VVvvvvVvvvvw..
...VvvvvvvvvV...
....VVvvvvvV....
......VVvv......
""", 0, 4), ("""
....pppp...........
..pppppppp.........
.ppPPPpppppp.......
.pP...Ppppppu......
yyy....Pppppuu.....
yly....ppplluuu....
yyy...ppplyppuuu...
......ppplyppuuuu..
......pppplllpuuu..
.....yyyyyyyyyylll.
.PPpppppppppppppuuuu
PPPPPppppppppppppuuuu
""", -4, -8), ("""
NNnmnnN
EEEmEEE
EVEmEVE
EEEmEEE
.nnnnn.
""", -6, 11)]

pip4 = [("""
...llllllyyyyyyyyyyyyy...
.lly...................yy.
ll......................yY
""", -5, 16), ("""
.....l.....
...yyyyy...
..yy.a.yy..
.yy..a..yy.
.y..ata..y.
lyaattataay
.y..ata..y.
.yy..a..yy.
..yy.a.yy..
...yyyyy...
....yly....
.....y.....
....y......
....y......
....y......
....y......
...y.......
...y.......
...y.......
""", 17, -4), ("""
..BBbbbbbbbbcc..
.BBbbbbbbbbbbcc.
BBbbblbbbbbbbbcc
BBbblylbbbBbblcc
BBBbblbbbbBblylc
BByyyyyyyyyyyllc
.BBBbbbbBBbbbbb.
..BB.Bbb..Bb.b..
""", -1, 14), ("""
.TttttTtttttta..
.TtttsssssssssS.
.TtttaaasssaaaS.
.TtttskkbssskkS.
.TtttskkbssskbS.
.TTtttssSSSsstta
.TTttttttttttta.
..TtttttTttttta.
..TTttttTtttta..
...TtttttTttta..
....TTttttta....
......TTtta.....
........Tt......
""", 0, 3), ("""
.....BBBBB..............
...BBbbbbbbBB...........
..BbBBBBBbbbbbb.........
.BB.....BBbbbbbbb.......
..........Bbbbbbbc......
..........BbbbylbbcC....
.........BbbbblllbbccC..
........Bbbbylllllbbcc..
........Bbbbbylllbbbccc.
.......Bbbbbblbbylbbbcc.
.......YYyyyyyyyyyyllll.
..BBBbbbbbbbbbbbbbbbccccc
BBBBBBbbbbbbbbbbbbbbbbcccc
""".replace('C', 'c'), -6, -10), ("""
...l...
...l...
..lyl..
llywyll
..lyl..
...l...
...l...
""", -10, -9), ("""
YYy...................yyl
.YYyy...............yyll.
...YYyyyyyyyyyyyyyyylll..
.....YYYYyyyyyyyyll......
""", -5, 19), (".uu.\nuUUu\npuUu\n.pu.", -8, 16), (".tt.\ntaat\nTtat\n.Tt.", 12, 20)]

HEROES = [
 ("knight", "Rowan", ["Squire", "Iron Knight", "Royal Guardian", "Dawn Paladin"], [rowan1, rowan2, rowan3, rowan4]),
 ("axe", "Brunn", ["Woodcutter", "Raider", "Bear Chief", "Storm Jarl"], [brunn1, brunn2, brunn3, brunn4]),
 ("blade", "Nyx", ["Cutpurse", "Duelist", "Shadow Stalker", "Void Reaper"], [nyx1, nyx2, nyx3, nyx4]),
 ("bow", "Fern", ["Hunter", "Ranger", "Leaf Marksman", "Sylvan Queen"], [fern1, fern2, fern3, fern4]),
 ("mage", "Pip", ["Apprentice", "Wizard", "Archmage", "Astral Sage"], [pip1, pip2, pip3, pip4]),
]
FLOAT = {("blade", 4): 3, ("mage", 4): 3}      # hovering forms: gap to the ground
