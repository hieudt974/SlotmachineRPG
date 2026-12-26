"""Picture of the loading screen (take 3 of brand_lab.py) in three layers -> Art/Splash. LoadingScreen.cs puts them together for every phone.
back.png  1080 x 2640: the rays, their middle 1070 above the lower edge
scene.png 1400 x 1760: machine, Jester, heroes; wider than the screen, so a smaller scale on short phones shows no cut
logo.png  trimmed"""
from brand_lab import *
OUT = ART / "Splash"; W, H, DX, DY = 1400, 1760, 160, 640      # the scene is drawn in the 1080 x 2400 picture of brand_lab: this is its corner

def rays():
    y = 2640 - 1070; box = R(0, 0, 1080, 2640, 0)
    return burst(540, y, "#5a2ab8", "#7440d8", 20, 2600, box=box) + F(E(540, y, 680), "#a060f0", .5) + F(E(540, y, 500), "#ff8ad0", .45)
def scene_():
    s = S(C((-400, 2030), (0, 1975), (270, 1950), (540, 1940), (810, 1950), (1080, 1975), (1480, 2030), (1480, 2600), (-400, 2600), t=.8), "#4a2298", "#241050", 10, (0, 16), "#7a50d8")
    s += g(machine(), 540, 1990, 1.06) + g(Q.JOKERFACE("n", True), 540, 960, 2.15); rn = random.Random(11)
    for x, y in [(80, 800), (210, 900), (330, 780), (70, 1010), (190, 1090), (90, 1210), (200, 1300), (-60, 900), (740, 790), (870, 880), (1000, 790), (830, 1020), (1010, 1030), (900, 1150), (1120, 930), (290, 990), (770, 930), (960, 930), (-40, 1130), (1130, 1180)]:
        s += coin(x + rn.randint(-20, 20), y + rn.randint(-20, 20), rn.uniform(.6, 1.15), rn.uniform(-40, 40), rn.uniform(.5, 1))
    fly = lambda l, **k: Pose(lean=l, eye="mad", mouth=1, lag=-14, **{**dict(R=(8, -44, 6), L=(-8, -30, -10), fL=(-12, -10, 40), fR=(14, -16, -30)), **k})
    s += unit("blade_f1", fly(12), 150, 1475, 1.6, True) + unit("bow_f1", fly(10, R=(6, -8, -10)), 950, 1690, 1.65)
    # a heap of coins, the bar lies on it
    for row, y in enumerate((2215, 2270, 2325, 2385)):
        for i in range(13): s += coin(-130 + i * 115 + (row % 2) * 57, y + rn.randint(-10, 10) + round(abs(i - 6) * -5), rn.uniform(1.25, 1.5), rn.randint(-20, 20))
    s += unit("mage_f1", fly(-9), 225, 2090, 2.35, True) + unit("axe_f1", fly(11, R=(4, -36, 0)), 850, 2095, 2.4)
    return g(s + unit("knight_f1", fly(6, R=(10, -44, 14)), 525, 2190, 3.05), DX, -DY)

if __name__ == "__main__":
    cells = [(rays(), 1080, 2640), (scene_(), W, H), (logo(600, 450, 1, -3), 1200, 900)]
    with ThreadPoolExecutor(3) as ex: a, b, c = [r[0] for r in ex.map(lambda q: render([q]), cells)]
    save(a.convert("RGB"), OUT / "back.png"); save(b, OUT / "scene.png"); c = pad4(c.crop(c.getbbox())); save(c, OUT / "logo.png"); print("logo", c.size)
