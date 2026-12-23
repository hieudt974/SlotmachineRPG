"""Pip the Mage, Bo the Harpoon, Mira the Light."""
from body import *


# ---------------------------------------------------------------- Pip
def apprentice(c):
    legs(c, 7, boot="leather", pants="navy")
    far(c, (22, -23), sleeve="blue", glove="skin", cuff="blue", w=7)
    robe(c, "blue", "cream", hem=-5, w=10); c.pg([(-7, -20.4), (9, -20.4), (9, -17.4), (-7, -17.4)], "leather"); c.el(1, -19, 2, 2, "gold")
    scalp(c, "brown"); ear(c); head(c); face(c, iris="sky", mood="cute", brow="brown", mouth="open"); fringe(c, "brown", style="spiky", top=18)
    wizhat(c, "blue", "cream", 25, -14); c.pg([(12, -68), (18, -67), (17, -61), (11, -62)], "red"); c.dst(None, [(11, -65), (14, -69)], 1, 1, tones("cream")[4])
    with c.at(22, -23, -14): staff(c, 13, 17, "wood", 3); c.lock([(0, -12), (6, -17), (1, -21)], 4, "wood", soft=False); orb(c, 0, -19, 4, "sky")
    fist(c, 22, -23)
    c.lock([(-6, -32), (2, -28), (10, -33)], 6, "cream")
    near(c, (-13, -17), sleeve="blue", glove="skin", cuff="blue", w=7); c.pg([(-20, -22), (-9, -25), (-7, -14), (-18, -11)], "crimson"); c.dst(None, [(-18, -20), (-10, -22)], 1.2, 1.2, tones("gold")[3])


def wizard(c):
    cape(c, "navy", w=13, h=27, lining="gold")
    legs(c, 7, boot="leather", pants="navy")
    far(c, (23, -23), sleeve="blue", glove="skin", cuff="gold", w=7.6)
    robe(c, "blue", "gold", hem=-3, w=11); c.pg([(-2, -31), (5, -31), (6, -5), (-3, -5)], "navy"); star(c, 1.6, -13, 3.4); c.pg([(-7, -20.4), (9, -20.4), (9, -17.4), (-7, -17.4)], "gold")
    scalp(c, "brown"); ear(c); head(c); face(c, iris="blue", mood="stern", brow="brown", mouth=None); fringe(c, "brown", style="part", top=18); beard(c, "brown", 12, .84)
    wizhat(c, "blue", "gold", 30, -16, orn="gold")
    with c.at(23, -23, -4): staff(c, 24, 24, "wood", 3.4); c.st([(-1, -23), (-7, -30), (-2, -38), (6, -36), (7, -30)], 3, 2, "wood"); orb(c, 0, -30, 4.8, "sky")
    fist(c, 23, -23)
    near(c, (-14, -19), sleeve="blue", glove="skin", cuff="gold", w=7.6); orb(c, -18, -22, 3.4, "magma")


def archmage(c):
    cape(c, "violet", w=18, h=30, lining="gold")
    legs(c, 7, boot="plum", pants="navy")
    far(c, (24, -24), sleeve="violet", glove="skin", cuff="gold", w=8.4)
    robe(c, "navy", "gold", hem=-2, w=13); c.pg([(-3, -31), (6, -31), (8, -4), (-5, -4)], "violet"); c.pg([(-7, -20.4), (10, -20.4), (10, -17), (-7, -17)], "gold"); gem(c, 1.6, -18.6, 2.6, "sky")
    c.lock([(-8, -50), (-16, -38), (-15, -16)], 11, "silver"); scalp(c, "silver"); ear(c); head(c); face(c, iris="violet", mood="stern", brow="silver", mouth=None); fringe(c, "silver", style="part", top=18); beard(c, "white", 21, .95)
    wizhat(c, "violet", "gold", 34, -18, w=26); c.el(6, -65, 5, 5, "gold"); c.on(None, [c.ell(8.4, -66, 4.2)], tones("violet")[2])
    with c.at(24, -24, -3):
        staff(c, 24, 25, "gold", 3.4); c.st([(-1, -23), (-9, -28), (-8, -38), (-2, -43)], 3.4, 1.6, "gold"); c.st([(1, -23), (9, -28), (8, -38), (2, -43)], 3.4, 1.6, "gold"); orb(c, 0, -32, 5.8, "arc")
    fist(c, 24, -24)
    near(c, (-14, -20), sleeve="violet", glove="skin", cuff="gold", w=8.4)
    with c.at(-22, -30, 8):
        c.pg([(-10, -7), (0, -5), (10, -7), (10, 6), (0, 8), (-10, 6)], "crimson"); c.pg([(-8.6, -8), (0, -5.6), (0, 6), (-8.6, 4)], "cream"); c.pg([(0, -5.6), (8.6, -8), (8.6, 4), (0, 6)], "cream", bias=-.1)
        for y in (-3, 0, 3): c.dst(None, [(-7, y - 1.6), (-2, y)], 1, 1, tones("cream")[1]); c.dst(None, [(2, y), (7, y - 1.6)], 1, 1, tones("cream")[1])


