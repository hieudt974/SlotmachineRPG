"""Takes for the cut-in that plays when a hero evolves, right before the popup with the two skills. Concept only, nothing is written into the game.
python cutin_lab.py OUTDIR FIELD POPUP        FIELD, POPUP: screenshots 1080 x 1920 of the board and of the EVOLUTION popup (Tools/dev/shots...)
python cutin_lab.py OUTDIR look [hero]        only the drawings, before and after

Every hero is a stack of layers with the same origin, so that the page (cutin_lab.html) can drop a helmet on a head or blow up a beard.
Coordinates like build_portraits.py: origin in the middle of the bust, about 110 to each side.
"""
import base64, io, json, sys, pathlib
from PIL import Image, ImageDraw
from kit import *
from build_portraits import Egg, eye, O
from rig import Pose, draw
import weapons as W, heroes
class Dome(Egg):
    """the same solid, but round on top like a pot"""
    @staticmethod
    def rad(t): return math.sqrt(max(0, 1 - (1 - 2 * max(0, min(1, t)) ** .92) ** 2)) ** .72
SC, BOX = 3.6, (250, 230, 250, 150)       # pixels per unit; left, up, right, down of the origin


# ------------------------------------------------------------------ ROWAN: a helmet falls on his head, then the eyes light up
def rowan():
    e = Egg(0, 40, 86, 218, 18, 2, -4); d = Dome(0, 38, 90, 206, 18, 2, -4); hr, hs = "#8a4b2a", "#4a2415"; k = 1.06
    cape = S(C((-40, -10), (-112, 6), (-190, 44), (-236, 34), (-214, 78), (-232, 120), (-190, 170), (60, 170), (110, 120), (70, 10), t=.6), "#2f5fc0", BLUE_D, 9, inner=L("M-70,30 Q-140,60 -196,66 M-70,60 Q-140,100 -190,120", "#244b9a", 8))
    body = S(e.body(), SKIN, INK, 9, inner=F(e.band(-52, 40), BLUE) + F(e.band(-52, -44), GOLD)) + S(P(*[e.q(x, y, 1.02) for x, y in ((3, -46), (15, -33), (3, -20), (-9, -33))]), GOLD, GOLD_D, 6, (-3, -4))
    hair = S(C((-96, -22), (-62, -30), (-62, 6), (-72, 36), (-90, 34), (-100, 6)), hr, hs, 7) + S(e.w("M-56,-88 C-46,-86 -36,-92 -30,-101 C-18,-90 -4,-93 4,-103 C16,-92 34,-96 42,-105 L58,-94 V-146 H-56Z", 1.05), hr, hs, 8, (-7, -9))
    hair += S(C((-24, -62), (-40, -92), (-18, -84), (-14, -112), (8, -84), (30, -98), (24, -64)), hr, hs, 8, (-6, -7)) + L("M-22,-60 H22", hr, 12)
    brow = lambda a, b: L(e.ln(a), hs, 11) + L(e.ln(b), hs, 11)
    calm = eye(e, -1, -83, sl=11, h=17, w=41) + eye(e, 1, -84, sl=15, h=16, w=40) + brow("M-46,-101 L-6,-92", "M12,-93 L46,-106") + L(e.ln("M-10,-60 C4,-52 26,-53 40,-66"), "#8a4428", 8) + L(e.ln("M37,-70 Q44,-68 43,-61"), "#8a4428", 6)
    wow = eye(e, -1, -84, sl=-3, h=22, w=39) + eye(e, 1, -85, sl=-3, h=22, w=38) + brow("M-44,-105 Q-26,-118 -8,-109", "M14,-110 Q30,-120 44,-107") + S(e.w(O(14, -57, 9, 8)), "#7c2f36", "#5a2413", 6, (0, 0))
    plume = S(C((22, -92), (4, -140), (-46, -172), (-112, -164), (-164, -122), (-180, -64), (-150, -84), (-152, -44), (-122, -74), (-86, -98), (-40, -104), (-6, -84)), "#3f7fe0", BLUE_D, 9, inner=L("M8,-104 Q-40,-150 -118,-140 M-14,-96 Q-70,-118 -128,-94", "#7eaef5", 9))
    helm = S(d.cap(lambda u: -56 + 5 * (1 - u * u), k), STEEL, STEEL_D, 10, (-11, -10), inner=F(d.w("M-40,-108 C-42,-124 -36,-131 -25,-134 C-30,-124 -31,-116 -30,-107Z", k), "#ffffff", .85))
    helm += S(d.band(lambda u: -64 + 5 * (1 - u * u), lambda u: -52 + 5 * (1 - u * u), 1.1), STEEL_S, STEEL_D, 8, (0, -6)) + "".join(F(E(*d.q(x, y, k), 4.6), "#1f2438") for x, y in ((-36, -69), (-26, -68), (-16, -67), (24, -67), (33, -68), (41, -69)))
    slit = d.w(P((-49, -108), (-4, -97), (8, -97), (50, -109), (50, -81), (8, -75), (-4, -75), (-49, -81)), 1.07)
    helm += S(slit, "#1f2438", STEEL_D, 8, (0, 0)); ridge = S(d.w("M-8,-139 H8 V-58 H-8Z", 1.1), GOLD, GOLD_D, 7, (-5, 0))
    lit = clip(slit, "".join(eye(d, sd, -91, sl=sl, h=9, w=w, gap=9, sock=None, col="#d5f6ff", glow_="#2f8fc4", k=1.07) for sd, sl, w in ((-1, 11, 40), (1, 11, 38))))
    return dict(cape=cape, body=body, calm=calm, wow=wow, hair=hair, helm=g(plume, -14, 16) + helm, lit=lit, ridge=ridge, sword=g(W.sword(118, 13), 124, 128, 1.45, 14), shield=g(W.kite(), -112, 104, 1.34, -10))


