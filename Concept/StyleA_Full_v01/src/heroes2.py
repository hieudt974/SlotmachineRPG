"""The other five heroes, and Rowan's third form redrawn. Same rules as heroes1.py."""
from pal import flip
from heroes1 import HEROES as FIRST, FLOAT, rowan3 as _old

rowan3 = [("""
...RRrrrrrrrrqq...
..RRrrrrrrrrrrqq..
..RRrrrrrrrrrrrqq.
.RRrrrrrrrrrrrrrq.
.RRrrRrrrrrRrrrrqq
RRR.rrrrrrrrrr.rrq
EE....EEEEEE....EE
""", -4, 9), ("""
......rrrqqq...
....rrrrrrqqqq.
...rrrrrrrrrqqq
..rrrRRRRRrrrrq
.rrrR.....RRRrr
.rrR...........
rrrR...........
rrR............
rrR............
.rr............
""", -3, -4), ("""
....yylly....
..YyyyllyyY..
.YyyyyllwwyY.
.YyyyyllwwyY.
YYyyyyyyylllY
.GGkktkktkkG.
.GGkktkktkkG.
.GgghhhhhhhG.
..GghkhkhhG..
YyyRrrrrqRyyl
yylyBbbcbyyyl
YyyBbbbbcbYyy
.GGYyyyyllYGh
..GBbbbbbcBG.
..GG.GG.gg...
..Yyy..yyl...
""", 0, 0), ("""
yyyyyyyl
yBbbbbby
ybblybby
ybyyyyby
ybblybby
ybblybby
ybblybby
ybbyybby
yBbbbbBy
Yyyyyyyy
.YYYYYY.
""", -8, 5), _old[4]]

# ------------------------------------------------------------------ BO
bo1 = [("""
..rr
rrr.
.RRr
rR..
""", -3, 2), ("""
....rrrrr....
..Rrrrrrqqr..
.Rrrwrrrqwqr.
.RrrrrrwrrrR.
.RRRrrrrrrRR.
.NN888888888.
.N78We88eW87.
.y78We88eW87.
..7788888877.
...vvbvvbv...
..Vvbbvbbvv..
..BBbyybbcB..
...NN..nn....
""", 0, 0), ("88\n78", -1, 9), ("""
..w.
.hw.
hhww
.gh.
.m..
.m..
.m..
88..
7m..
.m..
""", 12, 2)]
bo2 = [("""
...yyyylly...
..yyyyyylly..
.YyyyyyyyllY.
.YyyyyyyyylY.
.YYYYyyyyyYY.
.YYYYYYYYYYY.
.YN88888888nYY.
..N8We88eW8n...
..N8We88eW8n...
..NnnnSSnnmn...
..NNnnRRnnmn...
.YyNnnnnnmyyY..
.YyyNnnnmyylY..
.YYynYyynyyYY..
..YyyYyyyylY...
...NN...nn.....
...NNn..nnm....
""", 0, 0), ("YYYyyyyyyyyylllyy\n.YYYYYYYYYYYYYYY.", -2, 5), ("88\n78", -2, 12), ("""
...w..
..hww.
.ghww.
gghhww
g.gh.h
..mm..
...m..
...m..
...m..
..888.
...7..
...m..
...m..
""", 12, 2)]
bo3 = [("""
.vvv...
vvwwvv.
Vvvwwvv
.VVvvvv
...VVv.
""", -4, -5), ("""
BB.....
bBB....
BBBb...
BBBbb..
BBBBb..
YYYy...
""", -4, 9), ("""
....BBBbbbb....
Y..BBBBbbbbb..l
yYBBBBwwwbbbbyl
ByyBBBwkwbbbylb
.BByyyyyyyylbb.
..NN888888888..
..N78We88eW87..
..N78We88eW87..
..NNnnSSnnnmn..
..NNnnRRnnmmn..
.YyyNnnnnnmyyl.
.yylBNnnnmBylly
BBYYBbvvvbbYYbb
BBBbRrrrrrqBbbb
.BB.BBvvvbB.bb.
..BByBByybbybb.
....NN...nn....
...NNn..nnm....
""", -1, -3), ("88\n78", -3, 11), ("""
....yyy....
....y.y....
....yyy....
..hhhhwww..
....gh.....
....gh.....
g...gh...w.
gg..gh..ww.
.gg.gh.ww..
..gghhww...
....hw.....
....88.....
....78.....
""", 13, 1)]
bo4 = [("""
.o......o......i.
.oo..o..oo..i.ii.
..oo.oo.oo.ii.i..
...ooo..oo..iii..
O...ooo.oo.iii..i
OO...oooooooi..ii
.OOoooooooooooii.
""", -2, -7), ("""
JJ.......jj
JJJ.....jjj
JJJj...Jjjj
.JJJ...Jjj.
JJJJ...Jjjj
.J.J...J.j.
""", 0-1+1, 10), ("""
.YyylyyxyylyY.
.JjjjjjjjjHHj.
JJjjjjjjjjjHjj
JJjkkjjjjkkjjj
.JjkykjjkykjH.
.JjjyyjjyyjjH.
.JJjjjjjjjjjj.
..PppuppupuuP.
.PppuPpuPpuPup
.PpPpuPpuPpupp
.zPpPpuPpuPpZz
.zzYPyyPylPyzZ
..zzPzzPzzPZZ.
.PpppppppppuuP
PppAppuAppuAuu
PpPpPppPppuPpu
.P.PP.PP.pp.u.
""", 0, 0), ("jj\nJj", -2, 11), ("""
y...l...y
yl.yyl.yl
yy.yyl.yl
yy.yyl.yl
.yyyyyyl.
..YyyyY..
....y....
....y....
....y....
....y....
...jjj...
....J....
....y....
....y....
....y....
""", 12, -2), ("H", -5, 0, False), ("H", 22, 13, False), ("a", 10, -8, False)]

