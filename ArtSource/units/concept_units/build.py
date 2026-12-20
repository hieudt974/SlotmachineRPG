"""Enemy sheets from the user's concepts (Concept/*.png), animated with the pixel-art-studio workflow.

src/<name>.png holds each concept at its true pixel size (block-sampled from the upscaled concept; names ending in
@2x are already at double size). Every character is doubled with Scale2x, then rigged from a few numbers:
  weapon   pixels in a box, turned around the grip for the attack (and bobbing a frame late when idle / walking)
  legs     rows from `legs` down, split at `split`: the two halves lift in turn while walking
  body     everything else: breathes in idle, bobs while walking, leans into the attack
Elite / boss variants are recolours of the same frames (armour hue moved to purple / gold).

Writes out/<unit>/{idle,walk,attack}.png (strips of square cells) and out/scales.json (draw scale per unit, so the
body of every enemy stands about as tall as a Tiny Swords soldier). build_units_tinyswords.py picks them up.

Run:  python -I ArtSource/units/concept_units/build.py
"""
import colorsys
import json
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "pixel-art-studio", "scripts"))
from pixelstudio import Sprite  # noqa: E402

SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "out")
BODY_PX = 72          # body height (head top to feet, weapon excluded) in Tiny Swords pixels (Warrior ~ 70-75)
SHADOW = (20, 16, 30, 90)

# Rig numbers are in source pixels (the @2x source is already doubled). weapon = (x0, y0, x1, y1) inclusive,
# grip = turning point, attack = swing | chop | shoot | float. swing: (back, strike) angles in degrees,
# + = clockwise on screen (the tip goes down / forward when the weapon points up).
CHARS = {
    "goblin_axe": dict(weapon=(12, 3, 21, 11), grip=(12, 11), legs=12, split=7, attack="swing", angles=(-55, 70)),
    "kobold": dict(weapon=(15, 9, 26, 14), grip=(15, 13), legs=15, split=8, attack="swing", angles=(-60, 35)),
    "skel_shield": dict(weapon=(15, 8, 27, 14), grip=(15, 12), legs=14, split=9, attack="swing", angles=(-60, 35)),
    "goblin_shield": dict(weapon=(17, 4, 24, 14), grip=(17, 13), legs=15, split=9, attack="swing", angles=(-50, 75)),
    "horned_brute": dict(weapon=(17, 5, 27, 13), grip=(17, 13), legs=19, split=10, attack="swing", angles=(-55, 75)),
    "skel_sword": dict(weapon=(13, 11, 30, 18), grip=(13, 14), legs=15, split=5, attack="swing", angles=(-75, 30)),
    "skel_archer": dict(weapon=(17, 8, 27, 23), grip=(21, 16), legs=20, split=11, attack="shoot",
                        arrow=(24, 14, 27, 17)),
    "skel_halberd@2x": dict(weapon=(27, 0, 39, 51), grip=(29, 40), legs=43, split=13, attack="swing", angles=(-25, 75)),
    "reaper": dict(weapon=[(0, 0, 13, 36), (14, 0, 19, 10)], grip=(11, 22), legs=None, split=None, attack="swing",
                   angles=(-35, 95)),
    "boar_rider": dict(weapon=(19, 5, 32, 17), grip=(19, 13), legs=24, split=16, attack="swing", angles=(-60, 70)),
}

# unit id -> (character, recolour or None)
UNITS = {
    "mon_melee_basic": ("goblin_axe", None),
    "mon_melee_shield": ("skel_shield", None),
    "mon_melee_spear": ("skel_halberd@2x", None),
    "mon_ranger_bow": ("skel_archer", None),
    "mon_thief_dagger": ("kobold", None),
    "mon_elite_giant": ("horned_brute", None),
    "mon_elite_spear": ("skel_halberd@2x", "elite"),
    "mon_elite_crossbow": ("skel_archer", "elite"),
    "mon_elite_knockback": ("skel_sword", None),
    "mon_elite_shield1": ("goblin_shield", None),
    "mon_elite_thief": ("kobold", "elite"),
    "mon_boss_spear": ("skel_halberd@2x", "boss"),
    "mon_boss_knockback": ("boar_rider", None),
    "mon_boss_thief": ("reaper", None),
    "mon_boss_giant": ("horned_brute", "boss_red"),
}

