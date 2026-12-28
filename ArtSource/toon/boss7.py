"""Six bosses after the approved concept of 2026-12-28 (Concept/Boss_v03): rounder, fewer lines, one flat shadow, hands without fingers.
The Sun Tyrant stays as he was (bosses.py), and so do the frames, hits and times of every clip.

The points are pixels of the concept: 1024 x 1024, body axis x = 512, ground y = 905. `fit` turns a finished drawing into units of the rig, feet at (0, 0).
Hands and weapons of the key poses (*_KEYS) are in the same pixels. A weapon hangs on the hand: `hl` = from the hand to its head, `pom` = to the pommel.
"""
from rig import *
from bosses import stage, ex, unit, arc, splash, stones, puffs, alert, STEP

OL, IN = 20, 12                                                     # contour of the parts, contour in the face
GO, GOS, GOD = "#ffc533", "#f0a326", "#d98620"


# ------------------------------------------------------------------ shapes
def rp(pts, r=24):
    """polygon with round corners, a point may bring its own radius; sharp tips get a rounder end"""
    q = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts]; d = ""
    for i, (x, y, rad) in enumerate(q):
        (ax, ay, _), (bx, by, _) = q[i - 1], q[(i + 1) % len(q)]; la, lb = math.hypot(ax - x, ay - y) or 1, math.hypot(bx - x, by - y) or 1
        if ((ax - x) * (bx - x) + (ay - y) * (by - y)) / (la * lb) > .25: rad *= 1.5
        a, b = min(rad, la * .49) / la, min(rad, lb * .49) / lb
        d += f"{'L' if i else 'M'}{x + (ax - x) * a:.1f},{y + (ay - y) * a:.1f} Q{x:.1f},{y:.1f} {x + (bx - x) * b:.1f},{y + (by - y) * b:.1f} "
    return d + "Z"
def mir(*left): return list(left) + [(1024 - q[0], *q[1:]) for q in reversed(left) if q[0] != 512]
def burst(cx, cy, tips, valley, r_tip=30, r_val=16):
    o = []; pt = lambda a, r: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    for i, (a, r) in enumerate(tips):
        o.append((*pt(a, r), r_tip))
        if i + 1 < len(tips): o.append((*pt((a + tips[i + 1][0]) / 2, valley), r_val))
    return o
def part(d, col, ink, inner="", sw=OL): return F(d, col) + (clip(d, inner) if inner else "") + L(d, ink, sw)
def below(y, dip, col): return F(f"M-400,{y} H0 Q512,{y + dip} 1024,{y} H1500 V1400 H-400Z", col)
def flipped(s): return f'<g transform="translate(1024 0) scale(-1 1)">{s}</g>'
def both(s): return s + flipped(s)
def fit(s, k): return g(s, -512 * k, -905 * k, k)
def eye(p, q, col, ink, sw=IN, brow=0):
    """q: outer top, inner top, inner bottom, outer bottom of the left eye"""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = [t[:2] for t in q]
    if p.eye == "blink": return both(L(f"M{ax + 6},{ay + (dy - ay) * .62:.0f} Q{(ax + bx) / 2:.0f},{(cy + dy) / 2 + 6:.0f} {bx - 4},{by + (cy - by) * .5:.0f}", ink, 17))
    k = {"mad": .86, "wow": 1.16}.get(p.eye, 1); s = lambda x, y: ay + (by - ay) * (x - ax) / (bx - ax) + (y - (ay + (by - ay) * (x - ax) / (bx - ax))) * k
    return both(part(rp([q[0], q[1], (cx, s(cx, cy), q[2][2]), (dx, s(dx, dy), q[3][2])]), col, ink, "", sw) + (L(f"M{ax - 10},{ay - 11} L{bx + 4},{by - 7}", ink, brow) if brow else ""))
def crown(ink, front, back, bottom, dip, gem):
    x, y, s, c = gem
    return part(rp(back, 26), GOD, ink) + part(rp(front, 26), GO, ink, below(bottom - 34, dip, GOS)) + part(rp([(x, y - s), (x + s * .82, y), (x, y + s), (x - s * .82, y)], 8), c, ink, "", IN)
def mitt(col, ink, k=1.0):
    """a hand without fingers, as the heroes have them; around (0, 0)"""
    return g(part(rp([(-57, -47), (57, -47), (61, 48), (-61, 48)], 46), col, ink), 0, 0, k)
def arm(x0, y0, x1, y1, q, col, ink, w, cuff=None, size=235):
    """sleeve from the shoulder to the hand. The elbow points outwards (q: -1 left, 1 right), far out when the hand is above the head"""
    d = math.hypot(x1 - x0, y1 - y0) or 1; up = max(0, min(1, (620 - y1) / 220)); h = max(math.sqrt(max(0, size ** 2 - d ** 2)) * .5, .62 * d * up, 16)
    nx, ny = (y1 - y0) / d, -(x1 - x0) / d
    if nx * q < 0 or abs(nx) < .05 and ny < 0: nx, ny = -nx, -ny
    cx, cy = (x0 + x1) / 2 + nx * h, (y0 + y1) / 2 + ny * h; e = f"M{x0:.0f},{y0:.0f} Q{cx:.0f},{cy:.0f} {x1:.0f},{y1:.0f}"; s = L(e, ink, w + OL) + L(e, col, w - OL)
    if cuff:
        t = max(.4, 1 - 62 / (d + h * .5)); x, y = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y1; a = math.degrees(math.atan2((1 - t) * (cy - y0) + t * (y1 - cy), (1 - t) * (cx - x0) + t * (x1 - cx))) - 90
        s += g(part(rp([(-w * .55, -21), (w * .55, -21), (w * .55, 21), (-w * .55, 21)], 14), cuff, ink), x, y, 1, a)
    return s
