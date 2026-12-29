# Config quái, wave, Sudden Death, level hero và chỉ số hero

## Ba lớp dữ liệu của quái
| Lớp | File | Nội dung |
|---|---|---|
| A. Chỉ số gốc | `enemies.csv` | Mỗi `id` một dòng: phe, loại và bộ chỉ số gốc. Quái không có level |
| B. Scale theo wave | `wave_scale.csv` | Mỗi wave của mỗi camp một dòng, 4 hệ số nhân |
| C. Luật trận | `battle_rules.csv` | Số heart, Sudden Death, dùng chung cho mọi camp và mọi wave |

HP trong trận = `hp` × `enemy_hp` của camp × `hpScale` của wave. ATK tương tự với `atk`, `enemy_atk` và `atkScale`. Giáp chỉ nhân `enemy_armor` của camp. Code không có hệ số nào khác. Cùng một con quái đứng ở wave nào thì tự nhận scale của wave đó, kể cả quái được gọi thêm giữa trận.

## Balance dashboard (cách sửa nhanh nhất)
Bấm đúp `Tools/balance/start.cmd`, hoặc menu Unity **SlotBattler > Balance dashboard**. Trang mở ở http://localhost:8790, hiện màn game với quái của từng wave, từng lượt spawn, kèm HP và ATK thật trong trận.
- Bấm quái ở khung phải hoặc kéo thả lên map để thêm vào lượt đang chọn. Kéo quái trên map sang lượt khác để chuyển 1 con (giữ Shift để chuyển hết loại đó).
- HP và ATK (số trong trận) gõ thẳng được ở từng dòng quái trong tab Đội hình. Bấm vào quái trên map để sửa đủ các chỉ số. Cả hai chỗ đều sửa chỉ số gốc, nên đổi ở mọi wave.
- Tab **Hệ số** của trang Wave: bảng scale của mọi wave trong camp. Hàng `+% / wave` điền cả cột tăng dần từ wave 1. Đổi chỗ, nhân đôi hoặc xóa wave thì scale đi theo wave đó. Phía trên bảng là biểu đồ HP và ATK từ wave 1 tới wave cuối, tính bằng số lần so với wave 1: một đường cho quái thường, một đường cho elite và boss.
- Trang **Quái**: bảng chỉ số gốc của toàn bộ quái, xếp theo phe, sửa được cả loại và phe.
- Trang **Luật trận**: số heart mỗi trận và Sudden Death, luật chống câu giờ.
- Trang **Level hero** (nút trên thanh đầu trang) chỉnh tốc độ lên level khi absorb: XP từng level, nhân cả bảng, XP thưởng khi trùng loại, chỉ số mỗi level và các mốc tiến hóa. Bảng cho biết cần bao nhiêu hero trùng hoặc hero khác để tới từng level.
- Mỗi lần sửa được ghi ngay vào các file CSV bên dưới. Unity đang mở sẽ tự nạp (`Assets/Editor/ConfigWatch.cs`); nếu đang Play thì số mới tính từ wave sau. Ctrl+Z để hoàn tác.
- File đang mở trong LibreOffice hoặc Excel thì dashboard chưa ghi được, đóng file là sửa được ngay.
- Vị trí và chỉ số do chính `BattleSim` của game tính. Sửa code game xong, dashboard sẽ báo và có nút nạp lại code.

## Các file
File nằm trong `Assets/Resources/Config/`, cũng sửa được bằng Excel hoặc text editor. Bản build phải build lại mới có số mới.

