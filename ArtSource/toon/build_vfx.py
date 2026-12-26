"""Battle effects (Art/Vfx + vfx.json), projectiles and field marks (Art/Props), the light show of a summon and of an upgrade (Art/Meta).
python build_vfx.py [vfx,props,meta,upgrade] [shard=i/n]   then   python build_vfx.py merge      (shards only draw vfx)

Cartoon rules: a hit is one fat star that pops and falls apart, smoke is a handful of round puffs that squash, everything has an outline.
Cells keep the sizes of the old sheets (16 logical px per tile): name, frames, fps, pivot and radius in vfx.json are what the battle code relies on.
"""
import json, sys
import icons as Q
import weapons as WP
from kit import *
from heroes import PLUS, HEART, SPADE, DIA, flame, wings
from foes import bombi, tnt, pot, rockb, YEL
from rig import Pose

args = sys.argv[1:]; shard = next((tuple(map(int, a[6:].split("/"))) for a in args if a.startswith("shard=")), None); flt = next((a[5:].split(",") for a in args if a.startswith("only=")), None)
part = set(args[0].split(",")) if args and "=" not in args[0] else {"vfx"}
out = lambda t: 1 - (1 - max(0, min(1, t))) ** 3
seg = lambda t, a, b: max(0, min(1, (t - a) / (b - a)))
sin, cos, pi, tau = math.sin, math.cos, math.pi, math.tau
def rnd(seed): return random.Random(seed)
def pol(a, r, q=1): return cos(a) * r, sin(a) * r * q

FIRE = ("#fff6cf", "#ffd23f", "#ff8a2b", "#7a1a0c"); ICE = ("#ffffff", "#b8f4ff", "#55c4ff", "#10407c"); ARC = ("#ffffff", "#ecc8ff", "#b060f0", "#3a1060"); HOLY = ("#ffffff", "#fff3a8", "#ffd23f", "#8a5a10"); WHITE = ("#ffffff", "#fff3b0", "#ffcf3f", "#5a3410")
POIS = ("#f4ffd0", "#c8f06a", "#7bc93a", "#1e5c22"); WATER = ("#ffffff", "#c0ecff", "#4aa8f0", "#10407c"); BONEC = ("#ffffff", "#d8ffe8", "#5ae0a0", "#0f5a3c"); ROCK = ("#fff0d0", "#e8c08a", "#b8804a", "#4a2415"); BLOOD = ("#ffd8d0", "#ff8a7a", "#e8343c", "#5e1016"); GOLDC = ("#ffffff", "#ffe173", "#ffb52e", "#6b3a10"); MOON = ("#ffffff", "#ece4ff", "#a99af0", "#3a2a70"); SMOKE = ("#ffffff", "#fff4e0", "#e4d4c0", "#6e5a4a"); PINK = ("#ffffff", "#ffd1f0", "#ff7ab8", "#7a1a50")


# ------------------------------------------------------------------ pieces
def boom(t, r, c, n=9, seed=1, spin=0, o=2.4):
    """fat star: pops up big, then only its outline breaks away"""
    if t >= .62: return ""
    q = out(t * 3.2); rr = r * q * (1 - .15 * seg(t, .35, .62)); R_ = rnd(seed); hole = seg(t, .26, .6)
    pts = [(cos(i * pi / n + spin) * rr * (R_.uniform(.92, 1.12) if i % 2 == 0 else .62), sin(i * pi / n + spin) * rr * (R_.uniform(.92, 1.12) if i % 2 == 0 else .62)) for i in range(2 * n)]
    s = S(P(*pts), c[2], c[3], o, (0, 0)) + g(F(P(*pts), c[1]), 0, 0, .76) + g(F(P(*pts), c[0]), 0, 0, .48)
    if hole > 0: s = f'<g opacity="{1 - hole:.2f}">{s}</g>'
    return s
def bits(t, r, c, n=8, seed=2, kind="shard", size=5, q=1, t0=.1, grav=0, o=1.8):
    s = ""; R_ = rnd(seed)
    for i in range(n):
        k = seg(t, t0 + R_.uniform(0, .08), R_.uniform(.8, 1)); a = i * tau / n + R_.uniform(-.25, .25); d = r * R_.uniform(.75, 1.1); z = size * R_.uniform(.7, 1.2) * (1 - k ** 2)
        if k <= 0 or z < .5: continue
        x, y = pol(a, d * (.3 + .7 * out(k)), q); y += grav * k * k; col = c[1 + i % 2]
        if kind == "star": s += g(S(star(5, z, z * .48), col, c[3], o, (0, 0)), x, y, 1, 200 * k * (1 if i % 2 else -1))
        elif kind == "dot": s += S(E(x, y, z * .6), col, c[3], o, (0, 0))
        elif kind == "spark": s += g(F(star(4, z * 1.25, z * .36), c[0]), x, y)
        elif kind == "drop": s += g(S(f"M0,{-z * 1.2:.1f} C{z * .8:.1f},{-z * .1:.1f} {z * .8:.1f},{z * .8:.1f} 0,{z * .8:.1f} C{-z * .8:.1f},{z * .8:.1f} {-z * .8:.1f},{-z * .1:.1f} 0,{-z * 1.2:.1f}Z", col, c[3], o, (0, 0)), x, y, 1, math.degrees(a) + 90 if not grav else 0)
        else: s += g(S(P((-z * .45, z * .6), (0, -z * 1.1), (z * .45, z * .6)), col, c[3], o, (0, 0)), x, y, 1, math.degrees(a) + 90)
    return s
def puffs(t, r, c, n=6, seed=3, size=11, q=.8, t0=0, rise=0, o=2.2, pop=2.4):
    s = ""; R_ = rnd(seed); L_ = []
    for i in range(n):
        k = seg(t, t0 + R_.uniform(0, .1), R_.uniform(.82, 1)); a = i * tau / n + R_.uniform(-.3, .3); z = size * R_.uniform(.75, 1.2) * min(1, k * 6) * (1 - seg(k, .3, 1) ** 1.4)
        if z < .7: continue
        x, y = pol(a, r * out(k * pop / 2) * R_.uniform(.7, 1), q); L_.append((y - rise * k, x, z, i))
    for y, x, z, i in sorted(L_): s += S(cloud(z, z * .88, 7, x, y), c[1] if i % 3 else c[0], c[3], o, (-z * .16, -z * .2), c[2])
    return s
def ring(t, r, c, w=7, q=1, o=2.2, t0=0, t1=1, r0=.25):
    k = seg(t, t0, t1)
    if k <= 0 or k >= 1: return ""
    rr = r * (r0 + (1 - r0) * out(k)); ww = w * (1 - k) ** .8; d = E(0, 0, rr, rr * q)
    return L(d, c[3], ww + 2 * o) + L(d, c[1], ww) + (L(d, c[0], ww * .4) if ww > 2 else "")
def disc(r, col, a, q=1): return F(E(0, 0, r, r * q), col, a)
def crescent(r, a0, a1, w, cx=0, cy=0):
    """moon shape along an arc; degrees, 0 = right, clockwise on screen"""
    n = 18; f = lambda i, rr: (cx + cos(math.radians(a0 + (a1 - a0) * i / n)) * rr, cy + sin(math.radians(a0 + (a1 - a0) * i / n)) * rr); return P(*([f(i, r) for i in range(n + 1)] + [f(i, r - w * sin(pi * i / n) ** .8) for i in range(n, -1, -1)]))
def slash(t, r, c, a0=-70, a1=70, w=16, o=2.4):
    k = out(seg(t, 0, .42)); f = seg(t, .4, 1); lo = a0 + (a1 - a0) * f * .75
    if k * (a1 - a0) - (lo - a0) < 5: return ""
    hi = a0 + (a1 - a0) * k; ww = w * (1 - f * .75); return S(crescent(r, lo, hi, ww), c[1], c[3], o, (0, 0)) + F(crescent(r - 1.4, lo + 4, hi - 4, ww * .5), c[0])
def bolt(x0, y0, x1, y1, seed, j=9, n=7):
    R_ = rnd(seed); return [(x0 + (x1 - x0) * i / n + (R_.uniform(-j, j) if 0 < i < n else 0), y0 + (y1 - y0) * i / n) for i in range(n + 1)]
