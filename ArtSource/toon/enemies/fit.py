"""python -m enemies.fit   (from ArtSource/toon) after a body changed its outline: measures every body without weapon, hands and tail -> fit.json"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import render
from rig import Pose
from enemies import roster

names = list(roster.UNITS)
K = .3
out = {}
for th in (1,):
    cells = [(f'<g transform="translate(180 300) scale({K})">{roster.figure(roster.UNITS[n], Pose(), roster.RADIUS[n] * 500 / 760, True)}</g>', 360, 330) for n in names]
    for n, im in zip(names, render(cells)):
        x0, y0, x1, y1 = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
        w, h = (x1 - x0) / K, (y1 - y0) / K
        out[n] = round(h + min(w, h), 1)
pathlib.Path(__file__).with_name("fit.json").write_text(json.dumps(out, indent=1))
print(out)