# ------------------------------------------------------------------ NYX: two eyes in the dark, two cuts
def nyx():
    e = Egg(-4, 40, 84, 208, 18, 2, -7); c, st, pk, ps, pd = "#8a55d6", PURPLE_D, "#ff3f8f", "#6b1436", "#d42e68"
    tail = S(C((-40, 66), (-96, 30), (-168, 34), (-232, 6), (-206, 50), (-240, 84), (-170, 92), (-96, 112), (-40, 108)), pk, ps, 9, inner=L("M-60,74 Q-130,54 -204,40 M-60,92 Q-120,84 -190,74", pd, 8))
    tie = S(C((-56, -40), (-104, -84), (-168, -92), (-226, -128), (-206, -80), (-156, -62), (-96, -40), (-58, -14)), pk, ps, 9, inner=L("M-66,-34 Q-120,-72 -190,-92", pd, 7)) + S(C((-56, -34), (-112, -40), (-160, -22), (-206, -36), (-180, 6), (-120, 4), (-60, -8)), pk, ps, 9, inner=L("M-66,-20 Q-120,-24 -178,-10", pd, 7))
    body = S(e.body(), c, st, 9, (-10, -11))
    m = e.w("M4,-116 C34,-116 50,-102 50,-83 C50,-62 30,-50 4,-48 C-24,-50 -46,-62 -46,-83 C-46,-102 -28,-116 4,-116Z")
    body += S(m, "#2b1740", st, 9, (0, 0))
    knot = S(C((-30, -58), (-58, -110), (-104, -132), (-80, -140), (-22, -126), (18, -76)), c, st, 9, inner=L("M-14,-76 Q-40,-108 -74,-122", dark(c, .82), 7))
    band = S(e.band(lambda u: -118 + 3 * u, lambda u: -104 + 3 * u, 1.03), pk, ps, 8, (0, -6)) + S(E(*e.q(-52, -110, 1.1), 13, 15), pk, ps, 7, (-3, -4))
    scarf = S(e.band(lambda u: -60 + 8 * (1 - u * u), lambda u: -27 + 8 * (1 - u * u), 1.09), pk, ps, 10, (0, -11), inner=L(P(*e.arc(lambda u: -40 + 7 * (1 - u * u), 1.1)).replace("Z", ""), pd, 7) + L(P(*e.arc(lambda u: -22 + 7 * (1 - u * u), 1.1)).replace("Z", ""), pd, 7))
    ey = lambda sl, h: clip(m, eye(e, -1, -83, sl=sl + 2, h=h, w=41, sock=None, glow_="#c77bff") + eye(e, 1, -84, sl=sl, h=h + 2, w=39, sock=None, glow_="#c77bff")) + L(m, st, 9)
    narrow = clip(m, eye(e, -1, -82, sl=10, h=3, w=40, sock=None, glow_="#c77bff") + eye(e, 1, -83, sl=9, h=3, w=38, sock=None, glow_="#c77bff")) + L(m, st, 9)
    shut = L(e.ln("M-40,-84 Q-24,-74 -8,-78 M12,-78 Q28,-74 42,-85"), "#c77bff", 7)
    dg = W.dagger(80)
    return dict(tail=tail, tie=tie, body=body, shut=shut, narrow=narrow, eyes=ey(17, 15), band=knot + band, scarf=scarf, dagL=g(dg, -98, 142, 1.9, -24), dagR=g(dg, 112, 140, 1.9, 24))