def poly(pts): return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
def zap(pts, c, w=6, o=2.4): return L(poly(pts), c[3], w + 2 * o) + L(poly(pts), c[2], w) + L(poly(pts), c[0], w * .5)
def fl(x, y, h, t, ph, c=FIRE, o=2.2):
    w = 1 + .18 * sin(tau * (t * 2 + ph)); b = 3.2 * sin(tau * (t + ph)); H = h * w; W_ = h * .42
    return g(S(f"M{b:.1f},{-H:.1f} C{W_ * 1.1:.1f},{-H * .45:.1f} {W_:.1f},0 0,0 C{-W_:.1f},0 {-W_ * 1.1:.1f},{-H * .4:.1f} {b:.1f},{-H:.1f}Z", c[2], c[3], o, (0, 0)) + F(f"M{b * .5:.1f},{-H * .62:.1f} C{W_ * .6:.1f},{-H * .25:.1f} {W_ * .55:.1f},-1 0,-1 C{-W_ * .55:.1f},-1 {-W_ * .6:.1f},{-H * .25:.1f} {b * .5:.1f},{-H * .62:.1f}Z", c[1]) + F(E(0, -H * .16, W_ * .28, H * .13), c[0]), x, y)
def crystal(x, y, h, c=ICE, rot=0, o=2.4): w = h * .24; return g(S(P((-w, 0), (-w * 1.05, -h * .62), (0, -h), (w * 1.05, -h * .62), (w, 0)), c[2], c[3], o, (-w * .5, -1), dark(c[2], .8)) + F(P((-w * .55, -2), (-w * .6, -h * .6), (0, -h * .9), (0, -2)), c[1], .85), x, y, 1, rot)
def swirl(t, r, c, n=3, q=1, w=5):
    s = ""
    for i in range(n):
        a = tau * (i / n + t); p = [pol(a + k * .28, r * (.25 + .75 * k / 7), q) for k in range(8)]; s += L(poly(p), c[3], w + 3.4) + L(poly(p), c[1], w)
    return s
def runes(t, r, c, q, n=8, o=2):
    s = L(E(0, 0, r, r * q), c[3], 6.4) + L(E(0, 0, r, r * q), c[1], 2.8) + L(E(0, 0, r * .74, r * .74 * q), c[2], 2)
    return s + "".join(g(S(star(4, r * .13, r * .055), c[0], c[3], o * .7, (0, 0)), *pol(tau * (i / n + t * .25), r * .87, q)) for i in range(n))
def loopup(t, n, w, h, seed, f):
    """n things rising in a loop: f(i, k) draws one at the origin, k 0..1"""
    R_ = rnd(seed); s = ""
    for i in range(n):
        k = (t + i / n) % 1; s += g(f(i, k), R_.uniform(-w, w), -h * k, .4 + .6 * sin(pi * min(1, k * 1.3 + .1)) if k < .8 else max(.05, (1 - k) * 4 * .6))
    return s
def aimed(e, deg):
    """direction, reach inside the cell and turn (0 = down, 90 = right, 180 = up) of a boss effect"""
    a = math.radians(deg); dx, dy = sin(a), cos(a); x0, x1, y0, y1 = e["box"]; m = 4; ts = [(x1 - m) / dx if dx > .01 else 1e9, (y1 - m) / dy if dy > .01 else 1e9, (y0 + m) / dy if dy < -.01 else 1e9]; return min(ts) * .88, -deg


# ------------------------------------------------------------------ every effect: f(t, e) -> svg around the pivot; e: r = damage radius in cell px, box = cell edges
V = {}
def fx(*names):
    def w(f): V.update({n: f for n in names}); return f
    return w
V["hit_spark"] = lambda t, e: boom(t, 17, WHITE, 8, 4) + bits(t, 25, WHITE, 6, 5, "star", 6.5)
V["hit_slash"] = lambda t, e: g(slash(t, 29, WHITE, -150, 20, 15), -4, 4) + bits(t, 26, WHITE, 5, 6, "star", 5.5, t0=.2)
V["crit_hit"] = lambda t, e: boom(t, 29, FIRE, 11, 7) + g(boom(t * .9, 17, WHITE, 8, 9), 0, 0) + bits(t, 38, GOLDC, 9, 8, "star", 8, q=.8)
V["axe_whirl"] = lambda t, e: g("".join(slash(max(0, t - .02 * i), 50 - 9 * i, WHITE, 0 + 180 * i + 420 * t, 150 + 180 * i + 420 * t, 17) for i in range(2)), 0, 0, 1, sy=.62) + bits(t, 46, SMOKE, 7, 3, "dot", 7, .6, .3)
V["explosion_small"] = lambda t, e: g(boom(t, 29, FIRE, 10, 2) + puffs(t, 24, SMOKE, 7, 4, 12, .75, .2, 12) + bits(t, 34, FIRE, 6, 3, "star", 6.5), 0, -18)
V["explosion_big"] = lambda t, e: g(boom(t, 43, FIRE, 13, 12) + puffs(t, 38, SMOKE, 11, 14, 19, .8, .18, 20) + bits(t, 54, FIRE, 9, 13, "star", 9, .85), 0, -42)
V["smoke_poof"] = lambda t, e: puffs(t, 23, SMOKE, 8, 21, 14, .8, 0, 8) + bits(t, 29, WHITE, 5, 22, "star", 5, t0=.15)
V["merge_burst"] = lambda t, e: ring(t, 38, GOLDC, 8, t1=.7) + boom(t, 27, GOLDC, 10, 31) + bits(t, 41, GOLDC, 10, 32, "star", 8)
def beam(t, e, c=ICE):
    """a pillar of light: opens at once, then thins out and is pulled up into the sky. No edge of the cell may cut it: the foot is round and
    stands in the ring on the ground, the head melts into the air"""
    top = e["box"][2] + 3; cl = seg(t, .5, .98) ** 1.5; w = 23 * out(seg(t, -.06, .22)) * (1 + .13 * sin(pi * seg(t, .08, .34))) * (1 - cl); foot = -3 - 44 * cl
    def pillar(k, h, col, a):
        x = w * k; y = foot + (top - foot) * h; H = foot - y; i = "beam" + col.strip("#")      # the same picture under the same id: one page holds all frames
        d = f"M{-x:.1f},{foot:.1f} A{x:.1f},{x * .25:.1f} 0 0 0 {x:.1f},{foot:.1f} L{x * .8:.1f},{y:.1f} H{-x * .8:.1f}Z"
        return f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".3" stop-color="{col}" stop-opacity=".42"/><stop offset=".72" stop-color="{col}"/></linearGradient>' + F(d, f"url(#{i})", a)
    r = 27 * out(seg(t, -.04, .3)) * (1 + .12 * seg(t, .5, 1)); lw = 3 * (1 - seg(t, .55, .92)); s = ""
    def rim(d): return L(d, c[3], lw + 3.6 * min(1, lw)) + L(d, c[1], lw)
    if lw > .15: s += F(E(0, -3, r, r * .23), c[2], .35 * min(1, lw / 2)) + rim(E(0, -3, r, r * .23))
    if w > .5: s += pillar(1, 1, c[2], .6) + pillar(.74, .95, c[1], .85) + pillar(.4, .88, "#ffffff", 1)
    if lw > .15: s += rim(f"M{-r:.1f},-3 A{r:.1f},{r * .23:.1f} 0 0 0 {r:.1f},-3")      # the near half of the ring lies in front of the light
    R_ = rnd(5)
    for i in range(9):
        x = (-1) ** i * R_.uniform(.3, 1) * 25; b = .02 + .055 * i; k = seg(t, b, b + .46); z = sin(pi * k) ** .7 * R_.uniform(.75, 1.15)
        if 0 < k < 1 and z > .15: s += g(S(star(4, 6.4 * z, 2.3 * z), "#fff", c[3], 1.6 * z, (0, 0)), x * (1 - .25 * k), -9 - R_.uniform(52, 78) * k)
    return s
