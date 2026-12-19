"""Slot Battler VFX build: pixelfx effects -> game sprite sheets + manifest + preview.

    python build_vfx.py            render what changed, convert everything, write vfx.json and the preview
    python build_vfx.py --force    re-render every effect
    python build_vfx.py key1 key2  only (re)build these keys (manifest still lists every key)

Pipeline
  1. render_fx.mjs renders each source effect (pixelfx library in Tools/pixelfx, or this project's own effects in
     ./custom, written with the pixelfx API) at 60 fps to a transparent sheet in ./raw (no dummy actor, no backdrop).
  2. This script picks the frames each game key needs (time window, <= 24 frames), crops all frames to the union
     bounding box, lays them out in one strip (or a grid if a strip would pass 2048 px) and writes
     Assets/Resources/Art/Vfx/<key>.png plus Assets/Resources/Art/vfx.json.
"""
import hashlib, json, math, os, subprocess, sys
from PIL import Image, ImageDraw
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(HERE, "raw")
OUT_DIR = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art", "Vfx")
MANIFEST = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Art", "vfx.json")
PREVIEW = os.path.join(ROOT, "ArtSource", "previews", "vfx.png")
RFPS = 60
GLOW_WHITE = 0.35  # how far glow over transparency is pulled toward white (see render_fx.mjs: bake)
MAX_W = 2048

# ---- palettes (dark -> bright) --------------------------------------------------------------------------------
GOLD = ["#1e1206", "#4a2c08", "#86520c", "#c48412", "#f0b424", "#ffe066", "#fff6c4", "#ffffff"]
HOLY = ["#2a1c08", "#5a3e10", "#9a6c18", "#d8a428", "#ffd84a", "#fff09a", "#fffbe6", "#ffffff"]
HEAL = ["#08201a", "#0f3f2c", "#17663e", "#24924e", "#3ec466", "#7ee88a", "#c8ffc4", "#ffffff"]
ICE = ["#0c1430", "#162c5c", "#1f4f94", "#2f7fcc", "#58b4ec", "#9bdcff", "#d8f4ff", "#ffffff"]
ARCANE = ["#140a26", "#2b1252", "#481c88", "#6b2cc0", "#9a48ec", "#c684ff", "#ecc8ff", "#ffffff"]
CYAN_PURPLE = ["#140a26", "#2c1a5c", "#4a2ca0", "#5a5ae0", "#4aa8f0", "#7ce0ff", "#d0f8ff", "#ffffff"]
EMBER = ["#2a1608", "#6e2a10", "#c8501a", "#ff8a2a", "#ffc46a", "#fff3c4", "#ffffff"]
WIND = ["#16224a", "#24408a", "#3f78c8", "#6cb4f0", "#a8e0ff", "#e0f8ff", "#ffffff"]
STAR9 = ["#140a26", "#2b1252", "#481c88", "#6b2cc0", "#9a48ec", "#c684ff", "#ecc8ff", "#f8ecff", "#ffffff"]
WHITE_GOLD = ["#4a2c08", "#a8680f", "#e8a218", "#ffd23c", "#fff08a", "#fffbe6", "#ffffff"]


def L(src, **kw):
    """One source layer: src id, opts (effect options), seed, scale (render-time), actor ("ghost"|"tiny"|"stock")."""
    return dict(src=src, **kw)


