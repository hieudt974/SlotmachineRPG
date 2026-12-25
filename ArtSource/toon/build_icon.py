"""App icon 1024 x 1024: Assets/AppIcon/icon.png (BuildAndroid.cs sets it), and the two layers of the adaptive icon (432 x 432)."""
import sys
import heroes, icons as Q
from kit import *
from rig import Pose, draw
OUT = ROOT / "SlotBattlerUnity/SlotBattler/Assets/AppIcon"
back = F(R(0, 0, 1024, 1024, 0), "#ffb52e") + "".join(F(P((512, 560), (512 + 1100 * math.cos(a), 560 + 1100 * math.sin(a)), (512 + 1100 * math.cos(a + .2), 560 + 1100 * math.sin(a + .2))), "#ffd23f") for a in [k * math.pi / 8 for k in range(16)]) + F(E(512, 560, 380), "#ffe887", .55)
u = {k: v for k, v in heroes.H["knight_f1"].items()}; p = Pose(eye="mad", mouth=1, lean=-5, lag=-8, R=(4, -26, -6), L=(-6, 6, 0))
hero = g(draw({**u, "noshadow": 1}, p), 506, 930, 4.35)
ims = render([(back + g(Q.I["gold"], 170, 200, 1.5, -14) + g(Q.I["star_gold"], 872, 820, 1.35, 12) + hero, 1024, 1024), (g(back, 0, 0, .422), 432, 432), (g(hero, 82, 62, .265), 432, 432)])
save(ims[0].convert("RGB"), OUT / "icon.png"); save(ims[1].convert("RGB"), OUT / "icon_back.png"); save(ims[2], OUT / "icon_front.png")
