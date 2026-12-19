# Slot Battler — third-party credits

All character, monster, UI, icon, card and background art in `SlotBattlerUnity/SlotBattler/Assets/Resources/Art`
was drawn for this project by scripts in `ArtSource/` (Python + Pillow, no image model). Sound effects and music in
`Assets/Resources/Audio` are synthesised by `ArtSource/audio`. The following third-party work was used:

| What | Where it is used | Licence |
|---|---|---|
| **pixelfx** by Patch — https://github.com/patch-gg/pixelfx | `Tools/pixelfx` (tool). Most sprite sheets in `Assets/Resources/Art/Vfx` were rendered with it (`ArtSource/vfx/build_vfx.py`, sources listed in `ArtSource/vfx/vfx_sources.json`). | MIT, Copyright (c) 2026 Patch, Copyright (c) 2026 Hugo Duprez |
| **Sprite Fusion pixel art VFX** by Hugo Duprez — https://www.spritefusion.com/pixel-art-vfx | Several pixelfx effects adapt it (see `Tools/pixelfx/NOTICE.md`). | MIT, Copyright (c) 2026 Hugo Duprez |
| **Hollow Crown** by rehan-remade — https://github.com/rehan-remade/hollow-crown | Adapted inside pixelfx (`src/core/act.js`); not shipped in the game. | MIT |
| **agent-sprite-forge** (`codeart2d` skill) — https://github.com/0x0funky/agent-sprite-forge | `.claude/skills/codeart2d`: workflow used to draw the pixel art in code. Not shipped in the game. | MIT |
| **Pixelta** typeface by Blankids Studio — www.blankidsfonts.com | `Pixelta.ttf` (supplied by the project owner) is baked into the game's font atlases `Assets/Resources/Art/Font/font_px.png`, `font_pxb.png` by `ArtSource/font/bake_pixelta.py`. The font has 89 characters; quotes, arrows, star, tick and a few other symbols were drawn for this project on the same pixel grid. | Blankids Studio font licence, held by the project owner |

The pixelfx gallery font ("Patch Pixel") is *not* covered by pixelfx's MIT licence and is not used here.
