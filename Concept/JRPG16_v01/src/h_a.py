"""Rowan the Shield, Brunn the Axe, Nyx the Blade."""
from body import *


# ---------------------------------------------------------------- Rowan
def squire(c):
    legs(c, 8, boot="leather", pants="brown", cuff="bark")
    far(c, (20, -20), sleeve="blue", glove="skin", cuff="cream")
    with c.at(20, -20, 52): sword(c, 22, 5, "wood", "leather", "bark")
    fist(c, 20, -20)
    tunic(c, "blue", "leather", "cream"); c.lock([(-5, -32), (3, -28), (10, -33)], 6, "red")
    scalp(c, "blond"); ear(c); head(c); face(c, iris="blue", mood="cute", brow="blond", mouth="grin"); fringe(c, "blond", style="spiky")
    c.lock([(-7, -60), (-17, -66), (-25, -58)], 6, "red", soft=False)
    m = c.sp([(-11, -54, 1), (-10, -62), (-2, -69), (10, -69), (18, -62), (20, -54, 1), (5, -56)], "steel"); c.dst(m, [(5, -69), (5, -56)], 1.4, 1.4, tones("steel")[1])
    c.sp([(-19, -50, 1), (-8, -56), (5, -58), (18, -56), (28, -50, 1), (5, -53)], "steel", r=3)
    near(c, (-12, -17), sleeve="blue", glove="leather"); shield_round(c, -13, -17, 11.5, "wood", "iron", "iron")


def ironk(c):
    cape(c, "navy", w=13, h=26)
    legs(c, 8, boot="steel", pants="iron", knee="steel", cuff="iron")
    far(c, (21, -21), sleeve="iron", glove="steel", cuff="steel"); pauldron(c, 11, -28, 4.6, bias=-.1)
    with c.at(21, -21, 56): sword(c, 30, 6, "steel", "gold", "navy")
    fist(c, 21, -21, "steel")
    plate(c, "steel", "gold"); c.pg([(-2, -16), (5, -16), (5, -8), (1.5, -5.6), (-2, -8)], "blue")
    c.sp([(-14, -34), (-15, -48), (-8, -62), (4, -67), (16, -61), (23, -48), (21, -34), (4, -28)], "iron")
    head(c); face(c, iris="blue", mood="stern", brow="brown")
    for p in ([(9, -58), (15, -53), (15, -46)], [(3, -59), (5, -53), (3, -46)], [(-2, -58), (-6, -52), (-6, -44)]): c.lock(p, 7, "brown")
    c.lock([(5, -66), (-9, -78), (-24, -62)], 12, "blue", soft=False); c.lock([(6, -65), (-6, -72), (-18, -58)], 7, "sky")
    m = c.sp([(-15, -30, 1), (-16, -46), (-9, -62), (4, -68.4), (17, -62), (24, -47), (22, -31, 1), (17.4, -34, 1), (18.4, -47), (13, -53), (4, -54.6), (-4, -53), (-9.6, -47), (-9.4, -34, 1)], "steel", r=9, grad=.3)
    c.dst(m, [(5, -69), (6, -54)], 3.4, 3.4, tones("gold")[2]); c.dst(m, [(4.4, -69), (5.2, -54)], 1.4, 1.4, tones("gold")[4]); c.dst(m, [(-14, -44), (-10, -44)], 1, 1, tones("steel")[1])
    for x, y in ((-12, -38), (20, -38)): c.px_(x, y, 2, 2, tones("gold")[4])
    near(c, (-12, -18), sleeve="iron", glove="steel"); pauldron(c, -7, -28, 6)
    m = shield_kite(c, -13, -17, 1.05, "blue", "steel", 4); c.dst(m, [(-14, -30), (-13, -4)], 4, 4, tones("white")[4]); c.dst(m, [(-24, -20), (-2, -19)], 4, 4, tones("white")[4])