# ------------------------------------------------------------------ PIP: casts, poof, a beard; he likes it
def pip():
    e = Egg(-10, 44, 82, 204, 14, 3, -5); hr, hs = "#8a4b2a", "#4a2415"; bl, bd = "#3b66d9", "#14204f"; bc, bs = "#eef2fb", "#5a6690"
    cape = S(C((-40, 0), (-104, 20), (-160, 90), (-196, 150), (-120, 170), (90, 170), (120, 120), (60, 10)), "#2c4cad", bd, 9, inner=L("M-80,60 Q-110,110 -140,150", "#233e90", 8))
    body = S(e.body(), SKIN, INK, 9, inner=F(e.band(-46, 40), bl) + F(e.band(-46, -37), GOLD))
    fringe = S(C((-90, -8), (-56, -14), (-56, 26), (-66, 56), (-86, 60), (-100, 30)), hr, hs, 8, (-6, -7), inner=L("M-76,4 Q-75,30 -84,46", dark(hr, .8), 7)) + S(e.w("M-54,-90 C-44,-86 -34,-90 -28,-99 C-18,-88 -2,-90 6,-100 C18,-90 34,-94 42,-103 L56,-96 V-126 H-54Z", 1.03), hr, hs, 8, (-5, -7))
    cast = L(e.ln("M-44,-80 Q-26,-70 -6,-79 M-42,-90 L-8,-86"), "#8a4428", 8) + L(e.ln("M12,-80 Q28,-72 44,-82 M12,-87 L42,-93"), "#8a4428", 8) + L(e.ln("M-4,-58 Q4,-63 12,-58 Q20,-53 28,-59"), "#7c3020", 7)
    wow = eye(e, -1, -83, sl=-4, h=24, w=41) + eye(e, 1, -84, sl=-4, h=24, w=40)
    proud = eye(e, -1, -83, sl=10, h=18, w=42) + eye(e, 1, -84, sl=15, h=17, w=40)
    beard = S(C((-90, 22), (-64, 54), (-20, 66), (40, 62), (72, 16), (92, 48), (92, 92), (110, 118), (74, 128), (60, 164), (18, 150), (-22, 174), (-44, 146), (-88, 150), (-86, 112), (-118, 94), (-100, 56), t=.7), bc, bs, 10, (-10, -11), inner=L("M-70,58 Q-68,84 -54,100 M-32,66 Q-32,92 -22,112 M10,70 Q12,96 14,116 M50,60 Q50,84 42,102", "#c6cfe6", 8))
    mw = S(e.w(O(4, -38, 13, 11), 1.08), "#7c2f36", bs, 7, (0, 0), inner=F(e.w(O(4, -31, 9, 5), 1.08), "#ff7d86"))
    mp = S(e.w("M-24,-47 C-8,-43 18,-43 32,-49 C32,-32 16,-23 4,-23 C-10,-23 -24,-33 -24,-47Z", 1.06), "#7c2f36", bs, 7, (0, 0), inner=F(e.w("M-30,-60 H38 V-41 H-30Z", 1.06), "#fffdf2") + F(e.w(O(5, -25, 13, 7), 1.06), "#ff7d86"))
    st = S(e.w("M4,-62 C18,-74 38,-70 58,-46 C38,-41 16,-43 4,-52 C-10,-43 -34,-41 -52,-46 C-34,-70 -12,-74 4,-62Z", 1.1), "#ffffff", bs, 8, (-4, -7), "#d5dcee") + S(E(*e.q(3, -65, 1.14), 15, 12), "#f0a071", "#8a4428", 7, (-3, -4))
    brows = S(e.w("M-50,-108 C-38,-119 -18,-113 -5,-98 C-20,-101 -36,-101 -50,-108Z", 1.05), "#fff", bs, 6, (0, -4), "#d5dcee") + S(e.w("M12,-99 C22,-114 40,-121 52,-111 C40,-103 26,-101 12,-99Z", 1.05), "#fff", bs, 6, (0, -4), "#d5dcee")
    cone = S(C((-66, -42), (-64, -82), (-86, -112), (-134, -108), (-122, -146), (-58, -172), (4, -156), (42, -104), (58, -48)), bl, bd, 10, (-11, -11), inner=L("M-70,-146 Q-42,-134 -38,-104", "#2c4cad", 9)) + S(E(-134, -102, 18), GOLD, GOLD_D, 8)
    hb = S(C((-72, -30), (-68, -64), (0, -76), (58, -66), (64, -36), (0, -36)), GOLD, GOLD_D, 8, (-5, -6)); br = S(C((-134, -6), (-80, -44), (0, -56), (74, -52), (122, -28), (72, -22), (0, -24), (-72, -8)), "#4c7bf0", bd, 9, (0, -8))
    hat = g(cone + hb + g(W.S(star(5, 27, 13), GOLD_L, GOLD_D, 7, (-3, -4)), -8, -98, 1, -8) + br, 0, -13)
    stf = lambda wood, col, r: g(W.staff(W.claw(wood) + W.orb(col, "#10527c", r).replace(glow(0, 0, r * 2.1, col), glow(0, 0, 44, "#c8f4ff", .28)), n=80), 134, 112, 1.2, 9)
    return dict(cape=cape, body=body, cast=cast, fringe=fringe, wow=wow, proud=proud, beard=beard, mouthW=mw, mouthP=mp, stache=st, brows=brows, hat=hat, staff1=stf(WOOD, "#55d6ff", 27), staff2=stf("#d9893f", "#8fe9ff", 31))


