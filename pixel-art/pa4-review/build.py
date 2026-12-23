"""Original pixel studies for the PA4 review. Run this file from any directory."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'.agents/skills/pixel-art-studio/scripts'))
from pixelstudio import Sprite
s=Sprite(160,80)
ink,shade,plum,violet,iris,white,cream,sun,gold,bronze,brown,mah,oak,red,rose,peach,steel,sky,blue,sea,cyan,mint,ice,coal,teal,orange=['#'+c for c in '190f25 281734 44214f 6a32aa b863ed fffbef ffed9c ffd448 ffa323 b95021 76312c 422038 b65731 b21c49 ff4256 ff9a66 69729d b7d6f3 3660ca 163d83 2fbaf6 38ecc5 c8fff4 393257 116a81 ff6319'.split()]
def at(i):
 global x,y
 x=i%4*40;y=i//4*40
def r(a,b,c,d,k):s.rect(a+x,b+y,c+x,d+y,k)
def l(a,b,c,d,k):s.line(a+x,b+y,c+x,d+y,k)
def p(k,*v):s.polygon([(x+a,y+b) for a,b in zip(v[::2],v[1::2])],k)
def e(a,b,c,d,k):s.ellipse(a+x,b+y,c+x,d+y,k)
def glint(a,b,k=white):
 l(a-2,b,a+2,b,k);l(a,b-3,a,b+3,k)
def jewel(a,b,k=rose):
 e(a-3,b-3,a+3,b+3,ink);e(a-2,b-2,a+2,b+2,bronze);e(a-2,b-2,a+2,b+1,k);r(a-1,b-2,a,b-1,white)
# Joker / ivory mask, split cap
at(0)
p(ink,3,17,6,9,13,8,16,11,20,2,23,2,28,10,32,9,36,12,36,18,32,17,31,26,26,33,20,37,14,34,9,27,8,17)
p(violet,5,15,7,10,13,10,18,17,10,20,9,14)
p(iris,6,13,9,10,12,10,14,13,9,12)
p(red,23,16,30,11,34,12,35,16,31,15,30,20)
p(rose,26,16,30,11,33,12,30,13,28,16)
p(bronze,14,17,20,4,22,4,28,16)
p(gold,15,15,20,5,24,14)
p(cream,17,13,21,4,20,11)
for a,b in [(4,17),(35,18),(21,5)]:jewel(a,b,sun)
p(steel,10,21,29,19,29,27,24,33,20,35,13,30)
p(white,10,21,25,18,28,21,25,28,21,33,17,32,11,26)
p(ink,11,22,17,23,16,27,14,26);p(ink,21,24,27,20,25,25,22,27)
p(red,15,28,20,30,24,28,21,32,19,32)
l(10,19,19,16,sun);l(21,16,30,18,gold);jewel(20,17,cyan)
# Ward key
at(1)
p(ink,4,30,22,12,29,17,24,23,26,25,21,30,18,27,16,29,18,31,13,36,10,34,8,36,4,35)
p(bronze,6,31,22,15,26,18,22,23,24,25,21,28,18,25,14,29,16,31,13,34,10,31,8,34,6,34)
l(6,31,22,15,cream);l(6,32,22,16,sun);l(7,32,23,16,gold)
l(12,31,14,33,sun);l(20,24,22,26,sun)
e(16,3,36,22,ink);e(18,4,34,20,bronze);e(19,4,34,18,sun);e(21,7,31,16,ink);e(22,9,29,15,plum)
p(cyan,22,12,26,8,30,12,26,16);l(23,12,26,9,ice)
l(16,17,22,23,ink);l(16,16,23,23,gold);l(17,16,20,19,cream);glint(22,6)
# Campaign coffer
at(2)
e(2,29,38,36,shade)
r(4,14,35,33,ink);e(4,6,35,23,ink);r(9,6,30,10,ink)
r(6,14,33,31,mah);e(6,8,33,22,oak);r(10,8,29,13,oak)
r(7,12,32,14,peach);r(6,15,33,18,red);r(6,20,33,29,brown)
for b in [21,25,29]:r(6,b,33,b,oak)
for a in [7,27]:
 r(a,12,a+5,31,ink);r(a+1,10,a+4,30,bronze);r(a+1,11,a+3,28,gold);r(a+1,12,a+3,14,cream);r(a+1,22,a+1,27,sun)
r(4,17,35,21,ink);r(5,18,34,19,gold);r(6,18,29,18,cream)
p(ink,13,17,20,14,26,17,26,23,20,28,13,23)
p(sun,15,18,20,16,24,18,24,22,20,26,15,22);jewel(20,21);glint(9,12)
# Soul
at(3)
p(ink,5,23,12,15,11,8,16,12,24,2,23,12,31,8,29,17,34,21,33,30,26,36,14,36,7,31)
p(teal,7,24,14,15,14,13,17,16,22,7,22,16,29,12,27,20,32,21,31,29,25,34,15,34,8,30)
e(10,16,29,33,cyan)
p(mint,10,24,20,10,20,19,26,16,25,22,28,27,23,32,13,31)
p(ice,13,26,20,17,20,22,24,21,26,27,23,32,15,31)
r(16,25,17,27,sea);r(22,25,23,27,sea);glint(30,7,ice);glint(7,14,mint)
# Rowan
at(4)
for a,b in [(3,12),(1,19),(5,29)]:
 l(a,b,a+11,b,sky);l(a+5,b-1,a+12,b-1,cyan)
for i,k in enumerate([ink,steel,white,sky,sea,blue]):
 d=[0,2,3,4,6,7][i]
 p(k,6+d,9+d,21,3+d,35-d,9+d,33-d,25-d//2,21,37-d,9+d,26-d//2)
p(sea,21,11,28,15,26,23,21,29)
r(19,10,22,29,cream);r(13,16,28,19,sun);r(14,16,27,16,white)
jewel(21,18,cyan);glint(31,9);l(10,24,20,34,white)
# Pip
at(5)
p(red,3,3,20,10,15,3,30,13,29,8,36,20,34,31,27,36,16,35,7,25,13,26,4,13,11,16)
p(orange,6,6,25,15,21,9,32,18,35,25,32,31,26,35,16,32,10,27,17,29,6,12,17,17)
p(sun,10,10,25,18,22,13,32,21,33,27,28,32,23,33,16,30,20,30,12,19,22,24)
e(21,21,31,31,cream);e(24,24,30,30,white)
glint(31,6,cream);l(4,21,7,24,peach);l(11,32,14,35,gold)
# Twisted Bell
at(6)
e(16,3,26,14,ink);e(18,5,24,12,sun);e(20,7,22,11,mah)
e(15,27,24,36,ink);e(17,28,22,34,gold)
p(ink,4,27,10,22,12,13,17,9,25,9,30,14,31,24,35,29,35,32,4,32)
p(bronze,6,28,12,22,14,14,18,11,25,11,28,15,29,24,33,29,33,30,6,30)
p(gold,7,28,13,22,14,14,19,11,24,11,26,22,29,27)
p(cream,13,24,16,15,21,12,18,22)
r(7,27,32,28,sun);l(7,27,19,27,white)
p(red,11,17,20,19,30,16,29,20,20,23,11,21);l(12,18,19,20,rose);jewel(21,21,violet)
glint(13,13);l(5,15,3,19,sun);l(33,13,36,18,sun)
# Powder Keg
at(7)
l(17,13,23,5,ink);l(23,5,30,5,cream);l(18,13,23,6,gold)
glint(31,5,orange);glint(30,5,cream)
e(6,9,33,36,ink);r(9,10,30,34,ink)
e(8,11,31,34,brown);r(10,12,29,33,oak);r(10,14,15,31,peach)
for a in [11,16,22,27]:l(a,12,a,33,mah)
for b in [12,27]:
 r(7,b,32,b+5,ink);r(8,b+1,31,b+4,steel);r(10,b+1,26,b+2,sky);r(12,b+1,15,b+2,white)
p(ink,19,14,27,22,19,30,11,22);p(red,19,16,25,22,19,28,13,22)
l(17,20,21,24,cream);l(21,20,17,24,cream)
# Refine contact shadows and readable highlights at small scale.
at(0)
l(11,20,16,19,sky);l(23,19,28,20,sky);l(13,29,15,30,rose);l(24,28,26,27,rose)
at(1)
r(11,30,12,31,gold);l(9,31,12,28,sun);l(19,13,20,15,cream)
at(2)
l(11,9,26,9,sun);r(15,11,20,11,peach);r(6,31,12,31,bronze);r(27,31,33,31,bronze)
at(6)
e(15,30,24,37,ink);e(17,31,22,35,bronze);r(18,32,21,34,sun);r(18,32,19,32,white)
l(7,29,32,29,gold);l(8,28,17,28,cream)
at(7)
l(12,10,24,10,peach);l(18,10,22,6,gold);l(24,6,27,6,bronze)
if __name__ == '__main__':
    s.save_png(str(here/'studies.png'))
    s.save_png(str(here/'studies-6x.png'),scale=6,bg='#292339')

