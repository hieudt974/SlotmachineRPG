"""Skeleton King, boss concept DRAFT. Code-drawn SVG, no image model.
python draw_skeleton_king.py OUT.svg      Left/right in the group names = side of the IMAGE.
Every part is its own <g id> with data-pivot (canvas pixels, top-left origin); hidden joints are drawn in full."""
import sys
W, H = 1240, 1000
INK = "#35170f"; LW = 20
BONE, BONE_D = "#f7e8c6", "#dfc393"
GOLD, GOLD_D, GOLD_IN = "#f4b52f", "#d4871f", "#9c5716"
PLUM, PLUM_D = "#80507a", "#613859"
STONE, STONE_D, STONE_T = "#a3a4b2", "#7f7f90", "#cfd0d9"
WOOD, WOOD_D = "#8b5131", "#683820"
DARK, EYE, EYE_C = "#43232a", "#ffab1a", "#ffe48f"
_n = [0]

def rp(pts, close=True):
    """polygon with round corners: (x, y, r)"""
    out = []; n = len(pts)
    for i, (x, y, r) in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        def to(q):
            dx, dy = q[0] - x, q[1] - y; l = (dx * dx + dy * dy) ** .5 or 1; k = min(r, l / 2) / l
            return x + dx * k, y + dy * k
        p, q = to(a), to(b)
        out.append(f"{'M' if not i else 'L'}{p[0]:.1f},{p[1]:.1f} Q{x:.1f},{y:.1f} {q[0]:.1f},{q[1]:.1f}")
    return " ".join(out) + "Z"
def ell(x, y, a, b): return f"M{x-a},{y} A{a},{b} 0 1 1 {x+a},{y} A{a},{b} 0 1 1 {x-a},{y}Z"
def F(d, c): return f'<path d="{d}" fill="{c}"/>'
def L(d, w=LW * .7, c=INK): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
def S(d, base, shade=None, off=(-14, -12), inner="", w=LW):
    """flat shape + at most one shadow + outline. off: how far the light part is pushed off the shadow side; or a path of the shadow"""
    if not shade: return F(d, base) + inner + L(d, w)
    _n[0] += 1; c = f"clip{_n[0]}"
    body = (F(d, base) + F(off, shade)) if isinstance(off, str) else F(d, shade) + f'<g transform="translate({off[0]} {off[1]})">{F(d, base)}</g>'
    return f'<clipPath id="{c}"><path d="{d}"/></clipPath><g clip-path="url(#{c})">{body}{inner}</g>' + L(d, w)
def G(i, pivot, body, tf=""): return f'\n<g id="{i}" data-pivot="{pivot[0]} {pivot[1]}"' + (f' transform="{tf}"' if tf else "") + f'>{body}</g>'
def bone(a, b, w):
    """sausage from a to b"""
    ln = lambda dx, dy, ww, c: L(f"M{a[0]+dx},{a[1]+dy} L{b[0]+dx},{b[1]+dy}", ww, c)
    return ln(0, 0, w + 2 * LW * .5 + LW * .5, INK) + ln(0, 0, w - LW * .5, BONE_D) + ln(-4, -4, w - LW * .5 - 10, BONE)
def rib(y, half, dip, w):
    q = lambda dy, dx=0: f"M{CX-half+dx},{y+dy} Q{CX},{y+dip*2+dy} {CX+half-dx},{y+dy}"
    return L(q(0), w + LW * 1.5, INK) + L(q(0), w - LW * .5, BONE_D) + L(q(-6, 2), w - LW * .5 - 12, BONE)
CX = 530

# ---------------------------------------------------------------- mantle, far half
mantle_back = G("mantle_back", (CX, 560), S(
    "M320,520 C236,610 210,720 218,806 C220,846 244,862 290,864 C330,866 360,858 384,842 C440,878 620,878 676,842 C700,858 730,866 770,864 C816,862 840,846 842,806 C850,720 824,610 740,520Z", PLUM_D))