# ------------------------------------------------------------------ MORROW
mo1 = [("""
....zzZ......
..zzzzZZ.....
.zz.zzZZZ....
.z..zzzZZZ...
...zzzzzZZZ..
...DDdddddf..
.zzzzzzzzzZZZZ
..KkkkkkkkkkK
..zz9k99k99z.
..zz9ke9ek9z.
..z09je9ej9z.
...0099999...
..zzzZZZZzz..
.zzZzzZZzzZz.
..zzNyyNzZz..
...NN..nn....
""".replace('K', 'z'), 0, -3), ("""
.g.
ggg
gjg
gjg
ggg
""", -4, 9), ("""
.hh.
hhww
hhww
ghhw
.gh.
.m..
.m..
99..
0m..
.m..
.m..
""", 13, 3)]
mo2 = [("""
L.......
LE......
LEE.....
.LEE....
.LLEE...
..LLEE..
""", -3, -5), (flip("""
E.......
EE......
LEE.....
.LEE....
.LLEE...
..LLEE..
"""), 7, -5), ("""
DDd..
DDdd.
DDDd.
DDdd.
.DDd.
D.D..
""", -3, 11), ("""
....zzzZ.....
..zzzzzZZZ...
.zzzzzzzZZZz.
.zzEEEEEEEZz.
zzEEEEEEwwEzz
zzEkkEEkkEEzz
zzLkjEEkjEEzz
.zLkkEEkkEEz.
.zzLEEkEEEzz.
..zLEEEEEEz..
.DDLEkEkEEdf.
DDddLEEEEddff
.DdddddddddfD
..PpEEpEEpuP.
..PPpyyyypu..
..PPpppppuu..
...NN...nn...
""", 0, 0), ("EE\nLE", -2, 12), ("""
.EEw.
EEEEw
EkEkE
EEEEE
.EkE.
..E..
.LE..
..E..
..E..
.EEE.
..L..
..E..
.LE..
..E..
""", 12, 0)]
mo3 = [("""
z...z...z
zz.zZz.zZ
zzzzjzzzZ
ZzzzzzzZZ
""", 2, -4), ("""
PPp.........pp.
PPpp.......ppuu
PPPp.......ppuu
PPPpp.....pppuu
.PPPp.....ppuu.
PPP.pp...pp.puu
.P...P...p...u.
""", -1, 11), ("""
....ppppu....
..PppppppuuP.
.PPppppppuuup
PPppppppppuup
PPpEEEEEEEEup
PpEEEEEEEwwEp
PpLkkkEEkkkEp
PpLkjkEEkjkEp
PpLkjkEEkjkEp
.PLLEEkEEEEP.
.PPLkEkEkEP..
..PPLEEEEpP..
.zzPPyjyppzZ.
zzZpppyppppZz
.zPPpppppuuz.
.PPpEEpEEpuu.
.PPppppppuuu.
...NN...nn...
""", 0, 0), ("""
..j..
.jH..
.jHj.
jjwHj
.jHj.
.zz..
""", -5, 7), ("""
...j...
..jH...
..jHj..
.jHwHj.
.jHwHj.
z.jHj.z
zz...zZ
.zzzzZ.
...z...
...z...
..EEE..
...L...
...z...
...z...
...z...
""", 12, -1)]
mo4 = [("""
..zz......
.zzZ......
zzzZ......
zzZ.......
zzZ.......
zzzZ......
.zzzZZ....
..zzzzZZ..
...zzzzz..
""", -5, -9), (flip("""
..zZ......
.zZZ......
zzZZ......
zzZ.......
zzZ.......
zzzZ......
.zzzZZ....
..zzzzZZ..
...zzzzz..
"""), 9, -9), ("""
....RRrrrrrrrrrq....
..RRRrrrrrrrrrrrqq..
.RRRrrrrrrrrrrrrrqq.
.RRrrrrrrrrrrrrrrqq.
RRRrrRrrrrrrrRrrrrqq
RR.rRRrrrrrrrRR.rrrq
R...R.RR...RR.R...rq
....R..R...R..R....r
""", -3, 11), ("""
..y...yly...y..
..yy.yyyyy.yl..
..yyyyyjyyyyl..
..YyyryjjyryY..
.RREEEEEEEEErr.
RREEEEEEEEwwErr
RRLkkkEEEkkkErr
RRLkjjkEkjjkErr
RRLkjwkEkjwkErr
.RLLkkEEEkkEEr.
.RRLEEEkEEEEr..
..RLEkEkEkEEr..
.YyRLEEEEEEryy.
YyylYzzjzzYyyll
YYyyzEEzEEzyyyY
.zzzzzEEEzzzZz.
.zz.zEEzEEz.ZZ.
..zzYyyjyyYzZ..
..zzzzzzzzzZZ..
...NN.....nn...
..NNn....nnm...
""", -1, -3), ("EE\nLE", -4, 12), ("""
..jjjjj.......
.JjjHHHjjj....
yyJj..jHHHjj..
yYyy.....jHHj.
.yY........HHj
.z..........Hj
.z...........j
.z............
.z............
.z............
.z............
.z............
.z............
EEE...........
.L............
.z............
.z............
.z............
.z............
.y............
""", 17, -4), ("H", -8, 3, False), ("H", 27, 8, False), ("j", 6, -9, False)]

