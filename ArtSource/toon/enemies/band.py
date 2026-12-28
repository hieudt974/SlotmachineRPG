"""Campaign 6, Bandit Hideout: bandana red, fox orange, stolen gold, night plum."""
from .ekit import *

INK = "#381a20"
RED, FOX, CREAMF, GREY, PURP, WOOD, STEEL, GOLD, BEAR = "#df3d3d", "#ee8136", "#fff0d8", "#8f93aa", "#7e4cb8", "#a8672f", "#d2d9e6", "#ffc53a", "#8a5236"


def bandana(f, y, hw, c, dip=22, h=56, side=-1):
    """Tied headband: two loose ends behind the head on one side."""
    s = side
    with f.g("bandana_ends", (s * hw, y)):
        f.p(blob([(s * (hw - 20), y - 10, 10), (s * (hw + 70), y - 60, None), (s * (hw + 150), y - 52, 20), (s * (hw + 128), y - 6, 10), (s * (hw + 160), y + 44, 20), (s * (hw + 60), y + 32, None), (s * (hw - 20), y + 44, 10)]), c)


def cutthroat():
    f = Fig("band_cutthroat", "Cutthroat", INK, "Raccoon pirate wannabe: born with the mask, stole the rest.", 1.0, 14)
    with f.g("tail", (-90, -120)):
        f.p(limb((-70, -120), (-250, -80), (-296, -270), 104, 84, 112), GREY,
            "".join(ln(d, "#4b4560", 40) for d in ("M-190 -210L-150 -20", "M-300 -150L-190 -90", "M-370 -240L-230 -236")))
    f.feet(82, 118, 74, "#5b3a34")
    with f.g("arm_L", (-90, -230)):
        f.p(limb((-90, -224), (-176, -214), (-196, -160), 74, 60), GREY)
    with f.g("arm_R", (90, -230)):
        f.p(limb((90, -224), (180, -206), (236, -250), 74, 60), GREY)
    with f.g("body", (0, -80)):
        f.p(sym("0,-320 100,-300 140,-190 128,-84 60,-56 0,-50"), "#f0e2c8", wrap(-130, 16, 40, RED, INK, 0, 150))
    bandana(f, -464, 168, RED)
    f.pair("ear", lambda: f.p(blob("70,-500!10 104,-570 170,-588!30 206,-520 180,-430!10"), GREY, fl(blob("108,-500!8 126,-540 164,-552!18 178,-506 160,-450!8"), "#4b4560")), (130, -500))
    with f.g("head", (0, -270)):
        f.p(sym("0,-530 130,-510 190,-400 224,-310!20 130,-236 70,-214 0,-208"), GREY,
            fl(blob("-240,-330 -150,-420 -30,-390 0,-360 30,-390 150,-420 240,-330 190,-270 80,-290 0,-320 -80,-290 -190,-270"), "#443c58") + wrap(-478, 24, 58, RED, INK, 0, 200))
        f.eyes(86, -346, 108, 78, tilt=.5)
        with f.g("muzzle", (0, -270)):
            f.maw(0, -214, 50)
            f.p(sym("0,-318 50,-300 72,-254 40,-222 0,-218"), CREAMF)
            f.p(el(0, -296, 26, 19), INK, w=0, sh=None)
    with f.g("weapon_sabre", at=(262, -262), rot=22):
        f.p(blob("-22,-50!8 24,-50!8 44,-170 22,-290 -36,-376!14 -28,-250 -34,-150"), STEEL, sh=(-14, 0))
        f.p(bar(0, 70, 0, -40, 32), WOOD)
        f.p(blob("-62,-66!14 0,-50 62,-66!14 58,-28!12 0,-14 -58,-28!12"), GOLD, sh=None)
    with f.g("hand_L", at=(-202, -132), flip=True):
        f.fist(GREY)
    with f.g("hand_R", at=(262, -250), rot=22):
        f.grip(GREY, 1)
    return f


