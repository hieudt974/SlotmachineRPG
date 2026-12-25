"""Builds every unit: Art/Units (sheets, icons, faces, units.json), Art/Slot (hero symbols), Art/Home/Walk (back view of the march).
python build_units.py [filter,filter]      a filter only redraws matching units and keeps the rest of units.json
python build_units.py shard=0/4 [filter]   one of 4 independent parts (run them side by side), then: python build_units.py merge
"""
import json, math, sys, time
import rig
from kit import *
from rig import Pose, draw, replace
import heroes, foes

TILE = 125                 # drawing units per tile of the field
A1 = sys.argv[1] if len(sys.argv) > 1 else ""
shard = tuple(map(int, A1[6:].split("/"))) if A1.startswith("shard=") else None
flt = A1.split(",") if A1 and not shard and A1 != "merge" else sys.argv[2].split(",") if shard and len(sys.argv) > 2 else None
mf = ART / "units.json"
U = {**{"hero_" + k: v for k, v in heroes.H.items()}, **{("" if k.startswith("sum_") else "mon_") + k: v for k, v in foes.H.items()}}
bare = lambda u: {k: v for k, v in u.items() if k not in ("R", "L", "hc", "over", "tail")}

def clips(u, name):
    c = {"idle": rig.idle(u), "walk": rig.walk(u), "attack": rig.attack(u)}
    if u.get("boss"): c["skill"] = foes.skill_clip(u)
    if name.startswith("hero_knight") and name[-1] != "1": c["shieldBash"] = rig.bash()
    if name.startswith("hero_bow") and name[-1] != "1": c["powerShot"] = rig.power()
    return c

def main():
    t0 = time.time(); names = [n for i, n in enumerate(U) if (not flt or any(f in n for f in flt)) and (not shard or i % shard[1] == shard[0])]; G = []; jobs = []
    for n in names:
        u = U[n]; boss = u.get("boss"); ppu = 64 if boss else 80; k = ppu / TILE * u.get("scale", 1); reach = (700, 800, 1000, 300) if boss else (420, 480, 520, 230); cs = clips(u, n); KI = 3 if n.startswith("hero_") else 2
        def grp(svgs, k, r=reach): G.append(dict(name=n, svgs=svgs, k=k, reach=r)); return G[-1]
        ik = (.13 if boss else .32 * min(1.25, u.get("scale", 1))) * KI; noshadow = u if boss else {**u, "noshadow": 1}
        j = dict(n=n, u=u, ppu=ppu, KI=KI, clips={c: len(v) for c, v in cs.items()}, main=grp([draw(u, p) for v in cs.values() for p in v], k), body=grp([draw({**bare(u), "noshadow": 1}, Pose())], k), icon=grp([draw(noshadow, p) for p in cs["idle"]], ik))
        if n.startswith("hero_"): j["face"] = grp([clip(R(-420, -480, 940, 452, 0), draw({**bare(u), "feet": None, "noshadow": 1, "behind": None}, Pose()))], 1.5); j["walk"] = [(g(draw({**u, "noshadow": 1}, replace(p, back=True)), 168, 252, .967), 336, 288) for p in cs["walk"]]
        jobs.append(j)
    render_tight(G, workers=3 if shard else 5); W = [c for j in jobs for c in j.get("walk", ())]; wi = iter(render(W, workers=3)) if W else None
    print(len(names), "units drawn in %.0fs" % (time.time() - t0)); items = {}
    for j in jobs:
        n, u, KI = j["n"], j["u"], j["KI"]; m, bd, ic = j["main"], j["body"], j["icon"]; fw, fh = m["ims"][0].size; ox, oy = m["at"]
        sheet, rects = pack(m["ims"], margin=7 if n.startswith("hero_") else 0); save(sheet, ART / f"Units/{n}.png"); b = bd["ims"][0].getbbox()
        ib = [im.getbbox() for im in ic["ims"]]; a0, b0, a1, b1 = min(q[0] for q in ib), min(q[1] for q in ib), max(q[2] for q in ib), max(q[3] for q in ib)     # one square for all idle frames
        side = -(-(max(a1 - a0, b1 - b0) + 2 * KI) // (KI * 4)) * KI * 4; px, py = a0 - (side - (a1 - a0)) // 2, b1 + KI - side; st = Image.new("RGBA", (side * len(ib), side))
        for q, im in enumerate(ic["ims"]): st.paste(im.crop((px, py, px + side, py + side)), (q * side, 0))
        save(st, ART / f"Units/{n}_icon.png")
        it = dict(id=n, big=bool(u.get("big")), fw=fw, fh=fh, cols=1, ppu=j["ppu"], scale=1.0, pivotX=ox / fw, pivotY=1 - oy / fh, topPx=round(bd["at"][1] - b[1]), halfWidthPx=round((b[2] - b[0]) * .42), icon=side // KI, iconK=KI,
                  iconBox=[(a0 - px) // KI, (b0 - py) // KI, -(-(a1 - px) // KI), -(-(b1 - py) // KI)], iconFoot=[(ic["at"][0] - px) / KI, (ic["at"][1] - py) / KI], rects=rects)
        if u.get("front"): it["front"] = True
        at = 0
        for c, v in j["clips"].items(): it[c] = dict(start=at, count=v, fps={"idle": 7, "walk": 9 if u.get("boss") else 13}.get(c, 0)); at += v
        if u.get("boss"): it["skill"].update(hit=u["skill"][2], ms=u["skill"][3])
        items[n] = it
        if "face" in j:
            f = j["face"]["ims"][0]; f = f.crop(f.getbbox())
            for size, path, mg in ((144, f"Units/{n}_face.png", 3),) + (((162, f"Slot/{n[:-3]}.png", 6),) if n.endswith("_f1") else ()):
                s = min((size - 2 * mg) / f.width, (size - mg) / f.height, 1.0); q = f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS); o = Image.new("RGBA", (size, size)); o.paste(q, ((size - q.width) // 2, size - q.height)); save(pad4(o), ART / path)
            w = Image.new("RGBA", (336 * 8, 288))
            for q in range(8): w.paste(next(wi), (q * 336, 0))
            save(w, ART / f"Home/Walk/{n}.png")
    if shard: (TMP / f"units_{shard[0]}.json").write_text(json.dumps(items), encoding="utf8")
    else: merge([items])
    print("done %.0fs" % (time.time() - t0))

def merge(parts):
    items = {i["id"]: i for i in json.loads(mf.read_text(encoding="utf8"))["items"]}
    for p in parts: items.update(p)
    lost = [n for n in U if "iconK" not in items.get(n, {})]
    mf.write_text(json.dumps({"items": [items[i] for i in U if i in items]}), encoding="utf8"); print(len(items), "units in units.json, still pixel art:", lost)

if A1 == "merge":
    fs = sorted(TMP.glob("units_*.json")); merge([json.loads(f.read_text(encoding="utf8")) for f in fs]); [f.unlink() for f in fs]
else: main()
