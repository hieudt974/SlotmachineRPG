"""Pictures on the hero cards (Heroes page and Change Team, the grid): close up, head turned, the weapon in front, the hand that holds it below the edge of the picture.
One picture per hero, his first form, for all of his forms. The old faces (Units/<hero>_f?_face.png) stay: HeroesPage.CardPictures = false shows them again.
python build_portraits.py [hero,hero]                       writes Art/Portraits
python build_portraits.py preview OUTDIR [SCREENSHOT]       only looks: all of them, old against new and inside a screenshot of the Heroes page (1080 x 1920)

Turned head: features are drawn in the coordinates of rig.py (front view: feet at 0, 0, body 55 to each side, top at -140) and Egg.w lays them
on a solid egg that is turned (yaw), nodding (pitch) and tilted (roll). What turns away gets narrower and stops at the outline by itself.
"""
import math, re, sys, pathlib
from PIL import Image, ImageDraw
from kit import *
import weapons as W, crest, nyx
W_, H_ = 219, 196          # the window of a card on a 9:16 phone, in screen pixels; drawings have their origin in the middle of it
TALL, TX = 228, 4 / 3       # height of the files (cards are higher on tall phones: more is seen above) and texels per screen pixel


# ------------------------------------------------------------------ a turned egg
def flat(d, n=20):
    """path -> list of outlines (points); M L H V C Q Z and their small letters"""
    tk = re.findall(r"[A-Za-z]|-?\d*\.?\d+", d); out, cur, i, c, x, y = [], [], 0, "", 0, 0
    def num(k):
        nonlocal i; v = [float(q) for q in tk[i:i + k]]; i += k; return v
    while i < len(tk):
        if tk[i].isalpha(): c = tk[i]; i += 1
        o = (x, y) if c.islower() else (0, 0); u = c.upper()
        if u == "Z": out.append(cur); cur = []; continue
        if u == "M":
            if cur: out.append(cur)
            a, b = num(2); x, y = a + o[0], b + o[1]; cur = [(x, y)]; c = "l" if c == "m" else "L"; continue
        if u == "H": q = [(num(1)[0] + o[0], y)]
        elif u == "V": q = [(x, num(1)[0] + o[1])]
        else: v = num({"L": 2, "Q": 4, "C": 6}[u]); q = [(v[k] + o[0], v[k + 1] + o[1]) for k in range(0, len(v), 2)]
        p = [(x, y)] + q
        for s in range(1, n + 1):
            t = s / n; w = p
            while len(w) > 1: w = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(w, w[1:])]
            cur.append(w[0])
        x, y = q[-1]
    if cur: out.append(cur)
    return out
def O(cx, cy, rx, ry=None):
    """ellipse out of curves, so that it can be laid on the egg"""
    ry = rx if ry is None else ry; k = .5523
    return (f"M{cx - rx},{cy} C{cx - rx},{cy - ry * k} {cx - rx * k},{cy - ry} {cx},{cy - ry} C{cx + rx * k},{cy - ry} {cx + rx},{cy - ry * k} {cx + rx},{cy}"
            f" C{cx + rx},{cy + ry * k} {cx + rx * k},{cy + ry} {cx},{cy + ry} C{cx - rx * k},{cy + ry} {cx - rx},{cy + ry * k} {cx - rx},{cy}Z")
def hull(p):
    p = sorted(set(p)); h = []
    for q in (p, p[::-1]):
        a = []
        for c in q:
            while len(a) > 1 and (a[-1][0] - a[-2][0]) * (c[1] - a[-2][1]) - (a[-1][1] - a[-2][1]) * (c[0] - a[-2][0]) <= 0: a.pop()
            a.append(c)
        h += a[:-1]
    return h

