"""python herofix_lab.py OUTDIR [filter]
Takes for the fixes of the hero review of 2026-12-29 (Concept/HeroReview_v01) that the user did NOT pick: Fern, Mira, Nyx form 2, Pip form 1. The picked ones are in heroes.py, pip_art.py and bo.py.
Nothing imports this file, build_units.py draws heroes.py.
FIX holds only the keys that change against heroes.H; new(name) is the whole unit. OUTDIR gets old_<name>.png and new_<name>.png (same scale, same origin) and
clips_<name>.png (attack and walk of the new take, to see that the grip holds).
"""
import pathlib, sys
import bo, fern, heroes, nyx, nyx_battle, pip_art, rig
from kit import *
from weapons import *
from rig import Pose, draw, replace, egg, cloth, hand

H, FIX = heroes.H, {}
def new(n): return {**H[n], **FIX.get(n, {})}


# ------------------------------------------------------------------ what several heroes share
def band(w, y, h, sag, col, st, sw=8, off=(0, -7), inner=""):
    """a rim that goes around the head, seen from a little above: its middle hangs lower than its ends"""
    a = y - h / 2 - sag * .6; b = a + h
    return S(f"M{-w + 4},{a:.1f} Q0,{a + 2 * sag:.1f} {w - 4},{a:.1f} Q{w + 3},{(a + b) / 2:.1f} {w - 2},{b:.1f} Q0,{b + 2 * sag:.1f} {-w + 2},{b:.1f} Q{-w - 3},{(a + b) / 2:.1f} {-w + 4},{a:.1f}Z", col, st, sw, off, inner=inner)


# ------------------------------------------------------------------ MIRA: no light drawn into the sprite; it comes with the spell only
def staff_(core, sc=1, n=110): return lambda p: staff(g((glow(0, 0, 60, "#fff3a8") if p.smear else "") + core + (heroes.burst_c("#fff6c8") if p.smear else ""), 0, 0, sc), n=n, wood=GOLD, st=GOLD_D, straight=True)
def plus(p): return "" if p.back else g(heroes.PLUS, -20, -46 - 4 * math.sin(p.t * 6.28), .95 + .08 * math.sin(p.t * 6.28), -8)
def mitre(p): return S("M-42,-118 C-56,-156 -24,-190 2,-214 C28,-190 60,-156 46,-118Z", "#f6f8ff", "#2d3050", 8, shade="#cfd8f0") + S(P((-6, -196), (10, -196), (10, -174), (28, -174), (28, -158), (10, -158), (10, -128), (-6, -128), (-6, -158), (-24, -158), (-24, -174), (-6, -174)), GOLD, GOLD_D, 5) + g(band(53, -120, 18, 11, GOLD, GOLD_D, 7, (0, -5)), 2, 0)
ring = lambda r: L(E(0, 0, r), GOLD_D, 15) + L(E(0, 0, r), GOLD, 7)
gem = S(E(0, 0, 18), "#8fe9ff", "#10527c", 7, (-6, -7)) + F(E(-6, -6, 5), "#fff")
FIX["heal_f1"] = dict(R=staff_(sun()), L=plus)
FIX["heal_f2"] = dict(R=staff_(F(E(0, 0, 32), "#fff3c4") + ring(32) + gem), L=plus, hat=mitre)
FIX["heal_f3"] = dict(R=staff_(sun(44, 8, "#ff9b3d", "#7c2d0c"), 1.06), L=plus, body=lambda p: egg(SKIN, cloth(-56, "#fff6e6", GOLD, GOLD)) + heroes.fringe("#ffb545", "#7c3a0c") + heroes.sweet(p, -80))
FIX["heal_f4"] = dict(R=staff_(F(E(0, 0, 36), "#2a78a8") + ring(36) + S(star(4, 30, 11), "#d8f8ff", "#10527c", 6, (-3, -4)), 1, 92), Rat=(90, -44), Rrot=13, L=plus, hat=lambda p: heroes.halo(-178 - 3 * p.wing, 38))


# ------------------------------------------------------------------ PIP: form 1 without the sparks at his staff
def without(f, *parts):
    def h(p):
        s = f(p)
        for a in parts: assert a in s, a[:60]; s = s.replace(a, "")
        return s
    return h
FIX["mage_f1"] = dict(R=lambda p: pip_art.moonstaff(p, 3.6) + heroes.pip_palm(1))