# ------------------------------------------------------------------ OTTO
ot1 = [("NNn\nNnn\nNnn\nNNn", -1, 9), ("""
..o...oo...o..
..oo.ooi..oi..
o.ooooooooii.o
oooooooooooiio
.Oooooooooooi.
OOnyyynnyyynoo
.OnytaynytaynO
.OnyttynyttynO
.OOooooooooooO
..OssWesseWsO.
...ssWesseWs..
...SSsssssS...
...DDddffdD...
..DddNddNfdD..
..NNnnyynnmN..
...NN...nn....
""", -1, -4+1), ("ss\nSs", -1, 10), ("""
.h..w
hh.hw
.hhw.
..hw.
..g..
.ss..
.Sg..
.gg..
""", 12, 4)]
ot2 = [("""
...vv.
..vwv.
...v..
..gg..
.mmmm.
.mooi.
.moyi.
.mooi.
.mmmm.
""", -5, 2), ("""
.....yyl......
...yyyyllttt..
..YyyyyytaawT.
.YyyyyyytawwT.
.YyyyyyyyttTY.
YYyyyyyyyyylllY
..OoooooooooiO.
..OsWessseWso..
..OsWessseWso..
..SssssSSssso..
..OoooioooiiiO.
..SOOooSooooS..
...RRrrrrrqR...
..RrrRmmmrrqR..
..NNnnyyynnmN..
...NNnnnnnm....
...GG...gg.....
..GGg..ggh.....
""", 0, -1), ("ss\nSs", -1, 12), ("""
hh..ww
hh..ww
hhh.ww
.hhhw.
..ghw.
..gh..
..gh..
..ss..
..Ss..
..gg..
""", 13, 1)]
ot3 = [("""
.yy...
.YY...
.yyl..
.Yyyy.
.yy.yy
.Yy...
.yy...
.YYyy.
""", -5, 6), ("""
..PPppppppu...
..PPppppppu...
..PPpppplpu...
..PPylppyyyu..
..Pyyylpylyu..
..PylyyyyyPu..
..PPylppppuu..
..RRrrrrrrqR..
PPpppppppppuuuP
..OoooooooooiO.
..OsWessyyyyo..
..OsWesytawyo..
..SsssssyttyS..
..OOooiioyyiO..
.OooOOoRooOooi.
...SSsssssS.y..
..PPwwrrwwpyP..
.PPppyvvypppuP.
.PPpPyvvyPppuu.
.PP.nnyynnn.uu.
....yy...yl....
...Yyy..yyl....
""", 0, -7), ("""
.hh..ww
.hh..ww
.hhh.ww
..hhhw.
...ghw.
...yy..
..yyly.
..Yyyy.
...YY..
...gg..
""", 13, 2)]
ot4 = [("""
GG..gg...
GGg.gg...
.GG.Gg...
.GG.Gg...
.GGggg...
..GGgg...
""", -5, 1), ("""
....y..yly..y....
....yy.yyl.yl....
....yyyyryyyl....
....YyyyyyyyY....
....OooooooiO....
....OyyyoyyyO....
....OytWytWyO....
....OyyysyyyO....
....SooooooiS....
....OOooRooiO....
.GgggggggggggghG.
GgghhhhhhhhhhwwhG
Gggyyyyyyyyyyyyhh
GgyyEEEEEEEEEyylh
GgyEEEEkEEEEEEyyh
.YyEEEEkEEEEEEyy.
.YyEEEEkkkkEEEyy.
.YyEEEEEEEEEEEyy.
.GYyEEEEEEEEEyyG.
.GgYyyEEEEEyyygG.
..GggYyyyyyyggG..
...YYyg...gyyl...
..YYyyy...yyyll..
..YYYyy...yyyyl..
""", -2, -8), ("""
..gg
.Gyy
YYyy
YYyl
.YYy
""", -5, 6), ("""
.hhh..www
.hhh..www
.hhhh.www
..hhhhww.
...hhhw..
....gh...
....gh...
...yyyl..
..YYyyyl.
..YYyyyy.
...YYYy..
""", 14, -2), ("l", -4, -6, False), ("l", 20, -6, False)]

