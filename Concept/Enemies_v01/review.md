> 2026-12-29: 40 quái thường và elite đã vào game (`ArtSource/toon/enemies`). 7 boss ở đây không dùng, game giữ boss hiện tại.

# Enemies-v01 | review (bản nháp)

47/47 quái theo `Config/enemies.csv`, không thiếu, không lỗi xuất. Vẽ bằng code (SVG), không dùng model tạo ảnh, không gọi API trả phí. Chưa duyệt, chưa đưa vào Unity.

## Xem gì
- `master_contact_sheet.png`: cả 7 campaign.
- `Campaign_0X/contact_sheet.png`: từng campaign, kèm bản 128 px, 64 px và bóng đen.
- `reference_check.png`: đặt lên ảnh battle đã duyệt và cạnh R2.
- `manifest.json`, `manifest.csv`: ID, concept, phần giữ lại, phần khác bản trong game, danh sách layer.

## Tự chấm theo Prompts/Review.txt
Người vẽ tự chấm, chỉ để tham khảo. Style 30 / Camera 25 / Silhouette 20 / Pose 15 / Identity 10, mốc 85.

| Campaign | Điểm | Kết luận | Chỗ yếu nhất |
| --- | ---: | --- | --- |
| 1 Redthorn Glade | 90 (28/22/18/13/9) | PASS | Mắt Elder Shroom nhỏ, gần bị lông mày che |
| 2 Glowmire | 88 (28/21/18/12/9) | PASS | Gnash gần với cá sấu R2; mỏ neo sát người |
| 3 Sunken Sands | 88 (27/21/18/13/9) | PASS | Sun Tyrant có chân, trong game thì lơ lửng |
| 4 Red Rock Hills | 85 (27/21/17/12/8) | PASS sát mốc | Mõm kobold vẫn hơi giống lợn rừng khi thu nhỏ |
| 5 Howling Woods | 88 (27/21/18/13/9) | PASS | Dire Wolf và Werewolf gần màu nhau |
| 6 Bandit Hideout | 86 (28/21/16/12/9) | PASS | Nỏ của Crossbow Fox dễ nhầm với rìu ở 64 px |
| 7 Giant's Fortress | 88 (28/21/18/12/9) | PASS | Rock Thrower và Gate Guard cùng da xanh, khối thân gần nhau |

Lỗi chung: nhiều con hai chân dùng cùng một thế (tay trái nắm thấp, tay phải giơ vũ khí). Bản sau nên đổi thế cho 4 đến 5 con.

Bàn tay vẽ tròn trơn, không nét ngón, theo góp ý của bạn ngày 28/12 cho bộ boss.

Bảy boss ở đây là đề xuất mới. Sáu boss đã duyệt ngày 28/12 (`Boss7-Claude-v01`, đang có trong game) và Sun Tyrant bản cũ vẫn giữ nguyên trong game.

## Đã đo
- SVG qua lint portable, id không trùng. PNG 1024x1024 RGBA, alpha 0 đến 255, lề trong suốt ít nhất 40 px.
- ID, tên và campaign khớp `enemies.csv`. Mọi ID trong `waves.csv` đều có hình; Sprout không nằm trong wave vì sinh ra từ Hollow Stump.

## Chưa kiểm chứng
- Góc camera chỉ so bằng mắt với ảnh battle, không đo được số độ.
- Layer đã tách theo bộ phận và vẽ đủ phần bị che ở phần lớn khớp, nhưng chưa dựng rig thử. Pivot trong manifest là ước lượng.
- Chưa chạy trong game.

## Sửa và xuất lại
Hình nằm ở `_source/c1.py` đến `c7.py`, bộ vẽ ở `_source/kit.py`. Chạy `python _source/fit.py`, rồi `python _source/build.py`, rồi `python _source/ref_check.py`.