class Egg:
    def __init__(s, cx, cy, w, h, yaw=0, pitch=0, roll=0): s.cx, s.cy, s.W, s.H, s.yaw, s.pit, s.rol = cx, cy, w, h, yaw, math.radians(pitch), math.radians(roll)
    @staticmethod
    def rad(t): return math.sqrt(max(0, 1 - (1 - 2 * max(0, min(1, t)) ** 1.272) ** 2)) ** .8
    def pt(s, lon, y, k=1):
        """lon: degrees from the middle of the face; y: height in the front view; k: 1 on the skin, more is above it"""
        t = (y + 140) / 128; a = math.radians(max(-90, min(90, lon + s.yaw))); r = s.W * k * s.rad(t)
        X, Z, Y = r * math.sin(a), r * math.cos(a), (t - .5) * s.H * k
        Y = Y * math.cos(s.pit) - Z * math.sin(s.pit)
        return s.cx + X * math.cos(s.rol) - Y * math.sin(s.rol), s.cy + X * math.sin(s.rol) + Y * math.cos(s.rol)
    def q(s, x, y, k=1):
        R_ = 55 * s.rad((y + 140) / 128); return s.pt(math.degrees(math.asin(max(-1, min(1, x / max(R_, 1))))), y, k)
    def w(s, d, k=1, dx=0, dy=0): return "".join("M" + " L".join("%.1f,%.1f" % s.q(x + dx, y + dy, k) for x, y in o) + "Z" for o in flat(d))
    def ln(s, d, k=1): return s.w(d, k).replace("Z", "")
    def arc(s, y, k=1, n=36):
        """the line around the egg at a height (number or function of -1..1 across what is seen), left to right"""
        f = y if callable(y) else (lambda u: y)
        return [s.pt(-90 - s.yaw + 180 * i / n, f(-1 + 2 * i / n), k) for i in range(n + 1)]
    def body(s, k=1): return P(*hull([s.pt(l - s.yaw, -140 + 128 * (t / 60) ** 2, k) for t in range(61) for l in range(-90, 91, 10)]))
    def band(s, y0, y1, k=1): return P(*(s.arc(y0, k) + s.arc(y1, k)[::-1]))
    def cap(s, y1, k=1, top=-140):
        """everything above the line y1"""
        a = s.arc(y1, k); f = y1 if callable(y1) else (lambda u: y1); up = lambda sd: [s.pt(sd * 90 - s.yaw, f(sd) + (top - f(sd)) * (1 - (1 - i / 24) ** 3), k) for i in range(25)]
        return P(*(a + up(1) + up(-1)[::-1]))

def eye(e, sd, y=-92, gap=5, w=40, sl=15, h=18, dx=4, sock="#8a4428", col="#fffdf2", glow_=None, k=1, ring=10):
    """one angry eye without pupil, sd: -1 the left one, 1 the right one"""
    d = e.w(f"M{sd * gap},0 L{sd * w},{-sl} C{sd * (w + 6)},{h * .1:.1f} {sd * (w - 2)},{h} {sd * (gap + w) * .52:.1f},{h} C{sd * (gap + 6)},{h} {sd * gap},{h * .6:.1f} {sd * gap},0Z", k, dx, y); o = ""
    if glow_: o += f'<path d="{d}" fill="{glow_}" opacity=".45" stroke="{glow_}" stroke-width="20" stroke-linejoin="round"/>'
    if sock: o += f'<path d="{d}" fill="{sock}" stroke="{sock}" stroke-width="{ring}" stroke-linejoin="round"/>'
    return o + F(d, col)
def ball(col, x, y, r=21, st=None): return g(S(E(0, 0, r), col, st or dark(col, .36), 7, (-4, -5)), x, y)
HELD = []; FRONT, BEHIND = "<!--front-->", "<!--behind-->"
def hold(thing, col, sc, rot, x, y, flip=False, st=None, full=None):
    """marks where a thing in the hand is drawn; placed() decides how it is shown. full: thing and hands, when it is more than one ball"""
    HELD.append((thing, x, y, full or thing + ball(col, x, y, 23 * sc, st))); return FRONT
def rays(c, x, y, a0=0, n=9): return "".join(F(P((x, y), (x + math.cos(a) * 330, y + math.sin(a) * 330), (x + math.cos(a + math.pi / n) * 330, y + math.sin(a + math.pi / n) * 330)), c, .16) for a in [math.radians(a0) + 2 * k * math.pi / n for k in range(n)])
def light(x=0, y=20): return rays("#ffffff", x, y, 9) + F(E(x, y, 78), "#ffffff", .14) + F("M-140,66 Q0,46 140,74 V140 H-140Z", "#1b1b50", .16)
def ground(tint): return F(R(-140, -140, 280, 280, 0), tint) + light()

A = {}
def art(f): A[f.__name__] = f; return f
MODE = "low"              # picked 2026-12-26; the other takes: hand, back, face
def placed(n, mode=None):
    """hand: held by a round hand. back: no hand, the thing sticks out from behind the hero. low: the hand is below the edge of the picture. face: nothing held"""
    mode = mode or MODE; HELD.clear(); s = A[n](); sh = 0
    if HELD:
        t, x, y, full = HELD[0]; f = b = ""
        if mode == "hand": f = full
        elif mode == "back" and n != "necro": b = BACK[n]()
        elif n == "necro" and mode != "face": f = t          # the lantern floats, like the plus of Mira
        elif mode == "low": f = g(around(t, x, y, 0, 1.15, 1.15), 0, 116 - y)
        elif mode == "face": sh = -8 if n in ("necro", "tink") else 10
        s = s.replace(FRONT, f); s = s.replace(BEHIND, b) if BEHIND in s else b + s
    return g(s, sh, 6, .9)


