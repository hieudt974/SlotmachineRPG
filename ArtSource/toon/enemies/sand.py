"""Campaign 3, Sunken Sands: sandstone, temple gold, lapis blue, scorpion red."""
from .ekit import *

INK = "#40200f"
SAND, GOLD, BLUE, RED, NAVY, CYAN, WOOD = "#eebb6c", "#ffc23a", "#3f78d8", "#e14436", "#474b78", "#58d0ec", "#a2632f"


def cactling():
    f = Fig("sand_cactling", "Cactling", INK, "Featherweight champion of the desert; the flower is not a joke, do not mention it.")
    G, GD = "#56ab49", "#3c8a3c"
    f.feet(78, 124, 80, "#a2632f")
    with f.g("arm_L", (-130, -300)):
        f.p(limb((-120, -280), (-226, -270), (-232, -360), 84, 76), G)
    with f.g("arm_R", (130, -280)):
        f.p(limb((120, -260), (206, -220), (252, -262), 84, 76), G)
    with f.g("body", (0, -80)):
        f.p(sym("0,-600 112,-566 176,-420 188,-220 124,-66 0,-52"), G,
            ln("M-92 -640Q-150 -320 -86 0M92 -640Q150 -320 86 0", GD, 15) )
        f.eyes(76, -354, 108, 84, tilt=.5)
        if not f.maw(0, -246, 50):
            f.line("M-52 -246Q0 -282 52 -246", w=15)
        for x, y in ((0, -470), (-150, -180), (146, -160), (0, -140)):
            f.line(f"M{x-12} {y-8}L{x} {y+8}L{x+12} {y-8}", CREAM, 10)
    with f.g("flower", at=(0, -600)):
        f.p(blob(lobes(0, 0, [(0, 96), (45, 104), (90, 112), (135, 104), (180, 96)], 56, .26) + [(-40, 34, 20), (40, 34, 20)]), "#f58ab4")
        f.p(el(0, -14, 34, 30), GOLD, w=IN, sh=None)
    def glove():
        f.p(blob("-52,40!14 48,40!14 54,84!14 -56,84!14"), CREAM)
        f.p(blob("-70,-60 -10,-96 60,-70 86,0 56,52 -40,52 -84,24 -94,-20"), RED)
        f.line("M-92 -14Q-46 -28 -38 12", w=15)
    with f.g("glove_L", at=(-256, -404), flip=True, rot=6):
        glove()
    with f.g("glove_R", at=(278, -292), rot=16):
        glove()
    return f


def mummy():
    f = Fig("sand_mummy", "Pot Mummy", INK, "Delivery service from the tomb: the pot goes up, then it goes to you.")
    WRAP, POT = "#f2e2bd", "#e2813c"
    f.feet(66, 116, 78, "#caa671")
    with f.g("bandage_tail", (-120, -330)):
        f.p(blob("-120,-350!8 -214,-352 -262,-300 -340,-316!16 -316,-268!10 -336,-222!16 -250,-232 -196,-284 -110,-282!8"), WRAP)
    f.pair("arm", lambda: f.p(limb((100, -240), (216, -290), (196, -452), 78, 64), WRAP), (110, -240))
    with f.g("body", (0, -70)):
        f.p(sym("0,-440 110,-424 168,-310 156,-140 100,-64 0,-54"), WRAP,
            "".join(ln(d, "#cdb287", 12) for d in ("M-200 -190Q-20 -120 200 -200", "M-200 -110Q40 -80 200 -140")) + wrap(-374, 22, 44, GOLD, INK, 0, 170))
    with f.g("face", (0, -290)):
        f.p(blob("-156,-330!10 0,-300 156,-330!10 152,-250!24 0,-214 -152,-250!24"), "#4a2a22", sh=None)
        f.eyes(70, -274, 96, 66, tilt=.46)
    with f.g("headband_gem", (0, -350)):
        f.p(el(0, -346, 28, 26), CYAN, w=IN, sh=None)
    with f.g("weapon_pot", at=(0, -470)):
        f.p(sym("0,-216!10 84,-216!16 92,-176!12 150,-120 156,-30 90,30 0,38"), POT,
            ln("M-170 -86L-114 -54L-57 -86L0 -54L57 -86L114 -54L170 -86", CYAN, 20))
        f.p(blob("-104,-232!16 104,-232!16 108,-184!16 0,-172 -108,-184!16"), "#c9622c", sh=None)
    with f.g("hand_L", at=(-178, -478), flip=True, rot=-14):
        f.grip(WRAP, 1)
    with f.g("hand_R", at=(178, -478), rot=14):
        f.grip(WRAP, 1)
    return f


