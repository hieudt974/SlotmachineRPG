"""Camps 4 to 7."""
from pal import flip

# ---------------------------------------------------------------- camp 4
miner = [("OO.\nOoo\n.oo\nOOo\n.OO", -4, 9), ("oo..\nOoo.\n.Ooo", -4, 4), ("ooi\noi.\ni..", 13, 4), ("""
....yyyyl....
..YyyyygggY..
.YyyyyygwwgY.
.YyyyyygwwgY.
YYYyyyyygggYY
.OokkkkkkkkkO
.OokyykkkyykO
.OokkyykyykkO
..Ookkkkkkko.
..OOooooooi..
.oBBobbobbBo.
.OBbbbyybbcO.
..BBbbbbbcB..
...NN...nn...
""", 0, 0), ("""
.hhhw...
gg.nhhw.
...n..hw
...n...w
...n....
...n....
..oo....
..Oo....
...n....
...n....
""", 11, 1)]
blaster = [("rr.\nRrr\n.Rr", -3, 10), ("RRr\nRrr\nrRr\nRRr", -2, 5), ("rr..\nRrr.\n.Rrr", -4, 3), ("""
..z..zz..z...
z.zz.zzz.zz.z
zzzzzzzzzzZzZ
.zzzzzzzzzZZ.
.zzzzzzzzZZZ.
.RrkkkkkkkkkR
.RrkyykkkyykR
.RrkkyykyykkR
..Rrkkkkkkkr.
..RRrrrrrrq..
.rNmmYymmmNr.
.RNnmmmmmnNR.
..NNnnnnnN...
...NN...nn...
""", 0, 0), ("""
...l.
..yo.
..n..
.rrr.
.wrq.
.rrr.
.rrr.
.rr..
""", 12, 2)]
boulderback = [("""
........o.......
.......Ooi......
..o....Ooi..o...
.Ooi..OOoo.Ooi..
.OooNnnnnnnOoi..
..NnnmnnnmnnnnN.
.NnnmmmnnmmmnnnN
NnnnmmmnNnmmnnnnN
NnNnnmnnNNnnnnNnn
NNnnnnnNnnNnnnnnn
NNNnnNNnnnnNNnnnN
LLEEEEEEEEEEEEEEL
.LLLLLLLLLLLLLLL.
..YYy..YYy..YYy..
..YYyy.YYyy.YYyy.
""", 0, 0), ("""
.yyyyl.
yyyyyyl
kkkkkky
kyykyyk
kkykykk
Yyyyyyy
.YYYyy.
""", 14, 7)]
bat = [("""
o..........
Pp.........
PPpp...PPp.
PPPppppppppp
.PPpPpppPpp.
.PP.PPpp.PP.
.P...Pp...P.
.....P......
""", -11, 0), (flip("""
o..........
Up.........
uUpp...ppp.
uuppppppppPP
.uppPpppPPP.
.uu.pppp.PP.
.u...pp...P.
.....p......
"""), 11, 0), ("""
.zz.....zz.
.zzz...zzZ.
.zzzzzzzzZ.
zzzzzzzzzZZ
zkkkkkkkkkZ
zkyykkkyykZ
zkkyykyykkZ
zzkkkkkkkZZ
.zzwkkkwzZ.
..zwzzzwZ..
...zz.zz...
""", 0, -1)]
geode = [("""
....u........u..
...uU...u...uUu.
.u.puU.uUu..pUu.
uUupuUupUU.ppuU.
puUpuUupuUupuUu.
ppuppuupuuppuu..
""", 1, -5), ("""
.nnnnn.
NnmmnnN
nnmnnnn
NnnnnnN
.NNnnN.
""", -5, 6), ("""
.nmmmn.
nmmmmnN
nnmmnnn
NnnnnnN
.NNnnN.
""", 17, 6), ("""
.....nnnnmmmnn.....
...NnnmmmmmmmmnnN..
..NnnnnnmmmmmnnnnN.
..NnkkkkkkkkkkkknN.
..NnkxxxkkkkxxxknN.
..NnkkxxxkkxxxkknN.
..NNnkkkkkkkkkknNN.
.NnnnnnmmmmmmnnnnnN
.NnnmmLLLLLLLmmnnnN
NnnmmLkpkukpkkLmmnn
NnnmLkpuUuUupukLmnn
NnnmLkpuUwUuuukLmnn
NNnnLkkpuUuupkkLnnN
.NNnnLkkpkukkkLnnN.
..NNnnLLLLLLLLnnN..
...NNnnnnnnnnnnN...
...NNnnn...nnnn....
..NNnnnn...nnnnn...
""", 0, 0), ("""
.nnmmn.
nnmmmmn
nnmmmnn
NnnnnnN
NNnNnNN
.NN.NN.
""", -7, 10), ("""
.nnmmn.
nnmmmmn
nnmmmnn
NnnnnnN
NNnNnNN
.NN.NN.
""", 18, 10)]
foreman = [("ro.\nOoo\n.oo\nOOo\nOo.", -5, 12), ("RRrr\nRrrr\nRryr\nRrrr\nRRrr", -4, 7), ("oo...\nOooo.\n.Oooo\n..OOo", -5, 3), ("""
.....oooiigggg..
...OooooiigwwYg.
..OoooooiigwwwYg
..OooooooigwwYg.
..Ooooooooigggg.
.OOOooooooooiiiii
..ookkkkkkkkkko..
..ookyykkkkyyko..
..ookkyykkyykkooo
..OookkkkkkkkoooO
...OOoooooowowoO.
..NNnYyyyynmnn...
.NnnnYyyyynmmnn..
.NNnnnyyynnnmnN..
..NNnnnnnnnnnN...
..zzNNYylYnnzz...
....NNn..nnm.....
...NNNn..nnnm....
""", -1, -3), ("""
..mm.gg......
.mmmyghh.....
nnmmyghhhh...
nnmmyghghhhh.
nnmmyghhghhwww
nnmmyghghhhh.
nnmmyghhhh...
.nmmyghh.....
..nn.gg......
""", 11, 7), ("oo\nOo", 13, 14)]
cinderjaw = [("""
....o.....
...oo..o..
..oyo.oo..
.oyyooyo..
.oylyyyo..
.ooylyoo..
..oyyyo...
...RR.....
..RRR.....
..RRr.....
.RRr......
.RRr......
.RRrr.....
.RRrrr....
..RRrrrr..
...RRrrrrr
....RRrrrr
""", -9, -7), ("""
........o....o..........
...o...oi...oi...o......
..oi..ooi..ooi..oi......
..ooRRoooRRoooRRooRR....
.RRRRrrrRRrrrRRrrrrRR...
RRrrrrRrrrrRrrrrRrrrrR..
RrrorrrrrorrrrorrrrrrR..
RrooirrrooirrrooirrrRR..
RrrorrrRrorrrrrorrrRR...
RRrrrrRRRrrrrrRrrrRR....
.RRoooRRRoooooRRRRR.....
..RRRR...RRRR...RRR.....
..Rrrr...Rrrr...Rrrr....
..EwEw...EwEw...EwEw....
""", 0, -2), ("""
.L.......L.....
.LE......LE....
.LEE.....LEE...
..LEERrrrrEEr..
..RRrrrrrrrrrr.
.RkkkkkkkkkrrrR
.RkyykkyykkrrrrR
.RkkyykyykkrrkrR
.RRkkkkkkkrrrrrR
.RoRwRwRwRwRwRwR
.RooooooooooooR.
..RRwRwRwRwRwR..
...RRrrrrrrRR...
""", 15, -5)]

