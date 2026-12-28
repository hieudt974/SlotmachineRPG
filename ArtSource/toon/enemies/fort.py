"""Campaign 7, Giant's Fortress: frost blue skin, royal blue cloth, brass and snow."""
from .ekit import *

INK = "#20243f"
SKIN, BLUE, NAVY, BRASS, WOOD, STONE, SNOW, FURB, CYAN = "#6fb2dc", "#3e6cd6", "#3a4488", "#f6b63c", "#9a5f38", "#a9b6cf", "#f7f5ff", "#8a5638", "#5fdcf5"
HORN = "#fbe8c4"


def horns(f, y, x, s=1.0):
    f.pair("horn", lambda: f.p(blob([(x - 26, y - 30 * s, 10), (x + 60 * s, y - 40 * s, None), (x + 96 * s, y - 170 * s, 22), (x + 156 * s, y - 60 * s, None), (x + 96 * s, y + 40 * s, None), (x - 26, y + 44 * s, 10)]), HORN), (x, y))


def guard():
    f = Fig("fort_guard", "Gate Guard", INK, "Nobody passes. Mostly because the shield fills the whole gate.", 1.0, 6)
    f.feet(84, 124, 74, "#6b4230")
    with f.g("arm_R", (100, -220)):
        f.p(limb((96, -220), (190, -214), (246, -214), 78, 66), SKIN)
    with f.g("arm_L", (-100, -220)):
        f.p(limb((-96, -220), (-180, -214), (-216, -170), 78, 66), SKIN)
    with f.g("body", (0, -80)):
        f.p(sym("0,-320 116,-300 160,-190 144,-84 66,-54 0,-48"), NAVY, wrap(-140, 14, 38, BRASS, INK, 0, 180))
    horns(f, -440, 196)
    with f.g("head", (0, -250)):
        f.p(sym("0,-540 150,-510 208,-390 184,-270 100,-206 0,-198"), SKIN)
        f.eyes(80, -322, 108, 82, tilt=.5)
        if not f.maw(0, -226, 80):
            f.tooth(-60, -222, 36, -36)
            f.tooth(60, -222, 36, -36)
            f.line("M-90 -230Q0 -206 90 -230")
    with f.g("helmet", (0, -430)):
        f.p(sym("0,-620 136,-590 216,-480 222,-410!16 0,-370"), BLUE)
        f.p(blob("-232,-446!18 0,-404 232,-446!18 230,-394!16 0,-352 -230,-394!16"), BRASS, sh=None)
    with f.g("shield", at=(-226, -144), s=.92):
        f.p(blob("-116,-170!30 0,-186 116,-170!30 122,20 84,120 0,154 -84,120 -122,20"), BRASS)
        f.p(blob("-80,-134!20 0,-146 80,-134!20 84,16 56,88 0,112 -56,88 -84,16"), BLUE, sh=None)
        f.p(blob("0,-78!10 42,-14!10 0,56!10 -42,-14!10"), BRASS, w=IN, sh=None)
    with f.g("weapon_spear", at=(276, -210), rot=8):
        f.p(bar(0, 160, 0, -300, 32), WOOD)
        f.p(blob("-50,-310!14 0,-286 50,-310!14 42,-390 0,-476!16 -42,-390"), STONE)
        f.p(bar(-34, -298, 34, -298, 38), BRASS, sh=None)
    with f.g("hand_R", at=(276, -210), rot=8, s=1.06):
        f.grip(SKIN, 1)
    return f


