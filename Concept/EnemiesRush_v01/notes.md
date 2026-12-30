# Quái chapter 1 theo cách làm của Garden Rushers (bản nháp, 2026-12-30)

Vẽ bằng code (`ArtSource/toon/rush_art.py`, dựng ảnh: `rush_lab.py`), không dùng model tạo ảnh. Chưa có gì trong game thay đổi. Chỉ lấy phương pháp, không lấy nhân vật hay file của họ.

## Đo được từ file của Garden Rushers

**Cách vẽ**
- Đầu, thân và chân là một sprite. Chân chỉ là hai mẩu cùng màu viền. Không có cánh tay và bàn chân.
- Tay là quả bóng tròn, đường kính khoảng 1/3 bề ngang thân, đè lên mép thân.
- Viền rất dày, khoảng 7-8% bề ngang con quái, là tông đậm của chính màu đó. Nét trong mặt dùng tông da đậm, không dùng màu viền.
- Mặt lệch: hai mắt khác cỡ, con ngươi nhỏ, vài cái răng mọc lung tung.
- Màu phẳng, một mảng bóng ở dưới, một đốm sáng ở trên.
- Boss cao gấp khoảng 2 lần quái thường và được vẽ nhiều chi tiết hơn.

**Tách layer**
- Cây xương chung: `root > hip > body > (slot, hand_l, hand_r, accessories)`, bóng để riêng. Vũ khí nằm trong tay.
- Quái thường có 3-4 sprite. Vài boss tách thêm đầu.
- Chết thì đổi sang sprite mặt mắt chữ X. Robot có thêm bộ sprite hỏng.

**Animation** (Animator của Unity, chỉ dời, xoay, co giãn; không có khung hình vẽ tay ở các clip đã đọc)

| Clip | Số đo |
|---|---|
| Đi (clip chung) | 0,6 s; thân lắc ±10 độ; nhún 0,2 đơn vị; co giãn 0,95-1,05 |
| Đánh (quái cầm vũ khí) | 0,83-0,88 s; ngả sau 9 độ, bổ tới 14-21 độ trong khoảng 0,1-0,15 s; tay và vũ khí phóng to 1,3 lần lúc trúng |
| Chết | 0,5 s; đổ ngang 86 độ. Boss rung 1,5 s |
| Dùng lại | một Animator gốc, mỗi quái chỉ thay clip; quái cùng nhóm dùng chung clip đi và đứng |

## Khác bản đang có trong game
- Bỏ cánh tay và bàn chân, viền theo màu từng mảng.
- Mắt KHÔNG có con ngươi (góp ý 2026-12-30: có chấm trông ngu). Ba kiểu trong `eyes.png`: A trắng, B vàng (đang dùng), C khe đen.
- Mỗi con 3-9 sprite (tính cả mặt khi chết) thay cho sheet 20 khung hình.