# ---- the game's effects -----------------------------------------------------------------------------------------
# t0, t1: time window in seconds of the source effect (one-shots). n: frames in the sheet. fps: playback rate.
# pivot: "origin" (the effect's own origin: ground contact / emitter), "center", "bottom_center", "flash" (centroid of
#        the first frame), "peak" (centroid of the heaviest frame), "left_core" (origin x, brightest row: beams).
# clip: (left, right, up, down) px kept around the origin. trim: fraction of alpha mass that may be cut per side
#       (throws away the odd far-flung spark so cells stay small). fade_tail: frames at the end that fade out.
# fade_top: px at the top of the cell that fade to nothing (tall beams cut by clip).
# layer dropDark: remove near-black color pixels (an effect's "the scene darkens" veil does not belong in a sprite).
FX = [
    dict(key="hit_spark", layers=[L("impacts/hit-spark", scale=0.7)], t0=0, t1=0.37, n=9, fps=24, pivot="flash"),
    dict(key="hit_slash", layers=[L("melee/sword-slash", scale=0.75)], t0=0.03, t1=0.43, n=10, fps=24, pivot="peak"),
    dict(key="crit_hit", layers=[L("impacts/crit-hit", scale=0.55)], t0=0, t1=0.6, n=14, fps=24, pivot="flash"),
    dict(key="axe_whirl", layers=[L("melee/spin-slash", opts=dict(radius=24, palette=EMBER))], t0=0.03, t1=0.6, n=14, fps=24, pivot="peak"),
    dict(key="explosion_small", layers=[L("explosions/small-explosion", scale=0.4)], t0=0, t1=1.7, n=18, fps=16, pivot="origin", fade_tail=5),
    dict(key="explosion_big", layers=[L("explosions/big-explosion", scale=0.45)], t0=0, t1=3.4, n=24, fps=14, pivot="origin", fade_tail=6),
    dict(key="smoke_poof", layers=[L("spawn/poof", scale=0.65)], t0=0, t1=1.25, n=14, fps=18, pivot="flash"),
    dict(key="merge_burst", layers=[L("pickups/collect-burst", opts=dict(palette=GOLD))], t0=0, t1=1.1, n=16, fps=20, pivot="flash"),
    dict(key="summon_beam", layers=[L("spawn/respawn-beam", actor="tiny", opts=dict(width=13))], t0=0.15, t1=2.0, n=20, fps=16, pivot="origin",
         clip=(40, 40, 104, 8), fade_top=24),
    dict(key="heal", layers=[L("holy/heal", opts=dict(palette=HEAL))], t0=0.05, t1=1.75, n=18, fps=14, pivot="origin"),
    dict(key="heal_ring", layers=[L("arcane/rune-circle", scale=0.7, opts=dict(palette=HEAL))], loop=True, n=24, fps=10, pivot="origin"),
    dict(key="shield_up", layers=[L("holy/divine-shield", opts=dict(radius=22))], loop=True, n=18, fps=10, pivot="origin"),
    dict(key="sun_zone", layers=[L("arcane/rune-circle", scale=0.7, opts=dict(palette=HOLY)), L("holy/blessing", opts=dict(palette=HOLY))],
         loop=True, n=24, fps=10, pivot="origin", clip=(48, 48, 78, 20), fade_top=22),
    dict(key="lightning_strike", layers=[L("lightning/lightning-strike", scale=0.6, dropDark=True)], t0=0.6, t1=1.95, n=18, fps=20, pivot="origin",
         clip=(46, 46, 128, 8), fade_top=18),
    dict(key="ice_burst", layers=[L("ice/frost-nova", opts=dict(reach=40))], t0=0.2, t1=2.7, n=22, fps=16, pivot="origin", trim=0.006),
    dict(key="ice_lance", layers=[L("ice/ice-shatter", scale=0.6)], t0=0.64, t1=1.9, n=16, fps=18, pivot="flash"),
    dict(key="ice_lance_proj", layers=[L("ice/ice-lance", opts=dict(length=24))], loop=True, n=8, fps=12, pivot="peak"),
    dict(key="frost_ground", layers=[L("nature/toxic-puddle", opts=dict(width=26, palette=ICE, sheen=["#1f4f94", "#58b4ec", "#9bdcff", "#ffffff"]))],
         loop=True, n=24, fps=8, pivot="origin"),
    dict(key="beam_arcane", layers=[L("arcane/arcane-beam", scale=0.7, opts=dict(palette=CYAN_PURPLE))], loop=True, n=12, fps=12, pivot="left_core"),
    dict(key="magic_circle", layers=[L("arcane/magic-circle-cast", scale=0.6)], t0=0.15, t1=1.4, n=18, fps=14, pivot="origin", fade_tail=5,
         clip=(60, 60, 22, 20)),
    dict(key="poison_cloud", layers=[L("nature/poison-cloud", opts=dict(spread=0.5))], loop=True, n=20, fps=8, pivot="origin"),
    dict(key="water_wave", layers=[L("water/wave-crash", scale=0.7)], t0=0.25, t1=2.3, n=22, fps=14, pivot="origin"),
    dict(key="tornado", layers=[L("nature/tornado", scale=0.75)], loop=True, n=16, fps=10, pivot="origin"),
    dict(key="ground_slam", layers=[L("impacts/ground-slam", scale=0.5)], t0=0, t1=1.6, n=18, fps=16, pivot="origin", fade_tail=5),
    dict(key="stun_stars", layers=[L("status/stunned")], loop=True, n=20, fps=10, pivot="bottom_center"),
    dict(key="burn_status", layers=[L("game/burning-small")], loop=True, n=12, fps=10, pivot="origin"),
    dict(key="slow_status", layers=[L("game/chilled")], loop=True, n=16, fps=10, pivot="origin"),
    dict(key="buff_up", layers=[L("game/buff-up")], loop=True, n=12, fps=10, pivot="origin"),
    dict(key="coin_burst", layers=[L("ui/coin-collect", opts=dict(count=8))], t0=0.27, t1=1.0, n=14, fps=18, pivot="origin",
         clip=(34, 30, 70, 10), fade_tail=3, fade_top=12),
    dict(key="confetti", layers=[L("ui/confetti")], t0=0, t1=3.2, n=24, fps=12, pivot="origin"),
    dict(key="star_fall", layers=[L("fire/meteor", scale=0.5, opts=dict(palette=STAR9, rock=["#481c88", "#9a48ec", "#ecc8ff", "#ffffff"]))],
         t0=0, t1=2.0, n=22, fps=16, pivot="origin", fade_tail=5),
    dict(key="boulder", layers=[L("game/boulder-roll")], loop=True, n=12, fps=15, pivot="origin"),
    dict(key="devour_chomp", layers=[L("game/chomp")], t0=0, t1=0.62, n=16, fps=24, pivot="origin"),
    dict(key="dash_trail", layers=[L("melee/thrust", opts=dict(reach=40, palette=WIND, sparks=["#ffffff", "#d0f8ff", "#7ce0ff", "#4aa8f0"]))],
         t0=0.03, t1=0.37, n=9, fps=24, pivot="left_core"),
    dict(key="portal", layers=[L("arcane/portal")], loop=True, n=18, fps=10, pivot="origin", clip=(30, 30, 80, 8)),
    dict(key="warning_circle", layers=[L("game/warning-circle")], loop=True, n=12, fps=12, pivot="origin"),
    dict(key="level_up", layers=[L("ui/level-up", scale=0.6, opts=dict(text=""))], t0=0.1, t1=2.9, n=24, fps=14, pivot="origin"),
    # extras (not in the brief, cheap to have)
    dict(key="claw_swipe", layers=[L("melee/claw-swipe", scale=0.8)], t0=0.03, t1=0.6, n=12, fps=22, pivot="peak"),
]


