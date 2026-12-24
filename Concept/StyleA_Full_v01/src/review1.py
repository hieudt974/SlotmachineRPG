"""Before and after of the 15 monsters sent back in review 1."""
import sys
from present import *
from mon_v2 import V2
NOTE = {'thorn_shroom': 'Mũ nhọn kiểu phù thủy, áo choàng lá, chân rễ cây, tay cành cầm gậy', 'sand_golem': 'Vai, tay và nắm đấm tách khối rõ, hai bên cân nhau',
 'sand_scorpion': 'Đuôi liền khối với thân, thân dài hơn, chia đốt, càng lớn hơn', 'rock_blaster': 'Giơ cao bó thuốc nổ đang cháy ngòi, sẵn sàng ném',
 'rock_cinderjaw': 'Đuôi lửa mọc liền từ thân, thêm vết nứt dung nham', 'howl_banshee': 'Hồn ma váy tím tả tơi, tóc bạc dài bay về sau',
 'howl_werewolf': 'Đầu sói nhìn nghiêng có mõm, bờm lông, đuôi liền thân', 'howl_moonfang': 'Bờm tím bạc, vương miện trăng khuyết, đuôi lớn liền thân',
 'band_looter': 'Đuôi gắn vào mông chuột, bao vàng nằm trên lưng', 'band_powder': 'Mặt lợn lòi có mũi và nanh, mỗi tay một quả bom',
 'band_duelist': 'Đuôi cáo cong lên, chóp trắng, mọc từ hông', 'band_raven': 'Đầu quạ nghiêng, mỏ lớn, hai cánh liền thân, có chân',
 'fort_thrower': 'Một tay giơ tảng đá lên cao để ném', 'fort_sapper': 'Thùng TNT đeo trên lưng, có quai và ngòi cháy', 'fort_king': 'Thân to, vai lông trắng, áo choàng, tay nắm cán búa lớn'}
NAME = {k: (n, nm) for n, _, _, ms in CAMPS for k, nm, _, _ in ms}
def sheet(keys, title):
    w, h, z = 1040, 480, 8; W = Image.new('RGB', (2 * w + 30, 80 + (len(keys) + 1) // 2 * h), BG); d = ImageDraw.Draw(W); d.text((26, 14), title, font=F(38, True), fill=INK)
    for n, k in enumerate(keys):
        x, y = 20 + n % 2 * w, 76 + n // 2 * h; c, nm = NAME[k]
        d.text((x + 4, y), nm, font=F(28, True), fill=INK); t = d.textlength(nm, font=F(28, True)); d.text((x + 16 + t, y + 8), f'camp {c}', font=F(19), fill=DIM); d.text((x + 4, y + h - 46), NOTE[k], font=F(21), fill='#ffe2a0')
        for i, (lab, im) in enumerate((('Trước', op(f'{OUT}/truoc_sua_1/mon_{k}.png')), ('Sau', unit('mon_' + k)))):
            X = x + i * 508; d.rectangle((X, y + 42, X + 500, y + h - 52), fill=CELL if i else '#5f6a52'); d.text((X + 12, y + 48), lab, font=F(21, True), fill='#ffd27a' if i else DIM)
            fl = FLY.get(k, 0); fy = y + h - 74; d.ellipse((X + 250 - im.width * 3, fy - 10, X + 250 + im.width * 3, fy + 10), fill='#5b684c' if i else '#4f5945'); b = up(im, z); W.paste(b, (X + 250 - b.width // 2, fy + 2 - b.height - (fl * z if b.height + fl * z < 330 else 8)), b)
    return W
if __name__ == '__main__':
    K = list(V2); sheet(K[:8], 'Sửa đợt 1: camp 1, 3, 4, 5').save(OUT + '/08_sua_1_truoc_sau_a.png'); sheet(K[8:], 'Sửa đợt 1: camp 6, 7').save(OUT + '/09_sua_1_truoc_sau_b.png')
