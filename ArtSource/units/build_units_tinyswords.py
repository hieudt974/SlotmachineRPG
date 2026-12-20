"""Build the unit sprite sheets from the Tiny Swords packs (Pixel Frog) in Assets/3rdPartyAsset.

For every unit id the game uses (hero_* / mon_*) this writes
  Assets/Resources/Art/Units/<id>.png       idle + walk + attack frames in a grid, one cell size per unit
  Assets/Resources/Art/Units/<id>_icon.png  every idle frame cropped square, in a row (portraits, slot symbols)
and the manifest Assets/Resources/Art/units.json that Art.Unit() reads.

Frames keep the source pixels (no rescale). Every frame of a unit is cut from the source cell with the same
rectangle (union of all its frames), so the feet stay on one spot and the pivot is the same for all frames.

Units without a matching character in the packs use another character in a different colour for now
(marked TEMP in MAP).

Heroes also get one sheet per merge tier, <id>_t2.png .. <id>_t7.png, with exactly the frames of the base sheet
(same grid, so the manifest entry is shared): every frame is redrawn by tier_frame() with a metal rim around the
body and, from tier 5, gilded steel. The base sheet is tier 1.

Run:  python -I ArtSource/units/build_units_tinyswords.py
"""
import json
import os
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets")
FREE = os.path.join(ASSETS, "3rdPartyAsset", "Tiny Swords (Free Pack)", "Units")
GOB = os.path.join(ASSETS, "3rdPartyAsset", "Tiny Swords (Update 010)- character ok", "Factions", "Goblins", "Troops")
OUT = os.path.join(ASSETS, "Resources", "Art", "Units")
MANIFEST = os.path.join(ASSETS, "Resources", "Art", "units.json")

PPU = 52           # source px per world unit: a Warrior (89 px with plume) stands ~1.7 units tall
BIG_MUL = 1.4      # elites and bosses are drawn this much larger
MAX_W = 4096       # texture import limit (Editor/ArtImport.cs)
OWN = os.path.join(ROOT, "ArtSource", "units")   # our own sheets, drawn with the pixel-art-studio skill


def free(cls_file):
    return lambda c: os.path.join(FREE, f"{c} Units", cls_file)


def own(name, anim):
    return lambda c: os.path.join(OWN, name, anim + ".png")


def gob(kind):
    return lambda c: os.path.join(GOB, kind, c, f"{kind}_{c}.png")


# Each anim: (path(colour), cell, row or None for a strip, fps). Strips use every non-empty cell.
CLASSES = {
    "warrior": {"cell": 192, "idle": (free("Warrior/Warrior_Idle.png"), None, 8),
                "walk": (free("Warrior/Warrior_Run.png"), None, 10),
                "attack": (free("Warrior/Warrior_Attack1.png"), None, 0)},
    "archer": {"cell": 192, "idle": (free("Archer/Archer_Idle.png"), None, 8),
               "walk": (free("Archer/Archer_Run.png"), None, 8),
               "attack": (free("Archer/Archer_Shoot.png"), None, 0)},
    # the Lancer is drawn smaller than the others and its spear sticks far up: larger scale, fixed icon box
    "lancer": {"cell": 320, "scale": 1.2, "icon": 84, "idle": (free("Lancer/Lancer_Idle.png"), None, 10),
               "walk": (free("Lancer/Lancer_Run.png"), None, 10),
               "attack": (free("Lancer/Lancer_Right_Attack.png"), None, 0)},
    "monk": {"cell": 192, "idle": (free("Monk/Idle.png"), None, 8),
             "walk": (free("Monk/Run.png"), None, 8),
             "attack": (free("Monk/Heal.png"), None, 0)},
    "pawn_axe": {"cell": 192, "idle": (free("Pawn/Pawn_Idle Axe.png"), None, 8),
                 "walk": (free("Pawn/Pawn_Run Axe.png"), None, 10),
                 "attack": (free("Pawn/Pawn_Interact Axe.png"), None, 0)},
    "pawn_knife": {"cell": 192, "idle": (free("Pawn/Pawn_Idle Knife.png"), None, 8),
                   "walk": (free("Pawn/Pawn_Run Knife.png"), None, 10),
                   "attack": (free("Pawn/Pawn_Interact Knife.png"), None, 0)},
    "torch": {"cell": 192, "idle": (gob("Torch"), 0, 8), "walk": (gob("Torch"), 1, 10), "attack": (gob("Torch"), 2, 0)},
    "tnt": {"cell": 192, "idle": (gob("TNT"), 0, 8), "walk": (gob("TNT"), 1, 10), "attack": (gob("TNT"), 2, 0)},
    # goblin wolf rider: our own art (goblin_wolf_rider/build.py), chunkier pixels than Tiny Swords, so drawn 1.6x;
    # the paws stand 4 px above the bottom of its shadow
    "wolf_rider": {"cell": 80, "scale": 1.6, "scale_enemies": True, "feet": 4, "idle": (own("goblin_wolf_rider", "idle"), None, 8),
                   "walk": (own("goblin_wolf_rider", "walk"), None, 10),
                   "attack": (own("goblin_wolf_rider", "attack"), None, 0)},
    "barrel": {"cell": 128, "idle": (gob("Barrel"), 2, 2), "walk": (gob("Barrel"), 3, 10), "attack": (gob("Barrel"), 4, 0)},
}

