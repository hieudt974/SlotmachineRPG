"""Heroes who are not in the game yet: only their shadows, for the "Coming soon" cards at the end of the reserves (HeroCard.Soon). White, the game tints them; what they
hold is a bit darker. Same window as build_portraits.py: origin in the middle of the card, the lower edge at 98, the file goes up to -130.
python soon_art.py [SHEET.png]      writes Art/Portraits/soon_01 .. soon_10; with a name: only a picture of all ten"""
import sys
from kit import *
import build_portraits as B

BACK = "#a8a8a8"
def rod(d, w): return L(d, BACK, w)
def b(d): return F(d, BACK)
def w(*ds): return "".join(F(d, "#fff") for d in ds)
def two(d, x=4): return w(d) + g(w(d), 2 * x, 0, 1, 0, True)      # the same on the other side
EGG = E(4, 52, 73, 122)
def dome(ry=54, y=-24, rx=68): return E(4, y, rx, ry)

def king(): return rod("M92,130 L82,-30", 13) + b(E(80, -52, 25)) + b(R(74, -98, 12, 34, 3)) + b(R(63, -88, 34, 11, 3)) + w(EGG, P((-56, -26), (-68, -96), (-34, -64), (4, -112), (42, -64), (76, -96), (64, -26)), E(-68, -99, 10), E(4, -116, 11), E(76, -99, 10))
def viking(): return rod("M96,130 L86,-60", 13) + b("M80,-66 C104,-70 122,-84 132,-100 V6 C118,-8 104,-18 84,-20Z") + w(EGG, dome(56, -26), R(-68, -30, 144, 18, 8)) + two("M-46,-42 C-92,-36 -122,-74 -106,-124 C-94,-98 -72,-86 -36,-78Z")
def cowboy(): return L(E(84, 44, 32, 42), BACK, 11) + w(EGG, "M-112,-52 C-96,-6 104,-6 120,-52 C104,-58 86,-44 66,-42 C64,-104 44,-124 4,-104 C-36,-124 -56,-104 -58,-42 C-78,-44 -96,-58 -112,-52Z")
def samurai(): return g(b("M-8,130 V-100 C-6,-116 2,-128 12,-134 C14,-120 10,-110 8,-98 V130Z") + b(R(-24, 40, 48, 12, 5)), 78, 10, 1, 16) + w(EGG, dome(56, -28), "M-64,-34 L-104,20 L-58,14Z", "M72,-34 L112,20 L66,14Z", "M4,-58 C-44,-60 -76,-92 -72,-130 C-54,-98 -30,-86 4,-86 C38,-86 62,-98 80,-130 C84,-92 52,-60 4,-58Z")
def robot(): return rod("M70,70 Q104,60 96,20", 17) + b("M96,28 C66,20 62,-14 78,-34 L88,-26 C82,-10 86,0 96,2 C106,0 110,-10 104,-26 L114,-34 C130,-14 126,20 96,28Z") + w(R(-62, -58, 132, 104, 26), R(-44, 38, 96, 100, 18), R(-80, -26, 24, 42, 8), R(64, -26, 24, 42, 8), R(-1, -96, 10, 44, 4), E(4, -102, 15))
def druid():
    horn = L("M-28,-54 C-44,-76 -60,-84 -66,-124 M-50,-80 C-70,-78 -86,-86 -92,-104 M-62,-100 C-52,-108 -46,-116 -44,-126", "#fff", 12)
    return rod("M94,130 L90,-10", 13) + b("M90,0 C60,-20 66,-60 92,-82 C118,-60 122,-20 90,0Z") + w(EGG, dome(48, -18, 64), "M-60,-20 C-84,20 -84,70 -72,110 H80 C92,70 92,20 68,-20Z") + horn + g(horn, 8, 0, 1, 0, True)
def chef(): return rod("M92,130 L92,-10", 11) + b("M62,-40 H122 C122,-4 62,-4 62,-40Z") + b(E(92, -40, 30, 9)) + w(EGG, R(-58, -72, 124, 48, 8), E(-50, -84, 32), E(4, -96, 36), E(58, -84, 32))
def panda(): return g(rod("M0,130 V-70", 20) + b("M4,-34 C22,-62 44,-62 56,-52 C44,-34 22,-26 4,-34Z") + b("M-4,-4 C-18,-26 -32,-26 -42,-18 C-32,0 -18,4 -4,-4Z"), 88, 0, 1, 6) + w(EGG, E(4, -22, 82, 66), E(-58, -78, 28), E(66, -78, 28))
def cat(): return L("M62,120 C120,110 122,56 98,40 C80,26 88,-2 108,2", BACK, 20) + w(EGG, E(4, -4, 80, 62), P((-74, -10), (-76, -102), (-14, -58)), P((82, -10), (84, -102), (22, -58)), P((-68, 6), (-108, -2), (-68, 14)), P((-66, 22), (-106, 28), (-62, 32)), P((76, 6), (116, -2), (76, 14)), P((74, 22), (114, 28), (70, 32)))
def shroom(): return rod("M88,24 C88,8 102,8 104,-8", 8) + b(E(84, 62, 36)) + b(R(74, 16, 24, 18, 4)) + b(star(8, 15, 6, cx=105, cy=-14)) + w(E(0, 60, 66, 110), "M-108,-24 C-108,-90 -50,-126 0,-126 C50,-126 108,-90 108,-24 C108,-4 60,4 0,4 C-60,4 -108,-4 -108,-24Z")
ALL = (king, viking, robot, samurai, chef, cat, cowboy, druid, panda, shroom)

if __name__ == "__main__":
    ims = render([B.cell(f()) for f in ALL], workers=1)
    if len(sys.argv) > 1:
        o = Image.new("RGB", (5 * 300, 2 * 312), "#454a72")
        for i, m in enumerate(ims): t = Image.new("RGB", m.size, "#1c1e3c"); o.paste(Image.composite(t, Image.new("RGB", m.size, "#23264a"), m.convert("L").point(lambda v: 255 if v > 200 else 0)), (i % 5 * 300 + 4, i // 5 * 312 + 4), m)
        o.save(sys.argv[1])
    else:
        for i, m in enumerate(ims): save(pad4(m), ART / f"Portraits/soon_{i + 1:02d}.png")