| File | Dùng để |
|---|---|
| `campaigns.csv` | Hệ số nhân theo từng campaign, cho toàn bộ quái (`enemy_*`) và hero (`hero_*`). 1 = đúng số trong sheet, 1.2 = +20%, 0.8 = -20% |
| `enemies.csv` | Phe, loại và chỉ số gốc của từng con quái, elite, boss |
| `heroes.csv` | Chỉ số gốc của từng hero |
| `summons.csv` | Lính và máy do hero gọi ra. `hp`, `atk`, `armor` là hệ số nhân với chỉ số của hero chủ (0.2 = 20%). `cooldown`, `per_cast`, `max` chỉ dùng cho lính xương của Morrow: giây hồi chiêu, số lính mỗi lần gọi, số lính tối đa |
| `hitboxes.csv` | Vòng tròn va chạm của từng unit, tính bằng ô: `center_y` là độ cao của tâm so với chân, `radius` là bán kính. `staff_x`, `staff_y` (chỉ Pip) là đầu gậy khi đang giữ phép, nơi tia sét và beam bắn ra. `ArtSource/toon/build_units.py` đo từ hình vẽ và ghi đè mỗi khi vẽ lại unit đó |
| `waves.csv` | Quái của từng wave, mỗi dòng là một lượt spawn |
| `wave_scale.csv` | 4 hệ số nhân HP và ATK của từng wave |
| `battle_rules.csv` | Số heart, Sudden Death |
| `slot_rules.csv` | Tỷ lệ mặt nạ Joker trên vòng quay, thanh Joker, các thẻ liên quan |
| `spin_rules.csv` | Đảm bảo trúng cho các lượt quay đầu của một wave |
| `levels.csv` | Tổng XP để đạt từng level trong trận. Có bao nhiêu dòng thì hero lên được bấy nhiêu level |
| `stars.csv` | Chỉ số tăng và số Shard cần của từng sao |
| `shop.csv` | Các gói của màn Shop: loại (`diamond`, `gold`), số lượng, giá, % thưởng ghi trên nhãn. Tối đa 6 gói mỗi loại. Giá chỉ là chữ trên nút, không trừ tiền; % thưởng đã nằm trong số lượng |
| `level_rules.csv` | XP thưởng khi absorb hero trùng, chỉ số mỗi level, level và hệ số chỉ số của các lần tiến hóa |

## Các cột
- `hp`, `atk`, `armor`: chỉ số gốc. Mỗi 10 giáp giảm 1% sát thương, tối đa 50%.
- `atk_speed`: số đòn trong 100 giây (50 = 0.5 đòn/giây).
- `range`, `move_speed`: tính bằng ô, ô/giây.
- `skill_cd`: hồi chiêu của quái, tính bằng giây.
- `start_shield`: khiên lúc xuất hiện, 1 = 50% máu tối đa.
- `knockback`, `dodge`: tỉ lệ từ 0 đến 1. `thorns`: phần sát thương cận chiến phản lại.
- `cc_taken`: phần khống chế (choáng, chậm, đẩy lùi) quái phải chịu. 1 = đủ, 0.66 = bớt 34%.
- `splash`: bán kính nổ của đạn, tính bằng ô. 0 = chỉ trúng 1 mục tiêu.
- `group`: phe hoặc biome, đặt tên tùy ý.
- `type`: `NORMAL`, `ELITE`, `BOSS`, `RAID_BOSS` hoặc `OBJECT`. Loại quyết định kích thước, chỗ đứng, loại wave và cột scale được dùng. `OBJECT` đứng yên giữa sân, không đánh, hero chỉ đánh khi hết quái và không cần phá để thắng.
- `name` và `role` chỉ để dễ đọc, sửa không có tác dụng. Không đổi `id`.

## waves.csv
- `camp`, `wave`, `turn`: đánh số từ 1. `units`: `mon_thorn_goblin*2 + mon_thorn_archer` là 2 goblin và 1 archer.
- Số wave của camp là số wave có trong file. Wave có boss là wave boss, có elite là wave elite (đổi phần thưởng, thẻ và banner theo).
- Vàng meta của camp tính theo số wave, thêm bớt wave thì vàng đổi theo.
- Camp không có dòng nào thì dùng mẫu `Waves8/10/15` trong `Db.cs`.

