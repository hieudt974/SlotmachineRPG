"""Theme 1, Mad Garden: a mad scientist's crossbreeds (plant x animal) against the zombies that walk over his lawn."""
from .tkit import *
INK = "#2c1e2e"


# ================================================================== heroes
def sharkmelon(n=1):
    """watermelon x shark: front line, bites"""
    f = Fig("sharkmelon", "Sharkmelon", INK)
    B, D, FIN, SHOE = {1: ("#62bb4e", "#33883f", "#46a045", "#3f8fe8"), 2: ("#4fae4c", "#24713a", "#3a9243", "#e8433f"), 3: ("#2f8f55", "#125238", "#22784a", "#ffc53a")}[n]
    f.o.append('<g transform="translate(0 -62)">')
    with f.g("tail"):
        f.p(blob("-150,-110 -260,-140 -350,-272!26 -334,-160 -392,-70!26 -280,-70 -180,-60"), FIN)
    with f.g("fin"):
        if n == 3:
            f.p(blob("-150,-400 -190,-520!22 -60,-470 40,-440"), "#ffc53a"); f.p(blob("150,-400 236,-500!22 60,-470 -40,-440"), "#ffc53a")
        k = {1: 0, 2: 34, 3: 70}[n]
        f.p(blob([(-96, -430, None), (-50, -548 - k, None), (84, -640 - k, 26), (70, -540 - k * .6, None), (116, -430, None)]), FIN)
    f.o.append("</g>")
    shoes(f, 88, 146, 78, SHOE, leg=46, legc=FIN)
    f.o.append('<g transform="translate(0 -62)">')
    f.pair("arm", lambda: f.p(blob("176,-280 286,-256 352,-140!28 262,-130 186,-160"), FIN))
    if n == 3:
        f.pair("pad", lambda: f.p(blob("150,-330!14 196,-352 220,-440!18 262,-344 318,-352!18 296,-270 250,-226!14 190,-250"), "#ffc53a"))
    with f.g("body"):
        st = "".join(ln(d, D, w) for d, w in (("M0 -500Q-14 -450 0 -420", 40), ("M-84 -480Q-120 -400 -92 -330T-104 -190T-84 -30", 34), ("M84 -480Q120 -400 92 -330T104 -190T84 -30", 34), ("M-196 -400Q-214 -300 -186 -230T-176 -90", 30), ("M196 -400Q214 -300 186 -230T176 -90", 30)))
        f.p(sym("0,-486 136,-458 222,-340 234,-210 176,-92 80,-46 0,-42"), B, st)
        if n == 2:
            pass
    if n >= 2:
        with f.g("band"):
            c = "#e8433f" if n == 2 else "#ffc53a"
            if n == 2:
                f.p(blob("190,-420!10 280,-470 344,-440!18 306,-410 340,-360!18 250,-366 196,-380!10"), c)
                f.p(blob("-196,-410!10 -90,-446 0,-456 90,-446 196,-410!10 212,-366!10 100,-396 0,-404 -100,-396 -212,-366!10"), c, sh=None)
            else:
                with f.g("crown", at=(0, -420)):
                    f.crown(230, 120, back=False)
    w = {1: 1, 2: 1.1, 3: 1.16}[n]
    with f.g("jaw", at=(0, -196), s=w):
        f.p(blob("-172,-76!26 0,-98 172,-76!26 146,52 0,104 -146,52"), "#e4f5b4", sh=None)
        f.p(blob("-138,-56!18 0,-72 138,-56!18 112,36 0,74 -112,36"), "#f0484f", fl(blob("-120,60 0,-6 120,60 60,140 -60,140"), "#ff7d78") + "".join(fl(el(x, y, 9, 13), INK) for x, y in ((-52, 14), (0, -2), (52, 14))), sh=None, w=IN)
        for x in (-98, -34, 34, 98):
            f.tooth(x, -72, 52, 60 if n < 3 or abs(x) < 50 else 82, "#ffd34a" if n == 3 and x == 98 else WHITE)
        for x in (-62, 0, 62):
            f.tooth(x, 78 - abs(x) * .28, 44, -46, WHITE)
    f.eyes(90, -346, 120, 84, tilt=.5, c="#8ff3ff" if n == 3 else EYE)
    f.o.append("</g>")
    return f