def guardian(c):
    cape(c, "red", w=19, h=29, lining="gold")
    legs(c, 8.6, boot="blue", pants="iron", knee="gold", cuff="gold", greave="steel")
    far(c, (22, -21), sleeve="iron", glove="gold", cuff="steel"); pauldron(c, 11, -29, 5.4, "blue", bias=-.1)
    with c.at(22, -21, 58): sword(c, 34, 7, "steel", "gold", "red", jewel="red")
    fist(c, 22, -21, "gold")
    plate(c, "blue", "gold", belt="gold"); c.pg([(-2, -16), (5, -16), (5, -7), (1.5, -4), (-2, -7)], "white"); gem(c, 1.4, -25, 2, "red", "gold")
    c.sp([(-15, -33), (-16, -48), (-9, -63), (4, -68), (17, -62), (24, -48), (22, -33), (4, -27)], "iron")
    head(c); face(c, iris="blue", mood="stern", brow="brown")
    for p in ([(9, -58), (15, -53), (15, -46)], [(3, -59), (5, -53), (3, -46)], [(-2, -58), (-6, -52), (-6, -44)]): c.lock(p, 7, "brown")
    for i, (a, b, d) in enumerate(((-4, -84, 0), (-14, -80, 4), (-22, -70, 9), (-24, -58, 14))): c.lock([(7 - i * 2, -65), (a + 4, b + 4), (a - 8, b + 10 + d * .4)], 11, "red", soft=True)
    m = c.sp([(-16, -29, 1), (-17, -46), (-10, -63), (4, -70), (18, -63), (25, -47), (23, -30, 1), (18, -33, 1), (18.6, -47), (13, -53), (4, -54.6), (-4, -53), (-9.6, -47), (-9.4, -32, 1)], "steel", r=9, grad=.3)
    c.dst(m, [(-15, -49), (-8, -56), (4, -59), (16, -56), (24, -49)], 4, 4, tones("gold")[2]); c.dst(m, [(-15, -50), (-8, -57), (4, -60), (16, -57), (24, -50)], 1.8, 1.8, tones("gold")[4])
    c.dst(m, [(5, -71), (6, -60)], 3.4, 3.4, tones("gold")[3]); gem(c, 6, -58, 2.6, "blue", "gold")
    near(c, (-12, -19), sleeve="iron", glove="gold"); pauldron(c, -7, -29, 7, "blue")
    shield_kite(c, -14, -18, 1.25, "blue", "gold", 4); crown(c, -14, -18, 5, 6, "gold", None); c.el(-13.6, -11, 2, 2, "gold")


def paladin(c):
    wing(c, -6, -32, 48, 128, 215, 6, "white", 1, 11); wing(c, 10, -32, 34, 40, -10, 4, "white", 1, 9)
    cape(c, "white", w=16, h=28, lining="gold")
    legs(c, 8.6, boot="gold", pants="white", knee="sky", cuff="gold")
    far(c, (22, -22), sleeve="white", glove="gold", cuff="gold"); pauldron(c, 11, -29, 5.4, "gold", "white", bias=-.1)
    with c.at(22, -22, 60):
        sword(c, 38, 7.6, "gold", "white", "blue", jewel="sky", wide=1)
    fist(c, 22, -22, "gold")
    plate(c, "gold", "white", belt="blue"); c.pg([(-2, -16), (5, -16), (5, -6), (1.5, -3), (-2, -6)], "sky"); gem(c, 1.4, -25, 2.4, "sky", "white")
    scalp(c, "blond", top=24); head(c); face(c, iris="sky", mood="stern", brow="blond"); fringe(c, "blond", style="spiky", top=23)
    c.st([(-12, -55), (5, -60), (21, -54)], 3.4, 3.4, "gold"); gem(c, 8, -59, 3.2, "sky", "gold")
    for s, x in ((-1, -11), (1, 20)):
        for i, (dx, dy) in enumerate(((9, -16), (12, -10), (11, -4))): c.lock([(x, -54 + i * 2), (x + s * dx * .7, -56 + dy * .6 + i * 2), (x + s * dx, -56 + dy + i)], 5, "white")
    near(c, (-12, -19), sleeve="white", glove="gold"); pauldron(c, -7, -29, 7, "gold", "white")
    m = shield_kite(c, -14, -19, 1.35, "sky", "gold", 4)
    for a in range(0, 360, 45): c.dst(m, [(-14, -19), (-14 + 16 * math.cos(math.radians(a)), -19 + 16 * math.sin(math.radians(a)))], 2, 1, "#ffffff")
    star(c, -14, -19, 7.5, "gold", 8); c.el(-14, -19, 2.4, 2.4, "white")


paladin.halo = "gold"


