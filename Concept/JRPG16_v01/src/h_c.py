"""Otto the Tinker, Morrow the Grave, Jinx the Gambler."""
from body import *


# ---------------------------------------------------------------- Otto
def _goggles(c, y=-55, col="sky", strap="bark"):
    c.st([(-12, y + 2), (5, y - 3), (21, y + 2)], 4, 4, strap)
    for x, r in ((0, 5.4), (12, 4.6)): c.el(x, y - 1, r, r, "gold", r=3); m = c.el(x, y - 1, r - 1.8, r - 1.8, col, ol=0); c.px_(x - 2, y - 3, 2, 2, "#ffffff")


def _stache(c, col="ginger", y=-35, w=1.0):
    c.lock([(8, y - 1), (0, y - 2), (-8 * w, y + 1), (-11 * w, y - 3)], 6, col, bias=.15); c.lock([(6, y - 1), (13, y - 2), (18 * w, y + 1), (20 * w, y - 3)], 6, col, bias=.1)


def scrapper(c):
    c.sp([(-17, -30), (-8, -33), (-6, -14), (-16, -13), (-19, -21)], "leather"); gear(c, -16, -32, 5, "gold"); c.st([(-12, -32), (-13, -42)], 2.4, 2.4, "iron")
    legs(c, 8, boot="leather", pants="navy", cuff="bark")
    far(c, (21, -22), sleeve="moss", glove="leather", cuff="leather")
    tunic(c, "moss", None, None); c.pg([(-4, -29), (7, -29), (8.6, -13), (-5.6, -13)], "leather"); c.pg([(-1, -21), (5, -21), (5, -16), (-1, -16)], "brown"); c.dst(None, [(-4, -28), (-6, -33)], 2, 2, tones("leather")[2]); c.dst(None, [(7, -28), (9, -33)], 2, 2, tones("leather")[2])
    scalp(c, "ginger"); ear(c); head(c); face(c, iris="leaf", mood="cute", brow="ginger", mouth="grin"); fringe(c, "ginger", style="spiky", top=22)
    for p in ([(4, -62), (0, -70), (-6, -76)], [(6, -62), (6, -72), (5, -79)], [(9, -62), (13, -70), (18, -74)]): c.lock(p, 7, "ginger")
    _goggles(c, -56); c.px_(13, -38, 2, 1, tones("skin")[1])
    with c.at(21, -22, 56): wrench(c, 15, .8)
    fist(c, 21, -22, "leather")
    near(c, (-12, -16), sleeve="moss", glove="leather", cuff="leather")


def engineer(c):
    c.sp([(-20, -36), (-8, -36), (-6, -13), (-19, -13)], "gold", r=8); c.st([(-17, -36), (-17, -48)], 4, 4, "iron"); c.dst(None, [(-19, -28), (-8, -28)], 1.4, 1.4, tones("gold")[1])
    for x, y, r in ((-18, -53, 4), (-22, -60, 5), (-18, -68, 3.4)): c.el(x, y, r, r, "white", line=tones("white")[1])
    legs(c, 8.6, boot="leather", pants="crimson", knee="iron", cuff="bark", w=7.2)
    far(c, (22, -22), sleeve="crimson", glove="leather", cuff="leather", w=7.4)
    tunic(c, "crimson", None, None, chest=10); c.pg([(-5, -30), (8, -30), (10, -11), (-7, -11)], "leather"); c.pg([(-7, -20.4), (10, -20.4), (10, -17), (-7, -17)], "bark")
    for x in (-5, 0, 6): c.pg([(x - 1.6, -19), (x + 1.6, -19), (x + 1.6, -13), (x - 1.6, -13)], "iron" if x else "gold")
    scalp(c, "ginger"); ear(c); head(c); face(c, iris="leaf", mood="calm", brow="ginger", mouth=None); fringe(c, "ginger", style="short", top=18); _stache(c)
    m = c.sp([(-13, -53, 1), (-11, -64), (-2, -71), (9, -71), (19, -64), (22, -53, 1), (5, -56)], "gold", r=10, grad=.3); c.dst(m, [(4, -71), (5, -56)], 3, 3, tones("orange")[2]); c.sp([(-16, -50, 1), (-6, -56), (6, -57), (18, -55), (28, -49, 1), (5, -52)], "leather", r=3)
    c.el(9, -62, 5.6, 5.6, "iron", r=3); c.el(9, -62, 3.6, 3.6, "cream", bias=.4)
    with c.at(22, -22, 54): wrench(c, 20, 1.05)
    fist(c, 22, -22, "leather", 4)
    near(c, (-12, -16), sleeve="crimson", glove="leather", cuff="leather", w=7.4, r=4)


