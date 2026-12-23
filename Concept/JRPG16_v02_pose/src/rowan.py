"""Rowan the Shield, battle idle. Same costume as v01, new stance: leading leg and shield to the enemy, weight low, sword drawn back."""
from rigpose import *


def _shield(c, r, fn, turn=.78, a=6, dx=3, dy=0):
    with c.at(r.far[0] + dx, r.far[1] + dy, a, turn, 1, snap=False): fn(c)


def _sword(c, r, a, **k):
    with c.at(r.near[0], r.near[1], a, 1, -1 if 90 < a < 270 else 1): sword(c, **k)      # mirrored so the upper edge stays lit


def _hairlocks(c, col="brown"):
    for p in ([(9, -58), (15, -53), (15, -46)], [(3, -59), (5, -53), (3, -46)], [(-2, -58), (-6, -52), (-6, -44)]): c.lock(p, 7, col)


# ------------------------------------------------------------------ 1. eager trainee: deepest crouch, wooden sword cocked behind the shoulder
def squire(c):
    r = Rig(pelvis=(-4, -18), lean=23, hips=10, shoulders=-17, head=(5.6, -12.2), tilt=-5, front=(11, -3), rear=(-17, 1), near=(-19, -33), far=(19, -25), near_bend=-1, far_bend=-1, thigh=8.8, shin=9)
    r.leg(c, "front", "brown", "leather", cuff="bark"); r.arm(c, "far", "blue", "cream", "leather")
    r.leg(c, "rear", "brown", "leather", cuff="bark")
    for j, k, e, bb in ((r.hipF, r.kF, 2, -.1), (r.hipN, r.kN, -2, .04)):      # tunic skirt: one flap over each thigh, open in front
        c.sp([(j[0] - 4.6, j[1] - 3, 1), (j[0] + 4.6, j[1] - 3, 1), (k[0] + 4.4 + e, k[1] + 1.6, 1), (k[0] - 1, k[1] + 3.4), (k[0] - 5 + e, k[1] + 1.4, 1)], "blue", bias=bb, grad=.3)
    r.torso(c, "blue"); r.belt(c, "leather")
    c.lock([(r.C[0] - 5, r.C[1] - 1), (r.C[0] - 15, r.C[1] - 1), (r.C[0] - 22, r.C[1] + 4)], 6, "red", tip=2)
    with r.headframe(c):
        c.lock([(-7, -60), (-19, -68), (-29, -62)], 6, "red", soft=False); scalp(c, "blond", top=18, front=14.6); ear(c); head(c)
    r.face(c, iris="blue", mood="stern", brow="blond", mouth="smirk")
    with r.headframe(c):
        fringe(c, "blond", style="spiky", top=17)
        m = c.sp([(-11, -54, 1), (-10, -62), (-2, -69), (10, -69), (18, -62), (20, -54, 1), (5, -56)], "steel"); c.dst(m, [(5, -69), (5, -56)], 1.4, 1.4, tones("steel")[1]); c.sp([(-19, -50, 1), (-8, -56), (5, -58), (18, -56), (28, -50, 1), (5, -53)], "steel", r=3)
    c.sp([add(r.C, (-7, -1)), add(r.C, (0, -3)), add(r.C, (8, -2)), add(r.C, (4, 3)), add(r.C, (-3, 3))], "red", r=4)
    _sword(c, r, 122, L=23, w=5, blade="wood", hilt="leather", grip="bark"); r.arm(c, "near", "blue", "cream", "skin")
    _shield(c, r, lambda c: shield_round(c, 0, 0, 12.5, "wood", "iron", "iron"), .8, 0, 4, 0)