# ---------------------------------------------------------------- Brunn
def _stocky(c, col, boot, pants, **k):
    for s, x in ((1, 9), (-1, -8)): leg(c, x, s, boot=boot, pants=pants, h=12, w=8, **k)


def _belly(c, col, belt="leather"):
    m = c.sp([(-11, -27), (-5, -33), (7, -33), (13, -27), (13, -17), (10, -10, 1), (-8, -10, 1), (-11, -17)], col, r=10)
    c.pg([(-11, -16), (13, -16), (12, -12), (-10, -12)], belt); c.pg([(-2, -16.6), (4, -16.6), (4, -11.4), (-2, -11.4)], "gold"); return m


def _dface(c, brow, iris="teal", patch=False, mood="stern"):
    head(c, "tan", w=1.05); face(c, iris=iris, mood=mood, brow=brow, mouth=None, skin="tan")
    if patch: c.sp([(-5, -47, 1), (5, -47, 1), (4, -38), (0, -36), (-4, -38)], "coal"); c.st([(-9, -44), (-14, -52)], 1.4, 1.4, "coal", ol=0)
    c.el(7, -37, 3, 2.6, "tan", bias=.1)


def woodcutter(c):
    _stocky(c, None, "leather", "navy", cuff="bark")
    far(c, (22, -20), sleeve="crimson", glove="tan", cuff="cream", w=7)
    m = _belly(c, "crimson")
    for x in (-6, 1, 8): c.dst(m, [(x, -33), (x, -16)], 1.4, 1.4, tones("crimson")[1])
    for y in (-28, -22): c.dst(m, [(-12, y), (13, y)], 1.4, 1.4, tones("crimson")[1])
    c.dst(m, [(-6, -33), (-6, -16)], 2.2, 2.2, tones("leather")[2]); c.dst(m, [(8, -33), (8, -16)], 2.2, 2.2, tones("leather")[2])
    scalp(c, "ginger", top=18); ear(c, -8, -41, "tan"); _dface(c, "ginger", mood="calm"); beard(c, "ginger", 11)
    c.sp([(-14, -50, 1), (-12, -61), (-3, -69), (8, -69), (19, -61), (23, -50, 1), (5, -54)], "teal", grad=.3); c.el(1, -72, 5, 4.6, "cream")
    c.sp([(-16, -52), (-14, -57), (5, -61), (22, -56), (25, -51), (22, -47.6), (5, -52), (-14, -47.6)], "cream", r=4)
    for x in range(-12, 24, 5): c.tone(None, c.stroke_poly([(x, -56 + abs(x - 5) * .22), (x - .6, -50 + abs(x - 5) * .16)], 1, 1), "cream", 2)
    with c.at(22, -20, 62): axe(c, 23, .85, "steel", "wood")
    fist(c, 22, -20, "tan", 4)
    near(c, (-12, -16), (-14, -22), (-9, -28), sleeve="crimson", glove="tan", cuff="cream", w=7, r=4)


def raider(c):
    cape(c, "brown", x=-6, w=13, h=22, tatter=4)
    _stocky(c, None, "leather", "bark", cuff="cream")
    far(c, (23, -20), sleeve="tan", glove="leather", cuff="leather", w=7.4)
    m = _belly(c, "leather"); c.dst(m, [(-9, -32), (9, -16)], 2.4, 2.4, tones("bark")[1])
    for x, y in ((-3, -20), (6, -27)): c.px_(x, y, 2, 2, tones("steel")[4])
    c.sp([(-13, -27), (-9, -33), (-2, -32), (-4, -26, 1), (-7, -28, 1), (-9, -23, 1), (-11, -26, 1), (-15, -21, 1)], "bark")
    scalp(c, "ginger", top=18); ear(c, -8, -41, "tan"); _dface(c, "ginger"); beard(c, "ginger", 13, braids=1)
    horn(c, [(-11, -56), (-22, -60), (-23, -74)], 9); horn(c, [(20, -56), (31, -60), (32, -74)], 9)
    m = c.sp([(-14, -50, 1), (-12, -62), (-3, -69), (9, -69), (20, -62), (23, -50, 1), (5, -54)], "steel", r=11, grad=.3); c.dst(m, [(6, -70), (7, -52)], 4.4, 4.4, tones("gold")[2]); c.dst(m, [(5, -70), (6, -52)], 1.8, 1.8, tones("gold")[4])
    c.st([(-14, -51), (5, -55), (23, -51)], 4.6, 4.6, "gold"); c.pg([(4, -55), (10, -55), (9, -44), (7, -42), (5, -44)], "gold")
    with c.at(23, -20, 60): axe(c, 27, 1.0, "steel", "wood", double=True)
    fist(c, 23, -20, "leather", 4.2)
    near(c, (-13, -16), (-15, -22), (-10, -28), sleeve="tan", glove="leather", cuff="leather", w=7.4, r=4.2); pauldron(c, -10, -28, 6, "steel", "gold")