# ------------------------------------------------------------------ MIRA
mi1 = [("""
.....vvvv....
...Vvvvvwwv..
..Vvvvvvwwwv.
.VVvvvvvvvwwv
.Vvbbbbbbbbwv
.VbNNnnnnnbbv
.VbN8n88n8Nbv
.VbN8We8eW8bv
.VbN8We8eW8bv
.VVb788888bv.
..VVbbccbbv..
..VvvbccbvvV.
.VvvvvccvvwvV
.VVvvvccvvvvV
....NN..nn...
""", 0, -1), ("88\n78", -1, 10), ("""
...l...
.l.y.l.
..yly..
lyylyyl
..yly..
.l.y.l.
...y...
...y...
...y...
..888..
...y...
...y...
...y...
""", 11, 1)]
mi2 = [("""
Rr.
Rrr
Rrr
RRr
.Rr
""", -2, 1), ("""
.NNn.
NNnn.
NNnn.
NNNn.
.NN..
""", -2, 7), ("""
.....vvv.....
....vvyvww...
...vvvyvvww..
..Vvvyyyvvwv.
..Vvvvyvvvwv.
..Vvvvyvvvvv.
..YyyyyyyllY.
..NNnnnnnnnN.
.NN8n88n88nN.
.NN8We88eW8N.
.NN8We88eW8N.
..NN788888NN.
..RRrryyrrqR.
.Rrrrryyrrrqr
..Vvvyyyyvww.
..YyvvyyvvyY.
.VvvvvyyvvwwV
.YyyyyyyyylllY
....NN..nn....
""", 0, -5), ("88\n78", -2, 9), ("""
..yyy..
.y.t.y.
y.tat.y
ytawaty
y.tat.y
.y.t.y.
..yyy..
...y...
...y...
...y...
..888..
...7...
...y...
...y...
""", 12, -1)]
mi3 = [("""
.......y.......
...y...l...y...
....y.yyy.y....
.y..yyyyyyy..y.
..yyyY...Yyyy..
..yyY.....Yyy..
yyyY.......Yyyy
.yyY.......Yyy.
.yyY.......Yyy.
yyyY.......Yyyy
..yyY.....Yyy..
""", -1, -6), ("""
.NNnn.
NNnnn.
NNnnnn
NNNnnn
NNnnn.
.NNnnn
NNnnn.
.NN.n.
""", -4, 6), ("""
...y..y..y...
...yyyryyl...
..YyyyyyyylY.
..NNnnnnnnnN.
.NNnnnnnnnmnN
.NNnn8nn88nnN
.NN8We88eW8nN
.NN8We88eW8nN
.NNN788888NN.
..YYyyttyyyY.
.Yyyyytayyyll
.Vvvyrrrryvww
..VvvrRRrvwv.
..VvvrRRrvvv.
.Vvvvrrrrvvww
.YyyyyyyyylllY
....yy..yl....
""", 0, -1), ("88\n78", -2, 11), ("""
...yyy...
..yrrqy..
.yrrrqqy.
.yRrrrqy.
.yRRrrry.
..yRRry..
...yyy...
....w....
....w....
....w....
...888...
....7....
....w....
....w....
....w....
""", 12, -1)]
_w = """
........vvw.
.....vvvvww.
...vvvvvww..
.vvvvvvvv...
VvvvVvvvvvv.
.VVvvvvvvv..
...VVVvvv...
"""
_w2 = """
.vvvvvvww.
VvvvvvvvwW
.VVvvvvww.
..VVVvvv..
....VVv...
"""
mi4 = [(_w, 11, -5), (flip(_w), -12, -5), (_w, 13, 1), (flip(_w), -14, 1), (_w2, 12, 8), (flip(_w2), -11, 8), ("""
.yyylllyy.
yy......ly
.yyyyyyyy.
""", 1, -6), ("""
YYy..
YYyy.
YYyyy
YYYyy
.YYyy
YYyy.
.Y.Y.
""", -3, 8), ("""
....yyyyyl....
..Yyyyyylllly.
.Yyyyyyyyylllj
.Yyyyyyyyyylly
YYyyy8yy8yyyly
YYyy888888yyly
YYy8Wy88yW8yyy
YYy8Wy88yW8yyy
.YYy788888yyY.
.YYYyyttyyylY.
..YyyytayyylY.
.8Yvvyyyyvwy8.
..VvvyvvyvwwV.
.VvvvvvvvvvwwV
VvvVvvvvvwwVww
.VV.Vvvvww.VV.
....yyVvyl....
""".replace('j', '.'), 0, -1), ("88\n78", -2, 11), ("""
...yyyyl...
..y..t..y..
.y..tat..y.
y..taaat..y
yttaawaatty
y..taaat..y
.y..tat..y.
..y..t..y..
...yyyyl...
.....y.....
.....w.....
.....w.....
....888....
.....7.....
.....w.....
.....w.....
.....y.....
""", 12, -5), ("l", -8, -8, False), ("a", 20, 15, False), ("l", 12, -9, False)]

