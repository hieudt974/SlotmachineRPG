"""Campaign 4, Red Rock Hills: rust, safety yellow, ember orange."""
from .ekit import *

INK = "#3b1513"
ORANGE, YEL, BLUE, RED, WOOD, STEEL, PURP = "#ee8036", "#ffc62f", "#4a7fd6", "#df3d38", "#a2632f", "#cdd5e3", "#a466e0"
PEACH = "#f8c08a"


def lizard(f, y, w, skin, frill, teeth=(1, 1)):
    """Kobold face below the eyes: flat wide snout in the skin colour, pale lower jaw, slit nostrils."""
    drop = 26 * CUR.p.mouth if CUR.p else 0          # the lower jaw falls open
    with f.g("jaw", (0, y), at=(0, drop)):
        f.p(sym(f"0,{y + 8} {w * .9},{y + 2} {w * .82},{y + 50} {w * .4},{y + 74} 0,{y + 78}"), PEACH)
    if drop > 8:
        f.p(sym(f"0,{y - 10} {w * .74},{y - 6} {w * .66},{y + 34 + drop} 0,{y + 44 + drop}"), "#6e2030", w=0, sh=None)
    with f.g("snout", (0, y - 40)):
        f.p(sym(f"0,{y - 66} {w * .5},{y - 58} {w * .98},{y - 14} {w * 1.06},{y + 20} {w * .6},{y + 30} 0,{y + 26}"), skin)
        for s in (-1, 1):
            f.line(f"M{s * w * .30} {y - 32}L{s * w * .44} {y - 22}", "#7d2f22", 13)
            if teeth[s > 0]:
                f.tooth(s * w * .66, y + 18, 32, 38)


def frills(f, y, x, c):
    f.pair("frill", lambda: f.p(blob([(x - 40, y - 60, 10), (x + 66, y - 84, 20), (x + 42, y - 30, 8), (x + 74, y + 8, 20), (x + 20, y + 26, 8), (x - 40, y + 40, 10)]), c), (x, y))


def miner():
    f = Fig("rock_miner", "Kobold Miner", INK, "Day-shift kobold: helmet two sizes too big, swings first, digs later.", 1.0, -46)
    with f.g("tail", (90, -110)):
        f.p(limb((70, -110), (220, -70), (286, -190), 92, 30, 72), ORANGE)
    f.feet(74, 122, 76, "#7a3f2a")
    with f.g("arm_L", (-100, -230)):
        f.p(limb((-90, -224), (-170, -220), (-196, -166), 74, 60), ORANGE)
    with f.g("arm_R", (100, -230)):
        f.p(limb((90, -224), (170, -210), (262, -256), 74, 60), ORANGE)
    with f.g("body", (0, -80)):
        f.p(sym("0,-320 110,-300 148,-190 134,-86 60,-56 0,-50"), ORANGE,
            fl("M-200 -196H-70V-300H70V-196H200V0H-200Z", INK) + fl("M-200 -184H-58V-300H58V-184H200V0H-200Z", BLUE))
        f.pair("button", lambda: f.p(el(58, -186, 15), YEL, w=IN - 2, sh=None))
    frills(f, -340, 186, RED)
    with f.g("head", (0, -260)):
        f.p(sym("0,-520 140,-500 192,-380 164,-268 90,-222 0,-214"), ORANGE)
        f.eyes(84, -386, 108, 80, tilt=.48)
        lizard(f, -282, 104, ORANGE, RED)
    with f.g("helmet", (0, -466), at=(0, -26)):
        f.p(sym("0,-648 130,-618 206,-510 208,-430!20 0,-404"), YEL)
        f.p(sym("0,-448 130,-462 236,-496!30 232,-438!20 130,-404 0,-390"), YEL, sh=None)
        with f.g("lamp", (0, -520)):
            f.p(el(0, -510, 58, 54), "#8b93aa")
            f.p(el(0, -510, 32, 30), "#fff6c8", w=IN, sh=None)
    with f.g("weapon_pickaxe", at=(294, -272), rot=16):
        f.p(bar(0, 130, 0, -270, 34), WOOD)
        f.p(sym("0,-318 78,-302 150,-246 186,-176!16 110,-216 40,-232 0,-234"), STEEL)
    with f.g("hand_L", at=(-206, -140), flip=True):
        f.fist(ORANGE)
    with f.g("hand_R", at=(294, -268), rot=16):
        f.grip(ORANGE, 1)
    return f


