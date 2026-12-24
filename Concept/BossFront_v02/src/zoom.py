"""python zoom.py OUT boss index... : frames at 10x (0-2 walk, 3.. attack)"""
import sys, importlib
from PIL import Image
from kit import draw, ORG
m = importlib.import_module(sys.argv[2]); dk = getattr(m, 'DK', None); A = m.attack(); I = [int(a) for a in sys.argv[3:]]; W = Image.new('RGB', (len(I) * 860, 1000), '#7fa05a')
for n, i in enumerate(I):
    p, s = (m.walk(i), getattr(m, 'SHW', m.SH)) if i < 3 else (A[i - 3]['parts'] + A[i - 3]['fx'], A[i - 3]['shadow']); q = (draw(p, s, dk) if dk else draw(p, s)).crop((ORG[0] - 43, ORG[1] - 68, ORG[0] + 43, ORG[1] + 32)).resize((860, 1000), 0); W.paste(q, (n * 860, 0), q)
W.save(sys.argv[1])