# ---------------------------------------------------------------- camp 5
wolf = [("""
.55.
555v
455v
4555
.455
..44
""", -4, 2), ("""
.........z...z..
........zzZ.zzZ.
..Z..Z..zzZZzzZ.
.zZZzZZzzzZZZZZ.
zzzZZZZkkkkkkkZZ
zzzzZZZkyykkyykZZ
zzzzzZZkkyykyyZZk
zzzzzZZZkkkkZZZZk
zz5zzzZZZZkwkwkw.
.555zzzZZ5vvvvv..
.55555zzz555vv...
.zz5.zzz5.55.....
.55..zz..55......
.555.555.555.....
""", 0, 0)]
owl = [("""
nN......
nnN.....
nmnN....
NnmnN...
.NnmnnN.
NnnNnnnN
.NnnNnnn
..N.NnNN
""", -6, 3), (flip("""
nN......
mnN.....
mmnN....
nmmnN...
.nmmnnN.
nnmNnnnN
.nmnNnnn
..n.NnNN
"""), 11, 3), ("""
...PPpp......
..PPppppp....
.PP.Ppppp....
.P...Ppppu...
.....Ppppuu..
....PPppppu..
....Yyyyyly..
.PPPpppppppuu
..NkkkkkkkkN.
..NkyykkyykN.
..NkkyykyykN.
..NNkkyykkNN.
..NEEEYYEEEN.
..NELELELEEN.
...LELELEEL..
...NLELELEN..
....Yy.Yy....
""", 0, -5)]
stump = [("""
.dff....
ddff....
.DDd.df.
...Dddff
....Ndd.
....N...
....n...
""", 2, -6), ("up.\npuu\n.pp", 11, -1), ("""
...mmmmmmmmm...
..miimiimiimmN.
..mmiimmiimmnN.
..NmmmmmmmmnnN.
..NnnnnNnnmnnN.
..NnkkkkkkkknN.
..NnktHkkkHtknN
.NNnkkttkttkknN
.NnnkkkkkkkkknN
.NnNkHkHkHkkNnN
.NnnNkkkkkkNnnN
.NnnnNnnnNnnmnN
.NnnnNnnnnNnmnN
.NNnnNNnnnNnnNN
.NNnNnnNnnnNnnN
NNnn.NNn.nnn.nnn
""", 0, 0), ("""
.nnnn.
Nnmmnn
Nnnmnn
NnNnnn
.NNNn.
""", -6, 8), ("""
.nmmn.
nnmmmn
nnnmmn
NnNnnN
.NNNN.
""", 14, 8)]
sprout = [("""
.dff...ff.
ddfff.fffd
DddffDffdd
.DDdfNfdd.
....DN....
....n.....
""", 0, -6), ("""
..NnnnnN..
.NnnmmnnN.
NnkkkkkknN
NnkttkttkN
NnkktkktkN
NNnkkkknnN
.NNnnnnNN.
..NN..nn..
""", 0, 0)]
wisp = [("""
.....a......
.....aa.....
....taa.....
....taaa....
...ttaawa...
..ttaawwaa..
.Tttaaaaaaa.
.TkkkkkkkkaT
TtkyykkkyykaT
Ttkkyykyykkaa
TttkkkkkkkaaT
.TttttaaaattT
..TT.Ttt.TTT.
""", 0, 0), ("T.\ntT\n.t", -3, 7), (".T\nTt\nt.", 14, 7)]
banshee = [("""
......VVvvv.
...VVvvvvvvv
.VVvvvvvvvvv
VVvv.vvvvvvv
...VVvvvvvvv
.VVvvvvv.vvv
VVvv..VVvvvv
..VVVvvvvvv.
.VVv..Vvvv..
VV...VVvv...
""", -10, -1), ("""
..p...U...p..
..pp.uUu.pu..
..ppppUpppu..
""", 0, -4), ("""
..VvvvvvvwV..
.VvvjjjjjjwV.
.VjjjjjjjjHj.
.VjkkkjjkkkH.
.VjkxxkkxxkH.
.VJkkxkkxkkj.
..JjjjjjjjjV.
..JJjkkkkjJ..
...PPJkkJp...
..PPppppppu..
..PPPppppuu..
.PPpPpppupuu.
.PPppPppuppu.
PPp.PPpp.ppuu
PP..Pppp..puu
P...PP.p...u.
....P..p.....
""", 0, 0), ("""
.....H.
jjj.jj.
.Jjjjjj
...JjH.
....J.H
""", 12, 6)]
werewolf = [("""
..zz....
.zzZ....
zzzZ....
zzZZ....
zzzZz...
.zzzzzz.
..zzzzzz
""", -7, 12), ("""
......zz....zz....
.....zzz...zzZ....
.....zzzz.zzzZ....
..z.zzzzzzzzzZZ...
.zzzzzkkkkkkkkZ...
zzzzzzkyykkkyykZZZ
.zzzzzkkyykyykkZZk
zzzzzzzkkkkkkkZZZZ
zzzzzzzzZZwkwkwkwk
.zzzzzzzzZZkkkkkk.
zzzzzzzZZZ5w5w5w..
zzzzzzz5555ZZZZ...
zzzzzz555555ZZZ...
.zzzzzz5555ZZZ....
..zzPPPppppppu....
..zPPPpppppppuu...
..zzPPpPpppupu....
..zzzz....ZZZZ....
..zzz......ZZZ....
.zzzz.....ZZZZZ...
.EzEz.....EZEZE...
""", 0, -4), ("""
.zzz..
zzzZ..
zzzz..
zzzz..
.zzzz.
.EzEzE
.E.E.E
""", -3, 8), ("""
..ZZZ....
.zZZZZ...
..zzZZZ.E
....zZZEE
....zzZZE
.....E.EE
.....E...
""", 14, 7)]
moonfang = [("""
.vv.........
vvww........
vvvww.......
Vvvvww......
VvvvvwV.....
VVvvvvvV....
.VVvvvvvv...
..VVvvvvvvv.
...VVVvvvvvv
.....VVvvvvv
""", -11, 11), ("""
...............yy.....
..............yy......
.......v......yy...yl.
......vv..vv..yyyyyyl.
...v.Vvv.vvw...yyyyl..
...vvVvvvvvw..vw......
.V.vvvvvvvvvvvvww.....
.VvvvvvvkkkkkkkkwwV...
VVvvvVvvkxxkkkxxkwwww.
.VvvvVvvkkxxkxxkkwwwkk
VVvvVvvvvkkkkkkkwwwwkk
VvvvVvvvvvvvwkwkwkwkw.
VVvvVVvvvvvvvkkkkkkk..
.VvvvVvvvvvvvwkwkwkV..
VVvvvVVvvvvvvvvvvvV...
VvvvvvVvvwwwwvvvV.....
VVvvvvvvwwwwwwvvvv....
.VvvvvvvwwwwwwvvvvV...
.VVvvvvvvwwwwvvvvvV...
..VVvvYyyyyyyyyyvV....
...VvYyyyylyylyyyv....
...VvvYyyYyyYyyYvv....
...VvvvYvvvvvYvvvv....
...Vvvvv.....Vvvvv....
..VVvvv.......Vvvv....
..VVvvvv.....VVvvvv...
..EvEvEv.....EvEvEv...
""", 0, -8), ("""
..vvv..
.vvvvV.
VvvvvV.
Vvvvv..
Vvvvv..
.Vvvvv.
.VvvvvV
.EvEvEv
.E.E.E.
""", -5, 7), ("""
.vvv.....
vvvvvv...
Vvvvvvv.E
.VVvvvvEE
...VvvvvE
...vvvvEE
....E.E..
""", 17, 7)]

