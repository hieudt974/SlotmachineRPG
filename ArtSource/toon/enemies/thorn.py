"""Campaign 1, Redthorn Glade: berry reds, nut browns, leaf greens."""
from .ekit import *

INK = "#3a1512"
RED, NUT, LEAF, SKIN, WOOD, STEEL, GOLD = "#e5403c", "#b5703a", "#5fa83c", "#93c544", "#a2632f", "#cfd6e4", "#ffc23a"


def goblin():
    f = Fig("thorn_goblin", "Thorn Goblin", INK, "Cocky scrapper: a berry pulled over the head as a cap, ears wider than the body.")
    f.feet(72, 118, 84, "#6b3b2a")
    with f.g("arm_L", (-90, -200)):
        f.p(limb((-84, -196), (-160, -190), (-184, -140), 74, 60), SKIN)
    with f.g("arm_R", (90, -200)):
        f.p(limb((84, -190), (170, -176), (232, -210), 74, 60), SKIN)
    with f.g("body", (0, -80)):
        f.p(sym("0,-300 96,-280 138,-180 128,-84 60,-58 0,-54"), "#8a4f2d")
    f.pair("ear", lambda: f.p(blob("150,-410 262,-458 408,-476!30 372,-374 280,-312 150,-306"), SKIN,
                              fl(blob("180,-382 280,-426 366,-440!20 338,-378 262,-340 180,-336"), "#e98a62")), (190, -360))
    with f.g("head", (0, -250)):
        f.p(sym("0,-520 150,-500 220,-386 204,-262 112,-190 0,-180"), SKIN)
        if not f.maw(0, -222, 70):
            f.line("M-92 -232Q0 -200 92 -232")
            f.tooth(-56, -222, 34, -34)
            f.tooth(56, -222, 34, -34)
        f.eyes(80, -322, 104, 82, tilt=.5)
    with f.g("cap", (0, -400)):
        with f.g("leaf", at=(16, -614), rot=38):
            f.leaf(LEAF, 150, 96)
        f.p(sym("0,-634 128,-608 218,-508 242,-398!34 120,-378 0,-366"), RED, fl(el(-104, -534, 38, 24), "#f4766a"))
    with f.g("hand_L", at=(-196, -118), flip=True):
        f.fist(SKIN)
    with f.g("weapon_cleaver", at=(256, -226), rot=22):
        f.p(bar(0, 62, 0, -60, 34), WOOD)
        f.p(blob("-46,-60!16 40,-60!16 72,-120 78,-236!22 -34,-254!22"), STEEL)
        f.flat(el(42, -212, 13), INK)
    with f.g("hand_R", at=(256, -226), rot=22):
        f.grip(SKIN, 1)
    return f


