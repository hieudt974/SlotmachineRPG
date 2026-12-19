"""Checks the VFX, prop and audio deliverables: python verify_assets.py  (exit code 0 = all good)."""
import json, os, struct, sys, wave
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources")
VFX_KEYS = """hit_spark hit_slash crit_hit axe_whirl explosion_small explosion_big smoke_poof merge_burst summon_beam heal heal_ring shield_up
sun_zone lightning_strike ice_burst ice_lance frost_ground beam_arcane magic_circle poison_cloud water_wave tornado ground_slam stun_stars
burn_status slow_status buff_up coin_burst confetti star_fall boulder devour_chomp dash_trail portal warning_circle level_up""".split()
PROPS = dict(arrow=(12, 5), bolt=(14, 5), bomb=(10, 10), orb_arcane=(8, 8), orb_fire=(8, 8), orb_ice=(8, 8), orb_holy=(8, 8), orb_poison=(8, 8),
             potion=(8, 10), lightning_small=(10, 10), spark=(6, 6), shield_bubble=(36, 36), shadow=(16, 6), telegraph_circle=(64, 64),
             telegraph_cone=(64, 64), white=(4, 4))
SFX = """ui_click ui_back error spin_start reel_tick reel_stop line_win jackpot hero_spawn merge nudge hold_lock sell battle_start hit_melee
hit_arrow hit_heavy skill_cast explosion heal shield lightning ice enemy_die hero_die wall_hit wave_clear card_show card_pick victory defeat
coin level_up reward unlock""".split()
MUSIC = ["music_home", "music_slot", "music_battle"]
errors = []


def err(msg):
    errors.append(msg)
    print("FAIL", msg)


# ---- vfx
mf = os.path.join(RES, "Art", "vfx.json")
raw = open(mf, "rb").read()
if raw[:3] == b"\xef\xbb\xbf":
    err("vfx.json has a BOM")
items = json.loads(raw.decode("utf-8"))["items"]
by_key = {i["key"]: i for i in items}
FIELDS = ["key", "file", "cols", "rows", "frames", "fw", "fh", "fps", "loop", "pivotX", "pivotY"]
for k in VFX_KEYS:
    if k not in by_key:
        err("vfx key missing from manifest: " + k)
for it in items:
    if list(it.keys()) != FIELDS:
        err("%s: fields %s" % (it["key"], list(it.keys())))
    png = os.path.join(RES, "Art", "Vfx", it["file"] + ".png")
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