def bear(c):
    cape(c, "brown", x=-6, w=18, h=28, tatter=5)
    with c.at(-16, -20, 128): axe(c, 24, .9, "iron", "wood", double=False)
    _stocky(c, None, "bark", "leather", cuff="brown", knee="bone")
    far(c, (23, -20), sleeve="tan", glove="leather", cuff="red", w=8)
    m = _belly(c, "tan", "bark"); c.dst(m, [(-4, -23), (5, -23)], 1, 1, tones("tan")[1]); c.dst(m, [(-8, -30), (0, -26)], 2, 2, tones("red")[3]); c.dst(m, [(-9, -26), (-1, -22)], 2, 2, tones("red")[3])
    for x in (-5, 0, 5, 10): c.pg([(x - 1.6, -31), (x + 1.6, -31), (x, -25)], "bone")
    c.sp([(-17, -32), (-18, -48), (-9, -66), (12, -67), (23, -50), (21, -33), (4, -27)], "brown")
    _dface(c, "ginger"); c.dst(None, [(-7, -36), (-1, -35)], 1.6, 1.6, tones("red")[3]); c.dst(None, [(12, -35), (15, -36)], 1.6, 1.6, tones("red")[3]); beard(c, "ginger", 15, braids=1)
    for x in (-9, 17): c.el(x, -69, 6.4, 6.4, "brown"); c.el(x + .4, -68, 3, 3, "rose", ol=0)
    m = c.sp([(-19, -36, 1), (-19, -52), (-12, -67), (2, -74), (16, -69), (26, -58), (31, -53), (30, -48, 1), (18, -51), (5, -55), (-7, -53), (-12, -46), (-13, -34, 1)], "brown", grad=.32)
    c.el(29, -56, 3.4, 2.8, "coal"); c.px_(9, -65, 3, 3, INK); c.px_(9, -65, 1, 1, "#ffffff"); c.px_(20, -65, 3, 3, INK); c.px_(20, -65, 1, 1, "#ffffff")
    for x, y in ((0, -54), (7, -55), (14, -53), (21, -51), (27, -49)): c.pg([(x - 2, y), (x + 2, y), (x, y + 5.6)], "bone", bias=.3)
    with c.at(23, -20, 58): axe(c, 30, 1.12, "steel", "wood", double=True, collar="red")
    fist(c, 23, -20, "leather", 4.4)
    near(c, (-14, -17), (-17, -22), (-11, -28), sleeve="tan", glove="leather", cuff="red", w=8, r=4.4); c.el(-11, -29, 7, 5.4, "brown")


def jarl(c):
    cape(c, "navy", x=-6, w=20, h=29, tatter=5, lining="gold")
    _stocky(c, None, "iron", "coal", cuff="gold", knee="gold")
    far(c, (24, -21), sleeve="iron", glove="gold", cuff="iron", w=8.4)
    m = _belly(c, "iron", "bark"); c.dst(m, [(-8, -28), (1, -23), (11, -28)], 2, 2, tones("gold")[3]); gem(c, 1.4, -23, 2.8, "sky")
    scalp(c, "orange", top=18); _dface(c, "orange", iris="sky", patch=True); beard(c, "magma", 17); 
    for x, y in ((-9, -34), (17, -32)): c.lock([(x, y), (x * 1.3, y - 1), (x * 1.6, y - 8)], 6, "magma")
    for s, x in ((-1, -8), (1, 18)):
        c.lock([(x, -60), (x + s * 12, -68), (x + s * 11, -90)], 7, "bone", soft=False, tip=1.4); c.lock([(x + s * 9, -68), (x + s * 20, -72), (x + s * 21, -82)], 5, "bone", soft=False); c.lock([(x + s * 11, -78), (x + s * 5, -82), (x + s * 4, -88)], 4, "bone", soft=False)
    m = c.sp([(-15, -50, 1), (-13, -63), (-3, -71), (9, -71), (20, -63), (24, -50, 1), (5, -54)], "navy", r=11, grad=.3); c.st([(-15, -51), (5, -55.4), (24, -51)], 5, 5, "gold"); gem(c, 7, -58, 4, "sky")
    with c.at(24, -21, 58):
        axe(c, 34, 1.3, "iron", "coal", double=True, edge="sky", collar="sky")
    for P in ([(44, -40), (49, -45), (47, -50), (53, -57)], [(30, -62), (26, -68), (31, -72), (28, -79)], [(52, -28), (57, -30), (56, -24), (62, -23)]):
        c.on(None, c.stroke_poly(P, 3, 2, smooth=False), tones("sky")[3]); c.on(None, c.stroke_poly(P, 1.2, 1, smooth=False), "#ffffff")
    fist(c, 24, -21, "gold", 4.4)
    near(c, (-15, -17), (-18, -23), (-11, -28), sleeve="iron", glove="gold", cuff="iron", w=8.4, r=4.4); pauldron(c, -12, -29, 8, "iron"); c.pg([(-15, -34), (-12, -42), (-9, -34)], "bone")


