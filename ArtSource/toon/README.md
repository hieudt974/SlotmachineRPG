# Toon art

All art of the game since 2026-12-26: vector drawings written in Python, rendered to PNG with headless Chrome.
Edit the drawing, run the script, never touch the PNGs by hand. The pixel art it replaced is in `ArtBackup/pixel_2026-12-26`.

| Script | Draws | Time |
|---|---|---|
| `build_units.py [filter]` | heroes (40), monsters and bosses (48), summons (6): sheets, icons, faces, slot symbols, back view of the home march, `units.json` | 100 s for all (3 shards, then `merge`) |
| `showcase.py` | the concept sheets shown on the dashboard page "Asset", made of the finished sprites: run it after `build_units.py` | 10 s |
| `build_vfx.py [vfx,props,meta,upgrade]` | battle effects + `vfx.json`, projectiles, light show of a summon; `upgrade`: stars, arrow and bursts of RANK UP / STAR UP (`Art/Meta/upgrade`, moved by `UpgradeFx.cs`; film it with `SB_AUTOPLAY_META=upgrade`) | 40 s (2 shards, then `merge`) |
| `build_ui.py [ui,icons,home,meta] [name]` | frames, buttons, icons, skill tiles, slot cards, slot and gacha machine | 10 s |
| `build_bg.py [field,wall,home,menu] [theme]` | battlefields, walls, road and view of the home march, menu patterns | 20 s |
| `vista.py`, `vista_lab.py OUTDIR [A,B,C,D]` | the boss's fortress in the distance behind the home march; the lab renders the takes that were not picked | 10 s |
| `build_icon.py` | app icon + the two layers of Android's adaptive icon, `Assets/AppIcon` | 5 s |
| `build_splash.py` | loading screen in three layers, `Art/Splash` (put together by `LoadingScreen.cs`) | 10 s |
| `brand_lab.py OUTDIR [icons,splash,logo] [filter]`, `brand_board.py DIR` | logo and all takes of icon and splash; picked: icon 2, splash 3. The board shows them side by side | 20 s |
| `subbar_lab.py OUTDIR SCREENSHOT` | takes for the bottom bar of the hero detail; picked: B (green Deploy, one switch for the heroes) | 5 s |
| `topbar_lab.py OUTDIR CAMPAIGN HEROES SUMMON`, then `camptitle_lab.py OUTDIR`, then `homebtn_lab.py OUTDIR` | takes for the home screen without heavy plates: currencies, CAMP label, wave text, big buttons. Picked: A (floating pills), 2 (lines beside the label), a (yellow text) and 1 (two rows, narrower) | 5 s each |
| `verge_lab.py OUTDIR SCREENSHOT [props]` | takes for the two sides of the marching road (fewer, smaller things, new trees); writes `preview.html` with the march in motion. Picked: B with tree 1 (`build_bg.VERGE`, placed by `HomeMarch.Verge`) | 60 s |
| `build_cutins.py [hero,hero \| fx \| acts \| all]` | cut-ins of the 30 evolutions (before the EVOLUTION popup): `Art/Cutin` (a sheet of layers per hero and form, `fx.png`) and `Art/cutins.json`. Drawings: `cutin_art.py` (`python cutin_art.py OUT.png [hero]` shows them), acts: `cutin_acts.py`. `view OUT.html [SCREENSHOT]` plays all of them in a browser | all 60 s, acts 1 s |
| `cutin_lab.py OUTDIR FIELD POPUP`, page in `cutin_lab.html` | the first concept with two takes; picked: A (slanted band) | 15 s |
| `build_portraits.py [hero]` | pictures of the hero cards, `Art/Portraits` (one per hero, first form; `light.png` is laid over the colour of the card). `preview OUTDIR SCREENSHOT` shows old against new. The old faces stay in `Units`: `HeroesPage.CardPictures = false` brings them back | 10 s |
| `crest.py` (no script, imported) | Rowan's plume and its holder, one drawing for his sprite, march, card, cut-ins and the app icon, traced from the user's concept `Concept/Rowan_v02/rowan_f3.webp` (from behind: `rowan_back_f1.webp`; his hair in the cut-in, `cutin_art.rowan_hair`: `rowan_cutin_f1.webp`; the cape seen from the front, `heroes.cape_low`: `rowan_cape_front.webp`). After a change: `build_units.py hero_knight`, `build_cutins.py knight`, `build_portraits.py knight`, `build_ui.py icons shard_knight`, `build_icon.py`, `build_splash.py`, `showcase.py` | - |
| `nyx.py` (no script, imported) | everything of Nyx: sprites of her 4 forms, form 1 from behind, the busts of her cut-ins and card, dagger and scythe, traced from the user's concept in `Concept/Nyx_v02`. Forms 2 to 4 have only a plain back (`plain_back`), without a concept: the march shows form 1 of every hero (`HomeScreen.MarchFirstForm`; false: the form of the star rank). After a change: `build_units.py hero_blade`, `build_cutins.py blade`, `build_portraits.py blade`, `build_ui.py icons shard_blade`, `build_splash.py`, `showcase.py` (all side by side but the last: 40 s) | - |
| `pip_art.py` (no script, imported) | everything of Pip: sprites of his 4 forms, form 1 from behind, the busts of his cut-ins and card, staffs and books, traced from the user's concept in `Concept/Pip_v02`. The hat is two layers, `under` (far half of the brim, behind the head) and `hat`: give both the same keys in `cutin_acts.py`. Below it `head()` draws a whole head of hair, for the moments the hat jumps off. Forms 2 to 4 have only a plain back. After a change: `build_units.py hero_mage`, `build_cutins.py mage`, `build_portraits.py mage`, `build_ui.py icons shard_mage`, `build_splash.py`, `showcase.py` (all side by side but the last: 40 s) | - |
| `thorn.py` (no script, imported) | Briarling and Elder Shroom of camp 1, traced from the user's concept in `Concept/Redthorn_v02`. After a change: `build_units.py thorn_briar,thorn_shroom`, then `showcase.py` | - |
| `bosses.py` (no script, imported) | the seven bosses, after the user's attack sheets in `Concept/Boss_v02`. Each has key poses of its own (`KING_KEYS` ...) and lists of them for attack and skill at the end of the file. A hammer held with two hands moves as one piece with both fists on its handle (`mid`, `rot`, `sep`: middle between the fists, turn, their distance), the arms follow. Mouths stay simple: few large teeth. The Sun Tyrant (second drawing, 2026-12-27) has hands without fingers: `tyrant_mitten` hangs or is raised, `tyrant_fist` holds the staff, `tyrant_sleeve` leads to them. After a change: `build_units.py thorn_boar,mire_gnash,sand_tyrant,rock_cinderjaw,howl_moonfang,band_raven,fort_king`, then `showcase.py` | - |
| `mire_sand.py` (no script, imported) | Shellback and Dartfly of camp 2, Ruin Golem of camp 3, traced from the user's concept in `Concept/MireSand_v02`. Shellback's club and the golem's arms correct the hand poses of `rig.attack` themselves (`club`, `SLAM_R`, `SLAM_L`). After a change: `build_units.py mire_shellback,mire_dartfly,sand_golem`, then `showcase.py` | - |
| `fern.py` (no script, imported) | everything of Fern: sprites of her 4 forms, form 1 from behind, the busts of her cut-ins, bows and quivers, traced from the user's concept in `Concept/Fern_v02`. Those pictures were painted over real frames, so `lay` / `lay_back` take the pose of that frame out again and she keeps her size on the rig. No mouth in any form. Forms 2 to 4 have only the old plain back (`heroes.py`). Her hero card (`build_portraits.py bow`) is still the old drawing: the user approves a take first (`python fern.py OUT.png` draws the open one, now against new). After a change: `build_units.py hero_bow`, `build_cutins.py bow`, `build_ui.py icons shard_bow`, `build_splash.py`, `showcase.py` (all side by side but the last: 30 s) | - |
| `bo.py` (no script, imported) | Bo in battle and in his cut-ins: sprites of his 4 forms, harpoon, anchor, trident, his own attack clips (`thrust`, `chop`), traced from the user's concept in `Concept/Bo_v02`. The busts are the same paths turned to the right (`bust`, `WARP`); below the band the body goes on (`LONG`), or his round bottom floats above its edge. The home march and ALL icons (icon, face, slot symbol, shard, card) still show the old Bo, as the user asked: `old_bo` in `heroes.py`, handed over as `ui`, which `build_units.py` and `icons.py` prefer for those pictures. After a change: `build_units.py hero_hook`, `build_cutins.py hook,fx`, then `showcase.py` | - |
| `font/bake_font.py` | label atlases from Be Vietnam Pro (OFL, `font/OFL.txt`), each letter with its baked outline | 25 s |

