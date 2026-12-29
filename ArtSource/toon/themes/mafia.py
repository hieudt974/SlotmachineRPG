"""Theme 3, Nine Lives: the cats who run the casino (red, black, gold) against the rats from the sewer (teal, grey, cheese)."""
from .tkit import *
INK = "#231829"
GOLD, RED, BLACK, STEEL = "#ffc53a", "#e2364a", "#3d3650", "#c6cde0"


# ------------------------------------------------------------------ wardrobe
def suit(c, shirt=WHITE, tie=RED, y=-300, deep=150, stripe=None, lapel=None, w=66):
    """what is seen of a suit, clipped to the body: shirt, tie, lapels, pin stripes"""
    s = "".join(ln(f"M{x} -500V0", stripe, 7) for x in (-190, -142, -94, 94, 142, 190)) if stripe else ""
    lp = lapel or dark(c, .74)
    s += fl(blob([(-w - 46, y - 30, 2), (0, y + deep + 34, 6), (w + 46, y - 30, 2)]), INK) + fl(blob([(-w - 34, y - 30, 2), (0, y + deep + 18, 6), (w + 34, y - 30, 2)]), lp)
    s += fl(blob([(-w + 8, y - 30, 2), (0, y + deep - 20, 4), (w - 8, y - 30, 2)]), shirt)
    if tie: s += fl(blob([(-17, y - 30, 2), (17, y - 30, 2), (24, y + deep - 62, 4), (0, y + deep - 24, 4), (-24, y + deep - 62, 4)]), tie)
    return s + ln(f"M0 {y + deep + 30}V-30", INK, 10) + fl(el(0, y + deep + 56, 10), GOLD)


def hat_ears(f, fur, wide=False):
    """the ears come out through the hat, so a cat stays a cat"""
    if fur: f.pair("ear", lambda: f.p(blob("96,-60!10 182,-226!24 222,-20!10" if wide else "84,10!10 176,-168!24 212,10!10"), fur, fl(blob("142,-80!8 182,-176!14 204,-40!8" if wide else "132,0!8 176,-118!14 196,0!8"), "#f2a0ae")))


def fedora(f, y, c, band, k=1.0, rot=0, wide=1.0, feather=None, ears=None):
    with f.g("hat", at=(0, y), rot=rot, s=k):
        hat_ears(f, ears)
        if feather:
            f.p(blob("70,-60 150,-190 250,-236!24 236,-130 130,-20"), feather, ln("M96 -56L206 -190", dark(feather), 11))
        f.p(blob("-126,10 -134,-110 -66,-176 0,-146 66,-176 134,-110 126,10 0,30"), c, wrap(-52, 14, 50, band, INK, 0, 170))
        w = 244 * wide
        f.p(blob([(-w, -34, 30), (-110, 4, None), (0, 14, None), (110, 4, None), (w, -34, 30), (w * .84, 38, None), (90, 66, None), (0, 72, None), (-90, 66, None), (-w * .84, 38, None)]), c)


def flatcap(f, y, c, k=1.0, ears=None):
    with f.g("hat", at=(0, y), s=k):
        hat_ears(f, ears, True)
        f.p(blob("-196,-4 -190,-90 -90,-138 0,-144 90,-138 190,-90 196,-4 0,30"), c, ln("M0 -150V0M-80 -140Q-110 -60 -100 10M80 -140Q110 -60 100 10", dark(c), 11))
        f.p(blob("-150,-18!16 0,14 150,-18!16 130,44 0,66 -130,44"), dark(c, .8), sh=None)
        f.p(el(0, -146, 26, 15), c, sh=None)


def bowler(f, y, c, band, ears=None):
    with f.g("hat", at=(0, y)):
        hat_ears(f, ears)
        f.p(blob("-140,6 -132,-110 -70,-164 0,-172 70,-164 132,-110 140,6 0,24"), c, wrap(-48, 14, 46, band, INK, 0, 170))
        f.p(blob("-212,-46!24 -120,2 0,14 120,2 212,-46!24 196,30 90,58 0,64 -90,58 -196,30"), c)


