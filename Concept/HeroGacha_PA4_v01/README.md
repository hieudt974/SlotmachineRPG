# Hero management và Gacha hero, concept PA4 v01

- `hero_gacha_demo.html`: bản chơi thử, mở bằng trình duyệt, không cần cài gì.
- `video/`: `hero_management`, `1_soul`, `2_souls`, `jackpot`, `summon_x10` (720 x 1280, 30 fps, không có tiếng).
- `screens/`: 11 màn 1080 x 1920.
- Danh sách hero đã chốt: khung tranh + thẻ vuông, hero đứng idle (`screens/01_roster.png`). Đổi đội hình dùng cùng loại thẻ (`screens/05_team_swap.png`).
- Các phương án đã thử: `screens/phuong_an/`, `video/phuong_an/`, và mục cuối cột nút trong demo.
- `src/roster_art/`: idle cỡ lớn (cao 128 px, dùng trong khung tranh), pose chiến đấu (128 và 92 px), dáng chạy và chân dung rộng của 10 hero, dạng 1. Dựng từ rig PA4 bằng `node src/poses.mjs`.
- `src/fx/`: sheet VFX mới (vòng triệu hồi 3 màu, cột sáng và pháo hoa Jackpot) kèm JSON frame, pivot, fps. Render từ `Tools/pixelfx`.
- `src/concept.js`: toàn bộ layout và timing. Tọa độ theo lưới 360 x 640, 1 đơn vị = 3 px ở 1080 x 1920.
- `../../pixel-art/gacha-machine/`: máy slot Jester 236 x 322 và script vẽ.

Dựng lại: `node src/poses.mjs`, `python src/build_atlas.py`, rồi `python src/build_demo.py`.
Chỉ số, skill, giá nâng cấp lấy từ `Db.cs`. Rank, sao và số tài nguyên trong demo là số mẫu.

## Trong Unity

Đã dựng trong `SlotBattlerUnity/SlotBattler`. Ảnh chụp từ Unity: `unity/`.

- `Scripts/Core/PxCanvas.cs`: vẽ các cảnh chuyển động theo lưới 360 (1 đơn vị = 3 px), 30 lần mỗi giây. Shader ở `Resources/Shaders/SBPixel*.shader`.
- `Scripts/Meta/HeroesScreen.cs`: khung tranh, tab lọc, thẻ vuông. `TeamPage.cs`: Change Team. `HeroDetailPopup.cs`: chi tiết hero, Rank Up, Star Up.
- `Scripts/Meta/SummonPage.cs`: trang Summon, màn quay x1 và x10. `MetaScene.cs`: máy slot, rạp, bệ, cảnh hiện hero.
- Art: `Resources/Art/Meta/` và `meta_art.json`, xuất lại bằng `python src/export_unity.py`.

Chạy kiểm tra tự động (bấm các nút thật, chụp 65 ảnh, khoảng 2 phút; phải đóng editor đang mở project hoặc chạy trên bản sao): đặt `SB_AUTOPLAY` = thư mục ảnh, `SB_AUTOPLAY_META=1`, tùy chọn `SB_AUTOPLAY_TALL=2340`, rồi chạy `Unity.exe -batchmode -projectPath <project> -executeMethod SB.EditorTools.AutoTest.Run`. Save thật không bị đụng tới.
