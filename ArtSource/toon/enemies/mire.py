"""Campaign 2, Glowmire: swamp teal, witch purple, lantern lime."""
from .ekit import *

INK = "#1f2338"
TEAL, PALE, PURP, LIME, GREEN, WOOD, STEEL, GOLD = "#3db5a4", "#c4f0dc", "#8650cb", "#b4e04c", "#55a944", "#9a5d3a", "#cdd5e8", "#ffc23a"


def eel():
    f = Fig("mire_eel", "Eel Lancer", INK, "Smug pikeman standing up out of his own coil; no legs, all neck.")
    FIN = "#f08a4b"
    with f.g("tail", (-150, -60)):
        f.p(limb((-110, -74), (-246, -64), (-300, -150), 110, 56), TEAL)
        f.p(blob("-322,-140!10 -378,-196 -372,-262!18 -318,-226 -262,-262!18 -254,-190 -276,-136!10"), FIN)
    with f.g("coil_back", (0, -90)):
        f.p(el(6, -112, 206, 84), TEAL)
    with f.g("arm_L", (-60, -330)):
        f.p(limb((-60, -330), (-140, -320), (-186, -272), 60, 50), TEAL)
    with f.g("arm_R", (60, -330)):
        f.p(limb((60, -330), (140, -306), (220, -316), 60, 50), TEAL)
    with f.g("body", (0, -80)):
        f.p(sym("0,-560 86,-540 92,-340 120,-150 100,-70 0,-60"), TEAL,
            fl(sym("0,-500 50,-490 56,-320 76,-60 0,-40"), PALE) + "".join(ln(f"M-90 {y}Q0 {y+26} 90 {y}", "#93d3bd", 10) for y in (-344, -280, -216)))
    with f.g("coil_front", (0, -40)):
        f.p(sym("0,-122!40 130,-138 226,-96 210,-26 100,-2 0,0"), TEAL)
    with f.g("crest", (0, -690)):
        f.p(blob(lobes(0, -630, [(34, 140), (90, 172), (146, 140)], 74, .24) + [(-60, -590, 10), (60, -590, 10)]), FIN)
    f.pair("cheek_fin", lambda: f.p(blob("140,-560!10 216,-604!22 214,-546!10 250,-510!22 206,-486!10 206,-436!22 140,-474!10"), FIN), (150, -520))
    with f.g("head", (0, -430)):
        f.p(sym("0,-700 116,-678 178,-570 176,-466 100,-406 0,-398"), TEAL)
        f.p(sym("0,-482 86,-486 150,-510 146,-450 84,-416 0,-410"), PALE, w=IN)
        if not f.maw(0, -446, 84):
            f.tooth(-76, -474, 34, -40)
            f.tooth(76, -474, 34, -40)
        f.eyes(74, -564, 102, 76, tilt=.46)
    with f.g("hand_L", at=(-198, -246), flip=True, s=.92):
        f.fist(TEAL)
    with f.g("weapon_trident", at=(262, -310), rot=12):
        f.p(bar(0, 200, 0, -180, 30), WOOD)
        f.p(blob("-92,-352!14 -58,-336!12 -46,-262 -20,-250!8 -22,-372!12 0,-400!12 22,-372!12 20,-250!8 46,-262 58,-336!12 92,-352!14 84,-240 40,-184 0,-176 -40,-184 -84,-240"), GOLD)
    with f.g("hand_R", at=(262, -310), rot=12, s=.96):
        f.grip(TEAL, 1)
    return f


