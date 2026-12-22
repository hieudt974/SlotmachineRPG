"""Skill tiles of the five later heroes, enemy trait icons and their projectiles. Imported by build_ui.py, which passes itself in."""
import math


def add(U):
    R, P, INK, spts, slash = U.R, U.P, U.INK, U.spts, U.slash
    skill, icon, skull, flame, star, starp = U.skill, U.icon, U.skull, U.flame, U.star, U.starp
    dilate = U.dilate; catmull = U.catmull
    HK, HL, TK, NC, LK = "#1f5a6e", "#8a6a34", "#7a4a2a", "#2d4a44", "#5a2f66"
    BONE = "bone"; SOUL = ("#2f9a6a", "#5fe08a", "#d4ffc8")

    def ring(c, x, y, r, w, col):
        m = c.raster([c.ell(x, y, r)]) & ~c.raster([c.ell(x, y, r - w)]); c.put(dilate(m, 1), INK); c.put(m, col)

    def harpoon(c, L=22, s=1.0):
        c.st(P(-10, 0, L * .4, 0), 2.6, 2.6, "wood", ol=1, sh=0)
        c.pg([(L * .3, -2), (L * .5, -2.4), (L * .3, -6.4 * s), (L, 0), (L * .3, 6.4 * s), (L * .5, 2.4), (L * .3, 2)], "steel", ol=1, sh=1)

    def tent(c, pts, w=7):
        c.st(pts, w, 2.4, "violet", sh=2)
        for x, y in pts[:-1]: c.dot(x - 1, y - 1, 2, 2, R["pink"][2])

    def bone_(c, x, y, rot, L=18, w=3.4):
        with c.at(x, y, rot):
            c.part(c.stroke_poly(P(-L / 2, 0, L / 2, 0), w, w) + [c.ell(sx * L / 2, sy * 2.2, 2.8) for sx in (-1, 1) for sy in (-1, 1)], BONE, sh=1)

    def gearc(c, x, y, r, col="gold", rot=0):
        with c.at(x, y, rot): U.gear(c, 0, 0, r, col)

    def cardc(c, x, y, rot, k, s=1.0):
        from heroes_luck import card
        card(c, x, y, rot, k, s)

    # ------------------------------------------------ Bo
    @skill("reel_in", HK)
    def _(c):
        c.st([(-17, 14), (-9, 4), (-3, 8), (2, 1)], 2.4, 2.4, "cream", ol=1, sh=0)
        with c.at(-1, 3, 40): harpoon(c, 23, 1.2)
        for k in (0, 6): c.on(None, c.stroke_poly([(-15 + k, -4 - k), (-11 + k, -8 - k), (-15 + k, -12 - k)], 2.2, 2.2, False), "#8ae8cf")
    @skill("barbed", HK)
    def _(c):
        c.st([(4, -15), (5, -1), (1, 9), (-7, 9), (-10, 1)], 4.6, 3.6, "steel", sh=1); c.pg(P(-15, 4, -10, -7, -5, 3), "steel", sh=1); U.shield
        for x, y in ((9, 6), (13, 12), (6, 14)): c.sp([(x, y - 5, 1), (x + 2.6, y), (x, y + 2.6), (x - 2.6, y)], "red", ol=1, sh=0)
        ring(c, 4, -15, 4, 2, R["steel"][2])
    @skill("tidal_wave", HK)
    def _(c):
        m = c.sp([(-19, 15, 1), (-14, -2), (-3, -13), (10, -12), (15, -4), (9, -1, 1), (7, -6), (1, -4), (2, 6), (12, 11), (19, 15, 1)], "blue", sh=3); c.dst(m, [(-14, 8), (-6, -5), (4, -10)], 2.6, 2, R["sky"][2]); c.dst(m, [(-8, 12), (-3, 3)], 2, 1.6, R["blue"][2])
        for x, y in ((13, -14), (17, -8), (6, -17)): c.on(None, [c.ell(x, y, 2)], "#dff6ff")
    @skill("anchor_smash", HK)
    def _(c):
        from heroes_hook import anchor
        slash(c, 0, 2, 17, 20, 150, "#8ae8cf", 6)
        with c.at(2, -9, -58): anchor(c, 17, .72, "iron")
        for a in (10, 60, 120, 170): c.on(None, [c.ell(4 + 14 * math.cos(math.radians(a)), 14 - 5 * math.sin(math.radians(a)), 1.8)], "#fff1cf")
    @skill("kraken", "#241f55")
    def _(c):
        c.on(None, [c.ell(0, 14, 17, 5)], "#14404e")
        tent(c, [(-10, 15), (-15, 3), (-9, -8), (-14, -15)]); tent(c, [(10, 15), (15, 3), (9, -8), (14, -15)]); tent(c, [(0, 16), (-3, 4), (4, -7), (-2, -16)], 8)
    @skill("captains_orders", "#241f55")
    def _(c):
        c.sp([(-17, -4, 1), (-9, 2), (0, -1), (9, 2), (17, -4, 1), (13, 8), (0, 10), (-13, 8)], "navy", sh=2); c.sp([(-10, 1), (-9, -10), (0, -14), (9, -10), (10, 1), (0, -2)], "navy", sh=2); c.dst(None, [(-16, -2), (-9, 4), (0, 1), (9, 4), (16, -2)], 2, 2, R["gold"][1]); skull(c, 0, -5, .5)
        c.on(None, [spts(13, 12, 5, 4, .3)], "#fff1cf")

    # ------------------------------------------------ Mira
    @skill("sanctuary", HL)
    def _(c):
        c.el(0, 11, 16, 5.4, "gold", sh=1); c.on(None, [c.ell(0, 11, 12, 3.6)], "#fff1cf"); c.on(None, [P(-11, 11, -7, -17, 7, -17, 11, 11)], "#ffe48a", a=150)
        c.part([P(-3, -10, 3, -10, 3, -4, 9, -4, 9, 2, 3, 2, 3, 8, -3, 8, -3, 2, -9, 2, -9, -4, -3, -4)], "leaf", sh=2)
    @skill("overflow", HL)
    def _(c): U.shield(c, 0, 1, 1.1, "sky", "gold"); U.heart(c, 0, 0, .68, "red"); [c.on(None, [spts(x, y, 4, 4, .3)], "#ffffff") for x, y in ((-12, -11), (13, 9))]
    @skill("purify", HL)
    def _(c):
        for a in range(0, 360, 45): c.on(None, [[(5 * math.cos(math.radians(a - 16)), 5 * math.sin(math.radians(a - 16))), (18 * math.cos(math.radians(a)), 18 * math.sin(math.radians(a))), (5 * math.cos(math.radians(a + 16)), 5 * math.sin(math.radians(a + 16)))]], "#ffe48a")
        c.sp([(0, -14, 1), (8, -1), (6, 9), (0, 12), (-6, 9), (-8, -1)], "sky", sh=2); c.on(None, [c.ell(-2, 3, 2, 3.4)], "#ffffff")
    @skill("chain_light", HL)
    def _(c):
        c.on(None, c.stroke_poly([(-11, 8), (-3, -10), (4, 9), (12, -7)], 3, 3), "#ffe48a")
        for x, y, s in ((-11, 8, .5), (-2, -9, .5), (12, -6, .62)): U.heart(c, x, y, s, "leaf")
    @skill("second_dawn", "#a05a3a")
    def _(c):
        for a in range(180, 361, 30): c.on(None, [[(0, 8), (22 * math.cos(math.radians(a - 6)), 8 + 22 * math.sin(math.radians(a - 6))), (22 * math.cos(math.radians(a + 6)), 8 + 22 * math.sin(math.radians(a + 6)))]], "#ffb557")
        c.part([c.ell(0, 8, 11, 11, a0=0, a1=180)], "gold", sh=2); c.st(P(-17, 9, 17, 9), 3.4, 3.4, "red", ol=1, sh=0); U.wing(c, 1, 7, 2, .7); U.wing(c, -1, -7, 2, .7); U.heart(c, 0, 1, .6, "red")
    @skill("judgement", "#a05a3a")
    def _(c):
        for x, w, y in ((-10, 4, 8), (10, 4, 8), (0, 6, 13)): c.on(None, [P(x - w * .6, -20, x + w * .6, -20, x + w, y, x - w, y)], "#ffe48a"); c.on(None, [P(x - w * .25, -20, x + w * .25, -20, x + w * .45, y, x - w * .45, y)], "#ffffff"); c.on(None, [c.ell(x, y, w * 1.5, 2.6)], "#fff1cf")

    # ------------------------------------------------ Otto
    @skill("flame_turret", TK)
    def _(c):
        for a in (-7, 0, 7): c.st(P(-6, 6, -6 + a, 15), 3, 2.6, "iron", ol=1, sh=0)
        flame_ = [(6, -1), (14, -9), (18, -3, 1), (15, 1), (19, 6, 1), (12, 7), (6, 3)]; c.sp(flame_, "orange", sh=0); c.on(None, [catmull([(6, 0), (12, -4), (14, 1), (11, 4), (6, 2)])], R["gold"][2]); c.sp([(-14, -6), (0, -7), (6, 0), (0, 7), (-14, 6)], "red", sh=2); c.el(-9, -8, 4, 4, "gold", ol=1, sh=1)
    @skill("twin_turrets", TK)
    def _(c):
        for x, y in ((-5, -6), (3, 6)):
            for a in (-5, 0, 5): c.st(P(x, y + 3, x + a, y + 10), 2.4, 2, "iron", ol=1, sh=0)
            c.st(P(x + 2, y - 2, x + 12, y - 2), 3, 3, "steel", ol=1, sh=0); c.st(P(x + 2, y + 2, x + 12, y + 2), 3, 3, "steel", ol=1, sh=0); c.pg(P(x - 8, y - 5, x + 4, y - 5, x + 4, y + 5, x - 8, y + 5), "red", sh=2)
    @skill("barricade", TK)
    def _(c):
        for x in (-10, 0, 10): c.pg(P(x - 3.4, -3, x, -16, x + 3.4, -3), "steel", sh=1)
        c.pg(P(-17, -3, 17, -5, 17, 2, -17, 4), "wood", sh=2); c.pg(P(-17, 6, 17, 5, 17, 12, -17, 13), "wood", sh=2); [c.dot(x, y, 2, 2, INK) for x in (-13, 11) for y in (-1, 8)]
    @skill("overclock", TK)
    def _(c): gearc(c, -5, 4, 11, "gold", 10); gearc(c, 9, -8, 7, "iron", 24); U.bolt(c, 2, 2, .9, "sky")
    @skill("titan", "#8a3a2a")
    def _(c): c.sp([(-13, 16, 1), (-14, -4), (-7, -13), (7, -13), (14, -4), (13, 16, 1)], ("#8f5a2a", "#c98a3c", "#f3c66a"), sh=3); c.on(None, [P(-10, -7, 10, -7, 10, 1, -10, 1)], INK); c.dot(-6, -5, 4, 4, "#ffb557"); c.dot(3, -5, 4, 4, "#ffb557"); [c.dst(None, P(x, 5, x, 13), 2, 2, INK) for x in (-6, -2, 2, 6)]; c.pg(P(-3, -13, 0, -19, 3, -13), "red", sh=0)
    @skill("scrap_bombs", "#8a3a2a")
    def _(c): c.on(None, [spts(0, 0, 19, 9, .62)], R["orange"][1]); c.on(None, [spts(0, 0, 13, 9, .62)], R["gold"][2]); gearc(c, 0, 0, 9, "iron", 12); gearc(c, 12, -11, 4, "gold"); gearc(c, -12, 11, 4, "gold")

    # ------------------------------------------------ Morrow
    @skill("raise_dead", NC)
    def _(c):
        c.sp([(-17, 16, 1), (-12, 8), (0, 5), (12, 8), (17, 16, 1)], "bark", sh=2); c.st([(0, 9), (0, -3)], 5, 5, BONE, sh=1)
        for k, (x, y) in enumerate(((-7, -9), (-3, -14), (2, -15), (6, -11))): c.st([(0, -3), (x * .7, y * .6), (x, y)], 3, 2.4, BONE, ol=2 if k == 0 else 1, sh=0)
        c.el(0, -3, 4.4, 4, BONE, ol=0, sh=1); [c.on(None, [spts(x, y, 4, 4, .3)], SOUL[1]) for x, y in ((12, -4), (-13, 1))]
    @skill("soul_curse", NC)
    def _(c): flame(c, 0, 1, 1.35, SOUL, SOUL[2], None); skull(c, 0, 5, .72, BONE, "#174a3a")
    @skill("corpse_blast", NC)
    def _(c): c.on(None, [spts(0, 0, 19, 8, .55)], SOUL[1]); c.on(None, [spts(0, 0, 12, 8, .55)], SOUL[2]); bone_(c, -9, -9, 45, 9, 2.6); bone_(c, 10, 9, 45, 9, 2.6); bone_(c, 10, -9, -45, 9, 2.6); skull(c, 0, 1, .66)
    @skill("grave_guard", NC)
    def _(c): bone_(c, 0, 2, 40, 27); bone_(c, 0, 2, -40, 27); U.shield(c, 0, 1, .88, "coal", "steel"); skull(c, 0, 0, .5)
    @skill("bone_colossus", "#1f3a52")
    def _(c):
        for sd in (-1, 1): c.st([(sd * 8, -6), (sd * 16, -9), (sd * 17, -17)], 5, 2.2, BONE, sh=1)
        skull(c, 0, 3, 1.3, BONE, INK); [c.dot(x, 1, 3, 3, SOUL[1]) for x in (-7, 4)]
    @skill("endless_army", "#1f3a52")
    def _(c): [skull(c, x, y, s) for x, y, s in ((-10, -8, .5), (10, -8, .5), (0, -11, .5), (-9, 5, .68), (9, 5, .68), (0, 9, .8))]

    # ------------------------------------------------ Jinx
    @skill("dice_roll", LK)
    def _(c): slash(c, 2, 2, 18, 100, 190, "#ffe48a", 5); U.dice(c, -5, -5, .9, 18, "red", ((0, 0),)); U.dice(c, 7, 6, 1.05, -14, "white", ((-3, -3.6), (3, -3.6), (-3, 0), (3, 0), (-3, 3.6), (3, 3.6)))
    @skill("pickpocket", LK)
    def _(c): c.sp([(-10, -4), (-14, 6), (-9, 14), (9, 14), (14, 6), (10, -4)], "brown", sh=3); c.st(P(-9, -5, 9, -5), 3.4, 3.4, "red", ol=1, sh=0); [U.coin(c, x, y, 5, "gold", False) for x, y in ((-5, -11), (5, -12), (0, -8))]; starp(c, 0, 5, 5.4, R["gold"][1])
    @skill("full_house", LK)
    def _(c): [cardc(c, x, y, r, k, 1.25) for x, y, r, k in ((-11, 3, 26, 2), (-4, -2, 9, 0), (4, -2, -9, 3), (11, 3, -26, 1))]
    @skill("wild_card", LK)
    def _(c):
        with c.at(0, 0, 8): c.pg(P(-10, -15, 10, -15, 10, 15, -10, 15), "cream", sh=1); U.joker(c, 0, 1, .7)
        [c.on(None, [spts(x, y, 5, 4, .3)], "#ffffff") for x, y in ((14, -12), (-14, 11))]
    @skill("jackpot", "#8a2f4a")
    def _(c):
        c.pg(P(-18, -10, 18, -10, 18, 10, -18, 10), "gold", sh=2)
        for x in (-11.4, 0, 11.4): c.on(None, [P(x - 5, -7, x + 5, -7, x + 5, 7, x - 5, 7)], "#fff1cf"); c.on(None, [P(x - 3.4, -5, x + 3.6, -5, x + 3.6, -2.4, x + .6, 5.4, x - 2.4, 5.4, x + .4, -2.4, x - 3.4, -2.4)], R["red"][1])
        [c.on(None, [spts(x, y, 4, 4, .3)], "#ffffff") for x, y in ((-14, -14), (15, 14))]
    @skill("high_roller", "#8a2f4a")
    def _(c):
        for x, n in ((-9, 3), (9, 5), (0, 4)):
            for i in range(n): c.el(x, 13 - i * 4.4, 7, 3.4, ("red", "violet", "leaf")[(x > 0) + (x == 0) * 2], ol=1, sh=1); c.dst(None, P(x - 2, 13 - i * 4.4, x + 2, 13 - i * 4.4), 1.6, 1.6, "#fff1cf")
        U.crown(c, 0, -12, .72)

    # ------------------------------------------------ enemy traits (28 px)
    @icon("tr_fly")
    def _(c): U.wing(c, 1, 1, 4, .72, "sky"); U.wing(c, -1, -1, 4, .72, "sky")
    @icon("tr_armor")
    def _(c): U.shield(c, 0, 0, .95, "iron", "steel"); c.dot(-1, -6, 3, 3, R["steel"][2]); c.dot(-1, 3, 3, 3, R["steel"][2])
    @icon("tr_thorns")
    def _(c): c.pg(spts(0, 0, 13, 8, .55), "leaf", sh=2); c.el(0, 0, 4, 4, "red", ol=1, sh=1)
    @icon("tr_dodge")
    def _(c): c.sp([(-8, 11, 1), (-9, -3), (0, -12), (9, -3), (8, 11, 1), (4, 7, 1), (0, 11, 1), (-4, 7, 1)], "ghost", sh=2); [c.on(None, [c.ell(x, -2, 2, 2.8)], INK) for x in (-3.4, 3.4)]
    @icon("tr_run")
    def _(c): c.sp([(-5, -11, 1), (3, -11, 1), (4, 0), (12, 4), (12, 9, 1), (-6, 9, 1)], "red", sh=2); c.dst(None, P(-5, 8, 11, 8), 2.4, 2.4, R["cream"][1]); [c.st(P(-13, y, -8, y), 2, 2, "white", ol=1, sh=0) for y in (-6, 0, 6)]
    @icon("tr_bomb")
    def _(c): U.bomb(c, -1, 1, .95)
    @icon("tr_split")
    def _(c): c.el(0, -6, 6, 5.6, "leaf", sh=1); [(c.st(P(0, -1, x * .7, 4), 2, 2, "cream", ol=1, sh=0), c.el(x, 7, 5, 4.6, "leaf", sh=1)) for x in (-8, 8)]
    @icon("tr_pack")
    def _(c): c.sp([(-10, -11, 1), (-4, -7), (4, -7), (10, -11, 1), (9, 1), (3, 9), (0, 12, 1), (-3, 9), (-9, 1)], "steel", sh=2); [c.pg(P(x - 2.4, -3, x + 2.4, -2, x, 1), YE, ol=0, sh=0) for x, YE in ((-4, "#ffd166"), (4, "#ffd166"))]; c.on(None, [c.ell(0, 8, 2.4, 1.8)], INK)
    @icon("map")
    def _(c): m = c.pg(P(-12, -9, -4, -11, 4, -8, 12, -11, 12, 9, 4, 11, -4, 8, -12, 11), "cream", sh=2); c.dst(m, [(-8, 5), (-3, 0), (2, 3), (7, -4)], 1.8, 1.8, R["red"][1]); c.dst(m, P(5, -6, 9, -2), 1.8, 1.8, R["red"][1]); c.dst(m, P(9, -6, 5, -2), 1.8, 1.8, R["red"][1])


