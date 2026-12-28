"""Campaign 5, Howling Woods: moonlit indigo, bark brown, ghost teal."""
from .ekit import *

INK = "#271c3d"
FUR, FURL, PURP, BARK, LEAF, GOLD, PINK, CYAN = "#6672ab", "#ccd2ee", "#7e4cc4", "#99623f", "#6cb845", "#ffc53a", "#ff8fc8", "#b8f3ff"


def wolf():
    f = Fig("howl_wolf", "Dire Wolf", INK, "Shoulders up, head down: always one step from jumping.")
    with f.g("tail", (120, -300)):
        f.p(blob("90,-300 190,-330 250,-440 238,-540!24 330,-470 346,-350 280,-240 130,-210"), FUR, fl(blob("210,-470 280,-460 360,-420 360,-600 200,-600"), FURL))
    f.pair("hind_leg", lambda: f.p(blob("130,-190 226,-190 244,-60 226,-22!18 132,-22!18"), "#505a90"), (180, -170))
    with f.g("back", (0, -260)):
        f.p(sym("0,-590 130,-556 232,-400 230,-220 150,-110 0,-100"), FUR)
    f.pair("fore_leg", lambda: f.p(blob("52,-190 160,-190 172,-60 176,0!22 48,0!22 46,-60"), FURL, sh=(0, -22)), (106, -190))
    with f.g("chest_tuft", (0, -230)):
        f.p(blob("-128,-250!10 0,-230 128,-250!10 116,-150 56,-136!10 0,-64!22 -56,-136!10 -116,-150"), "#505a90")
    f.pair("ear", lambda: f.p(blob("56,-464!10 100,-534 162,-600!22 184,-504 172,-400!10"), FUR, fl(blob("94,-464!8 116,-514 148,-548!12 158,-484 150,-424!8"), "#4a3f72")), (110, -430))
    with f.g("head", (0, -310), at=(0, -34)):
        f.p(sym("0,-460 116,-440 186,-350 214,-262!20 130,-206 70,-140 0,-126"), FUR)
        f.eyes(84, -334, 108, 80, tilt=.5)
        with f.g("muzzle", (0, -230)):
            f.maw(0, -146, 62)
            f.tooth(-48, -166, 36, 52)
            f.tooth(48, -166, 36, 52)
            f.p(sym("0,-304 44,-290 86,-210 70,-162 0,-152"), FURL)
            f.p(sym("0,-296 40,-290 34,-250 0,-236"), INK, w=0, sh=None)
    return f


def owl():
    f = Fig("howl_owl", "Owl Witch", INK, "Night school headmistress; hovers on spread wings, feet tucked.")
    BR, CR = "#a8683c", "#f7dfb3"
    f.pair("wing", lambda: f.p(blob("90,-400!10 210,-520 340,-560 440,-520 440,-436 364,-404!8 416,-370 396,-306 304,-306!8 330,-270 292,-222 190,-240 90,-270!10"), BR), (110, -340))
    f.pair("claw", lambda: f.p(blob("30,-150 100,-150 112,-92!16 66,-76 20,-92!16"), "#f08a30"), (64, -140))
    with f.g("body", (0, -300)):
        f.p(sym("0,-540 130,-510 178,-370 152,-190 80,-118 0,-110"), BR,
            fl(sym("0,-300 96,-290 116,-180 60,-90 0,-80"), CR) + "".join(ln(f"M{x - 22} {y}Q{x} {y + 22} {x + 22} {y}", "#d9a566", 11) for x, y in ((-38, -214), (38, -214), (0, -170))))
    with f.g("face", (0, -390)):
        f.p([el(-82, -372, 88, 82), el(82, -372, 88, 82)], CR, sh=None)
        f.eyes(82, -368, 106, 90, tilt=.46)
        f.p(blob("-32,-340!12 0,-360 32,-340!12 0,-256!14"), GOLD)
    with f.g("hat", (0, -500)):
        f.p(blob("-134,-486!10 -96,-620 -20,-740 100,-800 210,-744!24 132,-712 116,-640 134,-486!10"), PURP, wrap(-548, 22, 150, GOLD, INK, 0, 150))
        f.p(sym("0,-494 140,-520 268,-556!28 250,-484 140,-434 0,-420"), PURP)
    return f