def archer():
    f = Fig("thorn_archer", "Thorn Archer", INK, "Sly sniper: acorn cap over the brows, chin buried in a red scarf.")
    f.feet(58, 104, 80, "#5a3a2c")
    with f.g("arm_L", (-90, -230)):
        f.p(limb((-80, -220), (-150, -216), (-172, -176), 70, 58), RED)
    with f.g("arm_R", (90, -230)):
        f.p(limb((80, -220), (150, -222), (222, -214), 70, 58), RED)
    with f.g("body", (0, -80)):
        f.p(sym("0,-330 84,-310 122,-200 134,-84!30 60,-58 0,-52"), "#7c4a2c")
    with f.g("head", (0, -300)):
        f.p(sym("0,-560 150,-540 186,-400 160,-280 0,-252"), "#4a2620", sh=None)
        f.eyes(74, -362, 104, 78, tilt=.5)
    with f.g("scarf", (0, -290)):
        f.p(blob("-186,-342 -90,-298 0,-286 90,-298 186,-342 206,-286 150,-220 76,-196 44,-196 82,-104!22 8,-96!22 -20,-190 -110,-210 -196,-270"), RED)
    with f.g("cap", (0, -440)):
        with f.g("stem", at=(0, -634)):
            f.p(blob("-26,20!10 -22,-44 -4,-92 44,-116!16 58,-74!16 30,-54 26,20!10"), WOOD)
        f.p(sym("0,-658 122,-634 212,-542 234,-440!44 120,-414 0,-402"), NUT,
            fl(sym("0,-468 130,-480 270,-508 270,-360 0,-360"), dark(NUT)), sh=None)
    with f.g("arrow", at=(-196, -146), rot=-14):
        f.p(bar(0, 80, 0, -130, 18), "#d9a066", sh=None)
        f.p(blob("-34,-122!8 34,-122!8 0,-196!12"), STEEL)
        f.p(blob("0,44!8 34,80!12 26,114!12 0,96!8 -26,114!12 -34,80!12"), LEAF, sh=None)
    with f.g("hand_L", at=(-196, -146), flip=True):
        f.fist(SKIN)
    with f.g("weapon_bow", at=(252, -214), rot=8):
        pull = CUR.p is not None and CUR.p.clip == "attack" and CUR.p.t < .3
        d = "M-46 -204L-150 0L-46 204" if pull else "M-46 -204L-46 204"
        f.line(d, INK, 26)
        f.line(d, CREAM, 9)
        if pull:
            f.p(bar(-160, 0, 120, 0, 18), "#d9a066", sh=None)
            f.p(blob("116,-34!8 116,34!8 188,0!12"), STEEL)
        f.p(blob("-58,-226!12 -26,-232!14 40,-122 56,0 40,122 -26,232!14 -58,226!12 2,112 16,0 2,-112"), "#b23530", sh=None)
    with f.g("hand_R", at=(280, -210), rot=8):
        f.grip(SKIN, 1)
    return f


def sentry():
    f = Fig("thorn_sentry", "Thorn Sentry", INK, "Walking nut: as wide as tall, hides behind an oversized wooden shield.")
    f.feet(98, 142, 84, "#5a3a2c")
    with f.g("arm_R", (200, -240)):
        f.p(limb((180, -240), (250, -240), (286, -200), 92, 76), "#d7924c")
    with f.g("body", (0, -90)):
        f.p(sym("0,-440 170,-420 236,-280 218,-130 110,-56 0,-48"), "#d7924c")
    with f.g("head", (0, -330)):
        f.p(sym("0,-540 190,-500 222,-360 176,-256 0,-232"), "#4a2620", sh=None)
        f.eyes(80, -332, 112, 84, tilt=.5)
    with f.g("cap", (0, -430)):
        with f.g("stem", at=(0, -600)):
            f.p(blob("-34,20!10 -28,-34 -8,-66 40,-78!18 50,-30!16 34,20!10"), WOOD)
        f.p(sym("0,-612 160,-588 270,-496 300,-410!50 160,-378 0,-366"), NUT,
            fl(sym("0,-432 170,-448 330,-490 330,-320 0,-320"), dark(NUT)), sh=None)
    with f.g("shield", at=(-206, -152)):
        f.p(el(0, 0, 146, 138), WOOD)
        f.p(el(0, -4, 106, 98), "#dba964", sh=None)
        with f.g("emblem", at=(0, 62)):
            f.p(blob("0,0!10 44,-50 0,-132!14 -44,-50"), RED, w=IN, sh=None)
    with f.g("weapon_spear", at=(300, -190), rot=9):
        f.p(bar(0, 140, 0, -330, 32), WOOD)
        f.p(blob("-52,-330!14 0,-306 52,-330!14 44,-400 0,-484!16 -44,-400"), STEEL)
        f.p(bar(-34, -318, 34, -318, 40), RED, sh=None)
    with f.g("hand_R", at=(300, -190), rot=9, s=1.12):
        f.grip(SKIN, 1)
    return f


