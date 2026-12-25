# Rune Reels • Bản thử triệu hồi

Mở RuneReels.html bằng Chrome hoặc Edge. Bản online riêng của chủ tài khoản nằm tại https://rune-reels-playtest-974.vinousgem128.chatgpt.site . Mỗi trình duyệt và tên miền có bộ nhớ riêng. Phiên bản này dùng khóa rune-summon-v1, không xóa hồ sơ cũ runeReels1.

## Luật thử nghiệm

Đối chiếu [Hồ sơ thiết kế](https://slotbound-design-atlas-7m2.vinousgem128.chatgpt.site/) phiên bản 2, nguồn bc0cb36. Chỉ mở Open Forest Easy. Mở đầu có 450 Gold, 5 mạng và 0/5 quân. Ba lượt đầu giá 100, 150, 200. Mỗi đường trúng gọi quân riêng. Chạm cột để Nudge, kéo quân để di chuyển, chạm để khóa hoặc chọn hiến. Kéo quân hiến lên quân nhận để xem trước giao dịch. Trên 5 quân vẫn chiến đấu được. Mốc Core theo số lượt quay. Thua Judgment ở đợt 5 hoặc Boss ở đợt 10 kết thúc ngay. Mốc thắng trả Originite cuối lượt chơi.

Phím Space hoặc S để quay, A để hấp thụ, Enter để đánh, F tăng tốc, E xem phe, D xem sát thương. Nút bánh răng bật tắt âm thanh và giảm hiệu ứng.

## Dữ liệu và giới hạn

- engine.js dùng sáu trọng số, tám đường, Pity tham khảo, Nudge, lớp hiếm, sổ mốc và công thức tăng trưởng của tài liệu. classes.json và cores.json lấy từ hồ sơ thiết kế. Tra cứu được 62 nhánh, nhưng chỉ mở các bậc có đường mở khóa hoặc thưởng đã mô tả. Chưa mở Blast, shop, Fate Stone, Endless, các chế độ khác hoặc các Core thiếu điều kiện. Không dùng gacha hay đội hình cố định cũ.
- combat.js dùng bảng đội hình và HP/ATK quái đợt 1–10, Grimwolf Orc gọi hai Wolf mỗi 5 giây. Chỉ số đồng minh, tầm đánh, nhịp đánh và một số hệ số kỹ năng còn dùng tạm từ bản thử cũ. Hiệu ứng Imprint và phe mới có một phần. Thua thường trừ tạm một mạng. Không tính thưởng tốc độ hay bảo toàn quân khi chưa có công thức. Draft rút đều, thứ tự cứu trượt và can thiệp là quy ước thử nghiệm. Đây không phải bộ số cân bằng chính thức.
- Art gốc nằm ở chibi/, bản tách WebP ở textures/. Three.js vẽ sân và nhân vật. effects.js dùng pixelfx trong ../Tools/pixelfx. Các giấy phép đi kèm HTML.

## Kiểm thử

Chạy npm ci, npm run build, npm test, npm run campaigns và npm run balance. Bài kiểm tra giao diện cần Chrome. campaigns.js kiểm tra xác suất trên một triệu lượt, luật đường trúng, chi phí, nâng cấp, kết toán và gọi sói. balance.js chạy 80 lượt Open Forest Easy tự động với chiến lược quay tối đa.