# ---------------------------------------------------------------- camp 6
cutthroat = [("""
.44.
4554
z44z
4554
zz4z
.55.
""", -5, 7), ("rrr.\n.Rrr\nRRr.", -4, 3), ("""
.zz.....zz...
.z5z...z5z...
.z555555vz...
.RrrrrrrrrqR.
.RrrrrrrrrqR.
.5kkkkkkkkk5.
.5kyykkkyykv.
.5kkyykyykkv.
..5vkkkkkvv..
...5vvkkvv...
..zRrrrrqrz..
.5NnnyynnmN5.
..NNnnnnmN...
...NN..nn....
""", 0, 0), ("""
.www..
...hww
....hw
....hw
....hw
...hw.
..hw..
.yyy..
.55...
.n....
""", 11, 2)]
crossbow = [("""
.oo..
oooo.
wooo.
wwoo.
.wooo
..OO.
""", -5, 6), ("pp..\n.Ppp", -3, 4), ("""
.oo.....oo...
.oOo...oOo...
.oooooooooi..
.Pppppppppu..
.Pppppppppu..
.ookkkkkkkko.
.ookyykkyyki.
.ookkyykyyki.
..wwkkkkkkww.
...wwwkkww...
..PDddddfdP..
.oDDdddddfDo.
..NNnnnnnm...
...NN..nn....
""", 0, 0), ("""
....h...
....gh..
.....gh.
mmmmmmmhw
nnnnnnnhw
.oo..gh.
....gh..
....h...
""", 9, 7)]
barrel = [("rr..\nRrrr\n.RRr\nRr..", -3, 1), ("""
.NNN......nnn.
.NnnN....nmmn.
.NNnnnnnnmmnn.
.RRrrrrrrrrqqR
.RRrrrrrrrrrqR
.NnkkkkkkkkkmN
.NnkyykkkyykmN
.NnkkyykyykkmmN
.NNnkkkkkkmmmkN
..NNnnnnnnmmmN.
GgghhhhhhhhhhwwG
.nnmnnmmnmmnmmn.
.nnmnnkkkkknmmn.
.nnmnkykykyknmn.
.nnmnnkyyyknmmn.
.nnmnnnkkknnmmn.
GgghhhhhhhhhhwwG
..NNnmnnmmnmmN..
...NNn...nnm....
..NNNn...nnnm...
""", 0, 0), ("nnn\nNnn\nNnn\nNNn\n.NN", -3, 10), ("""
.mhm..
mmmmh.
hmmmmm
mmhmmh
.mmmm.
.nmm..
..nn..
.nn...
nnn...
nn....
""", 15, 4)]
looter = [("""
....yyy.......
..mmlyylm.....
.mmiiyyiimm...
mmiiiiiiiiim..
mmiiylyiiiiim.
mmiiyYyiiiiim.
nmmiiyiiiiiim.
nnmiiiiiiiimm.
.nmmmiiiiimm..
..nnnmmmmmm...
""", -4, -1), ("AA..\n.AAA\n...A", -7, 9), ("""
...55.....
..5AA5....
..5AA5444.
..44444444...
.44kkkkkk44..
.44kyykyyk444.
.44kkykykk4444A
..44kkkk4444kAA
...4444wkwkw...
..NNnnnN.......
.NNnnnnn4......
.44nnnnN.......
...44..44......
...A....A......
""", 5, 0)]
powder = [("""
.rrr....
rrrqr...
RRrrqr..
.RRrrrr.
...RRrr.
""", -4, -8), ("""
YyY..
YyyY.
rRrr.
rrrr.
""", -4, 6), ("""
.....zzzzZZ......
...zzzzzzzZZZ....
y.zzzzwwwzzZZZ..y
yzzzzzwkwzzzZZZyl
.yyzzzzzzzzzZyyl.
...yyyyyyyyyyl...
..SSkkkkkkkkkSs..
..SSkyykkkyykss..
..SSkkyykyykkss..
..SSkkkSSSkkkss..
..wSSSSkSkSSSsw..
..wwSSSSSSSSsww..
..VwwwwkkkwwwwV..
.RRrVwwwwwwwVrqR.
RRrryVvwwwwvyrrqr
RrrryyVvwwvyyrrrr
RrrRNNyyllyNNRrrr
.SS.rRvvvvvRr.SS.
..RRrrvvvvvrrqq..
..RR.NNN.nnn.qq..
....NNNn.nnnm....
""", 0, -7), ("""
.....l
....oy
...n..
.zzz..
zzwzz.
zzzzz.
zzzzz.
.zzz..
.SS...
""", 16, 1), (".zzz.\nzzwzz\nzzzzz\n.zzz.", -5, 10)]
duelist = [("""
.oo...
ooow..
oowww.
Ooooo.
Ooooow
.OoooO
..OOoo
""", -7, 7), ("rrr..\n.Rrrr\nRrr..\nR....", -4, 0), ("""
.oo......oo..
.oOoo..ooOo..
.oOwo..owOo..
.oooooooooii.
RrrrrrrrrrqqR
RRrrrrrrrrrqR
.ookkkkkkkkki
.ookyykkkyyki
.ookkyykyykki
..wwkkkkkkkw.
...wwwwkkww..
..PPpwrrwppP.
.PPpprrrrppuu
.PPpPyyyypPuu
PPppPprrppPpu
PPp.PprrppPuu
PP..NN..nn..u
....NNn.nnm..
""", 0, -4), ("""
.........www
......hhw...
...hhhw.....
y.hhw.......
yyy.........
oyy.........
Oy.y........
""", 12, 3), ("zz\nzz", -3, 8)]
raven = [("""
...........zP
..zz.....zzPp
.zzPPp..zzPPp
zzzPPppzzPPpp
.zzPPpPPPPppp
zzVPPPpPPpPpp
.zzVPPPPpPPpp
zzPzVPPpPPPpp
.zzPPPVPpPPPp
..zzPzPPPPPp.
.zzPzzPzPPp..
....zPzPP....
.....z.z.....
""", -12, -2), (flip("""
...........uP
..pp.....ppuu
.ppuup..ppuup
pppuuuppuuupp
.pppuuPpuuupp
ppvPupuPPuupp
.ppvPuuuPPupp
ppPpvPupuPPpp
.pppPPvPuPPPp
..ppPpPuuPPp.
.ppPppPpPPp..
....pPpPP....
.....p.p.....
"""), 13, -2), ("""
....y..y..y....
....yy.yy.yl...
....yyytaylyl..
....YyyTtyyyl..
...zzzzzzzzZZ..
..zzzzzzzzzzZZ.
..zzkkkkkkkkkZyyy
..zzkxxkkkxxkyyyyyl
..zzkkxxkxxkkYyyyyyl
..zzzkkkkkkkZYYy..Y
..zPzzzzzzzzZZ....
.PPzzyyyyyZzZPP..
.PPPzzrrrzzZPpp..
.zPPzrrlrqzZPpP..
.zzPPYyyyyyPpPZ..
..zPzzrrrzzPPZ...
..zzPzRrrzPzZ....
...zPzRrrzPZ.....
....zzzrzzz......
.....PzrzP.......
......zPz........
.......z.........
""", 0, -6)]