V["summon_beam"] = beam
V["heal"] = lambda t, e: g(ring(t, 17, BONEC, 5, .4), 0, 2) + "".join(g(PLUS, x, -8 - 54 * out(seg(t, d, d + .8)), .34 * sin(pi * seg(t, d, d + .82)) ** .5 + .01) for x, d in ((-11, 0), (10, .1), (0, .2), (-6, .32), (12, .3)) if 0 < seg(t, d, d + .82) < 1)
V["heal_ring"] = lambda t, e: disc(43, "#8dff9a", .22, .44) + runes(t, 43, BONEC, .44) + loopup(t, 6, 34, 44, 7, lambda i, k: g(PLUS, 0, 0, .3))
V["shield_up"] = lambda t, e: g(F(E(0, 0, 26, 29), "#8fdcff", .26) + L(E(0, 0, 26, 29), BLUE_D, 5.4) + L(E(0, 0, 26, 29), "#8fe9ff", 2.4) + L(f"M{-17 + 4 * sin(t * tau):.1f},-10 Q-14,-21 -4,-23", "#fff", 4) + g(F(star(4, 7, 2.4), "#fff"), 15 * cos(t * tau), -14 + 6 * sin(t * tau)), 0, -29)
V["sun_zone"] = lambda t, e: disc(55, "#ffd23f", .3, .5) + g(S(star(12, 56, 47), "#ffcf3f", GOLD_D, 2.6, (0, 0)), 0, 0, 1, 0, sy=.5).replace("scale(1.000 0.500)", f"scale(1 .5) rotate({30 * t:.1f})").replace('fill="#ffcf3f"', 'fill="#ffcf3f" opacity=".5"') + loopup(t, 8, 44, 84, 9, lambda i, k: S(star(4, 7.5, 2.7), "#fff6cf", GOLD_D, 1.8, (0, 0)))
@fx("lightning_strike")
def _(t, e):
    y0 = e["box"][2]; s = ""
    if t < .5: s += zap(bolt(rnd(int(t * 18)).uniform(-14, 14), y0, 0, 0, int(t * 18), 13), (("#fff", "#fff3a8", "#ffe14a", "#6b3a10")), 10 * (1 - t))
    return s + ring(t, 38, HOLY, 7, .38, t0=.05, t1=.6) + g(boom(t, 24, HOLY, 9, 3), 0, -6) + bits(t, 36, HOLY, 8, 4, "spark", 8, .6)
V["ice_burst"] = lambda t, e: ring(t, 54, ICE, 8, .42, t1=.5) + "".join(crystal(x, y, h * out(seg(t, .03 * i, .03 * i + .2)) * (1 - seg(t, .72, .98)) + .01, ICE, x * .55) for i, (x, y, h) in enumerate(((-36, 2, 30), (34, 2, 32), (-18, -4, 48), (19, -4, 46), (0, 4, 60))) if seg(t, .03 * i, .03 * i + .2) > 0 and t < .97) + bits(t, 48, ICE, 8, 8, "shard", 7, .7, .55)
V["ice_lance"] = lambda t, e: g(boom(t, 18, ICE, 9, 3), 0, 0) + bits(t, 58, ICE, 10, 5, "shard", 8, .5)
V["ice_lance_proj"] = lambda t, e: "".join(F(E(-26 - 14 * i, 5 * sin(tau * (t + i / 4)), 7 - 1.2 * i), "#d8f8ff", .8) for i in range(4)) + g(crystal(0, 0, 58, ICE), -18, 0, 1, 90)
V["frost_ground"] = lambda t, e: S(C(*[pol(i * tau / 12, 33 * (1 + .1 * sin(i * 2.6)), .5) for i in range(12)], t=1), "#c8f0ff", ICE[3], 2, (0, -2)) + "".join(g(F(star(4, 5 * abs(sin(pi * (t + i / 5))) + .1, 1.6), "#fff"), *pol(i * 1.26, 20, .5)) for i in range(5)) + crystal(-20, 4, 13) + crystal(18, 7, 11) + crystal(5, -4, 14)
@fx("beam_arcane")
def _(t, e):
    x1 = e["box"][1]; h = 31; top = [(x, -h * (1 + .08 * sin(x * .09 - t * tau))) for x in range(8, int(x1) + 4, 8)]; bot = [(x, h * (1 + .08 * sin(x * .09 + 2 - t * tau))) for x in range(8, int(x1) + 4, 8)]
    d = P((0, 0), *top, *bot[::-1]); s = S(d, ARC[2], ARC[3], 4, (0, 0)) + g(F(d, ARC[1]), 0, 0, 1, sy=.68) + g(F(d, "#fff"), 0, 0, 1, sy=.36)
    return s + "".join(g(S(star(4, 9, 3.2), "#fff", ARC[3], 2, (0, 0)), (i / 6 + t) % 1 * x1, (-1) ** i * (h + 6)) for i in range(6)) + g(boom(.2, 24 + 3 * sin(t * tau), ARC, 9, 4), 4, 0)
V["magic_circle"] = lambda t, e: f'<g opacity="{sin(pi * min(1, t * 1.05 + .02)) ** .4:.2f}">' + g(disc(42, ARC[2], .25, .48) + runes(t * 2, 42, ARC, .48), 0, 0, .5 + .5 * out(t * 4)) + "</g>"
V["poison_cloud"] = lambda t, e: disc(48, POIS[2], .3, .36) + "".join(S(cloud(z * (1 + .1 * sin(tau * (t + i * .3))), z * .8, 7, x + 3 * sin(tau * (t + i * .2)), y), POIS[1], POIS[3], 2.2, (-2, -3), POIS[2]) for i, (x, y, z) in enumerate(((-34, -4, 13), (30, -6, 14), (-14, -13, 15), (12, -13, 15), (0, 0, 16), (-24, 3, 11), (24, 3, 11)))) + loopup(t, 4, 30, 24, 4, lambda i, k: S(E(0, 0, 4), POIS[0], POIS[3], 1.6, (-1, -1)))
@fx("water_wave")
def _(t, e):
    k = out(t * 1.6); a = 1 - seg(t, .7, 1); w = 66 * k; h = 34 * sin(pi * min(1, t * 1.1 + .15));
    if a <= 0: return ""
    pts = [(-w, 3)] + [(-w + 2 * w * i / 10, -h * (.6 + .4 * abs(sin(i * 1.57 + t * 5)))) for i in range(1, 10)] + [(w, 3)]; return f'<g opacity="{a:.2f}">' + S(C(*pts, t=.7), WATER[2], WATER[3], 2.6, (0, 5), WATER[1]) + "".join(S(cloud(7, 6, 6, x, y - 2), "#fff", WATER[3], 1.8, (-1, -1)) for x, y in pts[1:-1:2]) + "</g>" + bits(t, 60, WATER, 9, 5, "drop", 7, .5, grav=8)
@fx("tornado")
def _(t, e):
    s = ""
    for i in range(7): y = -8 - i * 16; w = 11 + i * 4.6; x = 5 * sin(tau * (t + i * .13)); s += S(E(x, y, w, 9.5), "#eaf4ff", "#4a6a9c", 2.4, (-2, -3), "#b0ccec") + L(f"M{x - w * .6:.1f},{y + 1} q{w * .6:.1f},6 {w * 1.1:.1f},0", "#8fb0dc", 2)
    return s + bits((t * 1) % 1, 34, SMOKE, 6, 4, "dot", 6, .4, 0)