def blaster():
    f = Fig("rock_blaster", "Kobold Blaster", INK, "Has blown himself up before and enjoyed it: hair still standing, one eye wider than the other.")
    HAIR, SKIN = "#4a3a4c", "#dc4a3a"
    with f.g("tail", (-80, -110)):
        f.p(limb((-60, -110), (-200, -70), (-262, -190), 84, 28, 66), SKIN)
    f.feet(62, 108, 78, "#7a3f2a")
    with f.g("arm_L", (-90, -230)):
        f.p(limb((-80, -226), (-176, -220), (-196, -262), 66, 54), SKIN)
    with f.g("arm_R", (90, -240)):
        f.p(limb((80, -240), (236, -256), (266, -350), 66, 54), SKIN)
    with f.g("body", (0, -80)):
        f.p(sym("0,-320 92,-300 126,-190 112,-84 50,-56 0,-52"), SKIN,
            fl("M-160 -330L-110 -330L170 -90L170 -30Z", INK) + fl("M-160 -312L-122 -330L170 -74L170 -30L150 -40Z", YEL) + wrap(-96, 8, 100, "#7a3f2a", INK, 0, 140))
    with f.g("hair", (0, -520)):
        f.p(blob(lobes(0, -470, [(6, 210), (38, 244), (70, 262), (104, 254), (140, 252), (174, 210)], 150, .22, 10) + [(-140, -400, 20), (140, -400, 20)]), HAIR)
    frills(f, -350, 170, YEL)
    with f.g("head", (0, -280)):
        f.p(sym("0,-540 130,-516 178,-400 154,-282 86,-232 0,-224"), SKIN, fl(sym("0,-600 260,-600 260,-470 120,-486 0,-476"), HAIR))
        for name, x, y, w, h, flip in (("eye_small", 76, -388, 88, 72, True), ("eye_big", 82, -392, 112, 104, False)):
            f.eye(name, x, y, w, h, .44, flip)
        lizard(f, -290, 98, SKIN, YEL, teeth=(0, 1))
    with f.g("weapon_dynamite", at=(276, -424), rot=12):
        with f.g("fuse", (0, -110)):
            f.line("M0 -100Q4 -160 44 -166", INK, 30)
            f.line("M0 -100Q4 -160 44 -166", CREAM, 9)
            f.p(blob(cog(62, -176, [(a, 48) for a in range(0, 360, 60)], 24, 10, 6)), "#ffab2e", fl(el(62, -176, 15), "#fff3b0"), sh=None, w=IN)
        for i, x in enumerate((-50, 50, 0)):
            with f.g(f"stick_{i + 1}"):
                f.p(box(x - 30, -112 + (12 if x == 0 else 0), x + 30, 74 + (12 if x == 0 else 0), 18), RED)
        f.p(blob("-88,-38!10 0,-26 88,-38!10 88,6!10 0,20 -88,6!10"), CREAM, sh=None)
    with f.g("hand_L", at=(-202, -290), flip=True, rot=-10):
        f.fist(SKIN)
    with f.g("hand_R", at=(268, -382), rot=12):
        f.grip(SKIN, 1)
    return f