# ------------------------------------------------------------------ BO: grins at you over the harpoon
@art
def hook():
    e = Egg(-14, 38, 84, 232, 24, 5, -9); sk, st = "#d9945c", INK
    tail = S(C((-62, -44), (-88, -78), (-128, -84), (-112, -56), (-134, -30), (-92, -32), (-62, -20)), "#e8343c", RED_D, 7, inner=L("M-70,-40 Q-92,-62 -118,-68 M-72,-32 Q-96,-40 -118,-38", "#a81e2c", 5))
    shirt = F(e.band(-52, 40), "#fff6e6") + "".join(F(e.band(y, y + 8), "#3b66d9") for y in (-46, -31, -16))
    b = S(e.body(), sk, st, 8, inner=shirt)
    grin = "M-30,-73 C-12,-62 18,-62 42,-84 C46,-62 28,-43 6,-42 C-14,-42 -28,-56 -30,-73Z"; gd = e.w(grin)
    b += S(gd, "#fffbe8", "#5a2413", 6, (0, 0), inner=F(e.w("M8,-90 H20 V-30 H8Z"), GOLD) + "".join(L(e.ln(f"M{x},-90 V-30"), "#c79a78", 4) for x in (-18, -6, 8, 20, 31)) + L(e.ln("M-34,-56 C-12,-50 20,-50 48,-66"), "#c79a78", 4))
    b += L(e.ln("M-38,-80 Q-32,-78 -30,-72"), "#8a4428", 5)
    b += eye(e, -1, -92, sl=9, h=17, w=42) + eye(e, 1, -94, sl=20, h=15, w=40)
    b += L(e.ln("M-46,-107 L-4,-98"), "#3a2018", 11) + L(e.ln("M12,-99 L46,-120"), "#3a2018", 11)
    b += S(e.cap(lambda u: -110 - 3 * u, 1.05), "#e8343c", RED_D, 8, inner="".join(F(e.w(O(x, y, r), 1.05), "#fff3e0") for x, y, r in ((-40, -119, 5), (-14, -121, 6), (14, -119, 6), (38, -123, 5), (-2, -133, 5))) + L(P(*e.arc(lambda u: -112 - 3 * u, 1.05)).replace("Z", ""), "#a81e2c", 9))
    hp = g(W.harpoon(), 74, 70, .98, 9)
    return tail + b + hold(hp, sk, 1.0, 9, 73, 62)


# ------------------------------------------------------------------ MORROW: comes out of the dark behind the lantern
@art
def necro():
    c, st, gl = "#4a4a70", "#12101f", "#3ddc8a"; cx, cy = 17, 5; e = Egg(cx, cy + 10, 70, 180, 0, 0, 5)      # the opening of the hood and the face share one middle
    sh = g(W.shovel(), 92, 40, .9, 20)
    robe = S(C((-70, 130), (-62, 74), (-20, 52), (40, 54), (88, 78), (104, 130)), "#3f3f62", st, 8)
    hood = S(C((-62, 62), (-72, 10), (-54, -42), (-18, -76), (2, -98), (34, -116), (74, -106), (90, -78), (70, -86), (52, -82), (60, -60), (92, -22), (104, 28), (92, 72), (26, 88), (-34, 82), t=.55), c, st, 8, inner=L("M44,-72 Q66,-40 70,10 M20,-78 Q30,-70 34,-58", dark(c, .76), 7))
    hole = P(*[(cx + 63 * math.cos(t) * math.cos(.087) - 68 * math.sin(t) * math.sin(.087), cy + 63 * math.cos(t) * math.sin(.087) + 68 * math.sin(t) * math.cos(.087)) for t in [k * math.pi / 40 for k in range(80)]])
    f = "".join(eye(e, sd, -90, sl=13, h=17, w=34, sock=None, col="#c9ffdd", glow_=gl, dx=0) for sd in (-1, 1))
    f += S(e.w("M-26,-62 L-16,-57 L-8,-62 L0,-56 L8,-62 L16,-57 L26,-63 C22,-51 10,-47 0,-47 C-10,-47 -22,-51 -26,-62Z"), gl, None, 0, (0, 0))
    f = S(hole, "#171326", gl, 9, (0, 0), inner=f)
    lan = g(W.lantern().replace(glow(0, 0, 54, "#6dffb0"), ""), -78, 56, 1.22, -8)
    return sh + glow(-78, 56, 84, "#d8ffe4", .3) + robe + hood + f + hold(lan, "#e6e0f0", .62, 82, -85, -2)