# enemies drawn from the user's concepts (concept_units/build.py): one class per unit, with the draw scale that
# makes their body as tall as a Tiny Swords soldier
CONCEPT = os.path.join(OWN, "concept_units", "out")
_cs = os.path.join(CONCEPT, "scales.json")
CONCEPT_UNITS = json.load(open(_cs, encoding="utf-8")) if os.path.exists(_cs) else {}
for _uid, _c in CONCEPT_UNITS.items():
    CLASSES["c_" + _uid] = {"cell": _c["cell"], "scale": _c["scale"], "scale_enemies": True, "feet": _c["feet"],
                            **{a: ((lambda a, u: lambda c: os.path.join(CONCEPT, u, a + ".png"))(a, _uid), None,
                                   {"idle": 6, "walk": 10, "attack": 0}[a]) for a in ("idle", "walk", "attack")}}

# id -> (class, colour, big). Heroes: Blue / Yellow / Purple. Enemies: Red / Black, elites Purple / Black, bosses Yellow.
MAP = {
    "hero_banner_guard": ("warrior", "Blue", False),
    "hero_whirl_axe": ("pawn_axe", "Blue", False),
    "hero_blastcap": ("tnt", "Blue", False),
    "hero_prism_caster": ("monk", "Purple", False),
    "hero_dawn_mystic": ("monk", "Yellow", False),
    "hero_frost_matron": ("monk", "Blue", False),
    "hero_gulp_ooze": ("barrel", "Blue", False),           # TEMP: no slime in the packs
    "hero_veilknife": ("pawn_knife", "Purple", False),
    "hero_vial_tosser": ("tnt", "Yellow", False),
    "hero_storm_colossus": ("monk", "Black", False),
    "hero_tidebreaker": ("lancer", "Blue", False),
    "hero_spark_sage": ("archer", "Blue", False),

    "mon_melee_basic": ("torch", "Red", False),
    "mon_melee_shield": ("warrior", "Black", False),
    "mon_melee_spear": ("lancer", "Red", False),
    "mon_ranger_bow": ("archer", "Red", False),
    "mon_thief_dagger": ("pawn_knife", "Red", False),
    "mon_wolf_basic": ("wolf_rider", "", False),

    "mon_elite_giant": ("torch", "Purple", True),          # TEMP: no giant in the packs
    "mon_elite_spear": ("lancer", "Black", True),
    "mon_elite_crossbow": ("archer", "Black", True),
    "mon_elite_knockback": ("warrior", "Red", True),
    "mon_elite_shield1": ("warrior", "Purple", True),
    "mon_elite_thief": ("pawn_knife", "Black", True),

    "mon_boss_spear": ("lancer", "Yellow", True),
    "mon_boss_knockback": ("warrior", "Yellow", True),
    "mon_boss_thief": ("pawn_knife", "Yellow", True),
    "mon_boss_giant": ("torch", "Yellow", True),           # TEMP: no giant in the packs
}