# ------------------------------------------------------------------ 2. drilled soldier: compact wall, sword level behind the hip
def ironk(c):
    r = Rig(pelvis=(-4, -19.5), lean=17, hips=8, shoulders=-13, head=(5.2, -12.8), tilt=-5, front=(11, -3), rear=(-17, 1), near=(-19, -23), far=(19, -26), near_bend=-1, thigh=9.2, shin=9.4)
    flow(c, "navy", ((r.shN[0] + 1, r.shN[1]), (r.shF[0] - 3, r.shF[1])), 2, [(-31, -25), (-27, -18), (-30, -12), (-22, -6)])
    r.leg(c, "front", "iron", "steel", knee="steel", cuff="iron"); r.arm(c, "far", "iron", "steel", "steel")
    r.leg(c, "rear", "iron", "steel", knee="steel", cuff="iron"); r.tabard(c, "blue", 12, -3)
    r.torso(c, "steel"); r.tassets(c, "steel"); r.belt(c, "leather"); c.st([add(r.shN, (2, -1)), add(r.C, (1, 4)), add(r.shF, (-1, -1))], 1.8, 1.8, "gold", ol=0)
    with r.headframe(c):
        c.lock([(5, -66), (-11, -78), (-28, -66)], 12, "blue", soft=False); c.lock([(6, -65), (-8, -72), (-21, -61)], 7, "sky")
        c.sp([(-14, -34), (-15, -48), (-8, -62), (4, -67), (16, -61), (23, -48), (21, -34), (4, -28)], "iron"); head(c)
    r.face(c, iris="blue", mood="stern", brow="brown")
    with r.headframe(c):
        _hairlocks(c); m = c.sp([(-15, -30, 1), (-16, -46), (-9, -62), (4, -68.4), (17, -62), (24, -47), (22, -31, 1), (17.4, -34, 1), (18.4, -47), (13, -53), (4, -54.6), (-4, -53), (-9.6, -47), (-9.4, -34, 1)], "steel", r=9, grad=.3)
        c.dst(m, [(5, -69), (6, -54)], 3.4, 3.4, tones("gold")[2]); c.dst(m, [(4.4, -69), (5.2, -54)], 1.4, 1.4, tones("gold")[4])
        for x, y in ((-12, -38), (20, -38)): c.px_(x, y, 2, 2, tones("gold")[4])
    _sword(c, r, 184, L=31, w=6, blade="steel", hilt="gold", grip="navy"); r.arm(c, "near", "iron", "steel", "steel"); pauldron(c, r.shN[0], r.shN[1] + 1, 6)

    def sh(c):
        m = shield_kite(c, 0, 0, 1.12, "blue", "steel"); c.dst(m, [(0, -14), (0, 14)], 4.6, 4, tones("white")[4]); c.dst(m, [(-12, -3), (12, -3)], 4, 4, tones("white")[4])
    _shield(c, r, sh, .78, -4, 4, 1)


# ------------------------------------------------------------------ 3. commander: taller and wider, shield planted ahead, blade trailing low
def guardian(c):
    r = Rig(pelvis=(-4, -21), lean=14, hips=8, shoulders=-15, head=(5, -13.2), tilt=-4, front=(13, -3), rear=(-19, 1), near=(-21, -25), far=(22, -26), near_bend=-1, thigh=9.9, shin=10.2)
    flow(c, "red", ((r.shN[0], r.shN[1]), (r.shF[0] - 2, r.shF[1])), 4, [(-34, -31), (-39, -22), (-34, -17), (-38, -9), (-31, -8), (-29, -2)], "gold", 3)
    r.leg(c, "front", "iron", "blue", greave="steel", knee="gold", cuff="gold"); r.arm(c, "far", "iron", "steel", "gold")
    r.leg(c, "rear", "iron", "blue", greave="steel", knee="gold", cuff="gold"); r.tabard(c, "white", 13, -3, "gold")
    r.torso(c, "blue", 1.3); r.tassets(c, "blue", "gold", 10); r.belt(c, "gold", "gold"); c.st([add(r.shN, (2, -1)), add(r.C, (1, 4.6)), add(r.shF, (-1, -1))], 1.8, 1.8, "gold", ol=0); gem(c, r.C[0] + 1.6, r.C[1] + 6.4, 2, "red", "gold")
    with r.headframe(c):
        for i, (a, b, d) in enumerate(((-8, -84, 0), (-19, -79, 4), (-28, -69, 9), (-30, -57, 14))): c.lock([(7 - i * 2, -65), (a + 4, b + 4), (a - 8, b + 10 + d * .4)], 11, "red")
        c.sp([(-15, -33), (-16, -48), (-9, -63), (4, -68), (17, -62), (24, -48), (22, -33), (4, -27)], "iron"); head(c)
    r.face(c, iris="blue", mood="stern", brow="brown")
    with r.headframe(c):
        _hairlocks(c); m = c.sp([(-16, -29, 1), (-17, -46), (-10, -63), (4, -70), (18, -63), (25, -47), (23, -30, 1), (18, -33, 1), (18.6, -47), (13, -53), (4, -54.6), (-4, -53), (-9.6, -47), (-9.4, -32, 1)], "steel", r=9, grad=.3)
        c.dst(m, [(-15, -49), (-8, -56), (4, -59), (16, -56), (24, -49)], 4, 4, tones("gold")[2]); c.dst(m, [(-15, -50), (-8, -57), (4, -60), (16, -57), (24, -50)], 1.8, 1.8, tones("gold")[4]); c.dst(m, [(5, -71), (6, -60)], 3.4, 3.4, tones("gold")[3]); gem(c, 6, -58, 2.6, "blue", "gold")
    _sword(c, r, 207, L=35, w=7, blade="steel", hilt="gold", grip="red", jewel="red"); r.arm(c, "near", "iron", "steel", "gold", w=6.4); pauldron(c, r.shN[0], r.shN[1] + 1, 7, "blue")

    def sh(c): shield_kite(c, 0, 0, 1.3, "blue", "gold"); crown(c, 0, -1, 6, 7, "gold", None); c.el(0, 7, 2, 2, "gold")
    _shield(c, r, sh, .78, -4, 4, 1)