def baron(c):
    cape(c, "plum", w=15, h=28, lining="gold")
    for x in (-20, -14): c.st([(x, -28), (x, -50)], 4.6, 4.6, "gold"); c.pg([(x - 3.4, -53), (x + 3.4, -53), (x + 3, -49), (x - 3, -49)], "iron")
    for x, y, r in ((-20, -58, 4), (-13, -61, 4.6), (-24, -65, 4)): c.el(x, y, r, r, "white", line=tones("white")[1])
    gear(c, -18, -24, 9, "steel", 9)
    legs(c, 8, boot="coal", pants="plum", cuff="gold", w=7)
    far(c, (22, -23), sleeve="violet", glove="gold", cuff="iron", w=8)
    c.sp([(-8, -20, 1), (10, -20, 1), (16, -6, 1), (7, -8, 1), (3, -14, 1), (-2, -8, 1), (-13, -5, 1)], "violet", grad=.3)
    tunic(c, "gold", None, None, skirt=False, chest=10); c.sp([(-9, -31), (-4, -34), (-2, -18, 1), (-9, -16, 1), (-11, -22)], "violet"); c.sp([(11, -31), (6, -34), (6, -18, 1), (11, -16, 1), (12, -22)], "violet", bias=-.1)
    for y in (-28, -23): c.px_(1, y, 2, 2, tones("leather")[1])
    c.st([(-2, -22), (2, -19), (6, -22)], 1.2, 1.2, "white", ol=0); c.lock([(1, -33), (-4, -30), (-5, -33)], 5, "red"); c.lock([(2, -33), (7, -30), (8, -33)], 5, "red")
    scalp(c, "ginger"); ear(c); head(c); face(c, iris="leaf", mood="stern", brow="ginger", mouth=None); fringe(c, "ginger", style="short", top=18); beard(c, "ginger", 7, .9, stache=False); _stache(c, w=1.15)
    c.el(12.6, -42, 5.4, 5.4, "gold", r=2); q = c.el(12.6, -42, 3.6, 3.6, "sky", ol=0); c.px_(11, -44, 2, 2, "#ffffff"); c.st([(16, -38), (18, -28)], 1, 1, "gold", ol=0)
    m = c.sp([(-10, -56, 1), (-13, -76), (-14, -80, 1), (4, -84), (22, -80, 1), (20, -76), (18, -56, 1), (4, -59)], "violet", grad=.26); c.dst(m, [(-11, -58), (4, -61.4), (19, -58)], 6, 6, tones("red")[2]); c.sp([(-21, -52, 1), (-10, -57), (4, -60), (18, -57), (31, -51, 1), (4, -53)], "violet", r=3)
    gear(c, 12, -65, 7.4, "gold"); gear(c, 2, -61, 5, "steel", 7)
    with c.at(22, -23, 54): wrench(c, 22, 1.15, "gold")
    fist(c, 22, -23, "gold", 4)
    near(c, (-13, -17), sleeve="violet", glove="white", cuff="gold", w=8, r=4)


