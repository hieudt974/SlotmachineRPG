"""Check the runtime art and audio. Pass --legacy for the original vfx/gen_props.py contract."""
import json, os, re, struct, sys, wave
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources")
VFX_KEYS = """hit_spark hit_slash crit_hit axe_whirl explosion_small explosion_big smoke_poof merge_burst summon_beam heal heal_ring shield_up
sun_zone lightning_strike ice_burst ice_lance frost_ground beam_arcane magic_circle poison_cloud water_wave tornado ground_slam stun_stars
burn_status slow_status buff_up coin_burst confetti star_fall boulder devour_chomp dash_trail portal warning_circle level_up""".split()
LEGACY_PROPS = dict(arrow=(12, 5), bolt=(14, 5), bomb=(10, 10), orb_arcane=(8, 8), orb_fire=(8, 8), orb_ice=(8, 8), orb_holy=(8, 8), orb_poison=(8, 8),
             potion=(8, 10), lightning_small=(10, 10), spark=(6, 6), shield_bubble=(36, 36), shadow=(16, 6), telegraph_circle=(64, 64),
             telegraph_cone=(64, 64), white=(4, 4))
legacy = "--legacy" in sys.argv
PROPS = LEGACY_PROPS
if not legacy:
    # redthorn/build_ui.py superseded the small gen_props set before PA4.
    VFX_KEYS += ["ice_lance_proj", "claw_swipe"]
    PROPS = dict(arrow=(28, 13), arrow_frost=(28, 13), arrow_leaf=(28, 13), arrow_thorn=(28, 13),
                 arrow_power=(44, 21), bolt=(34, 13), bomb=(30, 30), boulder=(24, 24), card=(20, 16),
                 card_royal=(28, 20), die=(24, 24), dynamite=(28, 16), feather=(28, 12), fireball=(42, 22),
                 harpoon=(46, 18), knife=(22, 12), knife_venom=(22, 12), pot=(20, 20), shadow=(26, 10),
                 shell=(20, 12), skull_bolt=(32, 20), spark=(12, 12), stinger=(22, 9),
                 telegraph_circle=(128, 128), telegraph_cone=(128, 128), white=(4, 4))
    PROPS.update({"orb_" + k: (28, 16) for k in "arcane fire holy ice poison sun".split()})
    PROPS.update({"lv_" + str(n): (24, 16) for n in range(1, 5)})
    PROPS.update({"num_" + str(n): (5, 7) for n in range(10)})
    with open(os.path.join(ROOT, "ArtSource", "pa4", "monsters", "forms.json"), encoding="utf8") as f:
        monsters = json.load(f)
    VFX_KEYS += ["mon_" + camp + "_hit" for camp in "thorn mire sand rock howl band fort".split()]
    VFX_KEYS += [m["id"] for m in monsters if m["rank"] != "Normal"]
    VFX_KEYS += ["mon_rock_blaster", "mon_fort_thrower", "mon_fort_sapper"]
    shots = dict(thorn_archer="arrow_thorn", mire_dartfly="stinger", mire_hexer="orb_poison",
                 sand_mummy="pot", sand_tyrant="orb_sun", rock_blaster="dynamite", howl_owl="feather",
                 howl_banshee="feather", band_crossbow="bolt", band_powder="bomb", band_raven="knife",
                 fort_thrower="boulder", fort_shaman="orb_ice")
    PROPS.update({"mon_" + name: PROPS[key] for name, key in shots.items()})
SFX = """ui_click ui_back error spin_start reel_tick reel_stop line_win jackpot hero_spawn merge nudge hold_lock sell battle_start hit_melee
hit_arrow hit_heavy skill_cast explosion heal shield lightning ice enemy_die hero_die wall_hit wave_clear card_show card_pick victory defeat
coin level_up reward unlock""".split()
MUSIC = ["music_home", "music_slot", "music_battle"]
errors = []


def err(msg):
    errors.append(msg)
    print("FAIL", msg)


