"""Draft: the enemies of camp 1 drawn and layered the way Garden Rushers does it (Concept/EnemiesRush_v01). Nothing here is in the game.

What is taken over from that game is the METHOD, not its characters:
  * one sprite for head + body + legs (a peg; the legs are two stubs in the colour of the outline), no arms, no feet
  * hands are round balls that overlap the edge of the body, the weapon hangs on a hand, a hat is a layer of its own
  * very thick outline in a dark shade of the part's own colour; lines INSIDE a face use a mid shade of the skin, never the outline colour
  * crooked faces: eyes of two sizes, tiny pupils, few uneven teeth
  * all motion is move / turn / squash of those few layers; a second face (crossed eyes) for the fall
Units: ground y = 0, up is negative, body axis x = 0; a plain monster is about 340 high. All units share one scale, so the boss is simply bigger."""
import math, random
from enemies.ekit import blob, P, el, bar, limb, lobes, fl, ln, dark, Fig, CREAM

OL = 17


def wob(s, seed=1, a=2.6):
    """A hand is never exact: every point a little off, always the same way."""
    r = random.Random(seed)
    return blob([(x + r.uniform(-a, a), y + r.uniform(-a, a), c) for x, y, c in (P(s) if isinstance(s, str) else s)])


def both(s):
    """right half, top to bottom -> whole outline as points"""
    q = P(s)
    return q + [(-x, y, r) for x, y, r in reversed(q) if x]