def pauldron(x, y, ink, rx=78, ry=60): return part(E(x, y, rx, ry), GO, ink, F(f"M{x - 200},{y + 12} Q{x},{y + 50} {x + 200},{y + 12} V{y + 200} H{x - 200}Z", GOS))
def boots(p, x0, x1, col, sole, ink, k):
    o = ""
    for f, m in ((p.fL, False), (p.fR, True)):
        s = part(rp([(x0 + 14, 752, 24), (x1 - 8, 752, 24), (x1 + 6, 895, 46), (x0 - 8, 895, 46)]), col, ink, F(R(-100, 866, 1200, 200, 0), sole)); s = fit(flipped(s) if m else s, k); o += g(s, f[0] * 2.4, f[1] * 2.2)
    return o
def pose_of(p, rest): return dict(rest, **{a: v for a, v in (p.ex or {}).items() if a in rest})
def along(x, y, rot, d): a = math.radians(rot); return x + math.sin(a) * d, y - math.cos(a) * d       # d towards the head of the weapon
SW = 3.4                                                            # how far the hands swing with the poses of rig.py


# ================================================================== Redthorn Boar: all mane and mallet, two hands on it
BI, HIDE, GLOVE = "#32101a", "#57384f", "#8a4d3c"; BK = .654
BOAR = dict(mid=(503, 731), rot=68, sep=105, hl=335, pom=120)
def boar_hammer(hl, pom):
    """points up, (0, 0) = middle between the hands"""
    hoop = lambda y: L(f"M-140,{y} Q0,{y + 34} 140,{y}", BI, 70) + L(f"M-140,{y} Q0,{y + 34} 140,{y}", "#d5dcea", 46)
    head = part("M-86,-116 Q-114,0 -86,116 Q0,148 86,116 Q114,0 86,-116Z", "#b9682f", BI, hoop(-80) + hoop(80)) + part(E(0, -118, 86, 27), "#dc9450", BI) + part(E(0, 16, 24), GO, BI, "", IN)
    return part(R(-21, -hl + 60, 42, hl + pom - 60, 14), "#d9923f", BI) + part(E(0, pom, 32), GO, BI) + g(head, 0, -hl, 1, -90)
def boar_head(p):
    m = p.mouth; s = both(around(part(rp([(360, 430, 20), (168, 418, 36), (226, 556, 60), (360, 570, 20)]), "#7a4434", BI, F(rp([(350, 465), (222, 446), (250, 520), (350, 545)], 24), "#b4685c")), 340, 500, -p.lag * .8))
    if m > .3: s += part(rp(mir((420, 600, 30), (438, 668 + 34 * m, 44))), "#7c2030", BI, F(E(512, 672 + 34 * m, 46, 22), "#ff7d86"))
    s += part(rp(mir((334, 360, 90), (300, 560, 120), (414, 668, 90))), "#f3bf98", BI, F("M250,300 H774 V560 Q690,598 612,540 L512,500 L412,540 Q334,598 250,560Z", "#54293a"))
    if m > .3: s += part(rp(mir((452, 622, 20), (462, 664 + 26 * m, 34))), "#7c2030", BI, F(E(512, 676 + 26 * m, 34, 18), "#ff7d86"), IN + 2)
    s += g(part(E(512, 592, 92, 60), "#ffdcbc", BI) + F(E(480, 594, 12, 19), "#8d3a3a") + F(E(544, 594, 12, 19), "#8d3a3a"), 0, -9 * m)
    s += eye(p, [(354, 452, 14), (480, 508, 16), (452, 562, 34), (376, 548, 34)], "#fff0a0", "#ffb62e")
    s += crown(BI, mir((376, 420), (344, 182, 22), (452, 292, 40), (512, 256, 18)), mir((384, 380), (400, 212, 40), (512, 182, 60)), 400, 60, (512, 352, 36, "#e0304a"))
    return s + part("M330,376 Q512,456 694,376 L700,424 Q512,512 324,424Z", GO, BI)
def boar(p):
    q = 1 + abs(p.lag) * .003 + .04 * p.mouth; tips = [(222, 390), (194, 392), (165, 385), (138, 392), (112, 400), (87, 420), (62, 400), (36, 390), (10, 380), (-18, 370), (-42, 385)]
    b = around(part(rp(burst(512, 505, [(a, r * q) for a, r in tips], 296)), "#e23b3f", BI, below(640, 90, "#b3263a")), 512, 600, p.lag * .35)
    v = "M250,752 L512,822 L774,752"; b += part(rp([(300, 640, 80), (724, 640, 80), (748, 852, 90), (276, 852, 90)]), HIDE, BI, L(v, BI, 74) + L(v, GO, 44)) + part(rp(mir((350, 625), (404, 712), (512, 762)), 44), "#c9283a", BI)
    k = pose_of(p, BOAR); mx, my = k["mid"][0] + p.R[0] * SW, k["mid"][1] + p.R[1] * SW; rot = k["rot"] + p.R[2] * .35
    lo, hi = along(mx, my, rot, -k["sep"]), along(mx, my, rot, k["sep"]); key, age = ex(p, "key", ""), ex(p, "age")
    if key == "hit": lo, hi = hi, lo                                # the hammer stands on its head: the left hand is the upper one
    arms = arm(286, 700, *lo, -1, HIDE, BI, 92) + pauldron(282, 672, BI, 74, 62) + arm(738, 700, *hi, 1, HIDE, BI, 92) + pauldron(742, 672, BI, 74, 62)
    b += around(boar_head(p), 512, 660, p.lag * .3) + arms + g(boar_hammer(k["hl"], k["pom"] + k["sep"]), mx, my, 1, rot) + "".join(g(mitt(GLOVE, BI), *h, 1, rot - 90) for h in (lo, hi)); b = fit(b, BK); fx = ""
    if key == "top" and age < 2: b = g(arc(352, -70, 84, 66, "#ffc94a"), 0, -270, op=.95) + b
    if key == "hit" and age < 3: fx = splash("#ffb52e", "#c4640c", 205, 120, (1, 1.1, .8)[age], (1, .95, .6)[age])
    if key == "hit" and age > 0: fx += puffs(age - 1) + stones("#6d5344", BI, age)
    return stage(p, b + (alert(150, -440) if key == "coil" and p.clip == "skill" else ""), 172, boots(p, 322, 484, "#7a4434", "#5a2f2b", BI, BK)) + (g(fx, p.x * STEP, 6) if fx else "")