def sage(c):
    for r, a0, a1 in ((40, 200, 350), (40, 20, 165)): c.on(None, c.stroke_poly([(2 + r * math.cos(math.radians(a)), -24 - r * .3 * math.sin(math.radians(a))) for a in range(a0, a1, 12)], 1.6, 1.6), tones("arc")[3] if a0 < 100 else tones("arc")[2])
    cape(c, "navy", w=21, h=31, tatter=5, lining="gold")
    far(c, (25, -24), sleeve="navy", glove="sky", cuff="gold", w=8.4)
    m = robe(c, "navy", "gold", hem=0, w=14)
    for x, y in ((-9, -8), (-5, -14), (12, -9), (8, -14), (-12, -4)): c.px_(x, y, 1, 1, "#ffffff"); c.px_(x + 1, y, 1, 1, tones("gold")[4])
    c.pg([(-3, -31), (6, -31), (8, -3), (-5, -3)], "sky"); star(c, 1.6, -11, 4); c.pg([(-7, -20.4), (10, -20.4), (10, -17), (-7, -17)], "gold")
    for i, (a, b) in enumerate(((-24, -26), (-21, -14), (-14, -8))): c.lock([(-7, -50), (-15 - i, -38), (a, b)], 10, "frost")
    scalp(c, "frost", top=20); ear(c); head(c); face(c, iris="arc", mood="stern", brow="frost", mouth=None, white="#d8f4ff"); fringe(c, "frost", style="part", top=18); beard(c, "frost", 25, 1)
    wizhat(c, "navy", "gold", 38, -22, w=28, orn="gold"); star(c, -18, -92, 7)
    for x, y in ((-3, -76), (6, -72), (12, -63), (-6, -66), (1, -69)): c.px_(x, y, 1, 1, "#ffffff")
    with c.at(25, -24, -2):
        staff(c, 27, 25, "gold", 3.4); m = c.el(0, -37, 12, 12, "gold", r=3); c.on(m, [c.ell(0, -37, 8.4)], tones("navy")[1]); star(c, 0, -37, 7.4, "sky")
        for a in range(45, 360, 90): c.px_(12 * math.cos(math.radians(a)) - 1, -37 + 12 * math.sin(math.radians(a)) - 1, 2, 2, "#ffffff")
    fist(c, 25, -24, "sky")
    near(c, (-14, -20), sleeve="navy", glove="sky", cuff="gold", w=8.4)
    c.el(-34, -24, 5.4, 5.4, "orange"); c.on(None, c.stroke_poly([(-42, -21), (-34, -23), (-26, -27)], 1.6, 1.6), tones("cream")[4]); c.el(38, -30, 3.6, 3.6, "teal"); c.el(-16, -23, 3.6, 3.6, "sky")


sage.halo = "arc"; sage.sh = 16


# ---------------------------------------------------------------- Bo
def _rope(c, x, y, r=6):
    for k in (1, .55): c.st([(x + r * k * math.cos(math.radians(a)), y + r * k * .8 * math.sin(math.radians(a))) for a in range(0, 361, 40)], 2.2, 2.2, "cream")