## wave_scale.csv
- `camp`, `wave`: khớp với `waves.csv`, mỗi wave đúng một dòng.
- `hpScaleMon`, `atkScaleMon`: cho `NORMAL` và `OBJECT`.
- `hpScaleBoss`, `atkScaleBoss`: cho `ELITE`, `BOSS` và `RAID_BOSS`.
- 1 = giữ nguyên, 1.2 = +20%. HP nhỏ nhất là 0.01.

## slot_rules.csv
Chưa sửa được trên dashboard, mở thẳng file. Mặt nạ Joker không tạo đường trúng nhưng bay vào thanh Joker. Thanh đầy thì Joker nhảy vào ô giữa, đường nào có Joker trúng thì trả lính ngay, rồi Joker giữ ô đó thêm `jokerSpins` lượt quay. Vòng quay không bao giờ tự ra Joker, và không ra mặt nạ khi Joker đang ở ô giữa. Mặt nạ trong thanh giữ nguyên qua các wave.
- `maskChance`: tỷ lệ mỗi ô ra mặt nạ, 0.08 = 8%. Càng nhiều mặt nạ thì lượt quay thường càng khó trúng.
- `maskNeed`: số mặt nạ để đầy thanh, từ 1 đến 20.
- `jokerSpins`: số lượt quay Joker giữ ô giữa, từ 1 đến 20.
- `jokerSeedLess`: thẻ Joker Seed, bớt số mặt nạ cần.
- `tornNoteMasks`: thẻ Torn Note, số mặt nạ cộng khi trượt lần đầu trong wave.
- `blackNoteSpins`: thẻ Black Note, số lượt Joker giữ ô giữa thêm.
- `wildcardMasks`: thẻ Wildcard, số mặt nạ cộng ở lượt quay đầu wave.

## spin_rules.csv
Chưa sửa được trên dashboard, mở thẳng file. Mỗi dòng là một wave được can thiệp kết quả quay, wave không có dòng thì quay ngẫu nhiên như thường.
- `camp`, `wave`: đánh số từ 1.
- `spins`: áp dụng cho bao nhiêu lượt quay đầu của wave, từ 1 đến 20.
- `min_hits`: ít nhất bao nhiêu lượt trong số đó phải trúng. Lượt nào còn trượt được thì vẫn quay ngẫu nhiên, chỉ ép trúng khi không ép thì không đủ.
- `max_units`: mỗi lượt trúng ra tối đa bao nhiêu hero, 0 = không giới hạn. Chưa tính hero mà thẻ cộng thêm.
- Nudge và Bomb không tính là lượt quay, người chơi vẫn có thể dùng để kiếm thêm hero.

## battle_rules.csv
- `hearts`: số heart mỗi trận, từ 1 đến 5. Thua một wave (hero chết hết hoặc hết giờ, quái lao vào tường) thì mất 1 heart, bao nhiêu con cũng vậy, kể cả boss. Looter chạy lọt khi hero vẫn đang đánh thì không mất heart. Còn heart thì đi tiếp wave sau. Riêng wave cuối phải thắng: thua wave này là thua luôn trận, dù còn heart. Hết heart là thua trận.

Khi trận dài hơn `suddenDeathTime` giây, luật này áp dụng cho cả hai phe:
- `suddenDeathDmgMult`: nhân mọi sát thương.
- `suddenDeathShieldCut`, `suddenDeathHealCut`: phần khiên và hồi máu bị mất, 0.95 = -95%. Khiên đang có trên sân cũng giảm.
- `suddenDeathIgnoreCC`: 1 = choáng, đóng băng và làm chậm đang có bị gỡ, khống chế mới không có tác dụng. 0 = khống chế vẫn như thường.
- `suddenDeathRushAfter`: thêm ngần này giây nữa thì quái còn sống lao thẳng xuống tường, để trận nào cũng kết thúc.