def stump():
    f = Fig("howl_stump", "Hollow Stump", INK, "The forest landlord. Cut down once, still holds the grudge.")
    f.pair("arm", lambda: f.p(limb((170, -320), (286, -330), (300, -240), 74, 66), BARK), (180, -320))
    with f.g("twig", (110, -570)):
        f.p(limb((90, -540), (120, -590), (150, -640), 36, 26), BARK)
        with f.g("leaf_a", at=(150, -640), rot=62):
            f.leaf(LEAF, 140, 90)
        with f.g("leaf_b", at=(142, -634), rot=-24):
            f.leaf(LEAF, 104, 70)
    with f.g("trunk", (0, -60)):
        f.p(blob("-196,-530 0,-560 196,-530 186,-330 206,-180 300,-66 316,-10!28 214,-30!12 150,8!28 70,-28!12 0,14!28 -70,-28!12 -150,8!28 -214,-30!12 -316,-10!28 -300,-66 -206,-180 -186,-330"), BARK,
            ln("M-150 -420V-280M156 -330V-200", dark(BARK), 14))
    with f.g("cut_top", (0, -530)):
        f.p(el(0, -532, 200, 66), "#edc48a", ln(el(0, -532, 118, 36), "#c48f56", 11) + ln(el(0, -532, 44, 13), "#c48f56", 11), sh=None)
    with f.g("face", (0, -330)):
        f.eyes(82, -366, 118, 88, tilt=.46, c=CYAN)
        o = 26 * CUR.p.mouth if CUR.p else 0
        f.p(blob([(-104, -250 - o * .3, 24), (0, -268 - o * .5, None), (104, -250 - o * .3, 24), (84, -150 + o, None), (0, -130 + o, None), (-84, -150 + o, None)]), "#3b2030", w=IN, sh=None)
        f.tooth(-46, -258 - o * .4, 46, 46)
        f.tooth(40, -142 + o, 46, -46)
    def knob():
        f.p(blob("-74,-60!26 0,-88 76,-58!26 92,16 58,80!26 -30,84!26 -90,28!26"), BARK)
    with f.g("fist_L", at=(-304, -180), flip=True):
        knob()
    with f.g("fist_R", at=(304, -204)):
        knob()
    return f


def wisp():
    f = Fig("howl_wisp", "Wisp", INK, "A cold little flame that thinks it is a wildfire; floats, no feet.")
    B, L = "#5cbdf0", "#c9f3ff"
    f.pair("hand", lambda: f.p(blob("150,-280!10 214,-330 270,-372 306,-330 282,-262 216,-222 150,-220!10"), B), (160, -250))
    with f.g("flame", (0, -150)):
        f.p(blob("0,-110 -130,-150 -186,-270 -160,-390 -196,-500!18 -110,-470 -60,-560 -10,-690!18 70,-610 90,-500 130,-470 176,-540!18 178,-400 188,-270 130,-150"), B,
            fl(blob("0,-90 -100,-140 -138,-240 -106,-350 -40,-420 0,-500!10 50,-420 108,-350 138,-240 100,-140"), L), sh=None)
        f.eyes(74, -300, 108, 88, tilt=.48)
        if not f.maw(0, -196, 50, False):
            f.p(blob("-40,-216!14 40,-216!14 26,-166 -26,-166"), INK, w=0, sh=None)
    return f


def sprout():
    f = Fig("howl_sprout", "Sprout", INK, "Born from the stump five seconds ago, already picking a fight.")
    f.feet(64, 98, 56, "#7a4a33")
    with f.g("shoot", (0, -330)):
        f.p(bar(0, -300, 0, -410, 30), LEAF, sh=None)
        with f.g("leaf_L", at=(-4, -400), rot=-52):
            f.leaf(LEAF, 224, 140)
        with f.g("leaf_R", at=(4, -400), rot=46):
            f.leaf(LEAF, 200, 128)
    f.pair("hand", lambda: f.p(el(196, -144, 40, 38), BARK), (170, -150))
    with f.g("body", (0, -50)):
        f.p(sym("0,-356 130,-326 196,-196 146,-66 70,-38 0,-34"), BARK, fl(el(-104, -278, 24, 16), "#bd8258"))
        f.eyes(76, -204, 114, 90, tilt=.46, c=CYAN)
        if not f.maw(0, -112, 52):
            f.line("M-40 -112Q0 -138 40 -112", w=14)
    return f