V["ground_slam"] = lambda t, e: ring(t, 66, ROCK, 11, .48, t1=.75) + ring(t, 48, ROCK, 6, .48, t0=.1, t1=.8) + "".join(L(poly([pol(a, 12, .5), pol(a + .16, 28 * out(t * 3), .5), pol(a - .05, 50 * out(t * 3), .5)]), ROCK[3], 4.6 * (1 - seg(t, .6, 1)) + .01) for a in [i * tau / 7 + .2 for i in range(7)]) + puffs(t, 54, SMOKE, 9, 5, 12, .5, .05, 6) + bits(t, 48, ROCK, 8, 9, "shard", 8, .5, grav=-6)
V["stun_stars"] = lambda t, e: L(E(0, -14, 21, 6), GOLD_D, 3.4) + L(E(0, -14, 21, 6), "#ffe173", 1.6) + "".join(g(S(star(5, 7.4 + 1.5 * sin(a), 3.5), "#ffe173", GOLD_D, 2, (-1, -1)), cos(a) * 21, -14 + sin(a) * 6, 1, 90 * t) for a in sorted([tau * (t + i / 3) for i in range(3)], key=sin))
V["burn_status"] = lambda t, e: fl(-9, 0, 18, t, 0) + fl(9, -1, 20, t, .4) + fl(0, 2, 27, t, .7) + loopup(t, 3, 11, 40, 3, lambda i, k: S(E(0, 0, 2.8), FIRE[1], FIRE[3], 1.2, (0, 0)))
V["slow_status"] = lambda t, e: L(E(0, -2, 18, 6), ICE[3], 5) + L(E(0, -2, 18, 6), ICE[1], 2.4) + loopup(1 - t, 5, 16, 34, 5, lambda i, k: g(Q.SNOW(), 0, 0, .13))
V["buff_up"] = lambda t, e: loopup(t, 4, 13, 38, 6, lambda i, k: S(P((-7, 2), (0, -7), (7, 2), (7, 8), (0, -1), (-7, 8)), "#ffb52e", GOLD_D, 2, (0, 0))) + L(E(0, 0, 17, 5), GOLD_D, 4.4) + L(E(0, 0, 17, 5), "#ffe173", 2)
V["coin_burst"] = lambda t, e: "".join(g(S(E(0, 0, 8.4), GOLD, GOLD_D, 2.4, (-1.4, -1.8)) + F(star(5, 4.6, 2.2), "#fff3b0"), x * out(t * 1.2), -v * 4 * t * (1 - t) - 2, 1 - .5 * seg(t, .85, 1), 0, sy=max(.2, abs(cos(t * 9 + i)))) for i, (x, v) in enumerate(((-24, 44), (-12, 66), (0, 76), (13, 62), (25, 48), (6, 40)))) + bits(t, 30, GOLDC, 5, 3, "spark", 7, 1, .1, -20)
V["confetti"] = lambda t, e: "".join(g(S(R(-5, -3, 10, 6, 1.5), c, line(c), 1.4, (0, 0)), x + 16 * sin(t * 6 + i), y0 + 150 * t * v, 1, 360 * t * v + i * 40, sy=max(.2, abs(cos(t * 10 + i)))) for i, (x, y0, v, c) in enumerate([(rnd(i).uniform(-150, 150), rnd(i + 99).uniform(-165, -60), rnd(i + 50).uniform(.5, 1), ("#ff5f5a", "#ffd23f", "#5bc93f", "#4aa6f2", "#b05cf0", "#ff9cc8")[i % 6]) for i in range(56)]) if y0 + 150 * t * v < 9)
@fx("star_fall")
def _(t, e):
    if t < .34: k = t / .34; x, y = 60 * (1 - k), -108 * (1 - k); return F(P((x - 5, y - 5), (x + 46, y - 84), (x + 9, y + 5)), "#ffe173", .7) + g(S(star(5, 15, 7), "#ffd23f", GOLD_D, 2.6, (-2, -2)), x, y, 1, 300 * t)
    k = (t - .34) / .66; return ring(k, 50, HOLY, 9, .46, t1=.7) + g(boom(k, 34, HOLY, 11, 5), 0, -12) + bits(k, 50, GOLDC, 9, 6, "star", 9, .75) + puffs(k, 40, SMOKE, 6, 7, 11, .5, .15)
V["boulder"] = lambda t, e: "".join(S(cloud(z, z * .8, 6, -26 - 17 * i - 6 * t, -4), SMOKE[1], SMOKE[3], 1.8, (-1, -1.6)) for i, z in enumerate((9, 7, 5))) + g(S(P(*[pol(i * tau / 9, 21 * (1 + .09 * (-1) ** i)) for i in range(9)]), "#a9b4c8", "#33405a", 3, (-4, -5), inner=F(E(-6, -7, 6, 4), "#dfe8f4") + F(E(7, 5, 4), "#7f8ba6")), 0, -20, 1, 360 * t)
@fx("devour_chomp")
def _(t, e):
    k = out(seg(t, 0, .3)) if t < .35 else 1; gap = 26 * (1 - k) if t < .35 else 0; a = 1 - seg(t, .7, 1)
    if a <= 0: return ""
    jaw = S(C((-26, -20), (0, -30), (26, -20), (27, -2), (-27, -2)), "#e8343c", RED_D, 2.6, (-2, -3)) + "".join(S(P((x - 5.4, -3), (x + 5.4, -3), (x, 10)), "#fff", RED_D, 2, (0, 0)) for x in (-20, -7, 7, 20)); return f'<g opacity="{a:.2f}">' + g(jaw, 0, -gap - 2) + g(jaw, 0, gap + 2, 1, 180) + "</g>" + bits(t, 30, BLOOD, 6, 4, "star", 6.5, t0=.32)