# ---------------------------------------------------------------- legs
def leg(side, i):
    x = CX + side * 122; f = x + side * 12
    foot = rp([(f-74, 832, 44), (f+74, 832, 44), (f+92, 918, 46), (f-92, 918, 46)])
    toes = "".join(L(f"M{f+k},{914} V{892}", LW * .65) for k in (-30, 30))
    return G(i, (x, 780), bone((x, 770), (x + side * 6, 850), 98) + S(foot, BONE, BONE_D, (-6, -16)) + toes)
legs = leg(-1, "leg_left") + leg(1, "leg_right")

# ---------------------------------------------------------------- body
pelvis = G("pelvis", (CX, 800), S(rp([(CX-150, 760, 40), (CX+150, 760, 40), (CX+122, 846, 44), (CX, 872, 50), (CX-122, 846, 44)]), BONE, BONE_D, (-6, -16)))
barrel = S("M300,545 C256,630 280,748 372,790 C440,818 620,818 688,790 C780,748 804,630 760,545 C700,500 360,500 300,545Z", DARK)
torso = G("torso", (CX, 790), (barrel + rib(748, 146, 13, 44) + rib(684, 200, 17, 50) + rib(614, 220, 20, 56)))

# ---------------------------------------------------------------- arms
def fist(x, y, k=1.25):
    q = lambda a, b: f"{x+a*k:.1f},{y+b*k:.1f}"
    return S(f"M{q(-62,-22)} C{q(-60,-66)} {q(-20,-74)} {q(8,-70)} C{q(50,-68)} {q(72,-34)} {q(68,8)} C{q(66,48)} {q(34,66)} {q(-2,64)} C{q(-44,64)} {q(-68,30)} {q(-62,-22)}Z", BONE, BONE_D, (-8, -14))
ls, le, lh = (296, 565), (182, 672), (164, 782)
arm_left = G("arm_left", ls, G("forearm_left", le, bone(le, lh, 96)
    + G("hand_left", lh, fist(lh[0], lh[1] + 14) + L(f"M{lh[0]-24},{lh[1]+92} v-26 M{lh[0]+24},{lh[1]+92} v-26", LW * .7) + L(f"M{lh[0]+82},{lh[1]+8} q-30,0 -36,26", LW * .7))) + G("upper_left", ls, bone(ls, le, 112)))
rs, re, rh = (764, 565), (868, 690), (948, 632)
arm_right = G("arm_right", rs, G("upper_right", rs, bone(rs, re, 112)) + G("forearm_right", re, bone(re, rh, 100)))
hand_right = G("hand_right", rh, fist(rh[0], rh[1], 1.15) + L(f"M{rh[0]-68},{rh[1]-22} h46 M{rh[0]-70},{rh[1]+16} h46", LW * .7))

# ---------------------------------------------------------------- hammer: a tombstone across a stick (drawn upright around the grip, then tilted)
gx, gy = rh
HY = 268   # middle of the head above the grip
def stone(dy):   # a gravestone lying on its side: round top to the right
    a, b = gy - HY - 98 + dy, gy - HY + 98 + dy
    return f"M{gx-112},{a} H{gx+72} C{gx+204},{a} {gx+204},{b} {gx+72},{b} H{gx-112}Z"
def plinth(dy): return rp([(gx-158, gy-HY-122+dy, 22), (gx-92, gy-HY-122+dy, 22), (gx-92, gy-HY+122+dy, 22), (gx-158, gy-HY+122+dy, 22)])
stick = S(rp([(gx-28, gy-220, 6), (gx+28, gy-220, 6), (gx+30, gy+146, 26), (gx-30, gy+146, 26)]), WOOD, WOOD_D, (-16, 0))
head_ = S(stone(-40), STONE_T) + S(plinth(-40), STONE_T) + S(stone(0), STONE, STONE_D, (0, -26)) + S(plinth(0), STONE, STONE_D, (0, -26))
hammer = G("weapon", rh, G("handle", rh, stick) + G("hammer_head", (gx, gy-HY), head_), f"rotate(9 {gx} {gy})")