BOAR_KEYS = dict(coil=dict(sx=1.1, sy=.88, lean=-4, lag=6, ex=dict(mid=(490, 744), rot=56)),
                 lift=dict(y=-4, sx=.97, sy=1.05, lean=-5, lag=9, mouth=.5, ex=dict(mid=(512, 372), rot=-6, sep=56, hl=226, pom=52)),
                 top=dict(y=-13, sx=.93, sy=1.1, lean=-3, lag=11, eye="wow", mouth=1, fL=(-4, -7, 0), fR=(4, -9, 0), ex=dict(mid=(512, 300), rot=-12, sep=54, hl=220, pom=52)),
                 hit=dict(sx=1.16, sy=.86, lag=-15, mouth=.4, ex=dict(mid=(512, 706), rot=180, sep=36, hl=112, pom=34)),
                 back=dict(sx=1.03, sy=.97, lag=6, eye="n", ex=dict(mid=(504, 704), rot=98, sep=96, hl=306, pom=90)),
                 end=dict(lag=3, eye="n", ex=dict(mid=(503, 728), rot=74)))


# ================================================================== Gnash the Maw: crocodile captain, the anchor in one hand
GI, CO, COS, MITT, IRON = "#1b1d2c", "#2f62d8", "#2349ac", "#6cc647", "#c3cbe0"; GK = .664
GNASH = dict(hand=(794, 752), rot=9, left=(246, 798))
def big_anchor():
    """(0, 0) = the hand, points up"""
    d = "M-118,-178 Q-150,-372 0,-384 Q150,-372 118,-178 Q100,-176 58,-224 Q80,-300 0,-304 Q-80,-300 -58,-224 Q-100,-176 -118,-178Z"
    return L(E(0, 76, 26), GI, 34) + L(E(0, 76, 26), IRON, 14) + part(R(-22, -330, 44, 386, 12), IRON, GI) + part(R(-74, -94, 148, 42, 18), IRON, GI) + part(d, IRON, GI, F("M-200,-160 V-260 Q0,-400 200,-260 V-160Z", "#98a2c2"))
def gnash_head(p):
    o = 84 * p.mouth; s = part(rp(mir((352, 380, 80), (322, 560, 80), (370, 680, 70))), "#37a34d", GI)
    s += part(rp([(332, 596, 40), (692, 596, 40), (672, 752 + o, 74), (352, 752 + o, 74)]), "#f7ad43", GI, F(f"M300,560 H724 V{650 + o:.0f} Q512,{690 + o:.0f} 300,{650 + o:.0f}Z", "#7c2030") + (F(E(512, 676 + o, 96, 34), "#ff7d86") + below(664 + o, 26, "#f7ad43") if o > 20 else ""))
    s += "".join(part(rp([(x - 36, 606, 6), (x + 36, 606, 6), (x, 716, 16)]), "#fff8ea", GI, "", IN) for x in (386, 470, 554, 638))
    s += g(part(rp(mir((420, 512, 50), (326, 556, 50), (332, 632, 40))), MITT, GI) + F(E(456, 566, 13, 16), GI) + F(E(568, 566, 13, 16), GI), 0, -8 * p.mouth)
    return s + eye(p, [(356, 420, 14), (486, 474, 16), (462, 536, 38), (378, 528, 38)], "#fff0a0", GI, IN + 4)
def gnash_hat(p):
    s = around(part(rp([(372, 340, 20), (262, 206, 34), (380, 226, 16), (352, 104, 34), (462, 178, 16), (520, 58, 36), (584, 172, 16), (690, 122, 34), (654, 230, 16), (664, 340, 20)]), "#e5383f", GI, below(238, -48, "#b8293a")), 512, 340, p.lag * .7)
    s += part("M356,380 C350,170 674,170 668,380Z", CO, GI) + part("M246,282 Q262,236 322,256 Q512,440 702,256 Q762,236 778,282 Q742,440 512,452 Q282,440 246,282Z", COS, GI, L("M280,268 Q512,500 744,268", GO, 30))
    return s + F(E(512, 274, 48, 42), "#fff8ea") + F(rp([(484, 296), (540, 296), (536, 334), (488, 334)], 10), "#fff8ea") + F(E(493, 278, 13, 15), GI) + F(E(531, 278, 13, 15), GI)