# ---- rendering ----------------------------------------------------------------------------------------------------
def job_of(layer):
    job = dict(id=layer["src"], fps=RFPS, glowWhite=GLOW_WHITE)
    for k in ("opts", "seed", "scale", "actor", "dropDark", "glowWhite"):
        if layer.get(k) is not None:
            job[k] = layer[k]
    h = hashlib.sha1(json.dumps(job, sort_keys=True).encode()).hexdigest()[:10]
    job["variant"] = layer["src"].split("/")[1] + "@" + h
    return job


def custom_mtime(src):
    f = os.path.join(HERE, "custom", src + ".js")
    return os.path.getmtime(f) if os.path.exists(f) else 0


def render_all(entries, force=False):
    jobs = []
    for e in entries:
        for layer in e["layers"]:
            job = job_of(layer)
            layer["_job"] = job
            cat, name = job["id"].split("/")
            png = os.path.join(RAW, cat, job["variant"], name + ".png")
            stale = not os.path.exists(png) or os.path.getmtime(png) < custom_mtime(job["id"])
            if (force or stale) and not any(j["variant"] == job["variant"] and j["id"] == job["id"] for j in jobs):
                jobs.append(job)
    if not jobs:
        return
    jf = os.path.join(RAW, "_jobs.json")
    os.makedirs(RAW, exist_ok=True)
    with open(jf, "w", encoding="utf-8") as f:
        json.dump(jobs, f)
    print("rendering %d effect(s) with pixelfx..." % len(jobs))
    r = subprocess.run(["node", os.path.join(HERE, "render_fx.mjs"), jf, RAW], cwd=HERE)
    if r.returncode != 0:
        raise SystemExit("pixelfx render failed")