def thrower():
    f = Fig("fort_thrower", "Rock Thrower", INK, "One arm, one boulder, one plan. The fur hat is load-bearing.", 1.0, -30)
    f.feet(78, 124, 76, "#5a3b30")
    with f.g("arm_L", (-110, -240)):
        f.p(limb((-100, -236), (-190, -230), (-220, -280), 78, 64), SKIN)
    with f.g("arm_R", (110, -250)):
        f.p(limb((106, -246), (256, -260), (262, -400), 84, 70), SKIN)
    with f.g("body", (0, -80)):
        f.p(sym("0,-330 112,-310 156,-190 138,-84 64,-54 0,-48"), FURB, wrap(-140, 14, 38, BRASS, INK, 0, 180))
    with f.g("head", (0, -260)):
        f.p(sym("0,-540 140,-510 192,-390 168,-270 92,-208 0,-200"), SKIN)
        f.eyes(78, -344, 104, 80, tilt=.46)
        f.p(el(0, -298, 34, 26), "#5796c4", w=IN, sh=None)
        if not f.maw(0, -238, 56):
            f.line("M-56 -240Q0 -258 56 -240")
            f.tooth(-40, -236, 32, -40)
    with f.g("fur_hat", (0, -460), at=(0, -24)):
        f.pair("ear_flap", lambda: f.p(blob("140,-430!10 214,-430!10 236,-320 206,-256!30 156,-290 146,-360"), FURB), (180, -420))
        f.p(sym("0,-610 120,-590 188,-500 190,-420!20 0,-400"), FURB)
        f.p(blob("-214,-460!30 -110,-440 0,-432 110,-440 214,-460!30 216,-400!28 110,-374 0,-366 -110,-374 -216,-400!28"), "#e9cda2")
    with f.g("weapon_boulder", at=(268, -560), rot=6):
        f.p(blob("-150,-30!40 -120,-120!40 -10,-152!40 110,-116!40 150,-10!40 110,100!40 0,130!40 -116,88!40"), STONE, fl(blob("-96,-70 -50,-108 10,-104 -30,-64"), "#cdd7ea") + ln("M40 40L74 10L100 30", "#7f8cab", 13))
    with f.g("hand_L", at=(-226, -306), flip=True, rot=-8):
        f.fist(SKIN)
    with f.g("hand_R", at=(262, -434), s=1.12):
        f.p(blob("-70,-26!16 -46,-50!16 0,-58 48,-50!16 72,-26!16 50,40 0,56 -50,40"), SKIN)
    return f


def hammer():
    f = Fig("fort_hammer", "Hammer Ogre", INK, "Belly like a wrecking ball, hammer like a second one.", .96, -28)
    f.feet(112, 164, 88, "#6b4230")
    with f.g("arm_L", (-200, -340)):
        f.p(limb((-200, -350), (-316, -320), (-310, -220), 124, 100), SKIN)
    with f.g("arm_R", (200, -340)):
        f.p(limb((200, -350), (306, -300), (330, -290), 124, 100), SKIN)
    with f.g("body", (0, -90)):
        f.p(sym("0,-470 190,-440 262,-260 214,-100 110,-52 0,-44"), SKIN, wrap(-168, 24, 200, FURB, INK, 0, 270))
        f.line("M-10 -224Q0 -214 10 -224", "#4d86b4", 14)
        f.p(el(0, -142, 44, 40), BRASS)
    horns(f, -592, 168, 1.0)
    with f.g("head", (0, -420)):
        f.p(sym("0,-640 128,-614 186,-500 172,-390 100,-326 0,-318"), SKIN)
        f.eyes(78, -470, 104, 76, tilt=.48)
        f.p(blob("-116,-388 0,-364 116,-388 124,-340 70,-300 0,-292 -70,-300 -124,-340"), "#8cc6e8", w=IN)
        if not f.maw(0, -336, 82):
            f.tooth(-70, -374, 38, -40)
            f.tooth(70, -374, 38, -40)
    with f.g("helmet", (0, -580), at=(0, -30)):
        f.p(sym("0,-728 116,-700 186,-600 192,-540!16 0,-500"), BLUE)
        f.p(blob("-202,-570!18 0,-530 202,-570!18 200,-520!16 0,-478 -200,-520!16"), BRASS, sh=None)
    with f.g("weapon_hammer", at=(352, -262), rot=5):
        f.p(bar(0, 150, 0, -200, 38), WOOD)
        f.p(blob("-120,-360!20 0,-374 120,-360!20 126,-270 120,-190!20 0,-176 -120,-190!20 -126,-270"), STONE)
        f.pair("cap", lambda: f.p(blob("96,-380!18 154,-372!18 160,-270 154,-176!18 96,-170!18 102,-270"), BRASS), (126, -270))
        f.p(el(0, -272, 32), CYAN, w=IN, sh=None)
    with f.g("hand_L", at=(-314, -180), flip=True, s=1.32):
        f.fist(SKIN)
    with f.g("hand_R", at=(352, -254), rot=5, s=1.32):
        f.grip(SKIN, 1)
    return f


