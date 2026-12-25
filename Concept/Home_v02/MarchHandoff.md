# Home V3 — bàn giao Unity

Mục tiêu đã chọn trong Concept/Home_v02/MarchHill.html là chế độ A. Giữ nguyên UI, điểm đặt chân, bóng và vùng bấm. Không thay dữ liệu game, file save hay các thay đổi khác đang dở trong working tree. Không dùng git reset.

## Bộ chuyển động

- Chạy python pixel-art/home-rear/walk.py ở thư mục gốc để tái tạo 40 sheet trong Assets/Resources/Art/Home/Walk. Mỗi sheet 448×48 chứa 8 frame 56×48. Nguồn rig dùng chung là rear.py. Ba form bay lấy từ FLY. Không cần chạy build.py để xuất walk.
- HomeScreen.cs cập nhật uvRect với 9,44 frame/giây, lệch 3 frame giữa các vị trí. Giữ nguyên feet, zoom và offsetY.
- Preview ở Concept/Home_v02/WalkRoster.gif.

## Địa hình

- Chạy python pixel-art/home-rear/march.py để tạo 7 atlas dưới Assets/Resources/Art/Home/March. Phần trên 384×768 lặp theo chiều sâu. Hàng cuối gồm ba ô 96×96 cho cây, bụi, đá. Đường cong biên trong script và HomeMarch.Props phải khớp.
- HomeMarch.cs vẽ một mesh UI. Vật phía sau được vẽ trước mặt đường, rồi mới đến vật phía trước. Crest là độ cao đỉnh dốc tính từ đỉnh canvas demo 540×960. Travel tăng 32,5 texel/giây. Điểm nối vòng ở 768 texel.
- Red Rock Hills dùng vista_redrock.png xuất trực tiếp từ canvas vista trong MarchHill.html. Các màn khác dùng landmark của chính campaign đó với crop phóng lớn ở CampaignPage.Build.
- Thứ tự kiểm tra là meadow, mire, desert, redrock, darkwood, hideout, fortress. Khi muốn chỉnh màu hoặc kiểu cây hãy sửa march.py, giữ nguyên tên theme của Db.

## Kiểm tra

Unity 6000.0.85f2. Dùng bản sao project nếu Editor đang mở. Chạy Unity.exe -batchmode -quit -projectPath <đường_dẫn_bản_sao> -executeMethod SB.EditorTools.MarchReview.Run -logFile <đường_dẫn_log>. Cần thiết bị đồ họa. Ảnh xuất vào Logs/MarchUnity1.png đến MarchUnity7.png. Không chạy test trong editor tương tác vì test tạo profile tạm trong RAM. Kiểm tra thực tế trên máy dọc 9:16 và 9:20, chuyển tab và đổi đội, bấm hero, mở Rewards / Patrol, quan sát ít nhất 24 giây để kiểm tra vòng lặp.

## Trạng thái bàn giao

Cả 7 campaign đã pass MarchReview trên bản sao Unity 6000.0.85f2. Đã kiểm tra ảnh t=0 khác t=1 và trùng ảnh sau một vòng 768/32,5 giây trên mỗi campaign. Ảnh kết quả nằm cạnh file này, mở MarchUnity.html để xem cùng GIF. Chưa kiểm tra Play Mode tương tác hoặc thiết bị thật. Không cần làm lại bộ animation hay tích hợp lại campaign.
