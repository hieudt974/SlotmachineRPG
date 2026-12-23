"""Fern, the Bow."""
from body import *


def _bowpose(c, H, sleeve, glove, by=-26, **k):
    """Far arm holds the bow out, near arm draws the string at the chest."""
    return (28, by)


def hunter(c):
    c.lock([(-9, -34), (-17, -30), (-20, -16)], 6, "leather")
    legs(c, 8, boot="leather", pants="moss", cuff="bark")
    # quiver
    with c.at(-9, -24, 112):
        for o in (-3, 0, 3):
            c.lock([(8, o), (14, o), (19, o * 1.3)], 4, "red" if o else "cream", soft=False)
        c.pg([(-8, -4), (9, -5), (9, 5), (-8, 4)], "leather"); c.on(None, [[(6, -5), (9, -5), (9, 5), (6, 5)]], tones("gold")[3])
    arm(c, (8, -28), (16, -27), (27, -26), "moss", "leather", cuff="leather", bias=-.1)
    tunic(c, "leaf", "leather", "cream")
    c.lock([(-6, -32), (3, -29), (9, -33)], 6, "red"); 
    scalp(c, "ginger")
    tail(c, "ginger", -9, -46, [(0, 0), (-12, 2), (-15, 20)], 13)
    ear(c); head(c)
    face(c, iris="leaf", mood="cute", brow="ginger", mouth="smile")
    fringe(c, "ginger", style="sweep")
    # feathered cap
    m = c.sp([(-15, -52, 1), (-12, -62), (-3, -70), (6, -70), (15, -63), (25, -53, 1), (10, -58), (-4, -57)], "leaf", grad=.3)
    c.dst(m, [(-8, -61), (-2, -66), (4, -67)], 1.4, 1, tones("leaf")[4])
    c.sp([(-16, -50, 1), (-6, -57), (8, -59), (27, -53, 1), (9, -54), (-5, -52.4)], "moss")
    c.lock([(-8, -57), (-16, -66), (-27, -70)], 6, "red", soft=False); c.dst(None, [(-9, -58), (-17, -66), (-24, -69)], .9, .9, tones("red")[1])
    with c.at(28, -26):
        bow(c, 20, "wood", "bone")
    fist(c, 28, -26, "leather")
    arm(c, (-6, -28), (-10, -20), (8, -25), "moss", "skin", cuff="leather")


def ranger(c):
    cape(c, "moss", w=15, h=27, tatter=3)
    legs(c, 8, boot="leather", pants="bark", knee="leather", cuff="wood")
    with c.at(-11, -26, 114):
        for o in (-3, 0, 3):
            c.lock([(8, o), (15, o), (20, o * 1.4)], 4, "red", soft=False)
        c.pg([(-8, -4.4), (10, -5.4), (10, 5.4), (-8, 4.4)], "brown"); c.on(None, [[(7, -5), (10, -5), (10, 5), (7, 5)]], tones("gold")[3])
    arm(c, (8, -28), (17, -27), (29, -27), "moss", "leather", cuff="leather", bias=-.1)
    m = tunic(c, "leather", "bark", None); c.dst(m, [(-6, -31), (8, -21)], 1.8, 1.8, tones("bark")[2])
    ear(c); 
    # hood
    c.sp([(-15, -31, 1), (-18, -45), (-13, -60), (-21, -70, 1), (-4, -69), (9, -66), (20, -54), (22, -40), (18, -30, 1), (3, -27)], "leaf", grad=.32)
    c.on(None, [catmull([(-9, -36), (-9, -52), (4, -60), (18, -53), (19, -37), (8, -29)])], tones("leaf")[0])
    head(c); face(c, iris="leaf", mood="stern", brow="ginger", mouth="calm")
    for p, w in (([(12, -58), (18, -51), (18, -40)], 6), ([(8, -59), (15, -53), (14, -47)], 6), ([(3, -60), (7, -53), (6, -46)], 7), ([(0, -60), (-3, -53), (-6, -45)], 8), ([(-4, -58), (-9, -49), (-7, -34)], 6)):
        c.lock(p, w, "ginger", grad=.2, bias=.08)
    h = c.sp([(-13, -44), (-12, -57), (-20, -70, 1), (-2, -69), (10, -65), (20, -54), (22, -44, 1), (17, -53), (8, -59), (-2, -60), (-9, -53), (-11, -38, 1)], "leaf", grad=.3)
    c.dst(h, [(-9, -60), (-2, -65), (8, -62)], 1.6, 1, tones("leaf")[4])
    c.sp([(-13, -33), (-4, -29), (8, -28.6), (18, -32), (17, -26), (4, -23), (-11, -26)], "leaf"); c.el(4, -26.4, 2.6, 2.6, "gold")
    with c.at(30, -27):
        bow(c, 25, "leather", "gold", w=4, grip="moss")
    fist(c, 30, -27, "leather")
    arm(c, (-6, -28), (-11, -20), (9, -26), "leaf", "leather", cuff="leather")