def corncluck(n=1):
    """corn x chicken: shoots popcorn"""
    f = Fig("corncluck", "Corncluck", INK)
    Y, HU, RD = "#ffd040", "#6cba49", "#e8403c"
    gold = n == 3
    if n == 3:
        with f.g("afro"):
            f.p([el(x, y, r) for x, y, r in ((-170, -470, 88), (170, -470, 88), (-196, -350, 76), (196, -350, 76), (-110, -590, 92), (110, -590, 92), (0, -640, 96), (0, -480, 170))], "#fff3d2", "".join(ln(f"M{x} {y}q14 -26 34 -4", "#ffc93e", 12) for x, y in ((-196, -480), (150, -500), (-130, -610), (90, -630), (-214, -350), (180, -360))))
    f.pair("wing_back", lambda: f.p(blob("90,-90 190,-116 270,-220 292,-352!16 200,-306 120,-220"), "#4f9e3e"))
    for side, flip in (("L", True), ("R", False)):
        yy = -12 if side == "R" else 0
        with f.g(f"foot_{side}", flip=flip):
            d = f"M58 -110V{yy - 28}M58 {yy - 34}L14 {yy - 8}M58 {yy - 34}L62 {yy - 2}M58 {yy - 34}L108 {yy - 10}"
            f.line(d, INK, 58); f.line(d, "#ff9330", 24)
    if n != 2:
        with f.g("comb"):
            f.p(blob(lobes(0, -540 if n == 1 else -590, [(22, 110), (72, 160), (122, 150), (166, 105)] if n == 1 else [(20, 150), (58, 220), (100, 260), (142, 210)], 62 if n == 1 else 76)), RD)
    with f.g("body"):
        u = "".join(ln(f"M{-170} {y}Q0 {y + 34} 170 {y}", "#efae2c", 10) for y in range(-560, -100, 50)) + "".join(ln(f"M{x * .5} -580Q{x * 1.25} -330 {x * .8} -60", "#efae2c", 10) for x in (-126, -84, -42, 0, 42, 84, 126))
        f.p(sym("0,-568 92,-540 144,-420 158,-240 120,-90 0,-58"), Y, u)
    with f.g("husk"):
        f.p(blob("-176,-262!16 -70,-206 0,-128 70,-206 176,-262!16 172,-130 100,-62 0,-44 -100,-62 -172,-130"), HU, ln("M-130 -200Q-110 -130 -60 -80M130 -200Q110 -130 60 -80", "#4f9e3e", 11))
    if n == 2:
        with f.g("bucket"):
            for x, y in ((-96, -700), (-34, -738), (34, -738), (96, -700), (0, -690)):
                puff(f, x, y, 52)
            f.p(blob("-164,-696!14 0,-668 164,-696!14 134,-506!14 0,-476 -134,-506!14"), WHITE, "".join(fl(blob([(x - 24, -720, 2), (x + 24, -720, 2), (x * .82 + 20, -460, 2), (x * .82 - 20, -460, 2)]), RD) for x in (-124, -42, 42, 124)))
    with f.g("face"):
        f.p([el(-24, -300, 25, 38), el(24, -300, 25, 38)], RD, sh=None)
        f.p(blob("0,-410 62,-374 74,-342!16 0,-292!16 -74,-342!16 -62,-374"), "#ff9330")
        f.line("M-54 -346Q0 -328 54 -346")
        if n == 3:
            f.p(blob("-166,-458!16 -14,-446 0,-438 14,-446 166,-458!16 150,-372 90,-352 26,-386 0,-408 -26,-386 -90,-352 -150,-372"), "#2b2540", ln("M-120 -430L-92 -386M44 -426L72 -382", "#8b86c9", 16), sh=None)
        else:
            f.eyes(70, -420, 104, 80, tilt=.5)

    def blaster(x, y, rot, s=1.0):
        with f.g("weapon_blaster", at=(x, y), rot=rot, s=s):
            for a, b in ((-40, -262), (30, -276), (0, -236)):
                puff(f, a, b, 40)
            f.p(blob("-42,90!16 42,90!16 48,-120 84,-232!12 0,-212 -84,-232!12 -48,-120"), "#ffc53a" if gold else WHITE, "".join(wrap(q, 6, 40, RD, INK, 0, 160) for q in (-160, -60, 40)))
    if n == 3:
        blaster(-232, -210, -20, .96)
        with f.g("arm_L"):
            f.p(limb((-120, -210), (-170, -170), (-226, -196), 60, 54), HU)
        with f.g("hand_L", at=(-232, -196), rot=-20): f.grip(HU)
    else:
        with f.g("arm_L"):
            f.p(limb((-126, -220), (-196, -200), (-200, -140), 60, 54), HU)
        with f.g("hand_L", at=(-202, -130)): f.fist(HU)
    k = {1: .92, 2: 1.12, 3: .96}[n]
    blaster(232, -210, 20, k)
    with f.g("arm_R"):
        f.p(limb((120, -210), (170, -170), (226, -196), 60, 54), HU)
    with f.g("hand_R", at=(232, -196), rot=20): f.grip(HU)
    return f


