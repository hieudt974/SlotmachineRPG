# Config chỉ số hero và quái

File nằm trong `Assets/Resources/Config/`, sửa bằng Excel hoặc text editor. Lưu lại, quay về Unity rồi bấm Play là có hiệu lực (bản build phải build lại).

| File | Dùng để |
|---|---|
| `campaigns.csv` | Hệ số nhân theo từng campaign, cho toàn bộ quái (`enemy_*`) và hero (`hero_*`). 1 = như hiện tại, 1.2 = +20%, 0.8 = -20% |
| `enemies.csv` | Chỉ số gốc của từng con quái, elite, boss |
| `heroes.csv` | Chỉ số gốc của từng hero |

## Các cột
- `hp`, `atk`, `armor`: chỉ số gốc. Mỗi 10 giáp giảm 1% sát thương, tối đa 50%.
- `atk_speed`: số đòn trong 100 giây (50 = 0.5 đòn/giây).
- `range`, `move_speed`: tính bằng ô, ô/giây.
- `skill_cd`: hồi chiêu của quái, tính bằng giây.
- `start_shield`: khiên lúc xuất hiện, 1 = 50% máu tối đa.
- `knockback`, `dodge`: tỉ lệ từ 0 đến 1. `thorns`: phần sát thương cận chiến phản lại.
- `name`, `type`, `role` và cột `camp` của `enemies.csv` chỉ để dễ đọc, sửa không có tác dụng. Không đổi `id`.

## Lưu ý khi chỉnh cân bằng
- `campaigns.csv`: tăng `hero_*` và `enemy_*` bằng nhau thì độ khó không đổi, chỉ số hiển thị to hơn. Muốn camp khó hơn, chỉ tăng `enemy_hp` và `enemy_atk`.
- Để `enemy_armor` và `hero_armor` ở 1. Nhân cả hai lên thì cả hai phe chạm trần giảm sát thương và đánh mãi không chết.
- Độ khó chung nằm ở class `Balance` trong `BattleSim.cs`, số quái và các đợt spawn ở `Waves8/10/15` trong `Db.cs` (mỗi chữ là 1 con, `|` ngăn các đợt, `X` là elite hoặc boss).
- Kiểm tra sau khi chỉnh: `bash Tools/dev/journey.sh` (tài khoản mới chơi từ camp 1 tới 7), `bash Tools/dev/profiles.sh` (tỉ lệ thắng ở rank khuyến nghị), `bash Tools/dev/rules.sh` (luật chơi và spawn).

## Chỉ số thật trong trận
Số trong `enemies.csv` còn được nhân với độ khó của campaign và của wave, nên khác số thật trong trận. Menu Unity **SlotBattler > Stats > Check config and export real stats** kiểm tra lỗi trong file và xuất hai bảng vào thư mục `StatsPreview/`:
- `real_enemies.csv`: máu và công thật của quái ở wave 1, 5, 10 và wave cuối.
- `real_heroes.csv`: máu và công thật của hero ở level 1, 5, 10, 20, với rank khuyến nghị của campaign, 0 sao.

Ô trống hoặc sai sẽ dùng số mặc định trong `Db.cs` và báo warning ở Console.