def cat_tail(f, c, tip=None, side=-1, k=1.0):
    with f.g("tail", s=k, flip=side > 0):
        f.p(limb((-60, -90), (-300, -40), (-300, -290), 66, 58, 64), c, fl(el(-300, -320, 80, 70), tip) if tip else "")


def cat_ears(f, c, inner="#f2a0ae", k=1.0):
    f.pair("ear", lambda: f.p(blob("44,-88!10 118,-214!24 190,-40!10"), c, fl(blob("88,-92!8 124,-164!14 160,-66!8"), inner)))


def cat_face(f, c, iris, lid=.44, lash=False, muz=WHITE, nose="#e8687c", tilt=16, stripes=None, mouth=True):
    s = ""
    if stripes: s = ln("M0 -140V-86M-46 -140V-96M46 -140V-96", stripes, 22) + ln("M-210 16H-150M-206 58H-146M210 16H150M206 58H146", stripes, 18)
    f.p(sym("0,-132 112,-122 180,-52 190,30 134,104 52,128 0,130"), c, s)
    lazy(f, 78, -16, 54, 46, c, iris, lid, tilt, lash=lash)
    f.p([el(-32, 62, 44, 34), el(32, 62, 44, 34)], muz, sh=None, w=IN)
    f.p(blob("-24,30!8 24,30!8 0,58!8"), nose, sh=None, w=IN)


def star5(x, y, r, c):
    return fl(blob([(x + math.cos(math.radians(-90 + 36 * i)) * r * (1 if i % 2 == 0 else .48), y + math.sin(math.radians(-90 + 36 * i)) * r * (1 if i % 2 == 0 else .48), 5) for i in range(10)]), c)


# ================================================================== the family
def tony(n=1):
    """doorman: front line, bat"""
    f = Fig("tony", "Big Tony", INK); C, ST = "#f0913c", "#c9642a"
    cat_tail(f, C, ST)
    f.feet(104, 150, 82, "#3a2c3e" if n < 3 else "#e9e4ee")
    sl = {1: C, 2: WHITE, 3: BLACK}[n]
    for s in (-1, 1):
        with f.g("arm"): f.p(limb((s * 180, -300), (s * 300, -290), (s * (276 if s < 0 else 296), -200), 126, 98), sl)
    with f.g("body"):
        d = sym("0,-348 160,-342 250,-272 236,-140 160,-66 0,-50")
        if n == 1: f.p(d, WHITE, fl(blob("-300,-400 -96,-400!10 -60,-262 0,-240 60,-262 96,-400!10 300,-400 300,-330 190,-240 190,0 300,0 300,-300"), C) + fl(blob("-300,-380 -140,-360 -186,-210 -190,0 -300,0"), C) + ln("M-104 -350L-96 -60M104 -350L96 -60", "#b8433a", 24))
        elif n == 2: f.p(d, BLACK, suit(BLACK, stripe="#5b5272", y=-330, deep=190, w=74))
        else: f.p(d, "#d8303f", suit("#d8303f", shirt=BLACK, tie=GOLD, y=-330, deep=190, lapel="#a81f38", w=74))
    if n == 3:
        with f.g("fur"):
            f.p(blob("-262,-300 -236,-370 -150,-392 0,-330 150,-392 236,-370 262,-300 190,-262 90,-250 0,-214 -90,-250 -190,-262"), "#fff4e4", ln("M-196 -326q16 22 34 6M160 -330q16 22 34 6M-90 -300q16 20 32 4M56 -300q16 20 32 4", "#dcc4b0", 11))
        with f.g("chain"):
            f.line("M-84 -262Q0 -150 84 -262", INK, 44); f.line("M-84 -262Q0 -150 84 -262", GOLD, 20); f.p(el(0, -186, 40, 38), GOLD, star5(0, -186, 22, "#b8741c"), sh=None)
    with f.g("head", at=(0, -436), s=.98):
        cat_ears(f, C); cat_face(f, C, "#ffe36a", .46, stripes=ST)
        if n == 3: f.line("M96 -74L62 34", "#fff0dc", 11)
        elif n == 1: f.p(blob("30,88!8 104,70!8 108,86!8 36,104!8"), "#e2a55c", sh=None, w=IN)
    if n == 1: flatcap(f, -548, "#9a6a4a", .92, C)
    elif n == 2: bowler(f, -546, BLACK, RED, C)
    else: fedora(f, -548, BLACK, GOLD, .94, ears=C)
    W = GOLD if n == 3 else "#c98a4c"
    with f.g("weapon_bat", at=(306, -200), rot=16, s={1: .94, 2: 1.04, 3: 1.14}[n]):
        f.p(blob("-20,116!12 20,116!12 26,-60 62,-220 56,-346 0,-384 -56,-346 -62,-220 -26,-60"), W, wrap(-318, 8, 26, dark(W), W, 0, 90) if n < 3 else fl(blob("-40,-330 -22,-340 -18,-220 -34,-210"), "#fff0b0"))
        f.p(blob("-34,108!12 34,108!12 34,136!12 -34,136!12"), dark(W), sh=None)
        if n == 2:
            for x, y in ((-26, -300), (28, -262), (-24, -216)): f.p(el(x, y, 17), STEEL, sh=None, w=IN)
    with f.g("hand_L", at=(-280, -174), flip=True, s=1.3): f.fist(C)
    with f.g("hand_R", at=(306, -190), rot=16, s=1.3): f.grip(C)
    return f