def skunion(n=1):
    """onion x skunk: gas over an area, everybody cries"""
    f = Fig("skunion", "Skunion", INK)
    B, D = {1: ("#c07ad8", "#9a55b8"), 2: ("#a95fce", "#8440a8"), 3: ("#8a45bd", "#652b94")}[n]
    T = "#46305e"; G = "#a6e04a"
    def tail(k=1, flip=False):
        with f.g("tail", s=k, flip=flip):
            f.p([blob("-30,-50 -190,-24 -330,-90 -390,-220 -372,-380 -300,-400 -230,-330 -200,-220 -80,-170"), el(-330, -410, 96, 88), el(-250, -480, 104, 88), el(-170, -430, 62, 56), el(-372, -300, 62, 74)], T,
                fl(blob("-80,-70 -220,-80 -318,-180 -336,-330 -300,-440 -220,-500 -150,-470 -170,-420 -232,-410 -262,-330 -240,-210 -160,-130"), "#fff4e4"))
    tail({1: .84, 2: 1.06, 3: 1.08}[n])
    if n == 3:
        tail(1.08, True)
    f.feet(82, 118, 68, T)
    f.pair("ear", lambda: f.p(el(142, -372, 48, 46), T, fl(el(142, -366, 22, 20), "#e58fc0")))
    with f.g("sprout"):
        f.p(blob("-10,-440 -40,-560 -130,-620!18 -60,-640 10,-560 40,-470"), "#7cc44e"); f.p(blob("-20,-450 0,-600 70,-690!18 80,-580 40,-450"), "#93d65a")
    with f.g("body"):
        ar = "".join(ln(d, D, 13) for d in ("M-60 -430Q-190 -300 -150 -60", "M60 -430Q190 -300 150 -60", "M-34 -150Q-60 -100 -44 -40", "M34 -150Q60 -100 44 -40"))
        f.p(sym("0,-506!30 44,-448 150,-380 222,-246 190,-110 90,-48 0,-42"), B, ar + fl(blob("0,-560 40,-440 34,-330 0,-262!14 -34,-330 -40,-440"), "#fff4e4"))
    f.eyes(88, -268, 118, 86, tilt=.46, c="#c8ff5a" if n == 3 else EYE)
    if n == 3:
        with f.g("mask"):
            f.p(blob("-210,-262!10 -90,-214 90,-214 210,-262!10 214,-226!10 100,-160 -100,-160 -214,-226!10"), T, sh=None)
            f.p(sym("0,-232 62,-216 84,-150 50,-104 0,-96"), "#6d7390")
            for s in (-1, 1):
                f.p(el(s * 96, -130, 44, 44), G, fl(el(s * 96, -130, 20), "#5f9a2a"), sh=None)
    else:
        with f.g("muzzle"):
            f.p(sym("0,-222 56,-206 70,-166 34,-138 0,-134"), "#fff4e4")
            f.p(el(0, -206, 30, 21), INK, w=0, sh=None)
            f.line("M-22 -160Q0 -146 22 -160")
        if n == 1:
            with f.g("peg", at=(0, -210), rot=8):
                f.p(box(-26, -78, -3, 42, 8), "#e2a55c", sh=None, w=IN); f.p(box(3, -78, 26, 42, 8), "#e2a55c", sh=None, w=IN); f.line("M-22 -14H22", "#8c93ad", 15)
    if n == 2:
        with f.g("goggles"):
            f.p(blob("-206,-372!10 0,-398 206,-372!10 204,-340!10 0,-362 -204,-340!10"), "#6b4030", sh=None)
            for s in (-1, 1):
                f.p(el(s * 66, -366, 56, 50), "#ffc53a", sh=None); f.p(el(s * 66, -366, 34, 30), "#8fe4ef", ln(f"M{s * 66 - 16} -372l14 -12", WHITE, 9), sh=None, w=IN)
    with f.g("arm_L"):
        f.p(limb((-176, -200), (-236, -190), (-240, -140), 60, 54), T)
    with f.g("hand_L", at=(-242, -130)): f.fist(T)
    with f.g("arm_R"):
        f.p(limb((176, -200), (226, -180), (258, -206), 60, 54), T)
    with f.g("weapon_spray", at=(268, -214), rot=12, s={1: .9, 2: 1.12, 3: 1.24}[n]):
        f.p(blob("-46,-96!14 -20,-120 20,-120 46,-96!14 66,40 40,84!18 -40,84!18 -66,40"), G, fl(el(0, 90, 90, 74), "#7fbf35") + fl(el(-14, -30, 12), "#e4ff9c") + fl(el(18, -60, 8), "#e4ff9c"), sh=None)
        f.p(box(-26, -152, 26, -112, 8), "#8c93ad", sh=None)
        f.p(blob("-70,-206!14 40,-206!14 50,-160!10 -40,-150!10 -80,-170!10"), "#e8433f" if n < 3 else "#ffc53a", sh=None)
    with f.g("hand_R", at=(262, -186), rot=12): f.grip(T)
    return f