def _harpoon(c, L=30, s=1.0, rope="cream"):
    c.st([(-16, 0), (L, 0)], 3, 3, "wood"); c.pg([(L - 1, -3), (L + 5, -3), (L + 5, 3), (L - 1, 3)], "red")
    m = c.pg([(L + 4, -2, 1), (L + 2, -8 * s), (L + 17 * s, 0), (L + 2, 8 * s), (L + 4, 2)], "steel", flat=True); c.on(m, [[(L, .3), (L + 20, .3), (L, 12)]], tones("steel")[2]); c.on(m, c.stroke_poly([(L + 5, -4 * s), (L + 13 * s, -1)], 1.2, 1), "#ffffff")


def deckhand(c):
    legs(c, 8, boot="tan", pants="navy")
    c.on(None, [[(-12, -13), (12, -13), (12, -10), (-12, -10)]], tones("cream")[3]) if False else None
    m = tunic(c, "white", None, None, skirt=False)
    for y in (-30, -26, -22): c.dst(m, [(-8, y), (1, y + 1.4), (11, y)], 1.8, 1.8, tones("blue")[2])
    c.sp([(-7, -20, 1), (9, -20, 1), (12, -12, 1), (3, -11, 1), (1, -14, 1), (-1, -11, 1), (-10, -12, 1)], "navy"); c.pg([(-7, -20.6), (9, -20.6), (9, -17.6), (-7, -17.6)], "red")
    far(c, (21, -23), sleeve="tan", glove="tan", w=6.4)
    scalp(c, "bark"); ear(c, skin="tan"); c.el(-7, -36, 1.8, 1.8, "gold"); head(c, "tan"); face(c, iris="teal", mood="cute", brow="bark", mouth="grin", skin="tan"); fringe(c, "bark", style="short", top=18)
    for p in ([(-10, -54), (-20, -56), (-26, -50)], [(-10, -53), (-18, -50), (-21, -42)]): c.lock(p, 7, "red", tip=2)
    m = c.sp([(-13, -48, 1), (-13, -58), (-3, -67), (9, -66.6), (19, -59), (22, -50, 1), (8, -55), (-3, -54)], "red", grad=.3); c.el(-11, -53, 3.4, 3.4, "red")
    for x, y in ((-5, -61), (2, -58), (4, -64), (10, -60), (16, -56), (-9, -56)): c.px_(x, y, 2, 2, "#ffffff")
    with c.at(21, -23, 12): _harpoon(c, 14)
    fist(c, 21, -23, "tan", 3.8)
    near(c, (-10, -16), sleeve="tan", glove="tan", w=6.4, r=3.8); _rope(c, -14, -13)


def harpooner(c):
    with c.at(-13, -22, 118): c.st([(-14, 0), (18, 0)], 3, 3, "wood"); c.pg([(18, -5), (30, 0), (18, 5)], "steel")
    legs(c, 9, boot="leather", pants="teal", cuff="cream", w=7.4)
    far(c, (22, -23), sleeve="cream", glove="tan", cuff="leather", w=7.4)
    m = tunic(c, "cream", "leather", None, flare=12, chest=10); c.sp([(-9, -31), (-4, -34), (-2, -20, 1), (-9, -13, 1), (-11, -20)], "teal"); c.sp([(11, -31), (6, -34), (5, -20, 1), (12, -13, 1), (12, -20)], "teal", bias=-.1)
    c.st([(-7, -31), (3, -22), (9, -16)], 3, 3, "wood"); 
    scalp(c, "bark"); ear(c, skin="tan"); head(c, "tan"); face(c, iris="teal", mood="stern", brow="bark", mouth=None, skin="tan"); fringe(c, "bark", style="short", top=18); beard(c, "bark", 8, .95)
    m = c.sp([(-12, -53, 1), (-10, -64), (0, -70), (11, -69), (19, -62), (21, -53, 1), (5, -56)], "sand", grad=.3); c.st([(-12, -55), (5, -58.6), (21, -55)], 4, 4, "red")
    b = c.sp([(-26, -45, 1), (-14, -54), (5, -58), (22, -54), (33, -48, 1), (20, -49), (5, -52), (-12, -48)], "sand", r=4)
    for x in range(-20, 30, 5): c.dst(b, [(x, -50 + abs(x - 5) * .1), (x * 1.1 - 1, -46 + abs(x - 5) * .1)], 1, 1, tones("sand")[2])
    with c.at(22, -23, 10): _harpoon(c, 17, 1.25)
    fist(c, 22, -23, "tan", 4)
    near(c, (-10, -16), sleeve="cream", glove="tan", cuff="leather", w=7.4, r=4); _rope(c, -15, -13, 7)


