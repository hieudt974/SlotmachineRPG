# Skeleton King v01 — DRAFT

Vẽ bằng code (SVG), không dùng model hay API tạo ảnh. Chưa duyệt, chưa đưa vào game.

- Ref: Image A = R1, mốc độ đơn giản = R2, camera = Camera_Battle_Approved.png
- File: `skeleton_king_v01.svg` (nguồn sinh ra từ `src/draw_skeleton_king.py`), `skeleton_king_v01.png` (1240 x 1000, nền alpha)
- Group, từ sau ra trước: mantle_back, pelvis, leg_left, leg_right, torso, arm_left (forearm_left > hand_left, upper_left), arm_right (upper_right, forearm_right), weapon (handle, hammer_head), hand_right, mantle_front, head (jaw, skull, eyes, crown)
- left/right là phía của ẢNH. Group ngoài cùng có `data-pivot` tính theo pixel canvas, gốc trên trái. Group con trong `head` và `weapon` dùng tọa độ trước khi group cha xoay/scale.

## Tự review (nội bộ, không khách quan)
Đã sửa qua 5 lượt: thân và tay to hơn, búa to hơn, mắt bị chân mày cắt cho dữ hơn, mũi vương miện bớt giống sừng, xương sườn dễ đọc hơn, chân nằm trước xương chậu.

Còn lại:
- Ở cỡ nhỏ, đầu búa đọc ra "búa đá", chưa chắc đọc ra bia mộ.
- Kích thước boss trong ảnh thử (cao 270 px trên màn 1080) là ước lượng, scale boss chưa chốt.
- Chưa thử rig. hand_right và weapon phải đi theo forearm_right khi dựng rig.