def jackal():
    f = Fig("sand_jackal", "Jackal Spear", INK, "Temple guard on duty since forever: narrow, upright, ears like towers.")
    f.feet(76, 118, 70, GOLD, leg=30, legc=NAVY)
    with f.g("arm_L", (-110, -270)):
        f.p(limb((-100, -270), (-190, -256), (-206, -190), 78, 64), NAVY)
    with f.g("arm_R", (110, -270)):
        f.p(limb((100, -270), (190, -250), (252, -262), 78, 64), NAVY)
    with f.g("body", (0, -90)):
        f.p(sym("0,-360 110,-330 132,-240 120,-150 0,-140"), NAVY)
    with f.g("kilt", (0, -180)):
        f.p(sym("0,-226 118,-222!10 156,-96!26 60,-74 0,-66"), "#fff1d6", wrap(-218, 14, 42, GOLD, INK, 0, 150))
        f.p(blob("-30,-152!8 30,-152!8 42,-62!14 -42,-62!14"), BLUE, w=IN, sh=None)
    with f.g("collar", (0, -300)):
        f.p(sym("0,-330 110,-330 158,-290 108,-236 0,-218"), GOLD)
    f.pair("ear", lambda: f.p(blob("40,-560!10 96,-690 134,-800!22 176,-660 172,-500!10"), NAVY,
                              fl(blob("84,-560!10 112,-660 134,-736!14 146,-640 144,-520!10"), "#f0a04a")), (110, -540))
    with f.g("head", (0, -300)):
        f.p(sym("0,-590 124,-570 176,-460 140,-360 70,-280 0,-262"), NAVY)
        f.eyes(92, -462, 100, 76, tilt=.5)
        f.p(sym("0,-444 34,-432 66,-346 50,-282 0,-262"), "#6b70a6", w=IN)
        f.p(sym("0,-324 40,-322 38,-290 0,-272"), INK, w=0, sh=None)
    with f.g("hand_L", at=(-212, -160), flip=True):
        f.fist(NAVY)
    with f.g("weapon_spear", at=(290, -262), rot=14):
        f.p(bar(0, 200, 0, -280, 30), WOOD)
        f.p(blob("-56,-286!14 0,-262 56,-286!14 46,-370 0,-460!14 -46,-370"), GOLD)
        f.p(bar(-32, -262, 32, -262, 38), BLUE, sh=None)
    with f.g("hand_R", at=(290, -262), rot=14):
        f.grip(NAVY, 1)
    return f


def scarab():
    f = Fig("sand_scarab", "Scarab", INK, "A polished battering ram: horns first, six legs doing the rest.")
    def legs():
        for n, a, m, b in (("back", (200, -200), (330, -240), (350, -130)), ("mid", (200, -140), (320, -130), (330, -34)), ("front", (130, -90), (230, -70), (236, 0))):
            with f.g(f"leg_{n}_{f.k}"):
                f.p(limb(a, m, b, 56, 40), NAVY)
    f.pair("legs", legs, (200, -140))
    with f.g("shell", (0, -200)):
        f.p(sym("0,-470 170,-440 268,-310 268,-170 170,-90 0,-80"), BLUE,
            ln("M-300 -190Q-240 -76 0 -76Q240 -76 300 -190", GOLD, 60) + ln("M0 -500V-200", INK, 14))
        f.flat(el(-126, -372, 40, 24), "#79a8ee")
    with f.g("head", (0, -120)):
        f.pair("horn", lambda: f.p(blob("50,-250!10 116,-340 104,-440 150,-560!22 214,-440 206,-310 146,-206!10"), CREAM), (100, -250))
        f.p(sym("0,-290 120,-270 174,-170 134,-60 0,-34"), GOLD)
        f.p(el(0, -252, 38, 34), RED, w=IN)
        f.eyes(74, -164, 100, 78, tilt=.48)
        if not f.maw(0, -84, 60):
            f.tooth(-34, -88, 36, 44)
            f.tooth(34, -88, 36, 44)
    return f


