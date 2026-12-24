"""The seven bosses, seen from the front and slightly above. boss/<name>.py draws one boss: idle(6), walk(4), basic(6 frames, the blow lands on frame 2)
and attack(), the frames of its skill. This file turns them into the unit sheets (used by build_units.py) and the battle effects (used by effects.py).

Clip `skill` of units.json: `hit` = the first frame after the wind-up, `ms` = length of every frame. The frames before `hit` are stretched over the cast time of the
simulation, the others play when the skill goes off. What stays on the body is drawn into these frames; what lies on the field is an effect of its own (EFFECTS)."""
import math, os, random, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'boss'))
import boar, gnash, tyrant, cinderjaw, moonfang, raven, gorrum
from kit import L, Turned, ORG, S, disc, draw, glow, puff, ringfx, star
PPU = 40 / 3
MODS = dict(mon_thorn_boar=boar, mon_mire_gnash=gnash, mon_sand_tyrant=tyrant, mon_rock_cinderjaw=cinderjaw, mon_howl_moonfang=moonfang, mon_band_raven=raven, mon_fort_king=gorrum)
low = lambda l: getattr(l, 'low', False)
def paint(m, parts, sh=None): dk = getattr(m, 'DK', None); return draw(parts, sh, dk) if dk else draw(parts, sh)
def skill(m):
    """[(parts, effects on the body, ms, shadow)], first frame after the wind-up"""
    F = m.attack(); T = lambda i, fx=None, ms=None: (F[i]['parts'], F[i]['fx'] if fx is None else fx, ms or F[i]['ms'], F[i]['shadow'])
    if m is boar: run = lambda i: (F[i]['parts'], [], 70, F[i]['shadow']); return [T(0), T(1), T(2), T(3), run(4), run(5), run(6), run(7), T(8, None, 80), T(9), T(10, None, 180)], 4
    if m is gnash: return [T(0), T(1), T(2, [], 60), T(3, [], 70), T(4, [], 90), T(5, [], 130), T(6, [], 220)], 2
    if m is tyrant: up = lambda i: [q for q in F[i]['fx'] if not low(q)]; return [T(0), T(1), T(2), T(3, None, 60), T(4, up(4), 110), T(5, up(5), 110), T(6, up(6), 110), T(7, up(7), 110), T(8, up(8)[1:], 160)], 4
    if m is cinderjaw: return [T(0), T(1), T(2)] + [T(i, [], 100) for i in (3, 4, 5, 6, 7)] + [T(8, F[8]['fx'][-1:], 120)], 3
    if m is moonfang: return [T(0), T(1), T(2, None, 120), T(3, None, 160), T(2, None, 160), T(3, None, 160), T(9, [], 120)], 3
    if m is raven: return [T(0), T(1), T(2), T(3), T(4, []), T(5, [], 80), T(6, [], 100), T(7, [], 120), T(8, [], 160)], 4
    if m is gorrum: return [T(0), T(1), T(2, F[2]['fx'][:1], 70), T(3, [], 110), T(4, [], 130), T(6, [], 200), T(8, [], 120)], 2
def frames(uid):
    m = MODS[uid]; sk, hit = skill(m); sh = m.SH; clips = [[paint(m, m.idle(i), sh) for i in range(6)], [paint(m, m.walk(i), sh) for i in range(4)], [paint(m, p + fx, sh) for p, fx in m.basic(m.attack())], [paint(m, p + fx, s) for p, fx, _, s in sk]]
    return clips, [ms for _, _, ms, _ in sk], hit
