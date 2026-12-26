# Slot Battler — third-party credits

All art in `SlotBattlerUnity/SlotBattler/Assets/Resources/Art` (heroes, monsters, effects, UI, icons, cards, backdrops) and the app
icon was drawn for this project in code by `ArtSource/toon` (Python, SVG, headless Chrome; no image model). The pixel art it replaced on
2026-12-26 is kept in `ArtBackup/pixel_2026-12-26` and is not in the build; rows marked *backup only* concern that art. Sound effects and music in
`Assets/Resources/Audio` are synthesised by `ArtSource/audio`. The following third-party work was used:

| What | Where it is used | Licence |
|---|---|---|
| **Tiny Swords** (Free Pack and Update 010) by Pixel Frog — https://pixelfrog-assets.itch.io/tiny-swords | `Assets/3rdPartyAsset/Tiny Swords*` (supplied by the project owner). Not used in the game any more: the heroes and monsters are drawn in code. The old sheets cut from it were removed; they are in git history. | Pixel Frog asset licence (commercial use allowed), held by the project owner |
| **Super Pixel Effects Gigapack (Free Version)** by Will Tice / unTied Games — https://untiedgames.itch.io/super-pixel-effects-gigapack | `Assets/3rdPartyAsset/Super Pixel Effects Gigapack (Free Version)` (supplied by the project owner; not used in the game yet). Credit line required: "Pixel Art Assets - Will Tice / unTied Games". | unTied Games licence (see the pack's `license.txt`) |
| **Be Vietnam Pro** typeface by The Be Vietnam Pro Project Authors — https://github.com/bettergui/BeVietnamPro | The label atlases `font_px.png`, `font_pxb.png`, `font_home.png` in `Assets/Resources/Art/Font`, baked from it by `ArtSource/toon/font/bake_font.py`. | SIL Open Font License 1.1 (`ToonFont-OFL.txt` next to the atlases, shipped with the game) |
| **pixelfx** by Patch — https://github.com/patch-gg/pixelfx | *Backup only.* `Tools/pixelfx` (tool). Most sprite sheets of the old `Art/Vfx` were rendered with it (`ArtSource/vfx/build_vfx.py`, sources listed in `ArtSource/vfx/vfx_sources.json`). | MIT, Copyright (c) 2026 Patch, Copyright (c) 2026 Hugo Duprez |
| **Sprite Fusion pixel art VFX** by Hugo Duprez — https://www.spritefusion.com/pixel-art-vfx | *Backup only.* Several pixelfx effects adapt it (see `Tools/pixelfx/NOTICE.md`). | MIT, Copyright (c) 2026 Hugo Duprez |
| **Hollow Crown** by rehan-remade — https://github.com/rehan-remade/hollow-crown | Adapted inside pixelfx (`src/core/act.js`); not shipped in the game. | MIT |
| **agent-sprite-forge** (`codeart2d` skill) — https://github.com/0x0funky/agent-sprite-forge | `.claude/skills/codeart2d`: workflow used to draw the pixel art in code. Not shipped in the game. | MIT |
| **Pixelta** typeface by Blankids Studio — www.blankidsfonts.com | *Backup only.* `Pixelta.ttf` (supplied by the project owner) was baked into the old font atlases by `ArtSource/font/bake_pixelta.py`. The font has 89 characters; quotes, arrows, star, tick and a few other symbols were drawn for this project on the same pixel grid. | Blankids Studio font licence, held by the project owner |

The pixelfx gallery font ("Patch Pixel") is *not* covered by pixelfx's MIT licence and is not used here.