def props(U, pr):
    R, P, INK = U.R, U.P, U.INK
    def hp(c):
        c.st(P(-20, 0, 4, 0), 2.6, 2.6, "wood", ol=1, sh=0); c.pg(P(4, -2, 8, -2.2, 5, -6, 19, 0, 5, 6, 8, 2.2, 4, 2), "steel", ol=1, sh=1); c.st(P(3, -2, 3, 2), 2.4, 2.4, "red", ol=0, sh=0)
    pr("harpoon", 46, 18, hp)
    def cd(c):
        c.pg(P(-7, -5, 7, -5, 7, 5, -7, 5), "white", ol=1, sh=1); c.on(None, [P(-3, 0, 0, -3, 3, 0, 0, 3)], R["red"][1])
    pr("card", 20, 16, cd)
    pr("card_royal", 28, 20, lambda c: (c.on(None, [c.ell(0, 0, 13, 9)], R["gold"][2], a=120), c.pg(P(-8, -5.6, 8, -5.6, 8, 5.6, -8, 5.6), "gold", ol=1, sh=1), c.on(None, [P(-4, 0, 0, -4, 4, 0, 0, 4)], R["red"][1])))
    S = ("#2f9a6a", "#5fe08a", "#d4ffc8")
    def sk(c):
        c.on(None, [U.catmull([(-15, 0, 1), (-4, -7), (4, 0), (-4, 7)])], S[1], a=170); c.el(4, -1, 6, 5.4, "bone", ol=1, sh=1); c.on(None, [c.ell(3, -1, 1.5, 1.9), c.ell(7, -1, 1.5, 1.9)], INK)
    pr("skull_bolt", 32, 20, sk)
    pr("shell", 20, 12, lambda c: (c.on(None, [P(-9, -1.4, 0, -3, 0, 3, -9, 1.4)], R["magma"][1], a=170), c.sp([(-2, -3, 1), (4, -3), (8, 0, 1), (4, 3), (-2, 3, 1)], "gold", ol=1, sh=1)))
    pr("dynamite", 28, 16, lambda c: (c.st(P(-7, 0, 5, 0), 6, 6, "red", ol=1, sh=1), c.dst(None, P(-1, -3, -1, 3), 2, 2, "#fff1cf"), c.st(P(6, 0, 10, -2), 1.4, 1.2, "cream", ol=0, sh=0), c.on(None, [c.ell(10, -2, 2.6)], R["magma"][2])))
    def bd(c): m = c.sp([(-9, -3), (-5, -9), (3, -10), (9, -4), (9, 4), (2, 9), (-6, 8)], "iron", ol=1, sh=3); c.dsp(m, [(-6, -3), (-2, -7), (2, -7), (-2, -2)], R["iron"][2])
    pr("boulder", 24, 24, bd)
    pr("feather", 28, 12, lambda c: (c.sp([(-10, 0), (-2, -4), (12, 0, 1), (-2, 4)], ("#8fa8d8", "#d4e2ff", "#ffffff"), ol=1, sh=1), c.dst(None, P(-11, 0, 8, 0), 1.2, 1.2, R["violet"][1])))
    pr("die", 24, 24, lambda c: (c.pg(P(-7, -7, 7, -7, 7, 7, -7, 7), "red", ol=1, sh=2), [c.on(None, [c.ell(x, y, 1.6)], "#ffffff") for x, y in ((-3.6, -3.6), (3.6, 3.6), (0, 0), (3.6, -3.6), (-3.6, 3.6))]))
