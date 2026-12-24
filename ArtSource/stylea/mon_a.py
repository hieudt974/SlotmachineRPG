"""Camps 1 to 3. Monsters keep the game's mark: a black mask with amber eyes. All face right."""
from pal import flip

goblin = [("ddd..\n.dfdd\n..ddd", -4, 3), ("ddd\nfdd\ndd.", 12, 3), ("""
.rr..
rrqr.
.rrr.
..rr.
""", 0, -4), ("""
....rrrrr....
..Rrrrrrqqr..
.Rrrrrrrrqqr.
.RRRrrrrrrrR.
.DdkkkkkkkkkD
.DdkyykkkyykD
.DdkkyykyykkD
..Ddkkkkkkkd.
...DddddffD..
..RRrrrrrqr..
.dNnnRrnnnNd.
.dNnnyynnnNd.
...NN...nn...
""", 0, 0), ("""
.hhhw
ghhhw
ghhhw
ghhhw
.gh..
.n...
dd...
.n...
""", 13, 4)]

_acorn = """
nn.........
.NNn.......
...nn......
....NnnnnN.....
..NNnmnmnmmm...
.NNnnmnmnmnmm..
.NnnmnmnmnmmmN.
NNnnnmnmnmnmmmN
NNNNNNnnnnnnnnN
"""
archer = [("""
DD...
Ddd..
.Ddd.
DDdd.
.DDd.
""", -4, 9), (_acorn, -1, -3), ("""
RRkkkkkkkkkR.
RrkyykkkyykrR
RrkkyykyykkrR
.RrkkkkkkkrR.
..RrrrrrqqR..
.dRRrrrrqRRd.
.dNnnyynnmNd.
..NNnnnnnnN..
...NN...nn...
""", 0, 6), ("""
rr....
..r...
...r..
...r..
....r.
.ddddh
....r.
...r..
...r..
..r...
rr....
""", 12, 3), ("h\n"*9, 13, 4, False)]
sentry = [(_acorn, -1, -3), ("""
RRkkkkkkkkkR.
RrkyykkkyykrR
RrkkyykyykkrR
.RrkkkkkkkrR.
..RrrrrrqqR..
.dRRrrrrqRRd.
.dNnnyynnmNd.
..NNnnnnnnN..
...NN...nn...
""", 0, 6), ("""
..mmmmm..
.mnnnnnm.
mnnrnrnnm
mnnnrnnnm
mnnrnrnnm
.mnnnnnm.
..mmmmm..
""", -7, 6), ("""
..w..
.hww.
ghhww
.ghw.
..rr.
..n..
..n..
.dd..
.dn..
..n..
..n..
""", 12, 2)]
briar = [("""
........q........
.......rqq...q...
..r...Rrqq..rq...
..rr..Rrrq.Rrq...
..RrnnNnnmnnrrn..
.nRrnmnNnmmnNnmn.
.NnnNnmnNnmnnNnm.
nnNnnNnnnNnmmnnn.
.NnNnnNnnNnnkkkkk
nNnnNnnnnnnkyykyy
.NNnNnnNnnnkkykyk
NNnnnNnnnnnkkkkkk
.NNnNnnnNnnnmmmmn
..NNNnnnnNnnwmmw.
...NN.NN..nn.nn..
""", 0, 0)]
shroom = [("""
DDd........df.
DDdd......ddff
.DDddd..ddddf.
DDddddddddddff
.DDdddddddddf.
..DDdDdddDdf..
""", -1, 15), ("""
.......rrrrrq......
.....rrrrrwwrqq....
...Rrrwwrrwwrrqqq..
..RrrrwwwrrrrrrwwqR
.RRrrrwwrrrrrrwwwrr
.RrrrrrrrrwwrrrwwrR
RRwwrrrrrwwwrrrrrrR
RRwwrrrrrrrrrrrrrrR
.RRRRRrrrrrrrrrRRR.
..EELELEELEELELEE..
...LLEELEELEELLL...
""", -3, -2), ("""
.LkkkkkkkkkL.
.LkyykkkyykL.
.LkkyykyykkL.
..LkkkkkkkL..
..DddfyydfD..
.DDdddddddfD.
.dDDddddddDd.
..DDdDddDdd..
...NN...nn...
...NN...nnm..
""", 0, 9), ("""
..mmm..
.m...m.
m.yyl.m
m.yyy.m
..Yy..m
....mm.
...m...
...m...
..mm.f.
...mff.
...m...
..ddd..
...D...
...m...
...m...
...m...
""", 13, 2)]
boar = [("""
RR..r..rr.......
.RRrrrrrrr......
RRrrRrrrrrr.....
.RrrrrRrrrrr....
RRRrrrrrRrrr....
.RrrRrrrrrrr....
RRrrrrRrrrrr....
.RRrrrrrrRrr....
RRRrrRrrrrrr....
RRrrrrrrrrrr....
.RRRrrrrRrr.....
.RR.RRrrr.......
RR...RR.........
""", -5, 3), ("""
......y...y...y....
......yy.yry.yl....
......yyyyyyyyl....
.nnn..Yyyyyyyyy.nn.
.nSnnnnnnnmmmmmnSn.
..nnnnnnnnnmmmmmn..
..NnnkkknnnkkkmmN..
..NnnkyyknkyykmmN..
..NnnnkkynnykknmN..
.NNnnnnnSSSSSSnnmN.
.NNnwnnSsskssksnwN.
.NNnwwnSsskssksnwN.
..NNwwwSSSSSSSwwwN.
..NNNwwnnkkkknwwN..
.nnNNNnnnnnnnnnNmm.
nnnnRRrrrryyrrrnnmm
nnnNNRRrrryyrrNnnmm
.nnNNNnnnnnnnmNNmn.
..NNNnnnnnnnmmmNN..
..NYYYyyyyyyyylYN..
...NNnnnn.nnnnm....
...NNnnn...nnnm....
..zzzzz....zzzzz...
""", 0, 0), ("""
..mmnnnmm.
.mmmnnnnmm
gghhhhhhww
.mmmnnnnmm
.mmmnnnnmm
gghhhhhhww
.mmmnnnnmm
..mmnnnmm.
....nm....
....nm....
....nm....
...nnmm...
...Nnnm...
....nm....
....nm....
""", 19, 3)]

