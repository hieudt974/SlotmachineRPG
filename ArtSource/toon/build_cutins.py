"""Evolution cut-ins: draws the layers of all heroes and forms (cutin_art.py) into one sheet each, Art/Cutin/<hero>_f<n>.png and fx.png, and writes what happens (cutin_acts.py) to Art/cutins.json.
python build_cutins.py [hero,hero | fx | acts]          acts: only the json, when no drawing changed (1 s)
python build_cutins.py all                              everything, in 4 processes side by side (40 s)
python build_cutins.py view OUT.html [FIELD]            a page that plays all of them with the files of the game; FIELD: screenshot 1080 x 1920 behind it
"""
import base64, io, json, re, subprocess, sys
from PIL import Image
from kit import *
import cutin_art as A, cutin_acts as T
U, UFX, DIR = 3.0, 1.9, ART / "Cutin"          # texels per unit: heroes, things that fly (they are quick)

def sheets():
    m = ART / "cutins.json"; return {s["id"]: s for s in json.loads(m.read_text(encoding="utf8"))["sheets"]} if m.exists() else {}
def draw(only):
    todo = [(f"{h}_f{n}", None) for h in A.FORMS for n in range(1, 5) if not only or h in only] + ([("fx", None)] if not only or "fx" in only else []); used = {(s["s"], q) for c in T.CUTS for l in ("fig", "inner", "front", "back") for s in c[l] for q in (s.get("n") or "").split(",") if s["k"] in ("lay",)} | {("fx", q) for c in T.CUTS for l in ("fig", "inner", "front", "back") for s in c[l] if s["k"] == "burst" for q in s["n"].split(",")} | {("fx", "hit")}
    G = []
    for sid, _ in todo:
        a = A.props() if sid == "fx" else A.FORMS[sid[:-3]](int(sid[-1]))
        for n, s in a.items():
            if (sid, n) in used: G.append(dict(name=f"{sid}:{n}", sid=sid, n=n, svgs=[s], k=UFX if sid == "fx" else U, reach=(480, 500, 480, 420)))
    render_tight(G, workers=3); out = {}
    for sid, _ in todo:
        g_ = [g for g in G if g["sid"] == sid]
        if not g_: continue                # Nyx is only seen in the dark before she evolves the first time
        sheet, r = pack([g["ims"][0] for g in g_], maxw=2048 if sid != "fx" else 2040, margin=2); names, rects = [], []
        for i, g in enumerate(g_): q = r[i * 6:i * 6 + 6]; names.append(g["n"]); rects += [*q[:4], q[4] - g["at"][0], q[5] - g["at"][1]]
        save(sheet, DIR / f"{sid}.png"); out[sid] = dict(id=sid, unit=UFX if sid == "fx" else U, names=names, rects=rects); print(sid, sheet.size, len(names))
    return out
def write(new):
    sh = {**sheets(), **new}; bad = set(); [s.setdefault("unit", UFX if k == "fx" else U) for k, s in sh.items()]
    for c in T.CUTS:
        for l in ("fig", "inner", "front", "back"):
            for s in c[l]:
                for q in (s.get("n") or "").split(","):
                    if q and q not in sh.get("fx" if s["k"] == "burst" else s["s"], {}).get("names", []): bad.add((c["id"], s.get("s", "fx"), q))
    assert not bad, sorted(bad)
    order = [f"{h}_f{n}" for h in A.FORMS for n in range(1, 5)] + ["fx"]; (ART / "cutins.json").write_text(json.dumps(dict(cuts=T.CUTS, sheets=[sh[k] for k in order if k in sh]), separators=(",", ":")), encoding="utf8", newline="\n"); print(len(T.CUTS), "cuts,", (ART / "cutins.json").stat().st_size // 1024, "KB")
def view(out, field=None):
    uri = lambda im, q=86: "data:image/webp;base64," + base64.b64encode((lambda b: (im.save(b, "WEBP", quality=q, method=3), b.getvalue())[1])(io.BytesIO())).decode()
    d = json.loads((ART / "cutins.json").read_text(encoding="utf8")); d["tex"] = {s["id"]: uri(Image.open(DIR / f"{s['id']}.png").convert("RGBA")) for s in d["sheets"]}; d["field"] = uri(Image.open(field).convert("RGB"), 80) if field else ""
    db = (ROOT / "SlotBattlerUnity/SlotBattler/Assets/Scripts/Core/Db.cs").read_text(encoding="utf8"); d["names"] = {}
    for n, art, forms in re.findall(r'H\("H_\w+", "(\w+)", "[^"]*", "hero_(\w+)".*?new\[\] \{ ([^}]*) \}', db, re.S): f = re.findall(r'"([^"]+)"', forms); d["names"].update({f"{art}_f{i + 1}": [n, f[i]] for i in range(4)})
    font = base64.b64encode((HERE / "font/ToonFont-Black.ttf").read_bytes()).decode(); h = (HERE / "cutin_view.html").read_text(encoding="utf8").replace("/*DATA*/null", json.dumps(d)).replace("/*FONT*/", font); pathlib.Path(out).write_text(h, encoding="utf8"); print("view", len(h) // 1024, "KB")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["view"]: view(*a[1:3])
    elif a == ["acts"]: write({})
    elif a == ["all"]:
        parts = ["knight,axe,fx", "blade,bow,mage", "hook,necro,tink", "heal,luck"]; ps = [subprocess.Popen([sys.executable, __file__, "part", p]) for p in parts]; assert not any([p.wait() for p in ps])
        new = {}; [new.update(json.loads(f.read_text(encoding="utf8"))) or f.unlink() for f in TMP.glob("cutin_part_*.json")]; write(new)
    elif a[:1] == ["part"]: d = draw(a[1].split(",")); (TMP / f"cutin_part_{a[1].replace(',', '_')}.json").write_text(json.dumps(d), encoding="utf8")
    else: write(draw(a[0].split(",") if a else None))
