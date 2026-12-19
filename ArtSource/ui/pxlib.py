"""Shared pixel-art helpers for the Slot Battler UI / environment art generators.
All art is authored at 1x with the ENDESGA-32 palette and saved as RGBA PNG.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\AI Project\SlotBattler"
ART = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art")
PREV = os.path.join(ROOT, "ArtSource", "previews")


def H(s, a=255):
    s = s.lstrip('#')
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


# ENDESGA-32, one char per colour (used by the ASCII sprites)
CH = {
    'K': '181425', 'k': '262b44', 'n': '3a4466', 's': '5a6988', 'g': '8b9bb4', 'l': 'c0cbdc', 'W': 'ffffff',
    'r': 'a22633', 'R': 'e43b44', 'P': 'ff0044', 'o': 'f77622', 'O': 'feae34', 'Y': 'fee761',
    'G': '63c74d', 'e': '3e8948', 'd': '265c42', 't': '193c3e',
    'b': '124e89', 'B': '0099db', 'C': '2ce8f5',
    'v': '68386c', 'V': 'b55088', 'p': 'f6757a', 'h': 'e8b796', 'c': 'c28569',
    '1': 'be4a2f', '2': 'd77643', '3': 'ead4aa', '4': 'e4a672', '5': 'b86f50', '6': '733e39', '7': '3e2731',
}
C = {k: H(v) for k, v in CH.items()}
K = C['K']
PALETTE = set(C.values())


def new(w, h, c=None):
    a = np.zeros((h, w, 4), np.uint8)
    if c is not None:
        a[:, :] = c
    return a


def col(c):
    if isinstance(c, str):
        return C[c] if len(c) == 1 else H(c)
    return c


def px(a, x, y, c):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col(c)


def rect(a, x0, y0, x1, y1, c):
    """inclusive rectangle"""
    x0, y0 = max(x0, 0), max(y0, 0)
    if x1 < x0 or y1 < y0:
        return
    a[y0:y1 + 1, x0:x1 + 1] = col(c)


def hl(a, x0, x1, y, c):
    rect(a, x0, y, x1, y, c)


def vl(a, x, y0, y1, c):
    rect(a, x, y0, x, y1, c)


CORNERS = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1]}


def rrect(a, x0, y0, x1, y1, c, r=2, tl=True, tr=True, bl=True, br=True):
    """inclusive rounded rectangle (pixel corners)"""
    c = col(c)
    ins = CORNERS[r]
    h = y1 - y0 + 1
    for i in range(h):
        y = y0 + i
        l = rr = 0
        if i < len(ins):
            if tl: l = ins[i]
            if tr: rr = ins[i]
        j = h - 1 - i
        if j < len(ins):
            if bl: l = max(l, ins[j])
            if br: rr = max(rr, ins[j])
        if 0 <= y < a.shape[0]:
            a[y, max(x0 + l, 0):x1 + 1 - rr] = c


def sprite(rows, extra=None):
    """ASCII rows -> RGBA array. '.' or ' ' = transparent."""
    if isinstance(rows, str):
        rows = [r for r in rows.split('\n') if r.strip() != '']
        rows = [r.strip() for r in rows]
    w = max(len(r) for r in rows)
    a = new(w, len(rows))
    cm = dict(C)
    if extra:
        cm.update({k: col(v) for k, v in extra.items()})
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            a[y, x] = cm[ch]
    return a


def outline(a, c=K, diag=False):
    """Add 1px outline around opaque pixels (image must have a free 1px margin, or use pad first)."""
    c = col(c)
    m = a[:, :, 3] > 0
    n = np.zeros_like(m)
    n[1:, :] |= m[:-1, :]
    n[:-1, :] |= m[1:, :]
    n[:, 1:] |= m[:, :-1]
    n[:, :-1] |= m[:, 1:]
    if diag:
        n[1:, 1:] |= m[:-1, :-1]
        n[1:, :-1] |= m[:-1, 1:]
        n[:-1, 1:] |= m[1:, :-1]
        n[:-1, :-1] |= m[1:, 1:]
    out = a.copy()
    out[n & ~m] = c
    return out


def center(a, w, h, dx=0, dy=0):
    """place sprite centred on a w x h transparent canvas"""
    out = new(w, h)
    sh, sw = a.shape[:2]
    x = (w - sw) // 2 + dx
    y = (h - sh) // 2 + dy
    blit(out, a, x, y)
    return out


def icon(rows, w=16, h=16, dx=0, dy=0, extra=None, ol=True):
    s = sprite(rows, extra)
    a = center(s, w, h, dx, dy)
    if ol:
        a = outline(a)
    return a


def blit(dst, src, x, y):
    sh, sw = src.shape[:2]
    dh, dw = dst.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + sw, dw), min(y + sh, dh)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    d = dst[y0:y1, x0:x1].astype(np.float32)
    sa = s[:, :, 3:4] / 255.0
    da = d[:, :, 3:4] / 255.0
    oa = sa + da * (1 - sa)
    rgb = np.where(oa > 0, (s[:, :, :3] * sa + d[:, :, :3] * da * (1 - sa)) / np.maximum(oa, 1e-6), 0)
    dst[y0:y1, x0:x1, :3] = np.round(rgb).astype(np.uint8)
    dst[y0:y1, x0:x1, 3:4] = np.round(oa * 255).astype(np.uint8)


def flip_h(a):
    return a[:, ::-1].copy()


def flip_v(a):
    return a[::-1].copy()


def recolor(a, mapping):
    out = a.copy()
    for k, v in mapping.items():
        ck, cv = col(k), col(v)
        m = np.all(a == np.array(ck, np.uint8), axis=2)
        out[m] = cv
    return out


def save(a, folder, name):
    d = os.path.join(ART, folder)
    os.makedirs(d, exist_ok=True)
    Image.fromarray(a, 'RGBA').save(os.path.join(d, name + '.png'))
    return a


def nine(a, b, w, h):
    """9-slice stretch preview (nearest), b = border px"""
    if isinstance(b, int):
        b = (b, b, b, b)  # l, t, r, btm
    l, t, r, bt = b
    sh, sw = a.shape[:2]
    out = new(w, h)
    xs = [(0, l, 0, l), (l, sw - r, l, w - r), (sw - r, sw, w - r, w)]
    ys = [(0, t, 0, t), (t, sh - bt, t, h - bt), (sh - bt, sh, h - bt, h)]
    for (sy0, sy1, dy0, dy1) in ys:
        for (sx0, sx1, dx0, dx1) in xs:
            part = a[sy0:sy1, sx0:sx1]
            if dx1 <= dx0 or dy1 <= dy0:
                continue
            im = Image.fromarray(part, 'RGBA').resize((dx1 - dx0, dy1 - dy0), Image.NEAREST)
            out[dy0:dy1, dx0:dx1] = np.asarray(im)
    return out


def sheet(items, path, scale=5, cols=8, bg='3a4466', label=True, pad=6):
    """items: list of (name, array). Writes a labelled contact sheet."""
    bgc = H(bg)
    font = ImageFont.load_default()
    lab_h = 12 if label else 0
    cw = max(max(a.shape[1] * scale for _, a in items), 60 if label else 0) + pad * 2
    rows = []
    for i in range(0, len(items), cols):
        rows.append(items[i:i + cols])
    row_h = [max(a.shape[0] * scale for _, a in r) + pad * 2 + lab_h for r in rows]
    W = cw * min(cols, len(items))
    Ht = sum(row_h)
    im = Image.new('RGBA', (W, Ht), bgc)
    dr = ImageDraw.Draw(im)
    y = 0
    for r, rh in zip(rows, row_h):
        for i, (name, a) in enumerate(r):
            s = Image.fromarray(a, 'RGBA').resize((a.shape[1] * scale, a.shape[0] * scale), Image.NEAREST)
            x = i * cw + (cw - s.width) // 2
            im.alpha_composite(s, (x, y + pad))
            if label:
                dr.text((i * cw + 3, y + rh - lab_h - 2), name[:int(cw / 6)], fill=(255, 255, 255, 255), font=font)
        y += rh
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.convert('RGB').save(path)


def check_palette(a, name=''):
    """returns list of off-palette opaque colours"""
    m = a[:, :, 3] == 255
    cols = set(map(tuple, a[m].reshape(-1, 4)))
    return [c for c in cols if c not in PALETTE]
