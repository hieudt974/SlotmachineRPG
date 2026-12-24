"""Check installed field textures against the game database and a fresh local build."""
from pathlib import Path
from PIL import Image
import re

here = Path(__file__).resolve().parent
assets = here.parents[1] / "SlotBattlerUnity/SlotBattler/Assets"
art = assets / "Resources/Art"
db = (assets / "Scripts/Core/Db.cs").read_text(encoding="utf-8-sig")
cards = set(re.findall(r'\bC\("(slot_\w+)"', db))
skills = set(re.findall(r'\b(?:Act|Pas|Atk)\("(\w+)"', db))
themes = set(re.findall(r'AddCamp\("[^"]+", "(bg_\w+)"', db))
assert len(themes) == 7 and len(skills) == 60 and len(cards) == 28
required = {}
def require(folder, names, size):
    for name in names:
        required[Path(folder, "Field", name + ".png")] = size

require("Skills", skills, (40, 40))
require("Cards", cards, (40, 40))
require("Cards", ["small_" + c for c in cards], (20, 20))
require("Bg", themes | {"bg_home"}, (360, 800))
require("Bg", ["wall_" + t for t in themes], (360, 72))
require("Icons", ["flag_" + t for t in themes], (20, 24))
require("Icons", ["kind_active", "kind_passive", "kind_attack"], (16, 16))
require("Bg", ["bg_slot"], (360, 300))
require("UI", ["wave_pin"], (12, 12))
require("UI", ["slot_frame"], (190, 190))
require("UI", ["slot_" + k for k in "joker cell cell_hit cell_bomb win target swap".split()], (48, 48))
require("Props", ["lv_" + str(n) for n in range(1,5)], (24, 16))

def files(folder):
    return {p.relative_to(folder) for p in folder.glob("*/Field/*.png")}

installed = files(art)
built = files(here / "out")
assert installed == built, ("Run build.py first. Differences", installed ^ built)
assert required.keys() <= installed, required.keys() - installed
guids = set()
for rel in sorted(installed):
    png = art / rel
    meta = Path(str(png) + ".meta").read_text()
    guid = re.search(r"guid: ([a-f0-9]{32})", meta)[1]
    assert guid not in guids, rel
    guids.add(guid)
    with Image.open(png) as a, Image.open(here / "out" / rel) as b:
        assert a.size == b.size == required.get(rel, a.size), rel
        assert a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes(), rel
        assert a.getbbox(), rel
        if rel.stem == "slot_frame":
            assert a.getchannel("A").crop((20,20,170,170)).getbbox() is None
print(f"OK: {len(installed)} Field sprites, {len(guids)} distinct GUIDs, {len(skills)} skills, {len(cards)} card pairs, {len(themes)} camps")