def crossbow():
    f = Fig("band_crossbow", "Crossbow Fox", INK, "Hooded marksman; the crossbow is nearly as big as he is, and he is proud of it.", 1.0, -10)
    F = "#e0702e"
    with f.g("tail", (-90, -110)):
        f.p(blob("-60,-150 -170,-160 -236,-240 -238,-350!26 -330,-280 -340,-160 -250,-60 -70,-56"), F, fl("M-400 -500H-180V-250Q-280 -210 -400 -250Z", CREAMF))
    f.feet(66, 110, 80, "#5b3a34")
    with f.g("arm_L", (-100, -220)):
        f.p(limb((-96, -220), (-170, -216), (-190, -168), 68, 58), "#5b8a48")
    with f.g("arm_R", (100, -220)):
        f.p(limb((96, -220), (190, -190), (274, -194), 68, 58), "#5b8a48")
    with f.g("body", (0, -80)):
        f.p(sym("0,-330 96,-310 142,-190 142,-84!26 60,-56 0,-50"), "#5b8a48", wrap(-140, 14, 36, WOOD, INK, 0, 160))
    f.pair("ear", lambda: f.p(blob("56,-540!10 104,-640 172,-706!22 204,-600 186,-470!10"), F, fl(blob("102,-560!8 130,-620 162,-650!12 174,-580 160,-500!8"), "#5a2f33")), (130, -560))
    with f.g("head", (0, -290)):
        f.p(sym("0,-540 130,-520 186,-420 208,-330!22 120,-262 50,-210 0,-196"), F,
            fl(blob("-240,-330 -130,-330 -40,-296 0,-310 40,-296 130,-330 240,-330 200,-160 -200,-160"), CREAMF))
        f.eyes(86, -372, 108, 78, tilt=.52)
        f.p(sym("0,-254 30,-250 22,-216 0,-206"), INK, w=0, sh=None)
    with f.g("hood", (0, -480)):
        f.p(blob("0,-610 130,-586 206,-480 222,-380!24 170,-392!10 120,-446 0,-458 -120,-446 -170,-392!10 -222,-380!24 -206,-480 -130,-586"), PURP)
    with f.g("scarf", (0, -210)):
        f.p(blob("-150,-216!16 -60,-188 0,-182 60,-188 150,-216!16 150,-166 60,-136 0,-130 -60,-136 -150,-166"), PURP)
    with f.g("weapon_crossbow", at=(312, -226), rot=10):
        f.p(bar(0, 130, 0, -236, 50), WOOD, sh=(-12, 0))
        f.line("M-128 -158L0 -84L128 -158", INK, 28)
        f.line("M-128 -158L0 -84L128 -158", CREAM, 10)
        f.p(blob("0,-356!12 44,-268!10 16,-262!6 16,-226!6 -16,-226!6 -16,-262!6 -44,-268!10"), STEEL, sh=None)
        f.p(sym("0,-244 84,-226 146,-140!14 78,-186 0,-202"), RED, sh=None)
    with f.g("hand_L", at=(-196, -142), flip=True):
        f.fist(F)
    with f.g("hand_R", at=(312, -196), rot=10):
        f.grip(F, 1)
    return f


def barrel():
    f = Fig("band_barrel", "Barrel Brute", INK, "Bear in a barrel. Nobody has asked where the clothes went.", 1.0, -14)
    f.feet(98, 140, 76, "#6f4230")
    with f.g("arm_L", (-190, -300)):
        f.p(limb((-180, -310), (-278, -290), (-280, -210), 104, 88), BEAR)
    with f.g("arm_R", (190, -300)):
        f.p(limb((180, -310), (270, -290), (304, -270), 104, 88), BEAR)
    bandana(f, -520, 176, RED)
    f.pair("ear", lambda: f.p(el(150, -566, 60, 56), BEAR, fl(el(150, -560, 32, 28), "#d8976b")), (140, -540))
    with f.g("head", (0, -350)):
        f.p(sym("0,-610 140,-586 206,-460 180,-330 90,-280 0,-272"), BEAR, wrap(-542, 24, 60, RED, INK, 0, 215))
        f.eyes(88, -414, 110, 80, tilt=.46)
        with f.g("muzzle", (0, -340)):
            f.p(sym("0,-396 60,-386 88,-330 56,-280 0,-272"), "#e0aa7c")
            f.p(sym("0,-390 38,-384 30,-352 0,-342"), INK, w=0, sh=None)
    with f.g("barrel", (0, -70)):
        f.p(blob("-206,-340!18 0,-296 206,-340!18 250,-200 206,-70!22 0,-40 -206,-70!22 -250,-200"), "#c9823f",
            ln("M-96 -330Q-116 -190 -92 -40M96 -330Q116 -190 92 -40", "#a3622e", 12) + wrap(-306, 22, 44, GREY, INK, 0, 260) + wrap(-134, 24, 44, GREY, INK, 0, 260))
        f.p(blob("-216,-352!16 0,-306 216,-352!16 214,-318!12 0,-272 -214,-318!12"), "#e2a25a", sh=None)
    with f.g("weapon_club", at=(322, -250), rot=12):
        f.p(blob("-22,90!14 22,90!14 30,-60 78,-200 66,-320 0,-356 -66,-320 -78,-200 -30,-60"), WOOD)
        for x, y in ((-28, -280), (34, -236), (-24, -186)):
            f.p(el(x, y, 17, 16), STEEL, w=IN, sh=None)
    with f.g("hand_L", at=(-280, -176), flip=True, s=1.2):
        f.fist(BEAR)
    with f.g("hand_R", at=(322, -246), rot=12, s=1.2):
        f.grip(BEAR, 1)
    return f


