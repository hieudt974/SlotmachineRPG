"""Goblin wolf rider (replaces the TEMP barrel art of mon_wolf_basic).

Drawn pixel by pixel with the pixel-art-studio skill (scripts/pixelstudio.py). Faces right, like every
unit sheet; the game mirrors it with flipX. Writes, next to this file:
  idle.png / walk.png / attack.png   horizontal strips of 80x80 cells (read by build_units_tinyswords.py)
  preview.png, *.gif                 working previews

Run:  python -I ArtSource/units/goblin_wolf_rider/build.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "pixel-art-studio", "scripts"))
from pixelstudio import Sprite  # noqa: E402

W = H = 80
OX, OY = 6, 14         # drawing coordinates below are on a 64x64 design grid, placed here in the cell
GROUND = 56            # bottom row of the paws (design grid)
INK = "#1c1622"

# wolf fur, dark -> light
F0, F1, F2, F3, F4 = "#3e2a22", "#5e3d2a", "#86583a", "#ab7a4c", "#cf9f68"
CREAM = "#e3c79a"
# goblin skin
S0, S1, S2, S3 = "#24443f", "#33645a", "#468a78", "#64ad92"
# wolf-pelt hood
P0, P1, P2, P3 = "#2f2729", "#4a3e3c", "#665752", "#857168"
# tunic
R0, R1, R2, R3 = "#4a2020", "#74302a", "#9a4434", "#b8604a"
# grey cloth / mail
G0, G1, G2, G3 = "#3a3d48", "#555a66", "#7a808c", "#a3a9b2"
# spear
WD0, WD1, WD2 = "#4f3624", "#7c5a3a", "#a8845a"
ST0, ST1, ST2, ST3 = "#4e5866", "#7d8a98", "#b6c2ce", "#e6eef2"
EYE, BROW, GOLD, TOOTH = "#e0413a", "#1c1622", "#e8b04a", "#efe6c8"
SHADOW = (20, 16, 30, 90)

LAYERS = ["shadow", "far", "wolf", "rider", "spear", "hand"]


class Grid:
    """Sprite proxy that moves the design grid by (OX, OY) inside the larger cell."""

    def __init__(self, s):
        self.s = s

    def px(self, x, y, c, only=None):
        self.s.px(x + OX, y + OY, c, only=only)

    def line(self, x0, y0, x1, y1, c, only=None):
        self.s.line(x0 + OX, y0 + OY, x1 + OX, y1 + OY, c, only=only)

    def rect(self, x0, y0, x1, y1, c, only=None):
        self.s.rect(x0 + OX, y0 + OY, x1 + OX, y1 + OY, c, only=only)

    def ellipse(self, x0, y0, x1, y1, c, only=None):
        self.s.ellipse(x0 + OX, y0 + OY, x1 + OX, y1 + OY, c, only=only)

    def polygon(self, pts, c, only=None):
        self.s.polygon([(x + OX, y + OY) for x, y in pts], c, only=only)

    def outline(self, c):
        self.s.outline(c)

    def use(self, **kw):
        self.s.use(**kw)


# ---------------------------------------------------------------- helpers

def thick_line(s, x0, y0, x1, y1, c, w=2):
    """Line w px thick (offset copies downwards/rightwards)."""
    for k in range(w):
        if abs(x1 - x0) >= abs(y1 - y0):
            s.line(x0, y0 + k, x1, y1 + k, c)
        else:
            s.line(x0 + k, y0, x1 + k, y1, c)


def rot(px, py, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = px - cx, py - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


# ---------------------------------------------------------------- wolf

def leg(s, hip, knee, paw, c_up, c_lo, c_paw):
    hx, hy = hip
    kx, ky = knee
    px_, py_ = paw
    thick_line(s, hx, hy, kx, ky, c_up, 3)
    thick_line(s, kx, ky, px_, py_ - 1, c_lo, 2)
    s.rect(px_ - 1, py_ - 1, px_ + 1, py_, c_paw)


def legs(s, pose, oy, far):
    """pose: per leg (front, back) a pair (knee offset, paw offset) relative to the hip."""
    up, lo, paw = (F0, F0, F0) if far else (F2, F1, F1)
    fx, bx = (38, 19) if far else (42, 23)
    hy = 47 + oy
    for hipx, (kn, pw) in ((fx, pose["ff" if far else "nf"]), (bx, pose["fb" if far else "nb"])):
        leg(s, (hipx, hy), (hipx + kn[0], hy + kn[1]), (hipx + pw[0], min(GROUND, hy + pw[1])), up, lo, paw)


def tail(s, oy, a):
    """Bushy tail from the rump, angle a (radians, 0 = straight back, + = up)."""
    bx, by = 17, 40 + oy
    pts = []
    for t, r in ((0, 3), (3, 4), (6, 4), (9, 3), (11, 1)):
        x = bx - t * math.cos(a) - 0.4 * t * t / 11
        y = by - t * math.sin(a) + 0.25 * t
        pts.append((x, y, r))
    for x, y, r in pts:
        s.ellipse(x - r, y - r + 1, x + r, y + r - 1, F1)
    for x, y, r in pts[1:]:
        s.ellipse(x - r + 1, y - r + 1, x + r - 1, y, F2)
    x, y, _ = pts[-1]
    s.px(x - 1, y, CREAM)
    s.px(x, y, CREAM)


def wolf_body(s, oy, head_dx, head_dy, jaw):
    # body mass: dark base, mid restack, light back
    s.ellipse(15, 37 + oy, 30, 50 + oy, F1)          # haunch
    s.ellipse(20, 38 + oy, 44, 49 + oy, F1)          # barrel
    s.ellipse(34, 35 + oy, 47, 50 + oy, F1)          # chest
    s.ellipse(16, 37 + oy, 29, 48 + oy, F2, only="opaque")
    s.ellipse(21, 37 + oy, 43, 47 + oy, F2, only="opaque")
    s.ellipse(34, 35 + oy, 46, 48 + oy, F2, only="opaque")
    s.ellipse(17, 37 + oy, 27, 43 + oy, F3, only="opaque")
    s.ellipse(35, 35 + oy, 44, 41 + oy, F3, only="opaque")
    s.line(19, 37 + oy, 24, 37 + oy, F4, only="opaque")
    # belly shadow
    s.line(24, 49 + oy, 37, 49 + oy, F0, only="opaque")
    s.line(26, 48 + oy, 35, 48 + oy, F1, only="opaque")

    hx, hy = head_dx, oy + head_dy
    # neck
    s.polygon([(40, 41 + oy), (43, 31 + hy), (50, 31 + hy), (48, 44 + oy)], F2)
    s.polygon([(43, 31 + hy), (47, 31 + hy), (44, 40 + oy), (41, 40 + oy)], F3)
    # throat ruff
    s.polygon([(46, 37 + hy), (50, 36 + hy), (49, 44 + oy), (45, 45 + oy)], CREAM)
    s.line(46, 41 + oy, 48, 43 + oy, F3)
    # skull
    s.ellipse(43 + hx, 26 + hy, 53 + hx, 36 + hy, F2)
    s.ellipse(44 + hx, 26 + hy, 51 + hx, 31 + hy, F3, only="opaque")
    # ears
    s.polygon([(44 + hx, 29 + hy), (45 + hx, 22 + hy), (48 + hx, 27 + hy)], F2)
    s.polygon([(48 + hx, 27 + hy), (50 + hx, 22 + hy), (52 + hx, 28 + hy)], F3)
    s.px(45 + hx, 25 + hy, F0)
    s.px(45 + hx, 26 + hy, F0)
    s.px(50 + hx, 25 + hy, F1)
    # snout + jaw
    s.polygon([(50 + hx, 30 + hy), (58 + hx, 31 + hy), (59 + hx, 33 + hy), (51 + hx, 34 + hy)], F3)
    s.line(51 + hx, 30 + hy, 57 + hx, 31 + hy, F4)
    if jaw:
        s.polygon([(50 + hx, 35 + hy), (57 + hx, 38 + hy), (56 + hx, 39 + hy), (49 + hx, 37 + hy)], F2)
        s.line(51 + hx, 34 + hy, 58 + hx, 34 + hy, R0)
        s.line(51 + hx, 35 + hy, 56 + hx, 37 + hy, R1)
        s.px(57 + hx, 34 + hy, TOOTH)
        s.px(55 + hx, 37 + hy, TOOTH)
    else:
        s.polygon([(50 + hx, 34 + hy), (57 + hx, 34 + hy), (56 + hx, 36 + hy), (50 + hx, 36 + hy)], F2)
        s.line(51 + hx, 34 + hy, 57 + hx, 34 + hy, F0)
        s.px(56 + hx, 35 + hy, TOOTH)
    s.rect(58 + hx, 31 + hy, 59 + hx, 32 + hy, INK)          # nose
    s.px(51 + hx, 29 + hy, INK)                              # eye
    s.px(52 + hx, 29 + hy, EYE)
    s.px(50 + hx, 28 + hy, F0)                               # brow


# ---------------------------------------------------------------- rider

def rider(s, dy, dx, hand):
    x, y = dx, dy
    # grey cloth draped over the wolf's back
    s.polygon([(21 + x, 37 + y), (38 + x, 37 + y), (40 + x, 46 + y), (35 + x, 48 + y), (30 + x, 45 + y),
               (26 + x, 48 + y), (21 + x, 45 + y)], G1)
    s.polygon([(22 + x, 37 + y), (37 + x, 37 + y), (38 + x, 41 + y), (22 + x, 41 + y)], G2)
    s.line(23 + x, 38 + y, 35 + x, 38 + y, G3)
    s.line(30 + x, 41 + y, 30 + x, 45 + y, G0)
    s.line(26 + x, 42 + y, 25 + x, 47 + y, G0)
    s.line(35 + x, 42 + y, 36 + x, 47 + y, G0)
    # red strap across the wolf
    s.line(32 + x, 37 + y, 36 + x, 47 + y, R1)
    s.line(33 + x, 37 + y, 37 + x, 47 + y, R2)
    s.px(35 + x, 42 + y, GOLD)
    # boot
    s.rect(32 + x, 44 + y, 35 + x, 49 + y, P1)
    s.rect(32 + x, 48 + y, 36 + x, 50 + y, P0)
    s.line(33 + x, 44 + y, 33 + x, 47 + y, P2)
    # torso / tunic
    s.rect(26 + x, 27 + y, 37 + x, 38 + y, R1)
    s.rect(27 + x, 27 + y, 35 + x, 35 + y, R2)
    s.rect(28 + x, 28 + y, 32 + x, 31 + y, R3)
    s.line(26 + x, 36 + y, 37 + x, 36 + y, R0)                  # belt
    s.rect(33 + x, 35 + y, 34 + x, 37 + y, GOLD)
    # pelt mantle on the shoulders
    s.polygon([(24 + x, 26 + y), (38 + x, 26 + y), (37 + x, 30 + y), (31 + x, 32 + y), (25 + x, 30 + y)], P1)
    s.line(26 + x, 27 + y, 35 + x, 27 + y, P2)
    # head (big, goblin)
    s.rect(28 + x, 15 + y, 40 + x, 26 + y, S2)
    s.rect(29 + x, 26 + y, 39 + x, 27 + y, S1)
    s.rect(29 + x, 16 + y, 33 + x, 20 + y, S3)                  # forehead light
    s.rect(28 + x, 23 + y, 40 + x, 26 + y, S1)                  # jaw shade
    s.rect(30 + x, 22 + y, 39 + x, 24 + y, S2)
    # nose + ear
    s.rect(40 + x, 20 + y, 41 + x, 22 + y, S2)
    s.px(41 + x, 22 + y, S1)
    s.polygon([(27 + x, 20 + y), (23 + x, 18 + y), (27 + x, 23 + y)], S2)
    s.px(24 + x, 18 + y, S3)
    # eyes: dark brow, red eyes
    s.line(33 + x, 18 + y, 35 + x, 19 + y, BROW)
    s.line(37 + x, 19 + y, 39 + x, 18 + y, BROW)
    s.rect(34 + x, 20 + y, 35 + x, 20 + y, EYE)
    s.rect(37 + x, 20 + y, 38 + x, 20 + y, EYE)
    s.px(34 + x, 21 + y, S0)
    s.px(38 + x, 21 + y, S0)
    # mouth + tusk
    s.line(34 + x, 24 + y, 39 + x, 24 + y, S0)
    s.px(35 + x, 23 + y, TOOTH)
    s.px(39 + x, 23 + y, TOOTH)
    # hood: wolf pelt over the top and back of the head, with ears
    s.polygon([(26 + x, 10 + y), (41 + x, 10 + y), (42 + x, 16 + y), (33 + x, 15 + y), (29 + x, 17 + y),
               (28 + x, 27 + y), (24 + x, 27 + y), (24 + x, 14 + y)], P1)
    s.polygon([(27 + x, 11 + y), (40 + x, 11 + y), (40 + x, 13 + y), (27 + x, 14 + y)], P2)
    s.line(28 + x, 11 + y, 35 + x, 11 + y, P3)
    s.line(25 + x, 16 + y, 25 + x, 25 + y, P2)
    s.polygon([(27 + x, 10 + y), (28 + x, 5 + y), (31 + x, 10 + y)], P1)    # hood ears
    s.polygon([(36 + x, 10 + y), (39 + x, 5 + y), (41 + x, 11 + y)], P2)
    s.px(28 + x, 8 + y, P0)
    s.px(38 + x, 8 + y, P1)
    s.line(33 + x, 15 + y, 42 + x, 16 + y, P0)                  # hood rim over the brow
    # arm to the spear hand
    hx, hy = hand
    ex, ey = (35 + x + hx) // 2 - 1, max(29 + y, hy) + 2           # elbow, a little below the line
    thick_line(s, 34 + x, 28 + y, ex, ey, R1, 3)
    thick_line(s, ex, ey, hx, hy, S1, 2)
    s.line(ex, ey, hx - 1, hy, S2)


def fist(s, hand):
    hx, hy = hand
    s.rect(hx - 1, hy - 1, hx + 1, hy + 1, S2)
    s.px(hx - 1, hy - 1, S3)
    s.px(hx + 1, hy + 1, S1)


# ---------------------------------------------------------------- spear

def spear(s, hand, a, back=12, front=17):
    """Spear through the hand, a = direction of the tip (radians, 0 = right, -pi/2 = up)."""
    hx, hy = hand
    dx, dy = math.cos(a), math.sin(a)
    x0, y0 = hx - dx * back, hy - dy * back
    x1, y1 = hx + dx * front, hy + dy * front
    s.line(round(x0), round(y0), round(x1), round(y1), WD1)
    # second px of thickness on the shaded side
    nx, ny = -dy, dx
    ox, oy = (1, 0) if abs(nx) >= abs(ny) else (0, 1)
    s.line(round(x0) + ox, round(y0) + oy, round(x1) + ox, round(y1) + oy, WD0)
    s.line(round(hx - dx * 2), round(hy - dy * 2), round(hx - dx * 6), round(hy - dy * 6), WD2)
    # leaf-shaped head
    tip = (x1 + dx * 10, y1 + dy * 10)
    mid = (x1 + dx * 4, y1 + dy * 4)
    left = (mid[0] + nx * 3, mid[1] + ny * 3)
    right = (mid[0] - nx * 3, mid[1] - ny * 3)
    s.polygon([(x1, y1), left, tip, right], ST1)
    s.line(round(x1 + dx), round(y1 + dy), round(tip[0] - dx), round(tip[1] - dy), ST3)
    s.polygon([(x1, y1), right, tip], ST2)
    s.line(round(x1 - nx * 2), round(y1 - ny * 2), round(x1 + nx * 2), round(y1 + ny * 2), ST0)   # collar
    # red rag tied under the head
    s.px(round(x1 - dx * 2 + nx), round(y1 - dy * 2 + ny), R2)
    s.px(round(x1 - dx * 3 + nx * 2), round(y1 - dy * 3 + ny * 2), R1)


# ---------------------------------------------------------------- poses

STAND = {"nf": ((0, 5), (0, 9)), "nb": ((-2, 5), (0, 9)), "ff": ((0, 5), (1, 9)), "fb": ((-2, 5), (-1, 9))}

# gallop cycle: (knee, paw) per leg, hips at y 47 + bob
GALLOP = [
    {"nf": ((4, 3), (7, 8)), "nb": ((-4, 4), (-8, 7)), "ff": ((3, 4), (5, 9)), "fb": ((-3, 4), (-6, 8))},
    {"nf": ((2, 5), (3, 9)), "nb": ((-2, 5), (-4, 9)), "ff": ((3, 5), (6, 8)), "fb": ((-3, 5), (-6, 8))},
    {"nf": ((-1, 5), (-2, 9)), "nb": ((1, 5), (1, 9)), "ff": ((1, 5), (1, 9)), "fb": ((-1, 5), (-2, 9))},
    {"nf": ((-3, 4), (-6, 7)), "nb": ((3, 4), (5, 8)), "ff": ((-2, 4), (-5, 8)), "fb": ((2, 4), (4, 9))},
    {"nf": ((0, 3), (3, 6)), "nb": ((2, 5), (3, 9)), "ff": ((-1, 4), (-2, 8)), "fb": ((2, 5), (3, 9))},
    {"nf": ((3, 3), (6, 6)), "nb": ((-1, 5), (-2, 9)), "ff": ((2, 3), (4, 7)), "fb": ((0, 5), (-1, 9))},
]

LUNGE = {"nf": ((5, 3), (9, 8)), "nb": ((-4, 5), (-8, 9)), "ff": ((4, 4), (7, 9)), "fb": ((-3, 5), (-7, 9))}
CROUCH = {"nf": ((2, 4), (1, 8)), "nb": ((-4, 3), (-2, 7)), "ff": ((2, 4), (2, 8)), "fb": ((-4, 3), (-3, 7))}

UP = -math.pi / 2
# hand (x, y) at rest, spear tip up and a little forward
REST_HAND = (41, 30)

FRAMES = []
# idle: slow breath, tail sway, head bob one frame late
for i, (oy, hdy, rdy, ta) in enumerate([(0, 0, 0, 0.35), (0, 0, 0, 0.45), (1, 0, 1, 0.5), (1, 1, 1, 0.4)]):
    FRAMES.append(dict(anim="idle", oy=oy, hdx=0, hdy=hdy, jaw=False, pose=STAND, tail=ta, rdx=0, rdy=rdy,
                       hand=(REST_HAND[0], REST_HAND[1] + rdy), sa=UP + 0.06, shadow=0))
# walk: gallop with body bob and the rider bouncing a frame behind
BOB = [0, -1, -1, 0, 1, 1]
for i, pose in enumerate(GALLOP):
    oy = BOB[i]
    rdy = BOB[i - 1]
    FRAMES.append(dict(anim="walk", oy=oy, hdx=1, hdy=BOB[i - 1] - oy, jaw=False, pose=pose,
                       tail=0.15 + 0.15 * (i % 3), rdx=0, rdy=rdy,
                       hand=(REST_HAND[0] + 1, REST_HAND[1] + rdy), sa=UP + 0.35, shadow=0))
# attack: wind up (crouch, spear drawn back), lunge + thrust over the wolf's head + bite, hold, recover
FRAMES += [
    dict(anim="attack", oy=1, hdx=-1, hdy=1, jaw=False, pose=CROUCH, tail=0.6, rdx=-1, rdy=1,
         hand=(38, 29), sa=-0.55, shadow=0, back=8),
    dict(anim="attack", oy=1, hdx=-1, hdy=0, jaw=False, pose=CROUCH, tail=0.7, rdx=-3, rdy=1,
         hand=(35, 31), sa=-0.3, shadow=0, back=6),
    dict(anim="attack", oy=-1, hdx=3, hdy=2, jaw=True, pose=LUNGE, tail=0.0, rdx=2, rdy=0,
         hand=(47, 25), sa=0.04, shadow=2, back=4),
    dict(anim="attack", oy=-1, hdx=3, hdy=2, jaw=True, pose=LUNGE, tail=-0.1, rdx=2, rdy=0,
         hand=(47, 25), sa=0.04, shadow=2, back=4),
    dict(anim="attack", oy=0, hdx=1, hdy=0, jaw=False, pose=GALLOP[1], tail=0.25, rdx=1, rdy=0,
         hand=(42, 27), sa=-0.9, shadow=1),
    dict(anim="attack", oy=0, hdx=0, hdy=0, jaw=False, pose=STAND, tail=0.35, rdx=0, rdy=0,
         hand=REST_HAND, sa=UP + 0.06, shadow=0),
]


def draw(sp, f):
    s = Grid(sp)
    hand = (f["hand"][0], f["hand"][1] + f["oy"])
    s.use(layer="shadow")
    sx = f["shadow"]
    s.ellipse(15 + sx, GROUND - 2, 49 + sx, GROUND + 3, SHADOW)
    s.use(layer="far")
    legs(s, f["pose"], f["oy"], far=True)
    s.outline(INK)
    s.use(layer="wolf")
    tail(s, f["oy"], f["tail"])
    legs(s, f["pose"], f["oy"], far=False)
    wolf_body(s, f["oy"], f["hdx"], f["hdy"], f["jaw"])
    s.outline(INK)
    s.use(layer="rider")
    rider(s, f["rdy"] + f["oy"], f["rdx"], hand)
    s.outline(INK)
    s.use(layer="spear")
    spear(s, hand, f["sa"], back=f.get("back", 12))
    s.outline(INK)
    s.use(layer="hand")
    fist(s, hand)
    s.outline(INK)


def main():
    s = Sprite(W, H, snap=False)
    for name in LAYERS:
        s.layer(name)
    s.layer_order = LAYERS[:]
    for i, f in enumerate(FRAMES):
        if i:
            s.add_frame(copy=False)
        s.frame(i + 1)
        draw(s, f)
        s.set_duration({"idle": 125, "walk": 100, "attack": 90}[f["anim"]], [i + 1])

    s.preview(os.path.join(HERE, "preview.png"), scale=5, cols=6)
    s.stats()
    strips = {}
    for i, f in enumerate(FRAMES):
        strips.setdefault(f["anim"], []).append(i + 1)
    from PIL import Image
    for name, idx in strips.items():
        out = Image.new("RGBA", (W * len(idx), H), (0, 0, 0, 0))
        for k, fi in enumerate(idx):
            out.paste(s.composite(fi), (k * W, 0))
        out.save(os.path.join(HERE, name + ".png"))
        frames = [s._scaled(s.composite(fi), 4) for fi in idx]
        bg = Image.new("RGBA", frames[0].size, (58, 64, 82, 255))
        gif = [Image.alpha_composite(bg, fr).convert("RGB") for fr in frames]
        gif[0].save(os.path.join(HERE, name + ".gif"), save_all=True, append_images=gif[1:],
                    duration=s.frames[idx[0] - 1].duration, loop=0)
    print("ok", {k: len(v) for k, v in strips.items()})


if __name__ == "__main__":
    main()