def spot(x, y, rx, ry, c, rot=0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" transform="rotate({rot} {x} {y})"/>'


class Unit:
    def __init__(self, id, name, tier, ink, w=OL):
        self.id, self.name, self.tier, self.ink, self.w = id, name, tier, ink, w
        self.bones = {"body": (None, 0, 0, 0)}          # name -> parent, x, y, rot at rest
        self.layers = []                                 # name, bone, z, svg, state ("", "live", "dead")
        self.shadow = 100

    def bone(self, name, x, y, rot=0, parent="body"):
        self.bones[name] = (parent, x, y, rot)

    def layer(self, name, bone, z, draw, state="", ink=None):
        f = Fig(self.id, name, ink or self.ink)
        f.W = self.w
        draw(f)
        self.layers.append((name, bone, z, "".join(f.o), state))


# ------------------------------------------------------------------ bits every unit uses
def part(f, d, c, sh="auto", inner="", ink=None, w=None, sc=None):
    f.p(d, c, inner, sh, f.W if w is None else w, ink, sc)


def legs(f, hw, top, foot=0, gap=20, c=None):
    """two stubs in the colour of the outline"""
    c = c or f.ink
    q = both(f"0,{top} {hw},{top} {hw + 2},{top * .55:.0f} {hw * .82:.0f},{foot - 12} {hw * .58:.0f},{foot} {hw * .34:.0f},{foot - 10} {gap},{foot - 34} 0,{foot - 42}")
    d = wob(q, 7, 1.5)
    f.o.append(f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="{f.W}" stroke-linejoin="round"/>')


EYES = "yellow"     # dots: with pupils (first draft) | white, yellow: blank | slit: only a dark angry shape. See build()


def eye(f, cx, cy, w, h, tilt, ring, pup=(0, 0), pr=9, white="#fffbee", rw=12, pc="#2a120c", inner=1):
    """white eye cut by an angry lid; ring = mid shade of the skin; inner = side of the nose (+1 right)"""
    s = inner
    if EYES == "slit":
        f.flat(blob([(cx - s * w * .54, cy - h * .44, 9), (cx + s * w * .56, cy + h * .14, 7), (cx + s * w * .34, cy + h * .46, None), (cx - s * w * .2, cy + h * .4, None)]), f.ink)
        return
    if EYES != "dots":          # blank: the lid falls steeper to the nose, the outer corner is pulled up
        white = "#ffd83a" if EYES == "yellow" else white
        d = blob([(cx - s * w * .54, cy - h * .5, 9), (cx + s * w * .52, cy - h * .5 + h * (tilt + .16), 9), (cx + s * w * .42, cy + h * .3, None),
                  (cx + s * w * .02, cy + h * .47, None), (cx - s * w * .42, cy + h * .18, None)])
        f.p(d, white, sh=None, w=rw, ink=dark(ring, .5))         # a dark rim, or blank eyes sink into pale faces
        return
    d = blob([(cx - s * w * .46, cy - h * .46, 12), (cx + s * w * .5, cy - h * .5 + h * tilt, 12), (cx + s * w * .44, cy + h * .22, None),
              (cx, cy + h * .5, None), (cx - s * w * .46, cy + h * .24, None)])
    f.p(d, white, sh=None, w=rw, ink=ring)
    f.flat(el(cx + pup[0], cy + pup[1], pr, pr * 1.08), pc)


def slab(f, cx, cy, w, h, tilt, c, inner=1):
    """an eye that is only an angry dark shape"""
    s = inner
    f.flat(blob([(cx - s * w * .5, cy - h * .5, 10), (cx + s * w * .5, cy + h * tilt, 8), (cx + s * w * .3, cy + h * .5, None), (cx - s * w * .36, cy + h * .3, None)]), c)


def cross(f, x, y, r, c, w=15):
    f.line(f"M{x - r} {y - r}L{x + r} {y + r}M{x + r} {y - r}L{x - r} {y + r}", c, w)


def mouth(f, d, teeth=(), c="#571f22", tongue=None):
    """dark hole without an outline, a few uneven teeth cut off by its edge"""
    inner = (fl(tongue, "#e0606a") if tongue else "") + "".join(fl(blob([(x - w / 2, y - h / 2, 8), (x + w / 2, y - h / 2, 8), (x + w * .42, y + h / 2, 9), (x - w * .42, y + h / 2, 9)]), CREAM) for x, y, w, h in teeth)
    f.flat(d, c)
    f._clip([d], inner)


def ball(u, name, r, c, hi=None, z=6):
    u.layer(name, name, z, lambda f: part(f, wob([(r * math.cos(a), r * math.sin(a), None) for a in (i * math.pi / 4 for i in range(8))], 3, 1.2), c, sh=None,
                                          inner=fl(el(r * .26, -r * .34, r * .34, r * .26), hi) if hi else ""))


STEEL, WOOD, GOLD = "#c9d3e6", "#a8652f", "#ffc02e"
WOODI, STEELI, GOLDI, LEAF, LEAFI = "#42200c", "#2b3350", "#7a3f08", "#6db43a", "#1f4312"


def leaf(f, l, w, c=LEAF, ink=LEAFI, ow=None):
    part(f, blob([(-w * .1, 0, 8), (w * .52, -l * .36, None), (w * .12, -l, 9), (-w * .5, -l * .44, None)]), c, sh=None, ink=ink, w=ow, inner=ln(f"M0 -8Q{w * .06} {-l * .4} {w * .08} {-l * .66}", dark(c), 9))


# ------------------------------------------------------------------ Thorn Goblin: scrapper with a berry for a cap
def goblin():
    u = Unit("goblin", "Thorn Goblin", "NORMAL", "#1d300d")
    SK, RI, HI = "#95cb45", "#4d7d1f", "#bfe873"

    def body(f, dead=False):
        legs(f, 78, -92)
        part(f, wob(both("0,-222 72,-214 90,-120 84,-66 40,-52 0,-50"), 2), "#9a5a30", sh=(0, -20), inner=fl(blob("-120,-92 0,-78 120,-96 120,-74 0,-56 -120,-70"), "#6d3a1c") + fl(blob("-15,-92!6 17,-94!6 16,-62!6 -14,-60!6"), GOLD))
        f.o.append('<g transform="translate(0 -24)">')
        part(f, wob("-84,-262 -150,-292 -218,-286!22 -186,-226 -132,-186 -80,-190", 4), SK, sh=(0, -8), inner=fl(blob("-96,-248 -146,-268 -190,-268!10 -164,-226 -124,-204 -96,-208"), "#e0906a"))
        part(f, wob("84,-262 146,-306 208,-316!22 190,-244 136,-190 80,-190", 5), SK, sh=(0, -8), inner=fl(blob("96,-248 144,-280 186,-292!10 170,-244 126,-206 96,-208"), "#e0906a"))
        part(f, wob("-6,-356 74,-342 112,-262 102,-190 52,-148 -4,-142 -58,-150 -106,-192 -112,-262 -76,-340", 6), SK, sh=(0, -13), inner=spot(70, -232, 0, 0, HI))
        if dead:
            cross(f, -46, -238, 17, RI); cross(f, 48, -236, 15, RI)
            mouth(f, blob("-40,-186 0,-194 40,-184 36,-166 0,-162 -38,-166"), [(-16, -186, 20, 22), (22, -170, 18, 18)])
        else:
            eye(f, -48, -234, 78, 74, .44, RI, (12, 6), 9)
            eye(f, 46, -230, 62, 58, .44, RI, (-8, 5), 8, inner=-1)
            mouth(f, blob("-46,-182 -6,-190 48,-190!12 44,-166 6,-158 -36,-164"), [(-22, -184, 22, 26), (30, -188, 20, 24), (4, -160, 20, 22)])
        f.o.append("</g>")
    u.layer("body", "body", 0, body, "live")
    u.layer("body_dead", "body", 0, lambda f: body(f, True), "dead")
    u.bone("cap", 0, -300)

    def cap(f):
        f.o.append('<g transform="translate(26 -108) rotate(34)">'); leaf(f, 78, 58); f.o.append("</g>")
        part(f, wob("-6,-116 68,-100 116,-42 122,8!20 60,-6 -4,-10 -62,-4 -122,14!20 -116,-44 -74,-100", 8), "#e2403a", sh=(0, -15), ink="#5a0f14", inner=spot(58, -74, 21, 14, "#ff8a76", 34))
    u.layer("cap", "cap", 3, cap)
    u.bone("hand_L", -96, -106, 0); u.bone("hand_R", 104, -110, 24)

    def cleaver(f):
        part(f, wob("-13,46!9 13,46!9 14,-34!4 -14,-34!4", 1), WOOD, sh=(-6, 0), ink=WOODI)
        part(f, wob("-26,-34!12 30,-36!12 62,-74 66,-150!16 -20,-164!16", 2), STEEL, sh=(-12, 0), ink=STEELI, inner=fl(blob("62,-60 70,-150!10 50,-150!6 44,-60"), "#eef3fb"))
        f.flat(el(-2, -138, 9), STEELI)
    u.layer("cleaver", "hand_R", 8, cleaver)          # above the other hand (6), below its own (9)
    ball(u, "hand_L", 24, SK, HI); ball(u, "hand_R", 24, SK, HI, 9)
    return u


# ------------------------------------------------------------------ Thorn Archer: one eye half shut, always aiming
def archer():
    u = Unit("archer", "Thorn Archer", "NORMAL", "#2b150b")
    SK, RI, HI = "#95cb45", "#4d7d1f", "#bfe873"

    def body(f, dead=False):
        legs(f, 68, -90)
        part(f, wob(both("0,-214 62,-206 80,-118 74,-64 36,-50 0,-48"), 2), "#7f5634", sh=(0, -18), inner=ln("M-78 -84L74 -166", "#4c2c15", 20))
        f.o.append('<g transform="translate(0 -22)">')
        part(f, wob("-4,-352 72,-338 98,-262 90,-194 48,-152 0,-146 -52,-152 -92,-196 -98,-262 -70,-338", 6), SK, sh=(0, -12))
        if dead:
            cross(f, -42, -240, 15, RI); cross(f, 42, -240, 15, RI)
        else:
            eye(f, -40, -238, 74, 66, .36, RI, (8, 6), 9)
            if EYES == "dots":
                f.line("M18 -242Q44 -224 70 -250", RI, 15); f.line("M14 -270Q44 -262 74 -284", RI, 12)
            else:
                eye(f, 44, -236, 58, 36, .3, RI, inner=-1)              # half shut: he aims
        part(f, wob("-108,-214 -50,-186 0,-180 54,-188 106,-218 116,-176 78,-138 30,-124 -34,-126 -88,-142 -116,-178", 9), "#e2403a", sh=(0, -14), ink="#5a0f14", inner=ln("M-62 -160Q-20 -146 10 -148", "#b32a2c", 9))
        part(f, wob("40,-146!10 82,-150!10 96,-92!16 74,-74!10 56,-86!8 44,-70!14", 11), "#e2403a", sh=(0, -10), ink="#5a0f14")
        f.o.append("</g>")
    u.layer("body", "body", 0, body, "live")
    u.layer("body_dead", "body", 0, lambda f: body(f, True), "dead")
    u.bone("cap", 0, -312, -5)

    def cap(f):
        part(f, wob("-16,-96!8 -14,-128 0,-156!12 34,-166!12 36,-142!10 20,-128 18,-96!8", 3), WOOD, sh=(-7, 0), ink=WOODI)
        part(f, wob("-4,-112 64,-100 112,-48 124,6 116,24!16 58,14 0,10 -60,16 -118,28!16 -124,6 -112,-48 -68,-98", 8), "#bd7a3c", sh=None, ink=WOODI,
             inner=fl(blob("-140,-16 -60,-24 0,-28 60,-26 140,-20 140,50 -140,50"), "#8f5527") + spot(56, -68, 22, 14, "#e0a566", 32))
    u.layer("cap", "cap", 3, cap)
    u.bone("hand_L", -96, -92, -26); u.bone("hand_R", 116, -118, 8)

    def bow(f):
        f.line("M-26 -122L-26 122", "#2b150b", 15); f.line("M-26 -122L-26 122", "#fff3d6", 6)
        part(f, wob("-44,-138!10 -22,-146!10 26,-74 36,0 26,74 -22,146!10 -44,138!10 -2,66 6,0 -2,-66", 4), "#c9343a", sh=(-7, 0), ink="#5a0f14")
        part(f, wob("4,-24!6 38,-24!6 40,24!6 4,24!6", 2), "#f0c27a", sh=None, ink="#5a0f14", w=8)

    def arrow(f):
        part(f, wob("-8,64!5 8,64!5 7,-86!4 -7,-86!4", 1), "#d99b5a", sh=None, ink=WOODI)
        part(f, wob("-26,-80!8 0,-88!8 26,-80!8 2,-138!9", 2), STEEL, sh=(-8, 0), ink=STEELI)
        part(f, wob("0,34!6 26,58!9 22,88!9 0,74!6 -22,88!9 -26,58!9", 3), LEAF, sh=None, ink=LEAFI)
    u.layer("bow", "hand_R", 5, bow); u.layer("arrow", "hand_L", 5, arrow)
    ball(u, "hand_L", 23, SK, HI); ball(u, "hand_R", 23, SK, HI)
    return u


# ------------------------------------------------------------------ Thorn Sentry: a nut with a leaf moustache and a door for a shield
def sentry():
    u = Unit("sentry", "Thorn Sentry", "NORMAL", "#3a1c0b")
    NUT, RI = "#e0a058", "#8f5420"

    def body(f, dead=False):
        legs(f, 112, -84, gap=30)
        part(f, wob("-6,-330 84,-312 136,-224 134,-128 96,-62 40,-48 -40,-48 -98,-62 -136,-130 -136,-226 -88,-312", 6), NUT, sh=(0, -24), inner=ln("M-128 -96Q0 -66 128 -100", "#a8682c", 20))
        if dead:
            cross(f, -46, -204, 17, RI); cross(f, 56, -204, 17, RI)
        else:
            eye(f, -44, -206, 76, 62, .4, RI, (12, 5), 9)
            eye(f, 58, -204, 64, 52, .4, RI, (-8, 4), 8, inner=-1)
        for a, l in ((-112, 86), (110, 80)):
            f.o.append(f'<g transform="translate(6 -152) rotate({a})">'); leaf(f, l, 54, ow=12); f.o.append("</g>")
        part(f, wob([(6 + 24 * math.cos(i * 1.047), -166 + 19 * math.sin(i * 1.047), None) for i in range(6)], 3, 1), "#ef9d6c", sh=None, ink=RI, w=11)
    u.layer("body", "body", 0, body, "live")
    u.layer("body_dead", "body", 0, lambda f: body(f, True), "dead")
    u.bone("cap", 0, -262)

    def cap(f):
        part(f, wob("-22,-86!8 -18,-116 -2,-134!12 36,-136!12 34,-112!10 26,-86!8", 3), WOOD, sh=(-7, 0), ink=WOODI)
        part(f, wob("-4,-100 82,-88 142,-36 156,12 142,30!18 70,18 0,14 -74,20 -146,34!18 -156,12 -142,-36 -86,-88", 8), "#a9662f", sh=None, ink=WOODI,
             inner=fl(blob("-180,-10 -70,-20 0,-24 70,-22 180,-14 180,60 -180,60"), "#7f4820") + spot(76, -58, 26, 14, "#cf8f50", 28))
    u.layer("cap", "cap", 3, cap)
    u.bone("hand_L", -128, -84, -6); u.bone("hand_R", 146, -116, 9)

    def shield(f):
        part(f, wob("-5,-76 52,-62 74,-3 55,55 2,77 -55,58 -76,0 -55,-60", 5), "#a8652f", sh=(0, -10), ink=WOODI)
        part(f, wob("-3,-47 33,-38 46,-2 33,35 0,48 -34,37 -47,0 -34,-38", 6), "#e6b878", sh=None, ink="#7d4a1e", w=9, inner=ln("M-22 -70V70M22 -70V70", "#c9975a", 8))
        part(f, wob("2,-32!8 22,2 0,29!8 -21,2", 7, 1), "#e2403a", sh=None, ink="#7d1a1a", w=9)

    def spear(f):
        part(f, wob("-12,104!9 12,104!9 11,-150!4 -11,-150!4", 1), WOOD, sh=(-6, 0), ink=WOODI)
        part(f, wob("-36,-152!12 0,-140!10 36,-152!12 30,-200 2,-252!11 -30,-200", 2), STEEL, sh=(-12, 0), ink=STEELI)
        part(f, wob("-22,-156!8 22,-158!8 22,-130!8 -22,-128!8", 3), "#e2403a", sh=None, ink="#5a0f14", w=12)
    u.layer("spear", "hand_R", 5, spear)
    ball(u, "hand_R", 26, NUT, "#f6c88a"); u.layer("shield", "hand_L", 7, shield)
    u.shadow = 128
    return u


# ------------------------------------------------------------------ Briarling: a thorn ball that bites; no hands at all
def briar():
    u = Unit("briar", "Briarling", "NORMAL", "#3b1410")
    FACE, RI = "#f3c48c", "#a0622f"
    u.bone("thorns", 0, -96)
    u.layer("thorns", "thorns", -2, lambda f: part(f, wob(lobes(0, 0, [(-4, 146), (22, 172), (47, 176), (70, 182), (93, 194), (116, 182), (138, 176), (161, 172), (184, 146)], 112, .17), 4, 3), "#e2403a", sh=(0, -10), ink="#5a0f14"))

    def body(f, dead=False):
        legs(f, 96, -70, gap=34)
        part(f, wob([(-132, -60, None), (-140, -112, None)] + [p for p in reversed(lobes(0, -92, [(22, 142), (52, 146), (88, 152), (126, 146), (158, 142)], 104, .2))] + [(140, -112, None), (130, -60, None), (70, -34, None), (-70, -34, None)], 5, 2), "#8f4f2b", sh=(0, -14))
        part(f, wob("-4,-162!24 40,-152 88,-142 104,-92 80,-48 0,-36 -82,-48 -106,-94 -90,-144 -44,-150", 6), FACE, sh=(0, -11), inner=spot(70, -118, 14, 10, "#ffe0b4", 30))
        if dead:
            cross(f, -46, -106, 15, RI); cross(f, 46, -106, 15, RI)
            mouth(f, blob("-30,-62 0,-68 30,-62 24,-48 -24,-48"), [(-10, -62, 17, 16), (10, -62, 17, 16)])
        else:
            eye(f, -48, -106, 70, 58, .44, RI, (12, 4), 8, rw=11)
            eye(f, 46, -104, 58, 48, .44, RI, (-8, 4), 7, rw=11, inner=-1)
            mouth(f, blob("-44,-68!10 0,-72 44,-70!10 34,-48 0,-42 -34,-46"), [(-13, -64, 22, 24), (12, -65, 20, 20), (34, -50, 13, 14)])
        f.flat(el(0, -84, 17, 12), "#3b1410")
        f.flat(el(5, -88, 6, 3.5), "#a0705c")
    u.layer("body", "body", 0, body, "live")
    u.layer("body_dead", "body", 0, lambda f: body(f, True), "dead")
    u.shadow = 122
    return u


# ------------------------------------------------------------------ Elder Shroom (elite): brows and beard under a parasol
def shroom():
    u = Unit("shroom", "Elder Shroom", "ELITE", "#4a2416", 19)
    ST, RI = "#f5dfb8", "#b98a56"

    def body(f, dead=False):
        legs(f, 112, -110, gap=30)
        part(f, wob(both("0,-440 104,-430 122,-300 142,-160 124,-86 60,-66 0,-64"), 2), ST, sh=(0, -26))
        for x, y, r, l, w in ((-104, -214, 200, 140, 116), (104, -214, 162, 140, 116), (2, -200, 180, 150, 128)):
            f.o.append(f'<g transform="translate({x} {y}) rotate({r})">'); leaf(f, l, w, "#5aa437"); f.o.append("</g>")
        if dead:
            cross(f, -54, -330, 20, RI, 17); cross(f, 60, -330, 20, RI, 17)
        else:
            eye(f, -52, -322, 84, 62, .3, RI, (14, 6), 10)
            eye(f, 56, -320, 72, 52, .3, RI, (-10, 5), 9, inner=-1)
        part(f, wob("-118,-276!16 -58,-262 0,-272 60,-262 120,-280!16 118,-220!14 88,-196!10 78,-164!14 44,-172!10 8,-118!16 -30,-168!10 -70,-156!14 -84,-194!10 -116,-214!14", 9), "#fffdf4", sh=(0, -16), sc="#dcd6e6", ink="#6d5a72", w=16)
        part(f, wob([(4 + 34 * math.cos(i * 1.047), -278 + 25 * math.sin(i * 1.047), None) for i in range(6)], 3, 1), "#f0a47a", sh=(0, -7), ink="#9a5432", w=12)
        for s, w, dy in ((-1, 80, -384 - 34 * dead), (1, 72, -378 - 34 * dead)):
            part(f, blob([(s * 10, dy + 40, 14), (s * 24, dy + 6, None), (s * (w + 26), dy - 18, 16), (s * (w + 14), dy + 14, 12), (s * 46, dy + 38, None)]), "#fffdf4", sh=None, ink="#6d5a72", w=13)
    u.layer("body", "body", 0, body, "live")
    u.layer("body_dead", "body", 0, lambda f: body(f, True), "dead")
    u.bone("cap", 0, -404)

    def cap(f):
        part(f, wob("-8,-216 114,-194 206,-104 240,2 214,44!26 110,26 0,20 -112,28 -218,48!26 -240,2 -206,-104 -122,-194", 8, 4), "#df3a38", sh=None, ink="#5a0f14",
             inner=fl(blob("-280,-24 -120,-14 0,-10 120,-16 280,-28 280,90 -280,90"), "#f3cf9e") + ln("M-280 -24Q-120 -12 0 -10Q120 -12 280 -28", "#5a0f14", 13)
             + spot(-24, -140, 56, 36, "#fff4dc", -6) + spot(-146, -66, 38, 28, "#fff4dc", -30) + spot(118, -84, 44, 32, "#fff4dc", 28) + spot(22, -46, 26, 15, "#fff4dc") + spot(152, -142, 22, 10, "#ff8a76", 44))
    u.layer("cap", "cap", 3, cap)
    u.bone("hand_L", -158, -156, 0); u.bone("hand_R", 184, -164, 7)

    def staff(f):
        part(f, wob("-15,160!12 15,160!12 18,0 16,-104 50,-150 58,-210!16 30,-216!12 22,-172 0,-146 -26,-176 -32,-226!12 -62,-214!16 -52,-150 -18,-104 -13,0", 1), WOOD, sh=(-9, 0), ink=WOODI)
        part(f, wob([(36 * math.cos(i * .785), -196 + 36 * math.sin(i * .785), None) for i in range(8)], 2, 1), GOLD, sh=(-4, -10), ink=GOLDI, inner=spot(12, -210, 11, 8, "#fff0a8", 30))
    u.layer("staff", "hand_R", 8, staff)
    ball(u, "hand_L", 33, ST, "#fff6e0"); ball(u, "hand_R", 33, ST, "#fff6e0", 9)
    u.shadow = 150
    return u


# ------------------------------------------------------------------ Redthorn Boar (boss): head on a layer of its own, a barrel for a hammer
def boar():
    u = Unit("boar", "Redthorn Boar", "BOSS", "#33140f", 21)
    FUR, RI, HI, RED, REDI = "#96543a", "#5c2c1c", "#c07d5c", "#e2403a", "#5a0f14"

    def body(f):
        legs(f, 178, -130, gap=52)
        part(f, wob("-10,-560 120,-540 232,-430 254,-270 214,-128 110,-82 0,-76 -112,-82 -218,-130 -256,-272 -234,-432 -132,-540", 2, 4), FUR, sh=(0, -34))
        d = blob("-10,-560 120,-540 232,-430 254,-270 214,-128 110,-82 0,-76 -112,-82 -218,-130 -256,-272 -234,-432 -132,-540")
        f._clip([d], fl(blob("-150,-380 0,-420 150,-380 172,-240 90,-150 -90,-150 -172,-240"), "#d49a72") + ln("M-300 -206Q0 -130 300 -212", "#33140f", 84) + ln("M-300 -206Q0 -130 300 -212", "#6b3550", 52))
        part(f, wob("-52,-216!16 52,-218!16 56,-124!16 -50,-120!16", 4), GOLD, sh=(0, -10), ink=GOLDI, w=17)
        part(f, wob("4,-200!10 28,-168 2,-138!10 -24,-168", 5, 1), RED, sh=None, ink=GOLDI, w=10)
        f.line("M-196 -330L-150 -308M-206 -296L-160 -276", RI, 13)
    u.layer("body", "body", 0, body)
    u.bone("head", 0, -404)
    u.bone("mane", 0, -470)

    def mane(f):
        tip = [(-40, 330), (-18, 366), (6, 386), (30, 392), (54, 392), (76, 402), (97, 418), (118, 402), (138, 390), (160, 386), (184, 380), (206, 356), (226, 322)]
        bib = P("-150,200!10 -98,238 -46,206!10 4,254 54,206!10 108,236 168,196!10")
        part(f, wob(lobes(0, 0, tip, 268, .19, ky=.93) + bib, 4, 5), RED, sh=(0, -20), ink=REDI,
             inner=fl(wob(lobes(0, 10, [(a, q * .74) for a, q in tip], 218, .17, ky=.93), 6, 4), "#b3262c"))
    u.layer("mane", "mane", 1, mane)

    def head(f, dead=False):
        for s, a in ((-1, 1), (1, 1.08)):
            part(f, blob([(s * 104, -130, None), (s * 142 * a, -204 * a, None), (s * 204 * a, -218 * a, 24), (s * 196 * a, -140, None), (s * 146, -76, None)]), FUR, sh=(0, -9), inner=fl(blob([(s * 124, -128, None), (s * 152 * a, -180 * a, None), (s * 186 * a, -194 * a, 12), (s * 178 * a, -140, None), (s * 146, -100, None)]), "#e8a086"))
        part(f, wob("-8,-216 98,-200 158,-110 160,-10 118,74 0,96 -122,72 -162,-12 -160,-112 -108,-200", 6, 3), FUR, sh=(0, -18), inner=spot(104, -142, 32, 20, HI, 42))
        if dead:
            cross(f, -72, -84, 25, RI, 20); cross(f, 76, -84, 25, RI, 20)
        else:
            eye(f, -72, -86, 108, 88, .46, RI, (18, 8), 12, rw=16)
            eye(f, 76, -82, 90, 72, .46, RI, (-12, 6), 11, rw=16, inner=-1)
            f.line("M112 -146L88 -44", "#d9a184", 11)
        mouth(f, blob("-104,30!14 0,44 104,28!14 84,84 0,102 -86,86"), [(-44, 88, 28, 34), (40, 92, 24, 26)])
        part(f, wob("-4,-34 70,-26 98,16 76,56 0,66 -80,56 -98,14 -72,-26", 7), "#f0a083", sh=(0, -13), ink="#7a3324", w=17, inner=spot(56, -8, 18, 9, "#ffc6ac", 14))
        f.flat(el(-30, 16, 13, 19), "#7a3324"); f.flat(el(28, 15, 12, 18), "#7a3324")
        part(f, wob("-126,66!12 -76,58!14 -84,20 -98,-26 -128,-58!15 -156,-8", 8), CREAM, sh=(9, -7), sc="#d8c2a4", ink="#5a3a2a", w=15)
        part(f, wob("128,66!12 78,58!14 86,18 92,-6!9 112,-12!7 124,-30!9 152,2", 9), CREAM, sh=(-9, -7), sc="#d8c2a4", ink="#5a3a2a", w=15)
    u.layer("head", "head", 3, head, "live")
    u.layer("head_dead", "head", 3, lambda f: head(f, True), "dead")
    u.bone("cap", -12, -196, -7, "head")

    def crown(f):
        part(f, wob("-108,-40!6 -78,-134!14 0,-92!9 78,-134!14 108,-40!6", 2), "#b9791c", sh=None, ink=GOLDI, w=17)
        part(f, wob("-156,-142!17 -74,-78!12 2,-186!17 76,-82!12 158,-148!17 128,14!16 0,40 -128,16!16", 3), GOLD, sh=(0, -18), ink=GOLDI, w=20, inner=fl(blob("92,-104 146,-140 122,30 82,34"), "#ffe07a"))
        for x, y, q in ((-156, -150, 17), (2, -194, 20), (158, -156, 17)):
            part(f, el(x, y, q), "#ffd964", sh=None, ink=GOLDI, w=15)
        part(f, wob("2,-72!9 32,-28 0,14!9 -30,-28", 4, 1), "#e8344a", sh=None, ink=GOLDI, w=12, inner=spot(10, -40, 8, 6, "#ff9aa2", 30))
    u.layer("crown", "cap", 4, crown)
    u.bone("hand_L", -240, -224, 0); u.bone("hand_R", 262, -236, 12)

    def hammer(f):
        part(f, wob("-20,120!14 20,120!14 19,-190!4 -19,-190!4", 1), WOOD, sh=(-10, 0), ink=WOODI)
        part(f, wob("-126,-330!26 0,-342 126,-328!26 136,-254 124,-184!26 0,-172 -124,-182!26 -136,-256", 2, 4), "#bb6f31", sh=(0, -20), ink=WOODI,
             inner=ln("M-40 -350Q-48 -256 -40 -160M42 -350Q50 -256 42 -160", "#8f4f20", 10) + "".join(ln(f"M{x} -350Q{x * 1.1} -256 {x} -160", c, w) for x in (-92, 92) for c, w in ((STEELI, 54), (STEEL, 32))))
        part(f, wob("0,-296!12 34,-256 0,-216!12 -32,-256", 3, 1), RED, sh=None, ink=REDI, w=12)
    u.layer("hammer", "hand_R", 8, hammer)
    ball(u, "hand_L", 54, "#7a412d", "#a5664a"); ball(u, "hand_R", 54, "#7a412d", "#a5664a", 9)
    u.shadow = 250
    return u


def build(eyes=None):
    global EYES
    old, EYES = EYES, eyes or EYES
    us = [goblin(), archer(), sentry(), briar(), shroom(), boar()]
    EYES = old
    return us


UNITS = build()
BY = {u.id: u for u in UNITS}


# ------------------------------------------------------------------ poses. Clip: seconds, loop, {bone.channel: ((time, value), ...)}
# channels: x y (added), r (degrees, added, clockwise), s sx sy (factors); "show" hides a layer. Times and sizes follow the clips measured in Garden Rushers.
def _walk(a=7, hop=16, T=.62, hands=True):
    h = T / 2
    q = {"body.r": ((0, a), (h, -a), (T, a)), "body.y": ((0, 0), (h / 2, -hop), (h, 0), (h * 1.5, -hop), (T, 0)),
         "body.sy": ((0, .93), (h / 2, 1.06), (h, .93), (h * 1.5, 1.06), (T, .93)), "body.sx": ((0, 1.05), (h / 2, .97), (h, 1.05), (h * 1.5, .97), (T, 1.05)),
         "cap.r": ((0, -a * .7), (h, a * .7), (T, -a * .7)), "cap.y": ((0, 3), (h / 2, -5), (h, 3), (h * 1.5, -5), (T, 3))}
    if hands:
        q |= {"hand_L.y": ((0, -12), (h, 12), (T, -12)), "hand_R.y": ((0, 12), (h, -12), (T, 12))}
    return T, True, q


def _idle(k=1.0, T=1.0):
    h = T / 2
    return T, True, {"body.sy": ((0, 1), (h, 1 + .06 * k), (T, 1)), "body.sx": ((0, 1), (h, 1 - .04 * k), (T, 1)), "hand_L.y": ((0, 0), (h, -9 * k), (T, 0)), "hand_R.y": ((0, 0), (h * .8, -9 * k), (T, 0)),
                     "cap.y": ((0, 0), (h * 1.1, -4 * k), (T, 0)), "cap.r": ((0, 0), (h, 1.5), (T, 0))}


def _die(side=1, k=1):
    return .62, False, {"body.r": ((0, 0), (.42, 92 * side), (.5, 82 * side), (.62, 88 * side)), "body.y": ((0, 0), (.2, -90 * k), (.42, -46 * k), (.62, -46 * k)), "body.x": ((0, 0), (.42, -120 * side * k), (.62, -126 * side * k)),
                        "cap.y": ((0, 0), (.24, -120 * k), (.5, -30 * k), (.62, -34 * k)), "cap.r": ((0, 0), (.3, 50 * side), (.62, 24 * side)),
                        "hand_L.x": ((0, 0), (.3, -40), (.62, -8)), "hand_R.x": ((0, 0), (.3, 44), (.62, 10))}


# the cleaver goes back over the shoulder, then turns CLOCKWISE: its edge is on the right side of the blade, so the edge leads and points down on the hit
SMASH = .80, False, {"body.r": ((0, 0), (.16, 10), (.22, 11), (.32, -14), (.46, -11), (.80, 0)), "body.y": ((0, 0), (.16, -10), (.32, 14), (.46, 12), (.80, 0)), "body.sy": ((0, 1), (.16, 1.05), (.32, .92), (.46, .97), (.80, 1)), "cap.r": ((0, 0), (.2, -8), (.36, 14), (.52, -4), (.80, 0)),
                     "hand_R.x": ((0, 0), (.16, 26), (.22, 28), (.32, -158), (.46, -160), (.80, 0)), "hand_R.y": ((0, 0), (.16, -132), (.22, -138), (.32, 36), (.46, 40), (.80, 0)),
                     "hand_R.r": ((0, 0), (.16, -44), (.22, -48), (.32, 78), (.46, 88), (.80, 0)), "hand_R.s": ((.16, 1), (.32, 1.35), (.46, 1.3), (.66, 1)), "hand_L.x": ((0, 0), (.16, -6), (.32, -16), (.80, 0)), "hand_L.y": ((0, 0), (.16, 8), (.32, -26), (.80, 0))}
SHOOT = .95, False, {"body.r": ((0, 0), (.28, 7), (.46, 8), (.54, -6), (.95, 0)), "body.sy": ((0, 1), (.28, .95), (.46, .94), (.54, 1.08), (.95, 1)), "cap.y": ((0, 0), (.46, 0), (.58, -20), (.72, 2), (.95, 0)),
                     "hand_R.x": ((0, 0), (.24, -92), (.46, -92), (.54, -92), (.70, -80), (.95, 0)), "hand_R.y": ((0, 0), (.24, 32), (.46, 32), (.54, 48), (.95, 0)), "hand_R.r": ((0, 0), (.24, 84), (.66, 84), (.95, 0)),
                     "hand_L.x": ((0, 0), (.24, 94), (.70, 94), (.95, 0)), "hand_L.y": ((0, 0), (.24, 10), (.46, -42), (.52, -52), (.95, 0)), "hand_L.r": ((0, 0), (.24, 194), (.60, 194), (.95, 0)), "arrow.show": ((0, 1), (.499, 1), (.5, 0), (.90, 0), (.901, 1))}
STAB = .85, False, {"body.r": ((0, 0), (.22, 8), (.30, 8), (.38, -10), (.50, -8), (.85, 0)), "body.y": ((0, 0), (.22, -8), (.38, 10), (.85, 0)), "cap.y": ((0, 0), (.38, -14), (.5, 2), (.85, 0)),
                    "hand_R.x": ((0, 0), (.22, -26), (.30, -22), (.38, -78), (.50, -76), (.85, 0)), "hand_R.y": ((0, 0), (.22, -112), (.30, -124), (.38, 50), (.50, 46), (.85, 0)), "hand_R.r": ((0, 0), (.22, 176), (.55, 184), (.85, 0)),
                    "hand_R.s": ((.30, 1), (.38, 1.2), (.50, 1.16), (.66, 1)), "hand_L.x": ((0, 0), (.22, 16), (.38, -30), (.85, 0)), "hand_L.y": ((0, 0), (.22, 10), (.38, -22), (.85, 0))}
BITE = .75, False, {"body.sy": ((0, 1), (.20, .74), (.28, .72), (.36, 1.24), (.46, .92), (.75, 1)), "body.sx": ((0, 1), (.20, 1.18), (.28, 1.2), (.36, .94), (.46, 1.08), (.75, 1)), "body.y": ((0, 0), (.20, -12), (.28, -14), (.36, 44), (.46, 40), (.75, 0)),
                    "body.r": ((0, 0), (.24, 5), (.36, -8), (.75, 0)), "thorns.s": ((0, 1), (.22, .88), (.36, 1.24), (.50, 1.1), (.75, 1))}
SLAM = 1.0, False, {"body.sy": ((0, 1), (.28, 1.1), (.40, 1.12), (.50, .86), (.62, 1.04), (1, 1)), "body.sx": ((0, 1), (.28, .95), (.50, 1.1), (.62, .98), (1, 1)), "body.r": ((0, 0), (.28, 5), (.50, -5), (1, 0)), "cap.y": ((0, 0), (.36, 8), (.50, -44), (.66, 6), (1, 0)), "cap.r": ((0, 0), (.36, -5), (.54, 7), (1, 0)),
                    "hand_R.x": ((0, 0), (.28, -10), (.40, -10), (.50, -26), (1, 0)), "hand_R.y": ((0, 0), (.28, -150), (.40, -158), (.50, 44), (.66, 38), (1, 0)), "hand_R.r": ((0, 0), (.28, 12), (.50, -6), (1, 0)), "hand_R.s": ((.40, 1), (.50, 1.2), (.66, 1.14), (.86, 1)), "hand_L.y": ((0, 0), (.28, -76), (.40, -80), (.50, -10), (1, 0)), "hand_L.x": ((0, 0), (.28, -22), (1, 0))}
CRUSH = 1.1, False, {"body.r": ((0, 0), (.34, 11), (.46, 12), (.56, -9), (.72, -7), (1.1, 0)), "body.y": ((0, 0), (.34, -14), (.56, 12), (1.1, 0)), "body.sy": ((0, 1), (.34, 1.05), (.56, .92), (.72, .97), (1.1, 1)), "head.y": ((0, 0), (.34, -18), (.58, 34), (.76, -4), (1.1, 0)), "head.r": ((0, 0), (.34, -8), (.58, 7), (1.1, 0)),
                     "mane.s": ((0, 1), (.46, .96), (.58, 1.08), (1.1, 1)), "cap.y": ((0, 0), (.56, 0), (.66, -46), (.80, 4), (1.1, 0)), "cap.r": ((0, 0), (.66, -12), (.84, 3), (1.1, 0)),
                     "hand_R.x": ((0, 0), (.34, -40), (.46, -36), (.56, -196), (.72, -192), (1.1, 0)), "hand_R.y": ((0, 0), (.34, -250), (.46, -262), (.56, 30), (.72, 26), (1.1, 0)), "hand_R.r": ((0, 0), (.34, 20), (.46, 26), (.56, -188), (.72, -184), (1.1, 0)), "hand_R.s": ((.46, 1), (.56, 1.22), (.72, 1.18), (.92, 1)),
                     "hand_L.x": ((0, 0), (.34, 20), (.56, -24), (1.1, 0)), "hand_L.y": ((0, 0), (.34, -70), (.56, -40), (1.1, 0))}
CLIPS = {"goblin": dict(idle=_idle(), walk=_walk(9, 20, .56), attack=SMASH, die=_die()), "archer": dict(idle=_idle(), walk=_walk(7, 14, .62), attack=SHOOT, die=_die(-1)),
         "sentry": dict(idle=_idle(.8, 1.1), walk=_walk(6, 9, .76), attack=STAB, die=_die()), "briar": dict(idle=_idle(1.1, .8), walk=_walk(6, 24, .44, False), attack=BITE, die=_die(-1, .8)),
         "shroom": dict(idle=_idle(.7, 1.3), walk=_walk(5, 10, .90), attack=SLAM, die=_die(1, 1.4)), "boar": dict(idle=_idle(.6, 1.4), walk=_walk(4.5, 14, .96), attack=CRUSH, die=_die(-1, 2.2))}
CLIPS["boar"]["walk"][2].update({"head.y": ((0, 5), (.24, -6), (.48, 5), (.72, -6), (.96, 5)), "head.r": ((0, -3), (.48, 3), (.96, -3))})
CLIPS["briar"]["walk"][2].update({"thorns.s": ((0, 1.05), (.11, .97), (.22, 1.05), (.33, .97), (.44, 1.05))})


def value(keys, t):
    """smooth between keys, still at each of them"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            q = (t - a) / (b - a); q = q * q * (3 - 2 * q)
            return x + (y - x) * q
    return keys[-1][1]


def svg(u, clip=None, t=0.0, dead=False, spread=0.0, only=None):
    """the unit at rest or in a clip; spread > 0 pulls the bones apart"""
    ch = {} if clip is None else {k: value(v, t) for k, v in CLIPS[u.id][clip][2].items()}
    dead = dead or clip == "die"
    def tf(b):
        par, x, y, r = u.bones[b]
        q = lambda c, d: ch.get(f"{b}.{c}", d)
        s = q("s", 1)
        m = f'translate({x + q("x", 0):.1f} {y + q("y", 0):.1f}) rotate({r + q("r", 0):.2f}) scale({s * q("sx", 1):.3f} {s * q("sy", 1):.3f})'
        return (tf(par) + " " if par else "") + m
    o = ""
    for name, b, z, art, state in sorted(u.layers, key=lambda l: l[2]):
        if state and (state == "dead") != dead or ch.get(name + ".show", 1) < .5 or only and name not in only: continue
        o += f'<g transform="{tf(b)}">{art}</g>'
    return o