def clockking(c):
    for x in (-22, -15): c.st([(x, -40), (x, -66)], 5.6, 5.6, "iron"); c.pg([(x - 4, -70), (x + 4, -70), (x + 3.4, -65), (x - 3.4, -65)], "gold")
    for x, y, r in ((-22, -75, 4.6), (-15, -78, 5.4), (-26, -83, 5)): c.el(x, y, r, r, "white", line=tones("white")[1])
    for s, x in ((1, 12), (-1, -9)): c.st([(x * .8, -18), (x, -8)], 9, 9, "iron"); c.sp([(x - 7, -9, 1), (x + 7, -9, 1), (x + 12, -3), (x + 11, 0, 1), (x - 8, 0, 1)], "gold", bias=-.08 * s)
    c.st([(17, -40), (27, -33)], 10, 9, "iron"); c.st([(27, -33), (31, -24)], 9, 10, "gold", bias=-.1)
    m = c.sp([(-19, -30), (-15, -45), (0, -51), (16, -46), (21, -31), (17, -15), (2, -10), (-14, -15)], "gold", r=17, grad=.26)
    for a in range(0, 360, 30): c.px_(1 + 20 * math.cos(math.radians(a)) - 1, -30 + 18 * math.sin(math.radians(a)) - 1, 2, 2, tones("gold")[1])
    c.el(3, -29, 12, 12, "iron", r=3); c.el(3, -29, 9.4, 9.4, "cream", r=20, bias=.3)
    for i in range(12): a = math.radians(i * 30); c.px_(3 + 7.4 * math.cos(a) - .5, -29 + 7.4 * math.sin(a) - .5, 1 if i % 3 else 2, 1 if i % 3 else 2, INK)
    c.dst(None, [(3, -29), (3, -35)], 1.4, 1.4, INK); c.dst(None, [(3, -29), (8, -31)], 1.4, 1.4, tones("red")[2]); c.px_(2, -30, 2, 2, tones("red")[3])
    c.sp([(-13, -44), (-8, -50), (5, -52), (18, -49), (20, -43), (5, -39)], "iron", r=5)
    y = -60
    scalp(c, "ginger", y=y); ear(c, y=y + 2); head(c, y=y); face(c, y=y, iris="leaf", mood="stern", brow="ginger", mouth=None); fringe(c, "ginger", y=y, style="short", top=18); beard(c, "ginger", 10, 1.05, y=y, stache=False); _stache(c, y=y + 8, w=1.25)
    c.el(12.6, y + 1, 5.4, 5.4, "gold", r=2); c.el(12.6, y + 1, 3.6, 3.6, "red", ol=0); c.px_(11, y - 1, 2, 2, "#ffffff")
    crown(c, 5, y - 13, 14, 13, "gold", None); gear(c, 6, y - 15, 5.6, "red")
    with c.at(32, -24, 58): wrench(c, 24, 1.5, "steel")
    c.el(32, -24, 6, 6, "iron")
    c.st([(-15, -39), (-25, -31)], 10, 9, "iron"); c.st([(-25, -31), (-24, -18)], 10, 11, "gold"); c.el(-23, -14, 6.4, 6, "iron"); c.el(-15, -41, 8, 7.4, "gold"); gear(c, -15, -41, 5, "red", 7)


clockking.halo = "gold"; clockking.sh = 25


# ---------------------------------------------------------------- Morrow
def gravedigger(c):
    legs(c, 7, boot="bark", pants="coal", cuff="moss")
    with c.at(22, -23, -10): pass
    far(c, (21, -23), sleeve="navy", glove="pale", cuff="navy", w=7)
    robe(c, "navy", "moss", hem=-5, w=11); c.pg([(-7, -20.4), (9, -20.4), (9, -17.4), (-7, -17.4)], "leather")
    for p in ([(-7, -46), (-14, -38), (-13, -24)], [(17, -46), (20, -38), (18, -28)]): c.lock(p, 8, "raven")
    scalp(c, "raven"); ear(c, skin="pale"); head(c, "pale"); face(c, iris="lime", mood="calm", brow="raven", mouth="calm", skin="pale", blush=False); c.px_(-3, -36, 6, 1, tones("pale")[2]); c.px_(10, -36, 4, 1, tones("pale")[2]); fringe(c, "raven", style="sweep", top=18)
    wizhat(c, "navy", "moss", 24, -9, w=25)
    with c.at(21, -23, -10):
        staff(c, 17, 20, "wood", 3); m = c.sp([(-6, -16, 1), (6, -16, 1), (7, -26), (0, -35, 1), (-7, -26)], "steel"); c.dst(m, [(0, -17), (0, -30)], 1.2, 1, tones("steel")[1])
    fist(c, 21, -23, "pale")
    c.lock([(-7, -32), (3, -28), (12, -32)], 7, "moss")
    near(c, (-13, -19), sleeve="navy", glove="pale", cuff="navy", w=7)
    c.st([(-17, -15), (-13, -18), (-9, -15)], 1.4, 1.4, "iron"); c.pg([(-18, -15), (-8, -15), (-7, -4), (-19, -4)], "iron"); c.on(None, [[(-16.6, -13), (-9.4, -13), (-9, -6), (-17, -6)]], tones("lime")[1]); flame(c, -13, -5.6, 7, "lime")