def golem():
    f = Fig("sand_golem", "Ruin Golem", INK, "A piece of temple that got up; two grain jars make very good fists.")
    f.feet(104, 168, 96, "#cf9750", leg=20)
    f.pair("arm", lambda: f.p(limb((190, -400), (322, -380), (310, -250), 128, 100), SAND), (200, -390))
    with f.g("body", (0, -110)):
        f.p(sym("0,-470!30 200,-470!70 250,-340 222,-140!60 110,-90 0,-84"), SAND)
        f.p(blob("0,-262!12 22,-206!6 72,-184!12 22,-162!6 0,-106!12 -22,-162!6 -72,-184!12 -22,-206!6"), CYAN, w=IN, sh=None)
        f.line("M170 -260L140 -228L164 -196", "#b57c3c", 13)
    with f.g("head", (0, -380)):
        f.p(sym("0,-680 130,-656 176,-520 214,-330!30 120,-296!24 100,-360 0,-360"), BLUE,
            "".join(ln(d, GOLD, 24) for d in ("M118 -500L240 -520", "M124 -430L250 -444", "M126 -358L260 -368", "M-118 -500L-240 -520", "M-124 -430L-250 -444", "M-126 -358L-260 -368")))
        f.p(sym("0,-590 118,-604!20 126,-440 84,-340 0,-326"), SAND, wrap(-600, 14, 62, GOLD, INK, 0, 140))
        f.eyes(56, -462, 80, 64, tilt=.44, c="#c9f6ff")
        f.p(blob("-22,-372!8 22,-372!8 16,-282!12 -16,-282!12"), BLUE, w=IN, sh=None)
    def jar():
        f.p(sym("0,-150!10 76,-150!10 134,-70 126,30 74,104!24 0,110"), "#e2813c", ln("M-160 -30L-96 6L-32 -30L32 6L96 -30L160 6", CYAN, 20))
        f.p(sym("0,-204 60,-194 84,-150 0,-138"), RED, sh=None)
        f.p(blob("-100,-162!14 0,-146 100,-162!14 96,-116!14 0,-100 -96,-116!14"), GOLD, sh=None)
    with f.g("jar_fist_L", at=(-324, -136), rot=5):
        jar()
    with f.g("jar_fist_R", at=(324, -176), rot=-7):
        jar()
    return f


def scorpion():
    f = Fig("sand_scorpion", "Dune Scorpion", INK, "Self-crowned prince: the claws clap, the tail decides.")
    with f.g("tail", (0, -260)):
        for i, (x, y, r) in enumerate(((40, -330, 84), (120, -440, 78), (146, -566, 72), (86, -676, 66))):
            with f.g(f"tail_{i + 1}", (x, y + r * .7)):
                f.p(el(x, y, r, r * .92), RED)
        with f.g("stinger", (30, -720)):
            f.p(blob("60,-744 -20,-790 -112,-746 -156,-640!14 -84,-682 -20,-690 40,-680"), GOLD)
    def legs():
        for n, a, m, b in (("back", (150, -190), (262, -220), (300, -110)), ("front", (130, -120), (220, -110), (240, -10))):
            with f.g(f"leg_{n}_{f.k}"):
                f.p(limb(a, m, b, 56, 38), "#b93030")
    f.pair("legs", legs, (150, -160))
    with f.g("body", (0, -120)):
        f.p(sym("0,-330 140,-300 196,-190 150,-64 0,-40"), RED, ln("M-200 -112Q0 -56 200 -112", dark(RED), 13))
    f.pair("arm", lambda: f.p(limb((150, -220), (250, -200), (290, -270), 78, 66), RED), (150, -220))
    with f.g("head", (0, -200)):
        f.p(sym("0,-400 110,-380 158,-280 120,-180 0,-160"), NAVY)
        f.eyes(66, -270, 94, 72, tilt=.5)
        if not f.maw(0, -192, 56):
            f.tooth(-26, -200, 30, 38)
            f.tooth(26, -200, 30, 38)
    with f.g("crown", at=(0, -350)):
        f.crown(166, 128, gem=RED)
    def claw():
        f.p(blob("-58,54 -112,-40 -98,-150 -46,-232!24 -14,-140 6,-92!12 44,-118 74,-214!24 124,-110 108,14 40,68"), RED)
    with f.g("claw_L", at=(-306, -270), flip=True, rot=-6):
        claw()
    with f.g("claw_R", at=(312, -240), rot=10):
        claw()
    return f


ART = [cactling, mummy, jackal, scarab, golem, scorpion]