V["dash_trail"] = lambda t, e: f'<g opacity="{1 - t:.2f}">' + "".join(S(P((4 + 60 * t * (i % 2), y - w), (112 - 18 * (i % 3), y), (4 + 60 * t * (i % 2), y + w)), c, "#3a1868", 1.8, (0, 0)) for i, (y, w, c) in enumerate(((-16, 3, "#c98aff"), (-3, 6, "#fff"), (9, 4, "#ecc8ff"), (19, 2.6, "#c98aff")))) + "</g>" + puffs(t, 12, SMOKE, 4, 3, 9, .8)
V["portal"] = lambda t, e: g(S(E(0, 0, 29, 40), "#3a1060", INK, 3, (0, 0)) + g(swirl(-t, 27, ARC, 4, 1, 5), 0, 0, 1, sy=1.38) + L(E(0, 0, 29, 40), ARC[2], 4) + bits(t, 34, ARC, 6, 5, "spark", 6, 1.3, 0), 0, -42)
V["warning_circle"] = lambda t, e: disc(35, "#ff3b3b", .22 + .12 * sin(t * tau), .46) + L(E(0, 0, 34, 15.6), RED_D, 4.4) + L(E(0, 0, 34, 15.6), "#ff6a5a", 2) + T(0, 7, "!", 21, "#fff", sw=4, drop=False)
V["level_up"] = lambda t, e: ring(t, 42, GOLDC, 8, .4, t1=.6) + g(boom(t * .9, 31, GOLDC, 12, 5), 0, -34) + bits(t, 44, GOLDC, 9, 6, "star", 9, .9, .1, -26) + (g(S(Q.arrow_d(16, 40, 36), "#8dff7a", "#1e6b35", 9, (-4, 5)), 0, -36 - 26 * out(t), .44 * sin(pi * min(1, t * 1.25 + .08)) ** .5, 180) if t < .72 else "")
V["claw_swipe"] = lambda t, e: "".join(g(slash(max(0, t - .05 * i), 30, WHITE, -128, -20, 8.5), -8 + 7.5 * i, 14 - 4 * i) for i in range(3))
for n, c, k in (("thorn", POIS, "shard"), ("mire", WATER, "drop"), ("sand", GOLDC, "star"), ("rock", FIRE, "shard"), ("howl", MOON, "spark"), ("band", BLOOD, "star"), ("fort", ICE, "shard")): V[f"mon_{n}_hit"] = lambda t, e, c=c, k=k: boom(t, 16, c, 8, 3) + bits(t, 22, c, 7, 5, k, 6.5)
V["mon_thorn_shroom"] = lambda t, e: disc(58 * out(t * 2), POIS[2], .3 * (1 - t), .46) + ring(t, 60, POIS, 8, .46, t1=.7) + "".join(g(Q.S("M-9,-14 C-10,-28 10,-28 9,-14 L3,-13 V0 H-3 V-13Z", "#e8574a", RED_D, 2.2, (-1.5, -2)), *pol(i * tau / 7, 40, .46), .9 * sin(pi * seg(t, .04 * i, .7 + .04 * i)) ** .5 + .01) for i in range(7) if 0 < seg(t, .04 * i, .7 + .04 * i) < 1) + puffs(t, 46, POIS, 8, 8, 12, .46, .1, 14)
V["mon_thorn_boar"] = lambda t, e: ring(t, 31, ROCK, 7, .5) + g(boom(t, 21, FIRE, 10, 3), 0, -8) + puffs(t, 25, SMOKE, 6, 3, 9, .5)
V["mon_mire_hexer"] = lambda t, e: swirl(-t, 34 * (1 - .5 * t), POIS, 4, 1, 5 * (1 - t) + .4) + boom(t, 25, POIS, 9, 6) + bits(t, 36, ARC, 8, 5, "dot", 7)
V["mon_sand_golem"] = V["mon_rock_geode"] = V["ground_slam"]
V["mon_sand_scorpion"] = lambda t, e: boom(t, 26, POIS, 10, 6) + bits(t, 37, POIS, 9, 5, "drop", 8)
V["mon_rock_foreman"] = lambda t, e: boom(t, 28, GOLDC, 12, 6) + bits(t, 38, FIRE, 10, 5, "spark", 11)
V["mon_howl_werewolf"] = lambda t, e: "".join(g(slash(max(0, t - .04 * i), 46, MOON, -132, -14, 12), -14 + 12 * i, 22 - 6 * i) for i in range(3))
V["mon_band_duelist"] = lambda t, e: slash(t, 36, PINK, -160, 30, 15) + g(slash(max(0, t - .15), 34, PINK, 20, 200, 13), 0, 0) + bits(t, 36, PINK, 6, 4, "star", 6.5, t0=.25)
V["mon_fort_shaman"] = lambda t, e: ring(t, 32, ICE, 7, .45, t1=.6) + "".join(crystal(x, y, h * out(seg(t, .05 * i, .05 * i + .25)) * (1 - seg(t, .75, 1)) + .01, ICE, x * .8) for i, (x, y, h) in enumerate(((-19, 1, 28), (18, 1, 30), (0, 4, 48))) if seg(t, .05 * i, .05 * i + .25) > 0 and t < .98) + bits(t, 30, ICE, 6, 4, "spark", 7)
V["mon_sand_tyrant"] = lambda t, e: ring(t, 43, HOLY, 9, .54) + g(S(star(12, 38 * out(t * 2.4), 26 * out(t * 2.4)), "#ffd23f", GOLD_D, 2.6, (0, 0)), 0, 0, 1, sy=.54).replace("<g ", f'<g opacity="{1 - seg(t, .5, 1):.2f}" ', 1) + bits(t, 42, HOLY, 9, 4, "spark", 9, .54)
V["mon_fort_king"] = lambda t, e: "".join(crystal(x, y, h * out(seg(t, d, d + .25)) * (1 - seg(t, .8, 1)) + .01, ICE, x * .35) for d, x, y, h in sorted(((.0, -8, 10, 18), (.0, 10, 11, 20), (.1, -24, 20, 23), (.1, 0, 22, 27), (.1, 24, 20, 23), (.2, -36, 34, 27), (.2, -13, 37, 31), (.2, 13, 37, 31), (.2, 36, 34, 27)), key=lambda q: q[2]) if seg(t, d, d + .25) > 0 and t < .99)
V["mon_howl_moonfang"] = lambda t, e: "".join(g(slash(max(0, t - .07 * i), 76, MOON, -140, -20, 17), -26 + 22 * i, 26 - 7 * i) for i in range(3)) + bits(t, 58, MOON, 8, 5, "spark", 10, .8, .2)
def feather(c="#7a55c8", st="#150c2c", l=22): return S(f"M{-l},0 C{-l * .4:.1f},{-l * .42:.1f} {l * .5:.1f},{-l * .36:.1f} {l},0 C{l * .5:.1f},{l * .36:.1f} {-l * .4:.1f},{l * .42:.1f} {-l},0Z", c, st, 2.4, (0, -3)) + L(f"M{-l - 4},0 H{l * .6:.1f}", "#d8c8ff", 1.8)
V["mon_band_raven"] = lambda t, e: "".join(g(feather(l=17), x + 12 * sin(t * 5 + i), y - 20 * t, 1 - seg(t, .7, 1) * .9, r + 160 * t) for i, (x, y, r) in enumerate(((-28, 10, 20), (20, 14, 140), (-6, -14, 80), (34, -22, 200), (-32, -28, 300), (4, 18, 30)))) + ring(t, 40, MOON, 5, .5)
def firecone(deg):
    def f(t, e):
        rl, rot = aimed(e, deg); k = (.45, .8, 1, .96, .7, .4)[min(5, int(t * 6))]; fade = 1 if t < .6 else .75; n = 6; s = ""
        for i in range(n, 0, -1):
            q = i / n; z = (6 + 19 * q) * (1 + .12 * sin(t * 25 + i * 2)) * (.6 + .4 * k); y = rl * k * (q * .84); x = 5 * q * sin(t * 30 + i * 1.7); s += S(cloud(z, z * .9, 7, x, y), FIRE[2], FIRE[3], 2.2, (0, 0))
        for i in range(n, 0, -1): q = i / n; z = (4 + 13 * q) * (.6 + .4 * k); s += F(cloud(z, z * .9, 7, 5 * q * sin(t * 30 + i * 1.7), rl * k * q * .8), FIRE[1])
        s += "".join(F(E(3 * sin(i + t * 20), rl * k * i / 7, 3 + i * 1.1), FIRE[0]) for i in range(6)); return f'<g opacity="{fade}">' + g(s, 0, 0, 1, rot) + "</g>"
    return f
def bitecone(deg):
    def f(t, e):
        rl, rot = aimed(e, deg); m = rl * .62; k = out(t * 2.2); gap = 24 * (1 - k); a = 1 - seg(t, .7, 1) * .7
        jaw = S(C((-28, -20), (0, -30), (28, -20), (29, -2), (-29, -2)), "#5cc46a", "#0f3322", 2.8, (-2, -3)) + "".join(S(P((x - 5.4, -3), (x + 5.4, -3), (x, 11)), "#fff", "#0f3322", 2, (0, 0)) for x in (-21, -7, 7, 21)); return f'<g opacity="{a:.2f}">' + g(g(jaw, 0, -gap) + g(jaw, 0, gap, 1, 180), *(sin(math.radians(deg)) * m, cos(math.radians(deg)) * m), min(.92, rl / 62)) + "</g>"
    return f