def looter():
    f = Fig("band_looter", "Looter", INK, "Small rat, big bag, zero regrets. Runs for the gate, not for you.", 1.0, 40)
    RAT, PK, SACK = "#8a7f96", "#f59bb0", "#dba055"
    with f.g("tail", (90, -70)):
        f.line("M60 -70Q190 -20 250 -80T340 -130", INK, 62)
        f.line("M60 -70Q190 -20 250 -80T340 -130", PK, 24)
    with f.g("sack", (-150, -300)):
        f.p(blob("-150,-660!18 -96,-640!10 -40,-668!18 -60,-590!10 30,-480 60,-260 -40,-90 -230,-60 -390,-130 -430,-330 -330,-510 -190,-590!10"), SACK)
        f.p(blob("-196,-606!12 -118,-582 -46,-606!12 -44,-566!12 -118,-540 -200,-566!12"), RED, sh=None)
        with f.g("coin_mark", at=(-292, -300)):
            f.p(el(0, 0, 66, 62), GOLD, w=IN)
            f.p(el(0, 0, 26, 24), "#d9902a", w=0, sh=None)
    f.feet(64, 108, 64, PK)
    with f.g("arm_L", (-80, -200)):
        f.p(limb((-76, -196), (-150, -194), (-176, -160), 62, 52), RAT)
    with f.g("arm_R", (80, -200)):
        f.p(limb((76, -196), (150, -190), (190, -216), 62, 52), RAT)
    with f.g("body", (0, -60)):
        f.p(sym("0,-300 90,-280 128,-170 112,-70 50,-46 0,-42"), "#5d6fae")
    f.pair("ear", lambda: f.p(el(150, -466, 78, 74), RAT, fl(el(150, -458, 46, 42), PK)), (120, -430))
    with f.g("head", (0, -260)):
        f.p(sym("0,-480 116,-460 166,-360 130,-262 56,-190 0,-176"), RAT)
        f.eyes(74, -344, 100, 78, tilt=.46)
        if not f.maw(0, -176, 42):
            f.tooth(-15, -190, 30, 48)
            f.tooth(15, -190, 30, 48)
        f.p(sym("0,-300 44,-286 68,-234 40,-200 0,-196"), "#c3b8cc")
        f.p(el(0, -274, 30, 23), PK, w=IN, sh=None)
    with f.g("hand_L", at=(-186, -150), flip=True, s=.92):
        f.fist(RAT)
    with f.g("weapon_dagger", at=(214, -220), rot=18):
        f.p(blob("-30,-50!8 30,-50!8 32,-130 0,-222!14 -32,-130"), STEEL, sh=(-14, 0))
        f.p(bar(0, 54, 0, -40, 30), WOOD)
        f.p(bar(-54, -46, 54, -46, 32), GOLD, sh=None)
    with f.g("hand_R", at=(214, -212), rot=18, s=.92):
        f.grip(RAT, 1)
    return f


def bomb(f, r=92):
    with f.g(f"fuse_{f.k}"):
        f.line(f"M0 {-r}Q4 {-r - 56} 40 {-r - 60}", INK, 30)
        f.line(f"M0 {-r}Q4 {-r - 56} 40 {-r - 60}", CREAM, 9)
        f.p(blob(cog(58, -r - 70, [(a, 46) for a in range(0, 360, 60)], 23, 10, 6)), "#ffab2e", fl(el(58, -r - 70, 14), "#fff3b0"), sh=None, w=IN)
    f.p(bar(0, -r - 14, 0, -r + 20, 56), GREY, sh=None)
    f.p(el(0, 0, r, r * .95), "#54506e", fl(el(-r * .38, -r * .40, r * .22, r * .15), "#8d89ab"))