def bonecaller(c):
    cape(c, "coal", w=15, h=28, tatter=5)
    legs(c, 7, boot="bark", pants="coal")
    far(c, (22, -24), sleeve="coal", glove="pale", cuff="bone", w=7.4)
    robe(c, "navy", "moss", hem=-3, w=11)
    for y in (-28, -24, -20): c.st([(-5, y - 1), (1.4, y + 1), (8, y - 1)], 2, 2, "bone")
    c.sp([(-13, -33), (-16, -46), (-10, -60), (5, -65), (18, -60), (23, -46), (20, -33), (5, -28)], "coal", grad=.3)
    head(c, "pale"); face(c, iris="lime", mood="calm", mouth="smirk", skin="pale", blush=False); fringe(c, "raven", style="sweep", top=16)
    horn(c, [(-7, -62), (-23, -64), (-26, -80), (-15, -88)], 10); horn(c, [(18, -62), (32, -64), (35, -80), (25, -88)], 10)
    m = c.sp([(-9, -50), (-10, -64), (0, -72), (13, -71), (21, -62), (20, -51), (15, -47), (12, -41, 1), (6, -39), (0, -42, 1), (-3, -48)], "bone", r=10, bias=.05)
    for x, r in ((-2, 4), (14, 3.4)): c.on(m, [c.ell(x, -56, r, r + .6)], tones("bone")[0]); c.px_(x - 1, -57, 2, 2, tones("lime")[4])
    c.on(m, [[(4, -44), (6, -49), (8, -44)]], tones("bone")[0]); c.dst(m, [(6, -71), (5, -60)], 1.2, .8, tones("bone")[2])
    with c.at(22, -24, -3): staff(c, 26, 24, "bone", 3.4); skull(c, 0, -33, 8, tones("lime")[4])
    fist(c, 22, -24, "pale"); 
    c.sp([(-11, -32), (2, -29), (14, -32), (12, -26), (1, -23), (-9, -26)], "brown"); 
    for x in (-6, -1, 4, 9): c.pg([(x - 1.5, -27), (x + 1.5, -27), (x, -22)], "bone")
    near(c, (-12, -19), sleeve="coal", glove="pale", cuff="bone", w=7.4)


def lich(c):
    cape(c, "violet", w=20, h=31, tatter=6, lining=None)
    far(c, (23, -24), sleeve="violet", glove="bone", cuff="gold", w=8.4)
    m = c.sp([(-8, -31), (10, -31), (11, -18), (18, 0, 1), (12, -4, 1), (8, 3, 1), (3, -3, 1), (-3, 3, 1), (-7, -4, 1), (-15, 0, 1), (-9, -18)], "coal", grad=.3); c.pg([(-3, -31), (6, -31), (7, -7), (1.5, -1), (-4, -7)], "violet"); c.pg([(-7, -20.4), (10, -20.4), (10, -17), (-7, -17)], "gold"); gem(c, 1.6, -18.6, 2.8, "lime")
    c.sp([(-15, -29, 1), (-18, -46), (-11, -61), (5, -66), (19, -61), (25, -46), (22, -29, 1), (5, -26)], "violet", grad=.32); c.on(None, [catmull([(-12, -34), (-13, -48), (-6, -58), (5, -61), (16, -57), (20, -46), (18, -33), (5, -29)])], tones("violet")[0])
    skull(c, 5, -45, 14, None); 
    for x in (.6, 12): c.on(None, [c.ell(x, -43.6, 2.6)], tones("lime")[3]); c.px_(x - 1, -45, 2, 2, "#ffffff")
    crown(c, 5, -57, 15, 14, "iron", "lime", 3)
    c.sp([(-16, -33, 1), (-10, -28), (2, -26), (13, -28), (22, -34, 1), (17, -24), (2, -21), (-12, -24)], "violet"); c.el(2, -26, 2.8, 2.8, "gold")
    with c.at(23, -24, -3): staff(c, 26, 25, "iron", 3.4); c.lock([(0, -24), (-8, -28), (-7, -37)], 5, "bone", soft=False); c.lock([(0, -24), (8, -28), (7, -37)], 5, "bone", soft=False); flame(c, 0, -26, 18, "lime")
    fist(c, 23, -24, "bone", 3.8)
    near(c, (-14, -20), sleeve="violet", glove="bone", cuff="gold", w=8.4, r=3.8); flame(c, -17, -21, 11, "lime")