RECOLOUR = {"elite": (285, 0.42), "boss": (44, 0.62)}   # armour: target hue (deg), minimum saturation
# boss_red: green skin turned red (the horned brute wears bone, not steel)


# ---------------------------------------------------------------- pixels

def scale2x(im):
    """EPX / Scale2x: doubles pixel art and rounds its stair steps."""
    w, h = im.size
    p = im.load()
    o = Image.new("RGBA", (w * 2, h * 2))
    q = o.load()

    def g(x, y):
        x = min(max(x, 0), w - 1)
        y = min(max(y, 0), h - 1)
        return p[x, y]
    for y in range(h):
        for x in range(w):
            e = p[x, y]
            a, b, c, d = g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            e0 = c if (c == a and c != d and a != b) else e
            e1 = a if (a == b and a != c and b != d) else e
            e2 = c if (d == c and d != b and c != a) else e
            e3 = b if (b == d and b != a and d != c) else e
            q[2 * x, 2 * y], q[2 * x + 1, 2 * y], q[2 * x, 2 * y + 1], q[2 * x + 1, 2 * y + 1] = e0, e1, e2, e3
    return o


def in_boxes(x, y, boxes):
    return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)


def split_parts(im, rig, k):
    """weapon / legs-left / legs-right / body layers (all canvas sized). k = source -> doubled factor."""
    w, h = im.size
    boxes = rig["weapon"] if isinstance(rig["weapon"], list) else [rig["weapon"]]
    parts = {n: Image.new("RGBA", (w, h)) for n in ("weapon", "legL", "legR", "body", "arrow")}
    p = im.load()
    for y in range(h):
        for x in range(w):
            c = p[x, y]
            if c[3] == 0:
                continue
            sx, sy = x // k, y // k
            if rig.get("arrow") and in_boxes(sx, sy, [rig["arrow"]]):
                n = "arrow"
            elif in_boxes(sx, sy, boxes):
                n = "weapon"
            elif rig["legs"] is not None and sy >= rig["legs"]:
                n = "legL" if sx < rig["split"] else "legR"
            else:
                n = "body"
            parts[n].putpixel((x, y), c)
    return parts


def rotate(im, pivot, deg):
    """Nearest-neighbour turn around pivot (canvas coords); keeps the pixel grid (no resampling blur)."""
    if deg == 0:
        return im
    w, h = im.size
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    src = im.load()
    o = Image.new("RGBA", (w, h))
    q = o.load()
    px, py = pivot
    for y in range(h):
        for x in range(w):
            dx, dy = x + 0.5 - px, y + 0.5 - py
            ux, uy = ca * dx + sa * dy + px, -sa * dx + ca * dy + py      # inverse rotation
            ix, iy = int(math.floor(ux)), int(math.floor(uy))
            if 0 <= ix < w and 0 <= iy < h:
                q[x, y] = src[ix, iy]
    return o


def shifted(im, dx, dy):
    o = Image.new("RGBA", im.size)
    o.paste(im, (dx, dy), im)
    return o


def stretch_top(im, top, n):
    """Repeat row `top` of a leg layer n rows upward (n <= 0: unchanged)."""
    if n <= 0:
        return im
    o = im.copy()
    row = im.crop((0, top, im.width, top + 1))
    for d in range(1, n + 1):
        o.alpha_composite(row, (0, top - d))
    return o