def broccolamb(n=1):
    """broccoli x lamb: waters its friends back to life"""
    f = Fig("broccolamb", "Broccolamb", INK)
    G, ST = "#4ca64a", "#c5e58c"
    f.feet(70, 104, 80, "#5a4152")
    with f.g("arm_L"):
        f.p(limb((-110, -190), (-190, -180), (-204, -130), 62, 54), ST)
    with f.g("body"):
        f.p(sym("0,-300 110,-280 140,-150 120,-70 0,-48"), ST, ln("M-60 -170V-90M60 -170V-90", "#9cc766", 12))
    with f.g("wool"):
        f.p([el(*q) for q in ((0, -520, 120), (-118, -500, 92), (118, -500, 92), (-186, -400, 78), (186, -400, 78), (-168, -300, 62), (168, -300, 62), (0, -400, 180))], G, "".join(fl(el(*q), "#6cc257") for q in ((-20, -580, 60, 34), (-130, -540, 44, 26), (100, -550, 44, 26), (-206, -430, 32, 20), (176, -440, 32, 20))))
    f.pair("ear", lambda: f.p(blob("112,-356 200,-376 268,-320!24 190,-286 116,-300"), "#6d5063", fl(blob("140,-340 200,-348 236,-318 190,-302 140,-312"), "#e8a0b4")))
    with f.g("face"):
        f.p(sym("0,-446 86,-430 134,-350 112,-250 50,-206 0,-200"), "#6d5063")
        for s in (-1, 1):
            f.p(el(s * 58, -340, 38, 36), WHITE, fl(el(s * 58 - 4, -328, 12), INK) + fl(box(s * 58 - 60, -400, s * 58 + 60, -346, 2), "#6d5063") + ln(f"M{s * 58 - 60} -346H{s * 58 + 60}", INK, 11), sh=None, w=IN)
        f.p(sym("0,-292 46,-280 52,-240 0,-218"), "#8a6a7d", sh=None, w=0); f.line("M-16 -270L0 -256L16 -270M0 -256V-238", w=11)
    with f.g("arm_R"): f.p(limb((112, -200), (190, -180), (262, -230), 58, 52), ST)
    with f.g("weapon_can", at=(272, -106), rot=-6, s=.94):
        f.p(blob("66,0!10 156,-104!10 184,-86!10 92,60!10"), "#3f8fe8"); f.p(blob("140,-134!10 218,-78!10 202,-54!10 122,-110!10"), "#ffc53a", sh=None)
        f.line("M-62 -60Q0 -210 62 -60", INK, 56); f.line("M-62 -60Q0 -210 62 -60", "#3f8fe8", 22)
        f.p(blob("-86,-66!12 86,-66!12 78,76!16 0,92 -78,76!16"), "#5aa9f5", wrap(20, 8, 26, "#ffc53a", INK, 0, 160))
    with f.g("hand_R", at=(266, -236)): f.grip(ST)
    with f.g("hand_L", at=(-206, -118)): f.fist(ST)
    return f