def gnash(p):
    b = around(part(rp(mir((400, 330, 30), (196, 338, 34), (246, 440, 16), (88, 486, 34), (190, 566, 16), (76, 668, 34), (210, 706, 16), (170, 812, 34), (360, 820, 30))), "#2f9a4b", GI, below(640, 60, "#22753f")), 512, 720, p.lag * .3)
    b += part(rp([(284, 630, 90), (740, 630, 90), (766, 846, 84), (258, 846, 84)]), CO, GI, F("M392,600 H632 L650,900 H374Z", GI) + F("M404,600 H620 L638,900 H386Z", GO) + F("M430,600 H594 L608,900 H416Z", "#6d3a35") + F("M424,762 H602 V822 H420Z", "#c22f40")) + part(E(512, 792, 36), GO, GI)
    k = pose_of(p, GNASH); hx_, hy_ = k["hand"][0] + p.R[0] * SW, k["hand"][1] + p.R[1] * SW; lx, ly = k["left"][0] + p.L[0] * SW, k["left"][1] + p.L[1] * SW; rot = k["rot"] + p.R[2] * .5
    left = arm(284, 680, lx, ly, -1, CO, GI, 104, GO, 190) + g(mitt(MITT, GI, 1.08), lx, ly, 1, p.L[2] * .4) + pauldron(286, 646, GI, 78, 56); right = arm(740, 680, hx_, hy_, 1, CO, GI, 104, GO if math.hypot(hx_ - 740, hy_ - 680) > 125 else None, 190) + pauldron(738, 646, GI, 78, 56)
    head = around(gnash_head(p) + gnash_hat(p), 512, 700, p.lag * .3); b += (right + head + left if hy_ < 560 else head + left + right) + g(big_anchor(), hx_, hy_, 1, rot) + g(mitt(MITT, GI, 1.08), hx_, hy_, 1, rot)
    key, age = ex(p, "key", ""), ex(p, "age"); fx = g(arc(352, -46, 84, 84, "#7fb6ea"), 90, -140, op=(.95, .6)[age]) if key == "hit" and age < 2 else ""
    return stage(p, fx + fit(b, GK) + (alert(150, -440) if key == "coil" and p.clip == "skill" else ""), 180, boots(p, 316, 480, "#7a4a37", "#57342d", GI, GK))
GNASH_KEYS = dict(coil=dict(x=-4, sx=1.08, sy=.9, lean=-5, lag=6, L=(6, -2, 0), ex=dict(hand=(826, 742), rot=34)),
                  top=dict(x=-6, y=-3, sx=.95, sy=1.07, lean=-9, lag=12, eye="wow", mouth=.5, L=(4, 4, 0), ex=dict(hand=(818, 420), rot=-8)),
                  hit=dict(x=6, sx=1.14, sy=.9, lean=9, lag=-16, mouth=1, L=(-8, -8, 0), fR=(6, 0, 0), ex=dict(hand=(858, 672), rot=84)),
                  back=dict(x=3, sx=1.02, sy=.98, lean=4, lag=6, mouth=.2, eye="n", ex=dict(hand=(830, 726), rot=44)),
                  end=dict(lag=3, eye="n", ex=dict(hand=(800, 748), rot=18)))


# ================================================================== Cinderjaw: magma dragon on four paws
CI, CR, CRS, HO, HOS, BO, BOS = "#340c16", "#e23c36", "#b32636", "#ff9a2e", "#e87722", "#fdebc4", "#e8c995"; CK = .656
def paw(body, col, shade, ink, xs):
    return part(body, col, ink, F("M-200,822 H0 Q230,776 460,822 H700 V1200 H-200Z", shade)) + "".join(part(rp([(x - 27, 832, 22), (x + 27, 832, 22), (x + 15, 898, 15), (x - 15, 898, 15)]), BO, ink, "", IN) for x in xs)
def lifted(col, shade, ink):
    """a front paw in the air, (0, 0) = its middle: a round paw, the claws hang over its lower edge"""
    return part(rp([(-92, -84), (92, -84), (108, 62), (-108, 62)], 74), col, ink, below(26, 0, shade)) + "".join(part(rp([(x - 27, 14, 22), (x + 27, 14, 22), (x + 13, 92, 13), (x - 13, 92, 13)]), BO, ink, "", IN) for x in (-62, 0, 62))
def forelegs(p, leg, k, col, shade, ink, w):
    """both front legs with the poses L, R; a raised one gets an upper arm and comes in front of the head. Returns (behind the head, before the head)"""
    lo = hi = ""; walk = p.clip == "walk"
    for f, side, m in ((p.fL, p.L, False), (p.fR, p.R, True)):
        dx, dy, a = f[0] * 1.2 + (0 if walk else side[0] * STEP), f[1] * 2.6 + (0 if walk or not p.ex else side[1] * STEP), side[2] if p.ex else 0; dx, dy = dx / k, dy / k; s = around(leg, 212, 780, -a if m else a)
        if dy < -90:
            x, y = 212 + (-dx if m else dx), 740 + dy; e = f"M310,700 Q{x + 20:.0f},750 {x:.0f},{y + 20:.0f}"; hi += (flipped if m else str)(L(e, ink, w + OL) + L(e, col, w - OL) + g(lifted(col, shade, ink), x, y, 1, -a if m else a))
        else: lo += g(flipped(s) if m else s, dx, dy)
    return lo, hi
def tail_flame(t):
    w = 9 * math.sin(t * 2 * math.pi); return part(f"M{850 + w:.0f},92 C868,172 948,200 944,284 C942,344 904,372 868,372 C828,372 794,344 796,290 C798,252 822,240 {822 - w * .5:.0f},200 C846,186 858,146 {850 + w:.0f},92Z", "#ff7a26", CI, F(f"M{872 + w * .5:.0f},228 C882,266 910,280 906,318 C900,364 836,364 832,318 C830,284 866,268 {872 + w * .5:.0f},228Z", "#ffe06a"))