# ------------------------------------------------------------------ FERN: one hand on the grip, the other one on the string
GRIP = 34          # from the old hand (on the arrow) to the grip, in units of the bow
def bow(p, n, col=SKIN):
    """fern.bow with the origin on the grip; the hand on the string belongs to the drawing, it draws and lets go with it"""
    if p.back: return fern.bow(p, n)
    q = replace(p) if p.clip in ("attack", "power") else p
    i = int(p.t * 6 + .01); pull = ({0: 40, 1: 46}.get(i, 4) if p.clip == "attack" else (38 + 14 * p.t if p.t < .8 else 2) if p.clip == "power" else 26)
    if p.clip in ("attack", "power"): s = fern.bow(q, n)
    else:          # at rest the string is half drawn: the pull of the drawing is 14, so it is stretched here
        s = fern.bow(p, n); a, b = ("M2," if n != 3 else "M4,"), f" L{-14},0 L"; assert b in s; s = s.replace(b, f" L{-pull},0 L", 1); s = s.replace("M-14,0 L62.0,0", f"M{-pull},0 L62.0,0").replace("M-14,1.8 L62.0,1.8", f"M{-pull},1.8 L62.0,1.8")
    back = {2: 30, 3: 24, 4: 8}.get(i, 0) if p.clip == "attack" else 30 if p.clip == "power" and p.t >= .8 else 0          # he let go: the hand flies back
    return g(s + g(hand(col, 15 / .88), -pull - back - 2, -back * .3), -GRIP, 0)
def two_hands(n, x, y, rot, **k):
    c = H[f"bow_f{n}"]["hc"]; u = H[f"bow_f{n}"]
    FIX[f"bow_f{n}"] = dict(R=lambda p: bow(p, n, c), Rat=(x, y), Rrot=rot, Ratback=u["Rat"], Lnohand=True, L=lambda p: hand(c) if p.back else "", **k)
two_hands(1, 92, -48, -2)
two_hands(2, 92, -48, -2)
def leaves(p):
    """wings4 with one vein in the large leaves and none in the small ones"""
    st = "#1a5c38"; e = "M210,448 C350,440 520,510 660,690 M640,884 C420,880 195,720 210,448"
    up = fern.piece("M210,448 C350,440 520,510 660,690 L640,884 C420,880 195,720 210,448Z", "#8ee476", [("M200,440 C220,640 340,800 640,850 V900 H200Z", "#72c95c")], st, 34) + L("M262,496 L400,600 L600,770", "#4fb154", 20) + L(e, st, 34)
    lo = fern.piece("M293,1028 C350,930 470,880 620,880 L640,1066 C480,1090 370,1080 293,1028Z", "#57c99e", [("M290,1030 C400,1060 520,1050 640,1020 V1100 H290Z", "#40a884")], fern.MIO, 34)
    f = 1 - p.wing; return fern.both(around(fern.lay(4, lo), -44, -66, 6 * f) + around(fern.lay(4, up), -44, -96, -9 * f))
def antlers4(p): return around(fern.both(fern.lay(4, fern.antler() + fern.blossom(450, 322, 84))), 0, -118, -p.lag * .55 - 1.4)
two_hands(3, 96, -50, -2)
two_hands(4, 96, -51, -2, hat=antlers4, behind=lambda p: "" if p.back else leaves(p) + fern.ears4(), cape=leaves,
          body=without(fern.form4, fern.flower(650, 678, 44, a=-80), fern.flower(1097, 687, 44, a=-100), fern.flower(526, 848, 31, sw=11), fern.flower(1216, 859, 31, sw=11)))


# ------------------------------------------------------------------ NYX: form 2 is the Duelist, so she fights with two blades
FIX["blade_f2"] = dict(L=lambda p: g(nyx.dagger(), 0, 0, 1.12, 0, True), Lrot=-32)


# ------------------------------------------------------------------ pictures
if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); flt = sys.argv[2].split(",") if len(sys.argv) > 2 else [""]
    names = [n for n in H if any(f in n for f in flt)]; K_ = 2.1; W, D = 1080, 690; cells, keys = [], []
    for n in names:
        for tag, u in (("old", H[n]), ("new", new(n))):
            if tag == "new" and n not in FIX: continue
            p = replace(rig.idle(u)[0]); cells.append((g(draw({**u, "noshadow": 1}, p), 435, 588, K_), W, D)); keys.append((tag, n))
    for n in names:
        if n in FIX:
            for i, p in enumerate(rig.idle(new(n))[5:] + rig.walk(new(n))[2:7:4] + rig.attack(new(n))): cells.append((g(draw(new(n), p), 150, 230, 1), 340, 265)); keys.append((f"c{i}", n))
    ims = render(cells); clips = {}
    for (tag, n), im in zip(keys, ims):
        if tag[0] == "c": clips.setdefault(n, []).append(im)
        else:
            b = im.getchannel("A").getbbox(); ok = b[0] > 0 and b[1] > 0 and b[2] < W and b[3] < D; print("" if ok else f"CUT {tag} {n} {b}", end=" "); im.save(out / f"{tag}_{n}.png")
    for n, c in clips.items(): contact(c, len(c), 340, 265, out / f"clips_{n}.png")
    print(len(names), "forms,", len([n for n in names if n in FIX]), "changed")