def boulderback():
    f = Fig("rock_boulderback", "Boulderback", INK, "A hill with a bad temper. Slow, low, and not moving for anybody.")
    ROCK = "#9a5c40"
    f.pair("crystal_side", lambda: f.p(blob("104,-500!10 156,-640!14 226,-700!16 266,-620!14 262,-430!10"), ORANGE, fl("M226 -720L180 -400H320V-720Z", dark(ORANGE)), sh=None), (190, -480))
    with f.g("crystal_top", (0, -540)):
        f.p(blob("-74,-530!10 -62,-690!14 0,-770!16 62,-690!14 74,-530!10"), ORANGE, fl("M0 -800V-480H100V-800Z", dark(ORANGE)), sh=None)
    f.pair("back_leg", lambda: f.p(blob("210,-170 316,-170 344,-50 330,-14!20 226,-14!20"), "#d99a2c"), (260, -150))
    with f.g("shell", (0, -160)):
        f.p(sym("0,-586 170,-556 312,-400 346,-220 290,-130 0,-110"), ROCK, wrap(-206, 34, 130, CREAM, INK, 0, 380))
        for x, y, r in ((-190, -400, 46), (196, -370, 38), (60, -486, 34)):
            f.flat(el(x, y, r, r * .72), "#7c4434")
    f.pair("front_leg", lambda: f.p(blob("108,-190 226,-190 256,-60 244,0!22 104,0!22 96,-60"), YEL, sh=(0, -20)), (166, -180))
    with f.g("head", (0, -170)):
        f.p(sym("0,-360 116,-340 168,-230 136,-110 70,-66 0,-60"), YEL)
        f.eyes(76, -240, 104, 78, tilt=.5)
        if not f.maw(0, -132, 74):
            f.line("M-84 -136Q0 -172 84 -136")
        f.flat(el(-22, -190, 9, 12), "#8a5215")
        f.flat(el(22, -190, 9, 12), "#8a5215")
    return f


def bat():
    f = Fig("rock_bat", "Ember Bat", INK, "Hot coal with wings; hovers, so its feet stay off the ground.")
    BODY = "#54395f"
    f.pair("wing", lambda: f.p(blob("90,-420!10 190,-560 330,-640!22 440,-520 452,-330!20 380,-372 340,-300!16 262,-352 210,-262!16 100,-300!10"), "#9a55cf",
                               ln("M120 -410Q240 -500 330 -620", dark("#9a55cf"), 14)), (100, -380))
    f.pair("ear", lambda: f.p(blob("36,-470!10 70,-560 128,-630!22 160,-540 150,-430!10"), BODY, fl(blob("74,-480!8 92,-540 124,-586!12 132,-520 126,-450!8"), ORANGE)), (90, -470))
    f.pair("claw", lambda: f.p(blob("26,-210 80,-210 86,-150!16 54,-136 22,-150!16"), ORANGE), (54, -200))
    with f.g("body", (0, -340)):
        f.p(sym("0,-510 120,-486 176,-360 134,-222 0,-176"), BODY,
            fl(blob("-150,-160!4 -120,-262 -76,-226!8 -44,-290 0,-240!8 44,-290 76,-226!8 120,-262 150,-160!4 0,-100"), ORANGE))
        f.eyes(74, -376, 108, 88, tilt=.48)
        if not f.maw(0, -272, 66):
            f.tooth(-32, -302, 34, 42)
            f.tooth(32, -302, 34, 42)
    return f