Check a drawing first: `python preview.py heroes out.png mage walk` (modules `heroes`, `foes`; clips `rest idle walk attack bash power whirl sun sky dance cast skill back`).

## Rules of the style
- Flat colour, ONE darker crescent lower right, outline in a dark shade of the same colour (`kit.S`). Bodies have an ink outline.
- Eggs with tiny feet. Heroes: white angry eyes without pupils. Enemies: a black mask with glowing yellow eyes.
- What belongs together is ONE piece: a tuft and its hood, ears and a head, hair and beard share one outline (`kit.union`). What is mounted sits in a holder on the hat (plume, horns), never on the skin. Rings and ribbons go around: far half behind the body, near half in front.
- Funny first: waddling walk, big squash before a blow, wide open mouth on the hit (`rig.py`). Hits are fat stars, smoke is round puffs.
- Attack clips have 6 frames and hit on the third (`Unit.StrikeAt`). Bosses: `skill=(clip, frames, hit frame, ms per frame)`, see `unit` in `bosses.py`.

- Cuts (`build_vfx.swoosh`, used by every `slash`) are ONE smooth shape without outline: the tail melts into the air, the head is round. Never put several arcs or an outline together. Plain attacks get no cut on top of the swing in the sheet, only areas do.
- Effects are drawn with `PAD` logical px around the old cell, or whatever flies out is cut off in a straight line; the script reports what still is. New or retimed effects go into `NEW`, not into the old list.

