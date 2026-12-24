# PA4 – Slot Battler

The checked-in assets are ready for Unity. The offline tools are only needed to regenerate art.

## Rebuild

Use Node 22 and FFmpeg on PATH, from the repository root. Pick a dedicated output directory.

```powershell
node ArtSource/pa4/build.mjs "$env:TEMP/SlotBattlerPA4"
```

The output includes previews for heroes, monsters, portraits, summons, projectiles and effects. To regenerate and copy the 335 PNGs, units.json and vfx.json to Resources/Art, run the command again with `--install`. Existing .meta files stay in place. Run the verifier with Python, Pillow and NumPy. Each viewer reads installed assets and embeds them in a standalone HTML file.

```powershell
python ArtSource/verify_assets.py
node ArtSource/pa4/preview.mjs "$env:TEMP/SlotBattlerPA4"
node ArtSource/pa4/monsters/preview.mjs "$env:TEMP/SlotBattlerPA4"
```

Reapply PA4 after regenerating older Redthorn or PixelFX assets. Those generators target the same Resources paths. Use `python ArtSource/verify_assets.py --legacy` for the older gen_props specification.

## Sources

- `art/` contains the ten approved PA4 evolution sheets. The order is Rowan, Fern, Pip, Mira, Otto, Brunn, Nyx, Bo, Morrow and Jinx. Each has four forms from left to right.
- `forms.mjs` detects the four silhouettes and samples their pixel colors. Run it with an output directory to inspect the socket grids. The coordinates in `rig.mjs` use a 96 × 72 grid with the feet at y = 68.
- `animate.mjs` assembles the character parts, attacks and weapon trails. `heroes.mjs` packs two rows of nine frames, six idle icons and one 48 × 48 portrait. The attack duration comes from BattleSim. The first attack pose also serves as the cast hold.
- `summons/` and `motion/` are the previous summon and PixelFX sheets used as motion references for the additional passes in `summons.mjs` and `effects.mjs`. They stay outside Unity. The VFX frame counts, pivots and rates are defined in the existing vfx.json.
- `projectiles.mjs` draws 28 right-facing projectile and effect sprites at the original dimensions. The number, level, shadow and targeting textures remain shared with the rest of the game.
- The hero viewer uses a sample 420 ms attack and a short idle recovery. In combat the game chooses the duration.

## Slot symbols

**Replaced by `ArtSource/stylea` (units, effects, projectiles, slot symbols); the scripts below would overwrite that set.**

The reels show a simplified head per hero, `Resources/Art/Slot/hero_<name>.png` (48 × 48, one for all four forms). `ArtSource/slot/build_slot.py` draws and installs them with their .meta files. Every new hero needs one: add `h_<name>(c)` to that script and run it. It stops if a hero in Db.cs has no drawing, and `verify_assets.py` fails if the file is missing.

```powershell
python ArtSource/slot/build_slot.py
```

## Monsters

- `monsters/art/` contains the 14 approved reference sheets. `monsters/forms.json` maps 47 enemy IDs to source rectangles, ranks, camps and pixel heights. `monsters/rigs.mjs` defines the joints, part masks and attack motions for each enemy.
- `monsters/build.mjs` packs six idle, six movement and six attack frames per monster. Each six-frame icon strip omits the ground shadow. The packer measures the union of all poses around the foot pivot. It preserves the runtime scale and animation rates.
- `monsters/connected.mjs` uses native pixel joints for King Gorrum, Blade Dancer, Moonfang, Werewolf, Dire Wolf, Banshee and Wisp. Recheck the masks if their sampled sizes change. Each of the 126 frames must form one connected silhouette before the renderer adds effects and shadows.
- `monsters/effects.mjs` creates seven camp impacts, 18 special attacks and three additional bursts. The camp impact key is the enemy ID with the final segment replaced by `hit`. Special attacks and bursts use the full enemy ID. Ground effects draw below combatants in Views.cs.
- `monsters/projectiles.mjs` draws 13 ranged sprites. The renderer selects the enemy sprite by ID and uses the Rock Thrower boulder for King Gorrum. Projectile simulation and rotation still use the original projectile name.
- `PA4-Monsters.html` shows the installed sheets by camp. The attack preview uses a 300 ms basic attack. Cast windups hold frame zero in the game.