jarl.halo = "sky"


# ---------------------------------------------------------------- Nyx
def cutpurse(c):
    legs(c, 8, boot="bark", pants="coal", cuff="violet")
    far(c, (20, -22), sleeve="violet", glove="skin", cuff="bark")
    with c.at(20, -22, 34): dagger(c, 17)
    fist(c, 20, -22)
    tunic(c, "plum", "leather", None); c.el(-7, -14, 4, 4.4, "leather"); c.px_(-8, -17, 3, 1, tones("gold")[4])
    hood(c, "violet", (-21, -66), front=False); head(c); face(c, iris="violet", mood="cute", brow="raven", mouth="smirk"); fringe(c, "raven", style="sweep", top=17)
    hood(c, "violet", (-22, -67)); scarf(c, "pink", tails=((-15, -26),))
    near(c, (-13, -16), sleeve="violet", glove="skin", cuff="bark")


def duelist(c):
    cape(c, "plum", w=14, h=25, tatter=4)
    legs(c, 9, boot="coal", pants="plum", knee="violet", cuff="violet")
    far(c, (21, -23), sleeve="plum", glove="coal", cuff="coal")
    with c.at(21, -23, 36): dagger(c, 21, 5, edge="pink")
    fist(c, 21, -23, "coal")
    tunic(c, "coal", "leather", "pink", flare=9); c.dst(None, [(-6, -31), (8, -20)], 1.8, 1.8, tones("leather")[3])
    hood(c, "violet", (-23, -68), front=False); head(c); face(c, iris="pink", mood="stern", brow="raven", mouth=None, blush=False); fringe(c, "raven", style="sweep", top=17)
    c.sp([(-8, -39), (2, -37), (17, -39.6), (16, -32), (5, -27), (-6, -31)], "pink", r=8)
    hood(c, "violet", (-24, -69)); scarf(c, "pink", tails=((-24, -36), (-27, -27)))
    near(c, (-14, -17), sleeve="plum", glove="coal", cuff="coal"); 
    with c.at(-14, -17, 208): dagger(c, 19, 5, edge="pink")
    fist(c, -14, -17, "coal"); pauldron(c, -7, -28, 5.4, "violet", "gold")


