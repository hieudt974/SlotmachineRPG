# Toon art

All art of the game since 2026-12-26: vector drawings written in Python, rendered to PNG with headless Chrome.
Edit the drawing, run the script, never touch the PNGs by hand. The pixel art it replaced is in `ArtBackup/pixel_2026-12-26`.

| Script | Draws | Time |
|---|---|---|
| `build_units.py [filter]` | heroes (40), monsters and bosses (48), summons (6): sheets, icons, faces, slot symbols, back view of the home march, `units.json` | 100 s for all (3 shards, then `merge`) |
| `build_vfx.py [vfx,props,meta]` | battle effects + `vfx.json`, projectiles, light show of a summon | 40 s (2 shards, then `merge`) |
| `build_ui.py [ui,icons,home,meta]` | frames, buttons, icons, skill tiles, slot cards, slot and gacha machine | 10 s |
| `build_bg.py [field,wall,home,menu] [theme]` | battlefields, walls, road and castles of the home march, menu patterns | 20 s |
| `font/bake_font.py` | label atlases from Be Vietnam Pro (OFL, `font/OFL.txt`) | 2 s |

Check a drawing first: `python preview.py heroes out.png mage walk` (modules `heroes`, `foes`; clips `rest idle walk attack bash power skill back`).

## Rules of the style
- Flat colour, ONE darker crescent lower right, outline in a dark shade of the same colour (`kit.S`). Bodies have an ink outline.
- Eggs with tiny feet. Heroes: white angry eyes without pupils. Enemies: a black mask with glowing yellow eyes.
- Funny first: waddling walk, big squash before a blow, wide open mouth on the hit (`rig.py`). Hits are fat stars, smoke is round puffs.
- Attack clips have 6 frames and hit on the third (`Unit.StrikeAt`). Bosses: `skill=(kind, frames, hit frame, ms per frame)`.

## Sizes
Code counts in logical pixels, 1 = 3 canvas units, 80 canvas units = 1 tile. Files hold `K = 3` texels per logical pixel
(`kit.K` = `Art.K`); sheets with another density say so (`k` in `vfx.json` / `meta_art.json`, `iconK` in `units.json`).
Frames are trimmed and packed (`rects`: x, y, w, h, ox, oy). Sides of compressed textures divide by 4.

A new hero: 4 entries in `heroes.py`. A new monster: one entry in `foes.py`. Then `python build_units.py <name>`.
