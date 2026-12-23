# Battle, 3 style pixel art, v02

Giữ nguyên map Camp 6, tường, HUD và dàn nhân vật của game. Chỉ đổi cách vẽ pixel của hero và quái.

- `battle_pixel_demo.html`: bản chạy được, mở bằng trình duyệt.
- `screens/`: ảnh 1080 x 1920, `00_so_sanh.png` là ảnh ghép với bản hiện tại.
- `video/`: 30 giây mỗi style, 720 x 1280, 30 fps, không tiếng.
- `src/s1_8bit.js`, `s2_chibi.js`, `s3_slim.js`: hình của 6 hero, 1 trụ súng, 6 quái. `core.js`: trận mẫu và luật xếp chỗ.

Trận mẫu là mô phỏng riêng, không chạy BattleSim của game. HP tường, vàng và chỉ số là mẫu.

Dựng lại trong `src/`: `python build.py`, kiểm tra mọi tư thế bằng `node check.js`, ảnh bằng `bash shot.sh <thư mục> 1:31.5 2:31.5 3:31.5`, video bằng `node record.mjs` (cần Edge và FFmpeg).

## Thử tiến hóa 8-bit trên Rowan

- `rowan_evolution_demo.html`: battle với Rowan đổi dạng, bên cạnh là bảng 4 dạng so với hình đang có trong game.
- `screens/rowan_4_dang.png`, `screens/rowan_4_dang_trong_battle.png`.
- `src/rowan_forms.js`: bản đồ ký tự của 4 dạng. Dựng lại bằng `python build_evo.py`, ảnh bằng `bash shot_evo.sh <thư mục> 1:9.2 2:9.2 3:9.2 4:9.2`.