# ================================================================== zombies
def arms_out(f, y, c, sl=None, reach=70):
    """The zombie walk: both arms hang forward, hands limp."""
    for s in (-1, 1):
        with f.g(f"arm_{'L' if s < 0 else 'R'}"):
            f.p(limb((s * 100, y), (s * 190, y - 16), (s * 214, y + reach), 66, 56), sl or c)
        with f.g(f"hand_{'L' if s < 0 else 'R'}", at=(s * 216, y + reach + 8), rot=s * -10, flip=s < 0):
            f.fist(c)


def gnombie():
    """garden gnome that came back: comes in swarms"""
    f = Fig("gnombie", "Gnombie", INK); SK = "#8cc3a5"
    f.feet(70, 116, 70, "#6b4a3a")
    arms_out(f, -190, SK, "#4a6fb5", 60)
    with f.g("body"):
        f.p(sym("0,-280 110,-260 150,-130 120,-60 0,-44"), "#4a6fb5", wrap(-120, 12, 36, "#6b4a3a", INK, 0, 170))
    f.pair("ear", lambda: f.p(blob("120,-330 200,-376!20 190,-290 130,-270"), SK))
    with f.g("head"):
        f.p(sym("0,-420 120,-400 160,-310 110,-220 0,-200"), SK)
        ball_eye(f, -60, -324, 50, 8, 8); ball_eye(f, 62, -320, 38, -6, 4)
    with f.g("beard"):
        f.p(blob("-160,-290!14 -70,-250 0,-262 70,-250 160,-290!14 150,-190 84,-140 30,-96!20 0,-130 -40,-84!20 -90,-140 -150,-190"), "#e9e6da")
        f.p(blob("-46,-226 0,-240 46,-226 34,-190 -34,-190"), "#5a2634", sh=None, w=IN); f.tooth(-16, -234, 24, 26)
        f.p(el(0, -270, 34, 28), "#6ba888", sh=None, w=IN)
    with f.g("hat"):
        f.p(blob("-184,-366!22 -110,-500 -60,-640 60,-720!30 70,-640 40,-600!14 110,-500 184,-366!22 0,-410"), "#d9473f", fl(box(18, -500, 74, -444, 6), "#f0c05a") + ln("M26 -506l-14 -10M80 -470l16 0M44 -438l0 16", INK, 9))
    return f