def captain(c):
    cape(c, "navy", w=17, h=29, lining="gold")
    legs(c, 9, boot="coal", pants="cream", cuff="gold", w=7.4)
    far(c, (23, -23), sleeve="navy", glove="white", cuff="gold", w=8)
    c.sp([(-8, -20, 1), (10, -20, 1), (17, -7, 1), (8, -8, 1), (3, -13, 1), (-2, -8, 1), (-14, -6, 1)], "navy", grad=.3)
    m = tunic(c, "red", None, None, skirt=False, chest=10); c.sp([(-9, -31), (-4, -34), (-2, -18, 1), (-9, -17, 1), (-11, -22)], "navy"); c.sp([(11, -31), (6, -34), (6, -18, 1), (11, -17, 1), (12, -22)], "navy", bias=-.1)
    for y in (-30, -26, -22): c.px_(1, y, 2, 2, tones("gold")[4])
    c.st([(-3, -33), (-1.6, -18)], 1.6, 1.6, "gold", ol=0); c.st([(6.4, -33), (6, -18)], 1.6, 1.6, "gold", ol=0); c.pg([(-8, -20), (10, -20), (10, -16.4), (-8, -16.4)], "leather"); c.pg([(-1, -20.6), (4, -20.6), (4, -16), (-1, -16)], "gold")
    scalp(c, "bark"); c.lock([(-8, -48), (-15, -40), (-14, -28)], 9, "bark"); ear(c, skin="tan"); c.el(-8, -36, 1.8, 1.8, "gold"); head(c, "tan"); face(c, iris="sky", mood="stern", brow="bark", mouth=None, skin="tan"); fringe(c, "bark", style="short", top=18); beard(c, "bark", 14, 1.0)
    c.dst(None, [(13, -44), (15, -36)], 1.2, 1.2, tones("tan")[1])
    for i, p in enumerate(([(-6, -64), (-22, -74), (-34, -64)], [(-6, -62), (-20, -66), (-29, -56)])): c.lock(p, 11, "white")
    c.sp([(-12, -56), (-8, -68), (5, -73), (17, -68), (21, -56), (5, -58)], "navy", grad=.3)
    m = c.sp([(-27, -56, 1), (-18, -64), (-6, -62), (6, -69, 1), (17, -62), (29, -64), (37, -55, 1), (22, -51), (5, -52), (-12, -50)], "navy", grad=.3)
    c.dst(m, [(-27, -56), (-18, -64), (-6, -62), (6, -69)], 2.4, 2.4, tones("gold")[3]); c.dst(m, [(6, -69), (17, -62), (29, -64), (37, -55)], 2.4, 2.4, tones("gold")[3]); skull(c, 6, -59, 4.4, None)
    with c.at(23, -23, 28): anchor(c, 22, 1.0, "steel")
    fist(c, 23, -23, "white", 4)
    near(c, (-13, -17), sleeve="navy", glove="white", cuff="gold", w=8, r=4); pauldron(c, -8, -30, 6.4, "gold", "red")
    with c.at(-15, -18, 200): c.st([(0, 0), (12, 0)], 3.6, 4.4, "iron"); c.pg([(11, -3.6), (14, -4.4), (14, 4.4), (11, 3.6)], "gold"); c.lock([(-1, 0), (-5, -2), (-7, -7)], 5, "wood", soft=False)


def _tent(c, pts, w=9, col="violet", dots=True):
    c.st(pts, w, 2, col); P = catmull(pts, False, 5)
    for i in range(3, len(P) - 1, 3):
        (x0, y0), (x1, y1) = P[i], P[min(i + 1, len(P) - 1)]; q = math.hypot(x1 - x0, y1 - y0) or 1; k = w * .24 * (1 - i / len(P))
        c.px_(x0 - (y1 - y0) / q * k, y0 + (x1 - x0) / q * k, 2 if i < len(P) * .5 else 1, 2 if i < len(P) * .5 else 1, tones("pink")[4])


