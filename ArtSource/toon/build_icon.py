"""App icon (the slot knight, take 2 of brand_lab.py) -> Assets/AppIcon: icon.png 1024 x 1024 and the two layers of Android's adaptive icon, 432 x 432.
Assets/Editor/BuildAndroid.cs hands them to the build."""
from kit import *
from brand_lab import icon_b_back, icon_b_front
OUT = ROOT / "SlotBattlerUnity/SlotBattler/Assets/AppIcon"
b, f = icon_b_back(), icon_b_front(); q = .26      # a phone may cut the layers to a circle of 288 pixels: lever and plume stay inside
ims = render([(b + f, 1024, 1024), (g(icon_b_back(None), 0, 0, .422), 432, 432), (g(f, 216 - 525 * q, 216 - 535 * q, q), 432, 432)])
save(ims[0].convert("RGB"), OUT / "icon.png"); save(ims[1].convert("RGB"), OUT / "icon_back.png"); save(ims[2], OUT / "icon_front.png")