- Slams (Elder Shroom, Ruin and Geode Golem, Sun Tyrant: `slam` in `build_vfx.py`) are true circles, `radius` = damage area, drawn ABOVE the units with a middle that clears fast; only `ground_crack` lies below them (`BattleSim.Slam`). `breath_fire` (Cinderjaw) has three equal parts: start, loop, end; it starts at his mouth (`BattleSim.Mouth`: change it with the `fire` pose in `bosses.py`).
- Skills with a clip of their own (`clips` in `build_units.py`, `UnitItem.Own` in `Core/Art.cs`): one-shots are a `Unit.Pose` (Shield Bash, Power Shot, Whirlwind, Sunfall `sunCall`, Arrow Rain `skyShot`), loops run as long as `Unit.channel` is set (`dance` for Phantom Legion, `cast` for Pip's Meteor Storm, Chain Spark and Astral Beam, `seaCall` for Bo's Kraken). In `cast` the orb of the staff stays on one point (`rig.tip_of`): it goes to `hitboxes.csv` as `staff_x`, `staff_y`, and beam and lightning start there (`Unit.Staff`).
- `sun_zone` and `sun_ray` are drawn for one moment of impact, 0.35 s after they start (`SUN_HIT`, `SUN_RAY`, `BattleSim.SunHit`): change them together.

## Hit circles
`build_units.py` measures every body (without weapon and shadow) and writes middle and radius in tiles to `Resources/Config/hitboxes.csv`; `build_units.py hitbox` does only that (all units, 10 s). Areas and shots are tested with these circles (`Unit.Center`, `Unit.hit`). See them: battle test, ANIM / VFX, GIZMOS.

## Sizes
The far view of the home march is 540 x 760 rows: the 540 x 540 square of the 9:16 screen and `vista.HIGH` = 220 rows of sky above it for tall phones. The game never stretches it: `HomeMarch.ViewUv` zooms it a little around the crest and shows more sky (check: `SB_AUTOPLAY_META=views`, all camps from 1800 to 2640).
Code counts in logical pixels, 1 = 3 canvas units, 80 canvas units = 1 tile. Files hold `K = 3` texels per logical pixel
(`kit.K` = `Art.K`); sheets with another density say so (`k` in `vfx.json` / `meta_art.json`, `iconK` in `units.json`).
Frames are trimmed and packed (`rects`: x, y, w, h, ox, oy). Sides of compressed textures divide by 4.

## Cut-ins
An act is data: layers with keys (drop, pop, spring ...), timed from the BEAT, the moment the old form turns into the new one. `Scripts/Run/CutIn.cs` and `cutin_view.html` both play it: change one, change the other.
Every hero has his own running gag (Rowan: things fall on his head, Nyx: eyes in the dark, Pip: spells go wrong ...); form 4 gets the longest and loudest act. Check in Unity: `SB_AUTOPLAY_META=cutins`.

A new hero: 4 entries in `heroes.py` and a colour in `icons.HC` (also paints the hero shard: `python build_ui.py icons shard`). A new monster: one entry in `foes.py`. Then `python build_units.py <name>`. A hero also needs his four busts in `cutin_art.py` and three acts in `cutin_acts.py`; without them the popup simply comes at once.