def cinder_head(p):
    o, up = 82 * p.mouth, -36 * p.mouth
    s = both(part("M330,446 C240,440 206,350 236,252 C246,220 286,226 290,258 C296,300 326,316 372,322Z", BO, CI, F("M170,330 Q260,420 400,400 V480 H150Z", BOS)))
    s += part(rp(mir((312, 302, 110), (262, 600, 90), (300, 720, 60))), CR, CI) + F(E(452, 612, 15, 11), CI) + F(E(572, 612, 15, 11), CI) + eye(p, [(326, 448, 12), (466, 504, 14), (440, 580, 42), (346, 568, 42)], "#ffe06a", CI, IN + 2, 28)
    s += part("M512,236 C572,300 566,440 512,548 C458,440 452,300 512,236Z", HO, CI, F("M512,200 H600 V600 H512Z", HOS)); fire = ""
    if o > 6:                                                       # the furnace: dark rim, orange, yellow in the middle
        y0, y1 = 640 + up, 716 + o; h = y1 - y0; fire = part(R(306, y0, 412, h, 30), "#7a1410", CI, F(E(512, y1, 190, h * .62), "#ff6a1f") + F(E(512, y1, 140, h * .46), "#ffd23f") + F(E(512, y1, 84, h * .28), "#fff6cf"))
    jaw = part(rp([(246, 604, 26), (308, 672, 20), (348, 676, 8), (378, 600, 18), (410, 680, 8), (614, 680, 8), (646, 600, 18), (676, 676, 8), (716, 672, 20), (778, 604, 26), (754, 790, 70), (270, 790, 70)]), BO, CI, below(746, 34, BOS))
    return fire + g(s, 0, up) + g(jaw, 0, o)
def cinderjaw(p):
    a = 4 * p.wing + p.lag * .5
    b = around(part("M650,760 C830,760 944,640 934,470 C930,390 892,336 852,330 C812,336 806,384 818,440 C834,530 770,580 650,570Z", CRS, CI) + around(tail_flame(p.t), 868, 360, -a), 690, 700, a)
    b += part(rp(mir((352, 330, 10), (366, 172, 30), (446, 236, 14), (512, 92, 34))), HO, CI, F(R(512, 0, 512, 512, 0), HOS)) + part(rp(mir((330, 250, 110), (270, 640, 100))), CRS, CI)
    b += part(rp(mir((320, 640, 60), (330, 812, 100))), CRS, CI, F(E(512, 812, 132, 60), "#eba766"))
    b += both(around(part(rp([(340, 470, 20), (112, 452, 30), (190, 540, 14), (96, 610, 30), (330, 640, 20)]), CR, CI, F(R(0, 400, 176, 300, 0), HO)), 340, 560, -p.lag * .5))
    lo, hi = forelegs(p, paw(rp([(136, 660, 90), (300, 650, 80), (344, 780, 50), (338, 882, 50), (88, 882, 50), (76, 780, 80)]), CR, CRS, CI, (142, 212, 282)), CK, CR, CRS, CI, 150)
    b = fit(b + lo + around(cinder_head(p), 512, 720, p.lag * .3) + hi, CK); hind = fit(both(part(rp([(336, 720, 30), (462, 720, 30), (470, 862, 40), (330, 862, 40)]), "#8f1c30", CI)), CK); key, age = ex(p, "key", ""), ex(p, "age"); fx = ""
    if key == "hit" and age < 3 and p.clip == "attack": fx = splash("#ff8a2b", "#c4320c", 268, 200, (1, 1.1, .8)[age], (1, .95, .6)[age]).replace("#ffffff", "#ffe98a")
    if key == "top": b = g(arc(290, -112, -40, 80, "#ff7a1f", "#ffe98a"), -20, -130, op=.95) + b
    return stage(p, b + (alert(104, -450) if key == "coil" and p.clip == "skill" else ""), 236, (g(fx, p.x * STEP, 4) if fx else "") + hind, .35) + (g(stones("#6d4a44", CI, age, 1.9), p.x * STEP, 6) if fx else "")
CINDER_KEYS = dict(coil=dict(sx=1.08, sy=.9, lag=6, L=(0, 0, 0)),
                   top=dict(y=-3, sx=.96, sy=1.07, lean=5, lag=10, eye="mad", mouth=1, L=(-10, -46, 14)),
                   hit=dict(sx=1.12, sy=.9, lag=-12, mouth=.35), draw=dict(x=-2, sx=1.09, sy=.9, lean=-5, lag=12, mouth=.12), fire=dict(y=1, sx=1.06, sy=.98, lag=-9, mouth=1),
                   back=dict(sx=.99, sy=1.02, lag=5, mouth=.1, eye="n"), end=dict(lag=2, eye="n"))


# ================================================================== Moonfang: the white wolf, low on his front paws
MI, WH, WHS, PU, PUS = "#24163c", "#fbf7ff", "#cfc3ea", "#6d42bd", "#523093"; MK = .612
def moon_head(p):
    o = 58 * p.mouth; s = part(rp(mir((364, 352, 70), (330, 480, 20), (276, 576, 28), (326, 604, 14), (326, 716, 28), (434, 696 + o * .5, 14), (512, 776 + o, 34))), PU, MI)
    s += part(rp(mir((392, 372, 60), (358, 524, 70), (456, 700 + o, 60))), WH, MI, below(640 + o, 90, "#dcd2f2"))
    if o > 6: s += part(rp(mir((448, 648, 18), (470, 684 + o, 34))), "#7a1b3c", MI, F(E(512, 688 + o, 34, 22), "#ff8fa8"), IN) + both(part(rp([(456, 650, 5), (486, 650, 5), (470, 682, 8)]), "#ffffff", MI, "", 8))
    s += eye(p, [(390, 474, 12), (488, 522, 14), (462, 574, 34), (406, 562, 34)], "#ff56be", MI, IN + 4) + F(rp([(474, 588), (550, 588), (512, 640)], 20), MI)
    if o <= 6: s += L("M512,632 V654 M470,652 Q492,676 512,654 Q532,676 554,652", MI, IN)
    return s + part("M378,226 Q330,432 512,432 Q694,432 646,226 Q622,344 512,344 Q402,344 378,226Z", GO, MI, below(384, 56, GOS))