def briar():
    f = Fig("thorn_briar", "Briarling", INK, "Angry pincushion on four paws: thorn ball first, face second.")
    with f.g("back_thorns", (0, -200)):
        f.p(blob(lobes(0, -200, [(-8, 270), (24, 312), (57, 318), (90, 338), (123, 318), (156, 312), (188, 270)], 214, .2)
                 + [(-170, -60, 40), (170, -60, 40)]), RED)
    f.feet(156, 104, 66, "#8a4a2c", y=-16, step=0)
    with f.g("front_thorns", (0, -180)):
        f.p(blob(lobes(0, -160, [(8, 254), (40, 262), (73, 272), (107, 272), (140, 262), (172, 254)], 196, .2)
                 + [(-190, -56, 60), (0, -30, None), (190, -56, 60)]), "#a5532f")
    with f.g("face", (0, -130)):
        f.p(sym("0,-250!30 70,-226 150,-214 176,-130 130,-46 0,-32"), "#f0bd84")
        f.eyes(70, -158, 92, 70, tilt=.46)
        if not f.maw(0, -66, 38):
            f.tooth(-19, -70, 32, 34)
            f.tooth(19, -70, 32, 34)
        f.p(el(0, -98, 34, 24), INK, w=0, sh=None)
    f.pair("front_paw", lambda: f.p(el(112, -22, 48, 34), "#8a4a2c"), (112, -40))
    return f


def shroom():
    f = Fig("thorn_shroom", "Elder Shroom", INK, "Grumpy grandpa under a parasol-sized cap; the brows do the talking.")
    STEM = "#f3dcb4"
    f.feet(84, 136, 76, "#8a5a3a")
    with f.g("arm_L", (-160, -230)):
        f.p(limb((-160, -226), (-240, -220), (-262, -170), 84, 68), STEM)
    with f.g("arm_R", (160, -230)):
        f.p(limb((160, -226), (240, -216), (306, -216), 84, 68), STEM)
    with f.g("body", (0, -90)):
        f.p(sym("0,-500 160,-470 192,-300 208,-130 130,-52 0,-44"), STEM)
    with f.g("leaf_cloak", (0, -250)):
        for n, x, r in (("a", -146, 26), ("b", 146, -26), ("c", 0, 0)):
            with f.g("cloak_leaf_" + n, at=(x, -262), rot=180 + r):
                f.leaf("#4f9a3c", 196, 176)
        f.p(sym("0,-262 100,-272 204,-304 226,-246 116,-200 0,-188"), LEAF)
        f.p(el(0, -224, 32, 30), GOLD, w=IN, sh=None)
    with f.g("face", (0, -340)):
        f.eyes(78, -356, 100, 74, tilt=.4)
        f.p(el(0, -318, 44, 34), "#e8a878", w=IN, sh=None)
        f.pair("brow", lambda: f.p(blob("16,-372 70,-420 156,-446!20 178,-410!18 110,-380 40,-346"), "#fffaf0", sh=None), (30, -380))
    with f.g("cap", (0, -460)):
        f.p(sym("0,-790 160,-762 282,-640 322,-508 268,-440 140,-426 0,-420"), "#e23b3b",
            fl(sym("0,-466 160,-472 400,-526 400,-360 0,-360"), "#f3cf9e") + ln("M-400 -526Q-190 -472 0 -466Q190 -472 400 -526", INK, 13), sh=None)
        f.flat(el(-14, -690, 74, 52), CREAM)
        f.flat(el(-190, -588, 50, 46), CREAM)
        f.flat(el(180, -606, 58, 50), CREAM)
        f.flat(el(10, -534, 44, 28), CREAM)
    with f.g("weapon_staff", at=(346, -216), rot=5):
        f.p(blob("-20,192!16 20,192!16 24,0 20,-150 66,-206 82,-288!18 44,-300!14 32,-236 0,-198 -36,-240 -44,-310!14 -82,-300!18 -72,-206 -22,-150 -14,0"), WOOD)
        f.p(el(0, -262, 42), GOLD)
    with f.g("hand_L", at=(-272, -146), flip=True, s=1.1):
        f.fist(STEM)
    with f.g("hand_R", at=(346, -206), rot=5, s=1.1):
        f.grip(STEM, 1)
    return f


ART = [goblin, archer, sentry, briar, shroom]
