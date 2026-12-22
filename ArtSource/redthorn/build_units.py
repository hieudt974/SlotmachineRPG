"""Render every hero form and monster into the game: python build_units.py [--prune]

Writes Assets/Resources/Art/Units/<id>.png (6 idle, 6 walk, 6 attack frames), <id>_icon.png (idle frames, square)
and Assets/Resources/Art/units.json (read by Art.Unit). --prune also removes unit art in that folder that this script did not make.
"""
import importlib, json, multiprocessing, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image
from forge import Forge
from rig import Pose, ground

ART = os.path.join(HERE, "..", "..", "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art")
MODS = ["heroes_knight", "heroes_axe", "heroes_blade", "heroes_bow", "heroes_mage", "foes_thorn", "foes_mire", "foes_sand",
        "heroes_hook", "heroes_heal", "heroes_tink", "heroes_necro", "heroes_luck", "foes_rock", "foes_howl", "foes_band", "foes_fort"]
W, H, OX, OY = 240, 190, 112, 150
PPU = 80 / 3            # 1 art pixel = 3 canvas units, the same grid as the backdrops and the UI
BIG = {"mon_thorn_shroom", "mon_thorn_boar", "mon_mire_hexer", "mon_mire_gnash", "mon_sand_golem", "mon_sand_scorpion", "mon_sand_tyrant",
       "mon_rock_geode", "mon_rock_foreman", "mon_rock_cinderjaw", "mon_howl_banshee", "mon_howl_werewolf", "mon_howl_moonfang",
       "mon_band_powder", "mon_band_duelist", "mon_band_raven", "mon_fort_shaman", "mon_fort_king"}


def render(fn, anim, i, shadow=True):
    c = Forge(W, H, OX, OY)
    p = Pose(anim, i)
    fn(c, p)
    if shadow:
        ground(c, getattr(fn, "shadow", 17), p.x * .6)
    return c.image()


def union(bbs):
    return min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs)


def build(job):
    mod, uid = job
    out = os.path.join(ART, "Units")
    fn = importlib.import_module(mod).FORMS[uid]
    fr = [render(fn, a, i) for a in ("idle", "walk", "attack") for i in range(6)]
    x0, y0, x1, y1 = union([f.getbbox() for f in fr])
    if x0 == 0 or y0 == 0 or x1 == W or y1 == H:
        print("CLIPPED", uid, (x0, y0, x1, y1))
    x0, y0, x1, y1 = x0 - 1, y0 - 1, x1 + 1, y1 + 1
    fw, fh = x1 - x0, y1 - y0
    cols = 9 if fw * 18 > 2048 else 18
    sheet = Image.new("RGBA", (fw * cols, fh * (18 // cols)))
    for k, f in enumerate(fr):
        sheet.paste(f.crop((x0, y0, x1, y1)), (k % cols * fw, k // cols * fh))
    sheet.save(os.path.join(out, uid + ".png"))
    bare = [render(fn, "idle", i, False) for i in range(6)]
    b = union([f.getbbox() for f in bare])
    side = max(b[2] - b[0], b[3] - b[1]) + 2
    side += side % 2
    cx = (b[0] + b[2]) // 2
    ix0, iy0 = cx - side // 2, b[3] + 1 - side
    ic = Image.new("RGBA", (side * 6, side))
    for i, f in enumerate(bare):
        ic.paste(f.crop((ix0, iy0, ix0 + side, iy0 + side)), (i * side, 0))
    ic.save(os.path.join(out, uid + "_icon.png"))
    if uid.startswith("hero_"):          # 48 x 48 bust for slot symbols and portraits
        t = bare[0].getbbox()
        s0 = max(0, min(10, (b[3] - b[1] - 48) // 2)) if uid[-1] in "34" else 1
        bare[0].crop((OX - 23, t[1] - 2 + s0, OX + 25, t[1] + 46 + s0)).save(os.path.join(out, uid + "_face.png"))
    an = lambda s, fps: {"start": s, "count": 6, "fps": fps}
    return {"id": uid, "big": uid in BIG, "fw": fw, "fh": fh, "cols": cols, "ppu": PPU, "scale": 1.0,
            "pivotX": (OX - x0) / fw, "pivotY": (y1 - OY) / fh, "topPx": OY - b[1], "halfWidthPx": min(OX - b[0], b[2] - OX),
            "icon": side, "iconBox": [b[0] - ix0, b[1] - iy0, b[2] - ix0, b[3] - iy0], "idle": an(0, 7), "walk": an(6, 11), "attack": an(12, 0)}


def main():
    out = os.path.join(ART, "Units")
    os.makedirs(out, exist_ok=True)
    jobs = [(m, u) for m in MODS for u in importlib.import_module(m).FORMS]
    with multiprocessing.Pool(min(8, os.cpu_count() or 1)) as pool:
        items = pool.map(build, jobs, 1)
    keep = {i["id"] + s for i in items for s in (".png", "_icon.png", "_face.png")}
    if "--prune" in sys.argv:
        for f in os.listdir(out):
            if (f[:-5] if f.endswith(".meta") else f) not in keep:
                os.remove(os.path.join(out, f))
    json.dump({"items": items}, open(os.path.join(ART, "units.json"), "w"), indent=1)
    print(len(items), "units", max(i["fw"] for i in items), max(i["fh"] for i in items))


if __name__ == "__main__":
    main()