HEROES = dict(
    knight=dict(draw=rowan, name="Rowan", form="Iron Knight", tint=("#ffb02e", "#ffd05a", "#f08a1c"), icons=("shield_bash", "iron_skin"), before=("cape", "body", "calm", "hair", "sword", "shield"), after=("cape", "sword", "body", "helm", "lit", "ridge", "shield")),
    blade=dict(draw=nyx, name="Nyx", form="Duelist", tint=("#3f2a96", "#5d43c4", "#2a1a6c"), icons=("shadowstep", "deadly_precision"), before=("tail", "tie", "body", "narrow", "band", "scarf"), after=("tail", "tie", "body", "eyes", "band", "scarf", "dagL", "dagR")),
    mage=dict(draw=pip, name="Pip", form="Wizard", tint=("#2fb8d0", "#62d8e6", "#1c8fae"), icons=("fireball", "chain_spark"), before=("body", "cast", "fringe", "hat", "staff1"), after=("cape", "body", "proud", "brows", "beard", "mouthP", "stache", "hat", "staff2")))

def cell(svg): l, u, r, d = BOX; return g(svg, l * SC, u * SC, SC), (l + r) * SC, (u + d) * SC
def look(out, only=None):
    q = []
    for n, h in HEROES.items():
        if only and n != only: continue
        a = h["draw"]()
        for ks in (h["before"], h["after"]): q.append(cell(F(R(-250, -230, 500, 380, 0), h["tint"][0]) + "".join(a[k] for k in ks)))
    contact(render(q), 2, 900, 684, out / "_look.png")


# ------------------------------------------------------------------ what the page needs
def uri(im, q=88): b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=5); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
def trimmed(im):
    b = im.getchannel("A").getbbox(); return dict(src=uri(im.crop(b), 92), x=b[0] - BOX[0] * SC, y=b[1] - BOX[1] * SC, w=b[2] - b[0], h=b[3] - b[1])