def moonfang(p):
    b = around(part("M680,700 C860,720 962,590 946,430 C934,310 872,232 792,206 C824,320 800,430 690,500Z", WH, MI, F("M600,560 Q800,500 1000,590 V800 H600Z", "#7a4cc8")), 720, 680, 4 * p.wing + p.lag * .5)
    q = 1 + abs(p.lag) * .003 + .04 * p.mouth; tips = [(208, 372), (182, 382), (156, 376), (132, 368), (110, 362), (90, 366), (70, 362), (48, 368), (24, 376), (-2, 382), (-28, 372)]
    b += around(part(rp(burst(512, 440, [(a, r * q) for a, r in tips], 270)), PU, MI, below(520, 60, PUS)), 512, 600, p.lag * .3) + part(rp(mir((340, 660, 60), (330, 806, 80))), "#dcd2f2", MI)
    lo, hi = forelegs(p, paw(rp([(140, 606, 60), (300, 590, 80), (366, 720, 50), (358, 882, 50), (100, 882, 50), (126, 806, 14), (72, 772, 28), (116, 706, 14), (78, 640, 28)]), WH, WHS, MI, (158, 230, 302)), MK, WH, WHS, MI, 150)
    b += lo + part(rp(mir((376, 660, 20), (400, 800, 28), (452, 772, 12), (512, 848, 30))), GO, MI) + around(moon_head(p), 512, 640, p.lag * .3) + hi
    b = fit(b, MK); hind = fit(both(part(rp([(356, 720, 30), (466, 720, 30), (474, 858, 40), (350, 858, 40)]), WHS, MI)), MK); key, age = ex(p, "key", ""), ex(p, "age"); fx = ""
    if key == "raise": b = g(arc(280, -112, -40, 78, "#8f3fe0", "#f3d9ff"), -30, -120, op=.95) + b
    if key in ("hit", "right", "left") and age < 3: fx = splash("#d264f0", "#7a1fa8", 268, 190, (1, 1.08, .8)[age], (1, .95, .6)[age])
    return stage(p, b + (alert(112, -440) if key == "coil" and p.clip == "skill" else ""), 236, (g(fx, p.x * STEP, 4) if fx else "") + hind, .35)
MOON_KEYS = {"coil": dict(sx=1.08, sy=.9, lag=6), "raise": dict(y=-3, sx=.96, sy=1.07, lean=6, lag=10, eye="wow", mouth=.5, L=(-8, -48, 14)), "hit": dict(x=2, sx=1.12, sy=.89, lag=-14, mouth=1),
             "left": dict(x=-3, sx=1.12, sy=.9, lean=-4, lag=-12, mouth=1, R=(4, -44, -12)), "right": dict(x=3, sx=1.12, sy=.9, lean=4, lag=12, mouth=1, L=(-4, -44, 12)),
             "back": dict(sx=1.02, sy=.99, lag=5, mouth=0, eye="n"), "end": dict(lag=2, eye="n")}


# ================================================================== Raven Queen: five long feathers on each wing
RI, RB, RP, RC = "#1f1434", "#40306a", "#8a49d6", "#5b3a9c"; RK = .634
UP, DN = [(208, 285), (184, 300), (160, 318), (137, 372), (114, 408)], [(268, 215), (257, 262), (246, 296), (234, 306), (221, 286)]      # angle and length of the feathers of the left wing, spread and folded
def feather7(a, l, w, col):
    a = math.radians(a); ux, uy, vx, vy = math.cos(a), -math.sin(a), math.sin(a), math.cos(a); q = lambda t, s, r: (392 + ux * l * t + vx * w * s, 520 + uy * l * t + vy * w * s, r)
    return part(rp([q(0, -.35, 10), q(.62, -.55, 70), q(1.02, 0, 34), q(.62, .55, 70), q(0, .35, 10)]), col, RI)
def wing7(o, lit):
    s = "".join(feather7(c + (a - c) * o, d + (b - d) * o, 128, mix(RP, "#ffffff", .3 * lit)) for (a, b), (c, d) in zip(UP, DN))
    return s + around(part(rp([(430, 380, 30), (318, 330, 34), (296, 392, 12), (236, 420, 34), (252, 480, 12), (210, 540, 34), (262, 572, 12), (268, 636, 34), (430, 640, 30)]), mix(RC, "#ffffff", .2 * lit), RI), 410, 500, -52 * (1 - o))
def raven_head(p):
    m = p.mouth; s = part(rp(mir((364, 296, 90), (326, 440, 60), (300, 530, 28), (376, 536, 14), (398, 596, 30), (512, 606, 60))), RB, RI) + eye(p, [(358, 416, 12), (478, 470, 14), (456, 524, 34), (384, 512, 34)], "#ff8fd0", RI, IN + 4)
    if m > .15: s += part(rp(mir((452, 540, 20), (512, 628 + 46 * m, 26))), GOD, RI, F(E(512, 590 + 26 * m, 30, 26), "#7c2030"), IN + 4)
    s += g(part(rp(mir((512, 418, 50), (430, 488, 40), (512, 634, 28))), "#ffb42e", RI, F(R(512, 300, 300, 400, 0), "#ec8f24")), 0, -22 * m)
    return s + crown(RI, mir((388, 346), (366, 176, 24), (444, 246, 18), (512, 150, 24)), mir((392, 300), (384, 190, 24), (440, 146, 20), (512, 210, 18)), 330, 40, (512, 280, 40, "#3a86f0")) + part("M370,306 Q512,372 654,306 L650,350 Q512,420 374,350Z", GO, RI)
