"""Slot Battler projectile / prop sprites (Pillow, ENDESGA-32, dark outline #181425, pointing RIGHT).

    python gen_props.py     writes Assets/Resources/Art/Props/*.png and ArtSource/previews/props.png
"""
import math, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art", "Props")
PREVIEW = os.path.join(ROOT, "ArtSource", "previews", "props.png")

# ENDESGA-32
E = dict(
    brown="#be4a2f", orange_d="#d77643", sand="#ead4aa", skin="#e4a672", wood="#b86f50", wood_d="#733e39", bark="#3e2731",
    red_d="#a22633", red="#e43b44", orange="#f77622", amber="#feae34", yellow="#fee761", green="#63c74d", green_m="#3e8948",
    green_d="#265c42", teal_d="#193c3e", blue_d="#124e89", blue="#0099db", cyan="#2ce8f5", white="#ffffff", grey_l="#c0cbdc",
    grey="#8b9bb4", slate="#5a6988", navy="#3a4466", navy_d="#262b44", ink="#181425", pink_hot="#ff0044", purple="#68386c",
    magenta="#b55088", pink="#f6757a", peach="#e8b796", tan="#c28569",
)


def rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def sprite(rows, pal):
    w, h = len(rows[0]), len(rows)
    assert all(len(r) == w for r in rows), [len(r) for r in rows]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                im.putpixel((x, y), rgba(pal[ch]) if isinstance(pal[ch], str) else pal[ch])
    return im


K = E["ink"]
PROPS = {}

PROPS["arrow"] = sprite([
    "KK.......K..",
    "KfKKKKKKKsK.",
    "KFwwwwwwwsWK",
    "KfKKKKKKKsK.",
    "KK.......K..",
], dict(K=K, f=E["red"], F=E["red_d"], w=E["wood"], s=E["grey_l"], W=E["white"]))

PROPS["bolt"] = sprite([
    "KKK.......KK..",
    "KfdKKKKKKKssK.",
    "KFwwwwwwwwsWWK",
    "KfdKKKKKKKsgK.",
    "KKK.......KK..",
], dict(K=K, f=E["blue"], F=E["blue_d"], d=E["wood_d"], w=E["wood"], s=E["grey_l"], g=E["grey"], W=E["white"]))

PROPS["bomb"] = sprite([
    ".......y..",
    "......yWy.",
    "....Kd.y..",
    "..KKdKK...",
    ".KbbbbbK..",
    "KbhhbbbbK.",
    "KbhbbbbbK.",
    "KbbbbbbnK.",
    ".KbbbnnK..",
    "..KKKKK...",
], dict(K=K, y=E["amber"], W=E["yellow"], d=E["wood"], b=E["navy_d"], h=E["slate"], n=E["navy"]))


def orb(h, b, a, c):
    return sprite([
        "..KKKK..",
        ".KabbaK.",
        "KahbbbaK",
        "KbhbbbcK",
        "KbbbbccK",
        "KabbccaK",
        ".KaccaK.",
        "..KKKK..",
    ], dict(K=K, h=h, b=b, a=a, c=c))


PROPS["orb_arcane"] = orb(E["white"], E["cyan"], E["blue"], E["magenta"])
PROPS["orb_arcane"].putpixel((5, 5), rgba(E["purple"]))
PROPS["orb_fire"] = orb(E["yellow"], E["amber"], E["orange"], E["red"])
PROPS["orb_holy"] = orb(E["white"], E["yellow"], E["amber"], E["orange"])
PROPS["orb_poison"] = orb(E["white"], E["green"], E["green_m"], E["green_d"])
# a pointed shard: the tip is the rightmost column
PROPS["orb_ice"] = sprite([
    "..KK....",
    ".KhbKK..",
    "KhhbbbK.",
    "KhbbbbbK",
    "KabbbbcK",
    "KaabccK.",
    ".KacKK..",
    "..KK....",
], dict(K=K, h=E["white"], b=E["cyan"], a=E["blue"], c=E["blue_d"]))

PROPS["potion"] = sprite([
    "..KKKK..",
    "..KccK..",
    "..KggK..",
    ".KKggKK.",
    ".KgrrrK.",
    "KgWrrrrK",
    "KrrrrrrK",
    "KrrrrRRK",
    ".KrrRRK.",
    "..KKKK..",
], dict(K=K, c=E["wood"], g=E["grey_l"], W=E["white"], r=E["red"], R=E["red_d"]))

_bolt_v = [
    ".....KKK..",
    "....KWyK..",
    "...KWyK...",
    "..KWyKKKK.",
    ".KWyyyyaK.",
    ".KKKKyaK..",
    "....KyaK..",
    "...KyaK...",
    "..KyaK....",
    "..KKK.....",
]
# transposed, so the bolt runs left to right with its tip on the right
PROPS["lightning_small"] = sprite(["".join(_bolt_v[x][y] for x in range(10)) for y in range(10)],
                                  dict(K=K, y=E["yellow"], W=E["white"], a=E["amber"]))