def deathking(c):
    cape(c, "crimson", w=24, h=32, tatter=6, lining="gold")
    far(c, (25, -24), sleeve="coal", glove="bone", cuff="gold", w=9); pauldron(c, 13, -31, 6.4, "coal", "gold", bias=-.1)
    m = c.sp([(-9, -31), (11, -31), (12, -18), (20, 0, 1), (13, -4, 1), (8, 3, 1), (3, -3, 1), (-3, 3, 1), (-8, -4, 1), (-17, 0, 1), (-10, -18)], "coal", grad=.3); c.pg([(-3, -31), (6, -31), (8, -7), (1.5, 0), (-5, -7)], "crimson")
    for y in (-29, -25, -21): c.st([(-7, y - 1), (1.4, y + 1.4), (10, y - 1)], 2.4, 2.4, "bone")
    c.pg([(-8, -19), (11, -19), (11, -15), (-8, -15)], "gold"); skull(c, 1.6, -17, 4.4, tones("lime")[4])
    horn(c, [(-7, -60), (-26, -60), (-32, -80), (-19, -94)], 12, "coal"); horn(c, [(18, -60), (36, -60), (42, -80), (29, -94)], 12, "coal")
    skull(c, 5, -46, 16, None)
    for x in (0, 13): c.on(None, [c.ell(x, -44.6, 3.2)], tones("lime")[3]); c.px_(x - 1, -46, 2, 2, "#ffffff"); c.lock([(x - 2, -46), (x - 5, -51), (x - 8, -53)], 3, "lime", soft=True)
    crown(c, 5, -60, 16, 14, "gold", "red", 3)
    with c.at(25, -24, -6): scythe(c, 44, 25, "lime", "coal", 1.2); skull(c, 0, -43, 5, tones("lime")[4])
    fist(c, 25, -24, "bone", 4.2)
    near(c, (-15, -19), sleeve="coal", glove="bone", cuff="gold", w=9, r=4.2); pauldron(c, -10, -31, 8.4, "coal", "gold"); skull(c, -10, -33, 5, tones("lime")[4]); skull(c, -20, -24, 6.4, tones("lime")[4]); c.lock([(-24, -22), (-32, -22), (-36, -30)], 7, "lime")


deathking.halo = "lime"


# ---------------------------------------------------------------- Jinx
def _jface(c, mood="smug", mouth="smirk", brow="violet"):
    ear(c); head(c); face(c, iris="gold", mood=mood, brow=brow, mouth=mouth)


def hustler(c):
    legs(c, 8, boot="leather", pants="brown", cuff="cream")
    far(c, (20, -24), sleeve="white", glove="skin", cuff="white")
    tunic(c, "leaf", "leather", None); c.pg([(-2, -33), (5, -33), (1.6, -25)], "white"); c.lock([(-6, -32), (2, -29), (9, -33)], 5, "red")
    c.lock([(-7, -46), (-15, -40), (-13, -28)], 8, "violet"); scalp(c, "violet"); _jface(c, "cute", "grin"); fringe(c, "violet", style="sweep", top=19)
    m = c.sp([(-14, -52, 1), (-15, -61), (-6, -69), (8, -70), (20, -64), (22, -54, 1), (5, -57)], "leaf", grad=.3)
    for x in (-6, 3, 12): c.dst(m, [(3, -70), (x * 1.4, -54)], 1, 1, tones("leaf")[1])
    c.el(3, -70, 2.4, 2, "leaf"); c.sp([(6, -57, 1), (18, -59), (30, -52, 1), (18, -51.6)], "moss", r=3)
    cards(c, 20, -25, 3, 80, 10, 8); fist(c, 20, -24)
    near(c, (-13, -17), sleeve="white", glove="skin", cuff="white"); c.pg([(-22, -22), (-15, -24), (-13, -17), (-20, -15)], "white", bias=.2); c.px_(-19, -21, 2, 2, INK); c.px_(-17, -18, 2, 2, INK)