def banshee():
    f = Fig("howl_banshee", "Banshee", INK, "Opera star of the graveyard, permanently on her high note; floats above the ground.")
    SK, VEIL = "#7fd6b8", "#eceafb"
    with f.g("veil_back", (0, -560)):
        f.p(blob("0,-700 150,-660 220,-520 236,-360 330,-250!24 236,-230!12 210,-140!24 120,-190 -120,-190 -210,-140!24 -236,-230!12 -330,-250!24 -236,-360 -220,-520 -150,-660"), VEIL)
    f.pair("sleeve", lambda: f.p(blob("90,-330!10 190,-370 286,-440 330,-380 292,-292!18 190,-262 90,-250!10"), PURP), (110, -300))
    with f.g("dress", (0, -330)):
        f.p(blob("-104,-350 0,-370 104,-350 150,-220 206,-100!26 130,-128!12 84,-62!26 0,-112!12 -84,-62!26 -130,-128!12 -206,-100!26 -150,-220"), PURP)
        f.p(el(0, -290, 30, 30), PINK, w=IN, sh=None)
    with f.g("head", (0, -380)):
        f.p(sym("0,-640 130,-610 178,-500 150,-390 80,-330 0,-322"), SK)
        f.eyes(80, -498, 112, 88, tilt=.44, c=PINK)
        o = 22 * CUR.p.mouth if CUR.p else 0
        f.p(blob([(0, -444 - o * .6, None), (52 + o * .5, -430, None), (60 + o * .5, -380, None), (36 + o * .4, -338 + o, None), (0, -330 + o, None), (-36 - o * .4, -338 + o, None), (-60 - o * .5, -380, None), (-52 - o * .5, -430, None)]), "#3b1f4a", w=IN, sh=None)
    with f.g("veil_front", (0, -640)):
        f.p(blob("0,-706 130,-680 206,-560 208,-440!20 160,-430!16 140,-540 70,-590 0,-600 -70,-590 -140,-540 -160,-430!16 -208,-440!20 -206,-560 -130,-680"), VEIL)
    with f.g("crown", at=(0, -640)):
        f.crown(200, 134, c="#b07ae8", gem=PINK)
    def hand():
        f.p(blob("-40,44!12 -58,-10 -44,-70 0,-90 44,-70 58,-10 40,44!12"), SK)
    with f.g("hand_L", at=(-318, -430), rot=-16):
        hand()
    with f.g("hand_R", at=(318, -430), rot=16):
        hand()
    return f


def werewolf():
    f = Fig("howl_werewolf", "Werewolf", INK, "Skipped every leg day: arms to the floor, head sunk between the shoulders.")
    B = "#5868a8"
    with f.g("tail", (150, -200)):
        f.p(blob("120,-240 230,-230 300,-150 392,-170!24 370,-80 270,-60 130,-120"), B)
    f.feet(92, 150, 84, B, leg=20, claws=(-30, 12, 50))
    f.pair("arm", lambda: f.p(limb((190, -460), (346, -400), (326, -220), 160, 112, 146), B), (210, -450))
    with f.g("body", (0, -120)):
        f.p(sym("0,-600!40 170,-590 268,-460 220,-250 150,-110 0,-96"), B, fl(sym("0,-360 96,-350 120,-230 90,-150 0,-140"), FURL) + wrap(-196, 14, 160, PURP, INK, 0, 230))
    f.pair("ear", lambda: f.p(blob("56,-640!10 104,-720 170,-790!24 194,-680 176,-560!10"), B, fl(blob("94,-640!8 120,-694 158,-736!12 168,-660 156,-586!8"), "#e78fae")), (116, -640))
    with f.g("head", (0, -440)):
        f.p(sym("0,-680 120,-656 190,-550 206,-460!20 120,-400 70,-330 0,-316"), B)
        f.eyes(94, -536, 122, 90, tilt=.5)
        with f.g("muzzle", (0, -400)):
            f.maw(0, -336, 74)
            f.tooth(-56, -354, 42, 54)
            f.tooth(56, -354, 42, 54)
            f.p(sym("0,-500 54,-484 104,-400 86,-348 0,-336"), FURL)
            f.p(sym("0,-492 48,-484 42,-438 0,-422"), INK, w=0, sh=None)
    def paw():
        for x in (-56, 0, 56):
            f.p(blob([(x - 20, 40, None), (x + 20, 40, None), (x, 112, 10)]), CREAM, w=IN + 2, sh=None)
        f.p(blob("-78,-60 0,-84 80,-58 100,10 70,62 0,70 -70,62 -100,10"), B)
    with f.g("paw_L", at=(-334, -166), flip=True, rot=4):
        paw()
    with f.g("paw_R", at=(338, -196), rot=-6):
        paw()
    return f


ART = [wolf, owl, stump, wisp, sprout, banshee, werewolf]
