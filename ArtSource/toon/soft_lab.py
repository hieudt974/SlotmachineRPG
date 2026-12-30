"""Before and after of the battle effects on one page: python soft_lab.py [COMMIT of the old sheets]  ->  Concept/VfxSoft_v01/preview.html (one file, 10 s)
Every effect plays at the size it has in battle, on the real maps and units; page in soft_lab.html."""
import base64, io, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from kit import *
REV = sys.argv[1] if len(sys.argv) > 1 else "93291c63"; REL = "SlotBattlerUnity/SlotBattler/Assets/Resources/Art/"; OUT = ROOT / "Concept/VfxSoft_v01"
UNIT = {"hit_spark", "hit_slash", "crit_hit", "smoke_poof", "merge_burst", "summon_beam", "heal", "shield_up", "stun_stars", "burn_status", "slow_status", "buff_up", "coin_burst", "level_up", "power_hit", "poison_status", "bleed_status", "curse_status", "freeze_status", "shadow_smoke"} | {f"mon_{c}_hit" for c in ("thorn", "mire", "sand", "rock", "howl", "band", "fort")}      # Fx.onUnit in Views.cs
# key, name, map, who stands there, where the pivot lies (body, foot, side), scale in the game
G = [("Đòn đánh", [("hit_spark", "Đánh thường", "meadow", "mon_thorn_goblin", "body", 1), ("crit_hit", "Chí mạng", "meadow", "mon_thorn_goblin", "body", 1), ("power_hit", "Power Shot trúng", "meadow", "mon_thorn_sentry", "body", 1), ("chain_hit", "Chain Spark trúng", "mire", "mon_mire_shellback", "body", 1),
      ("mon_thorn_hit", "Quái rừng gai đánh", "meadow", "hero_knight_f2", "body", 1), ("mon_mire_hit", "Quái đầm lầy đánh", "mire", "hero_knight_f2", "body", 1), ("mon_rock_hit", "Quái đá đỏ đánh", "redrock", "hero_knight_f2", "body", 1), ("mon_fort_hit", "Quái pháo đài đánh", "fortress", "hero_knight_f2", "body", 1)]),
     ("Nổ và khói", [("blast_m", "Nổ vùng", "redrock", "mon_rock_miner", "body", 1), ("blast_l", "Nổ vùng lớn", "redrock", "mon_rock_miner", "body", 1), ("explosion_small", "Quái nổ", "meadow", "mon_thorn_goblin", "foot", 1), ("smoke_poof", "Quái chết", "meadow", "", "body", 1),
      ("blast_arcane", "Nổ phép", "darkwood", "mon_howl_stump", "body", 1), ("blast_bone", "Nổ xương", "darkwood", "mon_howl_wolf", "body", 1), ("blast_holy", "Nổ thánh", "desert", "mon_sand_scarab", "body", 1), ("shadow_smoke", "Khói của Nyx", "hideout", "", "body", 1),
      ("ground_slam", "Dậm đất", "desert", "", "foot", 1), ("earth_spike", "Đất nứt", "desert", "", "foot", 1), ("flame_cone", "Trụ lửa phun", "redrock", "", "side", 1), ("breath_fire", "Cinderjaw phun lửa", "redrock", "", "side", 1)]),
     ("Băng", [("ice_burst", "Nổ băng", "fortress", "mon_fort_guard", "foot", 1), ("mon_fort_shaman", "Pháp sư băng", "fortress", "hero_axe_f2", "foot", 1), ("mon_fort_king", "Băng của vua", "fortress", "", "foot", 2), ("quake_ice", "Chấn động băng", "fortress", "hero_axe_f2", "body", 1)]),
     ("Hồi máu, buff, gọi hero", [("heal", "Hồi máu", "meadow", "hero_knight_f2", "foot", 1), ("heal_ring", "Vùng hồi máu", "meadow", "hero_heal_f2", "foot", 1), ("shield_up", "Khiên", "meadow", "hero_knight_f2", "foot", 1), ("buff_up", "Buff", "meadow", "hero_axe_f2", "foot", 1),
      ("level_up", "Lên cấp", "meadow", "hero_bow_f2", "foot", 1.5), ("merge_burst", "Ghép hero", "meadow", "hero_bow_f2", "body", 1), ("summon_beam", "Gọi hero", "meadow", "hero_mage_f2", "foot", 1), ("star_fall", "Sao rơi", "desert", "hero_luck_f2", "foot", 1),
      ("cast_circle", "Vòng phép của Pip", "darkwood", "hero_mage_f2", "foot", 1), ("sea_circle", "Vòng gọi Kraken", "mire", "hero_hook_f2", "foot", 1), ("banner_ring", "Hiệu lệnh", "meadow", "hero_knight_f3", "body", 1), ("coin_burst", "Rơi vàng", "hideout", "", "foot", 1)]),
     ("Trạng thái", [("burn_status", "Cháy", "meadow", "mon_thorn_goblin", "foot", 1), ("poison_status", "Độc", "meadow", "mon_thorn_goblin", "foot", 1), ("slow_status", "Chậm", "meadow", "mon_thorn_goblin", "foot", 1), ("freeze_status", "Đóng băng", "meadow", "mon_thorn_goblin", "foot", 1),
      ("bleed_status", "Chảy máu", "meadow", "mon_thorn_goblin", "foot", 1), ("curse_status", "Nguyền", "meadow", "mon_thorn_goblin", "head", 1), ("stun_stars", "Choáng", "meadow", "mon_thorn_goblin", "head", 1)]),
     ("Elite và boss", [("mon_thorn_shroom", "Elder Shroom", "meadow", "", "body", 1), ("mon_sand_golem", "Ruin Golem", "desert", "", "body", 1), ("mon_rock_geode", "Geode Golem", "redrock", "", "body", 1), ("mon_sand_tyrant", "Sun Tyrant", "desert", "", "body", 1),
      ("tide_ring", "Sóng của Kraken", "mire", "", "body", 1), ("mon_howl_banshee", "Banshee", "darkwood", "", "body", 1), ("mon_sand_scorpion", "Bọ cạp", "desert", "hero_axe_f2", "body", 1), ("mon_mire_hexer", "Hexer", "mire", "hero_axe_f2", "body", 1), ("mon_rock_foreman", "Đốc công", "redrock", "hero_axe_f2", "body", 1), ("mon_sand_mummy", "Xác ướp", "desert", "hero_axe_f2", "body", 1)])]