## levels.csv và level_rules.csv
- `xp` là tổng XP, số nguyên, level sau phải nhiều hơn level trước. XP của level 1 cũng là XP của một hero mới gọi ra.
- Absorb: hero giữ lại nhận hết XP của hero bị absorb, cộng `same_hero_bonus` nếu trùng loại.
- `stat_per_level`: HP và ATK tăng mỗi level so với level trước, cộng dồn, 0.1 = +10%. Từ 0 đến 1.
- `evolve_level_2` đến `evolve_level_4`: level bắt đầu dạng 2, 3, 4, phải tăng dần và không quá level cao nhất. `evolve_stat_2` đến `evolve_stat_4`: hệ số nhân HP và ATK của dạng đó.
- HP hoặc ATK theo level = gốc × (1 + `stat_per_level`)^(level − 1) × `evolve_stat` của dạng.

## stars.csv
Chưa sửa được trên dashboard, mở thẳng file. Mỗi dòng là một sao, từ 1 đến 16.
- `stat_up`: phần HP, ATK và giáp mà sao đó cộng thêm, tính trên chỉ số khi chưa có sao, 0.1 = +10%. Các sao cộng lại với nhau: 5 sao × 0.1 = ×1.5. Từ 0 đến 1.
- `shards`: số Shard của chính hero đó để lên sao này, số nguyên từ 1.

## Lưu ý khi chỉnh cân bằng
- `campaigns.csv`: tăng `hero_*` và `enemy_*` bằng nhau thì độ khó không đổi, chỉ số hiển thị to hơn. Muốn camp khó hơn, chỉ tăng `enemy_hp` và `enemy_atk`.
- Để `enemy_armor` và `hero_armor` ở 1. Nhân cả hai lên thì cả hai phe chạm trần giảm sát thương và đánh mãi không chết.
- Kiểm tra sau khi chỉnh: `bash Tools/dev/journey.sh` (tài khoản mới chơi từ camp 1 tới 7), `bash Tools/dev/profiles.sh` (tỉ lệ thắng ở rank khuyến nghị), `bash Tools/dev/rules.sh` (luật chơi và spawn).

## Chỉ số thật trong trận
Quái: xem công thức ở mục Ba lớp dữ liệu của quái. Mỗi lớp lo một việc:
- `enemies.csv`: vai trò của con quái. Mọi camp dùng chung mức của camp 1 (quái cận chiến khoảng 300 HP / 50 ATK, xạ thủ 300 / 60, tank 1000 / 100, quái bầy 250 / 20, elite 3000 / 80, boss 20000 / 150), chỉ lệch theo đặc điểm từng con.
- `campaigns.csv`: sức hero nâng cấp ngoài trận. `enemy_hp` và `enemy_atk` = hệ số chỉ số của hero ở rank khuyến nghị (1 + 0.32 × (rank − 1)), camp 1 tới 7 là rank 1, 2, 4, 6, 8, 10, 11.
- `wave_scale.csv`: sức đội hình lớn dần trong một lần chơi. Camp 1 là curve chuẩn, camp 2 tới 7 chép y hệt. Camp 15 wave: wave 11 tới 15 = wave 6 tới 10 + phần tăng từ wave 5 tới wave 10. Camp khó hay dễ thì chỉnh hệ số cả camp trong `campaigns.csv`, không chỉnh curve.

Hero: số trong `heroes.csv` là ở level 1, rank 1, 0 sao, rồi tăng theo level, rank và sao.

Menu Unity **SlotBattler > Stats > Check config and export real stats** kiểm tra lỗi trong file và xuất hai bảng vào thư mục `StatsPreview/`:
- `real_enemies.csv`: giáp, máu và công trong trận của từng con quái ở từng wave mà nó xuất hiện.
- `real_heroes.csv`: máu và công thật của hero ở level 1, 5, 10, 20, với rank khuyến nghị của campaign, 0 sao.

Ô trống hoặc sai đều báo warning ở Console:
- `heroes.csv` và `campaigns.csv` dùng số mặc định trong `Db.cs`.
- Các file còn lại không có số dự phòng trong code, chỉ dùng giá trị trung tính để game vẫn chạy (quái 1 HP, scale 1, không nhân sát thương, XP hơn level trước 1).
