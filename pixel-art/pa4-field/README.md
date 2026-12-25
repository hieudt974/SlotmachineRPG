# PA4 trong trận và ngoài chiến dịch

Đối chiếu [đánh giá ban đầu](../../Concept/PA4_ArtReview/index.html) với ảnh Unity của [giao diện](../../Concept/PA4_Field_Implemented/overview.png), [bảy bản đồ](../../Concept/PA4_Field_Implemented/camps.png) và [chiến đấu](../../Concept/PA4_Field_Implemented/combat.png).

| Khu vực | Điểm cần đồng bộ | Cách xử lý |
| --- | --- | --- |
| Bản đồ và cổng | Chi tiết nền cạnh tranh với viền nhân vật | Giảm tương phản ở đường giao tranh, dồn chi tiết ra mép. Mỗi vùng có cổng và cờ riêng. |
| Máy quay | Khó phân biệt ô trúng, ô đổi và vùng nổ | Dùng viền pixel, dấu góc và bảng màu riêng cho từng trạng thái. |
| Thẻ và kỹ năng | Biểu tượng nhỏ dễ mất nét | Vẽ hai cỡ cho 28 thẻ, dùng đường viền tối cho 60 kỹ năng và phân biệt ba loại hành động. |
| HUD và cửa sổ | Khung, nút và phần thưởng thiếu nhất quán | Lặp lại màu mận, kim loại xanh xám và điểm sáng vàng trên thanh tiến độ, nhiệm vụ và các cửa sổ. |

`FieldSkin.cs` chọn đồ họa trong các thư mục `Assets/Resources/Art/*/Field`. Khi rời Campaign và Quests, khung dùng chung trả lại sprite gốc. Hero Management và Hero Gacha dùng bộ riêng.

## Dựng và kiểm tra

Chạy từ thư mục gốc với Python, Pillow và NumPy.

```powershell
python pixel-art/pa4-field/build.py
python pixel-art/pa4-field/verify.py
python ArtSource/verify_assets.py
```

Lệnh đầu dựng bản đối chiếu trong `out` và cập nhật các bảng xem trước. Khi muốn cài bản mới, chạy thêm `python pixel-art/pa4-field/build.py --install` trước khi kiểm tra và để Unity nhập các PNG mới. Giữ nguyên tệp .meta của sprite hiện có.

`guide.py` vẽ joker dẫn tutorial (bình thường, chớp mắt, nói), bong bóng thoại và đuôi thoại từ `slot_joker.png`. Chạy với `--install` để cài vào game.

`offers()` trong `build.py` vẽ thẻ roguelike (`offer_*`): giấy da, cột màu độ hiếm sau icon và giá, nhãn, ngọc 1–4 và ô nhỏ hai bên sân. `card_*` chỉ còn dùng cho hero và soul. Cột rộng hơn vùng màu 9 đơn vị (bóng và viền phải), nên icon và giá căn giữa theo vùng màu, xem `RarityColumn` trong `RunFlow.cs`.