def sapper():
    f = Fig("fort_sapper", "Sapper", INK, "Garden gnome with a barrel he should not be hugging that tightly.")
    PEACH, RED = "#f4b98a", "#d93a3c"
    f.feet(66, 108, 60, "#6b4230")
    with f.g("body", (0, -60)):
        f.p(sym("0,-330 120,-300 160,-180 130,-70 60,-44 0,-40"), BLUE)
    with f.g("head", (0, -300)):
        f.p(sym("0,-480 126,-460 170,-370 140,-280 60,-250 0,-246"), PEACH)
    with f.g("beard", (0, -290)):
        f.p(blob("-176,-380!14 -100,-318 0,-306 100,-318 176,-380!14 196,-270 150,-170 80,-130 0,-110 -80,-130 -150,-170 -196,-270"), SNOW, sc="#c6cbe2")
    with f.g("face", (0, -350)):
        f.eyes(82, -366, 112, 86, tilt=.5)
        f.p(el(0, -318, 42, 34), "#ea8f6c", w=IN)
    with f.g("hat", (0, -460), at=(0, -34)):
        with f.g("pompom", at=(150, -716)):
            f.p(el(0, 0, 48, 46), SNOW, sc="#c6cbe2")
        f.p(blob("-160,-430!10 -120,-570 -20,-690 90,-744 150,-716!20 118,-650 130,-560 160,-430!10"), BLUE)
        f.p(blob("-192,-476!28 0,-436 192,-476!28 192,-416!26 0,-376 -192,-416!26"), SNOW, sc="#c6cbe2", sh=(0, -14))
    with f.g("tnt_barrel", at=(0, -128), s=1.12):
        with f.g("fuse"):
            f.line("M-4 -84Q-2 -132 40 -136", INK, 30)
            f.line("M-4 -84Q-2 -132 40 -136", CREAM, 9)
            f.p(blob(cog(62, -138, [(a, 42) for a in range(0, 360, 60)], 24, 10, 6)), "#ffab2e", fl(el(62, -138, 13), "#fff3b0"), sh=None, w=IN)
        f.p(blob("-112,-100!18 0,-86 112,-100!18 136,6 112,100!18 0,116 -112,100!18 -136,6"), RED, wrap(-72, 10, 26, STONE, INK, 0, 150) + wrap(66, 10, 26, STONE, INK, 0, 150))
        f.p(blob("0,-26!8 34,6 20,44 0,52 -20,44 -34,6"), "#ffc53a", w=IN, sh=None)
    f.pair("arm", lambda: f.p(limb((154, -230), (212, -170), (170, -118), 66, 54), BLUE), (150, -220))
    with f.g("hand_L", at=(-148, -108), flip=True, s=.9, rot=-10):
        f.grip(PEACH, 1)
    with f.g("hand_R", at=(148, -122), s=.9, rot=10):
        f.grip(PEACH, 1)
    return f


def shaman():
    f = Fig("fort_shaman", "Rune Shaman", INK, "Half reindeer rumour, half snowdrift; the stone on the stick does the shouting.", .97, -14)
    f.feet(74, 122, 56, "#6b4230")
    f.pair("antler", lambda: f.p(blob("70,-600!10 96,-690 60,-770!24 104,-790!24 138,-730!10 160,-830!24 210,-820!24 200,-730!10 262,-770!24 290,-726!24 214,-656 150,-610 130,-570!10"), HORN), (100, -600))
    with f.g("arm_L", (-130, -280)):
        f.p(limb((-120, -280), (-226, -260), (-244, -190), 98, 84), BLUE)
    with f.g("arm_R", (130, -280)):
        f.p(limb((120, -280), (226, -240), (296, -240), 98, 84), BLUE)
    with f.g("robe", (0, -60)):
        f.p(sym("0,-440 150,-400 200,-230 236,-60!28 110,-36 0,-44"), BLUE, wrap(-116, 14, 100, SNOW, INK, 0, 270))
    with f.g("hood", (0, -380)):
        f.p(sym("0,-660 150,-630 224,-490 210,-350 120,-276 0,-268"), BLUE)
        f.p(sym("0,-590 116,-570 176,-470 156,-350 80,-296 0,-290"), SNOW, sc="#c6cbe2", sh=None)
        f.p(sym("0,-544 86,-528 130,-450 110,-350 60,-320 0,-316"), "#2c3158", w=0, sh=None)
        f.eyes(62, -436, 92, 72, tilt=.48, c="#b9f6ff")
    with f.g("beard", (0, -370)):
        f.p(blob("-122,-392!14 -60,-352 0,-372!8 60,-352 122,-392!14 134,-290 84,-200 0,-126!22 -84,-200 -134,-290"), SNOW, sc="#c6cbe2")
    with f.g("weapon_rune_staff", at=(328, -238), rot=6):
        f.p(bar(0, 196, 0, -240, 34), WOOD)
        f.p(blob("-88,-300!30 -60,-400!30 30,-424!30 100,-366!30 92,-262!30 10,-220!30 -64,-236!30"), STONE)
        f.p(blob("20,-388!8 -36,-312!8 2,-306!6 -14,-258!8 48,-332!8 10,-338!6"), CYAN, w=IN, sh=None)
    with f.g("hand_L", at=(-250, -158), flip=True, s=1.14):
        f.fist(SKIN)
    with f.g("hand_R", at=(328, -234), rot=6, s=1.14):
        f.grip(SKIN, 1)
    return f


ART = [guard, thrower, hammer, sapper, shaman]