def recolour(im, mode):
    if not mode:
        return im
    if mode == "boss_red":
        o = im.copy()
        p = o.load()
        for y in range(o.height):
            for x in range(o.width):
                r, g, b, a = p[x, y]
                if a == 0:
                    continue
                h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if 0.15 <= h <= 0.45 and s >= 0.25:
                    r2, g2, b2 = colorsys.hsv_to_rgb(0.99, min(1, s * 1.1), v * 0.95)
                    p[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
        return o
    hue, smin = RECOLOUR[mode]
    o = im.copy()
    p = o.load()
    for y in range(o.height):
        for x in range(o.width):
            r, g, b, a = p[x, y]
            if a == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            # steel / blue-grey armour and fur: blue-ish hue with little saturation, not too dark
            if 0.45 <= h <= 0.72 and s <= 0.55 and v >= 0.2:
                s2 = max(s, smin) * (0.85 if v > 0.8 else 1.0)
                r2, g2, b2 = colorsys.hsv_to_rgb(hue / 360, s2, v * (1.0 if mode == "elite" else 1.05))
                p[x, y] = (min(255, int(r2 * 255)), min(255, int(g2 * 255)), min(255, int(b2 * 255)), a)
    return o


# ---------------------------------------------------------------- poses

def pose_frames(rig):
    """List of (anim, pose) where pose = body (dx, dy), weapon (dx, dy, deg), legL dy, legR dy, arrow shown."""
    F = []
    for i in range(4):          # idle: breathe, the weapon follows a frame late
        bdy, wdy = [0, 0, 1, 1][i], [1, 0, 0, 1][i]
        F.append(("idle", dict(body=(0, bdy), weapon=(0, wdy, 0), legL=0, legR=0, arrow=True, smear=False)))
    float_ = rig["legs"] is None
    for i in range(6):          # walk: legs lift in turn, body up on the passing frames
        ph = i % 3
        lift = [2, 0, 0][ph]
        up = -2 if ph == 1 else 0
        if float_:
            up = [0, -2, -3, -2, 0, 1][i]
        lL, lR = (-lift, 0) if i < 3 else (0, -lift)
        F.append(("walk", dict(body=(0, up), weapon=(0, up, [0, 3, 5, 3, 0, -2][i] * 0.6), legL=lL, legR=lR,
                               arrow=True, smear=False)))
    if rig["attack"] == "shoot":
        seq = [((-1, 0), (-3, 0, -6), True), ((-2, 0), (-5, 0, -8), True), ((2, 0), (3, 0, 4), False),
               ((1, 0), (1, 0, 2), False), ((0, 0), (0, 0, 0), False), ((0, 0), (0, 0, 0), True)]
        for b, wp, ar in seq:
            F.append(("attack", dict(body=b, weapon=wp, legL=0, legR=0, arrow=ar, smear=False)))
    else:
        back, strike = rig["angles"]
        seq = [((-1, 0), back * 0.6, False), ((-2, 1), back, False), ((3, 1), strike, True),
               ((3, 1), strike, False), ((1, 0), strike * 0.4, False), ((0, 0), 0, False)]
        for b, deg, sm in seq:
            F.append(("attack", dict(body=b, weapon=(b[0], b[1], deg), legL=0, legR=0, arrow=True, smear=sm,
                                     back=back)))
    return F


def build_char(name):
    rig = CHARS[name]
    src = Image.open(os.path.join(SRC, name + ".png")).convert("RGBA")
    k = 1 if name.endswith("@2x") else 2
    art = src if k == 1 else scale2x(src)
    parts = split_parts(art, rig, k)
    bb = art.getbbox()
    ox, oy = bb[0], bb[1]
    art = art.crop(bb)
    parts_full = {n: im.crop(bb) for n, im in parts.items()}

    w, h = art.size
    pad = int(max(w, h) * 0.9) + 8
    cell = max(w, h) + 2 * pad
    cell += cell % 2
    feet = cell - pad // 2                     # row of the feet in the cell
    px0 = cell // 2 - w // 2                   # art placed with its middle on the cell centre
    py0 = feet - h
    gx, gy = (rig["grip"][0] * k - ox + px0, rig["grip"][1] * k - oy + py0)

    def place(im):
        o = Image.new("RGBA", (cell, cell))
        o.paste(im, (px0, py0), im)
        return o
    P = {n: place(im) for n, im in parts_full.items()}

    # body height without the weapon, for the draw scale
    nb = Image.alpha_composite(Image.alpha_composite(P["body"], P["legL"]), P["legR"]).getbbox()
    body_h = (feet - nb[1]) if nb else h

    leg_top = rig["legs"] * k - oy + py0 if rig["legs"] is not None else None   # first leg row in the cell

    frames = []
    for anim, ps in pose_frames(rig):
        s = Sprite(cell, cell, snap=False)
        s.layer("shadow")
        hw = max(6, (nb[2] - nb[0]) // 2 + 2) if nb else w // 2
        s.ellipse(cell // 2 - hw, feet - 2, cell // 2 + hw, feet + 2, SHADOW)
        img = s.composite(1)
        bx, by = ps["body"]
        for n in ("legL", "legR"):
            # body raised above this leg (walk bob): stretch the leg's top row up so the waist has no gap
            legs = stretch_top(P[n], leg_top, ps[n] - by) if leg_top is not None else P[n]
            img = Image.alpha_composite(img, shifted(legs, 0, ps[n]))
        wdx, wdy, deg = ps["weapon"]
        wpn = P["weapon"]
        if ps["arrow"]:
            wpn = Image.alpha_composite(wpn, P["arrow"])
        if deg == 0 and (int(wdx), int(wdy)) != (bx, by):
            # the weapon box also holds some body pixels: when the weapon lags the body (idle), keep a copy at the
            # body's offset underneath so the body does not open a 1 px slit along the box edge
            img = Image.alpha_composite(img, shifted(wpn, bx, by))
        img = Image.alpha_composite(img, shifted(P["body"], bx, by))
        wpn = shifted(rotate(wpn, (gx, gy), deg), int(wdx), int(wdy))
        if ps["smear"]:
            img = Image.alpha_composite(img, smear(P["weapon"], (gx, gy), ps["back"], deg, int(wdx), int(wdy)))
        img = Image.alpha_composite(img, wpn)
        frames.append((anim, img))
    return dict(frames=frames, cell=cell, body_h=body_h)


def smear(wpn, pivot, a0, a1, dx, dy):
    """Pale arc swept by the weapon's far end between two angles."""
    bb = wpn.getbbox()
    if not bb:
        return Image.new("RGBA", wpn.size)
    px, py = pivot
    # far end of the weapon from the grip
    pts = [(bb[0], bb[1]), (bb[2], bb[1]), (bb[0], bb[3]), (bb[2], bb[3])]
    fx, fy = max(pts, key=lambda p: (p[0] - px) ** 2 + (p[1] - py) ** 2)
    r = math.hypot(fx - px, fy - py) - 2
    base = math.atan2(fy - py, fx - px)
    o = Image.new("RGBA", wpn.size)
    q = o.load()
    for t in range(41):
        a = base + math.radians(a0 + (a1 - a0) * t / 40)
        for rr, col in ((r, (255, 255, 255, 200)), (r - 1, (220, 232, 240, 150)), (r - 2, (200, 215, 230, 90))):
            x, y = int(px + dx + rr * math.cos(a)), int(py + dy + rr * math.sin(a))
            if 0 <= x < o.width and 0 <= y < o.height and t > 8:
                q[x, y] = col
    return o


def main():
    os.makedirs(OUT, exist_ok=True)
    built = {}
    scales = {}
    for uid, (name, rc) in UNITS.items():
        if name not in built:
            built[name] = build_char(name)
            print("%-16s cell %d  body %d px" % (name, built[name]["cell"], built[name]["body_h"]))
        b = built[name]
        d = os.path.join(OUT, uid)
        os.makedirs(d, exist_ok=True)
        strips = {}
        for anim, im in b["frames"]:
            strips.setdefault(anim, []).append(recolour(im, rc))
        for anim, fr in strips.items():
            c = b["cell"]
            o = Image.new("RGBA", (c * len(fr), c))
            for i, f in enumerate(fr):
                o.paste(f, (i * c, 0))
            o.save(os.path.join(d, anim + ".png"))
            bg = Image.new("RGBA", (c, c), (58, 64, 82, 255))
            gif = [Image.alpha_composite(bg, f).resize((c * 3, c * 3), Image.NEAREST).convert("RGB") for f in fr]
            gif[0].save(os.path.join(d, anim + ".gif"), save_all=True, append_images=gif[1:],
                        duration={"idle": 160, "walk": 100, "attack": 90}[anim], loop=0)
        scales[uid] = {"cell": b["cell"], "scale": round(BODY_PX / b["body_h"], 3), "feet": 3}
    with open(os.path.join(OUT, "scales.json"), "w", encoding="utf-8") as fh:
        json.dump(scales, fh, indent=1)
    print("ok", len(scales), "units")


if __name__ == "__main__":
    main()
