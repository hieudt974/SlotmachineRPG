# Style A battle art

The big-head pixel cast approved on 2026-12-24: 40 hero forms, 47 monsters, 7 summons, 44 projectiles, 105 effects and 10 slot symbols, all drawn from text maps in one palette (`pal.py`). In battle one drawn pixel covers 2 x 2 pixels of the map (6 screen pixels at 1080 wide).

```powershell
python ArtSource/stylea/build_units.py --install
python ArtSource/stylea/effects.py --install
python ArtSource/stylea/build_props.py --install
python ArtSource/verify_assets.py
```

Without `--install` the files go to `ArtSource/stylea/out/` (not in git). `.meta` files are never written; Unity makes them for new files.

| File | Holds |
|---|---|
| `heroes1.py`, `heroes2.py` | hero forms, as layered parts |
| `mon_a.py`, `mon_b.py`, `mon_v2.py` | monsters by camp; `mon_v2` replaces 15 of them |
| `bosses.py`, `boss/` | the seven bosses: seen from the front, a file each, with their skill clips and field effects (they replace the side-view parts of `mon_a` and `mon_b`) |
| `misc.py` | summons, projectiles, slot symbols |
| `rig.py` | role of each part and the attack type (`RIG`), pose tables (`ATK`), sleeves, smears |
| `areas.py` | effects that show a damage area, and the loops of the conditions (poison, bleed, curse, freeze) |
| `skills.py` | hero skills with poses of their own: Shield Bash (Rowan) and Power Shot (Fern), forms 2 to 4, with their effects and the arrow |
| `effects.py` | the other battle effects; frame counts, rates and pivots are read from `vfx.json` and stay as they are; `vfx_sizes.json` holds the cell sizes they are drawn from |

A new hero needs four forms in `heroes2.py`, four lines in `RIG` and a head in `SYMBOLS` (`misc.py`, at most 16 x 16).

Sheets (all but the bosses): `Units/<id>.png` is 9 x 2 cells at one texel per drawn pixel (`ppu` 40 / 3): 6 idle, 6 walk, 6 attack. The blow lands on attack frame 2 (counted from 0). Icons, portraits and symbols are stored at 3x or 2x because the screens draw them 1:1.

## Areas

What the player sees of an area is what it hits. An effect in `areas.py` has a `radius` in `vfx.json` and its pivot in the middle of the damage circle; cones open to the right. The battle code calls `onAreaVfx(key, middle, radius)` or `onConeVfx(key, origin, direction, reach)` with the numbers of the damage, and Views.cs scales the sheet to them. Draw a sheet close to the radius it is used with, or its pixels get a different size. `verify_assets.py` checks how far each sheet is drawn, `Tools/dev/rules.sh` that every area effect in battle has a damage area with the same middle and size.

To look at a skill: BattleTest scene, ANIM / VFX (the orange shape is the damage, the green one healing and buffs). For pictures of a list of actions, run the mirror project with `SB_AUTOPLAY_SCENE=BattleTest` and `SB_AUTOPLAY_PREVIEW="Fireball@.8;1.1,Cinderjaw / Attack@.75"` (label, seconds; the action starts at 0.55).

`SB_AUTOPLAY_GIZMOS=0` leaves the shapes out. The three training dummies can be dragged anywhere, RESET puts them back; `SB_AUTOPLAY_DRAG=1` checks that.

A shot that explodes has its area around the shot (`p.pos`), not around the feet of its target.

Poses of a hero skill: a painter in `CLIPS` (`skills.py`), the field in `UnitItem` (Art.cs), the times in a `Unit.Pose` (Unit.cs) handed to `Swing` in `TryCastSkill`. The blow lands when the last pose starts.

A new condition: a loop in `STATUS` (`areas.py`), its key in `onUnit` and a line in `marks` in Views.cs.

## Bosses

Bosses face the player, seen slightly from above, and are never mirrored (`front` in `units.json`). Each has its own skill animation:

| Boss | Basic attack | Skill |
|---|---|---|
| Redthorn Boar | lifts the mallet over its head and slams it: circle of 1.6 | drags the mallet, paws the ground, charges down the lane |
| Gnash the Maw | swing of the anchor: cone of 3.5, 130 degrees | anchor sweep all the way round: circle of 3.6 |
| Sun Tyrant | small sun from the chest stone | beam that burns a circle around him |
| Cinderjaw | bite: cone of 3.3, 100 degrees | draws breath, then a cone of fire |
| Moonfang | two claw swipes: cone of 3, 120 degrees | howls at the moon |
| Raven Queen | flicks a dagger feather | folds her wings, bursts open, five feathers |
| King Gorrum | drops the hammer like a cane: circle of 1.8 | overhead blow, rows of ice |

Sheet: 6 idle, 4 walk, 6 attack (contact on frame 2), then the skill. `skill.hit` is the first frame after the wind-up: the frames before it are stretched over the cast time (`BeginCast`), the rest play for `skill.ms` when the skill goes off, while the boss stands still (`BossRecover` in BattleSim.cs). Keep that part close to `BossRecover`.

Field effects are one texel per drawn pixel (`bossFx` in Views.cs). The fire is (and the anchor sweep was, `mon_mire_gnash_*` is not used any more) drawn in seven directions, 30 degrees apart (`<id>_30` .. `<id>_180`; the left side is mirrored), because turning a sprite would break up its pixels. Their reach follows the ranges in BattleSkills.cs and BattleTraits.cs: change both together. Boss icons are stored at 1x; the screens scale them by a whole number.

Unit size in battle: `PPU` in `build_units.py`. Keep a drawn pixel a whole number of map pixels (`80 / 3 / n`: n = 2 now, 3 was the first version), and change these with it: the projectile factor in `build_props.py`, the texels per pixel in `effects.py` with the two scales in Views.cs, and the divisor in `SBSpriteOutline.shader`. Effects worn by a unit follow its size, effects that cover an area keep the size of that area.

Not part of the set: `telegraph_*`, `shadow`, `white`, `lv_*`, `num_*` in Props, and the large hero art of the hero and summon screens (`Art/Meta`).