def gun(f, x, y, rot, k=1.0, gold=False, flip=False):
    M, S_ = (GOLD, "#e0982a") if gold else ("#6d7595", "#4b5170"); WD = "#a5603a" if not gold else "#b8343f"
    with f.g("weapon_gun", at=(x, y), rot=rot, s=k, flip=flip):
        f.p(blob("-70,-24!8 -206,-2!16 -222,74!16 -166,78!16 -70,34!8"), WD)
        f.p(box(120, -18, 262, 12, 8), S_, sh=None); f.p(box(246, -30, 276, 24, 8), M, sh=None)
        f.p(box(-88, -40, 140, 28, 12), M); f.p(box(116, 6, 196, 42, 12), WD, sh=None)
        f.p(el(44, 58, 62), S_, fl(el(44, 58, 24), M))


def tommy(n=1):
    """gunman: rains bullets from the back row"""
    f = Fig("tommy", "Tommy Whiskers", INK); C = "#8494bd"
    J = {1: "#8a5f4a", 2: BLACK, 3: "#fff4e4"}[n]
    cat_tail(f, C, WHITE, side=1, k=.94)
    f.feet(66, 112, 86, "#3a2c3e" if n < 3 else RED)
    if n < 3:
        with f.g("arm_L"): f.p(limb((-100, -250), (-176, -220), (-116, -150), 74, 64), WHITE if n == 1 else J)
        with f.g("arm_R"): f.p(limb((100, -250), (206, -250), (150, -206), 74, 64), WHITE if n == 1 else J)
    else:
        for s in (-1, 1):
            with f.g("arm"): f.p(limb((s * 100, -250), (s * 190, -200), (s * 236, -230), 76, 64), J)
    with f.g("body"):
        f.p(sym("0,-310 104,-300 136,-190 122,-74 60,-52 0,-48"), J, suit(J, shirt=WHITE if n < 3 else RED, tie={1: None, 2: RED, 3: BLACK}[n], y=-300, deep=140, stripe="#5b5272" if n == 2 else None, lapel="#dcc9b8" if n == 3 else None, w=54))
    with f.g("head", at=(0, -404)):
        cat_ears(f, C); cat_face(f, C, "#a8f0c0", .4, muz="#e4eaf8", tilt=20)
    if n == 1: flatcap(f, -512, "#6b7a4e", .95, C)
    elif n == 2: fedora(f, -510, BLACK, RED, .98, -5, ears=C)
    else: fedora(f, -512, "#fff4e4", RED, 1.04, -5, ears=C)
    if n < 3:
        gun(f, 20, -186, -24, {1: .84, 2: 1.08}[n])
        with f.g("hand_L", at=(-46, -132), rot=-24): f.grip(C)
        with f.g("hand_R", at=(146 if n == 1 else 178, -212 if n == 1 else -224), rot=-24): f.grip(C)
    else:
        for s in (-1, 1):
            gun(f, s * 252, -300, -66 if s > 0 else 66, .92, True, s < 0)
            with f.g("hand", at=(s * 238, -214)): f.grip(C)
    return f