def kraken(c):
    for p in ([(-4, -26), (-24, -34), (-38, -50), (-26, -60)], [(-4, -22), (-26, -22), (-42, -30), (-44, -42)], [(10, -20), (30, -8), (44, -12), (46, -24)]): _tent(c, p, 10)
    for p in ([(-5, -14), (-18, -10), (-26, -2), (-38, -4)], [(9, -14), (18, -8), (26, -2), (36, -4)], [(-2, -14), (-8, -5), (-15, 0), (-22, -7)], [(6, -14), (9, -4), (16, 0), (21, -6)], [(2, -14), (1, -4), (4, 0), (9, -1)]): _tent(c, p, 10)
    far(c, (25, -24), sleeve="navy", glove="turq", cuff="gold", w=8.4)
    m = tunic(c, "navy", None, "gold", skirt=False, chest=11); c.pg([(-9, -20), (11, -20), (11, -15), (-9, -15)], "gold"); gem(c, 1.4, -17, 3.4, "turq")
    c.sp([(-13, -36), (-15, -48), (-10, -62), (5, -68), (19, -62), (24, -48), (21, -36), (5, -28)], "turq", grad=.3, r=13)
    for x, y in ((-10, -54), (-7, -59), (-11, -48), (18, -56)): c.px_(x, y, 2, 2, tones("turq")[1])
    meye(c, -1, -46, 4.6, "gold", 1); meye(c, 13, -46, 4.6, "gold", 1, far=True)
    for i, (a, b, d) in enumerate(((-7, -13, -19), (17, 22, -21), (-3, -6, -13), (13, 14, -14), (1, 0, -11), (6, 6, -9))): _tent(c, [(a, -38), ((a + b) / 2 - 1, -30), (b, d + 2), (b + (2 if i % 2 else -3), d - 1)], 7.4, "teal")
    for x, h, k in ((-10, 17, -5), (-3, 23, -2), (6, 27, 0), (14, 23, 3), (21, 16, 6)): c.lock([(x, -62), (x + k * .6, -62 - h * .6), (x + k, -62 - h)], 6, "clay", soft=False, tip=2); c.lock([(x + k * .4, -62 - h * .5), (x + k + 4, -62 - h * .66), (x + k + 6, -62 - h * .92)], 3.6, "clay", soft=False, tip=1.6)
    c.st([(-13, -58), (5, -64), (23, -57)], 6, 6, "gold"); gem(c, 7, -63, 3.8, "pink")
    for x, y in ((-8, -60), (17, -61)): c.el(x, y, 1.8, 1.8, "turq")
    with c.at(25, -24, 34): anchor(c, 28, 1.3, "gold")
    fist(c, 25, -24, "turq", 4.4)
    near(c, (-15, -18), sleeve="navy", glove="turq", cuff="gold", w=8.4, r=4.4); pauldron(c, -9, -31, 7.4, "gold", "turq")


kraken.halo = "turq"; kraken.sh = 34


# ---------------------------------------------------------------- Mira
def _mira(c, mood="calm", iris="gold", closed=False, part=True, mouth="smile"):
    ear(c, skin="umber"); c.px_(-8, -36, 2, 3, tones("gold")[4]); head(c, "umber"); face(c, iris=iris, mood=mood, brow="raven", mouth=mouth, skin="umber", closed=closed)
    fringe(c, "raven", style="part" if part else "sweep", top=19)