# ------------------------------------------------------------------ OTTO: has just had an idea, everybody run
@art
def tink():
    e = Egg(8, 40, 84, 208, 20, 9, 8); h1, h2 = "#ff8a1f", "#7c2d0c"
    cog = g(S(gear(58), "#d9893f", WOOD_D, 8, (-7, -8)) + S(E(0, 0, 20), "#7a4712", WOOD_D, 6, (0, 0)), -80, -30, 1, 12)
    hair = S(P((-66, 30), (-104, 6), (-74, -8), (-112, -48), (-66, -44), (-84, -92), (-38, -68), (-26, -122), (4, -78), (34, -118), (44, -72), (86, -98), (80, -52), (116, -52), (92, -18), (112, 4), (84, 28)), h1, h2, 8, (-9, -10), inner=L("M-32,-96 L-20,-56 M34,-94 L30,-60 M-72,-74 L-50,-44 M80,-80 L62,-48 M-92,-36 L-66,-22", "#ffc05a", 7))
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-46, 40), "#4aa65a") + S(e.w("M-30,-40 H32 V10 H-30Z"), "#a3633a", WOOD_D, 6))
    m = "M-32,-78 C-10,-70 22,-70 44,-86 C48,-58 28,-38 8,-37 C-14,-37 -32,-56 -32,-78Z"; md = e.w(m)
    b += S(md, "#7c2f36", "#5a2413", 6, (0, 0), inner=F(e.w("M-40,-90 H54 V-64 C30,-56 -20,-56 -40,-66Z"), "#fffdf2") + F(e.w(O(10, -38, 20, 11)), "#ff7d86") + L(e.ln("M6,-90 V-60"), "#d9b79a", 4))
    b += eye(e, -1, -95, sl=7, h=21, w=43) + eye(e, 1, -96, sl=17, h=15, w=40)
    b += g(F(E(0, 0, 9, 5), "#6b4a3a", .35), *e.q(-40, -74))
    b += L(e.ln("M-44,-110 L-8,-101"), h2, 10)
    b += S(e.cap(lambda u: -116, 1.02), h1, h2, 7, (0, 0))
    b += S(e.band(-124, -112, 1.05), "#6b4028", "#2e1710", 6, (0, -4))
    for x in (-23, 25): b += S(e.w(O(x, -119, 21, 15), 1.1), "#d9a441", "#5a3410", 7, (-4, -5)) + S(e.w(O(x, -119, 13, 9), 1.1), "#6fe0ff", "#1d5a78", 5, (-4, -5)) + F(e.w(O(x - 4, -122, 4, 2.6), 1.1), "#fff")
    wr = g(W.wrench(), -70, 84, 1.22, -16)
    return cog + hair + BEHIND + b + hold(wr, SKIN, 1.05, -16, -72, 76, True)


# ------------------------------------------------------------------ MIRA: a wink, and the wound is gone
@art
def heal():
    e = Egg(18, 32, 80, 200, -15, 0, 7); st, sh, sk = "#2d3050", "#cfd8f0", SKIN
    stf = g(S(R(-7, -10, 14, 220, 5), GOLD, GOLD_D, 7, (-5, 0)) + glow(0, 0, 56, "#fff3a8") + W.sun(46), 92, -72, 1, 14)
    hood = S(C((-60, 70), (-70, 14), (-56, -42), (-22, -80), (24, -94), (68, -84), (100, -48), (114, 8), (112, 66), (80, 122), (-20, 122), t=.55), "#f6f8ff", st, 8, (-10, -9), sh, inner=L("M68,-70 Q92,-40 96,12", sh, 7))
    hole = e.w("M4,-131 C34,-131 50,-108 50,-82 C50,-56 32,-39 4,-38 C-26,-39 -44,-56 -45,-82 C-45,-108 -26,-131 4,-131Z", 1.04)
    hood = g(hood, -3, 6); f = S(hole, sk, BLUE, 11, (-4, -5))
    hr = clip(hole, S(e.w("M-60,-150 H70 V-74 C56,-80 48,-92 42,-104 C24,-98 2,-102 -12,-114 C-18,-102 -30,-92 -60,-84Z", 1.03), "#ffd55c", "#8a4b12", 6, (-4, -5), inner=L(e.ln("M-6,-122 C6,-112 22,-108 36,-108"), "#e8ab32", 5))) + L(hole, BLUE, 9)
    f += eye(e, -1, -84, sl=4, h=20, w=38, sock="#b86a45", dx=2) + L(e.ln("M10,-80 Q24,-98 40,-82"), "#8a4428", 8) + L(e.ln("M38,-84 L46,-90"), "#8a4428", 6)
    f += clip(hole, "".join(F(e.w(O(x, -62, 8, 4.5)), "#ff9a8a", .85) for x in (-27, 34))) + S(e.w("M-12,-62 Q4,-57 20,-63 C19,-48 10,-45 4,-45 C-5,-45 -12,-52 -12,-62Z"), "#7c2f36", "#5a2413", 5, (0, 0), inner=F(e.w(O(5, -45, 9, 6)), "#ff7d86"))
    br = S(P((0, -20), (17, 0), (0, 20), (-17, 0)), GOLD, GOLD_D, 6, (-3, -4))
    from heroes import PLUS
    pl = g(PLUS, -88, 46, 1.2, -10) + spark(-106, -8, 12) + spark(-56, -14, 8)
    return stf + glow(-88, 46, 50, "#e8ffd0", .4) + hood + f + hr + f[len(S(hole, sk, BLUE, 11, (-4, -5))):] + g(br, 11, 95, 1.0, 7) + pl