# ---------------------------------------------------------------- camp 7
guard = [("L..\nLE.\nLEE\n.LE", -2, -1), ("..E\n.EE\nLEE\nLE.", 12, -1), ("""
...BBbbbbb...
..BBbbbbbbc..
.BBbbbbbbbcb.
.YyyyyyyyylyY
.12kkkkkkkk2.
.12kyykkyyk3.
.12kkyykyyk3.
.122kkkkkk23.
..12w222w23..
.GgBBbbbbbgG.
.2BBbyybbbb3.
..GggggghhG..
...NN...nn...
..NNn...nnm..
""", 0, 0), ("""
.ggggg.
gBBgbbg
gBBgbbg
gBBgbbg
gByyybg
gByyybg
gBBgbbg
gBBgbbg
gBBgbbg
.ggggg.
""", -6, 4), ("""
......hw..
nnnnnnhhww
......hw..
""", 11, 9), ("23\n12", 12, 9)]
thrower = [("""
....nnnnmm...
..NNnnnnnmmm.
.NNnnnnnnnmmn
.Nnnnnnnnnnmn
.NnnnNnNnnnnn
.NnkkkkkkkkkN
.NnkyykkkyykN
.NnkkyykyykkN
..1kkkkkkkkk.
..12222w2w3..
.122NNnn2233.
.122NNnnn233.
..NNnnNnnmn..
..N.NN.nn.n..
...NN...nn...
..NNn...nnm..
""", 0, 0), ("""
..ggggh..
.GgghhwhG
GggghhhhG
GgGgghhhg
GGgGgghgg
GGGgggggG
.GGGGggG.
""", 8, 6), ("23\n22", 9, 11), ("23\n22", 15, 7)]
hammer = [("LL.\nLEE\nLEE\n.LEE\n..LE".replace(' ', ''), -1, -5), (flip("EE..\nLEE.\nLEE.\n.LEE\n..LE"), 13, -5), ("""
....BBbbbbbbc.....
...BBbbbbbbbbc....
..BBbbbbbbbbbbc...
..YyyyyyyyyyylY...
..12kkkkkkkkk23...
..12kyykkkyyk23...
..12kkyykyykk23...
..122kkkkkkk223...
.GgG12w2222w2gGg..
GgghG122222223ghhG
GggghG1222223ghhhG
.GgggBBbbbbbbghhG.
.122BBBbbbbbbb223.
.122nnnntanmmm233.
.112BBBbbbbbbb223.
..11BBBbb.bbbb23..
....NNNn..nnnm....
...NNNnn..nnnnm...
""", -1, -4), ("12\n122\n122\n.12", -4, 7), ("""
.gggghhh.
gggghhhhw
ggBbbchhw
ggBtabhhw
ggBbbbhhw
gggggghhh
.gggggg..
...mn....
...mn....
...mn....
..223....
..122....
...mn....
...mn....
""", 17, 0)]
sapper = [("""
..l.
.oy.
.n..
.n..
nnnn
yyyy
rrrr
RrrR
yyyy
RRrr
""", -5, 2), ("""
...bb........
..bbbbb......
.bb.Bbbb.....
.b..Bbbbb....
...BBbbbbc...
..BBbbbbbbc..
.VvvvvvvvvvV.
.1kkkkkkkkk2.
.1kyykkkyykSs
.1kkyykyykkss
.VvvvkkkSSvv.
..VvvvvvvvV..
..BVvvvvvvB..
.sBBVvvvvbbs.
..NNyyyynnN..
...NN...nn...
""", 0, -4)]
shaman = [("""
E..E....
E.EE.E..
EEE..E..
.LE.EE..
.LEEE...
..LLE...
...LE...
""", -3, -8), (flip("""
E..E....
E.EE.E..
EEE..E..
.LE.EE..
.LEEE...
..LLE...
...LE...
"""), 10, -8), ("""
VVBBbbbbbbbbbbcvv
.VVBBbbbbbbbbbvv.
.VvBBbbbbbbbbcvv.
""", -1, 13), ("""
....BBbtabbb....
...BBbbtabbbb...
..VvvvvvvvvvvV..
.VvvvvvvvvvvvwV.
.VvkkkkkkkkkkvV.
.VvktakkkktakvV.
.VvkkttkkttkkvV.
.VvvkkkkkkkkvvV.
..VvwwwkkwwwvV..
.BVVwwwwwwwwVbB.
BBbVVwwwwwwVbbbb
BBbbVvwwwwvbbbcb
.BBtbbVvvVbbtbb.
.BBbtbbVVbbtbbb.
.BBbbbbbbbbbbcb.
.VvvvvvvvvvvvvV.
...NN......nn...
""", 0, 0), ("23\n12", -2, 11), ("""
..GGgg..
.GGBBgg.
GGBtBBgg
GGBBtBgg
GGBtBBgg
.GGBBgg.
..GGgg..
...mm...
...yn...
...mm...
...mm...
..232...
..122...
...mn...
...mm...
...mn...
...mm...
""", 15, 0)]
king = [("""
....VvvVvvvvvvvvvvvvVvvV......
..VvvvvvvvvvvvvvvvvvvvvvvV....
.VvvVvvvvvvvvvvvvvvvvvvVvvV...
BBVvvvVvvvvvvvvvvvvvvvVvvVbb..
BBBbVVBRRrrrrrrrrrrrrRbVVbbb..
BBBbbBRRRrrrrrrrrrrrrrRbbbbbb.
BBBbbBRRRrrrrrrrrrrrrrRbbbbbb.
.BBbbBRRRrrrrrrrrrrrrrRbbbbbc.
BBBbbBRRRrrrrrrrrrrrrrRbbbbbbc
BBBbbBRRRrrrrrrrrrrrrrRbbbbbbc
BBBbbBRRRrrrrrrrrrrrrrRbbbbbbb
VvvvvvRRRrrrrrrrrrrrrrRvvvvvvw
VVvvvvVRR...........rrVvvvvvvV
.VVVVV.................VVVVVV.
""", -6, 11), ("""
....y....y....y....
....yy..yyy..yl....
....yyyyytayyyyl...
....YyyyytayyyyY...
....Yyyyyyyyyyyy...
...1222222222223...
.11122222222222333.
.12122vvv22vvv2323.
.1112kkkk2kkkk2233.
...12kyykkkyyk223..
...12kkyykyykk223..
...1222kk2kk22223..
...1w22222222w223..
...1wvvvvvvvvvw23..
...VvvvkkkkkvvvvV..
..YVvvvvvvvvvvvvvY.
.YyyVvvvvvvvvvvvyyl
1YtaYVvvvvvvvvvYtay
12YyBBVvvvvvvvvbYy2
122BBBBVvvvvvvbbb22
122BBBBBVvvvvbbbb22
.12BBBBBBVvvbbbbb2.
..yyyyyyyytayyyyl..
..YyyyyyyyTtyyyyy..
...BBBBbbbbbbbbb...
...VBBBVbbbbVbbb...
...BBBBB...bbbbb...
...NNNnn...nnnnm...
..NNNNnn...nnnnnm..
""", 0, -5), ("122.\n1222\nYyyy\n1222\n.112", -4, 12), ("""
...ggggggghh...
..ggggggghhhw..
.yyyyyyyyyyyyl.
.gggggggghhhhw.
.gggggggghhhhw.
.ggggBbcghhhhw.
.ggggBtaghhhhw.
.ggggBbbghhhhw.
.gggggggghhhhw.
.YyyyyyyyyyyyyY
..Ggggggggghhh.
...GGGGGGgggg..
......nn.......
......mn.......
.....yyyy......
......mn.......
....12233......
....12223......
....11222......
......mn.......
......mn.......
.....yyyl......
""", 19, 2)]