def card(f, a, suit_, back="#fffaf0", k=1.0, edge=None):
    with f.g("card", rot=a, s=k):
        r = suit_ in "HD"; c = RED if r else INK
        m = {"H": blob("0,-128!5 -34,-164 -36,-190 -16,-204 0,-186!3 16,-204 36,-190 34,-164"), "D": blob("0,-206!4 28,-168!4 0,-130!4 -28,-168!4"), "S": blob("0,-208!5 36,-164 18,-142 6,-150 12,-128!3 -12,-128!3 -6,-150 -18,-142 -36,-164")}[suit_]
        f.p(box(-54, -238, 54, -76, 16), back, fl(m, c) + (ln("M-40 -224H40V-90H-40Z", edge, 8) if edge else ""), sh=None)


def lady(n=1):
    """card sharp: throws sharp cards that bounce"""
    f = Fig("lady", "Lady Ace", INK); C = "#fff4ec"; D_ = {1: "#e2566a", 2: "#d42c48", 3: "#33293f"}[n]
    cat_tail(f, C, "#f0b8b4", k=.96)
    f.feet(46, 82, 50, INK if n < 3 else GOLD)
    with f.g("arm_L"): f.p(limb((-70, -260), (-180, -240), (-150, -150), 58, 50), C if n == 1 else D_)
    with f.g("arm_R"): f.p(limb((70, -260), (180, -190), (272, -206), 58, 50), C if n == 1 else D_)
    with f.g("body"):
        f.p(sym("0,-310 76,-300 92,-214 128,-130 176,-56!26 90,-34 0,-28"), D_, (wrap(-206, 10, 32, GOLD if n > 1 else BLACK, INK, 0, 160)) + (wrap(-74, 14, 60, GOLD, INK, 0, 240) if n == 3 else ""))
    if n >= 2:
        with f.g("boa"):
            b = "#fff4e4" if n == 2 else RED
            f.p([el(x, y, 46, 40) for x, y in ((-146, -262), (-84, -240), (0, -232), (84, -240), (146, -262))], b, "")
    with f.g("head", at=(0, -404)):
        cat_ears(f, C); cat_face(f, C, "#8fd8ff" if n < 3 else "#ffd84a", .42, lash=True, muz="#ffffff", tilt=8)
        f.p(blob("-22,84 -8,76 0,82 8,76 22,84 0,104"), RED, sh=None, w=IN); f.flat(el(86, 58, 8), INK)
    if n == 1:
        with f.g("bow", at=(112, -548), rot=22):
            f.p(blob("0,0 -84,-50!18 -84,50!18"), RED, sh=None); f.p(blob("0,0 84,-50!18 84,50!18"), RED, sh=None); f.p(el(0, 0, 24), RED, sh=None)
    else: fedora(f, -512, D_, GOLD if n == 3 else BLACK, 1.0, -9, 1.2 if n == 2 else 1.32, feather=WHITE if n == 2 else RED, ears=C)
    q = {1: [(-14, "H"), (22, "S")], 2: [(-34, "S"), (0, "H"), (34, "S")], 3: [(-58, "S"), (-28, "D"), (2, "S"), (32, "H"), (62, "S")]}[n]
    with f.g("weapon_cards", at=(290, -196), rot={1: 16, 2: 20, 3: 26}[n], s={1: .94, 2: .96, 3: .98}[n]):
        for a, s in q: card(f, a, s, edge=GOLD if n == 3 else None)
    with f.g("hand_L", at=(-146, -146), flip=True): f.fist(C if n == 1 else (BLACK if n == 2 else GOLD))
    with f.g("hand_R", at=(288, -214), rot=12): f.grip(C if n == 1 else (BLACK if n == 2 else GOLD))
    return f


