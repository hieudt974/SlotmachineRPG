"""python sheet.py OUT ZOOM boss... : walk and attack frames side by side"""
import sys, importlib
from PIL import Image
from kit import draw, ORG
def show(names, z, cols=7):
    ims = []
    for n in names:
        m = importlib.import_module(n); dk = getattr(m, 'DK', None); D = lambda p, s: draw(p, s, dk) if dk else draw(p, s)
        row = [D(m.walk(i), getattr(m, 'SHW', m.SH)) for i in range(3)] + [D(f['parts'] + f['fx'], f['shadow']) for f in m.attack()]; ims.append(row)
    w, h = 100, 112; H = sum(-(-len(r) // cols) for r in ims); W = Image.new('RGB', (cols * w * z, H * h * z), '#7fa05a'); y = 0
    for r in ims:
        for i, im in enumerate(r): q = im.crop((ORG[0] - 50, ORG[1] - 72, ORG[0] + 50, ORG[1] + 40)).resize((w * z, h * z), 0); W.paste(q, (i % cols * w * z, (y + i // cols) * h * z), q)
        y += -(-len(r) // cols)
    return W
if __name__ == '__main__': i = show(sys.argv[3:], int(sys.argv[2])); i.save(sys.argv[1]); print(i.size)
