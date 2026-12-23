"""Contact sheets and reel mocks for the four options."""
import os
from PIL import Image, ImageDraw, ImageFont
from build import ART, HERE, HEROES
F = ART + "UI/Field/"
NAMES = dict(A="heads", B="objects", C="shadows", D="badges")
BOARD = "knight mage axe heal knight blade axe bow knight".split()
def img(p): return Image.open(p).convert("RGBA")
def current(): return {h: img(f"{ART}Units/hero_{h}_f1_face.png") for h in HEROES}
def reel(sym, board=BOARD, hit=()):
    b = img(ART + "Bg/Field/bg_slot.png")
    for i, h in enumerate(board):
        x, y = 105 + 50 * (i % 3) + 1, 35 + 50 * (i // 3)
        b.alpha_composite(img(F + ("slot_cell_hit.png" if i in hit else "slot_cell.png")), (x, y)); b.alpha_composite(sym[h], (x, y))
    b.alpha_composite(img(F + "slot_frame.png"), (85, 14)); return b.crop((80, 8, 280, 208))
def row(sym):
    w = Image.new("RGBA", (50 * len(HEROES), 50), "#2a1f3d")
    for i, h in enumerate(HEROES): w.alpha_composite(img(F + "slot_cell.png"), (i * 50 + 1, 1)); w.alpha_composite(sym[h], (i * 50 + 1, 1))
    return w
def big(im, s): return im.resize((im.width * s, im.height * s), Image.NEAREST)
def main(out):
    os.makedirs(HERE + "/out", exist_ok=True)
    for k, d in out.items():
        os.makedirs(f"{HERE}/out/{k}_{NAMES[k]}", exist_ok=True)
        for h, im in d.items(): im.save(f"{HERE}/out/{k}_{NAMES[k]}/slot_{h}.png")
        big(row(d), 4).save(f"{HERE}/out/{k}_row.png")
    allrows = [current()] + [out[k] for k in "ABCD"]
    s = Image.new("RGBA", (500 * 3, 52 * 3 * 5), "#2a1f3d")
    for i, d in enumerate(allrows): s.alpha_composite(big(row(d), 3), (0, i * 156))
    s.save(HERE + "/all_symbols.png")
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
    lab = ["Hiện tại", "A · Đầu chibi phẳng", "B · Vũ khí / vật biểu trưng", "C · Mũ + mắt sáng", "D · Huy hiệu màu"]
    m = Image.new("RGBA", (3 * 620 + 20, 2 * 680 + 20), "#1b1428"); d = ImageDraw.Draw(m)
    for i, sy in enumerate(allrows):
        x, y = 20 + (i % 3) * 620, 20 + (i // 3) * 680
        d.text((x + 4, y + 2), lab[i], font=f, fill="#ffe680"); m.alpha_composite(big(reel(sy, hit=(0, 4, 8)), 3), (x, y + 50))
    # last panel: actual share of the screen, one source pixel per pixel, to judge at a glance
    x, y = 20 + 2 * 620, 20 + 680; d.text((x + 4, y + 2), "Nhìn lướt (thu nhỏ)", font=f, fill="#ffe680")
    for i, sy in enumerate(allrows):
        q = reel(sy).crop((22, 24, 178, 180)); m.alpha_composite(q, (x + (i % 3) * 190, y + 90 + (i // 3) * 240)); d.text((x + (i % 3) * 190, y + 50 + (i // 3) * 240), ["Cũ", "A", "B", "C", "D"][i], font=f, fill="#cbb8e8")
    m.convert("RGB").save(HERE + "/compare.png")