def snoozer():
    """sleepwalker: still has the pillow, hits with it"""
    f = Fig("snoozer", "Snoozer", INK); SK = "#a4cb6c"; PJ = "#7cc4e8"
    stripes = lambda: "".join(ln(f"M{x} -420V0", "#fff8ea", 20) for x in (-120, -60, 0, 60, 120))
    f.feet(76, 128, 74, "#e88fb4")
    with f.g("arm_L"): f.p(limb((-110, -230), (-200, -240), (-222, -170), 74, 64), PJ)
    with f.g("arm_R"): f.p(limb((110, -230), (200, -210), (250, -260), 74, 64), PJ)
    with f.g("body"):
        f.p(sym("0,-320 110,-300 152,-180 140,-76 60,-52 0,-48"), PJ, stripes())
    f.pair("ear", lambda: f.p(el(176, -390, 40, 44), SK))
    with f.g("head"):
        f.p(sym("0,-530 130,-510 186,-400 160,-290 80,-236 0,-228"), SK, fl(blob("60,-520 110,-540 160,-470 110,-440"), "#86ad50"))
        ball_eye(f, -72, -380, 58, 6, 14, lid=.46, fur=SK); ball_eye(f, 76, -376, 50, -8, 8, lid=.3, fur=SK)
        f.p(blob("-86,-300!14 0,-316 86,-300!14 70,-254 0,-240 -70,-254"), "#5a2634", sh=None, w=IN); f.tooth(-44, -308, 32, 34); f.tooth(34, -308, 28, 28)
        f.p(blob("44,-262 74,-262 76,-200 60,-180 44,-200"), "#a8e8f0", sh=None, w=IN)
    with f.g("hat", at=(0, 0), flip=True):
        f.p(blob("-190,-440!20 -150,-560 0,-630 150,-610 250,-520 286,-410 240,-400 200,-460 170,-480 190,-440!20 0,-486"), "#4f7fd0", ln("M-70 -640L-90 -440M40 -640L50 -440M150 -640L150 -480", "#fff8ea", 20))
        f.p(blob("-206,-474!18 0,-524 206,-474!18 204,-420!18 0,-466 -204,-420!18"), "#fff8ea")
        f.p(el(262, -384, 46, 44), "#fff8ea")
    with f.g("weapon_pillow", at=(276, -300), rot=14):
        f.p(blob("-130,-290!30 0,-262 130,-290!30 106,-150 130,-10!30 0,-36 -130,-10!30 -106,-150"), "#fff3f6", ln("M-60 -220q20 30 50 20M40 -100q20 20 44 6", "#e7bccb", 12))
    with f.g("hand_L", at=(-224, -160), flip=True): f.fist(SK)
    with f.g("hand_R", at=(262, -278)): f.grip(SK)
    return f


def postie():
    """undead postman: throws the morning paper"""
    f = Fig("postie", "Dead Letter", INK); SK = "#7fb7b4"; U = "#e08a3c"
    f.feet(74, 122, 74, "#4a3a4e")
    with f.g("arm_L"): f.p(limb((-110, -230), (-200, -230), (-218, -160), 72, 62), U)
    with f.g("arm_R"): f.p(limb((110, -230), (200, -210), (246, -270), 72, 62), U)
    with f.g("body"):
        f.p(sym("0,-320 110,-300 146,-180 136,-76 60,-52 0,-48"), U, ln("M-150 -330L130 -110", "#6b4030", 34))
    with f.g("bag"):
        f.p(blob("40,-170!14 190,-190!14 206,-64!18 50,-46!18"), "#8a5236"); f.p(blob("34,-176!12 196,-196!12 176,-122 56,-112"), "#a9683f", sh=None); f.p(box(64, -214, 130, -178, 6), WHITE, sh=None, w=IN)
    f.pair("ear", lambda: f.p(el(176, -380, 38, 42), SK))
    with f.g("head"):
        f.p(sym("0,-520 130,-500 184,-390 160,-290 90,-232 0,-224"), SK)
        ball_eye(f, -72, -384, 44, 10, 2); ball_eye(f, 74, -386, 60, -10, 10)
        f.p(blob("-84,-284!12 0,-300 84,-284!12 70,-246 0,-238 -70,-246"), WHITE, ln("M-42 -310V-230M0 -310V-230M42 -310V-230", INK, 10), sh=None, w=IN)
    with f.g("hat", at=(0, -46)):
        f.p(blob("-206,-540!30 -120,-624 0,-644 120,-624 206,-540!30 186,-470 -186,-470"), "#3f5f9e")
        f.p(blob("-190,-490!12 0,-520 190,-490!12 200,-440!20 90,-408 -90,-408 -200,-440!20"), "#2c4373", sh=None)
        f.p(blob("-44,-590!8 44,-590!8 44,-530!8 -44,-530!8"), "#ffc53a", ln("M-40 -586L0 -554L40 -586", INK, 9), sh=None, w=IN)
    with f.g("weapon_paper", at=(258, -290), rot=24):
        f.p(box(-62, -230, 62, 96, 24), "#f4eedd", ln("M-34 -168H-2M-34 -132H-2M-34 -96H-2M24 -168H36M24 -132H36M24 -96H36", "#8f8a95", 13))
        f.p(el(0, -226, 62, 30), "#fffaf0", ln("M-30 -228Q0 -248 30 -228Q20 -208 -6 -216", "#8f8a95", 10), sh=None); f.p(box(-68, 20, 68, 56, 8), "#e8433f", sh=None, w=IN)
    with f.g("hand_L", at=(-220, -150), flip=True): f.fist(SK)
    with f.g("hand_R", at=(256, -284), rot=22): f.grip(SK)
    return f


