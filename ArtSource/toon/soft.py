"""The soft look of the battle effects (since 2026-12-30). `build_vfx.py` renders them, this file only holds the shapes.

Learned by watching how the effects of Garden Rushers move. None of their files, pictures or colours are used, everything here is drawn by this script:
- light, smoke and fire have NO outline: flat colour and a soft rim. Only things have one (coins, stones, skulls)
- a blow starts at its full size: a white flash, then long uneven needles that let go of the middle
- smoke is a few big lumps that burn through their colours: white, peach, orange, red brown
- plain hits are small and gone after a quarter of a second
SOFT[key] = f(t, e) -> svg around the pivot, like everything in build_vfx.V; TIME[key]: frames and fps that differ from the old sheet.
"""
from kit import *
import icons as Q

sin, cos, pi, tau = math.sin, math.cos, math.pi, math.tau
out = lambda t: 1 - (1 - max(0, min(1, t))) ** 3
seg = lambda t, a, b: max(0, min(1, (t - a) / (b - a)))
def rnd(seed): return random.Random(seed)
def pol(a, r, q=1): return cos(a) * r, sin(a) * r * q
def _id(k, v): return k + "%08x" % (zlib.crc32(repr(v).encode()) & 0xffffffff)      # the same picture under the same id, one page holds all frames
def _stops(col, stops): return "".join(f'<stop offset="{o}" stop-color="{col}" stop-opacity="{a:.3f}"/>' for o, a in stops)
def fade_to(col, x0, y0, x1, y1, stops):
    """a gradient of one colour"""
    i = _id("g", (col, round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), stops)); return f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}">' + _stops(col, stops) + "</linearGradient>", f"url(#{i})"
def halo_of(col, r, stops):
    """the same from the middle outwards"""
    i = _id("r", (col, round(r, 1), stops)); return f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{max(r, .1):.1f}">' + _stops(col, stops) + "</radialGradient>", f"url(#{i})"
def loopup(t, n, w, h, seed, f):
    """n things rising in a loop: f(i, k) draws one at the origin, k 0..1"""
    R_ = rnd(seed); s = ""
    for i in range(n):
        k = (t + i / n) % 1; s += g(f(i, k), R_.uniform(-w, w), -h * k, .4 + .6 * sin(pi * min(1, k * 1.3 + .1)) if k < .8 else max(.05, (1 - k) * 4 * .6))
    return s

# ------------------------------------------------------------------ colours: (core, light, full, deep) of an element, and what its smoke turns into
FIRE = ("#ffffff", "#ffe45c", "#ff9420", "#e2451c"); GOLDC = ("#ffffff", "#ffe978", "#ffb81f", "#e07a12"); HOLY = ("#ffffff", "#fff3a0", "#ffcf2e", "#e8941a"); WHITE = ("#ffffff", "#fff0b8", "#ff9f3a", "#e8662a")
ICE = ("#ffffff", "#c4f5ff", "#4cc4ff", "#2478dc"); WATER = ("#ffffff", "#bdeeff", "#38a6f5", "#1c62c4"); ARC = ("#ffffff", "#eec4ff", "#b65cff", "#6d2ccc"); MOON = ("#ffffff", "#e8e0ff", "#a293ff", "#5a48c8"); PINKC = ("#ffffff", "#ffd0e8", "#ff6fb4", "#c42a7c")
POIS = ("#ffffff", "#e2ff7a", "#86dc34", "#2f9440"); BONEC = ("#ffffff", "#ccffe4", "#48dc9c", "#168a64"); ROCK = ("#fffaf0", "#f6d9a6", "#d49a58", "#96602f"); BLOOD = ("#ffffff", "#ffc2b4", "#ff4b4b", "#b01c30"); GEODE = ("#ffffff", "#e6c4ff", "#a95cf0", "#5f2a9c"); HEALC = ("#ffffff", "#d8ffc0", "#5fdc5a", "#1f9a4c")
HEAT = ("#ffffff", "#fff3dc", "#ffd596", "#ffa347", "#f56a2e", "#c0422c", "#7c2e24"); GREY = ("#ffffff", "#ffffff", "#fbf5ea", "#ece2d2", "#d6cabb"); DUST = ("#fffaf0", "#f7e6c4", "#e2c394", "#c49c6a", "#a37a4e")
SMOKE = {FIRE: HEAT, WHITE: HEAT, GOLDC: ("#ffffff", "#fff6cc", "#ffe37a", "#ffc23c", "#ee9226"), HOLY: ("#ffffff", "#fff9d4", "#ffec94", "#ffd048", "#f0a42c"), ICE: ("#ffffff", "#e6faff", "#aee8ff", "#66c4fa", "#3488dc"), WATER: ("#ffffff", "#e0f6ff", "#9fdcff", "#54b2f5", "#2a74cc"), ARC: ("#ffffff", "#f7e8ff", "#dfaeff", "#b56cf5", "#7c3ccc", "#4c2488"),
         MOON: ("#ffffff", "#f1ecff", "#ccc0ff", "#9a8af0", "#6452c0"), PINKC: ("#ffffff", "#ffe6f2", "#ffb0d4", "#f56cae", "#b83a80"), POIS: ("#ffffff", "#f2ffb4", "#c0f04c", "#74cc38", "#349444", "#1f6438"), BONEC: ("#ffffff", "#e0fff0", "#92f2c4", "#44cc94", "#20886a"), ROCK: DUST, BLOOD: ("#ffffff", "#ffd8ce", "#ff8a7c", "#e84044", "#94202e"), GEODE: ("#ffffff", "#f1e0ff", "#cd9cff", "#9458dc", "#5c3098")}
SHADE = ("#f4ecff", "#cdb6f4", "#9a78d8", "#6844a8", "#40286c")
def ramp(cols, k): k = max(0, min(.9999, k)) * (len(cols) - 1); i = int(k); return mix(cols[i], cols[i + 1], k - i)

# ------------------------------------------------------------------ pieces
def aura(r, col, a=.6, q=1, x=0, y=0): h, url = halo_of(col, r, ((0, a), (.45, a * .55), (1, 0))); return g(h + F(E(0, 0, r), url), x, y, 1, sy=q)
def flash(t, r, c, end=.2, q=1, tilt=0):
    """the first picture of a blow: white and as big as the whole thing, then it closes"""
    k = t / end
    if k >= 1: return ""
    rr = r * (1 - .5 * k ** 1.4); a = .92 * (1 - seg(k, .5, 1)); h, url = halo_of(c[1], rr * 1.16, ((0, a), (.84, a), (1, 0))); return g(h + F(E(0, 0, rr * 1.16), url) + F(E(0, 0, rr * .9), c[0], a), 0, 0, 1, tilt, sy=q)
def lens(l, w, m=.5): return f"M0,0 Q{l * m:.1f},{w:.1f} {l:.1f},0 Q{l * m:.1f},{-w:.1f} 0,0Z"
def needles(t, r, c, n=9, seed=3, w=.12, grow=.2, gone=.62, q=1):
    """long and short spikes. They grow out of the middle, let go of it and thin out"""
    R_ = rnd(seed); o = out(t / grow * .8 + .2); f = seg(t, grow * .6, gone); s = ["", ""]
    if f >= 1: return ""
    for i in range(n):
        a = tau * (i + R_.uniform(-.3, .3)) / n; far = r * (1 if i % 2 else R_.uniform(.58, .8)) * o; near = far * f ** 1.1 * .92; z = r * w * R_.uniform(.8, 1.35) * (1 - f) ** .8
        for j, (k, b) in enumerate(((1, 1), (.62, .8))): x, y = pol(a, near, q); s[j] += g(F(lens((far - near) * b, 2 * z * k, .22), c[2 - j]), x, y, 1, math.degrees(math.atan2(sin(a) * q, cos(a))))
    return s[0] + s[1]
def spiky(r, n, seed, dip=.56, turn=0):
    """a star with thin sides that bend inwards, no two points the same"""
    R_ = rnd(seed); d = ""; p = [(turn + tau * i / n + R_.uniform(-.1, .1), r * R_.uniform(.78, 1.12)) for i in range(n)]
    for i in range(n):
        (a, l), (b, m) = p[i], p[(i + 1) % n]; b += tau if b < a else 0; x, y = pol(a, l); v = pol((a + b) / 2, r * dip); u = pol(a + (b - a) * .3, r * dip * 1.04); w = pol(b - (b - a) * .3, r * dip * 1.04); z = pol(b, m)
        d += (f"M{x:.1f},{y:.1f}" if not i else "") + f" Q{u[0]:.1f},{u[1]:.1f} {v[0]:.1f},{v[1]:.1f} Q{w[0]:.1f},{w[1]:.1f} {z[0]:.1f},{z[1]:.1f}"
    return d + "Z"
def pow_(t, r, c, n=8, seed=4, end=.6, turn=0):
    """the star of a hit: white with a coloured rim that glows"""
    if t >= end: return ""
    k = t / end; z = (.55 + .45 * out(k * 4)) * (1 - seg(k, .45, 1) ** 1.6); d = spiky(r, n, seed, turn=turn)
    return aura(r * 1.75 * z + .1, c[2], .75) + g(L(d, c[3], r * .34, .5) + L(d, c[2], r * .22) + F(d, c[0]), 0, 0, z + .01, 24 * k)
def star5(z, a=0): return star(5, z, z * .52, -90 + a)
def glint(z, col="#ffffff", rim=None, a=1):
    d = f"M0,{-z:.1f} Q{z * .1:.1f},{-z * .1:.1f} {z * .72:.1f},0 Q{z * .1:.1f},{z * .1:.1f} 0,{z:.1f} Q{-z * .1:.1f},{z * .1:.1f} {-z * .72:.1f},0 Q{-z * .1:.1f},{-z * .1:.1f} 0,{-z:.1f}Z"; return (aura(z * 1.15, rim, .8 * a) + L(d, rim, z * .2, .85 * a) if rim else "") + F(d, col, a)
def pops(t, r, c, n=7, seed=2, size=5, kind="mix", q=1, t0=.04, t1=.95, grav=0):
    """small flat things that fly out and shrink: mix = dots and stars, or dot, star, glint, drop"""
    R_ = rnd(seed); s = ""
    for i in range(n):
        k = seg(t, t0 + R_.uniform(0, .06), t1 - R_.uniform(0, .25)); a = tau * (i + R_.uniform(-.3, .3)) / n; d = r * R_.uniform(.62, 1.08); z = size * R_.uniform(.7, 1.25) * min(1, .4 + k * 5) * (1 - k ** 2.2)
        if not 0 < k < 1 or z < .5: continue
        x, y = pol(a, d * (.22 + .78 * out(k)), q); y += grav * k * k; what = kind if kind != "mix" else "star" if i % 2 else "dot"; col = c[2] if i % 3 else c[1]
        s += g({"star": lambda: F(star5(z * 1.15), col), "dot": lambda: F(E(0, 0, z * .72), col), "glint": lambda: glint(z * 1.5, "#ffffff", c[2]),
                "chip": lambda: F(P((-z * .6, z * .7), (-z * .35, -z * .6), (z * .1, -z * 1.2), (z * .6, z * .5)), c[2]) + F(P((-z * .6, z * .7), (-z * .35, -z * .6), (z * .1, -z * 1.2), (-z * .05, z * .6)), c[1]),
                "drop": lambda: F(f"M0,{-z * 1.4:.1f} C{z * .8:.1f},{-z * .1:.1f} {z * .8:.1f},{z * .8:.1f} 0,{z * .8:.1f} C{-z * .8:.1f},{z * .8:.1f} {-z * .8:.1f},{-z * .1:.1f} 0,{-z * 1.4:.1f}Z", col) + F(E(-z * .2, z * .25, z * .2), c[0])}[what](), x, y, 1, 160 * k * (1 if i % 2 else -1) + 40 * i * (what == "chip") if what in ("star", "chip") else math.degrees(a) + 90 if what == "drop" and not grav else 0)
    return s
def streaks(t, r, col, n=7, seed=5, l=.34, w=.05, q=1, t0=.02, t1=.7, r0=.3):
    """seeds of light that shoot out and get shorter"""
    R_ = rnd(seed); s = ""
    for i in range(n):
        k = seg(t, t0 + R_.uniform(0, .05), t1 - R_.uniform(0, .18)); a = tau * (i + R_.uniform(-.3, .3)) / n; ll = r * l * R_.uniform(.7, 1.2) * (1 - k ** 2)
        if not 0 < k < 1 or ll < 1: continue
        d = r * R_.uniform(.86, 1.05) * (r0 + (1 - r0) * out(k)); x, y = pol(a, d - ll, q); s += g(F(lens(ll, 2 * r * w * R_.uniform(.8, 1.2) * (1 - .5 * k), .62), col), x, y, 1, math.degrees(math.atan2(sin(a) * q, cos(a))))
    return s
def puff(z, n, seed):
    """a lump with fat round bumps of different sizes; a regular one looks like a hexagon when it is small"""
    R_ = rnd(seed); a = [tau * (i + R_.uniform(-.2, .2)) / n for i in range(n)]; p = [pol(b, z * .84 * R_.uniform(.9, 1.1)) for b in a]; d = f"M{p[0][0]:.2f},{p[0][1]:.2f}"
    for i in range(n): u = p[(i + 1) % n]; r = math.dist(p[i], u) * .515; d += f" A{r:.2f},{r:.2f} 0 0 1 {u[0]:.2f},{u[1]:.2f}"
    return d + "Z"
def lump(z, col, sh, x, y, n=6, turn=0): d = puff(z, n - 1, n * 100 + turn); return g(S(d, col, sw=0, off=(-z * .15, -z * .2), shade=sh), x, y, 1, turn)
def lumps(t, r, cols, n=5, seed=3, size=14, q=.9, t0=.05, rise=0, t1=1, hold=.35):
    """a few big lumps of smoke; each one burns through the colours on its own time"""
    R_ = rnd(seed); L_ = []; turn = R_.uniform(0, tau)
    for i in range(n):
        a = turn + tau * (i + R_.uniform(-.25, .25)) / n; d = r * R_.uniform(.6, 1.05); z = size * R_.uniform(.72, 1.25); k = seg(t, t0 + R_.uniform(0, .07), t1 - R_.uniform(0, .22)); f = min(1, .45 + k * 6) * (1 - seg(k, hold, 1) ** 1.7)
        if 0 < k < 1 and z * f > .7: x, y = pol(a, d * out(k * 1.5 + .12), q); L_.append((y - rise * k, x, z * f, k, i))
    return "".join(lump(z, ramp(cols, k * 1.05), ramp(cols, k * 1.05 + .16), x, y, 6 + i % 2, i * 31) for y, x, z, k, i in sorted(L_))
def wave(t, r, c, q=1, t0=0, t1=.6, r0=.4, a=1, line=2.2):
    """a swell of air that runs to its rim: soft inside, one thin bright line in front"""
    k = seg(t, t0, t1)
    if not 0 < k < 1: return ""
    rr = r * (r0 + (1 - r0) * out(k)); f = a * (1 - k ** 1.8); h, url = halo_of(c[2], rr, ((0, 0), (.68, 0), (.9, .3 * f), (1, .85 * f))); h2, u2 = halo_of(c[1], rr, ((0, 0), (.84, 0), (.97, .9 * f), (1, f)))
    return g(h + F(E(0, 0, rr), url) + h2 + F(E(0, 0, rr), u2) + L(E(0, 0, rr), c[0], line * (1 - k) + .3, f), 0, 0, 1, sy=q)
def pool(r, c, a=.3, q=1, rim=.7):
    """light on the ground: denser at its rim, one fine line"""
    h, url = halo_of(c[2], r, ((0, a * .12), (.55, a * .3), (.86, a * .9), (1, min(1, a * 1.9)))); return g(h + F(E(0, 0, r), url) + L(E(0, 0, r), c[1], 2, rim), 0, 0, 1, sy=q)
def column(w, h, c, a=.6, y=0):
    """light that stands on the ground and melts upwards"""
    if w < .5 or a <= .01: return ""
    s = ""
    for k, b, col in ((1, .62, c[2]), (.72, .8, c[1]), (.4, .9, c[0])): x = w * k; d, url = fade_to(col, 0, y - h * (.7 + .3 * k), 0, y, ((0, 0), (.45, .3 * a * b), (1, a * b))); s += d + F(f"M{-x:.1f},{y - h} V{y} A{x:.1f},{x * .3:.1f} 0 0 0 {x:.1f},{y} V{y - h}Z", url)
    return s
def flame(x, y, h, t, ph, c=("#ff5a24", "#ff9a26", "#ffd84a", "#fffbe0"), glow_=True):
    """a tongue of fire that leans and licks: three flat colours in one glow"""
    b = h * .13 * sin(tau * (t + ph)); w = h * .36 * (1 + .1 * sin(tau * (2 * t + ph))); H = h * (1 + .13 * sin(tau * (2 * t + ph + .3)))
    def tongue(k, m, col): W, T_ = w * k, H * m; return F(f"M{b * m:.1f},{-T_:.1f} C{b * .3 + W * .25:.1f},{-T_ * .62:.1f} {W * 1.25:.1f},{-T_ * .52:.1f} {W:.1f},{-T_ * .2:.1f} C{W * .8:.1f},{h * .06:.1f} {-W * .8:.1f},{h * .06:.1f} {-W:.1f},{-T_ * .2:.1f} C{-W * 1.2:.1f},{-T_ * .44:.1f} {-W * .5:.1f},{-T_ * .5:.1f} {b * m:.1f},{-T_:.1f}Z", col)
    return g((aura(h * .75, "#ff7a1f", .45, 1, 0, -h * .35) if glow_ else "") + tongue(1, 1, c[0]) + tongue(.74, .74, c[1]) + tongue(.5, .5, c[2]) + tongue(.27, .28, c[3]), x, y)
def shard(x, y, h, c=ICE, rot=0, foot=True):
    """a crystal: four flat sides, no outline, light at its edge"""
    if h < 1.5: return ""
    w = h * .23; a, b, d, e_ = c[1], c[2], mix(c[2], c[3], .75), c[0]; return g(F(P((-w, 0), (-w * 1.08, -h * .62), (w * .1, -h), (w * 1.08, -h * .58), (w * .95, 0), (0, h * .06)), b) + F(P((-w, 0), (-w * 1.08, -h * .62), (w * .1, -h), (-w * .25, -h * .56), (-w * .3, h * .04)), a) + F(P((w * .1, -h), (w * 1.08, -h * .58), (w * .95, 0), (w * .45, h * .03), (w * .4, -h * .52)), d) + F(P((-w * 1.08, -h * .62), (w * .1, -h), (-w * .02, -h * .84), (-w * .82, -h * .58)), e_) + F(P((-w * .8, -h * .1), (-w * .84, -h * .5), (-w * .58, -h * .5), (-w * .58, -h * .1)), e_, .75), x, y, 1, rot)
def cross(z, c=HEALC): d = R(-z * .34, -z, z * .68, 2 * z, z * .2) + R(-z, -z * .34, 2 * z, z * .68, z * .2); return aura(z * 1.9, c[2], .55) + L(d, c[3], z * .5, .55) + L(d, c[2], z * .3) + F(d, c[0])
def flake(z, c=ICE):
    d = "".join(f"M0,0 L{x:.1f},{y:.1f} " + "".join(f"M{pol(a, z * .55)[0]:.1f},{pol(a, z * .55)[1]:.1f} L{pol(a + s * .38, z * .86)[0]:.1f},{pol(a + s * .38, z * .86)[1]:.1f} " for s in (-1, 1)) for a in [tau * i / 6 + pi / 6 for i in range(6)] for x, y in [pol(a, z)]); return aura(z * 1.6, c[2], .5) + L(d, c[2], z * .44) + L(d, c[0], z * .22)
def bubble(z, c): return F(E(0, 0, z), c[2]) + F(E(-z * .1, -z * .12, z * .78), c[1]) + F(E(-z * .32, -z * .36, z * .26), c[0])
def circle(t, c, r=42, q=.46, up=7):
    """the circle under somebody who casts: two lines of light, a star of two triangles, thorns on the rim. Loops without a seam"""
    s = pool(r * 1.04, c, .26, q, 0) + L(E(0, 0, r, r * q), c[2], 5, .55) + L(E(0, 0, r, r * q), c[0], 1.8) + L(E(0, 0, r * .72, r * .72 * q), c[1], 1.4, .85)
    for d in (0, 1): p = [pol(tau * ((i + d / 2) / 3 - t / 3), r * .72, q) for i in range(3)]; s += L(P(*p), c[2], 3.4, .5) + L(P(*p), c[1], 1.3, .95)
    for i in range(16):
        a = tau * (i / 16 + t / 16 * 2); l = r * (.17 if i % 2 else .09); s += F(P(pol(a - .035, r, q), pol(a, r + l, q), pol(a + .035, r, q)), c[0], .95)
    s += "".join(g(glint(r * .13, c[0], c[2]), *pol(tau * (i / 4 - t / 4), r * .86, q)) for i in range(4)); return s + (loopup(t, up, 34, 42, 8, lambda i, k: glint(6, c[0], c[2])) if up else "")

# ------------------------------------------------------------------ the effects
SOFT, TIME = {}, {}
def fx(*names, **time):
    def w(f):
        for n in names: SOFT[n] = f; TIME.update({n: time} if time else {})
        return f
    return w
# ---- hits
def hit(c, r=15, n=8, seed=4, kind="mix"): return lambda t, e: pow_(t, r, c, n, seed, .62) + pops(t, r * 1.65, c, 6, seed + 1, r * .3, kind)
HIT = dict(frames=8, fps=28); fx("hit_spark", **HIT)(hit(WHITE))
for n, c, k in (("thorn", POIS, "dot"), ("mire", WATER, "drop"), ("sand", GOLDC, "mix"), ("rock", FIRE, "mix"), ("howl", MOON, "glint"), ("band", BLOOD, "mix"), ("fort", ICE, "glint")): fx(f"mon_{n}_hit", **HIT)(hit(c, 15, 8, 6, k))
fx("crit_hit", frames=12, fps=28)(lambda t, e: flash(t, 21, FIRE, .16) + needles(t, 43, FIRE, 11, 7, .1, .2, .6) + pow_(t, 21, WHITE, 9, 9, .6) + pops(t, 42, GOLDC, 8, 8, 6.5, "star", q=.85))
fx("power_hit", frames=9, fps=28)(lambda t, e: flash(t, 26, GOLDC, .2) + needles(t, 50, GOLDC, 12, 4, .09, .2, .7) + wave(t, 42, GOLDC, 1, 0, .8) + pow_(t, 25, GOLDC, 10, 5, .62) + pops(t, 48, GOLDC, 7, 5, 6.5, "star"))
fx("power_muzzle", frames=7, fps=28)(lambda t, e: g(wave(t, 34, GOLDC, 1, 0, .9), 8, 0, 1).replace("scale(1.000 1.000)", "scale(.4 1)", 1) + g(needles(t, 36, GOLDC, 9, 4, .12, .3, .8), 14, 0) + g(pow_(t, 19, GOLDC, 8, 4, .7), 14, 0) + g(pops(t, 32, GOLDC, 6, 4, 5.5, "glint"), 14, 0))
fx("mon_rock_foreman")(lambda t, e: flash(t, 20, FIRE, .16) + needles(t, 42, FIRE, 11, 6, .1) + pow_(t, 20, GOLDC, 9, 6) + pops(t, 40, FIRE, 9, 5, 6, "mix", grav=10))
fx("mon_sand_scorpion")(lambda t, e: flash(t, 18, POIS, .16) + needles(t, 36, POIS, 9, 6, .11) + lumps(t, 15, SMOKE[POIS], 4, 6, 10) + pops(t, 38, POIS, 8, 5, 6, "drop"))
@fx("mon_mire_hexer")
def _(t, e):
    s = aura(38 * (1 - .4 * t), POIS[2], .6 * (1 - t)); k = 1 - .55 * t
    for i in range(4): a = -tau * t * 1.1 + tau * i / 4; s += F(P(*[pol(a + .2 * j, 36 * k * (.2 + .8 * j / 8)) for j in range(9)], *[pol(a + .2 * j + .34 * sin(pi * j / 8), 36 * k * (.2 + .8 * j / 8)) for j in range(8, -1, -1)]), POIS[2 - i % 2], (1 - t) ** .6)
    return s + pow_(t, 18, POIS, 8, 6, .7) + pops(t, 36, ARC, 7, 5, 5.5, "mix")
fx("mon_thorn_boar")(lambda t, e: flash(t, 22, WHITE, .18) + needles(t, 38, ROCK, 9, 3, .12) + lumps(t, 27, DUST, 6, 3, 11, .6, .02) + g(pow_(t, 18, WHITE, 8, 3), 0, -6) + streaks(t, 38, ROCK[0], 6, 4, q=.7))
# ---- explosions
def bang(t, r, c, n=5, rise=0, seed=4, needle=11):
    """flash, needles, smoke, sparks: r is where the longest needle ends"""
    return flash(t, r * .82, c, .16, .9, -18) + needles(t, r, c, needle, seed, .085, .16, .5) + lumps(t, r * .42, SMOKE[c], n, seed, r * .36, .85, .03, rise) + streaks(t, r * 1.02, c[0], 7, seed + 2, .26, .035)
fx("explosion_small", fps=26)(lambda t, e: g(bang(t, 40, FIRE, 5, 14), 0, -18)); fx("explosion_big", fps=26)(lambda t, e: g(bang(t, 62, FIRE, 8, 22, 12, 14), 0, -42))
def blast(c, kind="mix", seed=3):
    """an area: the flash, the swell and the longest needles end exactly on its rim"""
    def f(t, e): r = e["r"]; return pool(r, c, .2 * (1 - seg(t, .25, .6)), 1, .5 * (1 - seg(t, .1, .5))) * (t < .6) + flash(t, r * .86, c, .15, .94, -14) + wave(t, r, c, 1, .02, .5, .5) + needles(t, r, c, 13, seed, .08, .15, .5) + lumps(t, r * .48, SMOKE[c], 7, seed + 1, r * .27, .95, .04, r * .12) + streaks(t, r, c[0], 8, seed + 2, .24, .03) + pops(t, r * .9, c, 7, seed + 3, r * .085, kind, t0=.12)
    return f
for n, c, k, s_ in (("blast_s", FIRE, "mix", 3), ("blast_m", FIRE, "mix", 5), ("blast_l", FIRE, "mix", 9), ("blast_arcane", ARC, "glint", 3), ("blast_bone", BONEC, "mix", 4), ("blast_holy", HOLY, "glint", 6), ("mon_rock_blaster", FIRE, "mix", 8), ("mon_band_powder", FIRE, "mix", 5), ("mon_fort_sapper", FIRE, "mix", 7), ("mon_fort_thrower", ROCK, "dot", 4), ("quake_dust", ROCK, "dot", 6), ("quake_ice", ICE, "glint", 6)): fx(n, frames=17, fps=26)(blast(c, k, s_))
fx("blast_arcane_s", frames=12, fps=28)(blast(ARC, "glint", 4))
fx("smoke_poof", frames=14, fps=22)(lambda t, e: aura(30, "#ffffff", .5 * (1 - seg(t, 0, .5)) + .001) + lumps(t, 17, GREY, 6, 21, 13.5, .85, 0, 9) + streaks(t, 34, "#ffffff", 6, 22, .28, .045, .9))
# ---- light
def burst(t, r, c, seed=31):
    """something new appears: rays that turn, one ring of light, sparks"""
    k = sin(pi * min(1, t * 1.25 + .16)) ** .7 if t < .67 else 0; s = aura(r * 1.25 * k + .1, c[2], .7)
    if k > .02: s += g(F(spiky(r * .92, 14, seed, .46), c[2]) + F(spiky(r * .7, 14, seed + 1, .5, .2), c[1]) + F(E(0, 0, r * .3), c[0]), 0, 0, k, 50 * t)
    return s + wave(t, r * 1.2, c, 1, .05, .72, .45) + pops(t, r * 1.3, c, 9, seed + 2, r * .16, "glint", t0=.1, t1=1)
fx("merge_burst", fps=22)(lambda t, e: flash(t, 24, GOLDC, .12) + burst(t, 33, GOLDC))
@fx("level_up", fps=18)
def _(t, e):
    o = out(t * 5) * (1 - seg(t, .55, .95) ** 1.4); s = pool(30 * out(t * 4), HEALC, .5 * o, .36, .9 * o) + column(25 * out(t * 5), 92, HEALC, .8 * o)
    R_ = rnd(6)
    for i in range(8): x = R_.uniform(-23, 23); k = seg(t, .04 * i, .04 * i + .5); l = 22 * R_.uniform(.7, 1.2); s += g(F(lens(l * sin(pi * k) + .1, 3.4, .5), "#ffffff" if i % 2 else HEALC[1], .95), x, -6 - 74 * k, 1, -90) if 0 < k < 1 else ""
    if t < .78: z = .37 * (1 + .22 * sin(pi * seg(t, 0, .24))) * (1 - seg(t, .62, .78)) * min(1, .3 + t * 9); d = Q.arrow_d(16, 40, 36); s += g(aura(66, HEALC[2], .6) + L(d, HEALC[3], 20) + L(d, "#ffffff", 9) + F(d, "#7be85a") + g(F(d, "#b8ff8a"), -3, 4, .72), 0, -36 - 24 * out(t), max(.01, z), 180)
    return s + g(pops(t, 40, HEALC, 7, 6, 5.5, "glint", .9, .15, 1), 0, -34)
@fx("heal", fps=18)
def _(t, e):
    o = min(1, t * 7) * (1 - seg(t, .5, 1)); s = pool(20 * out(t * 4), HEALC, .5 * o, .36, .8 * o) + column(17 * out(t * 5), 54, HEALC, .62 * o)
    for x, d, z in ((-15, 0, 6.2), (13, .1, 7), (-1, .2, 8), (-13, .34, 5), (14, .38, 4.6)):
        k = seg(t, d, d + .66); s += g(cross(z), x, -8 - 50 * k ** .7, sin(pi * k) ** .5 + .01) if 0 < k < 1 else ""
    return s
fx("heal_ring")(lambda t, e: pool(43, HEALC, .3 + .05 * sin(tau * t), .44, .95) + "".join(g(glint(5.5, "#ffffff", HEALC[2]), *pol(tau * (i / 6 + t / 6), 43, .44)) for i in range(6)) + loopup(t, 6, 32, 44, 7, lambda i, k: cross(6)))
@fx("shield_up")
def _(t, e):
    h, url = halo_of("#5cc8ff", 29, ((0, .05), (.55, .12), (.82, .4), (.95, .8), (1, .35))); s = aura(37, "#6fd0ff", .3) + h + F(E(0, 0, 29), url) + L(E(0, 0, 27.4), "#e2f8ff", 1.8, .95)
    d, u = fade_to("#ffffff", -20, -20, 4, 4, ((0, .75), (1, 0))); s += d + F(P(*[pol(math.radians(a), 23) for a in range(176, 281, 8)], *[pol(math.radians(a), 23 - 8 * sin(pi * (a - 176) / 104)) for a in range(280, 175, -8)]), u) + F(E(13, 14, 2.6), "#ffffff", .6)
    return g(s + g(glint(8.5 * (.7 + .3 * sin(tau * t * 2)), "#ffffff", "#5cc8ff"), *pol(tau * t - .9, 26)), 0, -29, 1, 0, sy=1.1)
@fx("buff_up")
def _(t, e):
    s = pool(17, GOLDC, .4, .34, .7) + column(15, 50, GOLDC, .55)
    for i in range(6): k = (t + i / 6) % 1; x = (-13, 8, -4, 13, 2, -9)[i]; s += g(F(lens(15 * sin(pi * k) + .1, 2.4, .5), "#ffffff", .8), x, -4 - 46 * k, 1, -90)
    for i in range(3): k = (t + i / 3) % 1; z = sin(pi * k) ** .5; d = P((-8, 3), (0, -6), (8, 3), (8, 8.4), (0, -.6), (-8, 8.4)); s += g(L(d, GOLDC[3], 4, .8) + L(d, GOLDC[2], 2.2) + F(d, "#fff6c4"), (0, -7, 7)[i], -6 - 36 * k, z + .01)
    return s
# ---- states of a unit
fx("burn_status")(lambda t, e: flame(-9, 0, 20, t, 0) + flame(9, -1, 22, t, .4) + flame(0, 2, 31, t, .7) + loopup(t, 4, 11, 46, 3, lambda i, k: F(E(0, 0, 2.3), "#ffd84a" if i % 2 else "#ff7a2a")))
fx("slow_status")(lambda t, e: pool(19, ICE, .5, .34, .95) + "".join(g(flake((4.6, 6, 5)[i]), (-12, 2, 12)[i] + 3 * sin(tau * (t + i / 3)), -34 * (1 - k) - 2, sin(pi * k) ** .6 + .01, 60 * k) for i in range(3) for k in [(t + i / 3) % 1]))
fx("poison_status")(lambda t, e: pool(20, POIS, .5, .36, .5) + "".join(lump(8.6, POIS[2], "#4aa838", x + 2 * sin(tau * (t + i * .3)), y, 6, i * 25) + F(E(x - 2 + 2 * sin(tau * (t + i * .3)), y - 3, 2.6, 1.8), POIS[1]) for i, (x, y) in enumerate(((-15, -2), (15, -3), (0, 1)))) + loopup(t, 5, 17, 52, 4, lambda i, k: bubble(4.6, POIS)))
fx("bleed_status")(lambda t, e: loopup(1 - t, 5, 16, 40, 7, lambda i, k: F("M0,-8 C5,-1 5.4,5.4 0,5.4 C-5.4,5.4 -5,-1 0,-8Z", BLOOD[3]) + F("M-.4,-6.4 C3.6,-.8 4,4 -.4,4 C-4.6,4 -4,-.8 -.4,-6.4Z", BLOOD[2]) + F(E(-1.6, .8, 1.1, 1.6), BLOOD[1])))
@fx("curse_status")
def _(t, e): return aura(24, ARC[2], .5, .42, 0, -14) + L(E(0, -14, 20, 6), ARC[2], 3, .7) + L(E(0, -14, 20, 6), ARC[1], 1.2) + "".join(g(Q.SKULL, cos(a) * 20, -14 + sin(a) * 6, .15 + .025 * sin(a)) for a in sorted([tau * (t + i / 3) for i in range(3)], key=sin)) + loopup(t, 4, 15, 36, 4, lambda i, k: glint(5, "#ffffff", ARC[2]))
@fx("stun_stars")
def _(t, e): return aura(25, GOLDC[2], .4, .42, 0, -14) + L(E(0, -14, 21, 6), GOLDC[2], 3, .6) + L(E(0, -14, 21, 6), "#fff6c4", 1.2, .95) + "".join(g(L(star5(z), GOLDC[3], 3.2) + F(star5(z), GOLDC[2]) + g(F(star5(z), "#fff0a0"), -.5, -.7, .62), cos(a) * 21, -14 + sin(a) * 6, 1, 90 * t) for a in sorted([tau * (t + i / 3) for i in range(3)], key=sin) for z in [7.6 + 1.5 * sin(a)])
@fx("freeze_status")
def _(t, e):
    o = P((-29, 2), (-32, -34), (-22, -62), (4, -72), (26, -60), (32, -30), (28, 3), (0, 6)); return L(o, ICE[2], 7, .3) + F(o, "#8fdcff", .5) + F(P((4, -72), (26, -60), (32, -30), (28, 3), (12, 5), (16, -34)), ICE[3], .28) + F(P((-29, 2), (-32, -34), (-22, -62), (-12, -60), (-20, -32), (-18, 4)), "#ffffff", .5) + F(P((-10, -8), (-13, -34), (-5, -56), (-1, -56), (-7, -32), (-5, -8)), "#ffffff", .32) + L(o, "#e8fbff", 2) + "".join(g(glint(8 * abs(sin(pi * (t + d))) + .1, "#ffffff", ICE[2]), x, y) for x, y, d in ((18, -50, 0), (-20, -16, .5)))
# ---- ice
def ice(t, L_, step=.03, stay=.72):
    s = ""
    for i, (x, y, h) in sorted(enumerate(L_), key=lambda q: q[1][1]): k = seg(t, step * i, step * i + .16); s += shard(x, y, h * (out(k) + .12 * sin(pi * k)) * (1 - seg(t, stay, .97) ** 1.5), ICE, x * .55) if 0 < k else ""
    return s
fx("ice_burst", fps=20)(lambda t, e: aura(62, ICE[2], .6 * (1 - t), .42) + flash(t, 48, ICE, .16, .46) + wave(t, 56, ICE, .42, .02, .5) + ice(t, ((-36, 2, 32), (35, 2, 34), (-18, -4, 50), (19, -4, 47), (0, 4, 63))) + g(lumps(t, 46, ("#ffffff", "#f2fcff", "#d4f3ff", "#b0e4ff"), 7, 9, 10, .42, 0, 4, .7), 0, 4) + g(pops(t, 50, ICE, 9, 8, 6.5, "glint", .7, .4, 1), 0, -14))
fx("mon_fort_shaman")(lambda t, e: aura(38, ICE[2], .6 * (1 - t), .45) + flash(t, 28, ICE, .16, .5) + wave(t, 33, ICE, .45, .02, .5) + ice(t, ((-19, 1, 29), (18, 1, 31), (0, 4, 50)), .05, .75) + g(pops(t, 32, ICE, 7, 4, 5.5, "glint", 1, .2, 1), 0, -14))
fx("mon_fort_king")(lambda t, e: "".join(aura(h * .8, ICE[2], .5 * (1 - seg(t, .75, 1)), .5, x, y) + shard(x, y, h * out(seg(t, d, d + .25)) * (1 - seg(t, .8, 1)), ICE, x * .35) for d, x, y, h in sorted(((.0, -8, 10, 18), (.0, 10, 11, 20), (.1, -24, 20, 23), (.1, 0, 22, 27), (.1, 24, 20, 23), (.2, -36, 34, 27), (.2, -13, 37, 31), (.2, 13, 37, 31), (.2, 36, 34, 27)), key=lambda q: q[2]) if seg(t, d, d + .25) > 0 and t < .99))
# ---- circles
fx("cast_circle")(lambda t, e: circle(t, ARC)); fx("sea_circle")(lambda t, e: circle(t, WATER))
fx("magic_circle")(lambda t, e: f'<g opacity="{sin(pi * min(1, t * 1.05 + .02)) ** .4:.2f}">' + g(circle(t * .8, ARC, 42, .48, 0), 0, 0, .5 + .5 * out(t * 4)) + "</g>" + g(pops(t, 34, ARC, 7, 4, 5, "glint", .9, .1, 1), 0, -14))
fx("banner_ring")(lambda t, e: pool(e["r"] * out(t * 2), GOLDC, .3 * (1 - t), 1, 0) + wave(t, e["r"], GOLDC, 1, 0, .85, .25, 1, 4) + wave(t, e["r"] * .8, GOLDC, 1, .12, .8, .25, .6, 2) + pops(t, e["r"] * .92, GOLDC, 14, 4, 11, "glint"))
fx("tide_ring")(lambda t, e: pool(e["r"] * out(t * 1.8), WATER, .36 * (1 - t), 1, 0) + wave(t, e["r"], WATER, 1, 0, .95, .25, 1, 6) + wave(t, e["r"] * .82, WATER, 1, .12, .95, .25, .8, 4) + lumps(t, e["r"] * .93, ("#ffffff", "#ffffff", "#dcf4ff", "#a8e0ff"), 18, 7, 13, 1, 0, 0, .9) + pops(t, e["r"], WATER, 16, 6, 10, "drop"))
fx("mon_howl_banshee")(lambda t, e: "".join(wave(t, e["r"], (MOON, PINKC, MOON)[i], 1, .12 * i, min(1, .72 + .12 * i), .2, 1, 3.4) for i in range(3)) + pops(t, e["r"] * .9, PINKC, 11, 4, 9, "glint"))
@fx("star_fall")
def _(t, e):
    if t < .34:
        k = t / .34; x, y = 60 * (1 - k), -108 * (1 - k); d, url = fade_to("#ffd23f", x, y, x + 46, y - 84, ((0, .95), (.4, .5), (1, 0))); d2, u2 = fade_to("#ffffff", x, y, x + 30, y - 55, ((0, 1), (1, 0)))
        return d + F(P((x - 9, y + 1), (x + 46, y - 84), (x + 9, y + 9)), url) + d2 + F(P((x - 4, y + 1), (x + 30, y - 55), (x + 5, y + 5)), u2) + aura(26, GOLDC[2], .8, 1, x, y) + g(L(star5(14), GOLDC[3], 4) + F(star5(14), GOLDC[1]) + F(star5(8), "#ffffff"), x, y, 1, 300 * t)
    k = (t - .34) / .66; return flash(k, 40, HOLY, .16, .5) + wave(k, 52, HOLY, .46, .02, .6) + g(needles(k, 50, HOLY, 11, 5, .09, .18, .55), 0, -12) + g(pow_(k, 22, HOLY, 9, 5, .5), 0, -12) + lumps(k, 38, SMOKE[HOLY], 6, 7, 11, .5, .05, 8, .85) + g(pops(k, 50, GOLDC, 8, 6, 7.5, "star", .75, t1=1), 0, -8)