def foreman():
    f = Fig("rock_foreman", "Drill Foreman", INK, "Belly, clipboard voice, and a drill where the paperwork should be.", 1.0, -30)
    with f.g("backpack_tank", (-160, -330)):
        f.p(blob("-276,-470!10 -240,-520 -170,-520 -136,-470!10 -130,-200!20 -282,-200!20"), RED, wrap(-430, 8, 34, STEEL, INK, -206, 90))
    with f.g("tail", (90, -100)):
        f.p(limb((60, -100), (216, -50), (290, -130), 96, 32, 76), ORANGE)
    f.feet(104, 156, 80, "#7a3f2a")
    with f.g("arm_L", (-170, -280)):
        f.p(limb((-164, -290), (-268, -270), (-268, -180), 100, 82), ORANGE)
    with f.g("arm_R", (170, -290)):
        f.p(limb((164, -290), (240, -270), (296, -280), 104, 96), ORANGE)
    with f.g("body", (0, -90)):
        f.p(sym("0,-420 160,-390 226,-240 190,-104 90,-58 0,-50"), ORANGE,
            fl("M-300 -230H-112V-420H112V-230H300V0H-300Z", INK) + fl("M-300 -218H-100V-420H100V-218H300V0H-300Z", "#8a4f33"))
        f.p(box(-62, -200, 62, -108, 20), "#a9684a", w=IN, sh=None)
    frills(f, -420, 206, RED)
    with f.g("head", (0, -360)):
        f.p(sym("0,-600 154,-576 212,-460 186,-340 104,-290 0,-282"), ORANGE)
        f.eyes(90, -446, 114, 84, tilt=.48)
        lizard(f, -352, 122, ORANGE, RED)
    with f.g("helmet", (0, -530), at=(0, -30)):
        with f.g("siren", (0, -700)):
            f.p(blob("-46,-690!10 -40,-760 0,-778 40,-760 46,-690!10"), RED)
        f.p(sym("0,-712 140,-684 224,-580 228,-506!20 0,-478"), YEL)
        f.p(sym("0,-520 140,-534 262,-570!30 256,-506!20 140,-474 0,-460"), YEL, sh=None)
        with f.g("lamp", (0, -590)):
            f.p(el(0, -588, 58, 54), "#8b93aa")
            f.p(el(0, -588, 32, 30), "#fff6c8", w=IN, sh=None)
    with f.g("weapon_drill", at=(348, -300), rot=9):
        f.p(blob("-96,-120!14 0,-140 96,-120!14 56,-250 0,-392!16 -56,-250"), STEEL,
            "".join(ln(f"M-130 {y}Q0 {y + 40} 130 {y - 50}", "#8f9ab5", 22) for y in (-150, -220, -290)), sh=(-16, 0))
        f.p(blob("-106,-132!18 0,-112 106,-132!18 104,40!30 0,66 -104,40!30"), YEL, wrap(-34, 10, 30, "#8b93aa", INK, 0, 120))
    with f.g("hand_L", at=(-270, -142), flip=True, s=1.2):
        f.fist(ORANGE)
    return f


def geode():
    f = Fig("rock_geode", "Geode Golem", INK, "Rough outside, sparkling inside, zero small talk: knuckles before words.")
    ROCK, PINK = "#94583f", "#ff9ed0"
    def cr(x, y, w, h, r):
        with f.g(f"crystal_{f.k}", at=(x, y), rot=r):
            f.p(blob([(-w / 2, 0, 8), (-w * .5, -h * .72, 16), (0, -h, 16), (w * .5, -h * .72, 16), (w / 2, 0, 8)]), PURP,
                fl(f"M0 {-h - 40}V20H200V{-h - 40}Z", dark(PURP)), sh=None)
    with f.g("crystals", (0, -560)):
        for a in ((-176, -470, 92, 190, -38), (176, -470, 92, 190, 38), (-112, -550, 96, 190, -20), (112, -550, 96, 190, 20), (0, -580, 116, 230, 0)):
            cr(*a)
    f.feet(98, 156, 96, "#7c4434")
    f.pair("arm", lambda: f.p(limb((190, -450), (340, -420), (322, -250), 150, 120), ROCK), (210, -430))
    with f.g("body", (0, -120)):
        f.p(sym("0,-620!30 150,-600!60 256,-460!50 226,-250 180,-110!50 0,-80"), ROCK)
        with f.g("geode_core", (0, -190)):
            f.p(blob("-116,-230!24 0,-262 116,-230!24 126,-150 70,-108!20 0,-100 -70,-108!20 -126,-150"), CREAM, sh=None)
            f.p(blob("-78,-206!18 0,-228 78,-206!18 82,-156 40,-134 -40,-134 -82,-156"), PURP, fl(blob("-30,-206!6 14,-212!6 -6,-150!6 -40,-160!6"), "#d3a8f5"), w=0, sh=None)
    with f.g("face", (0, -430)):
        f.p(blob("-176,-500!24 0,-470 176,-500!24 170,-384 80,-344 0,-338 -80,-344 -170,-384"), "#4b2b2c", w=IN, sh=None)
        f.eyes(78, -414, 108, 78, tilt=.46, c=PINK)
    def rock():
        f.p(blob("-100,-74!34 -10,-116!30 100,-84!34 124,20 84,104!34 -40,112!34 -122,40!34"), ROCK, sh=(0, -26))
    with f.g("fist_L", at=(-330, -152), flip=True, rot=0):
        rock()
    with f.g("fist_R", at=(330, -176)):
        rock()
    return f


ART = [miner, blaster, boulderback, bat, foreman, geode]