def raven(p):
    key, age = ex(p, "key", ""), ex(p, "age"); o = ex(p, "open", None); lit = ex(p, "lit"); fx = ""
    if o is None: o = .9 + .1 * p.wing if p.clip == "idle" else .62 + .38 * p.wing
    if key == "hit" and age < 3:                                    # a ring and loose feathers fly off with the blow
        r = 262 + 34 * age; fx = g(L(E(0, 0, r), "#c79af0", 11 - 3 * age), 0, -250, op=.8 - .25 * age) + "".join(g(part("M-30,8 Q-12,-22 32,-16 Q16,20 -30,8Z", RP, RI, "", 8), math.cos(math.radians(a)) * (r + 14), -250 + math.sin(math.radians(a)) * (r + 14), 1.1, a + 40) for a in (-122, -62, 34, 146))
    b = part(rp(mir((420, 760, 20), (352, 862, 34), (450, 850, 10), (512, 876, 30))), "#2f2350", RI) + both(wing7(max(0, min(1.08, o)), lit)) + part(rp(mir((376, 440, 60), (330, 690, 110), (404, 858, 90))), RB, RI, F(E(512, 720, 122, 150), RP))
    c = "M396,580 L470,690 M628,580 L554,690"; b += L(c, RI, 30) + L(c, GO, 12) + part(rp(mir((446, 672, 14), (440, 738, 16), (512, 796, 20))), GO, RI) + F("M512,772 C452,734 466,690 492,692 Q508,694 512,708 Q516,694 532,692 C558,690 572,734 512,772Z", "#e0304a")
    leg = part(E(424, 806, 66, 54), RB, RI) + "".join(part(rp([(x - 23, 824, 18), (x + 23, 824, 18), (x + 13, 898, 13), (x - 13, 898, 13)]), "#ffb42e", RI, "", IN) for x in (380, 424, 468))
    b += g(leg, p.fL[0] * 1.2, p.fL[1] * 1.6) + g(flipped(leg), p.fR[0] * 1.2, p.fR[1] * 1.6) + around(raven_head(p), 512, 600, p.lag * .35); b = fx + fit(b, RK)
    if key == "sweep": b += "".join(g(arc(286, 150, 72, 66, "#9a4be6", "#f0d9ff"), 0, -226, flip=q) for q in (False, True))
    return stage(p, b + (alert(120, -450) if key == "coil" and p.clip == "skill" else ""), 130)
RAVEN_KEYS = dict(coil=dict(sx=1.03, sy=.96, lag=4, ex=dict(open=.62)), fold=dict(y=1, sx=1.06, sy=.92, lag=7, ex=dict(open=.02)), sweep=dict(y=-6, sx=.98, sy=1.04, lag=9, mouth=.4, ex=dict(open=.22)),
                  hit=dict(y=-9, sx=1.03, sy=1.04, lag=-8, eye="wow", mouth=1, ex=dict(open=1.08, lit=.6)), back=dict(y=-3, lag=4, eye="n", ex=dict(open=.7)), end=dict(lag=2, eye="n", ex=dict(open=.9)))


# ================================================================== King Gorrum: frost hammer in the right hand, the left one joins for the blow
KI, KB, KM = "#1e1a3a", "#334a9c", "#4c97ee"; KK = .643
KING = dict(hand=(776, 756), rot=9, hl=286, pom=76, left=(276, 792), two=0)         # two: how far the left hand is from the right one, towards the pommel
def king_hammer(hl, pom, down):
    s = part(R(-21, -hl + 40, 42, hl + pom - 40, 14), "#b9682f", KI) + part(E(0, pom, 30), GO, KI)
    h = part(rp([(-110, -90), (110, -90), (110, 86), (-110, 86)], 30), "#b9c2dc", KI, F(R(-160, 32 if down else -120, 320, 80, 0), "#e6eaf6")) + "".join(part(R(x - 28, -104, 56, 204, 18), GO, KI) for x in (-88, 88)) + part(rp([(0, -34), (34, 10), (0, 54), (-34, 10)], 8), "#3a86f0", KI, "", IN)
    return s + g(h, 0, -hl)
def king_head(p):
    o = 22 * p.mouth; s = both(part(E(318, 456, 36, 48), "#c0754a", KI)) + part(rp(mir((338, 320, 80), (328, 560, 60))), "#2a3568", KI)
    s += eye(p, [(364, 446, 10), (484, 494, 12), (468, 532, 24), (378, 524, 24)], "#4fd8ff", KI) if p.eye != "blink" else both(L("M378,488 Q424,520 474,512", "#4fd8ff", 12))
    s += g(both(part(rp([(338, 392, 22), (500, 446, 22), (492, 492, 20), (350, 444, 22)]), "#fdfaff", KI, "", IN + 4)), 0, {"wow": -12, "mad": 5}.get(p.eye, 0))
    s += g(part(rp(mir((364, 600, 30), (344, 690, 60), (428, 706, 14), (512, 786, 44))), "#fdfaff", KI), 0, o)
    s += g(part("M512,604 Q470,672 384,664 Q306,656 288,590 Q352,594 378,556 Q442,500 512,556 Q582,500 646,556 Q672,594 736,590 Q718,656 640,664 Q554,672 512,604Z", "#fdfaff", KI, F("M280,624 Q396,660 512,604 Q628,660 744,624 V720 H280Z", "#cfcdea")), 0, -o * .3) + part(E(512, 540, 46, 38), "#c0754a", KI)
    s += crown(KI, mir((362, 392), (332, 186, 26), (428, 268, 18), (512, 146, 26)), mir((372, 340), (360, 194, 26), (434, 140, 22), (512, 216, 18)), 372, 60, (512, 300, 46, "#3a86f0"))
    return s + part("M346,350 Q512,424 678,350 L676,396 Q512,476 348,396Z", GO, KI)
