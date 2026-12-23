"""python sheet.py: 1x sprites, then old pose / new pose / silhouette side by side for every tier."""
from rigpose import *
import rowan, h_a
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")      # not HERE: body.py exports its own (v01)
FT = lambda s, b=True: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)
BG, PANEL, TXT, DIM = (20, 18, 26), (33, 31, 43), (245, 240, 230), (165, 160, 178); NAMES = ["Squire", "Iron Knight", "Royal Guardian", "Dawn Paladin"]


def draw(fn, sh=True):
    c = new(260, 200, 118, 180); fn(c); c.finish()
    if getattr(fn, "halo", None): c.halo(fn.halo)
    if sh: shadow(c, getattr(fn, "sh", 19), 2)
    im = c.image(); b = im.getbbox(); assert b[0] > 0 and b[1] > 0 and b[2] < 260 and b[3] < 200, "clipped"
    return im


os.makedirs(os.path.join(OUT, "sprites"), exist_ok=True)
CW, S, L = 500, 4, 150; H = [330, 440, 270]; W = L + CW * 4 + 20
im = Image.new("RGB", (W, 84 + sum(H) + 36), BG); d = ImageDraw.Draw(im); d.text((26, 18), "Rowan the Shield  ·  battle idle: tư thế cũ → mới", font=FT(36), fill=TXT); y = 80
for r, (lab, h) in enumerate(zip(("Cũ (v01)", "Mới (v02)", "Silhouette\ncũ | mới"), H)):
    d.rounded_rectangle([12, y, W - 12, y + h - 10], 14, fill=PANEL); d.multiline_text((28, y + h // 2 - 22), lab, font=FT(22), fill=TXT if r == 1 else DIM)
    for i, uid in enumerate(rowan.F):
        cx = L + CW * i + CW // 2; o, n = draw(h_a.F[uid]), draw(rowan.F[uid])
        def paste(q, k, x, base):
            q = q.resize((q.width * k, q.height * k), 0); im.paste(q, (int(x - 118 * k), int(base - 180 * k)), q)
        if r == 0: paste(o, 3, cx, y + h - 40)
        elif r == 1: paste(n, S, cx + 14, y + h - 40); draw(rowan.F[uid], False).crop(draw(rowan.F[uid], False).getbbox()).save(os.path.join(OUT, "sprites", uid + ".png"))
        else:
            for q, x in ((draw(h_a.F[uid], False), cx - 118), (draw(rowan.F[uid], False), cx + 118)):
                a = q.getchannel("A").point(lambda v: 255 if v > 200 else 0); k = Image.new("RGBA", q.size, (214, 208, 226, 255)); k.putalpha(a); paste(k, 2, x, y + h - 36)
    y += h
for i, n in enumerate(NAMES): d.text((L + CW * i + CW // 2, y + 12), "%d. %s" % (i + 1, n), font=FT(22), fill=DIM, anchor="mm")
im.save(os.path.join(OUT, "rowan_pose_compare.png")); print(im.size)