def verify_units():
    root = os.path.join(RES, "Art")
    with open(os.path.join(root, "units.json"), encoding="utf8") as f:
        rows = json.load(f)["items"]
    by_id = {u["id"]: u for u in rows}
    if len(rows) != len(by_id):
        err("duplicate unit id")
    with open(os.path.join(RES, "..", "Scripts", "Core", "Db.cs"), encoding="utf8") as f:
        source = f.read()
    # The roster comes from Db.cs, so a new hero fails here until all of its art exists.
    heroes = re.findall(r'\bH\("H_\w+", "[^"]+", "[^"]+", "(hero_\w+)"', source)
    if len(heroes) < 10:
        err("only %d heroes found in Db.cs" % len(heroes))
    ids = ["%s_f%d" % (name, level) for name in heroes for level in range(1, 5)]
    for name in heroes:
        path = os.path.join(root, "Slot", name + ".png")
        if not os.path.isfile(path) or not os.path.isfile(path + ".meta"):
            err("missing slot symbol %s: add the hero to ArtSource/slot/build_slot.py" % path)
            continue
        with Image.open(path) as symbol:
            if symbol.mode != "RGBA" or symbol.size != (48, 48) or not symbol.getchannel("A").getbbox():
                err(path + " format or dimensions")
    ids += ["sum_" + name for name in "tentacle turret flamer barricade titan skeleton colossus".split()]
    db = re.findall(r'E\("(mon_\w+)", "[^"]+", EnemyType\.(\w+), (true|false)', source)
    if len(db) != 47 or sorted((k, r) for k, r, _ in db) != sorted((m["id"], m["rank"]) for m in monsters):
        err("Monster roster differs from Db.cs")
    if {k for k, _, melee in db if melee == "false"} != {"mon_" + name for name in shots}:
        err("Ranged enemy list differs from Db.cs")
    ids += [m["id"] for m in monsters]
    for uid in ids:
        if uid not in by_id:
            err("missing unit " + uid)
            continue
        u = by_id[uid]
        if not all(0 < u[p] < 1 for p in ("pivotX", "pivotY")):
            err(uid + " pivot")
        w, h, cols, side = (u[k] for k in ("fw", "fh", "cols", "icon"))
        for clip, start, fps in (("idle", 0, 7), ("walk", 6, 11), ("attack", 12, 0)):
            if u[clip] != dict(start=start, count=6, fps=fps):
                err(uid + " " + clip)
        files = [("", w, h, cols, 18), ("_icon", side, side, 6, 6)]
        if uid.startswith("hero_"):
            files.append(("_face", 48, 48, 1, 1))
        for suffix, fw, fh, columns, count in files:
            path = os.path.join(root, "Units", uid + suffix + ".png")
            if not os.path.isfile(path) or not os.path.isfile(path + ".meta"):
                err("missing PNG or meta " + path)
                continue
            with Image.open(path) as sheet:
                if sheet.mode != "RGBA" or sheet.size != (fw * columns, fh * ((count + columns - 1) // columns)) or max(sheet.size) > 2048:
                    err(path + " format or dimensions")
                    continue
                boxes, frames = [], set()
                for k in range(count):
                    x, y = k % columns * fw, k // columns * fh
                    fr = sheet.crop((x, y, x + fw, y + fh))
                    bb = fr.getchannel("A").getbbox()
                    if not bb:
                        err("%s empty frame %d" % (path, k))
                        continue
                    boxes.append(bb)
                    if count > 1 and (min(bb[:2]) == 0 or bb[2] == fw or bb[3] == fh):
                        err("%s frame %d touches edge" % (path, k))
                    if k % 6 == 0:
                        frames.clear()
                    frames.add(fr.tobytes())
                    if not uid.startswith("sum_") and k % 6 == 5 and len(frames) != 6:
                        err("%s duplicate frames in clip %d" % (path, k // 6))
                if suffix == "_icon" and boxes:
                    box = [fn(values) for fn, values in zip((min, min, max, max), zip(*boxes))]
                    if box != u["iconBox"]:
                        err(uid + " iconBox " + str(box))
    print("units: %d hero forms, 7 summons, 47 monsters, %d battle frames, %d icon frames, %d portraits, %d slot symbols" % (
        len(heroes) * 4, len(ids) * 18, len(ids) * 6, len(heroes) * 4, len(heroes)))


if not legacy:
    verify_units()

# ---- vfx
mf = os.path.join(RES, "Art", "vfx.json")
raw = open(mf, "rb").read()
if raw[:3] == b"\xef\xbb\xbf":
    err("vfx.json has a BOM")
items = json.loads(raw.decode("utf-8"))["items"]
by_key = {i["key"]: i for i in items}
if len(by_key) != len(items):
    err("duplicate VFX key")
FIELDS = ["key", "file", "cols", "rows", "frames", "fw", "fh", "fps", "loop", "pivotX", "pivotY"]
for k in VFX_KEYS:
    if k not in by_key:
        err("vfx key missing from manifest: " + k)
for it in items:
    if list(it.keys()) != FIELDS:
        err("%s: fields %s" % (it["key"], list(it.keys())))
    png = os.path.join(RES, "Art", "Vfx", it["file"] + ".png")
    if it["key"].startswith("mon_") and not os.path.isfile(png + ".meta"):
        err("missing " + png + ".meta")
    if not os.path.exists(png):
        err("missing " + png)
        continue
    im = Image.open(png)
    if im.mode != "RGBA":
        err("%s: mode %s" % (it["key"], im.mode))
    if im.size != (it["cols"] * it["fw"], it["rows"] * it["fh"]):
        err("%s: png %s != %dx%d cells of %dx%d" % (it["key"], im.size, it["cols"], it["rows"], it["fw"], it["fh"]))
    if it["cols"] * it["rows"] < it["frames"] or it["frames"] > 24 or it["frames"] < 1:
        err("%s: frames %d in %dx%d" % (it["key"], it["frames"], it["cols"], it["rows"]))
    if im.width > 2048 or im.height > 2048:
        err("%s: sheet too big %s" % (it["key"], im.size))
    if not (0 <= it["pivotX"] <= 1 and 0 <= it["pivotY"] <= 1):
        err("%s: pivot outside the cell" % it["key"])
    a = np.asarray(im.convert("RGBA"))[..., 3]
    empty = []
    for i in range(it["frames"]):
        x, y = (i % it["cols"]) * it["fw"], (i // it["cols"]) * it["fh"]
        if a[y:y + it["fh"], x:x + it["fw"]].max() < 16:
            empty.append(i)
    if empty and (it["loop"] or empty[-1] == it["frames"] - 1 or len(empty) > 1):
        err("%s: empty frames %s" % (it["key"], empty))
    if a[0, 0] == 255 and a[-1, -1] == 255 and a.min() == 255:
        err("%s: no transparency (background baked in?)" % it["key"])
listed = {i["file"] + ".png" for i in items}
for f in os.listdir(os.path.join(RES, "Art", "Vfx")):
    if f.endswith(".png") and f not in listed:
        err("Vfx/%s is not in the manifest" % f)
print("vfx: %d manifest entries (%d required keys), sheets %.0f KB total" % (
    len(items), len(VFX_KEYS), sum(os.path.getsize(os.path.join(RES, "Art", "Vfx", i["file"] + ".png")) for i in items) / 1024))

# ---- props
for name, size in PROPS.items():
    p = os.path.join(RES, "Art", "Props", name + ".png")
    if name.startswith("mon_") and not os.path.isfile(p + ".meta"):
        err("missing " + p + ".meta")
    if not os.path.exists(p):
        err("missing prop " + name)
        continue
    im = Image.open(p)
    if im.size != size or im.mode != "RGBA":
        err("prop %s: %s %s" % (name, im.size, im.mode))
    if np.asarray(im)[..., 3].max() == 0:
        err("prop %s is empty" % name)
print("props: %d" % len(PROPS))

# ---- audio
for name in SFX + MUSIC:
    p = os.path.join(RES, "Audio", name + ".wav")
    if not os.path.exists(p):
        err("missing audio " + name)
        continue
    with open(p, "rb") as f:
        head = f.read(36)
    fmt = struct.unpack("<H", head[20:22])[0]
    w = wave.open(p)
    if fmt != 1 or w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != 22050:
        err("%s: fmt %d ch %d width %d rate %d" % (name, fmt, w.getnchannels(), w.getsampwidth(), w.getframerate()))
    y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    dur, rms, peak = len(y) / 22050, float(np.sqrt(np.mean(y ** 2))), float(np.abs(y).max())
    if rms < 0.02:
        err("%s: nearly silent (rms %.4f)" % (name, rms))
    if peak > 0.72:
        err("%s: peak %.3f above -3 dBFS" % (name, peak))
    if name in MUSIC:
        if not 30 <= dur <= 45:
            err("%s: %.1f s" % (name, dur))
        step = np.percentile(np.abs(np.diff(y)), 99)
        if abs(y[0] - y[-1]) > step:
            err("%s: loop seam jump %.4f (p99 step %.4f)" % (name, abs(y[0] - y[-1]), step))
    else:
        lim = 1.6 if name in ("victory", "defeat") else 1.1 if name == "jackpot" else 0.82
        if not 0.04 <= dur <= lim:
            err("%s: %.2f s" % (name, dur))
        if abs(y[0]) > 0.01 or abs(y[-1]) > 0.01:
            err("%s: does not start/end at zero (click)" % name)
print("audio: %d sfx + %d music" % (len(SFX), len(MUSIC)))
metas = [f for d in ("Art/Vfx", "Art/Props", "Audio") for f in os.listdir(os.path.join(RES, d)) if f.endswith(".meta")]
print("meta files present in those folders: %d (none are written by these scripts)" % len(metas))
print("RESULT:", "OK" if not errors else "%d problem(s)" % len(errors))
sys.exit(1 if errors else 0)