def stalker(c):
    for i, (a, b) in enumerate(((-38, -46), (-42, -36), (-36, -26))): c.lock([(-4, -30), (-22, b - 4 + i), (a, b)], 8, "pink", tip=2)
    legs(c, 10, boot="coal", pants="coal", knee="violet", cuff="pink")
    far(c, (21, -23), sleeve="coal", glove="violet", cuff="coal")
    tunic(c, "coal", "pink", "violet", flare=9)
    for s, x in ((-1, -8), (1, 17)):
        c.sp([(x - 7, -58, 1), (x + s * 3, -80, 1), (x + 8, -58, 1)], "coal"); c.on(None, [[(x - 2.6, -60), (x + s * 2, -73), (x + 3.4, -60)]], tones("pink")[2])
    c.sp([(-13, -34), (-15, -48), (-8, -62), (5, -66), (18, -61), (24, -48), (22, -35), (5, -28)], "coal", grad=.3)
    m = c.sp([(-9, -50), (-2, -56), (10, -56), (19, -50), (19, -40), (12, -33), (6, -30.6, 1), (-1, -33), (-8, -40)], "white", r=8, bias=.12)
    for a, b, w in ((-6, -44, 7), (9, -44, 6)): c.on(m, [catmull([(a, b + 1), (a + w * .5, b - 3), (a + w, b - 1, 1), (a + w * .5, b + 3)])], INK); c.px_(a + 2, b - 1, 2, 2, "#ff5a9c")
    c.dst(m, [(5, -57), (6, -48)], 2.4, 1, tones("red")[2]); c.dst(m, [(-7, -37), (-1, -36)], 1.2, 1, tones("red")[2]); c.dst(m, [(18, -37), (12, -36)], 1.2, 1, tones("red")[2]); c.dst(m, [(3, -36), (6, -34.6), (9, -36)], 1.2, 1, INK)
    scarf(c, "pink", y=-29, tails=()); c.el(-14, -47, 2.6, 2.6, "gold"); c.lock([(-14, -45), (-17, -39), (-16, -32)], 4, "red")
    with c.at(21, -23, 50): sword(c, 40, 4.6, "steel", "gold", "violet"); 
    fist(c, 21, -23, "violet")
    near(c, (-12, -17), sleeve="coal", glove="violet", cuff="coal"); pauldron(c, -7, -28, 6, "violet", "gold")
    for x, y, r in ((-20, -10, 20), (-28, -16, 60)): 
        with c.at(x, y, r): c.pg([(-6, 0), (-1.4, -1.6), (0, -6), (1.4, -1.6), (6, 0), (1.4, 1.6), (0, 6), (-1.4, 1.6)], "steel")


def reaper(c):
    cape(c, "plum", w=22, h=30, tatter=7)
    for x, y in ((-22, -4), (26, -6), (-30, -22)): c.lock([(x * .5, -12), (x, y - 6), (x * 1.2, y - 16)], 7, "violet")
    m = c.sp([(-8, -30), (9, -30), (13, -14), (19, 0, 1), (12, -4, 1), (8, 3, 1), (3, -3, 1), (-3, 3, 1), (-7, -4, 1), (-15, 1, 1), (-11, -14)], "coal", grad=.32); c.tone(m, c.stroke_poly([(1, -26), (2, -4)], 5, 8), "plum", 2)
    c.pg([(-7, -20), (10, -20), (10, -16.6), (-7, -16.6)], "gold"); gem(c, 1.6, -18.4, 2.6, "arc")
    far(c, (24, -24), sleeve="plum", glove="arc", cuff="gold", w=7)
    hood(c, "violet", (-24, -72), front=False); m = c.sp([(-9, -36), (-9, -52), (4, -59), (18, -53), (19, -37), (6, -29)], "coal", grad=0, lim=0)
    for x, w in ((-4, 7), (9, 6)): c.on(m, [catmull([(x, -44), (x + w * .5, -47), (x + w, -45, 1), (x + w * .5, -41)])], tones("arc")[3]); c.px_(x + w * .5 - 1, -46, 2, 3, "#ffffff")
    hood(c, "violet", (-26, -73)); c.on(None, c.stroke_poly([(-9, -36), (-9, -51), (2, -59), (13, -57), (19, -46), (18.6, -38)], 1.8, 1.8), tones("gold")[3])
    crown(c, 6, -64, 12, 12, "arc", "pink", 3, -6)
    with c.at(24, -24, -8): scythe(c, 38, 24, "arc", "coal", 1.15)
    fist(c, 24, -24, "arc", 4)
    near(c, (-14, -17), sleeve="plum", glove="arc", cuff="gold", w=7, r=4); pauldron(c, -8, -29, 7, "violet"); orb(c, -17, -19, 4.4, "arc")


reaper.halo = "arc"; reaper.sh = 15
F = {"hero_knight_f1": squire, "hero_knight_f2": ironk, "hero_knight_f3": guardian, "hero_knight_f4": paladin, "hero_axe_f1": woodcutter, "hero_axe_f2": raider, "hero_axe_f3": bear, "hero_axe_f4": jarl,
     "hero_blade_f1": cutpurse, "hero_blade_f2": duelist, "hero_blade_f3": stalker, "hero_blade_f4": reaper}