for d in (0, 30, 60, 90, 120, 150, 180): s_ = f"_{d}" if d else ""; V["mon_rock_cinderjaw" + s_] = firecone(d); V["mon_mire_gnash" + s_] = bitecone(d)
V["shield_bash"] = lambda t, e: slash(t * .9, 58, ("#fff", "#b8dcff", "#4a9af0", BLUE_D), -56, 56, 24, 3) + (slash(t * .9 - .1, 42, ("#fff", "#d8ecff", "#8fc4ff", BLUE_D), -46, 46, 14) if t > .12 else "") + g(bits(t, 26, WHITE, 6, 4, "star", 8), 40, 0)
V["power_aim"] = lambda t, e: f'<g opacity="{.35 + .55 * t:.2f}">' + "".join(F(R(4 + (i * 24 + 40 * t) % 236, -2.4, 14, 4.8, 2.4), "#ffe173") for i in range(10)) + "</g>"
V["power_muzzle"] = lambda t, e: g(boom(t, 32, GOLDC, 9, 4), 14, 0) + g(ring(t, 34, GOLDC, 6), 10, 0, 1, 0, sy=1).replace("scale(1.000 1.000)", "scale(.42 1)") + g(bits(t, 28, GOLDC, 6, 4, "spark", 9), 14, 0)
V["power_hit"] = lambda t, e: ring(t, 45, GOLDC, 9) + boom(t, 40, GOLDC, 12, 4) + bits(t, 46, GOLDC, 8, 5, "star", 10)
def blast(c, k="star", n=11, sm=True): return lambda t, e: disc(e["r"] * out(t * 3), c[2], .28 * (1 - t)) + ring(t, e["r"], c, e["r"] * .2, t1=.7, r0=.35) + boom(t, e["r"] * .82, c, n, 3) + (puffs(t, e["r"] * .8, SMOKE if c is FIRE else c, 8, 5, e["r"] * .28, 1, .18) if sm else "") + bits(t, e["r"] * .96, c, 9, 6, k, e["r"] * .17)
for n, c, k in (("blast_s", FIRE, "star"), ("blast_m", FIRE, "star"), ("blast_l", FIRE, "star"), ("blast_arcane_s", ARC, "spark"), ("blast_arcane", ARC, "spark"), ("blast_bone", BONEC, "shard"), ("blast_holy", HOLY, "spark"), ("mon_rock_blaster", FIRE, "star"), ("mon_band_powder", FIRE, "star"), ("mon_fort_sapper", FIRE, "star"), ("mon_fort_thrower", ROCK, "shard"), ("quake_dust", ROCK, "shard"), ("quake_ice", ICE, "shard")): V[n] = blast(c, k)
V["tide_ring"] = lambda t, e: disc(e["r"] * out(t * 1.6), WATER[2], .3 * (1 - t)) + ring(t, e["r"], WATER, 22, o=3.4) + ring(t, e["r"] * .8, WATER, 12, t0=.12, o=3) + bits(t, e["r"], WATER, 18, 6, "drop", 11)
V["whirlpool"] = lambda t, e: disc(e["r"], WATER[2], .5) + L(E(0, 0, e["r"] - 2), WATER[3], 6) + L(E(0, 0, e["r"] - 2), WATER[1], 3) + swirl(t, e["r"] * .95, WATER, 4, 1, 6) + disc(9, WATER[3], .8)
V["banner_ring"] = lambda t, e: disc(e["r"] * out(t * 1.8), GOLDC[2], .22 * (1 - t)) + ring(t, e["r"], GOLDC, 14, o=3) + bits(t, e["r"] * .9, GOLDC, 12, 4, "star", 12)
V["anchor_spin"] = lambda t, e: disc(e["r"], WATER[2], .18 * (1 - seg(t, .7, 1))) + "".join(slash(min(.42, t + .08), e["r"], WATER, 360 * t - 150 + 180 * i, 360 * t + 180 * i, 22, 3) for i in range(2)) + "".join(g(WP.anchor(), 0, 0, .44, 360 * t + 90 + 180 * i) for i in range(2) if t < .95)
V["mon_howl_banshee"] = lambda t, e: "".join(ring(t, e["r"], MOON, 11, t0=.12 * i, t1=min(1, .7 + .12 * i), o=2.8) for i in range(3)) + bits(t, e["r"] * .9, PINK, 10, 4, "spark", 12)
for n, c, a in (("cut_steel", WHITE, 62), ("cut_bone", BONEC, 62), ("cut_brass", GOLDC, 62), ("cut_anchor", WATER, 66), ("cut_fire", FIRE, 52), ("cut_moon", MOON, 60)): V[n] = lambda t, e, c=c, a=a: slash(t, e["r"], c, -a, a, e["r"] * .36, 3) + g(bits(t, e["r"] * .5, c, 6, 4, "star", e["r"] * .11, t0=.2), e["r"] * .62, 0)
V["poison_status"] = lambda t, e: "".join(S(cloud(9, 7.4, 6, x + 2 * sin(tau * (t + i * .3)), y), POIS[1], POIS[3], 1.9, (-1.4, -2), POIS[2]) for i, (x, y) in enumerate(((-18, -2), (17, -3), (0, 1)))) + loopup(t, 5, 20, 54, 4, lambda i, k: S(E(0, 0, 5), POIS[1], POIS[3], 1.7, (-1, -1.4)) + F(E(-1.4, -1.6, 1.4), "#fff"))
V["bleed_status"] = lambda t, e: loopup(1 - t, 5, 17, 40, 7, lambda i, k: S("M0,-7 C5,-1 5,5 0,5 C-5,5 -5,-1 0,-7Z", BLOOD[2], BLOOD[3], 1.8, (-1, -1.6)))
V["curse_status"] = lambda t, e: L(E(0, -14, 20, 6), "#3a1060", 3.6) + "".join(g(Q.SKULL, cos(a) * 20, -14 + sin(a) * 6, .15 + .025 * sin(a)) for a in sorted([tau * (t + i / 3) for i in range(3)], key=sin)) + loopup(t, 3, 14, 34, 4, lambda i, k: F(star(4, 5, 1.7), "#ecc8ff"))
V["freeze_status"] = lambda t, e: S(P((-29, 2), (-32, -34), (-22, -62), (4, -72), (26, -60), (32, -30), (28, 3), (0, 6)), "#9fe4ff", ICE[3], 2.8, (0, 0)).replace('fill="#9fe4ff"', 'fill="#9fe4ff" opacity=".42"').replace(f'fill="{dark("#9fe4ff", .8, -.012)}"', 'fill="none"') + F(P((-24, -8), (-26, -34), (-18, -54), (-10, -58), (-16, -30), (-14, -6)), "#fff", .7) + g(F(star(4, 8 * abs(sin(pi * t)) + .1, 2.4), "#fff"), 16, -48) + g(F(star(4, 7 * abs(sin(pi * t + 1.6)) + .1, 2.2), "#fff"), -6, -20) + crystal(-24, 6, 17) + crystal(22, 6, 19)