# ------------------------------------------------------------------ JINX: you have already lost
@art
def luck():
    e = Egg(-12, 32, 82, 206, 20, 0, 8); hc, hs = "#8b52d6", "#2a1048"
    back = S(C((-86, 74), (-102, 30), (-92, -26), (-40, -60), (40, -56), (76, -16), (84, 40), (72, 70), t=.55), hc, hs, 8)
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-46, 40), "#fff6e6") + F(e.w("M-60,-50 H-16 L2,-10 L20,-50 H60 V20 H-60Z"), "#2f9a4a"))
    b += L(e.ln("M-20,-66 C-4,-55 24,-54 42,-77"), "#7c3020", 8) + L(e.ln("M38,-82 Q46,-80 46,-72"), "#7c3020", 5) + L(e.ln("M10,-52 Q18,-50 26,-55"), "#d9945c", 5)
    b += eye(e, -1, -88, sl=13, h=13, w=41) + eye(e, 1, -90, sl=17, h=17, w=39) + L(e.ln("M10,-104 L44,-122"), hs, 9)
    lock = S(e.w("M-54,-96 C-40,-90 -24,-94 -14,-104 C2,-94 26,-96 40,-106 L60,-90 V-130 H-54Z", 1.03), hc, hs, 7, (-5, -7)) + S(C((-92, -40), (-54, -40), (-56, -10), (-64, 18), (-70, 46), (-82, 62), (-96, 56), (-100, 10)), hc, hs, 7, (-6, -7), inner=L("M-72,-30 Q-72,8 -82,40", "#6f3cb8", 6))
    gc, gs, gd = "#35ad55", "#0f4028", "#23833f"
    cap = S(C((-92, -34), (-98, -76), (-62, -104), (-6, -112), (52, -92), (76, -54), (70, -22), (0, -42), t=.55), gc, gs, 8, (-9, -10), inner=L("M-10,-108 Q-54,-84 -58,-38 M-10,-108 Q34,-84 40,-34", gd, 7))
    vis = S(C((-40, -40), (10, -52), (66, -42), (112, -12), (108, 4), (60, -8), (4, -20), (-38, -22), t=.55), gd, gs, 8, (0, -7)) + S(E(-8, -112, 13, 8), GOLD, GOLD_D, 6)
    clv = g("".join(S(E(x, y, 9), "#9dff6a", "#1e6b35", 5, (-2, -2)) for x, y in ((-8, 0), (8, 0), (0, -10))), -62, -62, 1.15, -14)
    fan = g(W.fan(4, 25), 80, 106, 1.24, 8)
    bow_ = g(S(P((-24, -16), (0, -4), (24, -16), (24, 14), (0, 4), (-24, 14)), RED, None, 7, (0, -4)), -4, 84, 1.1, 11)
    return back + b + bow_ + lock + g(cap + vis + clv, 0, -8, .97) + hold(fan, SKIN, .78, 8, 80, 94)


# ------------------------------------------------------------------ ROWAN: nobody gets past (no mouth: picked by the user)
@art
def knight():
    e = Egg(-8, 40, 82, 212, 20, 2, -5); hr = "#8a4b2a"
    plume = g(crest.plume("#ff8f2e", "#7c2d0c", sw=7), -8, -83, 1, -4); cup = g(crest.holder(GOLD, GOLD_D, 6), -8, -83, 1, -4)
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-48, 40), BLUE) + F(e.band(-48, -41), GOLD))
    b += S(C((-90, -30), (-58, -30), (-60, 0), (-70, 30), (-86, 26), (-94, 0)), hr, line(hr), 6)
    b += eye(e, -1, -84, sl=13, h=17, w=41) + eye(e, 1, -85, sl=17, h=16, w=40)
    b += L(e.ln("M-46,-100 L-4,-88"), line(hr), 10) + L(e.ln("M12,-90 L46,-106"), line(hr), 10)
    h = S(e.cap(-104, 1.09), STEEL, STEEL_D, 8, (-9, -8), inner=F(e.w("M-40,-106 C-40,-122 -34,-130 -22,-134 C-28,-124 -29,-114 -29,-106Z", 1.09), "#f3f9ff"))
    h += cup + S(e.w("M-9,-138 H9 V-100 H-9Z", 1.13), GOLD, GOLD_D, 6, (-4, 0)) + S(e.band(-111, -96, 1.14), STEEL_S, STEEL_D, 8, (0, -7)) + "".join(F(E(*e.q(x, -103.5, 1.14), 4.5), STEEL_D) for x in (-44, -20, 22, 44))
    sw = g(W.sword(104, 12), 80, 66, 1.02, 8)
    return plume + b + h + g(W.round_shield(), -84, 80, 1.12, -10) + hold(sw, SKIN, .92, 8, 80, 66)