BOX = 250      # css px of one half
def old(p): return subprocess.run(["git", "show", f"{REV}:{REL}{p}"], cwd=ROOT, capture_output=True, check=True).stdout
def uri(im, q=84): b = io.BytesIO(); im.save(b, "WEBP", quality=q, alpha_quality=60, method=4); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
def frames(sheet, it):
    r = it["rects"]; px, py = it["pivotX"] * it["fw"], (1 - it["pivotY"]) * it["fh"]
    return [(sheet.crop((r[q], r[q + 1], r[q] + r[q + 2], r[q + 1] + r[q + 3])), r[q + 4] - px, r[q + 5] - py) for q in range(0, len(r), 6)]
def pack_at(fr, s):
    """frames at s times their size on one sheet: numbers per frame are x, y, w, h, and the corner relative to the pivot"""
    ims = [f[0].resize((max(1, round(f[0].width * s)), max(1, round(f[0].height * s))), Image.LANCZOS) for f in fr]; W = max(1024, max(i.width for i in ims)); x = y = row = 0; at = []
    for i in ims:
        if x + i.width > W: x, y, row = 0, y + row + 1, 0
        at.append((x, y)); x += i.width + 1; row = max(row, i.height)
    o = Image.new("RGBA", (W, y + row))
    for i, p in zip(ims, at): o.paste(i, p)
    return dict(src=uri(o), f=[[*p, i.width, i.height, round(f[1] * s, 1), round(f[2] * s, 1)] for i, p, f in zip(ims, at, fr)])