def load_layer(layer):
    job = layer["_job"]
    cat, name = job["id"].split("/")
    d = os.path.join(RAW, cat, job["variant"])
    img = Image.open(os.path.join(d, name + ".png")).convert("RGBA")
    with open(os.path.join(d, name + ".json"), encoding="utf-8") as f:
        js = json.load(f)
    frames = []
    for fr in js["frames"]:
        r = fr["frame"]
        frames.append(np.asarray(img.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))).astype(np.float32) / 255.0)
    return frames, js["meta"]["pixelfx"]


def over(dst, src):
    """Straight-alpha 'over' of src on dst (float arrays h, w, 4)."""
    sa, da = src[..., 3:4], dst[..., 3:4]
    oa = sa + da * (1 - sa)
    rgb = np.where(oa > 1e-6, (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6), 0)
    return np.concatenate([rgb, oa], axis=-1)


def pick_frames(e):
    """The frames of a game effect on a common canvas. Returns (list of float arrays, origin x, origin y)."""
    layers = []
    for layer in e["layers"]:
        frames, m = load_layer(layer)
        N = len(frames)
        if e.get("loop"):
            idx = [int(round(i * N / e["n"])) % N for i in range(e["n"])]
        else:
            f0 = int(round(e["t0"] * RFPS))
            f1 = min(N - 1, int(round(e["t1"] * RFPS)))
            n = min(e["n"], f1 - f0 + 1)
            idx = [int(round(f0 + i * (f1 - f0) / max(1, n - 1))) for i in range(n)]
        layers.append(([frames[i] for i in idx], m["pivot"]))
    ox = max(p[0] for _, p in layers)
    oy = max(p[1] for _, p in layers)
    W = max(f[0].shape[1] - p[0] for f, p in layers) + ox
    H = max(f[0].shape[0] - p[1] for f, p in layers) + oy
    out = []
    for i in range(len(layers[0][0])):
        canvas = np.zeros((H, W, 4), np.float32)
        for frames, p in layers:
            f = frames[i]
            x, y = ox - p[0], oy - p[1]
            canvas[y:y + f.shape[0], x:x + f.shape[1]] = over(canvas[y:y + f.shape[0], x:x + f.shape[1]], f)
        out.append(canvas)
    return out, ox, oy


def centroid(a):
    al = a[..., 3]
    m = al.sum()
    if m <= 0:
        return None
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    return float((xs * al).sum() / m) + 0.5, float((ys * al).sum() / m) + 0.5