# ------------------------------------------------------------------ BRUNN: laughs first, chops later
@art
def axe():
    e = Egg(-20, 40, 84, 204, -18, 4, 6); bc, bs = "#ff8a2b", "#7c2d0c"
    ax = g(W.axe(n=112, sc=1.0), 70, 72, 1.0, -2)
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-40, 40), "#d8433f"))
    b += eye(e, -1, -93, sl=15, h=15, w=40, dx=3) + eye(e, 1, -93, sl=12, h=17, w=42, dx=3)
    bd = g(S(C((-94, 14), (-70, 34), (-14, 30), (40, 30), (76, 8), (84, 44), (68, 86), (44, 128), (-20, 140), (-76, 124), (-100, 70)), bc, bs, 8, inner=L("M-72,66 Q-68,88 -56,100 M46,62 Q44,82 34,94 M-34,90 Q-30,104 -22,110", dark(bc, .84), 6)), -10, 4)
    m = S(e.w("M-26,-60 C-10,-64 16,-64 32,-60 C32,-42 16,-32 3,-32 C-12,-32 -26,-44 -26,-60Z", 1.04), "#7c2f36", bs, 6, (0, 0), inner=F(e.w("M-30,-66 H36 V-54 H-30Z", 1.04), "#fffdf2") + F(e.w(O(4, -33, 14, 8), 1.04), "#ff7d86"))
    st = S(e.w("M3,-76 C16,-86 36,-82 48,-60 C34,-56 16,-58 3,-66 C-10,-58 -30,-56 -44,-60 C-32,-82 -12,-86 3,-76Z", 1.08), lite(bc, .3), bs, 7, (-4, -6)) + S(E(*e.q(2, -78, 1.12), 15, 12), "#f0a071", "#8a4428", 6, (-3, -4))
    gn, gd = "#2fa06a", "#0f3f33"
    h = S(C((-92, -22), (-88, -66), (-56, -96), (-12, -104), (34, -92), (62, -56), (66, -14), (0, -30)), gn, gd, 8, (-9, -8), inner=L("M-50,-96 Q-66,-66 -66,-30 M-12,-104 Q-14,-70 -12,-36 M26,-96 Q42,-66 44,-26", "#23855a", 7))
    h += S(C((-106, -28), (-96, -46), (-20, -54), (56, -38), (76, -16), (68, 2), (40, 0), (-20, -14), (-84, -10), (-104, -14), t=.4), CREAM, CREAM_D, 8, (0, -8), inner="".join(L(f"M{x},{-54 + y} L{x - 3},{-4 + y}", "#e0c79a", 5) for x, y in ((-84, 6), (-62, 2), (-40, 0), (-18, 0), (4, 2), (26, 6), (48, 12))))
    pom = S(cloud(23, 21, 8, -12, -103), CREAM, CREAM_D, 7, (-5, -6))
    return b + bd + m + st + h + pom + hold(ax, SKIN, 1.0, -2, 70, 70)


# ------------------------------------------------------------------ NYX: you only see this once
@art
def blade():
    o = nyx.bust(1)      # the bust of the cut-ins with the scarf of form 1 (nyx.py)
    return g("".join(o[k] for k in ("tail", "body", "face", "scarf")), -8, 28, .79) + hold(g(nyx.dagger(), 82, 58, 1.3, 8), nyx.HAND, .95, 8, 80, 72, st=nyx.INK_)


# ------------------------------------------------------------------ FERN: tongue out, or she misses
@art
def bow():
    from rig import Pose
    e = Egg(-18, 34, 78, 206, 14, 0, 4); hc, hs = "#f0692b", "#6e2408"
    feather = S(C((-46, -58), (-84, -86), (-104, -122), (-72, -120), (-42, -94), (-20, -64)), "#ee4a4a", None, 7, inner=L("M-36,-64 L-88,-112", "#ff8f80", 6))
    back = S(C((-88, -20), (-50, -30), (-52, 30), (-64, 66), (-84, 80), (-104, 62), (-102, 20)), hc, hs, 8, (-6, -7), inner=L("M-76,0 Q-76,32 -88,58", "#c94f1c", 6))
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-44, 40), GREEN))
    b += eye(e, -1, -84, sl=10, h=18, w=42) + L(e.ln("M12,-80 Q28,-92 44,-84 M12,-79 L2,-76"), "#8a4428", 8) + L(e.ln("M10,-94 L44,-100"), hs, 9)
    b += "".join(F(E(*e.q(x, y), 3.4), "#c9764a") for x, y in ((-34, -64), (-25, -60), (-38, -57), (38, -66), (32, -61)))
    b += S(e.w("M8,-57 C7,-42 13,-36 20,-37 C27,-38 28,-50 26,-58Z"), "#ff7d86", "#7c2f36", 5, (-3, -3)) + L(e.ln("M-14,-61 C2,-55 24,-55 42,-66"), "#7c3020", 7)
    fr = S(e.w("M-54,-92 C-46,-88 -36,-92 -30,-100 C-20,-90 -4,-92 4,-101 C16,-92 34,-95 42,-104 L56,-96 V-128 H-54Z", 1.03), hc, hs, 7, (-5, -7))
    hat = S(C((-106, -14), (-72, -34), (-58, -72), (-20, -98), (12, -108), (34, -88), (60, -56), (108, -34), (70, -22), (0, -30), (-60, -12)), "#4aa63c", GREEN_D, 8, (-9, -9), inner=L("M-78,-26 Q0,-52 82,-38", "#2f7a30", 8))
    bw = g(W.bow(Pose(), arrow=False, string="none", h=92), 62, 70, .92, 0)
    hx, hy = -6, 92; str_ = L(f"M62,-18 L{hx},{hy} L64,144", "#fff7e0", 4.5)
    ar = L(f"M{hx},{hy} L104,58", WOOD_D, 13) + L(f"M{hx},{hy} L104,58", "#f0c890", 6)
    tip = g(S(P((-4, -15), (28, 0), (-4, 15)), "#e7eef8", STEEL_D, 6, (0, -4)), 99, 60, .82, -17)
    pull = ball(SKIN, hx, hy, 19)
    grip = ball(SKIN, 88, 70, 18)
    return back + b + feather + fr + hat + hold(g(W.bow(Pose(), arrow=False, h=92), 62, 70, .92, 0), SKIN, 1, 0, 62, 70, full=str_ + ar + bw + tip + grip + pull)