def lucky(n=1):
    """lucky cat: pays out health and coins"""
    f = Fig("lucky", "Lucky Penny", INK); C = "#fff1dc"
    cat_tail(f, C, "#f0913c", side=1, k=.8)
    f.feet(84, 124, 66, C)
    with f.g("arm_R"): f.p(limb((130, -230), (250, -270), (232, -420), 84, 78), C)
    with f.g("body"):
        f.p(sym("0,-320 120,-300 190,-190 176,-90 90,-46 0,-42"), C, fl(blob("80,-330 230,-300 230,-190 140,-210"), "#f0913c"))
    with f.g("head", at=(0, -396)):
        f.pair("ear", lambda: f.p(blob("44,-88!10 118,-204!24 190,-40!10"), C, fl(blob("88,-92!8 124,-160!14 160,-66!8"), RED)))
        f.p(sym("0,-132 116,-122 190,-52 200,30 140,104 52,128 0,130"), C, fl(blob("-240,-140 -60,-150 -50,-80 -110,-40 -240,-40"), "#f0913c"))
        for s in (-1, 1):
            f.line(f"M{s * 82 - 42} 0Q{s * 82} -52 {s * 82 + 42} 0", w=20); f.flat(el(s * 134, 44, 26, 18), "#ffb3a6")
        f.p([el(-30, 56, 40, 30), el(30, 56, 40, 30)], "#ffffff", sh=None, w=IN); f.p(blob("-22,26!8 22,26!8 0,52!8"), "#e8687c", sh=None, w=IN)
    with f.g("collar"):
        f.p(blob("-140,-296!14 0,-256 140,-296!14 136,-256!14 0,-212 -136,-256!14"), RED, sh=None); f.p(el(0, -214, 38, 38), GOLD, ln("M-34 -210H34M0 -206V-184", INK, 10))
    with f.g("weapon_coin", at=(-190, -166), rot=-10):
        f.p(el(0, 0, 124, 128), GOLD, ln(el(0, -8, 86, 90), "#d98f22", 12) + star5(0, -8, 58, "#d98f22"))
    with f.g("hand_L", at=(-78, -128), flip=True, s=1.1): f.fist(C)
    with f.g("hand_R", at=(230, -440), s=1.15): f.fist(C)
    return f


# ================================================================== the sewer gang
RAT, PINK, TEAL, OLIVE = "#a097ad", "#f29db0", "#2f9c95", "#7d8c46"


def rat_tail(f, s=1):
    d = f"M{s * 60} -64Q{s * 200} -10 {s * 262} -80T{s * 356} -140"
    with f.g("tail"): f.line(d, INK, 62); f.line(d, PINK, 24)


def rat_face(f, c=RAT, iris="#ffe36a", ears=True, lid=.36):
    if ears: f.pair("ear", lambda: f.p(el(152, -84, 78, 74), c, fl(el(152, -78, 46, 43), PINK)))
    f.p(sym("0,-126 106,-114 158,-36 140,48 70,116 0,130"), c)
    lazy(f, 68, -26, 50, 44, c, iris, lid, 20)
    f.tooth(-19, 92, 36, 70); f.tooth(19, 92, 36, 70)
    f.p(sym("0,14 44,24 74,66 44,96 0,100"), "#d5cddc", sh=None); f.p(el(0, 30, 32, 24), PINK, sh=None, w=IN)