def king(p):
    b = around(part(rp(mir((330, 590, 60), (136, 842, 40), (330, 866, 40), (512, 850, 40))), "#4a5be0", KI, below(760, 30, "#3642ad")), 512, 620, p.lag * .5)
    b += around(part(rp(mir((420, 220, 30), (254, 214, 34), (270, 304, 16), (134, 330, 34), (192, 410, 16), (86, 476, 34), (180, 530, 16), (132, 632, 34), (330, 660, 30))), "#fdfaff", KI, below(540, 40, "#cfcdea")), 512, 560, p.lag * .3)
    v = "M230,772 Q512,812 794,772"; b += part(rp([(284, 610, 90), (740, 610, 90), (764, 850, 90), (260, 850, 90)]), KB, KI, F(R(200, 800, 624, 224, 0), "#fdfaff") + L(v, KI, 76) + L(v, GO, 46)) + part(rp(mir((450, 748, 14), (446, 818, 16), (512, 868, 18))), GO, KI) + part(rp([(512, 768), (542, 806), (512, 844), (482, 806)], 8), "#3a86f0", KI, "", IN)
    k = pose_of(p, KING); rx, ry = k["hand"][0] + p.R[0] * SW, k["hand"][1] + p.R[1] * SW; rot = k["rot"] + p.R[2] * .5; key, age = ex(p, "key", ""), ex(p, "age")
    lx, ly = along(rx, ry, rot, -k["two"]) if k["two"] else (k["left"][0] + p.L[0] * SW, k["left"][1] + p.L[1] * SW); la = rot if k["two"] else -14 + p.L[2] * .5
    al, ar = arm(280, 690, lx, ly, -1, KB, KI, 108, None, 200) + pauldron(284, 660, KI, 80, 60), arm(744, 690, rx, ry, 1, KB, KI, 108, None, 200) + pauldron(740, 660, KI, 80, 60)
    ham = g(king_hammer(k["hl"], k["pom"] + k["two"], abs((rot + 180) % 360) < 60), rx, ry, 1, rot); hl, hr = g(mitt(KM, KI, 1.08), lx, ly, 1, la), g(mitt(KM, KI, 1.08), rx, ry, 1, rot)
    b += around(king_head(p), 512, 620, p.lag * .3) + (al + ar + ham + hl + hr if k["two"] else al + hl + ar + ham + hr); b = fit(b, KK); fx = ""
    if key == "top": b = g(arc(352, -104, 66, 74, "#2fa8ff"), 10, -310, op=.95) + b
    if key == "hit" and age < 3: fx = splash("#4fc3ff", "#1762c4", 218, 120, (1, 1.1, .8)[age], (1, .95, .6)[age])
    return stage(p, b + (alert(150, -450) if key == "coil" and p.clip == "skill" else ""), 190, boots(p, 296, 474, "#a85a35", "#7f4130", KI, KK)) + (g(fx, p.x * STEP, 6) if fx else "")
KING_KEYS = dict(coil=dict(sx=1.08, sy=.9, lean=-3, lag=5, ex=dict(hand=(806, 752), rot=30)),
                 top=dict(y=-7, sx=.93, sy=1.1, lean=-3, lag=9, eye="wow", mouth=1, ex=dict(hand=(530, 238), rot=10, hl=192, pom=46, two=100)),
                 hit=dict(sx=1.14, sy=.88, lag=-14, mouth=.8, ex=dict(hand=(512, 734), rot=180, hl=84, pom=40, two=72)),
                 back=dict(sx=1.03, sy=.97, lean=-1, lag=6, eye="n", ex=dict(hand=(752, 744), rot=52)),
                 end=dict(lag=3, eye="n", ex=dict(hand=(780, 754), rot=17)))


# ------------------------------------------------------------------ units: frames, hit and times are those of bosses.py, the game is tuned with them
BOSSES = dict(
    thorn_boar=unit(boar, BOAR_KEYS, "coil top hit hit1 back end", "coil~ coil~ lift top~ hit hit1~ hit2~ hit3~ hit4 back end", 4, [170, 170, 170, 170, 70, 70, 70, 70, 80, 110, 180], 1.04),
    mire_gnash=unit(gnash, GNASH_KEYS, "coil top hit hit1 back end", "coil~ top~ hit hit1~ hit2~ back end", 2, [200, 300, 60, 70, 90, 130, 220]),
    rock_cinderjaw=unit(cinderjaw, CINDER_KEYS, "coil top hit hit1 back end", "coil~ draw~ draw~ fire~ fire~ fire~ fire~ back end", 3, [200, 180, 220, 100, 100, 100, 100, 100, 120]),
    howl_moonfang=unit(moonfang, MOON_KEYS, "coil raise hit hit1 back end", "coil~ coil~ raise left right1 left1 end", 3, [200, 170, 120, 160, 160, 160, 120], 1.1),
    band_raven=unit(raven, RAVEN_KEYS, "coil fold hit hit1 back end", "coil~ fold~ fold~ sweep~ hit hit1~ hit2~ back end", 4, [130, 130, 170, 210, 70, 80, 100, 120, 160], 1.08),
    fort_king=unit(king, KING_KEYS, "coil top hit hit1 back end", "coil~ top~ hit hit1~ hit2~ back end", 2, [190, 330, 70, 110, 130, 200, 120], 1.08))