# ------------------------------------------------------------------ PIP: what does this one do?
@art
def mage():
    e = Egg(-18, 44, 80, 200, 16, 4, -6); hr, hs = "#8a4b2a", "#4a2415"; bl, bd = "#3b66d9", "#14204f"
    b = S(e.body(), SKIN, INK, 8, inner=F(e.band(-42, 40), bl) + F(e.band(-42, -34), GOLD))
    b += S(C((-88, -8), (-56, -14), (-56, 24), (-64, 52), (-84, 58), (-98, 30)), hr, hs, 7, (-5, -6), inner=L("M-74,4 Q-73,28 -82,44", dark(hr, .8), 6))
    b += eye(e, -1, -82, sl=8, h=20, w=41) + eye(e, 1, -83, sl=13, h=18, w=39)
    b += S(e.w("M-14,-60 C2,-54 22,-55 38,-66 C38,-48 24,-38 12,-38 C-2,-39 -13,-48 -14,-60Z"), "#7c2f36", "#5a2413", 6, (0, 0), inner=F(e.w("M-20,-70 H46 V-56 H-20Z"), "#fffdf2") + F(e.w(O(14, -38, 12, 6)), "#ff7d86"))
    fr = S(e.w("M-54,-90 C-44,-86 -34,-90 -28,-99 C-18,-88 -2,-90 6,-100 C18,-90 34,-94 42,-103 L56,-96 V-126 H-54Z", 1.03), hr, hs, 7, (-5, -7))
    cone = S(C((-60, -40), (-58, -72), (-76, -88), (-108, -78), (-100, -108), (-52, -128), (0, -118), (34, -84), (50, -44)), bl, bd, 8, (-9, -9), inner=L("M-60,-108 Q-38,-100 -34,-76", "#2c4cad", 7)) + S(E(-108, -74, 15), GOLD, GOLD_D, 6)
    band = S(C((-66, -28), (-62, -58), (0, -68), (50, -60), (56, -34), (0, -34)), GOLD, GOLD_D, 7, (-5, -5)); star_ = g(W.S(star(5, 23, 11), GOLD_L, GOLD_D, 6, (-3, -3)), -10, -84, 1, -8)
    brim = S(C((-116, -8), (-70, -40), (0, -50), (64, -46), (106, -26), (62, -20), (0, -22), (-62, -8)), "#4c7bf0", bd, 8, (0, -7))
    orb = W.staff(W.claw() + W.orb("#55d6ff", "#10527c", 27), n=70)
    stf = g(orb.replace(glow(0, 0, 27 * 2.1, "#55d6ff"), glow(0, 0, 38, "#c8f4ff", .25)), 88, 92, .84, 4)
    return b + fr + cone + band + star_ + brim + hold(stf, SKIN, .85, 4, 88, 76)


def _bow():
    from rig import Pose
    return g(W.bow(Pose(), arrow=False, h=100), 70, 14, 1.0, 14)
BACK = dict(knight=lambda: g(W.sword(112, 12), 58, 40, 1.08, 24), axe=lambda: g(W.axe(n=112), 58, 48, 1.0, 14), blade=lambda: g(nyx.dagger(), 60, 22, 1.2, 26) + spark(104, -66, 14), bow=_bow,
            mage=lambda: g(W.staff(W.claw() + W.orb("#55d6ff", "#10527c", 27), n=112), 66, 74, .92, 11) + spark(112, -24, 10) + spark(56, -98, 8), hook=lambda: g(W.harpoon(), 66, 70, .98, 10), tink=lambda: g(W.wrench(), -52, 66, 1.12, -22),
            luck=lambda: g(W.fan(3, 24), 66, -34, 1.12, 34))
ORDER = ("knight", "axe", "blade", "bow", "mage", "hook", "necro", "tink", "heal", "luck")
TINT = dict(knight="#4a9af5", axe="#ee5a4a", blade="#9a62e8", bow="#5bc04a", mage="#4a9af5", hook="#35b0b8", necro="#3fb27f", tink="#f08a3a", heal="#ffbe3a", luck="#cf6bb0")
def tints():
    """the real colours of the game (MetaArt.Tint)"""
    s = (ROOT / "SlotBattlerUnity/SlotBattler/Assets/Scripts/Meta/MetaArt.cs").read_text(encoding="utf8"); hexs = dict(re.findall(r'(\w+) = Art\.Hex\("(\w+)"\)', s))
    case = {}
    for ks, v in re.findall(r'((?:case "\w+": )+)return (\w+);', s):
        for k in re.findall(r'"(\w+)"', ks): case[k] = "#" + hexs.get(v, "888888")
    return {k: case.get(k, v) for k, v in TINT.items()}