def mower():
    """boss: the neighbour nobody liked, and his lawn mower"""
    f = Fig("mower", "Old Mowtimer", INK); SK = "#9a8cc4"; O = "#4a72b8"
    f.feet(120, 170, 90, "#5d3f3a")
    for s in (-1, 1):
        with f.g("arm"):
            f.p(limb((s * 190, -430), (s * 320, -400), (s * 250 if s < 0 else 326, -240), 128, 104), SK)
    with f.g("body"):
        f.p(sym("0,-500 170,-486 262,-390 280,-220 220,-90 110,-56 0,-52"), WHITE, fl(blob("-150,-520!8 -96,-520!8 -86,-350!20 86,-350!20 96,-520!8 150,-520!8 170,-330 330,-280 330,0 -330,0 -330,-280 -170,-330"), O) + fl(el(-210, -330, 26, 18), "#b7a36a"))
        for s in (-1, 1):
            f.p(el(s * 116, -350, 23), "#ffc53a", sh=None, w=IN)
    f.pair("ear", lambda: f.p(el(176, -560, 44, 48), SK))
    with f.g("head"):
        f.p(sym("0,-700 126,-684 180,-590 214,-480!40 150,-408 0,-390"), SK, fl(el(-120, -470, 26, 18), "#8375ae"))
        ball_eye(f, -72, -572, 46, 8, 8, lid=.3, fur=SK); ball_eye(f, 76, -572, 60, -8, 8, lid=.24, fur=SK)
        f.p(blob("-140,-478!18 0,-500 140,-478!18 116,-430 0,-420 -116,-430"), "#5a2634", sh=None, w=IN)
        f.tooth(-88, -442, 46, -62); f.tooth(88, -442, 46, -62); f.tooth(-22, -494, 36, 34)
    with f.g("cap"):
        f.p(blob("-186,-634!20 -160,-760 0,-810 160,-760 186,-634!20 0,-676"), "#d9473f", fl(blob("-84,-840 84,-840 74,-650 -74,-650"), WHITE))
        f.p(blob("-150,-656!16 0,-700 150,-656!16 196,-606!24 0,-634 -196,-606!24"), "#b5343a", sh=None)
        f.p(blob("0,-716!6 -34,-750 0,-790 34,-750"), "#5cb544", sh=None, w=IN)
    with f.g("weapon_mower", at=(330, -300), rot=14):
        for q in (-34, 34):
            f.line(f"M{q} 110L{q * 1.9} -220", INK, 58); f.line(f"M{q} 110L{q * 1.9} -220", "#a8afc6", 22)
        f.line("M-34 110H34", INK, 58); f.line("M-34 110H34", "#a8afc6", 22)
        f.p(blob(cog(0, -400, [(14 + i * 21.7, 176) for i in range(8)], 130, 10, 8, .74)), "#dfe5f0", sh=None)
        for q in (-1, 1):
            f.p(el(q * 190, -250, 40, 66), "#3c3550", fl(el(q * 190, -250, 16, 28), "#ffc53a"), sh=None); f.p(el(q * 186, -386, 34, 56), "#3c3550", fl(el(q * 186, -386, 13, 24), "#ffc53a"), sh=None)
        f.p(blob("-176,-430!26 0,-456 176,-430!26 170,-220!34 0,-190 -170,-220!34"), "#e8433f", wrap(-250, 8, 24, "#ffc53a", INK, 0, 230))
        f.p(blob("-84,-404!18 84,-404!18 84,-296!18 -84,-296!18"), "#5b6480", ln("M-46 -372H46M-46 -346H46M-46 -320H46", "#8c93ad", 11))
    for q in (-1, 1):
        with f.g("hand", at=(-250, -216) if q < 0 else (330, -250), s=1.55, flip=q < 0): f.grip(SK)
    return f