def blank_popup(shot):
    """the real popup without its texts and pictures; the page writes them again for every hero"""
    im = Image.open(shot).convert("RGB").crop((28, 238, 1052, 1640)); d = ImageDraw.Draw(im); px = im.getpixel
    fill = lambda x0, y0, x1, y1, at: d.rectangle((x0 - 28, y0 - 238, x1 - 28, y1 - 238), fill=px((at[0] - 28, at[1] - 238)))
    fill(86, 395, 994, 784, (540, 420)); fill(100, 820, 980, 945, (60, 1000)); fill(100, 985, 990, 1222, (900, 990)); fill(100, 1296, 990, 1534, (900, 1310)); [im.paste(im.crop((x0 - 28, y0 - 238, x1 - 28, y1 - 238)), (x - 28, y - 238)) for x0, y0, x1, y1, x, y in ((300, 360, 530, 396, 565, 360), (992, 580, 1012, 680, 992, 450))]
    m = Image.new("L", im.size, 0); q = ImageDraw.Draw(m); q.rounded_rectangle((2, 42, 1021, 1399), 30, fill=255); q.rounded_rectangle((152, 2, 871, 111), 26, fill=255); im.putalpha(m); return im

def main(out, field, popup):
    fx = dict(puff=S(cloud(40, 34, 8), "#ffffff", "#8a94b8", 7, (-8, -9), "#d9dff0"), star=S(star(5, 40, 19), GOLD_L, GOLD_D, 8, (-5, -6)), hit=S(star(11, 120, 62), "#fffbe6", None, 0, (0, 0)), spark=F(star(4, 40, 9), "#ffffff"))
    jobs = []; keys = []
    for n, h in HEROES.items():
        for k, s in h["draw"]().items(): jobs.append(cell(s)); keys.append((n, k))
    fk = list(fx); jobs += [(g(fx[k], 260, 260, 2), 520, 520) for k in fk]
    sm = [(g(draw({**heroes.H[f"{n}_f{f}"], "noshadow": 1}, Pose()), 420, 460, 1.75), 840, 560) for n in HEROES for f in (1, 2)]; jobs += sm; jobs.append((g(draw(heroes.H["mage_f2"], Pose()), 150, 230, .72), 300, 270))
    ims = render(jobs, page=3700, workers=3); data = dict(heroes={}, fx={}); it = iter(ims)
    for n, k in keys: data["heroes"].setdefault(n, dict(layers={}))["layers"][k] = trimmed(next(it))
    for k in fk: data["fx"][k] = uri(next(it), 92)
    from_db = (ROOT / "SlotBattlerUnity/SlotBattler/Assets/Scripts/Core/Db.cs").read_text(encoding="utf8"); import re
    def skill(i): m = re.search(r'(Act|Pas|Atk)\("%s", "([^"]+)", (?:([\d.]+)f, )?"([^"]+)"' % i, from_db); return dict(name=m[2], kind={"Act": f"ACTIVE {m[3]}s", "Pas": "PASSIVE", "Atk": "ATTACK"}[m[1]], desc=m[4], icon=uri(Image.open(ART / f"Skills/Field/{i}.png").convert("RGBA")))
    for n, h in HEROES.items():
        a, b = (trim2(next(it)) for _ in range(2)); data["heroes"][n].update(name=h["name"], form=h["form"], tint=h["tint"], old=a, now=b, skills=[skill(i) for i in h["icons"]])
    data["pipField"] = uri(next(it)); data["field"] = uri(Image.open(field).convert("RGB"), 86); data["popup"] = uri(blank_popup(popup), 92)
    snd = ROOT / "SlotBattlerUnity/SlotBattler/Assets/Resources/Audio"; data["snd"] = {k: "data:audio/wav;base64," + base64.b64encode((snd / f"{k}.wav").read_bytes()).decode() for k in ("merge", "level_up", "hit_heavy", "hit_melee", "skill_cast", "explosion", "card_show", "shield", "unlock")}
    font = base64.b64encode((HERE / "font/ToonFont-Black.ttf").read_bytes()).decode()
    html = (HERE / "cutin_lab.html").read_text(encoding="utf8").replace("/*DATA*/null", json.dumps(data)).replace("/*FONT*/", font); (out / "preview.html").write_text(html, encoding="utf8"); print("preview", len(html) // 1024, "KB")
def trim2(im): b = im.getchannel("A").getbbox(); return dict(src=uri(im.crop(b)), w=b[2] - b[0], h=b[3] - b[1])

if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[2] == "look": look(OUT, *sys.argv[3:4])
    else: main(OUT, *sys.argv[2:4])