def marksman(c):
    """The approved reference: elf marksman with a leaf crown and a ruby."""
    tail(c, "blond", -8, -44, [(0, 0), (-15, 6), (-17, 28)], 19)
    c.lock([(-20, -24), (-15, -13), (-6, -14)], 5, "blond")
    legs(c, 8.6, boot="leather", pants="skin", cuff="leaf")
    arm(c, (8, -28), (17, -27), (29, -26), "skin", "leather", cuff="leather", bias=-.05)
    m = tunic(c, "leaf", "leather", "gold", flare=12)
    c.pg([(-2, -17), (5, -17), (4.6, -9), (1.4, -7), (-1.6, -9)], "sage"); c.lock([(9, -31), (12, -30), (13, -26)], 5, "sage")
    c.tone(None, [[(-2, -33), (5, -33), (1.6, -28)]], "skin", 2)
    scalp(c, "blond", top=24, back=18)
    ear(c, -8, -42, elf=20)
    head(c); face(c, iris="leaf", mood="stern", mouth="calm")
    fringe(c, "blond", style="sweep", top=23)
    c.lock([(18, -52), (21, -42), (18, -30)], 5, "blond")
    # bun of twisted hair, leaves and ruby
    c.lock([(10, -64), (-6, -71), (-14, -60)], 9, "blond"); c.lock([(12, -62), (0, -66), (-13, -56)], 6, "blond", bias=.1)
    c.leaf(7, -66, 23, 172, "leaf", .2); c.leaf(8, -66, 25, 128, "leaf", .22); c.leaf(12, -66, 13, 76, "sage", .28); c.leaf(15, -62, 12, 28, "leaf", .3)
    c.pg([(6, -67), (11, -70), (16, -66), (16, -60), (11, -54), (6, -60)], "orange"); r = c.pg([(8, -66), (11, -68), (14.6, -65), (14, -60), (11, -56.4), (8, -60)], "red", ol=1, r=4)
    c.px_(10, -65, 2, 2, "#fff0e0"); 
    with c.at(30, -26):
        bow(c, 24, "cream", "bone", w=4.2, grip="red", pull=9, arrow="gold")
    fist(c, 14, -26, "leather"); c.px_(12, -27, 1, 3, tones("leather")[1])
    c.el(-7, -28, 5, 4.4, "sage"); arm(c, (-8, -26), (-13, -19), (-7, -15), "moss", "skin", cuff="leather")


def queen(c):
    for a, L, col in ((158, 52, "leaf"), (140, 56, "mint"), (178, 44, "mint"), (200, 34, "leaf")):
        c.leaf(-4, -32, L, a, col, .2)
    tail(c, "mint", -8, -46, [(0, 0), (-15, 8), (-17, 36)], 19, 4)
    legs(c, 7, boot="gold", pants="skin")
    m = c.sp([(-6, -20, 1), (8, -20, 1), (14, -10), (20, -1, 1), (12, -4, 1), (8, 0, 1), (3, -5, 1), (-3, 0, 1), (-8, -4, 1), (-17, 0, 1), (-12, -10)], "pink", grad=.3)
    for x0, x1 in ((-4, -10), (2, 2), (7, 13)): c.tone(m, c.stroke_poly([(x0, -18), (x1, -3)], 1.2, 1.8), "pink", 2)
    arm(c, (8, -28), (17, -28), (29, -27), "skin", "gold", cuff="gold", bias=-.05)
    tunic(c, "leaf", None, "gold", skirt=False); c.pg([(-7, -21), (9, -21), (8, -17), (1, -14), (-6, -17)], "gold"); gem(c, 1.4, -18.6, 2.2, "pink", None)
    scalp(c, "mint", top=24, back=18)
    ear(c, -8, -42, elf=21)
    for s, x in ((-1, -4), (1, 15)):
        c.st([(x, -62), (x + s * 6, -72), (x + s * 3, -84)], 3.6, 2, "wood"); c.st([(x + s * 5, -72), (x + s * 13, -78)], 2.8, 1.8, "wood")
        for fx, fy, r in ((x + s * 3, -85, 3.6), (x + s * 14, -79, 3.4), (x + s * 7, -72, 2.8)):
            for q in range(5):
                an = math.radians(q * 72 + 18); c.el(fx + math.cos(an) * r * .8, fy + math.sin(an) * r * .8, r * .55, r * .55, "pink", line=tones("pink")[1])
            c.px_(fx - 1, fy - 1, 2, 2, "#ffe276")
    head(c); face(c, iris="pink", mood="calm", mouth="smile")
    fringe(c, "mint", style="part", top=23)
    c.st([(-12, -56), (5, -62), (21, -55)], 3, 3, "gold"); gem(c, 9, -61, 3.4, "pink"); c.lock([(19, -50), (22, -38), (18, -22)], 5, "mint")
    with c.at(30, -27):
        bow(c, 29, "gold", "pink", w=4.6, grip="pink", orn="mint", arrow="mint", string="#b8f6d6")
    fist(c, 30, -27, "gold")
    c.el(-7, -29, 4.6, 4, "pink"); arm(c, (-7, -27), (-12, -20), (9, -26), "skin", "skin", cuff="gold")


F = {"hero_bow_f1": hunter, "hero_bow_f2": ranger, "hero_bow_f3": marksman, "hero_bow_f4": queen}