def acolyte(c):
    legs(c, 7, boot="leather", pants="white")
    c.sp([(-15, -31), (-17, -46), (-10, -63), (5, -68), (19, -62), (24, -46), (22, -30), (13, -22, 1), (4, -27), (-13, -17, 1)], "white", grad=.3)
    far(c, (21, -23), sleeve="white", glove="umber", cuff="sky", w=7)
    robe(c, "white", "sky", hem=-4, w=10); c.pg([(-2, -31), (5, -31), (4.4, -9), (1.4, -6), (-1.4, -9)], "sky"); c.dst(None, [(1.4, -18), (1.4, -10)], 1.4, 1.4, tones("gold")[4]); c.dst(None, [(-.6, -15), (3.6, -15)], 1.4, 1.4, tones("gold")[4])
    c.lock([(-7, -44), (-13, -34), (-11, -20)], 8, "raven"); scalp(c, "raven"); _mira(c, "cute")
    m = c.sp([(-15, -33, 1), (-16.6, -47), (-10, -62), (5, -68), (19, -62), (24, -47), (22, -33, 1), (18, -47), (11, -56), (4, -59), (-4, -57), (-11, -48), (-12, -36, 1)], "white", grad=.3)
    c.dst(m, [(-13, -36), (-11.6, -48), (-4, -57), (4, -59.4), (11, -56.4), (18.4, -47), (21, -35)], 2, 2, tones("sky")[2])
    with c.at(21, -23, -6): staff(c, 15, 20, "wood", 3); flame(c, 0, -14, 10, "gold")
    fist(c, 21, -23, "umber")
    near(c, (-11, -19), sleeve="white", glove="umber", cuff="sky", w=7)


def priestess(c):
    legs(c, 7, boot="gold", pants="white")
    c.sp([(-15, -31), (-17, -46), (-10, -60), (19, -60), (24, -46), (22, -30), (16, -17, 1), (4, -27), (-17, -12, 1)], "rose", grad=.3)
    far(c, (22, -24), sleeve="white", glove="umber", cuff="gold", w=7.8)
    robe(c, "white", "gold", hem=-2, w=12); c.pg([(-3, -31), (6, -31), (7, -5), (-4, -5)], "rose"); star(c, 1.5, -11, 3.6, "gold", 4); c.pg([(-7, -20.4), (9, -20.4), (9, -17.4), (-7, -17.4)], "gold")
    c.lock([(-7, -46), (-14, -34), (-13, -14)], 9, "raven"); c.lock([(17, -46), (20, -36), (18, -22)], 6, "raven"); scalp(c, "raven"); _mira(c, "calm")
    m = c.sp([(-11, -54, 1), (-14, -66), (-6, -82, 1), (2, -74), (5, -70, 1), (9, -74), (17, -81, 1), (24, -66), (21, -54, 1), (5, -57)], "white", grad=.3)
    c.dst(m, [(-12, -57), (5, -60), (22, -57)], 4, 4, tones("gold")[2]); c.dst(m, [(-12, -58), (5, -61), (22, -58)], 1.6, 1.6, tones("gold")[4]); star(c, 6, -67, 6, "gold", 4)
    with c.at(22, -24, -3):
        staff(c, 24, 24, "gold", 3.2); m = c.el(0, -32, 9.4, 9.4, "gold", r=3); c.on(m, [c.ell(0, -32, 6.2)], tones("navy")[1]); star(c, 0, -32, 6, "sky", 4)
    fist(c, 22, -24, "umber")
    near(c, (-11, -20), sleeve="white", glove="umber", cuff="gold", w=7.8)


def oracle(c):
    for i in range(13):
        a = math.radians(-20 + i * 220 / 12); L = 36 if i % 2 == 0 else 31; c.lock([(5 + 20 * math.cos(a), -48 - 20 * math.sin(a)), (5 + 27 * math.cos(a), -48 - 27 * math.sin(a)), (5 + L * math.cos(a), -48 - L * math.sin(a))], 5, "gold", soft=False)
    c.on(None, [c.ell(5, -48, 27)], tones("gold")[2]); c.on(None, [c.ell(5, -48, 25.4)], tones("gold")[4]); c.on(None, [c.ell(5, -48, 23)], tones("orange")[2])
    cape(c, "rose", w=18, h=30, lining="gold")
    far(c, (23, -24), sleeve="white", glove="umber", cuff="gold", w=8.4)
    robe(c, "white", "gold", hem=0, w=14); c.pg([(-3, -31), (6, -31), (8, -3), (-5, -3)], "rose"); c.pg([(-7, -20.4), (10, -20.4), (10, -17), (-7, -17)], "gold"); gem(c, 1.6, -18.6, 2.8, "sky")
    for p in ([(-7, -48), (-17, -36), (-18, -12)], [(-6, -48), (-13, -34), (-12, -18)], [(17, -48), (22, -36), (20, -16)]): c.lock(p, 9, "raven")
    scalp(c, "raven"); _mira(c, "calm", iris="gold")
    c.sp([(-9, -32), (-3, -30), (6, -30), (12, -32), (10, -26), (1.5, -22, 1), (-7, -26)], "gold", r=5); gem(c, 1.5, -27, 2.2, "sky", None)
    crown(c, 5, -57, 14, 12, "gold", "red", 3)
    with c.at(23, -24, -3):
        staff(c, 24, 24, "white", 3.2); c.st([(-1, -23), (-9, -28), (-10, -37), (-5, -43)], 4, 2, "gold"); c.st([(1, -23), (9, -28), (10, -37), (5, -43)], 4, 2, "gold"); orb(c, 0, -34, 5.6, "red")
    fist(c, 23, -24, "umber")
    near(c, (-12, -20), sleeve="white", glove="umber", cuff="gold", w=8.4)