def sharp(c):
    cape(c, "coal", w=13, h=25)
    legs(c, 8, boot="coal", pants="coal", cuff="red")
    far(c, (21, -24), sleeve="white", glove="white", cuff="white", w=6.4)
    tunic(c, "violet", "red", None, flare=9); c.pg([(-2, -33), (5, -33), (1.6, -24)], "white"); c.lock([(1.6, -32), (2, -27), (1.4, -22)], 4, "red")
    c.lock([(-7, -46), (-16, -38), (-15, -24)], 9, "violet"); scalp(c, "violet"); _jface(c, "stern"); fringe(c, "violet", style="sweep", top=18)
    m = c.sp([(-12, -54, 1), (-12, -66), (-4, -70), (4, -67), (12, -71), (20, -66), (21, -54, 1), (5, -57)], "coal", grad=.28); c.dst(m, [(-13, -57), (5, -60.4), (22, -57)], 5, 5, tones("red")[2]); c.sp([(-24, -53, 1), (-12, -56), (5, -59), (20, -57), (33, -55, 1), (20, -50), (5, -52), (-12, -49)], "coal", r=3); card(c, 14, -65, -16, "coal", .9)
    cards(c, 21, -25, 4, 95, 0, 9); fist(c, 21, -24, "white")
    near(c, (-14, -18), sleeve="white", glove="white", cuff="white", w=6.4); cards(c, -15, -18, 4, 200, 110, 9)


def roller(c):
    cape(c, "moss", w=17, h=29, lining="gold")
    legs(c, 8, boot="coal", pants="white", cuff="gold")
    far(c, (22, -24), sleeve="leaf", glove="white", cuff="gold", w=7.6)
    c.sp([(-8, -20, 1), (10, -20, 1), (15, -6, 1), (7, -9, 1), (3, -14, 1), (-2, -9, 1), (-13, -5, 1)], "leaf", grad=.3)
    tunic(c, "white", None, None, skirt=False, chest=10); c.sp([(-9, -31), (-4, -34), (-1, -18, 1), (-9, -16, 1), (-11, -22)], "leaf"); c.sp([(11, -31), (6, -34), (5, -18, 1), (11, -16, 1), (12, -22)], "leaf", bias=-.1); c.lock([(1.6, -32), (2, -27), (1.4, -22)], 6, "red"); gem(c, 1.6, -31, 1.8, "gold", None); c.st([(-4, -20), (1, -17), (7, -20)], 1.4, 1.4, "gold", ol=0)
    c.lock([(-7, -46), (-17, -38), (-17, -20)], 10, "violet"); c.lock([(17, -46), (21, -38), (19, -26)], 6, "violet"); scalp(c, "violet"); _jface(c, "stern", "grin"); fringe(c, "violet", style="part", top=18)
    m = c.sp([(-9, -56, 1), (-12, -78), (-13, -83, 1), (5, -87), (23, -83, 1), (21, -78), (19, -56, 1), (5, -59)], "coal", grad=.26); c.dst(m, [(-10, -58), (5, -61.4), (20, -58)], 6, 6, tones("leaf")[2]); c.sp([(-21, -52, 1), (-10, -57), (5, -60), (19, -57), (32, -51, 1), (5, -53)], "coal", r=3)
    for x, y, r, k in ((8, -68, 12, "red"), (-2, -65, -14, "white")):
        with c.at(x, y, r):
            c.pg([(-5, -5), (5, -5), (5, 5), (-5, 5)], k, bias=.15)
            for a, b in ((-3, -3), (1.6, 1.6), (-3, 1.6), (1.6, -3), (-.6, -.6)): c.px_(a, b, 1, 1, "#ffffff" if k == "red" else INK)
    cards(c, 22, -25, 5, 105, -15, 10, 1.05); fist(c, 22, -24, "white")
    near(c, (-13, -18), sleeve="leaf", glove="white", cuff="gold", w=7.6); c.st([(-13, -28), (-14, 0)], 2.4, 2.4, "coal"); c.el(-13, -29, 3.4, 3.4, "gold"); fist(c, -13, -20, "white"); c.st([(14, -33), (22, -35)], 1.8, 1.8, "white"); c.px_(23, -37, 2, 2, tones("magma")[3])