def pipe_rat():
    """street thug"""
    f = Fig("pipe_rat", "Pipe Rat", INK); rat_tail(f, -1); f.feet(68, 112, 72, "#4a3a4e")
    with f.g("arm_L"): f.p(limb((-96, -230), (-190, -220), (-206, -160), 66, 58), RAT)
    with f.g("arm_R"): f.p(limb((96, -230), (180, -200), (236, -250), 66, 58), RAT)
    with f.g("body"): f.p(sym("0,-300 100,-286 134,-180 120,-74 60,-52 0,-48"), WHITE, "".join(wrap(y, 10, 26, TEAL, TEAL, 0, 180) for y in (-250, -186, -122, -58)))
    with f.g("head", at=(0, -372)): rat_face(f)
    flatcap(f, -466, OLIVE, .84)
    with f.g("weapon_wrench", at=(252, -240), rot=18):
        f.p(box(-24, -200, 24, 110, 14), "#d9574a"); f.p(blob("-40,-190!10 40,-190!10 44,-236!10 92,-250!12 92,-320!16 20,-330!16 -10,-290 -50,-300!12 -64,-240!12"), STEEL)
        f.flat(blob("30,-300!6 96,-296!4 96,-272!4 34,-268!6"), INK)
    with f.g("hand_L", at=(-208, -148), flip=True): f.fist(RAT)
    with f.g("hand_R", at=(250, -236), rot=18): f.grip(RAT)
    return f


def racer_rat():
    """getaway driver without a car: tire for a shield, race flag for a spear"""
    f = Fig("racer_rat", "Skid Rat", INK); rat_tail(f, 1); f.feet(68, 112, 72, "#4a3a4e"); C = "#b48d74"
    with f.g("arm_R"): f.p(limb((96, -230), (190, -190), (236, -230), 72, 62), "#5b4a63")
    with f.g("body"): f.p(sym("0,-300 104,-286 138,-180 122,-74 60,-52 0,-48"), "#5b4a63", ln("M0 -320V-40", "#c9c2d2", 12) + fl(box(30, -230, 100, -204, 4), GOLD))
    with f.g("head", at=(0, -372)): rat_face(f, C, lid=.3)
    with f.g("helmet", at=(0, -372)):
        f.p(blob("-164,-40!14 -168,-130 -96,-206 0,-220 96,-206 168,-130 164,-40!14 0,-84"), TEAL, fl(blob("-34,-240 34,-240 38,-60 -38,-60"), WHITE))
        f.p(blob("-150,-120!24 -20,-138 0,-122 20,-138 150,-120!24 140,-66!24 30,-70 0,-88 -30,-70 -140,-66!24"), "#ffb648", ln("M-104 -110l24 24M56 -116l24 24", "#fff0c0", 11), sh=None)
    with f.g("weapon_flag", at=(260, -220), rot=8):
        f.p(box(-13, -390, 13, 120, 8), "#a5603a", sh=None)
        f.p(blob("14,-380!6 80,-398 150,-372!8 146,-264!8 80,-290 14,-272!6"), WHITE, "".join(fl(box(14 + 46 * i, -410 + 46 * j, 60 + 46 * i, -364 + 46 * j, 1), INK) for i in range(3) for j in range(4) if (i + j) % 2 == 0), sh=None)
    with f.g("hand_R", at=(256, -222), rot=8): f.grip(C)
    with f.g("shield_tire", at=(-168, -156)):
        f.p(el(0, 0, 128, 134), "#4a4458", ln(el(0, -6, 100, 105), "#6b6480", 11), sh=(0, -12)); f.p(el(0, 0, 58, 62), STEEL, fl(el(0, 2, 20), INK), sh=None)
    return f


def safe_rat():
    """stole the safe, could not open it, wears it now"""
    f = Fig("safe_rat", "Safe Keeper", INK); C = "#8d8aa6"; f.feet(110, 128, 70, "#4a3a4e")
    for s in (-1, 1):
        with f.g("arm"): f.p(limb((s * 180, -260), (s * 276, -240), (s * 262, -170), 76, 66), C)
    with f.g("head", at=(0, -432)): rat_face(f, C, lid=.4)
    with f.g("safe"):
        f.p(box(-214, -366, 214, -60, 34), "#5f86a8"); f.p(box(-166, -322, 166, -104, 22), "#84abc9", sh=None, w=IN)
        f.p(el(-40, -214, 66), STEEL, "".join(ln(f"M{-40 + math.cos(a) * 44:.0f} {-214 + math.sin(a) * 44:.0f}L{-40 + math.cos(a) * 58:.0f} {-214 + math.sin(a) * 58:.0f}", INK, 9) for a in [i * math.pi / 4 for i in range(8)]) + fl(el(-40, -214, 24), "#7a83a3"), sh=None)
        f.p(box(72, -256, 100, -166, 12), GOLD, sh=None, w=IN)
        for x, y in ((-190, -340), (190, -340), (-190, -88), (190, -88)): f.flat(el(x, y, 10), INK)
    for s in (-1, 1):
        with f.g("hand", at=(s * 262, -156), flip=s < 0, s=1.12): f.fist(C)
    return f