TIERS = 7          # hero merge tiers (Db.MaxTier)
PAD = 2            # transparent margin around hero cells: room for the tier rim

# tier -> rim colours from the body outwards, gild strength (0 = steel stays steel), glow on the brightest pixels
TIER_STYLE = {
    2: {"rim": [(176, 108, 62)]},                                   # bronze
    3: {"rim": [(214, 224, 236)]},                                  # silver
    4: {"rim": [(254, 196, 52)]},                                   # gold
    5: {"rim": [(254, 196, 52)], "gild": 0.75},                     # gold rim, gilded steel
    6: {"rim": [(44, 232, 245), (255, 255, 255)], "gild": 0.9},     # crystal: cyan + white
    7: {"rim": [(255, 231, 97), (214, 60, 190)], "gild": 1.0, "shine": 0.18},   # warlord: gold + magenta
}
GOLD_RAMP = [(92, 52, 20), (166, 98, 28), (232, 160, 40), (254, 214, 84), (255, 246, 190)]


def _ramp(v):
    x = max(0.0, min(0.9999, v)) * (len(GOLD_RAMP) - 1)
    i = int(x)
    a, b = GOLD_RAMP[i], GOLD_RAMP[i + 1]
    k = x - i
    return tuple(int(round(a[c] + (b[c] - a[c]) * k)) for c in range(3))


def tier_frame(frame, tier):
    """One frame of a hero at a merge tier: the same pixels with steel turned to gold (high tiers) and a metal rim
    drawn around the solid body (the soft drop shadow is left alone)."""
    st = TIER_STYLE.get(tier)
    if not st:
        return frame
    im = frame.copy()
    px = im.load()
    w, h = im.size
    solid = [[px[x, y][3] >= 160 for x in range(w)] for y in range(h)]
    gild, shine = st.get("gild", 0.0), st.get("shine", 0.0)
    if gild or shine:
        for y in range(h):
            row = solid[y]
            for x in range(w):
                if not row[x]:
                    continue
                r, g, b, a = px[x, y]
                mx, mn = max(r, g, b), min(r, g, b)
                v = mx / 255.0
                sat = 0 if mx == 0 else (mx - mn) / mx
                if gild and sat < 0.2 and 0.42 < v:           # steel, white cloth trims: not the dark outline
                    gr = _ramp((v - 0.3) / 0.7)
                    r, g, b = (int(round(c0 + (c1 - c0) * gild)) for c0, c1 in zip((r, g, b), gr))
                if shine:
                    r, g, b = (min(255, int(c + (255 - c) * shine * v)) for c in (r, g, b))
                px[x, y] = (r, g, b, a)
    cur = solid
    for col in st["rim"]:
        nxt = [r[:] for r in cur]
        for y in range(h):
            for x in range(w):
                if cur[y][x]:
                    continue
                if (x > 0 and cur[y][x - 1]) or (x < w - 1 and cur[y][x + 1]) or (y > 0 and cur[y - 1][x]) or (y < h - 1 and cur[y + 1][x]):
                    nxt[y][x] = True
                    px[x, y] = col + (255,)
        cur = nxt
    return im


_sheets = {}


def sheet(path):
    if path not in _sheets:
        if not os.path.exists(path):
            sys.exit("missing source: " + path)
        _sheets[path] = Image.open(path).convert("RGBA")
    return _sheets[path]