SRC = ROOT / "ArtBackup/pixel_2026-12-26/Art/vfx.json"            # names, timing and pivots come from the first version
def vfx():
    items = json.loads(SRC.read_text(encoding="utf8"))["items"]; lost = [i["key"] for i in items if i["key"] not in V]; assert not lost, lost
    items = [i for n, i in enumerate(items) if (not shard or n % shard[1] == shard[0]) and (not flt or any(f in i["key"] for f in flt))]; cells, meta = [], []
    for it in items:
        w, h, n = it["fw"], it["fh"], it["frames"]; k = 3 if max(w, h) <= 110 else 2; W = -(-w * k // 4) * 4; Hh = -(-h * k // 4) * 4; px, py = it["pivotX"] * w, (1 - it["pivotY"]) * h
        e = dict(r=it.get("radius", 0) * 16 / .6, box=(-px, w - px, -py, h - py))
        for i in range(n):
            t = i / n if it["loop"] else i / max(1, n - 1) * .97 + .015; cells.append((g(V[it["key"]](t, e), px * k, py * k, k), W, Hh))
        meta.append((it, W, Hh, k, w, h))
    ims = render(cells, workers=3 if shard else 5); at = 0; res = []
    for it, W, Hh, k, w, h in meta:
        n = it["frames"]; o, rects = pack(ims[at:at + n]) if it["key"] != "beam_arcane" else strip(ims[at:at + n], W, Hh)
        at += n; save(o, ART / f"Vfx/{it['key']}.png")
        d = dict(it, file=it["key"], cols=1, rows=n, rects=rects, fw=W, fh=Hh, k=k, pivotX=it["pivotX"] * w * k / W, pivotY=1 - (1 - it["pivotY"]) * h * k / Hh); res.append(d)
    if shard: (TMP / f"vfx_{shard[0]}.json").write_text(json.dumps(res))
    else: merge([res])
    print(len(items), "effects,", len(cells), "frames"); return ims, meta
def strip(fr, W, Hh):
    """the beam is stretched to its length: whole cells"""
    cols = 2048 // W; o = Image.new("RGBA", (cols * W, -(-len(fr) // cols) * Hh)); r = []
    for i, f in enumerate(fr): o.paste(f, (i % cols * W, i // cols * Hh)); r += [i % cols * W, i // cols * Hh, W, Hh, 0, 0]
    return o, r
def merge(parts):
    f = ART / "vfx.json"; d = json.loads(f.read_text(encoding="utf8"))["items"]; new = {i["key"]: i for p in parts for i in p}; d = [new.get(i["key"], i) for i in d]; f.write_text(json.dumps({"items": d}), encoding="utf8"); print("vfx.json:", sum("k" in i for i in d), "of", len(d), "redrawn")

# ------------------------------------------------------------------ projectiles: logical px (27 per tile), the tip to the right
def props():
    A = []; Z = 1.3
    def add(n, w, h, s, z=Z): w, h = round(w * z / 4) * 4, round(h * z / 4) * 4; A.append((n, w, h, g(s, w / 2, h / 2, z)))
    def arrow(head=STEEL_L, hs=STEEL_D, fe=RED, shaft="#f0c890", w=26): h = w / 2; return L(f"M{-h + 3},0 H{h - 7}", WOOD_D, 4.6) + L(f"M{-h + 3},0 H{h - 7}", shaft, 2.2) + S(P((h - 10, -4.6), (h - 1, 0), (h - 10, 4.6)), head, hs, 1.9, (0, -1)) + S(P((-h + 1, -4.4), (-h + 7, 0), (-h + 1, 4.4), (-h + 3.6, 0)), fe, line(fe), 1.7, (0, 0))
    add("arrow", 28, 12, arrow()); add("arrow_frost", 28, 12, arrow("#b8f4ff", "#10527c", "#55b8ff")); add("arrow_leaf", 28, 12, arrow("#c8ffa0", GREEN_D, "#5cb544")); add("arrow_thorn", 28, 12, arrow("#9ad64a", GREEN_D, "#6e9440", "#8a5a33")); add("mon_thorn_archer", 28, 12, arrow("#d8ff9a", GREEN_D, "#c7303c")); add("mon_band_crossbow", 28, 12, arrow(fe=PURPLE)); add("bolt", 24, 12, arrow(fe=GOLD, w=22)); add("harpoon", 38, 14, arrow(fe="#f0d8a0", w=36)); add("mon_mire_dartfly", 24, 10, S(P((-10, -2.6), (10, 0), (-10, 2.6)), STEEL_L, STEEL_D, 1.8, (0, -1)) + S(E(-8, 0, 3.4), PURPLE, PURPLE_D, 1.6, (-.6, -.8))); add("stinger", 22, 12, S(P((-8, -4), (10, 0), (-8, 4)), "#9ad64a", GREEN_D, 2, (0, -1.4)))
    for n, w in (("arrow_power", 46), ("arrow_power_mid", 78), ("arrow_power_long", 122)):
        h = w / 2; A.append((n, w, 28, g(F(P((-h + 1, 0), (h - 16, -10), (h - 16, 10)), "#ffb52e", .7) + F(P((-h + 8, 0), (h - 14, -5.5), (h - 14, 5.5)), "#fff3b0", .95) + S(P((h - 22, -9), (h - 1.5, 0), (h - 22, 9), (h - 16, 0)), "#ffe173", GOLD_D, 2.4, (0, -1.6)), w / 2, 14)))
    kn = lambda b=STEEL_L, bs=STEEL_D: S(P((-1, -3.6), (6, -3.2), (11, 0), (6, 3.2), (-1, 3.6)), b, bs, 1.9, (0, -1.2)) + S(R(-3.4, -5, 3.4, 10, 1.4), GOLD, GOLD_D, 1.5, (0, 0)) + S(R(-10.5, -2, 7.4, 4, 1.8), "#8a4b2a", None, 1.6, (0, -.8)); add("knife", 24, 13, kn()); add("knife_venom", 24, 13, kn("#b8f06a", GREEN_D))
    add("bomb", 24, 28, g(bombi(Pose()), 0, 9, .28)); add("mon_band_powder", 24, 28, g(bombi(Pose()), 0, 9, .28)); add("dynamite", 26, 26, g(tnt(Pose()), 3, 9, .25)); add("mon_rock_blaster", 26, 26, g(tnt(Pose()), 3, 9, .25)); rk = g(rockb(Pose()), 0, 7, .22); add("boulder", 24, 22, rk); add("mon_fort_thrower", 34, 28, g(rockb(Pose()), 0, 9, .3)); add("mon_fort_king", 24, 22, g(rockb(Pose()).replace("#9fb0c8", "#8fd4ff"), 0, 7, .22))
    add("card", 18, 22, g(WP.card(HEART), 0, 11, .33)); add("card_royal", 36, 24, g(wings(Pose(), sc=.17, x=4, y=0), 0, 0) + g(WP.card(SPADE, "#fff3b8", GOLD_D), 0, 10, .32)); add("die", 20, 20, g(WP.die(), 0, 0, .3))
    fe = lambda c, st: g(feather(c, st, 11), 0, 0); add("feather", 28, 12, fe("#ffffff", "#5a6690")); add("mon_band_raven", 32, 14, g(feather(l=13), 0, 0)); add("mon_howl_owl", 28, 12, fe("#b8784a", "#3a1e10"))
    ball = lambda c: S("M-15,0 C-10,-3 -8,-2 -4,-6.6 C-1,-9 9,-9 11,0 C9,9 -1,9 -4,6.6 C-8,2 -10,3 -15,0Z", c[2], c[3], 2.2, (0, 0)) + F(E(3, 0, 6.2, 5.6), c[1]) + F(E(4.4, -.6, 3.2, 2.9), c[0])
    for n, c in (("fireball", FIRE), ("orb_arcane", ARC), ("orb_fire", FIRE), ("orb_holy", HOLY), ("orb_ice", ICE), ("orb_poison", POIS), ("orb_sun", GOLDC), ("mon_sand_tyrant", HOLY), ("mon_fort_shaman", ICE), ("mon_mire_hexer", POIS), ("mon_howl_banshee", PINK)): add(n, 34, 22, ball(c), 1.55 if n == "fireball" else 1.2)
    add("skull_bolt", 34, 24, ball(BONEC) + g(Q.SKULL, 4, 0, .17)); add("pot", 20, 24, g(pot(False), 0, 3, .27)); add("mon_sand_mummy", 22, 28, g(pot(), 0, 5, .27)); add("shell", 18, 12, S("M-7,-4 H1 Q8,-3.6 8,0 Q8,3.6 1,4 H-7Z", GOLD, GOLD_D, 2, (0, -1.4)) + F(R(-7, -4, 3, 8, 0), "#c97b18")); add("spark", 14, 14, S(star(4, 6.4, 2.3), "#fff6cf", GOLD_D, 1.4, (0, 0)))
    for i, c in enumerate(("#c8794a", "#a9bad6", "#ffb52e", "#a98aff")):
        A += [(d + f"lv_{i + 1}", 28, 16, F(R(0, 0, 28, 16, 7), INK) + F(R(1.6, 1.6, 24.8, 12.8, 5.6), c) + F(R(3.2, 3, 21.6, 9.8, 4.4), "#272c55")) for d in ("", "Field/")]
    for d in range(10): A.append((f"num_{d}", 8, 12, T(4, 9.8, str(d), 10.6, "#fff", sw=0, drop=False)))
    A.append(("shadow", 28, 12, F(E(14, 6, 13.4, 5.6), "#1d2a38"))); A.append(("white", 4, 4, F(R(-1, -1, 6, 6, 0), "#fff")))
    A.append(("telegraph_circle", 128, 128, F(E(64, 64, 62), "#fff", .42) + F(E(64, 64, 45), "#fff", .16) + L(E(64, 64, 61.5), "#fff", 3.6) + L(E(64, 64, 45), "#fff", 1.6, .7))); a = math.radians(30); A.append(("telegraph_cone", 128, 128, F(f"M0,64 L{116 * cos(a):.1f},{64 - 116 * sin(a):.1f} A116,116 0 0 1 {116 * cos(a):.1f},{64 + 116 * sin(a):.1f}Z", "#fff", .5) + L(f"M3,64 L{115 * cos(a):.1f},{64 - 115 * sin(a):.1f} A115,115 0 0 1 {115 * cos(a):.1f},{64 + 115 * sin(a):.1f}Z", "#fff", 3.2)))
    A.append(("training_dummy", 48, 48, g(S(R(-34, -8, 68, 14, 5), WOOD, WOOD_D, 7) + S(R(-6, -50, 12, 46, 4), WOOD, WOOD_D, 7) + S(R(-66, -84, 132, 15, 6), WOOD, WOOD_D, 7) + S(C((0, -106), (38, -90), (40, -50), (22, -32), (-22, -32), (-40, -50), (-38, -90)), "#e8c48a", CREAM_D, 8) + S(E(0, -66, 22), "#fff", RED_D, 7, (0, 0)) + F(E(0, -66, 12), RED) + S(E(0, -122, 27), "#e8c48a", CREAM_D, 8) + L("M-13,-128 l8,8 M-5,-128 l-8,8 M5,-128 l8,8 M13,-128 l-8,8", CREAM_D, 5), 24, 46, .3)))
    ims = render([(g(s, 0, 0, K), w * K, h * K) for _, w, h, s in A])
    for (n, *_r), im in zip(A, ims): save(pad4(im), ART / f"Props/{n}.png")
    print(len(A), "props"); return ims, [a[0] for a in A]

# ------------------------------------------------------------------ the light show of a summon
def meta():
    old = {s["name"]: s for s in json.loads((SRC.parent / "meta_art.json").read_text())["sheets"]}; sheets = json.loads((TMP / "meta_ui.json").read_text()) if (TMP / "meta_ui.json").exists() else [s for s in json.loads((ART / "meta_art.json").read_text())["sheets"] if s["name"].startswith("s/") or s["name"] == "machine"]; cells, todo = [], []
    ramp = dict(blue=("#ffffff", "#b8ecff", "#3f8ce8", "#0b1a3c"), purple=("#ffffff", "#ecccff", "#a056ea", "#1c0f38"), gold=("#ffffff", "#fff1b8", "#f2b23a", "#3a1c08"))
    def circle(c):
        def f(t):
            a = sin(pi * min(1, t * 1.02 + .01)) ** .35; return f'<g opacity="{a:.2f}">' + g(disc(96, c[2], .3, .27) + runes(t * 3, 96, c, .27, 10) + ring((t * 3) % 1, 104, c, 6, .27) + "".join(g(S(star(4, 9, 3.2), c[1], c[3], 1.6, (0, 0)), *pol(tau * (i / 5 - t * 1.5), 62, .27)) for i in range(5)), 0, 0, .4 + .6 * out(t * 5)) + "</g>"
        return f
    def firework(t):
        cs = ("#ff5f5a", "#ffd23f", "#5be07a", "#4ac4ff", "#ff9cc8");
        if t < .16: return F(P((-2, 90), (0, 90 - 90 * t / .16), (2, 90)), "#ffe173")
        k = (t - .16) / .84; s = ""
        for i in range(20): a = i * tau / 20; r0, r1 = 74 * out(k * 1.3) * .62, 74 * out(k * 1.3); y = 26 * k * k; s += L(f"M{cos(a) * r0:.1f},{sin(a) * r0 + y:.1f} L{cos(a) * r1:.1f},{sin(a) * r1 + y:.1f}", cs[i % 5], 4.4 * (1 - k) + .1) + g(F(star(4, 7 * (1 - k) + .1, 2.4 * (1 - k) + .05), "#fff"), cos(a) * r1, sin(a) * r1 + y)
        return s
    def pillar(t):
        w = 46 * sin(pi * min(1, t * 1.05 + .04)) ** .5; return F(P((-w * 1.5, 100), (-w, -104), (w, -104), (w * 1.5, 100)), "#ffb52e", .35) + F(P((-w, 100), (-w * .7, -104), (w * .7, -104), (w, 100)), "#ffe173", .5) + F(P((-w * .5, 100), (-w * .35, -104), (w * .35, -104), (w * .5, 100)), "#fff", .8) + "".join(F(star(4, 6, 2, cx=rnd(i).uniform(-w, w), cy=100 - 200 * ((t * 2 + i / 9) % 1)), "#fff") for i in range(9))
    spec = [("summon_circle_" + n, circle(c), 220, 84, 110, 42, 24, 24, 2) for n, c in ramp.items()] + [("jackpot_firework", firework, 180, 200, 90, 90, 22, 18, 2), ("jackpot_pillar", pillar, 160, 208, 80, 104, 24, 16, 2)]
    for n, f, w, h, px, py, cnt, _, k in spec:
        o = old[n]; full = len(o["frames"]); cnt = full // 2; o = dict(o, fps=o["fps"] * cnt / full); at = len(cells); cells += [(g(f(i / cnt), px * k, py * k, k), w * k, h * k) for i in range(cnt)]; todo.append((n, o, w, h, px, py, cnt, k, at))
    ims = render(cells)
    for n, o, w, h, px, py, cnt, k, at in todo:
        cols = max(1, 2040 // (w * k)); im = Image.new("RGBA", (cols * w * k, -(-cnt // cols) * h * k))
        for i in range(cnt): im.paste(ims[at + i], (i % cols * w * k, i // cols * h * k))
        save(pad4(im), ART / f"Meta/{n}.png"); fit = min(1, 1); sheets.append(dict(name=n, file=n, fw=w, fh=h, fps=o["fps"], loop=o["loop"], px=px, py=py if n != "jackpot_pillar" else 204, k=k, frames=[dict(x=i % cols * w, y=i // cols * h, w=w, h=h, ox=0, oy=0) for i in range(cnt)])); print(n, "was", o["fw"], o["fh"], o["px"], o["py"], o["fps"], cnt)
    (ART / "meta_art.json").write_text(json.dumps({"sheets": sheets}), encoding="utf8"); upgrade()

# ------------------------------------------------------------------ rank up and star up of a hero (UpgradeFx.cs turns, scales and squashes these)
def upgrade():
    k = 4; W, H = 256, 224
    def fat(c, hi, st, r=25):
        """a star with round tips: the outline and the colour are both widened by a round stroke"""
        d = star(5, r, r * .56, cy=2); inner = F(star(5, r * .62, r * .36, cy=0), hi, .55)
        return L(d, st, 13) + L(d, dark(c, .78), 7) + F(d, dark(c, .78)) + g(L(d, c, 5) + F(d, c), -1.1, -1.5, .95) + g(inner, -.6, -.8) + L(f"M{-r * .5:.1f},{-r * .3:.1f} L{-r * .16:.1f},{-r * .36:.1f}", "#fff", 3.4, .95) + F(E(r * .06, -r * .56, 1.9, 2.6), "#fff", .95)
    def burst(c, n=13, r=60, seed=5):
        R_ = rnd(seed); pts = [(cos(i * pi / n) * q, sin(i * pi / n) * q) for i in range(2 * n) for q in (r * (R_.uniform(.84, 1) if i % 2 == 0 else .62),)]; d = P(*pts)
        return L(d, c[3], 5) + F(d, c[2]) + g(F(d, c[1]), 0, 0, .8) + g(F(d, c[0]), 0, 0, .56)
    arrow = lambda c, hi, st: (lambda d: L(d, st, 8.4) + L(d, dark(c, .76), 3.6) + F(d, dark(c, .76)) + g(L(d, c, 2.6) + F(d, c), -.6, -1.2, .95) + L("M-7,-4 L-1,-10.4", hi, 2.6))(P((0, -14), (13, 0), (6, 0), (6, 13), (-6, 13), (-6, 0), (-13, 0)))
    twinkle = lambda c, st: (lambda d: L(d, st, 4.6) + L(d, c, 1.6) + F(d, c) + F(star(4, 4.6, 1.9), "#fff"))(star(4, 9, 3.2))
    LEAF = ("#ffffff", "#c9ff8a", "#5fd045", "#14432b")
    A = [("burst_gold", 0, 0, 128, 128, burst(("#ffffff", "#ffe173", "#ff9b2e", "#6b2410"))), ("burst_green", 128, 0, 128, 128, burst(LEAF, 13, 60, 8)),
         ("star_silver", 0, 128, 72, 72, fat("#dbe5f4", "#ffffff", "#3c4768")), ("star_gold", 72, 128, 72, 72, fat("#ffc93a", "#fff0a0", "#6b3a10")), ("star_plat", 144, 128, 72, 72, fat("#6fdcff", "#d8f8ff", "#10437c")),
         ("arrow", 216, 128, 40, 44, arrow("#6fe04e", "#f0ffd0", "#14432b")), ("spark_gold", 0, 200, 24, 24, twinkle("#ffe173", "#7a3a10")), ("spark_green", 24, 200, 24, 24, twinkle("#b8ff7a", "#14532b"))]
    im = Image.new("RGBA", (W * k, H * k))
    for (n, x, y, w, h, s), pic in zip(A, render([(g(s, w * k / 2, h * k / 2, k), w * k, h * k) for _, _x, _y, w, h, s in A])): im.paste(pic, (x * k, y * k))
    save(pad4(im), ART / "Meta/upgrade.png"); f = ART / "meta_art.json"
    sheets = [s for s in json.loads(f.read_text(encoding="utf8"))["sheets"] if not s["name"].startswith("up/")]
    sheets += [dict(name="up/" + n, file="upgrade", fw=w, fh=h, fps=0, loop=False, px=w // 2, py=h // 2, k=k, frames=[dict(x=x, y=y, w=w, h=h, ox=0, oy=0)]) for n, x, y, w, h, _ in A]
    f.write_text(json.dumps({"sheets": sheets}), encoding="utf8"); print("upgrade:", len(A), "pictures"); return im

if "merge" in args: fs = sorted(TMP.glob("vfx_*.json")); merge([json.loads(f.read_text()) for f in fs]); [f.unlink() for f in fs]
else:
    if "props" in part: ims, names = props(); (contact(ims, 12, 150, 100, args[-1], (120, 170, 100), names) if args[-1].endswith(".png") else 0)
    if "meta" in part: meta()
    elif "upgrade" in part: upgrade()
    if "vfx" in part:
        ims, m = vfx()
        if args[-1].endswith(".png"):
            pick, names, at = [], [], 0
            for it, *_r in m: n = it["frames"]; pick += [ims[at + int(n * q)] for q in (.08, .25, .45, .7)]; names += [it["key"], "", "", ""]; at += n
            contact(pick, 16, 116, 104, args[-1], (120, 170, 100), names)