# ---------------------------------------------------------------- camp 2
tadling = [("""
......AxA.....
.....AAlAA....
....fffAffff..
..ddffffffffF.
.DDDDDDDDDDDDD
..TTTttTTTttt.
.TTkkkTTkkktt.
.TTkyykkkyyktt
TTTkkyTkykkTtt
TTTTTTTTTTTttt
TTHHHHHHHHHHtt
TJHHHHHHHHHHjT
TTJHHHHHHHHjTT
.TT.TT...tt.tt
""".replace('T', 'J').replace('t', 'j'), 0, 0)]
shellback = [("""
..E...EE.......
..EE..EE..E....
...TTttttTEE...
.ETttttaaattE..
EETttTTTttaat..
.TtttTttTttat..
.TttTtTtTTtttEE
ETttTtTTtTtttE.
.TttTttttTttt..
.TTttTTTTtttT..
EETTttttttttT..
E.TTTTttttTT...
""", 0, 0), ("""
.f..f...
.F..F...
.p..p...
.ppppu..
pkkkkkk.
pkyykyy.
pkkykyk.
.pkkkkp.
.Pppppu.
.Ppppppu
""", 12, 2), ("""
PPppppppppppppppuu.
.PPPPPpppppppppppuu
""", 2, 12), ("""
.mmn
mmmn
mmnn
.mn.
.n..
pp..
""", 20, 4)]
dartfly = [("""
.aaa..aaa....
aawaa.awaa...
aaawaaaawaa..
.aaawaaaawa..
..aaataaawa..
....aataaaa..
""", -7, -3), ("""
......D......
.....D...D...
.....D..D....
....PpppppP..
...Ppppppuup.
...PpkkkkkkP.
...PpkyykyykP
...PpkkykykkP
...PPkkkkkkP.
..ddDPpppppP.
.fzDdDDzPP...
.zfzfD.P.P...
fzfzD........
zfz..........
.f...........
""", 0, 0), ("hhhhhww", 14, 7)]
eel = [("""
JJ......
JJj.....
.JJj....
.JJjj...
JJJjj...
JJ.JJjj.
J...JJjj
.....JJj
""", -6, 8), ("""
..t..t.t...
..tt.tttt..
.Ttttttttt.
""", 1, -3), ("""
....JJJJjj...
..JJJjjjjjjj.
.JJjjjjjjjjHj
.JjkkkkkkkkjHj
.JjkyykkyykjjH
.JjkkyykyykjjH
.JJkkkkkkkkjjj
..JJwjwjwjwjj.
...JJJJjjjj...
...DdfdfdfD...
..jJHHHHHHJj..
..JJHHHHHjJ...
...JJHHjjJ....
....JJjjj.....
...JJjjjj.....
""", 0, 0), ("""
y..y..l
yy.y.yl
.yyyyy.
..Yyy..
...n...
...n...
..jjj..
...n...
...n...
...n...
""", 14, 3)]
hexer = [("""
PP.........u
PPp.......pu
PPPp.....ppu
.PPp.....pu.
PPPpp...pppu
.PPpp...ppu.
PP.pp...pp.u
""", 0, 8), ("""
....PPpp.......
...PPpppppp....
..PP.PPppppu...
..P...PPppppu..
......PPppppuu.
.....PPpppppuu.
.....DDdylddff.
.....DDddddddf.
PPPPPPpppppppuuuu
.PPPPPPPPPpppppp.
""", -2, -8), ("""
.Ddddddddddf.
.DkkkkkkkkkfD
.DkyykkkyykfD
.DkkyykyykkfD
.DdkkkkkkkdfD
.DDddddddddf.
..DwkwkwkwD..
..PPpEpEppu..
.dPPJjjjJpud.
.dDJJjjjjJDd.
...JJJjjJJ...
...NN...nn...
..NNn...nnm..
""", 0, 2), ("""
.mmmm..
mm..mm.
m....m.
m...ggg
mm..gfg
.m..fHf
.m..fFf
.m..ggg
.m.....
.m.....
dd.....
.m.....
.m.....
.m.....
.m.....
""", 13, 0)]
gnash = [("""
..........
D.........
Dd........
DDd.......
DDdd......
.DDdd.....
.DDDddd...
..DDDdddd.
....DDDddd
""", -9, 8), ("""
.rrr....
rrrrr...
RRrrrr..
.RRrrrq.
...RRrr.
""", -3, -6), ("""
.....BBBbbb......
...BBBBBbbbbb....
..BBBBBwwwbbbbb..
.BBBBBBwkwbbbbbb.
YyyyyyyyyyyyyylllY
.DDdddddddddf.....
.DdkkkkkkkkkdfDDD.
.DdkyykkkyykdddddD
.DdkkyykyykkddddkdD
.DDdkkkkkkkddddddfD
..DddddddddddddddfD
..DDwDwDwdwdwdwdwd.
...DDDFFFFFFFFFFD..
.YyyBBvvvvvvbbyyl..
YyyyBBvvvvvbbbyyyl.
BBBBBBRrrrrrbbbbbb.
dBBBBYRrryyrybbbbd.
dDBBBYRRrrrrybbbdd.
.D.BBYzzzzzzybbb...
...BB.NN..nn.bb....
.....NNn..nnm......
....NNNn..nnnm.....
""", -1, -5), ("""
...ggg.....
..gg.gg....
...ggg.....
.gghhhhhw..
....gh.....
....gh.....
....gh....w
g...gh...ww
gg..gh..hww
ggg.gh.hhw.
.gggghhhw..
..ggghhw...
....gh.....
""", 18, 4)]