def main():
    new_, old_ = json.loads((ART / "vfx.json").read_text(encoding="utf8"))["items"], json.loads(old("vfx.json"))["items"]; J = [{i["key"]: i for i in L_} for L_ in (old_, new_)]
    def one(a):
        key, name, bg, unit, where, sc = a; both = [frames(Image.open(io.BytesIO(old(f"Vfx/{key}.png"))).convert("RGBA"), J[0][key]), frames(Image.open(ART / f"Vfx/{key}.png").convert("RGBA"), J[1][key])]
        t = [(.4 if key in UNIT else .6) * sc / (16 * J[k][key]["k"]) for k in (0, 1)]      # tiles per texel
        big = [(o[0].width * o[0].height, o, t[k]) for k in (0, 1) for o in both[k]]; ext = [max(1.0, max((abs(v) for _, (im, x, y), s in big if im.width > 8 for v in ((x * s, (x + im.width) * s) if ax == 0 else (y * s, (y + im.height) * s))))) for ax in (0, 1)]
        lo = min(y * s for _, (im, x, y), s in big if im.width > 8); hi = max((y + im.height) * s for _, (im, x, y), s in big if im.width > 8); x0 = min(x * s for _, (im, x, y), s in big if im.width > 8); x1 = max((x + im.width) * s for _, (im, x, y), s in big if im.width > 8)
        if unit: lo = min(lo, -1.9 if where == "foot" else -1.1); hi = max(hi, .2 if where == "foot" else .9)
        z = min(80, (BOX - 24) / max(hi - lo, x1 - x0, 1)); return dict(key=key, name=name, bg=bg, unit=unit, where=where, z=round(z, 1), ox=round(BOX / 2 - (x0 + x1) / 2 * z, 1), oy=round(BOX / 2 - (lo + hi) / 2 * z, 1), v=[dict(pack_at(both[k], t[k] * z * 1.25), fps=J[k][key]["fps"], loop=J[k][key]["loop"]) for k in (0, 1)])
    with ThreadPoolExecutor(8) as ex: groups = [dict(name=n, items=list(ex.map(one, L_))) for n, L_ in G]
    U = {i["id"]: i for i in json.loads((ART / "units.json").read_text(encoding="utf8"))["items"]}; units = {}
    for n in sorted({a[3] for _, L_ in G for a in L_ if a[3]}):
        i = U[n]; fr = frames(Image.open(ART / f"Units/{n}.png").convert("RGBA"), i)[i["idle"]["start"]:][:i["idle"]["count"]]; units[n] = dict(pack_at(fr, 1.5 * 80 / 80 if i["ppu"] == 80 else 1.5 * 80 / i["ppu"]), fps=i["idle"]["fps"], h=i["topPx"] / i["ppu"])
    bgs = {n: uri(Image.open(ART / f"Bg/Field/bg_{n}.png").convert("RGB").crop((240, 900, 840, 1500)), 80) for n in sorted({a[2] for _, L_ in G for a in L_})}
    shots = []
    for n in ("1", "2", "3"):
        p = [OUT / f"game_{q}_{n}.jpg" for q in ("before", "after")]
        if all(q.exists() for q in p): shots.append(["data:image/jpeg;base64," + base64.b64encode(q.read_bytes()).decode() for q in p])
    data = json.dumps(dict(groups=groups, units=units, bgs=bgs, box=BOX, shots=shots), ensure_ascii=False); (OUT / "preview.html").write_text((HERE / "soft_lab.html").read_text(encoding="utf8").replace("/*DATA*/null", data), encoding="utf8"); print(sum(len(q["items"]) for q in groups), "effects,", round(len(data) / 1e6, 1), "MB")
main()