# ---------------------------------------------------------------- mantle, near half: two shoulder caps and a collar in one piece
mantle_front = G("mantle_front", (CX, 515), f'<g transform="translate(0 -52)">' + S(
    "M530,664 C480,664 446,652 420,634 C390,668 296,692 234,652 C196,616 226,536 308,508 C392,482 668,482 752,508 C834,536 864,616 826,652 C764,692 670,668 640,634 C614,652 580,664 530,664Z", PLUM, PLUM_D, (0, -20)) + "</g>")

# ---------------------------------------------------------------- head (own coordinates, middle x = 470, placed as one piece)
HX = 470
skull_d = "M470,212 C602,212 684,296 684,402 C684,462 660,500 616,514 C594,522 590,536 588,560 C586,598 540,602 529,578 C520,602 480,602 470,580 C460,602 420,602 411,578 C400,602 354,598 352,560 C350,536 346,522 324,514 C280,500 256,462 256,402 C256,296 338,212 470,212Z"
jaw = G("jaw", (HX, 560), S(rp([(372, 556, 20), (568, 556, 20), (560, 640, 50), (380, 640, 50)]), BONE_D))
def socket(s):   # heavy brow: the top edge falls to the nose
    x = lambda v: HX + s * v
    d = f"M{x(32)},436 C{x(34)},420 {x(52)},412 {x(72)},400 L{x(134)},366 C{x(156)},358 {x(170)},380 {x(168)},412 C{x(166)},456 {x(134)},478 {x(98)},476 C{x(62)},474 {x(30)},462 {x(32)},436Z"
    return F(d, INK) + F(f"M{x(62)},430 L{x(136)},394 C{x(150)},424 {x(134)},456 {x(104)},456 C{x(80)},456 {x(64)},446 {x(62)},430Z", EYE) + F(ell(x(104), 432, 10, 10), EYE_C)
nose = F("M470,478 C482,478 496,502 490,512 C484,520 476,512 470,512 C464,512 456,520 450,512 C444,502 458,478 470,478Z", INK)
teeth = L("M411,580 V552 M470,582 V552 M529,580 V552", LW * .7)
cheek = "M700,380 L700,620 L340,620 L340,520 C400,560 600,560 640,440 C652,400 650,360 640,320Z"
skull = G("skull", (HX, 560), S(skull_d, BONE, BONE_D, "M640,290 C664,380 640,470 590,488 C574,496 566,520 566,620 L720,620 L720,290Z") + nose + teeth)
eyes = G("eyes", (HX, 430), socket(-1) + socket(1))
# crown: a ring seen from above, so its far wall shows behind the three front points
back = S("M-160,-60 C-150,-150 150,-150 160,-60 L140,-10 L-140,-10Z", GOLD_IN)
front = S("M-170,-4 C-182,-44 -192,-88 -194,-122 C-194,-160 -150,-166 -132,-134 C-118,-108 -106,-84 -88,-70 C-68,-86 -58,-112 -46,-138 C-28,-172 28,-172 46,-138 C58,-112 68,-86 88,-70 C106,-84 118,-108 132,-134 C150,-166 194,-160 194,-122 C192,-88 182,-44 170,-4 C158,20 96,48 0,48 C-96,48 -158,20 -170,-4Z", GOLD, GOLD_D, (0, -24))
crown = G("crown", (HX, 290), f'<g transform="translate(462 276) rotate(-7)">{back}{front}</g>')
head = G("head", (530, 540), f'<g transform="translate(530 540) scale(.95) translate(-470 -574)">{jaw}{skull}{eyes}{crown}</g>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-anchor="{CX} 908">'
       + mantle_back + pelvis + legs + torso + arm_left + arm_right + hammer + hand_right + mantle_front + head + "\n</svg>\n")
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write(svg)
