"""python review_sheet.py KING.png OUT.png   (run from the project root) next to R1 and R2, in the approved battle picture, thumbnails, black shape"""
import sys
from PIL import Image, ImageDraw
R = "ArtDirection/References/"; k = Image.open(sys.argv[1]).convert("RGBA"); k = k.crop(k.getbbox())
def fit(im, h): return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def put(W, im, x, y): W.alpha_composite(im, (round(x), round(y)))
W = Image.new("RGBA", (2150, 1500), "#4a72b0"); d = ImageDraw.Draw(W)
r1 = Image.open(R + "R1_Style_Battle.webp").convert("RGBA").crop((215, 245, 425, 500)); put(W, fit(r1, 560), 10, 30)
r2 = Image.open(R + "R2_Boss_Croc_Latest.png").convert("RGBA"); r2 = r2.crop(r2.getbbox()); put(W, fit(r2, 520), 500, 50); put(W, fit(k, 520), 1080, 50)
b = Image.open(R + "Camera_Battle_Approved.png").convert("RGBA"); s = fit(k, 270)
sh = Image.new("RGBA", b.size); ImageDraw.Draw(sh).ellipse((440, 410, 650, 488), fill="#00000038"); b.alpha_composite(sh); c = b.copy(); put(c, s, 545 - s.width * .43, 462 - s.height); put(W, c.crop((0, 150, 1080, 1010)), 0, 620)
r = Image.open(R + "R1_Style_Battle.webp").convert("RGBA"); s = fit(k, 200); put(r, s, 500 - s.width * .43, 205); put(W, r.crop((0, 200, 658, 720)), 1100, 620)
blk = Image.new("RGBA", k.size, "#101018"); blk.putalpha(k.getchannel("A")); x = 1100
d.rectangle((1100, 1160, 2150, 1500), fill="#93c65f")
for im, h in ((k, 128), (k, 64), (blk, 128), (blk, 64), (fit(k, 270), 270)):
    t = fit(im, h); put(W, t, x, 1480 - h); x += t.width + 18
ic = Image.open("SlotBattlerUnity/SlotBattler/Assets/Resources/Art/Units/sum_colossus_icon.png").convert("RGBA"); ic = ic.crop((0, 0, ic.width // 2, ic.height)); put(W, fit(ic, 260), 1810, 640)   # Morrow's Bone Colossus: must not look alike
W.convert("RGB").save(sys.argv[2])
