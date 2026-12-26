"""Puts the takes of brand_lab.py side by side with their names: python brand_board.py DIR"""
import sys
from PIL import Image, ImageDraw, ImageFont
from kit import pathlib
D = pathlib.Path(sys.argv[1]); ft = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)      # the game font holds no Vietnamese letters
BG, FG, SUB = (35, 37, 74), (255, 225, 115), (200, 205, 235)
def rnd(im, w, h=None, q=.22):
    h = h or w; im = im.convert("RGBA").resize((w, h), Image.LANCZOS); m = Image.new("L", (w * 4, h * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), int(w * 4 * q), fill=255); im.putalpha(m.resize((w, h), Image.LANCZOS)); return im
def text(d, x, y, a, b): d.text((x, y), a, FG, ft(34)); d.text((x, y + 46), b, SUB, ft(22))
I = [("1 · Hiệp sĩ cận mặt", "mặt to, đang hét"), ("2 · Hiệp sĩ máy slot", "mắt là reel, mũi là số 7"), ("3 · Đối đầu", "nửa tướng, nửa boss"), ("4 · Nhảy khỏi reel", "khung đèn máy slot"), ("5 · Jester jackpot", "mắt nổ 7 - 7")]
fs = [Image.open(f) for f in sorted(D.glob("icon_*_*.png"))]; W = 60 + 5 * 440; o = Image.new("RGB", (W, 780), BG); d = ImageDraw.Draw(o)
for i, (im, (a, b)) in enumerate(zip(fs, I)):
    x = 60 + i * 440; text(d, x, 36, a, b); q = rnd(im, 380); o.paste(q, (x, 130), q); y = 560
    for n, dx in ((144, 0), (96, 168), (48, 288)): q = rnd(im, n); o.paste(q, (x + dx, y), q); d.text((x + dx, y + n + 8), f"{n}px", SUB, ft(18))
o.save(D / "board_icons.png")
N = [("1 · Xung trận", "cả đội lao xuống đồi đánh boss"), ("2 · Chạy đi!", "rồng tỉnh giấc, cả đội bỏ chạy"), ("3 · Jackpot", "máy slot nổ hũ, bắn ra tướng"), ("4 · Đại chiến", "5 boss trên, 5 tướng dưới")]
fs = [Image.open(f) for f in sorted(D.glob("splash_*.png"))]; o = Image.new("RGB", (50 + 4 * 590, 150 + 1200 + 50), BG); d = ImageDraw.Draw(o)
for i, (im, (a, b)) in enumerate(zip(fs, N)): x = 50 + i * 590; text(d, x, 34, a, b); q = rnd(im, 540, 1200, .07); o.paste(q, (x, 140), q)
o.save(D / "board_splash.png")