# ------------------------------------------------------------------ 4. holy champion: chest open, shield thrust out, blade sweeping back under the wings
def paladin(c):
    r = Rig(pelvis=(-3, -22), lean=17, hips=10, shoulders=-18, head=(5, -13.2), tilt=-3, front=(14, -3), rear=(-20, 1), near=(-21, -29), far=(24, -28), near_bend=-1, thigh=10.4, shin=10.8)
    wing(c, r.shF[0] - 2, r.shF[1], 34, 62, 18, 4, "white", 1, 9); wing(c, r.shN[0] + 4, r.shN[1] - 1, 50, 118, 178, 6, "white", 1, 11)
    flow(c, "white", ((r.shN[0] + 1, r.shN[1]), (r.shF[0] - 3, r.shF[1])), 3, [(-36, -20), (-31, -13), (-33, -7), (-24, -2)], "gold", 2)
    r.leg(c, "front", "white", "gold", knee="sky", cuff="gold"); r.arm(c, "far", "white", "gold", "gold")
    r.leg(c, "rear", "white", "gold", knee="sky", cuff="gold"); r.tabard(c, "sky", 14, -4, "gold")
    r.torso(c, "gold", 1.3); r.tassets(c, "gold", "white", 10); r.belt(c, "blue"); c.st([add(r.shN, (2, -1)), add(r.C, (1, 4.6)), add(r.shF, (-1, -1))], 1.8, 1.8, "white", ol=0); gem(c, r.C[0] + 1.6, r.C[1] + 6.4, 2.4, "sky", "white")
    with r.headframe(c): scalp(c, "blond", top=24); head(c)
    r.face(c, iris="sky", mood="stern", brow="blond")
    with r.headframe(c):
        fringe(c, "blond", style="spiky", top=23); c.st([(-12, -55), (5, -60), (21, -54)], 3.4, 3.4, "gold"); gem(c, 8, -59, 3.2, "sky", "gold")
        for s, x in ((-1, -11), (1, 20)):
            for i, (dx, dy) in enumerate(((11, -15), (14, -9), (12, -3)) if s < 0 else ((5, -17), (8, -12), (9, -6))): c.lock([(x, -54 + i * 2), (x + s * dx * .7, -56 + dy * .6 + i * 2), (x + s * dx, -56 + dy + i)], 5, "white")
    _sword(c, r, 200, L=39, w=7.6, blade="gold", hilt="white", grip="blue", jewel="sky", wide=1); r.arm(c, "near", "white", "gold", "gold", w=6.4); pauldron(c, r.shN[0], r.shN[1] + 1, 7, "gold", "white")

    def sh(c):
        m = shield_kite(c, 0, 0, 1.38, "sky", "gold")
        for a in range(0, 360, 45): c.dst(m, [(0, 0), (16 * math.cos(math.radians(a)), 16 * math.sin(math.radians(a)))], 2, 1, "#ffffff")
        star(c, 0, 0, 7.5, "gold", 8); c.el(0, 0, 2.4, 2.4, "white")
    _shield(c, r, sh, .8, -6, 4, 1)


paladin.halo = "gold"
for f in (squire, ironk): f.sh = 23
for f in (guardian, paladin): f.sh = 26
F = {"hero_knight_f1": squire, "hero_knight_f2": ironk, "hero_knight_f3": guardian, "hero_knight_f4": paladin}
