"""Picture of the loading screen (take B of splash_lab.py: one slot machine, Rowan stuck in its middle reel) in three layers -> Art/Splash.
LoadingScreen.cs puts them together for every phone. Change the drawing in splash_lab.py, then run this.
back.png  1080 x 2640: one flat sky with a disc of light
scene.png 1400 x 1760: machine and ground; wider than the screen, so a smaller scale on short phones shows no cut
logo.png  trimmed"""
from splash_lab import *
OUT = ART / "Splash"

if __name__ == "__main__":
    sky, scene_ = TAKES["B"]; cells = [(back_(*sky), 1080, 2640), (scene_(), W, H), (logo(600, 450, 1, -3), 1200, 900)]
    with ThreadPoolExecutor(3) as ex: a, b, c = [r[0] for r in ex.map(lambda q: render([q]), cells)]
    save(a.convert("RGB"), OUT / "back.png"); save(b, OUT / "scene.png"); c = pad4(c.crop(c.getbbox())); save(c, OUT / "logo.png"); print("logo", c.size)