def union(bs): bs = [b for b in bs if b]; return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)
def build(uid, out):
    m = MODS[uid]; clips, ms, hit = frames(uid); fr = [f for c in clips for f in c]; x0, y0, x1, y1 = union([f.getbbox() for f in fr]); assert x0 > 0 and y0 > 0 and x1 < S[0] and y1 < S[1], uid
    x0 -= 1; y0 -= 1; x1 += 1; y1 += 1; fw, fh = x1 - x0, y1 - y0; cols = min(9, 2048 // fw); sh = Image.new('RGBA', (fw * cols, fh * -(-len(fr) // cols)))
    [sh.paste(f.crop((x0, y0, x1, y1)), (k % cols * fw, k // cols * fh)) for k, f in enumerate(fr)]; sh.save(f'{out}/{uid}.png')
    body = [paint(m, m.idle(i)) for i in range(6)]; b = union([f.getbbox() for f in body]); side = max(b[2] - b[0], b[3] - b[1]) + 2; ix, iy = (b[0] + b[2] - side) // 2, b[3] + 1 - side     # icon: one texel per pixel, the screens scale it by a whole number
    ic = Image.new('RGBA', (side * 6, side)); [ic.paste(f.crop((ix, iy, ix + side, iy + side)), (k * side, 0)) for k, f in enumerate(body)]; ic.save(f'{out}/{uid}_icon.png')
    n = [len(c) for c in clips]; an = lambda i, fps: dict(start=sum(n[:i]), count=n[i], fps=fps)
    return dict(id=uid, big=True, front=True, fw=fw, fh=fh, cols=cols, ppu=PPU, scale=1.0, pivotX=(ORG[0] + .5 - x0) / fw, pivotY=(y1 - ORG[1]) / fh, topPx=ORG[1] - b[1], halfWidthPx=min(ORG[0] - b[0], b[2] - ORG[0]), icon=side,
                iconBox=[b[0] - ix, b[1] - iy, b[2] - ix, b[3] - iy], idle=an(0, 7), walk=an(1, 7), attack=an(2, 0), skill=dict(an(3, 0), hit=hit, ms=ms))
# ------------------------------------------------------------------ battle effects, 1 texel per pixel
TURNS = (0, 30, 60, 90, 120, 150, 180)                                          # aimed effects: towards the player, to the right .. away; the left is mirrored
def f_fire(t):
    return [cinderjaw.fire(k, t, 13, .62) for k in range(4)] + [cinderjaw.embers(0, t, 1.2), cinderjaw.embers(1, t, 1.2)], 10
def f_sweep(t):
    a = 90 - t; d = lambda q0, q1, w0, w1, r=48, tip=True: disc(0, -4, r, r * .92, a + q0, a + q1, w0, w1, gnash.WA, tip); P = lambda q, r, e: (math.cos(math.radians(a + q)) * r, -4 + math.sin(math.radians(a + q)) * r * .92, e)
    thin = glow(L({p: c for p, c in disc(0, -4, 50, 46, a - 62, a + 62, 3, 5, 'Tta').items() if (p[0] // 5 + p[1] // 4) % 3}))
    return [[d(-68, -10, 2, 9)], [d(-68, 66, 3, 13), puff([P(-30, 50, 1.6), P(5, 51, 2)], 'taw')], [d(-50, 68, 1, 8), puff([P(-40, 52, 1.6), P(0, 54, 2.2), P(35, 52, 1.6), P(55, 50, 2)], 'taw')], [thin, puff([P(-45, 53, 1.4), P(-8, 56, 1.8), P(28, 55, 1.4), P(58, 52, 1.6)], 'taw')], [puff([P(-48, 54, 1), P(-10, 58, 1.3), P(30, 57, 1)], 'taw')]], 12
def f_sun():
    def zone(r, k, h=.62):                                                     # the circle the beam burns, as wide as the blow reaches (3.4 units)
        l = L(); c = 4; A, B, C_ = ('oyl', 'oyl', 'Ooy')[k]; l.ell(0, c, r, r * h, A); l.ell(0, c, r * .84, r * h * .84, B); l.ell(0, c, r * .6, r * h * .6, C_)
        for i in range(18): a = math.radians(i * 20 + k * 8); l.tuft((math.cos(a) * r * .9, c + math.sin(a) * r * h * .9), (math.cos(a) * r * 1.24, c + math.sin(a) * r * h * 1.24), 2, 'oy' if k < 2 else 'Oo')
        return glow(l)
    return [[zone(26, 0)], [zone(36, 1)], [zone(37, 0)], [zone(36, 1)], [zone(35, 2), puff([(-24, 10, 2), (22, 6, 2.4), (-12, 0, 1.5), (30, 14, 1.6)], 'oyl')], [ringfx(0, 4, 42, 2.4, 'Oo', .62, 2), puff([(-26, 4, 1.4), (24, 0, 1.6), (12, 8, 1)], 'oy')], [ringfx(0, 4, 44, 1.2, 'Oo', .62, 3)]], 10
def f_ice():
    def at(l, x): n = L({(a + x, b): c for (a, b), c in l.items()}); n.line = l.line; return n
    side = lambda h, k: [at(q, x) for x, y, w in ((-37, 4, 13), (37, 4, 13), (-31, 16, 14), (31, 16, 14)) for q in gorrum.ice(y + 4, w, h, 3, abs(x) + y, k)]; I = gorrum.ice; cr = gorrum.cracks
    return [[cr(0), ringfx(0, 17, 26, 3, 'Tta', .5)] + I(28, 34, 16, 5, 1, 0), [cr(1), ringfx(0, 14, 40, 3, 'Tta', .62)] + side(10, 0) + I(28, 36, 17, 5, 1, 1) + I(35, 46, 18, 6, 2, 0), [cr(1)] + side(13, 1) + I(28, 36, 17, 5, 1, 1) + I(35, 48, 19, 6, 2, 1) + I(42, 54, 18, 7, 3, 0),
            [cr(1)] + side(13, 1) + I(28, 36, 17, 5, 1, 1) + I(35, 48, 19, 6, 2, 1) + I(42, 56, 20, 7, 3, 1), [cr(1)] + side(13, 1) + I(28, 36, 16, 5, 1, 1) + I(35, 48, 19, 6, 2, 1) + I(42, 56, 20, 7, 3, 1), [cr(1)] + side(11, 2) + I(28, 36, 12, 5, 1, 2) + I(35, 48, 17, 6, 2, 1) + I(42, 56, 20, 7, 3, 1), side(8, 2) + I(35, 48, 13, 6, 2, 2) + I(42, 56, 16, 7, 3, 2), I(42, 56, 9, 7, 3, 2)], 11
def f_howl():
    return [[ringfx(0, -30, 16 + 11 * k - 13 * j, 3 - j * .7, 'puU', .8, 0 if k < 4 else 2) for j in range(3) if 16 + 11 * k - 13 * j > 12] for k in range(6)], 12
def f_burst():
    r0 = random.Random(5); A = [(i * 36 + r0.uniform(-9, 9), r0.uniform(.85, 1.15)) for i in range(10)]
    def feathers(r, ln): 
        out = []
        for a, q in A: a = math.radians(a); u, v = math.cos(a), math.sin(a) * .8; out.append(L().tuft((u * (r * q - ln * .5), -22 + v * (r * q - ln * .5)), (u * r * q, -22 + v * r * q), 2.2, 'Ppu').tuft((u * (r * q - ln * .5), -22 + v * (r * q - ln * .5)), (u * (r * q - ln), -22 + v * (r * q - ln)), 1.8, 'zPp'))
        return out
    return [[ringfx(0, -22, 22, 4, 'puU', .8)] + feathers(25, 17), [ringfx(0, -22, 33, 3, 'puU', .8)] + feathers(38, 20), [ringfx(0, -22, 42, 2, 'pu', .8, 2)] + feathers(47, 18), feathers(52, 12), feathers(55, 7)], 14
EFFECTS = {'mon_sand_tyrant': f_sun, 'mon_fort_king': f_ice, 'mon_howl_moonfang': f_howl, 'mon_band_raven': f_burst}
AIMED = {'mon_rock_cinderjaw': f_fire, 'mon_mire_gnash': f_sweep}
KEYS = {**{k: (f, None) for k, f in EFFECTS.items()}, **{k + ('_%d' % t if t else ''): (f, t) for k, f in AIMED.items() for t in TURNS}}
def effect(key, out):
    f, t = KEYS[key]; fr, fps = f() if t is None else f(t); ims = [draw(p) for p in fr]; x0, y0, x1, y1 = union([i.getbbox() for i in ims] + [(ORG[0], ORG[1] - 1, ORG[0] + 1, ORG[1] + 1)]); assert x0 > 0 and y0 > 0 and x1 < S[0] and y1 < S[1], (key, x0, y0, x1, y1)
    w, h = x1 - x0, y1 - y0; cols = min(len(ims), 2048 // w); im = Image.new('RGBA', (cols * w, h * -(-len(ims) // cols))); [im.paste(q.crop((x0, y0, x1, y1)), (i % cols * w, i // cols * h)) for i, q in enumerate(ims)]; im.save(f'{out}/{key}.png')
    return dict(key=key, file=key, cols=cols, rows=-(-len(ims) // cols), frames=len(ims), fw=w, fh=h, fps=fps, loop=False, pivotX=round((ORG[0] + .5 - x0) / w, 4), pivotY=round((y1 - ORG[1]) / h, 4))