PROPS["spark"] = sprite([
    "..yy..",
    ".yWWy.",
    "yWWWWy",
    "yWWWWy",
    ".yWWy.",
    "..yy..",
], dict(y=E["yellow"], W=E["white"]))
PROPS["spark"].putpixel((0, 2), rgba(E["amber"])); PROPS["spark"].putpixel((0, 3), rgba(E["amber"]))
PROPS["spark"].putpixel((5, 2), rgba(E["amber"])); PROPS["spark"].putpixel((5, 3), rgba(E["amber"]))
PROPS["spark"].putpixel((2, 0), rgba(E["amber"])); PROPS["spark"].putpixel((3, 0), rgba(E["amber"]))
PROPS["spark"].putpixel((2, 5), rgba(E["amber"])); PROPS["spark"].putpixel((3, 5), rgba(E["amber"]))


def shield_bubble(n=36):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    c = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - c, y - c)
            ang = math.atan2(y - c, x - c)
            if d > n / 2 - 0.2:
                continue
            if d > n / 2 - 1.3:
                im.putpixel((x, y), rgba(E["blue_d"], 230))
            elif d > n / 2 - 2.4:
                lit = -2.7 < ang < -1.2  # upper left arc catches the light
                im.putpixel((x, y), rgba(E["white"] if lit else E["cyan"], 235))
            elif d > n / 2 - 3.4:
                im.putpixel((x, y), rgba(E["blue"], 150))
            else:
                im.putpixel((x, y), rgba(E["cyan"], 38 + int(26 * (d / (n / 2)) ** 2)))
    # a glint
    for (x, y) in [(9, 8), (10, 7), (11, 7), (8, 9), (8, 10)]:
        im.putpixel((x, y), rgba(E["white"], 210))
    im.putpixel((25, 27), rgba(E["white"], 150)); im.putpixel((26, 26), rgba(E["white"], 150))
    return im


PROPS["shield_bubble"] = shield_bubble()


def shadow(w=16, h=6):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            d = math.hypot((x + 0.5 - w / 2) / (w / 2), (y + 0.5 - h / 2) / (h / 2))
            if d <= 1.0:
                im.putpixel((x, y), rgba(K, 102 if d < 0.72 else 56))
    return im


PROPS["shadow"] = shadow()


def telegraph_circle(n=64):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    c = n / 2
    for y in range(n):
        for x in range(n):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            if d > c - 0.3:
                continue
            if d > c - 1.4:
                im.putpixel((x, y), rgba(E["red_d"], 255))
            elif d > c - 3.4:
                im.putpixel((x, y), rgba(E["red"], 255))
            else:
                im.putpixel((x, y), rgba(E["red"], 77))
    return im


def telegraph_cone(n=64, half=30.0):
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ay, R = n / 2, n - 0.3
    lim = math.radians(half)
    for y in range(n):
        for x in range(n):
            dx, dy = x + 0.5, y + 0.5 - ay
            d, ang = math.hypot(dx, dy), abs(math.atan2(dy, dx))
            if d > R or ang > lim:
                continue
            edge = d * math.sin(lim - ang)  # distance to the nearer straight edge
            if d > R - 1.2 or edge < 0.9:
                im.putpixel((x, y), rgba(E["red_d"], 255))
            elif d > R - 3.2 or edge < 2.6:
                im.putpixel((x, y), rgba(E["red"], 255))
            else:
                im.putpixel((x, y), rgba(E["red"], 77))
    return im


PROPS["telegraph_circle"] = telegraph_circle()
PROPS["telegraph_cone"] = telegraph_cone()
PROPS["white"] = Image.new("RGBA", (4, 4), (255, 255, 255, 255))

EXPECT = dict(arrow=(12, 5), bolt=(14, 5), bomb=(10, 10), orb_arcane=(8, 8), orb_fire=(8, 8), orb_ice=(8, 8), orb_holy=(8, 8),
              orb_poison=(8, 8), potion=(8, 10), lightning_small=(10, 10), spark=(6, 6), shield_bubble=(36, 36), shadow=(16, 6),
              telegraph_circle=(64, 64), telegraph_cone=(64, 64), white=(4, 4))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, size in EXPECT.items():
        im = PROPS[name]
        assert im.size == size, (name, im.size, size)
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
    # preview: x6 on a dark and on a grass-green ground
    Z, pad = 6, 10
    W = sum(im.width * Z + pad for im in PROPS.values()) + pad
    H = max(im.height for im in PROPS.values()) * Z + 30
    page = Image.new("RGBA", (W, H * 2), (24, 20, 37, 255))
    d = ImageDraw.Draw(page)
    d.rectangle([0, H, W, H * 2], fill=(92, 110, 84, 255))
    x = pad
    for name in EXPECT:
        im = PROPS[name]
        big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
        for row in (0, 1):
            page.alpha_composite(big, (x, row * H + 16))
        d.text((x, 2), name, fill=(255, 230, 120, 255))
        x += im.width * Z + pad
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    page.convert("RGB").save(PREVIEW)
    print("props:", len(EXPECT), "->", OUT)
    print("preview:", PREVIEW, page.size)


if __name__ == "__main__":
    main()