CAMPS_B = [
 (4, "Red Rock Hills", "bg_redrock", [("rock_miner", "Kobold Miner", "", miner), ("rock_blaster", "Kobold Blaster", "", blaster), ("rock_boulderback", "Boulderback", "", boulderback), ("rock_bat", "Ember Bat", "", bat), ("rock_geode", "Geode Golem", "Elite", geode), ("rock_foreman", "Drill Foreman", "Elite", foreman), ("rock_cinderjaw", "Cinderjaw", "Boss", cinderjaw)]),
 (5, "Howling Woods", "bg_darkwood", [("howl_wolf", "Dire Wolf", "", wolf), ("howl_owl", "Owl Witch", "", owl), ("howl_stump", "Hollow Stump", "", stump), ("howl_sprout", "Sprout", "", sprout), ("howl_wisp", "Wisp", "", wisp), ("howl_banshee", "Banshee", "Elite", banshee), ("howl_werewolf", "Werewolf", "Elite", werewolf), ("howl_moonfang", "Moonfang", "Boss", moonfang)]),
 (6, "Bandit Hideout", "bg_hideout", [("band_cutthroat", "Cutthroat", "", cutthroat), ("band_crossbow", "Crossbow Fox", "", crossbow), ("band_barrel", "Barrel Brute", "", barrel), ("band_looter", "Looter", "", looter), ("band_powder", "Powder Baron", "Elite", powder), ("band_duelist", "Blade Dancer", "Elite", duelist), ("band_raven", "Raven Queen", "Boss", raven)]),
 (7, "Giant's Fortress", "bg_fortress", [("fort_guard", "Gate Guard", "", guard), ("fort_thrower", "Rock Thrower", "", thrower), ("fort_hammer", "Hammer Ogre", "", hammer), ("fort_sapper", "Sapper", "", sapper), ("fort_shaman", "Rune Shaman", "Elite", shaman), ("fort_king", "King Gorrum", "Boss", king)]),
]