def powder():
    f = Fig("band_powder", "Powder Baron", INK, "Hog aristocrat with two bombs and one feather. Juggling is his love language.")
    PIG, NIGHT = "#f29a9c", "#4c4465"
    f.feet(96, 146, 78, "#4a3040")
    with f.g("arm_L", (-170, -290)):
        f.p(limb((-160, -290), (-270, -240), (-318, -290), 100, 84), RED)
    with f.g("arm_R", (170, -290)):
        f.p(limb((160, -290), (260, -210), (318, -230), 100, 84), RED)
    with f.g("coat", (0, -90)):
        f.p(sym("0,-400 160,-370 230,-220 200,-96 100,-54 0,-46"), RED,
            fl("M-110 -420H110L64 0H-64Z", INK) + fl("M-98 -420H98L52 0H-52Z", CREAMF) + wrap(-176, 22, 52, GOLD, INK, 0, 240))
    f.pair("ear", lambda: f.p(blob("120,-500!10 210,-540 270,-506!26 244,-420 160,-400!10"), PIG), (170, -470))
    with f.g("head", (0, -340)):
        f.p(sym("0,-590 150,-560 208,-440 184,-330 96,-274 0,-264"), PIG)
        f.eyes(98, -442, 120, 86, tilt=.46)
        f.maw(0, -270, 66, False)
        with f.g("snout", (0, -350)):
            f.p(sym("0,-396 66,-388 98,-342 66,-294 0,-286"), "#f9bdb8")
            f.flat(el(-32, -342, 13, 19), "#9c3f4c")
            f.flat(el(32, -342, 13, 19), "#9c3f4c")
        f.tooth(-116, -300, 40, -48)
        f.tooth(116, -300, 40, -48)
    with f.g("hat", (0, -580), at=(0, -40)):
        with f.g("feather", at=(-150, -600), rot=-34):
            f.p(blob("-22,40!10 -60,-60 -50,-170 20,-236!20 58,-130 40,-20 22,40!10"), CREAMF, ln("M0 30V-120", "#cbbdb0", 11))
        f.p(blob("-290,-560!34 -170,-590 -80,-700 0,-744!34 80,-700 170,-590 290,-560!34 220,-476 110,-446 0,-438 -110,-446 -220,-476"), NIGHT,
            ln("M-290 -548Q-190 -470 0 -464Q190 -470 290 -548", GOLD, 28))
        f.p(el(0, -590, 44, 42), GOLD, w=IN, sh=None)
    with f.g("bomb_L", at=(-350, -400), rot=-10):
        bomb(f)
    with f.g("hand_L", at=(-334, -318), flip=True, s=1.14):
        f.fist(PIG)
    with f.g("bomb_R", at=(352, -330), rot=6):
        bomb(f)
    with f.g("hand_R", at=(338, -248), s=1.14):
        f.fist(PIG)
    return f


def duelist():
    f = Fig("band_duelist", "Blade Dancer", INK, "Fox on tiptoe, one hand on the hip: insults first, then the rapier.", 1.0, -8)
    with f.g("tail", (-100, -200)):
        f.p(blob("-60,-250 -190,-230 -290,-330 -286,-480!28 -400,-390 -424,-240 -330,-110 -80,-130"), FOX, fl("M-500 -600H-200V-370Q-320 -310 -500 -370Z", CREAMF))
    with f.g("cape", (0, -330)):
        f.p(blob("-90,-360 90,-360 180,-220 262,-86!26 170,-96!10 110,-50!24 0,-90!10 -110,-50!24 -170,-96!10 -240,-86!26 -180,-220"), PURP)
    f.feet(78, 92, 84, "#5b3a34", leg=56, legc="#4b3a5c")
    with f.g("arm_R", (90, -300)):
        f.p(limb((86, -300), (176, -290), (240, -340), 64, 54), "#fff0d8")
    with f.g("body", (0, -140)):
        f.p(sym("0,-380 90,-364 112,-270 100,-160 0,-130"), RED, fl(blob("-60,-400!4 60,-400!4 0,-270!10"), CREAMF) + wrap(-196, 14, 34, GOLD, INK, 0, 130))
    with f.g("hip_arm", (-90, -310)):
        f.p([limb((-84, -304), (-140, -290), (-196, -250), 62, 58), limb((-196, -250), (-150, -216), (-110, -198), 58, 50)], "#fff0d8")
        f.p(el(-100, -196, 38, 34), FOX)
    bandana(f, -560, 160, RED)
    f.pair("ear", lambda: f.p(blob("56,-600!10 100,-706 166,-776!22 196,-660 176,-540!10"), FOX, fl(blob("98,-620!8 126,-686 156,-720!12 166,-640 152,-566!8"), "#5a2f33")), (130, -620))
    with f.g("head", (0, -370)):
        f.p(sym("0,-630 126,-608 180,-510 206,-420!22 116,-350 48,-296 0,-282"), FOX,
            fl(blob("-240,-420 -130,-420 -40,-384 0,-398 40,-384 130,-420 240,-420 200,-240 -200,-240"), CREAMF) + wrap(-578, 24, 54, RED, INK, 0, 200))
        f.eyes(84, -456, 106, 76, tilt=.54)
        f.p(sym("0,-342 30,-338 22,-304 0,-294"), INK, w=0, sh=None)
    with f.g("weapon_rapier", at=(272, -360), rot=20):
        f.p(blob("-13,-40!6 13,-40!6 10,-300 0,-400!9 -10,-300"), STEEL, sh=None)
        f.p(bar(0, 70, 0, -30, 30), WOOD)
        f.p(blob("-70,-40 0,-76 70,-40 52,-4 0,8 -52,-4"), GOLD)
    with f.g("hand_R", at=(272, -336), rot=20, s=.96):
        f.grip(FOX, 1)
    return f


ART = [cutthroat, crossbow, barrel, looter, powder, duelist]
