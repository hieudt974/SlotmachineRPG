"""python preview.py heroes|foes out.png [filter] [clip] -> contact sheet of a module (clip: rest, idle, walk, attack, bash, power, whirl, sun, sky, dance, cast, sea, back)"""
import sys, importlib
import kit, rig
from rig import Pose, draw, replace
mod, out = sys.argv[1], sys.argv[2]; flt = sys.argv[3] if len(sys.argv) > 3 else ""; cl = sys.argv[4] if len(sys.argv) > 4 else "rest"
H = importlib.import_module(mod).H; cells, names = [], []
for n, u in H.items():
    if flt and not any(f in n for f in flt.split(",")): continue
    ps = {"rest": lambda: [Pose()], "back": lambda: [Pose(back=True)], "idle": lambda: rig.idle(u), "walk": lambda: rig.walk(u), "attack": lambda: rig.attack(u), "bash": rig.bash, "whirl": rig.whirl, "sun": rig.sun_call, "sky": rig.sky_shot, "dance": lambda: rig.shadow_dance(u), "sea": lambda: importlib.import_module("bo").sea_call(), "cast": lambda: rig.cast_loop(u), "skill": lambda: importlib.import_module("foes").skill_clip(u), "power": rig.power}[cl]()
    k = u.get("pv", .8)
    for i, p in enumerate(ps):
        cells.append((kit.g(draw(u, p), 150, 235, k), 300, 270)); names.append(n if i == 0 else "")
ims = kit.render(cells); cols = {"rest": 8, "back": 8, "walk": 8}.get(cl, len(ps) * (2 if len(ps) < 5 else 1))
kit.contact(ims, cols, 230, 215, out, names=names); print(len(ims))
