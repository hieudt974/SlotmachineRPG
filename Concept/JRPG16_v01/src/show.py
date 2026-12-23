"""python show.py out.png scale cols module [id ...]: contact sheet for checking work."""
import sys, importlib
from body import *
from PIL import Image, ImageDraw


def render(fn, sh=True):
    c = new(230, 190, 105, 172)
    fn(c); c.finish()
    if getattr(fn, "halo", None): c.halo(fn.halo)
    if sh: shadow(c, getattr(fn, "sh", 19), 2)
    return c.image()


if __name__ == "__main__":
    out, sc, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    F = {}
    for m in sys.argv[4].split(","): F.update(importlib.import_module(m).F)
    ids = sys.argv[5:] or list(F)
    im = [render(F[i]) for i in ids]
    bb = [i.getbbox() for i in im]
    for i, b in zip(ids, bb):
        if b[0] < 1 or b[1] < 1 or b[2] > 229 or b[3] > 189: print("CLIP", i, b)
    x0, y0, x1, y1 = min(b[0] for b in bb) - 3, min(b[1] for b in bb) - 3, max(b[2] for b in bb) + 3, max(b[3] for b in bb) + 3
    w, h = x1 - x0, y1 - y0
    S = Image.new("RGB", (w * cols, h * -(-len(im) // cols)), (38, 36, 48))
    for k, i in enumerate(im):
        q = i.crop((x0, y0, x1, y1)); S.paste(q, (k % cols * w, k // cols * h), q)
    S.resize((S.width * sc, S.height * sc), 0).save(out); print(S.size, [(i, b[3] - b[1]) for i, b in zip(ids, bb)])
