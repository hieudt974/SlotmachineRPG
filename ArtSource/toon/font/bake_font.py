"""Bakes the label atlases Art/Font/<name>.png + <name>_glyphs.txt from the ToonFont files (Be Vietnam Pro, OFL).
font_px / font_pxb: the labels of the game (PixelLabel), rounded and a little condensed. font_home: the wide letters of the home screen.
Every letter is in the atlas twice: the letter, and the same letter grown by a round pen and pulled down (its outline, one solid shape).
The game draws the outlines of a text first and the letters on top, so an outline has no steps, however large the text is.
Glyph line: code x y w h xo yo advance, then x y w h xo yo of the outline. In font pixels; capitals are CAP pixels tall, TX texels per pixel."""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
from kit import ART, save
CAP, TX, ASC, DESC, LINE, SS, W, HOLE = 20, 4, 27, 7, 34, 4, 512, 3
Q = SS * TX                             # drawing pixels per font pixel
PX = CAP * Q / .74                      # font size: capitals are .74 of it
OX, OY = int(PX * .4), int(PX * 1.2)    # pen position in the drawing
FONTS = (   # name, file, pen that rounds the letter, squeeze in x, outline width, how much further the outline goes down
    ("font_px", "ToonFont-ExtraBold.ttf", 1.1, .885, 2.6, 2.4),
    ("font_pxb", "ToonFont-Black.ttf", 1.5, .885, 2.6, 2.4),
    ("font_home", "ToonFont-Black.ttf", 0, 1, 2.2, 1.6),
)
old = [int(l.split()[0]) for l in (HERE.parent.parent.parent / "ArtBackup/pixel_2026-12-26/Art/Font/font_px_glyphs.txt").read_text().split("\n")[1:] if l.strip()]

def symbol(cp, S):
    """a few signs the font lacks: drawn, S = supersampled cap height"""
    im = Image.new("L", (int(S * 1.3), int(S * 1.2)), 0); d = ImageDraw.Draw(im); w = S * .2
    if cp in (0x2192, 0x25B6): d.line([(S * .1, S * .55), (S * .8, S * .55)], fill=255, width=int(w)); d.polygon([(S * .62, S * .15), (S * 1.15, S * .55), (S * .62, S * .95)], fill=255)
    elif cp == 0x2190: d.line([(S * .4, S * .55), (S * 1.1, S * .55)], fill=255, width=int(w)); d.polygon([(S * .58, S * .15), (S * .05, S * .55), (S * .58, S * .95)], fill=255)
    elif cp in (0x2605, 0x2606): d.polygon([(S * .6 + math.cos(math.radians(-90 + i * 36)) * S * (.56 if i % 2 == 0 else .26), S * .6 + math.sin(math.radians(-90 + i * 36)) * S * (.56 if i % 2 == 0 else .26)) for i in range(10)], fill=255)
    else: return None
    return im

def pen(shape, rx, ry, down):
    """the spectrum of an ellipse (rx, ry) that is pulled down by `down`, centred on pixel 0,0"""
    h, w = shape; y = np.fft.fftfreq(h, 1 / h)[:, None]; x = np.fft.fftfreq(w, 1 / w)[None, :]
    dy = y - np.clip(y, 0, down)
    return np.fft.rfft2(((x / rx) ** 2 + (dy / ry) ** 2 <= 1).astype(np.float32))

def reach(free, seed):
    """the part of the mask `free` that is connected to `seed`: whole runs at a time, along the rows and the columns in turn"""
    n = -1
    while seed.sum() != n:
        n = seed.sum()
        for _ in range(2):
            start = free.copy(); start[:, 1:] &= ~free[:, :-1]; run = np.cumsum(start.ravel())
            seed = (free & (np.bincount(run, (seed & free).ravel()) > 0)[run].reshape(free.shape)).T; free = free.T
    return seed

def grow(im, spectrum):
    m = (np.asarray(im) > 127).astype(np.float32); m = np.fft.irfft2(np.fft.rfft2(m) * spectrum, m.shape) > .5
    seed = np.zeros_like(m); seed[0, 0] = True; holes = ~m & ~reach(~m, seed)
    while holes.any():                                  # pinholes in a letter would only be specks of the background
        seed = np.zeros_like(m); seed[tuple(np.argwhere(holes)[0])] = True; hole = reach(holes, seed); holes &= ~hole
        if hole.sum() < (HOLE * Q) ** 2: m |= hole
    return Image.fromarray((m * 255).astype(np.uint8))

def cut(im, sq):
    """crops to whole font pixels and shrinks to texels: (picture, xo, yo)"""
    b = im.getbbox(); x0, x1, y0, y1 = math.floor((b[0] - OX) * sq / Q), math.ceil((b[2] - OX) * sq / Q), math.floor((b[1] - OY) / Q), math.ceil((b[3] - OY) / Q)
    c = im.crop((round(x0 * Q / sq) + OX, y0 * Q + OY, round(x1 * Q / sq) + OX, y1 * Q + OY)).resize(((x1 - x0) * TX, (y1 - y0) * TX), Image.LANCZOS)
    return c, x0, ASC + y0

def bake(name, file, st, sq, width, down):
    f = ImageFont.truetype(str(HERE / file), round(PX)); size = (int(PX * 2.2), int(PX * 2)); adv = {}; parts = {}
    spectrum = pen(size[::-1], width * Q / sq, width * Q, down * Q)
    for cp in sorted(set(old) | set(range(32, 127))):
        im = Image.new("L", size, 0); sym = symbol(cp, CAP * Q) if cp > 126 else None
        if sym is not None: im.paste(sym, (OX, OY - int(CAP * Q * 1.1))); a = CAP * 1.15
        else: ImageDraw.Draw(im).text((OX, OY), chr(cp), font=f, fill=255, anchor="ls", stroke_width=round(st * SS)); a = f.getlength(chr(cp)) * sq / Q
        if cp == 32 or not im.getbbox(): adv[cp] = round(a + (cp != 32)); continue
        adv[cp] = round(a + (.8 if st else 0)); parts[cp, 0] = cut(im, sq); parts[cp, 1] = cut(grow(im, spectrum), sq)
    x = y = 3; row = 0; pos = {}
    for key, (c, _, _) in sorted(parts.items(), key=lambda p: (-p[1][0].height, p[0])):
        w, h = c.width // TX, c.height // TX
        if x + w + 3 > W: x, y, row = 3, y + row + 3, 0
        pos[key] = (x, y, w, h); x += w + 3; row = max(row, h)
    H = -(-(y + row + 3) // 8) * 8; atlas = Image.new("L", (W * TX, H * TX), 0); lines = []
    for key, (x, y, w, h) in pos.items(): atlas.paste(parts[key][0], (x * TX, y * TX))
    for cp in sorted(adv):
        g = [(*pos[cp, k], *parts[cp, k][1:]) if (cp, k) in pos else (0,) * 6 for k in (0, 1)]
        lines.append(" ".join(map(str, (cp, *g[0], adv[cp], *g[1]))))
    im = Image.new("RGBA", atlas.size, (255, 255, 255, 0)); im.putalpha(atlas); save(im, ART / f"Font/{name}.png")
    (ART / f"Font/{name}_glyphs.txt").write_text(f"{CAP} {ASC} {DESC} {LINE} {TX}\n" + "\n".join(lines), encoding="utf8"); print(name, im.size, len(lines))

for f in FONTS:
    if len(sys.argv) < 2 or f[0] in sys.argv[1:]: bake(*f)
