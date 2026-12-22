"""python preview.py <module> [out.png] [scale] [ids...] : contact sheet of every animation of a module's units."""
import importlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from forge import Forge
from rig import Pose, IDLE, WALK, ATTACK, ground
W, H, OX, OY = 240, 190, 112, 150

def frame(fn, anim, i, big=False):
    c = Forge(W, H, OX, OY)
    p = Pose(anim, i)
    fn(c, p)
    ground(c, getattr(fn, "shadow", 17), p.x * .6)
    return c.image()

if __name__ == "__main__":
    mod = importlib.import_module(sys.argv[1]); out = sys.argv[2]; sc = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    mode = sys.argv[4] if len(sys.argv) > 4 else "key"
    ids = sys.argv[5:] or list(mod.FORMS)
    fr = [("idle", 0), ("idle", 4), ("walk", 1), ("walk", 4), ("attack", 0), ("attack", 1), ("attack", 2), ("attack", 4)] if mode == "key" else [("idle", 0)] if mode == "still" else [(mode, i) for i in range(6)]
    rows = [[frame(mod.FORMS[u], a, i) for a, i in fr] for u in ids]
    if mode == "still": rows = [[r[0] for r in rows][k:k + 4] for k in range(0, len(rows), 4)]
    bb = None
    for r in rows:
        for im in r:
            b = im.getbbox()
            bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    w, h = bb[2] - bb[0] + 4, bb[3] - bb[1] + 4
    S = Image.new("RGBA", (w * max(len(r) for r in rows), h * len(rows)), (118, 158, 92, 255))
    for y, r in enumerate(rows):
        for x, im in enumerate(r):
            im = im.crop((bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2)); S.paste(im, (x * w, y * h), im)
    S.resize((S.width * sc, S.height * sc), 0).save(out)