def doctor():
    """the player: stands behind the fence and shouts"""
    f = Fig("doctor", "Dr. Sprout", INK); SK = "#ffc994"
    f.feet(64, 104, 60, "#5d3f3a")
    with f.g("arm_L"): f.p(limb((-110, -210), (-200, -260), (-232, -380), 70, 60), WHITE)
    with f.g("arm_R"): f.p(limb((110, -210), (190, -190), (230, -240), 70, 60), WHITE)
    with f.g("body"):
        f.p(sym("0,-300 110,-280 150,-60!20 0,-34"), WHITE, fl(blob("-44,-310 44,-310 0,-170"), "#5cb544") + ln("M0 -170V-20", "#cfc6bb", 11) + fl(el(-34, -120, 11), INK) + fl(el(-34, -76, 11), INK))
    with f.g("hair"):
        f.p([el(q * x, y, rx, ry) for q in (-1, 1) for x, y, rx, ry in ((170, -330, 62, 54), (196, -430, 78, 66), (160, -530, 70, 62))], "#eef0f6")
    with f.g("head"):
        f.p(sym("0,-560 116,-540 164,-420 140,-300 70,-250 0,-244"), SK)
        f.p(blob("-116,-310!14 0,-326 116,-310!14 88,-256 0,-240 -88,-256"), WHITE, ln("M-58 -330V-230M0 -330V-230M58 -330V-230", INK, 10), sh=None, w=IN)
        f.p(blob("-166,-440!8 166,-440!8 166,-400!8 -166,-400!8"), "#5d3f3a", sh=None, w=IN)
        for s, r in ((-1, 64), (1, 74)):
            f.p(el(s * 74, -420, r), "#8c93ad", sh=None); f.p(el(s * 74, -420, r - 22), "#b8f06a", fl(el(s * 74, -414, 11), INK) + ln(f"M{s * 74 - 26} -440l16 -14", WHITE, 10), sh=None, w=IN)
        f.p(el(0, -356, 34, 30), "#f2a878", sh=None, w=IN)
    with f.g("flask", at=(-250, -286), rot=8, s=1.1):
        f.p(blob("-22,-170!8 22,-170!8 24,-90 76,10!24 0,30 -76,10!24 -24,-90"), "#d8f4f6", fl(box(-120, -52, 120, 60, 2), "#a6e04a") + fl(el(-10, -24, 11), "#e4ff9c") + fl(el(22, -40, 8), "#e4ff9c"), sh=None); f.p(box(-34, -196, 34, -164, 10), "#d8f4f6", sh=None)
    with f.g("hand_L", at=(-232, -410)): f.grip(SK)
    with f.g("hand_R", at=(236, -250)): f.fist(SK)
    return f


HEROES = [(sharkmelon, "Sharkmelon", 3), (corncluck, "Corncluck", 3), (skunion, "Skunion", 3), (broccolamb, "Broccolamb", 1)]
FOES = [(gnombie, "Gnombie"), (snoozer, "Snoozer"), (postie, "Dead Letter"), (mower, "Old Mowtimer")]
