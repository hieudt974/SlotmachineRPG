"""The scene of the home screen put together as the game does it (HomeMarch.cs, CampaignPage.Party), so a lab can move heroes and buttons.
No script: homenav2_lab.py uses it. Change HomeMarch.cs and this file together."""
import math
import numpy as np
from PIL import Image
from kit import ART
CREST, SUMMIT, FOCAL, LOOP, W, TOPH = 487, .81, 205, 768, 1080, 150
zoom = lambda h: min(1.25, max(1, 1 + (h / 1570 - 1) * .35))
curve = lambda x: 20 * ((x - 270) / 270) ** 2
slope = lambda k: 425 * k * k / (k + .16)
def vista(theme, H, h):      # HomeMarch.ViewUv; h: height of the page (without the bars)
    t = Image.open(ART / f"Home/March/{theme} 1.png").convert("RGB"); q = t.width / 540; rows = t.height / q; hor = CREST - 8; unit = W / 540 * zoom(h); crest = (CREST - 75) / 785 * h
    top = rows - 540 + hor - (crest + TOPH) / unit; bot = rows - 540 + hor + (h - crest) / unit; x0 = 270 - 270 / zoom(h)
    im = Image.new("RGB", (W, H)); im.paste(t.transform((W, TOPH + h), Image.EXTENT, (x0 * q, top * q, (540 - x0) * q, bot * q), Image.BICUBIC)); return im
def march(im, theme, h, way, low):
    """road and verge over the vista; low: rows the ground goes on below the page, down to the lower bar"""
    at = Image.open(ART / f"Home/March/{theme}.png").convert("RGBA"); q = at.width / 384; dense = h / 785 / 2; road = way * dense % LOOP; travel = way % LOOP; SS = 2
    Y = lambda y: TOPH + (y - 75) / 785 * h
    def props(behind):
        for z, t in sorted(((t[0] + o - travel, t) for t in VERGE for o in (0, LOOP)), key=lambda v: -v[0]):
            if not 99 <= z <= 390: continue
            _, off, size, side, kind, flip = t; sc = FOCAL / z; k = sc - SUMMIT
            if (k < 0) != behind: continue
            a = (road + dense * z) * 2 * math.pi / LOOP; e = side * (91 + 6 * math.sin(6 * a + side) + 3 * math.sin(13 * a) + 1.5 * math.sin(29 * a + side)) + 6 * math.sin(4 * a)
            x = 270 + (e + side * off) * 2 * sc; s = sc * size * zoom(h); y = CREST + curve(x) + (.0128 * (z - FOCAL / SUMMIT) ** 2 if behind else slope(k))
            cx, cy = kind % 3 * 128, LOOP + kind // 3 * 100; c = at.crop([round(v * q) for v in (cx, cy + 2, cx + 128, cy + 100)]); c = c.transpose(Image.FLIP_LEFT_RIGHT) if flip else c
            x0, x1, y0, y1 = (x - 64 * s) * 2, (x + 64 * s) * 2, Y(y - 86 * s / dense), Y(y + 12 * s / dense); c = c.resize((max(1, round(x1 - x0)), max(1, round(y1 - y0))), Image.LANCZOS); im.paste(c, (round(x0), round(y0)), c)
    props(True); H1 = TOPH + h + low; y0 = int(Y(CREST)) - 2; sy, sx = np.mgrid[y0 * SS:H1 * SS, 0:W * SS]; sx = (sx + .5) / SS / 2; sy = ((sy + .5) / SS - TOPH) * 785 / h + 75
    d = sy - CREST - curve(sx); m = d >= 0; d = np.maximum(d, 0); k = (d + np.sqrt(d * d + 4 * 425 * .16 * d)) / 850; sc = k + SUMMIT
    u = 192 + (sx - 270) / (2 * sc); v = np.clip((road + dense * FOCAL / sc) % LOOP, .5, LOOP - 2); a = np.asarray(at.convert("RGB")).astype(np.float32); fx, fy = np.clip(u * q - .5, 0, a.shape[1] - 2), np.clip(v * q - .5, 0, LOOP * q - 2); ix, iy = fx.astype(int), fy.astype(int); fx, fy = (fx - ix)[..., None], (fy - iy)[..., None]
    c = (a[iy, ix] * (1 - fx) + a[iy, ix + 1] * fx) * (1 - fy) + (a[iy + 1, ix] * (1 - fx) + a[iy + 1, ix + 1] * fx) * fy; t = np.clip(d / 48, 0, 1)[..., None]; c *= np.array([1, .96, .91]) * (1 - t) + t
    r = Image.fromarray(np.dstack([c, m * 255.]).clip(0, 255).astype(np.uint8), "RGBA").resize((W, H1 - y0), Image.BOX); im.paste(r, (0, y0), r); props(False); return im
def _verge():
    shift = (-4.9, -6.7, -7.5, 9.0, 2.6, -.8, -5.5, -7.4, -8.6, -1.7, -2.2, -4.3); mirror = (0, 0, 1, 1, 1, 1, 0, 1, 1, 0, 1, 0); o = []      # kinds: 0, 1 tall, 2 low, 3 tiny, 4 grass, 5 flowers
    for n in range(12):
        i, side, f = n % 6, -1 if n < 6 else 1, bool(mirror[n]); at = (i + (0 if side < 0 else .5)) * LOOP / 6 + shift[n]
        for al, off, kind, size, turn in [(0, 41, 1 if i % 3 == 1 else 0, 1.3, f), (-13, 23, 2, .98, f), (-23, 11, 3 if i % 2 else 4, .95, f)] + ([(13, 60, 0, 1.12, not f)] if i % 2 else []) + [(-52, 14, 5, .9, f), (-60, 27, 4, 1, not f), (-78, 9, 4, .85, f), (-86, 38, 5, .85, not f)]: o.append(((at + al) % LOOP, off, size, side, kind, turn))
    return o
VERGE = _verge(); FEET = ((0, 985), (-290, 1050), (290, 1050), (-150, 1196), (150, 1196))
def party(im, ids, h, up=0, frame=2):
    """the five heroes, `up` rows higher than in the game now"""
    sh = Image.open(ART / "Props/shadow.png").convert("RGBA"); off = round((h - 1570) * 1103 / 1570); P = .85
    for i, n in enumerate(ids):
        x, y = 540 + FEET[i][0], TOPH + FEET[i][1] + off - up; s = sh.resize((round(140 * P), round(35 * P)), Image.LANCZOS); s.putalpha(s.getchannel("A").point(lambda a: round(a * .3))); im.paste(s, (round(x - 70 * P), round(y - 14 * P)), s)
        t = Image.open(ART / f"Home/Walk/{n}.png").convert("RGBA"); w = t.width // 8; f = (frame + 3 * i) % 8; c = t.crop((f * w, 0, f * w + w, t.height)).resize((round(504 * P), round(336 * P)), Image.LANCZOS); im.paste(c, (round(x - 252 * P), round(y - 294 * P)), c)
    return im
