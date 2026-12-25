"""Bakes the label atlases Art/Font/font_px(b).png + _glyphs.txt from the ToonFont files (Be Vietnam Pro, OFL): rounded and a little condensed.
Glyph line: code x y w h xo yo advance, in font pixels; capitals are CAP pixels tall and there are TX texels per pixel."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
from kit import ART, save
CAP, TX, ASC, DESC, LINE, SQ, SS = 20, 4, 27, 7, 34, .885, 4
old = [int(l.split()[0]) for l in (HERE.parent.parent.parent / "ArtBackup/pixel_2026-12-26/Art/Font/font_px_glyphs.txt").read_text().split("\n")[1:] if l.strip()]
def symbol(cp, S):
    """a few signs the font lacks: drawn, S = supersampled cap height"""
    im = Image.new("L", (int(S * 1.3), int(S * 1.2)), 0); d = ImageDraw.Draw(im); w = S * .2
    if cp in (0x2192, 0x25B6): d.line([(S * .1, S * .55), (S * .8, S * .55)], fill=255, width=int(w)); d.polygon([(S * .62, S * .15), (S * 1.15, S * .55), (S * .62, S * .95)], fill=255)
    elif cp == 0x2190: d.line([(S * .4, S * .55), (S * 1.1, S * .55)], fill=255, width=int(w)); d.polygon([(S * .58, S * .15), (S * .05, S * .55), (S * .58, S * .95)], fill=255)
    elif cp in (0x2605, 0x2606):
        import math; d.polygon([(S * .6 + math.cos(math.radians(-90 + i * 36)) * S * (.56 if i % 2 == 0 else .26), S * .6 + math.sin(math.radians(-90 + i * 36)) * S * (.56 if i % 2 == 0 else .26)) for i in range(10)], fill=255)
    else: return None
    return im
for name, file, st in (("font_px", "ToonFont-ExtraBold.ttf", 1.1), ("font_pxb", "ToonFont-Black.ttf", 1.5)):
    px = CAP * TX * SS / .74; f = ImageFont.truetype(str(HERE / file), round(px)); base = 400 * SS // 4; q = SS * TX; miss = f.getmask("\uffff").getbbox(); G = []
    for cp in sorted(set(old) | set(range(32, 127))):
        ch = chr(cp); adv = f.getlength(ch) * SQ / q; s = st * SS; im = Image.new("L", (int(px * 2.2), int(px * 2)), 0); o = int(px * .4)
        sym = symbol(cp, CAP * q) if cp > 126 else None
        if sym is not None: im.paste(sym, (o, int(px * 1.2) - int(CAP * q * 1.1))); adv = CAP * 1.15
        else: ImageDraw.Draw(im).text((o, int(px * 1.2)), ch, font=f, fill=255, anchor="ls", stroke_width=round(s))
        b = im.getbbox()
        if not b or cp == 32: G.append((cp, None, 0, 0, round(adv + (1 if cp != 32 else 0)))); continue
        # snap the box to whole font pixels, then shrink to texels
        x0, x1 = (b[0] - o) * SQ / q, (b[2] - o) * SQ / q; y0, y1 = (b[1] - int(px * 1.2)) / q, (b[3] - int(px * 1.2)) / q; import math
        X0, X1, Y0, Y1 = math.floor(x0), math.ceil(x1), math.floor(y0), math.ceil(y1); c = im.crop((round(X0 * q / SQ) + o, Y0 * q + int(px * 1.2), round(X1 * q / SQ) + o, Y1 * q + int(px * 1.2))).resize(((X1 - X0) * TX, (Y1 - Y0) * TX), Image.LANCZOS)
        G.append((cp, c, X0, ASC + Y0, round(adv + .8)))
    W = 384; x = y = 3; row = 0; out = []; pos = {}
    for cp, c, xo, yo, adv in sorted(G, key=lambda g: -(g[1].height if g[1] else 0)):
        w, h = (c.width // TX, c.height // TX) if c else (0, 0)
        if x + w + 3 > W: x, y, row = 3, y + row + 3, 0
        pos[cp] = (x, y, c); out.append((cp, x, y, w, h, xo, yo, adv)); x += w + 3; row = max(row, h)
    H = -(-(y + row + 3) // 8) * 8; a = Image.new("L", (W * TX, H * TX), 0)
    for cp, (x, y, c) in pos.items():
        if c: a.paste(c, (x * TX, y * TX))
    im = Image.new("RGBA", a.size, (255, 255, 255, 0)); im.putalpha(a); save(im, ART / f"Font/{name}.png")
    (ART / f"Font/{name}_glyphs.txt").write_text(f"{CAP} {ASC} {DESC} {LINE} {TX}\n" + "\n".join(" ".join(map(str, g)) for g in sorted(out)), encoding="utf8"); print(name, im.size, len(out), "0:", [g for g in out if g[0] == 48])