def convert(e):
    frames, ox, oy = pick_frames(e)
    H, W = frames[0].shape[:2]
    loop = bool(e.get("loop"))
    # clip round the origin
    if e.get("clip"):
        l, r, u, d = e["clip"]
        x0, x1, y0, y1 = max(0, ox - l), min(W, ox + r), max(0, oy - u), min(H, oy + d)
        for f in frames:
            f[:y0], f[y1:], f[:, :x0], f[:, x1:] = 0, 0, 0, 0
        if e.get("fade_top"):
            ft = e["fade_top"]
            ramp = np.clip((np.arange(H) - y0 + 0.5) / ft, 0, 1).astype(np.float32)
            for f in frames:
                f[..., 3] *= ramp[:, None]
    if not loop:
        # drop empty frames at both ends
        vis = [f[..., 3].max() > 0.06 for f in frames]
        while len(frames) > 1 and not vis[-1]:
            frames.pop(); vis.pop()
        while len(frames) > 1 and not vis[0]:
            frames.pop(0); vis.pop(0)
        k = min(e.get("fade_tail", 0), len(frames) - 1)
        for j in range(k):
            frames[len(frames) - k + j][..., 3] *= 1 - (j + 1) / (k + 1)
    n = len(frames)
    # union bounding box, trimming a sliver of alpha mass per side
    mass = np.zeros((H, W), np.float32)
    for f in frames:
        mass += np.where(f[..., 3] > 0.04, f[..., 3], 0)
    cols, rows = mass.sum(0), mass.sum(1)
    total = float(mass.sum())
    trim = e.get("trim", 0.0015 if loop else 0.004) * total

    def bounds(v):
        c = np.cumsum(v)
        a = int(np.searchsorted(c, trim, side="right"))
        b = int(len(v) - np.searchsorted(np.cumsum(v[::-1]), trim, side="right"))
        return a, max(a + 1, b)

    x0, x1 = bounds(cols)
    y0, y1 = bounds(rows)
    # pivot (in canvas pixels)
    mode = e.get("pivot", "origin")
    px, py = float(ox), float(oy)
    if mode == "flash":
        px, py = centroid(next(f for f in frames if f[..., 3].max() > 0.06))
    elif mode == "peak":
        px, py = centroid(max(frames, key=lambda f: float(f[..., 3].sum())))
    elif mode == "left_core":
        py = float(np.argmax(rows)) + 0.5
    if mode in ("origin", "flash", "peak", "left_core"):
        # the pivot always lies inside the cell
        x0, x1 = min(x0, int(math.floor(px))), max(x1, int(math.ceil(px)))
        y0, y1 = min(y0, int(math.floor(py))), max(y1, int(math.ceil(py)))
    x0, y0, x1, y1 = max(0, x0 - 1), max(0, y0 - 1), min(W, x1 + 1), min(H, y1 + 1)
    fw, fh = x1 - x0, y1 - y0
    if mode == "center":
        px, py = x0 + fw / 2, y0 + fh / 2
    elif mode == "bottom_center":
        px, py = x0 + fw / 2, float(y1)
    # layout
    ncols = n if n * fw <= MAX_W else None
    if ncols is None:
        nrows = 2
        while math.ceil(n / nrows) * fw > MAX_W:
            nrows += 1
        ncols = math.ceil(n / nrows)
    nrows = math.ceil(n / ncols)
    sheet = Image.new("RGBA", (ncols * fw, nrows * fh), (0, 0, 0, 0))
    cells = []
    for i, f in enumerate(frames):
        a = f[y0:y1, x0:x1].copy()
        a[a[..., 3] < 0.02] = 0
        cell = Image.fromarray(np.clip(np.rint(a * 255), 0, 255).astype(np.uint8), "RGBA")
        cells.append(cell)
        sheet.paste(cell, ((i % ncols) * fw, (i // ncols) * fh))
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet.save(os.path.join(OUT_DIR, e["key"] + ".png"), optimize=True)
    item = dict(key=e["key"], file=e["key"], cols=ncols, rows=nrows, frames=n, fw=fw, fh=fh, fps=e["fps"], loop=loop,
                pivotX=round((px - x0) / fw, 4), pivotY=round(1 - (py - y0) / fh, 4))
    return item, cells


def preview(results):
    """First / middle / last frame of every key, x3, labelled, on a dark background."""
    Z, PAD, MAXW = 3, 6, 2400
    tiles = []
    for item, cells in results:
        pick = [cells[0], cells[len(cells) // 2], cells[-1]]
        w = sum(c.width * Z for c in pick) + 2 * 4
        tile = Image.new("RGBA", (max(w, 190), item["fh"] * Z + 26), (24, 20, 37, 255))
        d = ImageDraw.Draw(tile)
        d.text((2, 1), item["key"], fill=(255, 230, 120, 255))
        d.text((2, 12), "%dx%d  %df @%dfps %s" % (item["fw"], item["fh"], item["frames"], item["fps"], "loop" if item["loop"] else "once"), fill=(170, 170, 190, 255))
        x = 0
        for c in pick:
            big = c.resize((c.width * Z, c.height * Z), Image.NEAREST)
            tile.alpha_composite(big, (x, 26))
            # pivot cross
            cx, cy = x + int(item["pivotX"] * c.width * Z), 26 + int((1 - item["pivotY"]) * c.height * Z)
            d.line([(cx - 3, cy), (cx + 3, cy)], fill=(255, 0, 255, 255))
            d.line([(cx, cy - 3), (cx, cy + 3)], fill=(255, 0, 255, 255))
            x += c.width * Z + 4
        tiles.append(tile)
    # flow layout
    rows, cur, cw = [], [], 0
    for t in tiles:
        if cur and cw + t.width + PAD > MAXW:
            rows.append(cur); cur, cw = [], 0
        cur.append(t); cw += t.width + PAD
    if cur:
        rows.append(cur)
    Wp = max(sum(t.width + PAD for t in r) for r in rows) + PAD
    Hp = sum(max(t.height for t in r) + PAD for r in rows) + PAD
    page = Image.new("RGBA", (Wp, Hp), (10, 10, 16, 255))
    y = PAD
    for r in rows:
        x = PAD
        for t in r:
            page.alpha_composite(t, (x, y))
            x += t.width + PAD
        y += max(t.height for t in r) + PAD
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    page.convert("RGB").save(PREVIEW, optimize=True)
    return page.size


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    todo = [e for e in FX if not args or e["key"] in args]
    render_all(FX if not args else todo, force)
    for e in FX:
        for layer in e["layers"]:
            layer.setdefault("_job", job_of(layer))
    results = []
    for e in FX:
        item, cells = convert(e)
        results.append((item, cells))
        if not args or e["key"] in args:
            size = os.path.getsize(os.path.join(OUT_DIR, e["key"] + ".png"))
            print("%-18s %3dx%-3d  %2d frames (%dx%d) @%2d fps %-4s pivot %.2f,%.2f  %5.1f KB   <- %s" % (
                item["key"], item["fw"], item["fh"], item["frames"], item["cols"], item["rows"], item["fps"], "loop" if item["loop"] else "once",
                item["pivotX"], item["pivotY"], size / 1024, " + ".join(l["src"] for l in e["layers"])))
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"items": [r[0] for r in results]}, f, indent=1)
    with open(os.path.join(HERE, "vfx_sources.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump([dict(key=e["key"], layers=[{k: v for k, v in l.items() if not k.startswith("_")} for l in e["layers"]],
                        **{k: e[k] for k in ("t0", "t1", "n", "fps", "loop", "pivot", "clip") if k in e}) for e in FX], f, indent=1)
    print("manifest:", MANIFEST, "(%d keys)" % len(results))
    print("preview:", PREVIEW, preview(results))


if __name__ == "__main__":
    main()