def cells(path, cell, row):
    im = sheet(path)
    rows = [row] if row is not None else range(im.height // cell)
    out = []
    for r in rows:
        for k in range(im.width // cell):
            f = im.crop((k * cell, r * cell, k * cell + cell, r * cell + cell))
            if f.getbbox():
                out.append(f)
    return out


def union(frames):
    x0 = y0 = 10 ** 6
    x1 = y1 = -1
    for f in frames:
        b = f.getbbox()
        x0, y0, x1, y1 = min(x0, b[0]), min(y0, b[1]), max(x1, b[2]), max(y1, b[3])
    return x0, y0, x1, y1


def unit_scale(uid, spec, big):
    """Draw scale. Enemies stay at the source size (elites / bosses get their size from Db's scale), except
    classes whose own art needs it (scale_enemies); heroes use the class scale."""
    if uid.startswith("mon_"):
        # elites look like normals (recoloured), bosses are enlarged by Db's scale only
        return spec.get("scale", 1.0) if spec.get("scale_enemies") else 1.0
    return (BIG_MUL if big else 1.0) * spec.get("scale", 1.0)


def build(uid, cls, colour, big):
    spec = CLASSES[cls]
    cell = spec["cell"]
    anims = {}
    for name in ("idle", "walk", "attack"):
        fn, row, fps = spec[name]
        anims[name] = (cells(fn(colour), cell, row), fps)
    allf = [f for fr, _ in anims.values() for f in fr]
    x0, y0, x1, y1 = union(allf)
    # feet: bottom of the idle drop shadow, a few px up; the body is centred on the source cell
    ix0, iy0, ix1, iy1 = union(anims["idle"][0])
    feet_y = iy1 - spec.get("feet", 5)
    cx = cell // 2
    # keep the cut symmetric around the centre so flipX mirrors in place
    half = max(cx - x0, x1 - cx)
    x0, x1 = cx - half, cx + half
    y1 = max(y1, feet_y + 1)
    hero = uid.startswith("hero_")
    if hero:
        x0, y0, x1, y1 = x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD
    fw, fh = x1 - x0, y1 - y0

    order = []
    info = {}
    for name in ("idle", "walk", "attack"):
        fr, fps = anims[name]
        info[name] = {"start": len(order), "count": len(fr), "fps": fps}
        order += fr
    cols = max(1, min(len(order), MAX_W // fw))
    rows = (len(order) + cols - 1) // cols
    for tier in range(1, (TIERS if hero else 1) + 1):
        out = Image.new("RGBA", (cols * fw, rows * fh), (0, 0, 0, 0))
        for i, f in enumerate(order):
            out.paste(tier_frame(f.crop((x0, y0, x1, y1)), tier), ((i % cols) * fw, (i // cols) * fh))
        out.save(os.path.join(OUT, uid + ("" if tier == 1 else f"_t{tier}") + ".png"))

    # square icon around the idle frames, feet near the bottom, body ~80% of the box
    side = spec.get("icon") or int(max(ix1 - ix0, iy1 - iy0) * 1.15) + 2
    side += side % 2
    icx = cx if spec.get("icon") else (ix0 + ix1) // 2
    icon_frames = anims["idle"][0]
    icon = Image.new("RGBA", (side * len(icon_frames), side), (0, 0, 0, 0))
    for i, f in enumerate(icon_frames):
        box = (icx - side // 2, iy1 + 2 - side, icx + side // 2, iy1 + 2)
        icon.paste(f.crop(box), (i * side, 0))
    icon.save(os.path.join(OUT, uid + "_icon.png"))
    ib = icon.crop((0, 0, side, side)).getbbox() or (0, 0, side, side)   # what the first icon frame really covers

    return {
        "id": uid, "cls": cls, "colour": colour, "big": big, "tiers": TIERS if hero else 1,
        "fw": fw, "fh": fh, "cols": cols, "ppu": PPU, "scale": unit_scale(uid, spec, big),
        "pivotX": (cx - x0) / fw, "pivotY": (y1 - feet_y) / fh,
        "topPx": feet_y - iy0,                 # head top above the feet, idle frames
        "halfWidthPx": (ix1 - ix0) / 2,
        "icon": side,
        "iconBox": list(ib),                   # x0, y0, x1, y1 of the drawn pixels in the icon, from the top-left
        **info,
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    for uid in CONCEPT_UNITS:
        MAP[uid] = ("c_" + uid, "", MAP[uid][2])
    items = [build(uid, *v) for uid, v in MAP.items()]
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump({"items": items}, fh, indent=1)
    for it in items:
        print(f"{it['id']:22s} {it['cls']:10s} {it['colour']:6s} cell {it['fw']}x{it['fh']}  "
              f"idle {it['idle']['count']} walk {it['walk']['count']} atk {it['attack']['count']}")


if __name__ == "__main__":
    main()