def seraph(c):
    wing(c, 8, -32, 40, 55, -25, 5, "white", 1, 11); wing(c, -4, -34, 50, 125, 205, 6, "white", 1, 12); wing(c, -4, -28, 30, 180, 232, 4, "gold", 1, 9)
    far(c, (24, -25), sleeve="white", glove="umber", cuff="gold", w=8)
    m = c.sp([(-7, -31), (9, -31), (10, -18), (17, 0, 1), (10, -4, 1), (6, 3, 1), (1, -3, 1), (-5, 3, 1), (-8, -4, 1), (-15, 0, 1), (-8, -18)], "white", grad=.3); c.pg([(-3, -31), (6, -31), (7, -7), (1.5, -1), (-4, -7)], "gold"); c.pg([(-7, -20.4), (9.6, -20.4), (9.6, -17), (-7, -17)], "sky"); gem(c, 1.5, -18.6, 2.6, "white", "gold")
    for x0, x1 in ((-6, -11), (8, 13)): c.tone(m, c.stroke_poly([(x0, -17), (x1, -2)], 1.4, 1.8), "white", 2)
    for p in ([(-7, -50), (-19, -38), (-24, -14)], [(-7, -48), (-15, -34), (-15, -10)], [(17, -48), (24, -36), (24, -16)]): c.lock(p, 10, "gold")
    scalp(c, "gold", top=24); ear(c, skin="umber"); head(c, "umber"); face(c, iris="sky", mood="calm", brow="gold", mouth="smile", skin="umber"); fringe(c, "gold", style="part", top=23)
    c.st([(-11, -55), (5, -60), (21, -54)], 2.6, 2.6, "white"); gem(c, 7, -59, 3, "sky")
    c.part([c.ell(5, -76, 17, 5)], "gold", r=3); c.on(None, [c.ell(5, -76, 13, 2.8)], (38, 36, 48)); 
    q = c.raster([c.ell(5, -76, 13, 2.8)]); c.px[q] = 0
    with c.at(24, -25, -3):
        staff(c, 28, 26, "white", 3.2); wing(c, 2, -32, 16, 60, 0, 3, "white", 1, 6); wing(c, -2, -32, 16, 120, 180, 3, "white", 1, 6); m = c.el(0, -38, 9, 9, "gold", r=3); c.on(m, [c.ell(0, -38, 6)], tones("sky")[1]); star(c, 0, -38, 6.4, "sky", 4)
    fist(c, 24, -25, "umber")
    near(c, (-12, -21), sleeve="white", glove="umber", cuff="gold", w=8); pauldron(c, -7, -30, 6, "gold", "white"); orb(c, -15, -24, 3.6, "gold")


seraph.halo = "gold"; seraph.sh = 15
F = {"hero_mage_f1": apprentice, "hero_mage_f2": wizard, "hero_mage_f3": archmage, "hero_mage_f4": sage, "hero_hook_f1": deckhand, "hero_hook_f2": harpooner, "hero_hook_f3": captain, "hero_hook_f4": kraken,
     "hero_heal_f1": acolyte, "hero_heal_f2": priestess, "hero_heal_f3": oracle, "hero_heal_f4": seraph}