# ---------------------------------------------------------------- camp 3
scarab = [("""
......y.......y..
......yy..rr.yy..
.......y.rrrqy...
...TTtttYrrqyY...
..TTtttatyyyyyyy.
.TTttttttykkkkkky
.TtttttatykyykyyY
TTtttttttykkykyky
TYYyttttttykkkkky
TTTTYYyytt.yYyyY.
.TTTTTTYYy.w...w.
..zz.zz.zz.zz....
.zz.zz...zz.zz...
""", 0, 0)]
cactling = [("""
...AA.AA...
..AAxAxAA..
...AxlxA...
..AAxAxAA..
...AA.AA...
""", 1, -5), ("""
...DdddddfD..
..DddfdddfdD.
wDDdddddddfdw
.DdkkkkkkkkdD
.DdkyykyykkdD
wDdkkykykkkfw
.DddkkkkkkdfD
.DddfdddfddfD
wDDdddddddddw
.DDdfdddfddfD
..DDdddddddD.
...NN...nn...
..NNn...nnm..
""", 0, 0), (""".rrr.
rrqqr
rrrqr
Rrrrr
.RRr.""", -5, 6), (""".rrr.
rrqqr
rrrqr
Rrrrr
.RRr.""", 13, 6)]
jackal = [("""
zz....zz
zyz..zyZ
zyz..zyZ
zyzz.zyZ
zzzz.zzZ
""", 2, -5), ("""
...zzzzzzZ.....
.YBzzzzzzZZ....
.BYzzzzzzzZZZ..
.YBzkkkkkkzzZZZ
.BYzkyykyyzzzkk
.YBzzkykyzzzzZ.
.BYBzzzzzzwzw..
.YBYyyyyyylY...
.zBYYytyyyYz...
.zz.zzzzzz.zz..
.zz.vvvvvw.zz..
....vvttvw.....
....Vvttvw.....
....zz..zZ.....
...zzz..zzZ....
""", 0, 0), ("""
..l..
.yll.
.yyl.
yyyll
.Yy..
..t..
.tT..
..n..
..n..
.zz..
.zn..
..n..
..n..
..n..
""", 14, 0)]
mummy = [("""
LL..
.LLE
..LE
LLE.
""", -4, 1), ("""
....EEEEE....
..LEEEEEEEE..
.LEELLLLEEEE.
.YyyyytyyyyYY
.LEEEEEEEEEE.
.LkkkkkkkkkkE
.LkkyykkkyykE
.LkkkyykyykkE
.LLkkkkkkkkE.
..LLEEELLEE..
.ELLEELLEEEE.
.LEEELLEEELE.
..LLEEEEEEE..
...LL...EE...
..LLE..LEEE..
""", 0, 0), ("""
..f..
.fF..
.fFf.
.yyy.
.rrq.
rtttr
rrrrq
Rrrrr
.RRr.
""", 12, 4)]
golem = [("""
..rrrrrq..
.RrrrrrrqQ
RRrrrrrrrq
.LLEEEEE..
""".replace('Q', 'q'), -6, 7), (flip("""
..qrrrrr..
.qrrrrrrRR
qrrrrrrrRR
.EEEEELL..
"""), 14, 7), ("""
.........t.........
........tat........
.......Ttaat.......
......TTttaat......
...rrrrrrrrrrrrqq..
..RrrrrrrrrrrrrrqqR
..RRrrRrrrrrRrrrrrR
...RRRRRRRRRRRRRRR.
....mmiiiiiiiiil...
....mkkkkkkkkkki...
....mkyykkkkyyki...
....mkkyykkkyyki...
....mmkkkkkkkkim...
..mmmmiiiiiiiiiimm.
.mmmiiiiTTttiiiiiim
.mmiiiiTtaattiiiiim
.mmiiiiTtaattiiiiim
.mmmiiiiTTttiiiiimm
..mmmiiiiiiiiiiimm.
...nmmmiiiiiimmmn..
....mmmm...miiii...
...mmmmm...mmiiii..
...nnnnn...nnnnnn..
""", 0, -4), ("""
.miiiii.
mmiiiiii
mtTttTti
mTttTttT
mmiiiiii
mmmiiiim
.mmmmmm.
""", -8, 11), ("""
.miiiii.
mmiiiiii
mtTttTti
mTttTttT
mmiiiiii
mmmiiiim
.mmmmmm.
""", 17, 11)]
scorpion = [("""
......iiyy......
....rrryyll.....
...rrrr..yll....
..rrrR....yl....
.Rrrr......y....
.rrrR...........
RrrR............
RrrR............
RRrrR...........
.RrrrR..........
.RRrrrR.........
..RRrrrr........
""", -7, -8), ("""
...y...y...y...
...yy.yry.yl...
...yyyyyyyyl...
...YyyyyyyyY...
..zzzzzzzzZZZ..
.zzkkkkkkkkkZZ.
.zzkyykkkyykZZ.
.zzkkyykyykkZZ.
..zzkkkkkkkZZ..
.RRzzYytyyZrrq.
RRrrrrrrrrrrrqq
RRrRrrrRrrrRrrq
RrrrRrrrRrrrrrq
.RRrrrrrrrrrrr.
..RRRRrrrrrrr..
.R.R.R..r.r.r..
R..R.R..r.r..r.
R..R.....r...r.
""", 0, -4), ("""
...rrrr..
.rrrrrqqr
Rrrr..rqq
Rrr.....q
RRrr.rr..
.RRrrrrr.
..RRRrr..
""", 14, 4), ("""
..rrrr..
.rrrqqq.
Rrr...qq
Rrr....q
RRrr.r..
.RRrrr..
""", 5, 8)]
tyrant = [("""
......y......y.......
..y...yy.tt.yy...y...
..yy.yyyttHtyyy.yy...
...yyy..tH..tyyyy....
y..yy...tt.....yy..y.
yyyy....Jt......yyyy.
.yy..............yy..
.yy..............yy..
yyyy............yyyy.
y..yy..........yy..y.
""", -4, -8), ("""
..YYyyyyyyylll..
.BBbbbbbbbbbbbB.
.YYyyyyyyyyylll.
BBbYyyyyyyyylbbB
YYyYyyyyyyyylyyY
BBbYkkkyykkkybbB
YYyYkttyyttkyyyY
BBbYkktyytkkybbB
YYyYyyyyyyyyyyyY
BBbYYyyBByyyYbbB
YYy.YyyBbyyY.yyY
BBb..YyBbyY..bbB
YYyyyyyBbyyyyyyY
.VVvvtTttTtvvvw.
VvvvvtTttTtvvvww
Vvv.vtttttty.vww
VV..vvTttTvv..vw
.....vTttTv.....
.....VtttTv.....
......TttT......
.......tt.......
""", -1, -3), ("vv\nVv", -5, 11), ("""
.yy...yy.
yyy...yyl
yy.ttt.yl
yy.taa.yl
yyyttttyl
.yyyyyyl.
...yyy...
....y....
....y....
....y....
...vvv...
....y....
....y....
....y....
....y....
...yYy...
""", 15, -1)]