ICONS = ROOT / "SlotBattlerUnity/SlotBattler/Assets/Resources/Art/Icons"
CELLS = dict(hook=(39, 741), necro=(300, 741), tink=(561, 741), heal=(822, 741), luck=(39, 1068)); LOCKED = ("luck",)      # windows of the cards in the screenshot
def rounded(w, h, r): m = Image.new("L", (w * 4, h * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, 255); return m.resize((w, h), Image.LANCZOS)
def mock(shot, full, bare):
    """the takes inside the real page, with the badge, the arrow and the lock of the game on top"""
    o = Image.open(shot).convert("RGB"); old = o.copy(); icon = lambda n, s: Image.open(ICONS / f"{n}.png").convert("RGBA").resize((s, s), Image.LANCZOS)
    for n, (x, y) in CELLS.items():
        if n in LOCKED:
            im = Image.new("RGB", (W_, H_), old.getpixel((x + 14, y + 40))); a = bare[n].resize((W_, H_), Image.LANCZOS); q = Image.merge("RGB", [c.point(lambda v, k=k: int(v * k)) for c, k in zip(a.convert("RGB").split(), (.13, .14, .3))]); im.paste(q, (0, 0), a.getchannel("A"))
        else: im = full[n].resize((W_, H_), Image.LANCZOS)
        o.paste(im, (x, y), rounded(W_, H_, 14))
        if n in LOCKED: i = icon("lock", 84); o.paste(i, (x + W_ // 2 - 42, y + H_ // 2 - 42), i)
        else: o.paste(old.crop((x - 9, y - 9, x + 48, y + 48)), (x - 9, y - 9), rounded(57, 57, 15)); i = icon("arrow_up", 42); o.paste(i, (x + 177, y + 143), i)
    return old, o

def cell(svg): return g(svg, W_ / 2 * TX, (TALL - H_ / 2) * TX, TX), W_ * TX, TALL * TX
def build(names):
    ims = render([cell(light())] + [cell(placed(n)) for n in names])
    for n, im in zip(["light"] + ["hero_" + n for n in names], ims): save(pad4(im), ART / f"Portraits/{n}.png"); print(n, im.size)

def preview(out, shot=None):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); T_ = tints(); Q = 4
    pic = lambda n, bg: (g((ground(T_[n]) if bg else "") + placed(n), W_ / 2 * Q, H_ / 2 * Q, Q), W_ * Q, H_ * Q)
    ims = render([pic(n, bg) for bg in (True, False) for n in ORDER]); full = dict(zip(ORDER, ims)); bare = dict(zip(ORDER, ims[len(ORDER):]))
    names = dict(knight="Rowan", axe="Brunn", blade="Nyx", bow="Fern", mage="Pip", hook="Bo", necro="Morrow", tink="Otto", heal="Mira", luck="Jinx"); cw, ch, gap = W_, H_, 16; B = Image.new("RGB", (len(ORDER) * (cw + gap) + gap, 2 * (ch + 64) + gap), "#2b3166")
    lab = render([(T(cw / 2, 32, f"{names[n]}  {w}", 24, "#ffe173" if w == "new" else "#fff"), cw, 60) for w in ("now", "new") for n in ORDER], workers=1)
    for i, n in enumerate(ORDER):
        face = Image.open(ART / f"Units/hero_{n}_f1_face.png").convert("RGBA").resize((ch, ch), Image.LANCZOS); a = Image.new("RGB", (cw, ch), T_[n]); a.paste(face, ((cw - ch) // 2, 0), face)
        for j, im in enumerate((a, full[n].resize((cw, ch), Image.LANCZOS))):
            x, y = gap + i * (cw + gap), j * (ch + 64); t = lab[j * len(ORDER) + i]; B.paste(t, (x, y + 8), t); B.paste(im.convert("RGB"), (x, y + 64), rounded(cw, ch, 14))
    B.save(out / "compare.png")
    if shot:
        old, new = mock(shot, full, bare); new.save(out / "in_game.png")
        c = [im.crop((0, 600, 1080, 1390)) for im in (old, new)]; o = Image.new("RGB", (1080, 790 * 2 + 20), "#fff"); o.paste(c[0], (0, 0)); o.paste(c[1], (0, 810)); o.save(out / "in_game_before_after.png")

if __name__ == "__main__":
    if sys.argv[1:2] == ["preview"]: preview(*sys.argv[2:4])
    else: build([n for n in ORDER if len(sys.argv) < 2 or n in sys.argv[1].split(",")])
