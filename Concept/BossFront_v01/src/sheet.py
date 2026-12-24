import sys, importlib
from PIL import Image
from kit import draw
def show(names, z=9):
    W = None; ims = []
    for n in names:
        m = importlib.import_module(n); ims.append([draw(p, sh) for p, sh in ((m.walk(0), (0, 1, 19, 4)), (m.walk(1), (0, 0, 18, 4)), (m.walk(2), (0, 1, 19, 4)), (m.windup(), (0, 0, 20, 4)), (m.strike(), (0, 1, 24, 6)))])
    W = Image.new('RGB', (5 * 84 * z, len(names) * 100 * z), '#7fa05a')
    for r, l in enumerate(ims):
        for c, i in enumerate(l): q = i.crop((13, 5, 97, 105)).resize((84 * z, 100 * z), 0); W.paste(q, (c * 84 * z, r * 100 * z), q)
    return W
if __name__ == '__main__': show(sys.argv[3:], int(sys.argv[2])).save(sys.argv[1])