CAMPS_A = [
 (1, "Redthorn Glade", "bg_meadow", [("thorn_goblin", "Thorn Goblin", "", goblin), ("thorn_archer", "Thorn Archer", "", archer), ("thorn_sentry", "Thorn Sentry", "", sentry), ("thorn_briar", "Briarling", "", briar), ("thorn_shroom", "Elder Shroom", "Elite", shroom), ("thorn_boar", "Redthorn Boar", "Boss", boar)]),
 (2, "Glowmire", "bg_mire", [("mire_tadling", "Tadling", "", tadling), ("mire_shellback", "Shellback", "", shellback), ("mire_dartfly", "Dartfly", "", dartfly), ("mire_eel", "Eel Lancer", "", eel), ("mire_hexer", "Mire Hexer", "Elite", hexer), ("mire_gnash", "Gnash the Maw", "Boss", gnash)]),
 (3, "Sunken Sands", "bg_desert", [("sand_scarab", "Scarab", "", scarab), ("sand_cactling", "Cactling", "", cactling), ("sand_jackal", "Jackal Spear", "", jackal), ("sand_mummy", "Pot Mummy", "", mummy), ("sand_golem", "Ruin Golem", "Elite", golem), ("sand_scorpion", "Dune Scorpion", "Elite", scorpion), ("sand_tyrant", "Sun Tyrant", "Boss", tyrant)]),
]
