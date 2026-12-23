# Battle, 3 style unit, v01

- `battle_styles_demo.html`: bản chạy được, mở bằng trình duyệt. Tab "So sánh" đặt ba style cạnh bản hiện tại, cùng một trận.
- `screens/`: ảnh 1080 x 1920. `00_so_sanh.png` là ảnh ghép.
- `video/`: 36 giây mỗi style, 720 x 1280, 30 fps, không tiếng.
- `src/core.js`: trận mẫu và luật xếp chỗ. `style_a.js`, `style_b.js`, `style_c.js`: hero, quái, sân của từng style. `main.js`: HUD.

Trận mẫu là mô phỏng riêng, không chạy BattleSim của game. Chỉ số, số wave và icon túi đồ là mẫu.

Dựng lại: `python src/build.py`, ảnh bằng `bash src/shot.sh <thư mục> a:30.5 b:30.5 c:30.5`, video bằng `node src/record.mjs` (cần Edge và FFmpeg).