def dartfly():
    f = Fig("mire_dartfly", "Dartfly", INK, "Flying needle with a huge attitude; hovers, so no feet on the ground.")
    AIR = "#c8ebf6"
    def wing():
        with f.g("wing_low_" + str(f.k)):
            f.p(blob("70,-390!10 220,-470 360,-460 384,-394 300,-340 170,-346"), AIR, sc="#9fd0e6")
        with f.g("wing_top_" + str(f.k)):
            f.p(blob("40,-470!10 110,-650 260,-752 344,-706 312,-572 180,-460"), AIR, sc="#9fd0e6")
    f.pair("wings", wing, (70, -430))
    with f.g("tail", (-70, -280)):
        f.p(limb((-60, -270), (-150, -170), (-262, -196), 116, 44, 92), LIME,
            ln("M-150 -320L-120 -120", GREEN, 30) + ln("M-230 -300L-200 -120", GREEN, 26))
    f.pair("legs", lambda: [f.line("M50 -230Q84 -200 70 -160", w=24), f.line("M104 -258Q148 -236 140 -196", w=24)], (70, -240))
    f.pair("antenna", lambda: f.line("M50 -500Q62 -580 116 -590", w=24), (50, -510))
    with f.g("head", (0, -360)):
        f.p(sym("0,-530 120,-508 182,-390 146,-256 0,-206"), PURP)
        f.eyes(88, -386, 136, 124, tilt=.42)
    with f.g("stinger", (0, -300)):
        f.p(blob("-46,-330 0,-352 46,-330 34,-262 0,-92!7 -34,-262"), STEEL, sh=(-12, 0))
    return f


def shellback():
    f = Fig("mire_shellback", "Shellback", INK, "A snail that lifts: both eyes on stalks, shell as armour, club in a stubby hand.")
    SHELL = "#4b9be8"
    f.pair("shell_spike", lambda: f.p(blob("130,-520!12 214,-560!12 286,-650!20 288,-520 230,-440!12"), CREAM), (200, -500))
    with f.g("shell_spike_top", (0, -560)):
        f.p(blob("-58,-560!12 0,-700!20 58,-560!12"), CREAM)
    with f.g("shell", (0, -200)):
        f.p(sym("0,-604 170,-566 272,-400 262,-220 180,-90 0,-80"), SHELL)
        f.line("M-190 -250C-220 -450 -90 -556 30 -548C180 -536 220 -390 160 -300", "#2c62b4", 30)
    with f.g("arm_R", (90, -190)):
        f.p(limb((90, -180), (190, -160), (256, -196), 76, 62), PURP)
    with f.g("foot", (0, -20)):
        f.p(sym("0,-150 170,-140 290,-74 320,-22!24 160,0 0,2"), "#6a3cab")
    f.pair("eye_stalk", lambda: f.p(limb((44, -320), (56, -400), (84, -452), 50, 44), PURP), (44, -330))
    with f.g("head", (0, -90)):
        f.p(sym("0,-350 96,-334 136,-230 142,-110 84,-50 0,-44"), PURP)
        f.p(sym("0,-208 70,-214 122,-240 124,-160 76,-120 0,-112"), "#d9bff5", w=IN)
        if not f.maw(0, -168, 72):
            f.tooth(-52, -204, 34, 40)
            f.tooth(52, -204, 34, 40)
    f.pair("eyeball", lambda: f.p(el(88, -472, 62, 58), PURP), (84, -450))
    f.eyes(88, -468, 82, 74, tilt=.44)
    with f.g("weapon_club", at=(272, -196), rot=16):
        f.p(blob("-20,70!14 20,70!14 28,-60 74,-190 64,-300 0,-336 -64,-300 -74,-190 -28,-60"), WOOD, fl(el(-16, -250, 20, 26), "#7a452c") + fl(el(30, -180, 15, 18), "#7a452c"))
    with f.g("hand_R", at=(272, -190), rot=16, s=.98):
        f.grip(PURP, 1)
    return f