def cheese():
    """boss: owns every sewer and one suit"""
    f = Fig("cheese", "The Big Cheese", INK); Y, YD = "#ffcb3d", "#e39a24"; C = "#8f86a2"
    holes = lambda q: "".join(fl(el(*e), YD) for e in q)
    d = "M150 -70Q330 10 400 -80T500 -130"
    with f.g("tail"): f.line(d, INK, 80); f.line(d, PINK, 40)
    f.feet(120, 160, 80, "#5a2f6e")
    with f.g("arm_L"): f.p(limb((-220, -380), (-370, -350), (-330, -220), 140, 112), Y, holes([(-330, -330, 26, 24)]))
    with f.g("arm_R"): f.p(limb((220, -380), (360, -340), (340, -240), 140, 112), Y, holes([(330, -340, 26, 24)]))
    with f.g("body"):
        f.p(sym("0,-470 190,-456 290,-340 292,-190 210,-76 100,-52 0,-48"), Y, holes([(-210, -230, 38, 34), (-150, -120, 24, 22), (220, -170, 34, 30), (150, -270, 22, 20), (-240, -330, 24, 22)]) + suit(Y, shirt="#7a4bb0", tie=TEAL, y=-430, deep=230, lapel=YD, w=96))
    with f.g("head", at=(0, -560), s=1.34):
        f.pair("ear", lambda: f.p(el(152, -66, 70, 66), C, fl(el(152, -60, 40, 38), PINK)))
        f.p(sym("0,-126 106,-114 160,-36 190,50!50 110,130 0,144"), C)
        lazy(f, 68, -26, 50, 42, C, "#ffe36a", .44, 22)
        f.tooth(-21, 88, 40, 76, GOLD); f.tooth(21, 88, 40, 76)
        f.p(sym("0,14 46,24 84,66 50,96 0,100"), "#d5cddc", sh=None); f.p(el(0, 30, 34, 26), PINK, sh=None, w=IN)
    with f.g("hat", at=(0, -686), rot=-5):
        f.p(blob("-214,10!18 -190,-90!18 60,-196!22 206,-110!18 214,10!18 0,44"), Y, fl(blob("-240,-86 0,-52 240,-100 240,-240 -240,-240"), "#ffe07a") + holes([(-110, -10, 30, 26), (30, 6, 22, 18), (130, -40, 32, 30)]))
        f.p(blob("-214,-10!14 0,24 214,-10!14 214,26!14 0,64 -214,26!14"), "#7a4bb0", sh=None)
    with f.g("weapon_cane", at=(350, -230), rot=8):
        f.p(box(-20, -210, 20, 206, 10), "#5a2f6e", sh=None); f.p(box(-30, -236, 30, -196, 10), GOLD, sh=None)
        f.p(blob("-104,-240!16 -84,-324!16 60,-392!20 110,-318!16 104,-240!16"), Y, holes([(-36, -276, 20, 17), (50, -290, 23, 20)]))
    with f.g("hand_L", at=(-326, -186), flip=True, s=1.5): f.fist(C)
    with f.g("hand_R", at=(350, -216), rot=8, s=1.5): f.grip(C)
    return f


HEROES = [(tony, "Big Tony", 3), (tommy, "Tommy Whiskers", 3), (lady, "Lady Ace", 3), (lucky, "Lucky Penny", 1)]
FOES = [(pipe_rat, "Pipe Rat"), (racer_rat, "Skid Rat"), (safe_rat, "Safe Keeper"), (cheese, "The Big Cheese")]