# ------------------------------------------------------------------ JINX
CARD = """
wwww
wrrw
wrrw
wvvw
"""
ji1 = [("""
.....dddff...
...DddddfffF.
..DddDddDfffd
.DDddDddDdffd
.DDDDDDDddddDD
..PpppppppuuP.
..PpspsspspuP.
..PpsWesseWsP.
..PpsWesseWs..
...PSssssssS..
...wwrrrrww...
..wwdDrrDddw..
..wwdDDDDfdw..
...BNyyyyNb...
....NN..nn....
""", 0, -1), ("""
wwv
wrw
wvw
""", -3, 9), ("""
.www.
.wrww
wwrrw
.wwrw
..sww
..Ss.
""", 11, 6)]
ji2 = [("""
....zzzZZwww.
...zzzzZZwrw.
...zzzzzZwrw.
...zzzzzZZww.
...RrrrrrrqR.
zzzzzzzzzzZZZZ
..PpppppppuuP.
..PpspsspspuP.
..PpsWesseWsP.
..PpsWesseWs..
...PSssssssS..
..PPwwrrwwpP..
.PPppwrrwppuP.
.PPyppRRppyuu.
.PPyppyyppyuu.
.PP.zzzzzz.uu.
....NN..nn....
...NNn.nnm....
""", 0, -4), ("""
www.
wrww
wvrw
.wsw
..Ss
""", -4, 8), ("""
.www..
.wrwww
wwwwrw
wrwwww
.wwss.
...Ss.
""", 12, 6)]
ji3 = [("""
...BBbbbbbbbc...
...BBbbwwwbrrqr.
...BBbwwrwrwrrwr
...BBbwrrwrrwrrr
...BBbwwrwrrrwrr
...BBbwwwbRwrrr.
...BBbbbbbbbbc..
...DDdddddddff..
BBbbbbbbbbbbbccccB
..PPpppppppppuuP..
..PPpspssppsspuP..
..PPsWesssyyyypP..
..PPsWessytawyP...
...PSsssssyyyyS...
..YyywwrrwwyyyyY..
.YyylPwrrwPyyyll..
.PPpppPvvPppppuuu.
.PPydddvvdddfyuuu.
.PPyddDyyDddfyuu..
.PPP.zzzzzzz.uuu..
.....NN...nn......
....NNn..nnm......
""", -1, -8), ("""
.yyy.
yylly
yyYly
yyyyy
.yyy.
""", -6, 5), ("""
.....www..
.www.wrww.
.wrwwwwwrw
wwwwrwwrww
wrwwwwwww.
.wwwwwww..
...wss....
....Ss....
""", 13, 4)]
ji4 = [("""
..pppp......
.ppuuupp....
ppu..Pppp...
pp....Pppp..
yy.....Ppp..
yl......Pp..
""", -6, -8), (flip("""
..dfff......
.ddfFFff....
dff..Dddf...
dd....Dddd..
yy.....Ddd..
yl......Dd..
"""), 8, -8), ("""
RRrr..........
RRrrr.......rr
RRRrr.......rq
RRRrrr.....rrq
YYyyyy.....yyl
""", -1, 11), ("""
......yly......
..y..yyyyy..y..
..yy.yrrry.yl..
..yyyyyryyyyl..
..yyyyryyyyyl..
..YyyyryyyyyY..
.PPppppppyyyyl.
PPppspspsyyylly
PPpsWessYyykkyy
PPpsWessYykylky
.PPsAssssyyyyyY
.PPSSssssYyyyy.
..wwvwwvwwvww..
.vwwVwwVwwVwwv.
.dDDPPpyyrrrrq.
.ddDPPpyyrrrqq.
.dd.yyyyyyyy.q.
....PPppRrrr...
....NN...nn....
...ppp...ddf...
""", -1, -4), ("""
www.
wrww
wwrw
.www
""", -7, 3), ("""
.www
wwrw
wrrw
www.
""", -6, 9), ("""
..rrrr..
.rwrrqq.
rrrrrwqr
rrwrrrrr
RrrrrwrR
.RrrrrR.
..RRRR..
...yy...
...Yy...
...yy...
..sss...
...Sy...
...yy...
...YY...
""", 13, 1), ("yl\nYy", 21, 11), ("l", 8, -8, False), ("l", 23, -1, False)]

EXTRA = [
 ("hook", "Bo", ["Deckhand", "Harpooner", "Sea Captain", "Kraken Lord"], [bo1, bo2, bo3, bo4]),
 ("necro", "Morrow", ["Gravedigger", "Bone Caller", "Lich", "Death King"], [mo1, mo2, mo3, mo4]),
 ("tink", "Otto", ["Scrapper", "Engineer", "Steam Baron", "Clockwork King"], [ot1, ot2, ot3, ot4]),
 ("heal", "Mira", ["Acolyte", "Priestess", "High Oracle", "Seraph"], [mi1, mi2, mi3, mi4]),
 ("luck", "Jinx", ["Hustler", "Card Sharp", "High Roller", "Fortune King"], [ji1, ji2, ji3, ji4]),
]
HEROES = [(i, n, t, [rowan3 if i == 'knight' and k == 2 else p for k, p in enumerate(f)]) for i, n, t, f in FIRST] + EXTRA
FLOAT = dict(FLOAT); FLOAT[("heal", 4)] = 2
