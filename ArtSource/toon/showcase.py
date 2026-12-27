"""Overview pictures for people: python showcase.py  -> Concept/ToonVector_v03/heroes.png, monsters.png and a GIF of the clips"""
import json, sys
from kit import *
OUT = ROOT / "Concept/ToonVector_v03"; OUT.mkdir(exist_ok=True); U = {i["id"]: i for i in json.loads((ART / "units.json").read_text())["items"]}; C_ = {}
def frame(uid, clip, i):
    u = U[uid]; t = C_.setdefault(uid, Image.open(ART / f"Units/{uid}.png").convert("RGBA")); a = u[clip]; x, y, w, h, ox, oy = u["rects"][(a["start"] + i % a["count"]) * 6:][:6]
    return t.crop((x, y, x + w, y + h)), ox - u["pivotX"] * u["fw"], oy - (1 - u["pivotY"]) * u["fh"]
def put(im, uid, clip, i, x, y, k=1.0):
    f, dx, dy = frame(uid, clip, i); f = f.resize((max(1, round(f.width * k)), max(1, round(f.height * k))), Image.LANCZOS) if k != 1 else f; im.paste(f, (round(x + dx * k), round(y + dy * k)), f)
H = [f"hero_{h}_f{f}" for f in (1, 2, 3, 4) for h in "knight axe blade bow mage hook necro tink heal luck".split()]; M = [u for u in U if u.startswith("mon_") and not U[u].get("front")]; B = [u for u in U if U[u].get("front")]
a = Image.new("RGB", (2100, 980), (134, 186, 88)); [put(a, h, "idle", 0, 105 + i % 10 * 208, 220 + i // 10 * 240) for i, h in enumerate(H)]; a.save(OUT / "heroes.png")
a = Image.new("RGB", (2100, 1500), (134, 186, 88)); [put(a, m, "idle", 0, 110 + i % 11 * 188, 200 + i // 11 * 235, .92) for i, m in enumerate(M)]; [put(a, m, "idle", 0, 160 + i * 295, 1440, .82) for i, m in enumerate(B)]; a.save(OUT / "monsters.png")
# one picture per unit for the page, so that a new drawing of one unit does not mark all the others as changed
HF = [(f.size, dx, dy) for f, dx, dy in (frame(q, "idle", 0) for q in H)]; HB = [max(q, round(max(v)) + 4) for q, v in zip((119, 184, 189, 38), zip(*((-dx, -dy, w + dx, h + dy) for (w, h), dx, dy in HF)))]      # all heroes in one frame, so the forms keep their sizes; it only grows when one no longer fits, or all pictures would count as changed
def single(uid):
    f, dx, dy = frame(uid, "idle", 0); l, t, r, b = HB if uid.startswith("hero_") else (16 - dx, 16 - dy, f.width + dx + 16, f.height + dy + 16); im = Image.new("RGBA", (round(l + r), round(t + b))); x, y = l, t; im.paste(f, (round(x + dx), round(y + dy)), f); (OUT / "units").mkdir(exist_ok=True); im.save(OUT / f"units/{uid}.png")
[single(q) for q in H + M + B]
row = ["hero_knight_f1", "hero_axe_f2", "hero_mage_f1", "hero_hook_f1", "mon_thorn_goblin", "mon_mire_tadling", "mon_howl_wolf"]; fs = []
seq = [("idle", i) for i in range(6)] * 2 + [("walk", i) for i in range(8)] * 2 + ([("attack", i) for i in (0, 1, 1, 2, 2, 3, 4, 5)] + [("idle", 0)]) * 2
for c, i in seq:
    im = Image.new("RGB", (1260, 330), (134, 186, 88)); [put(im, u, c, i, 90 + n * 178, 270, 1.05) for n, u in enumerate(row)]; fs.append(im.convert("P", palette=Image.ADAPTIVE, colors=128))
fs[0].save(OUT / "motion.gif", save_all=True, append_images=fs[1:], duration=85, loop=0); print("ok")