def fortune(c):
    cape(c, "crimson", w=22, h=31, lining="gold")
    legs(c, 8.6, boot="gold", pants="violet", cuff="gold")
    far(c, (23, -25), sleeve="leaf", glove="white", cuff="gold", w=8.4)
    m = c.sp([(-8, -31), (10, -31), (11, -18), (17, -5, 1), (11, -8, 1), (7, -2, 1), (2, -8, 1), (-3, -2, 1), (-7, -8, 1), (-14, -4, 1), (-9, -18)], "violet", grad=.28)
    for i, x in enumerate(range(-12, 17, 6)):
        for j, y in enumerate(range(-28, 0, 8)): c.on(m, [[(x, y - 5), (x + 3.2, y), (x, y + 5), (x - 3.2, y)]], tones("leaf")[2 + (i + j) % 2])
    c.pg([(-8, -20.4), (10, -20.4), (10, -16.6), (-8, -16.6)], "gold"); gem(c, 1.6, -18.4, 3, "red")
    for x, y in ((-15, -4), (17, -5), (-3, -1), (7, -1)): c.el(x, y, 2, 2, "gold")
    for i, k in enumerate(("red", "gold", "red", "gold", "red")): c.lock([(1.6, -32), (-9 + i * 5.4, -29), (-13 + i * 7.4, -24)], 7, k, soft=False)
    for p, k in (([(-8, -60), (-24, -70), (-32, -58), (-30, -50)], "violet"), ([(18, -60), (32, -70), (40, -58), (38, -50)], "leaf")): c.st(p, 13, 5, k); c.el(p[-1][0], p[-1][1] + 3, 4, 4, "gold"); c.px_(p[-1][0] - 1, p[-1][1] + 4, 3, 1, INK)
    scalp(c, "violet"); _jface(c, "stern", "grin", brow=None); fringe(c, "violet", style="part", top=18)
    m = c.sp([(6, -56, 1), (18, -50), (17, -39), (12, -33), (6, -31.6, 1)], "gold", r=7); face_x = 10; c.px_(face_x, -46, 5, 2, INK); c.px_(face_x, -44, 4, 4, "#fdf6ee"); c.px_(face_x + 1, -44, 2, 4, tones("red")[2]); c.dst(None, [(8, -36), (13, -38)], 1.4, 1, INK); star(c, -4, -36, 2.6, "pink")
    crown(c, 5, -58, 16, 15, "gold", None); c.dst(None, [(2, -64), (9, -64), (5, -55)], 2.4, 2.4, tones("red")[2]) 
    cards(c, 23, -26, 5, 110, -20, 11, 1.1); fist(c, 23, -25, "white", 4)
    near(c, (-15, -18), sleeve="violet", glove="white", cuff="gold", w=8.4, r=4); pauldron(c, -9, -30, 7, "leaf", "gold")
    with c.at(-22, -26, 16):
        c.pg([(-7, -7), (7, -7), (7, 7), (-7, 7)], "red", bias=.15)
        for a in (-4.6, 2.6):
            for b in (-4.6, -1, 2.6): c.px_(a, b, 2, 2, "#ffffff")
    for x, y in ((33, -62), (-36, -36), (40, -14)): c.el(x, y, 4, 4, "gold"); c.px_(x - 1, y - 2, 1, 4, tones("gold")[1])


fortune.halo = "gold"
F = {"hero_tink_f1": scrapper, "hero_tink_f2": engineer, "hero_tink_f3": baron, "hero_tink_f4": clockking, "hero_necro_f1": gravedigger, "hero_necro_f2": bonecaller, "hero_necro_f3": lich, "hero_necro_f4": deathking,
     "hero_luck_f1": hustler, "hero_luck_f2": sharp, "hero_luck_f3": roller, "hero_luck_f4": fortune}