def tadling():
    f = Fig("mire_tadling", "Tadling", INK, "Half-grown and already furious; mostly face, with a tail that has not dropped off yet.")
    with f.g("tail", (90, -110)):
        f.p(blob("70,-150 170,-110 236,-180 214,-280 262,-344!20 316,-230 292,-90 190,-34 80,-50"), TEAL)
    f.feet(84, 120, 66, "#2c8c86", y=4)
    with f.g("body", (0, -60)):
        f.p(sym("0,-420 140,-396 214,-260 196,-120 110,-44 0,-36"), TEAL,
            fl(sym("0,-150 96,-140 150,-60 100,20 0,20"), PALE))
        if not f.maw(0, -176, 92):
            f.line("M-104 -176Q0 -226 104 -176", w=15)
            f.tooth(-62, -196, 34, 38)
            f.tooth(62, -196, 34, 38)
        f.eyes(82, -262, 112, 86, tilt=.46)
    with f.g("lily_hat", (0, -400)):
        f.p(blob("-222,-372 -150,-432 0,-452 150,-432 222,-372 196,-320 90,-306!10 36,-352!8 0,-300!10 -110,-306 -196,-324"), "#6fbf45")
        with f.g("lotus", at=(-18, -418)):
            f.p(blob(lobes(0, 0, [(12, 84), (52, 104), (90, 122), (128, 104), (168, 84)], 52, .24) + [(-30, 16, 12), (30, 16, 12)]), "#f590b8")
            f.p(blob("-34,10!12 -28,-52 0,-86!12 28,-52 34,10!12"), "#ffd0de", w=IN, sh=None)
    return f


def hexer():
    f = Fig("mire_hexer", "Mire Hexer", INK, "Toad witch: mouth from ear to ear, hat bigger than the spell book.")
    f.feet(76, 124, 60, "#2d7a4c")
    with f.g("arm_L", (-120, -250)):
        f.p(limb((-110, -250), (-210, -240), (-236, -190), 92, 76), PURP)
    with f.g("arm_R", (120, -250)):
        f.p(limb((110, -250), (210, -236), (262, -230), 92, 76), PURP)
    with f.g("cloak", (0, -60)):
        f.p(sym("0,-360 130,-330 190,-180 236,-56!26 110,-36 0,-44"), "#5f38a0",
            fl(blob("-70,-300!4 70,-300!4 120,0!4 -120,0!4"), "#d7ecae"))
    with f.g("head", (0, -280)):
        f.p([sym("0,-500 100,-510 210,-420 240,-320 160,-214 0,-192")], GREEN)
        f.p(blob("-206,-300 -100,-270 0,-262 100,-270 206,-300 186,-238 90,-206 0,-200 -90,-206 -186,-238"), "#d7ecae", w=IN)
        if not f.maw(0, -240, 120):
            f.tooth(-128, -278, 32, 34)
            f.tooth(128, -278, 32, 34)
        f.eyes(100, -348, 122, 86, tilt=.5)
    with f.g("hat", (0, -450)):
        f.p(blob("-170,-456!10 -130,-600 -150,-700 -240,-760!24 -120,-812 40,-760 120,-620 170,-456!10"), PURP, wrap(-506, 26, 160, LIME, INK, hw=170))
        f.p(sym("0,-446 180,-478 316,-508!30 300,-436 170,-388 0,-376"), PURP)
    with f.g("weapon_staff", at=(300, -230), rot=4):
        f.p(blob("17,206!14 -17,206!14 -20,-180 -10,-290 34,-338 74,-306 82,-262!16 116,-272!16 110,-350 40,-392 -34,-360 -56,-280 -54,-180 -17,20"), WOOD)
        with f.g("lantern", at=(100, -262)):
            f.p(box(-46, 22, 46, 116, 20), LIME, fl(blob("0,40 18,72 0,98 -18,72"), "#fbffd0"), sh=None)
            f.p(blob("-52,30!10 -30,-2!10 30,-2!10 52,30!10"), "#5b6486", sh=None)
            f.p(bar(-46, 118, 46, 118, 26), "#5b6486", sh=None)
    with f.g("hand_L", at=(-246, -162), flip=True, s=1.08):
        f.fist(GREEN)
    with f.g("hand_R", at=(296, -226), rot=4, s=1.08):
        f.grip(GREEN, 1)
    return f


ART = [eel, dartfly, shellback, tadling, hexer]
