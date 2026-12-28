# Slot Battler — Art Style Guide v0.1

**Direction v0.1 — Simple Casual 2D Cartoon / Toy-like Fantasy.**

Nhân vật fantasy có hình khối tròn, compact, vui nhộn nhưng có cá tính; màu phẳng, ít chi tiết và dễ đọc ở kích thước gameplay. Camera mặc định **elevated front**, nhân vật quay thẳng về phía người chơi. Không theo hướng premium fantasy illustration, anime chibi hoặc 3D bóng bẩy.

Đây là bản chuẩn làm việc dựa trên các góp ý và ref ngày 25–27/12/2026. Dùng để gen concept toon mới và kiểm soát sự đồng nhất; chưa phải quyết định chuyển toàn bộ asset pixel art hiện có sang toon.

# 1. Golden References — nhìn ảnh trước khi đọc prompt

**R1 — Style & gameplay scale (ưu tiên cao nhất về art style).** Ảnh battle ngày 27/12 là ref dùng để chốt shape language, độ đơn giản, outline và độ đọc khi có nhiều unit. Không sao chép nhân vật, chủ đề hay UI của ảnh này. [Xem ngữ cảnh chọn ref](https://chatgpt.com/c/6b311765-57a0-83ec-a8dd-52cd07fccdf5?messageId=0d15ea72-e5b2-4fe9-8db2-f55a0ac1528e).

![R1](References/R1_Style_Battle.webp)

**R2 — Boss cá sấu mới, benchmark concept gần nhất.** Mũ xanh, chỏm đỏ ba khối tròn, mắt và răng ít nét, giáp vai và hook đọc được ngay. Mảng màu lớn, dáng đầm và có cá tính. Đây là concept Hiếu đã dùng để hỏi bước tách layer/animation, không phải asset đã được kiểm định trong Unity. Camera vẫn cần đối chiếu ảnh battle thật. [Xem concept và câu hỏi animation](https://chatgpt.com/c/6b311765-57a0-83ec-a8dd-52cd07fccdf5?messageId=dc6a3463-32d6-4e57-8c18-e67a345caaeb).

![R2](References/R2_Boss_Croc_Latest.png)

**R3 — Negative reference (bản cá sấu trước khi simplify).** Giữ identity và hook, nhưng không lấy cách đổ bóng nhiều mặt, chỏm/gai nhọn, nếp áo, các nét trên mõm và shading phức tạp làm chuẩn. [Xem lần redesign](https://chatgpt.com/c/6b311d33-2ac8-83ec-851e-34398d8b02c1?messageId=bbb210b1-9303-43c9-8b5c-27b77377a51a).

![R3](References/R3_Negative_TooDetailed.png)

**Camera — ảnh battle thật, Hiếu duyệt ngày 28/12/2026.** Ảnh chụp trong game ngày 27/12 (Camp 1, wave 10), dùng làm Image B cho mọi concept nhân vật. Chỉ lấy góc nhìn, mặt đất và foreshortening; không lấy style render, nhân vật, thanh máu, vòng chân, số hay UI.

![Camera](References/Camera_Battle_Approved.png)

# 2. Visual DNA

| Thuộc tính | Làm đúng | Tránh |
| --- | --- | --- |
| Tỷ lệ | Super-deformed, thấp và đầm; tay, chân, vũ khí to; quy mô boss qua khối cơ thể | Cơ bắp anatomy thực, đầu tròn quá to kèm tay chân li ti |
| Shape language | Khối tròn, mềm, slightly organic; 2–4 khối chính tạo silhouette | Nhiều cạnh gấp, facet góc cạnh do copy pixel art, shape rời rạc |
| Silhouette | Đọc được class và vũ khí khi chỉ nhìn bóng đen; 1–2 đặc điểm nhận diện mạnh | Trang trí nhỏ, viền thừa, nhiều phần nhọn cạnh tranh nhau |
| Outline | Viền tối, đầy đặn, hơi mềm; nét bên trong dùng để phân lớp cần thiết | Viền quá mảnh, đen cứng đồng nhất, đường nét vụn, nhiều seam |
| Color | Tông ấm, coherent; màu chính rõ + accent có chủ đích; tách tương phản với background | Quá nhiều màu bão hòa cạnh tranh, neon không cần thiết |
| Shading | Chủ yếu flat; mỗi bề mặt chính 1 màu base + tối đa 1 mảng shadow đơn giản; highlight tiết chế | 3-tone cel shading dày đặc, gradient dài, glossy/specular, phản xạ kim loại hiện thực |
| Detail | Very low visual complexity; đặt chi tiết vào identity (mũ, vũ khí, biểu tượng) | Khóa, đinh, đường nối, vết nhăn, nhiều răng bé, tách quá nhiều mảng |
| Personality | Playful, charismatic, playfully intimidating; biểu cảm bằng mắt/pose | Serious heroic, hung dữ kiểu realism, mặt nhiều chi tiết |
| Output | Sprite toàn thân, vũ khí đủ, nền alpha, có margin | Ground plane, text, watermark, VFX trang trí, poster/cinematic |

**Nguyên tắc:** Ưu tiên mass, silhouette và pose để tạo cảm giác mạnh. Boss không cần nhiều chi tiết hơn hero để trông mạnh hơn.

Đọc ở kích thước thật: kiểm tra trong ảnh battle của dự án ở màn hình mobile, cả khi đứng cạnh nhiều unit. Có thể preview thêm ở 64px / 128px chiều cao để bắt lỗi, nhưng đây chỉ là mức thử nhanh, không phải native sprite resolution đã chốt.

# 3. Camera & perspective

Camera và hướng quay của nhân vật là hai thông số độc lập, tuyệt đối không chỉ ghi "front view" hay "3/4 view".

| Thông số | Giá trị mặc định |
| --- | --- |
| Camera pitch | Nhìn xuống khoảng 20–25° tính từ phương ngang (khớp với ảnh camera đã duyệt: ước tính khoảng 22–23° từ vòng chân unit, không phải số lấy từ camera trong game) |
| Camera azimuth | Trực diện nhân vật; không lệch trái hoặc phải |
| Character yaw | 0°, đầu, ngực và hông đối diện người xem |
| Projection | Elevated frontal orthographic feel; không perspective distortion, lens mạnh |
| Foreshortening | Thấy mặt trên mũ/đầu, vai, vũ khí và chân một cách hợp lý; mặt và thân trước vẫn rõ |
| Ground | Hai chân đặt tự nhiên trên cùng mặt phẳng, hướng bàn chân nhất quán với camera |
| Camera roll | 0°, không nghiêng khung hình |

- **Elevated front:** góc nhìn ưu tiên. Camera hơi cao, nhân vật vẫn thẳng chính diện.
- **Frontal top-down:** biến thể nhìn xuống rõ hơn khi cần khớp với góc battle, vẫn yaw = 0. Chỉ dùng nếu camera ref yêu cầu; không xoay 3/4.
- **Sai:** eye-level front phẳng như icon, isometric/3⁄4 side, xoay thân sang bên, overhead quá cao che mặt, chân vẽ như nhìn ngang trong khi đầu nhìn từ trên xuống.

Ảnh camera chuẩn là `References/Camera_Battle_Approved.png`; ưu tiên ảnh này hơn con số 20–25°. Trong ảnh, mặt trên của mũ và đầu chỉ lộ vừa phải, mặt và thân vẫn gần như chính diện. Một vài unit trong ảnh hơi xoay người; concept mới vẫn giữ yaw = 0. So khớp độ lộ mặt trên, trục đứng và độ nén chiều cao của nhiều hero/boss trong cùng lineup. Đặc biệt giữ camera giữa idle, attack và các form nâng cấp.

Câu khóa: `Elevated frontal orthographic view, camera above and directly in front of the character looking down ~20–25 degrees, character facing straight forward with zero horizontal rotation; no isometric or three-quarter side view.`

# 4. Character & pose

## Unit, hero và boss

- Minion: tối giản nhất; chỉ 1 đặc điểm nhận diện (sọ, mũ, vũ khí, loài). Khi có nhiều minion, vẫn đọc được team/class.
- Hero: silhouette đặc trưng từng class; một món vũ khí hoặc trang bị lớn. Form sau nâng cấp 1–2 dấu hiệu chính, giữ identity, tỷ lệ và góc camera.
- Boss: khối rộng/đầm hơn hero, vũ khí lớn, 1–2 signature features. Cảm giác mạnh nhờ posture và animation, không tăng độ chi tiết tương ứng với cấp độ.
- Nếu concept có áo choàng, khăn hoặc đuôi, vẽ phần nối hợp lý và đúng chiều; không có mảng tách rời vô lý, tay bị mất hoặc vành mũ nhìn xuyên qua phần bị che.

## Combat-ready idle

- Trọng tâm thấp, đầu gối hơi chùng; hai chân vững, pose có sức nặng.
- Nhân vật chuẩn bị hành động, không mannequin, không cười gượng.
- Tạo bất đối xứng tự nhiên ở tay/vũ khí mà không xoay hướng thân.
- Vũ khí được cầm đúng điểm nắm, sẵn sàng đánh/di chuyển; búa không chống đất nếu không phải một pose có chủ đích.
- Không để vũ khí che toàn bộ mặt hoặc cắt mất bàn tay. Không vẽ chi tiết miệng nếu không cần biểu cảm hoặc nếu gây đè lên mắt.

## Bản concept và bản sản xuất

Concept full-body là nguồn identity, color, silhouette, camera. Icon/cut-in có thể crop hoặc pose riêng nhưng phải dùng đúng form được duyệt. Không lấy hình cut-in làm chuẩn camera cho sprite gameplay. Nếu còn pipeline pixel art, render toon concept mới chỉ là bước thiết kế: tạo sprite pixel riêng theo grid/palette đã chốt, không trộn các luật render giữa hai loại.

# 5. Master prompt — dùng chung ChatGPT / Claude

Đính kèm ảnh theo vai trò, không chỉ gửi nhiều ảnh và ghi “same style”. Ví dụ: Image A = R1 art style, Image B = `Camera_Battle_Approved.png` (camera), Image C = boss cũ lấy identity. Không đính kèm được ảnh camera thì giữ thông số mặc định mục 3 và ghi rõ camera chưa được đối chiếu.

Copy đoạn English dưới đây. Chỉ thay phần trong ngoặc vuông và điều chỉnh Reference Roles theo đúng ảnh đã đính kèm. Không cần mô tả lại toàn bộ art style mỗi lần.

```text
TASK
Create a single production-oriented 2D in-game character concept for Slot Battler.

CHARACTER BRIEF
Character: [name / species / class / role]
Theme: [fantasy theme]
Signature features: [1–2 distinctive features]
Weapon: [weapon / none]
Personality: [playful, grumpy, intimidating, etc.]
Pose: [combat-ready idle / specific action]
Tier: [minion / hero / boss / evolution form]

REFERENCE ROLES — STRICT PRIORITY
Image A: primary ART STYLE reference. Match its shape language, proportions, outline, color treatment, low detail density and gameplay readability.
Image B: CAMERA / PERSPECTIVE reference. Match viewing angle, ground plane and foreshortening only. Do not copy its rendering style.
Image C: CHARACTER IDENTITY reference. Preserve recognizable species, theme, weapon and key features. Reinterpret the design; do not copy flawed anatomy, jagged shapes or rendering.
If a reference has a different perspective, the camera specification and Image B take priority. Style from Image A takes priority over Image C.

ART DIRECTION
Simple, playful, casual 2D cartoon game art.
Compact, super-deformed, toy-like proportions.
Soft, rounded, slightly organic shapes; large uninterrupted color blocks.
Very low visual complexity.
Strong, immediately recognizable silhouette.
Minimal internal linework; consistent dark colored outlines.
Predominantly flat colors: one base color and at most one simple shadow color per major surface.
Minimal highlights only where necessary, warm cohesive palette.
Playfully intimidating, charismatic, handcrafted game sprite aesthetic.
Convey power through shape, mass, expression and posture, not decoration.
Prioritize readability at actual mobile gameplay size.

CAMERA AND ORIENTATION — HIGH PRIORITY
Elevated frontal orthographic view.
Camera directly in front of and above the character, looking downward approximately 20–25 degrees from horizontal, adjusted to match Image B.
Character faces directly forward with zero horizontal rotation; head, chest and hips face the viewer.
Clearly visible top surfaces of head/hat, shoulders and weapon; natural vertical foreshortening.
Face and chest remain readable. Feet sit on the same ground plane.
No three-quarter side view, isometric rotation, eye-level flat view, camera tilt or extreme overhead view.

POSE
Natural combat-ready idle, grounded stance, slightly bent knees, clear line of action.
Asymmetry in the limbs is welcome, but keep the torso facing straight forward.
Weapon held securely, ready for movement and attack, not planted on the ground.
All anatomy and attachments connect logically.

AVOID
Premium fantasy illustration, heroic muscular anatomy, anime chibi, 3D figurine, realistic textures, complex cel shading, glossy reflections, fragmented geometry, angular pixel-reference contours, tiny ornaments, wrinkles, clutter, stiff poses, accidental missing limbs.

OUTPUT
One isolated full-body character with the entire weapon visible and safe margins.
True transparent background (RGBA PNG).
No environment, ground plane, text, watermark, or unnecessary visual effects.
In-game sprite concept, not marketing artwork.
```

**Ví dụ brief: Crocodile Pirate Boss**

```text
Character: Crocodile pirate boss, compact heavy melee enemy.
Theme: playful fantasy pirate.
Signature features: navy pirate hat with a simple skull emblem and compact red three-lobed plume; green crocodile snout with two large readable teeth.
Weapon: oversized silver hook held in one hand; keep its shape iconic.
Personality: grumpy and playfully intimidating.
Pose: grounded combat-ready idle, hook raised at the side.
Tier: boss.
```

Với Claude Code, lưu guide và 3 ảnh vào context của project. Khi cần gen ảnh, dùng công cụ image generation mà workflow hiện tại thực sự có quyền truy cập; mô tả bằng Claude không tự đảm bảo có image generator. Master prompt không phụ thuộc vào model hoặc nhà cung cấp.

# 6. Prompt refine — chỉ sửa lỗi, không redesign toàn bộ

## Khi concept quá nhiều detail

```text
Refine this exact character to match Image A, the primary in-game style reference.
Preserve character identity, silhouette, palette, main weapon, existing pose, camera and facing.
Reduce visual complexity substantially (approximately 40–50% as a design target).
Merge small fragmented shapes into broad continuous forms. Simplify the design itself, not just shading.
Use soft rounded shapes, fewer seams and surface details, flat base colors with at most one simple shadow per major surface. Simplify face and teeth; keep the key signature feature.
Do not change the character's role, silhouette, or weapon grip.
Full-body RGBA transparent background. No extra effects.
```

## Khi sai góc

```text
Correct perspective only. Keep the approved concept, palette, simplicity, silhouette, proportions, facial expression and pose.
Match Image B's elevated frontal camera. Camera looks down approximately 20–25 degrees from horizontal; character yaw is exactly zero. Both sides have balanced perspective, top surfaces visible, face and chest readable.
Do not rotate the character sideways. No isometric, eye-level or overhead view. Do not redesign the character or add detail.
Full-body, transparent background.
```

## Khi lỗi anatomy / accessory

```text
Edit only [specific defect: disconnected scarf / hidden hat brim / missing hand / weapon grip].
Make the attachment anatomically and spatially coherent with this pose and camera.
Keep all other pixels, colors, proportions, identity, style, pose and silhouette as close as possible to the approved reference.
Do not add decoration. Preserve transparent background and original framing.
```

Mỗi lượt ưu tiên 1 nhóm lỗi. Nếu ảnh đã đúng camera, không dùng prompt redesign toàn bộ chỉ để giảm detail. Nếu style đã đúng, chỉ sửa camera hoặc bộ phận lỗi.

# 7. Art review — gate trước khi sản xuất

| Tiêu chí | Điểm tối đa | Cách kiểm |
| --- | ---: | --- |
| Style consistency | 30 | So với R1: shape, shading, outline, detail |
| Camera / orientation | 25 | Pitch, yaw, foreshortening, ground contact |
| Silhouette & readability | 20 | Thu nhỏ, nhìn bóng đen, thử nhiều unit trên battle |
| Pose & anatomy | 15 | Trọng tâm, grip, số tay/chân, phụ kiện nối đúng |
| Identity & production | 10 | Đúng form, weapon, palette, canvas và alpha |

Thang điểm là công cụ review nội bộ đề xuất, không phải đánh giá khách quan. Mốc đề xuất 85/100, với hard gate bên dưới; không pass chỉ vì tổng điểm cao. Nhận xét bằng bằng chứng nhìn thấy, không chỉ nói “looks good”.

**Hard gate: Reject nếu** xoay 3/4 hoặc sai camera so với battle; mất tay/vũ khí/cắt mép; sai form/identity; nền không phải alpha thật; detail khiến class khó nhận ra ở kích thước gameplay; không dựng lại được silhouette hoặc weapon grip.

```text
Act as a game Art Director. Compare the generated concept against Image A (art style), Image B (camera) and Image C (identity). Use the Slot Battler Art Style Guide.
Evaluate at intended mobile battle size and in a crowded lineup, not only at full image resolution.
Score style 30, camera/orientation 25, silhouette/readability 20, pose/anatomy 15, identity/production 10. Identify any hard-gate failures.
Return: PASS or REVISE, the 3 most important visible mismatches, exact targeted correction instructions, and what must remain unchanged.
Do not invent or assert exact angles, alpha transparency or pixel-level properties unless verified.
```

## Review nhanh trước khi duyệt

- [ ] Nhìn thumbnail vẫn nhận ra unit và class.
- [ ] Camera, hướng quay và chân phù hợp với lineup.
- [ ] Shape, outline và sắc độ đơn giản tương đồng R1.
- [ ] Vũ khí đủ, đúng grip, không che mặt.
- [ ] Không có nét đè, phụ kiện rời hoặc clipping.
- [ ] Đúng character form đã chọn; alpha thật, không nền checkerboard được vẽ vào ảnh.
- [ ] Khi đặt lên ảnh battle hiện tại, scale và độ tương phản ổn.

Không dùng bản mới nhất làm bản approved chỉ vì nó mới. Gắn nhãn reference đã được Hiếu duyệt và version rõ ràng.

# 8. Handoff sang animation / Unity

Workflow khuyến nghị: **concept approved → tách layer → reassemble nguyên pose → rig test → idle + một attack → battle preview → production.**

Với crocodile boss, làm pilot nhỏ trước khi tách 20–24 layer. Ví dụ: legs/boots; torso; head/hat; free arm; upper arm cầm hook; forearm; hand + hook; back spikes nếu cần tách vì draw order. Nếu jaw/feather cần chuyển động độc lập, tách sau. Đừng tách từng răng, viền, nút áo.

Khi tách, AI phải tái tạo hidden geometry ở phần joint bị che (vai, khuỷu tay, cổ), nhưng giữ nguyên visible pixels/style càng sát càng tốt. Giữ original canvas hoặc lưu offset chính xác khi crop. Kiểm tra alpha, seam, thứ tự trước-sau và pivot.

```text
Using the final approved crocodile boss concept as the ONLY design source, prepare a cutout rig pilot. Do not redesign, redraw the visible silhouette, change colors, camera or proportions.
Separate the minimum parts needed for idle and a single hook swing: torso, head and hat, legs/boots, free arm, hook-side upper arm, forearm, hand+hook, and back spikes only if necessary.
Reconstruct hidden overlapping geometry at shoulder, elbow and neck in the same simple flat-color style so rotations reveal no transparent gaps.
Keep each part on the original canvas or record exact crop offsets. Export real RGBA .png layers plus a manifest of canvas size, layer name, parent, draw order, crop offset and pixel-space pivot (top-left origin).
Reassemble the source pose first and compare visibly against the original. Do not begin the animation until recomposition passes.
Test a small idle breathing motion and one hook swing with anticipation, impact and recovery. Preserve hook grip, camera and foot contact. No double outlines, detached joints, clipping or unwanted foot sliding. Preview at actual game scale. Stop and flag any missing geometry that cannot be reconstructed without changing the design.
```

**Rig test:** kiểm tra các frame ở đầu, giữa và cuối attack, nhất là shoulder/elbow, weapon grip, boot contact, hat/feather. Pivot chính ở khớp thật; nếu export từng layer được trim, không tự center lại mỗi ảnh. Dùng runtime có trong project (Spine nếu project đang dùng Spine; Unity 2D skeletal nếu stack hiện tại hỗ trợ). Đây là kế hoạch thử, chưa phải rig đã chạy.

**Nếu dùng sprite sheet:** dựa vào số frame và lưới thực tế. Một số sheet cũ ngày 27/12 có kích thước 2172 × 724 px; nếu xác nhận đúng 6 cột × 1 hàng thì cell là 362 × 724. Không áp dụng mặc định cho mọi sheet, không dùng sheet cũ thay cho crocodile concept mới. Kiểm tra mỗi cell có đủ pose/vũ khí, alpha, cùng pivot chân, và không cắt effect; preview động rồi mới import.

# 9. Quy tắc tổ chức cho team và AI

Đề xuất cấu trúc thư mục (không thay đổi project hiện tại):

```text
ArtDirection/
  ArtStyleGuide.md
  References/
    R1_Style_Battle.webp
    R2_Boss_Croc_Latest.png
    R3_Negative_TooDetailed.png
    Camera_Battle_Approved.png  # ảnh battle 27/12, duyệt 28/12/2026
  Prompts/
    Character_Master.txt
    Review.txt
    Refine.txt
    Cutout_Pilot.txt
  Concepts/
    [character_id]/
      v01.png
      v02.png
      approved.png
      review.md
```

Mỗi ảnh mới: ghi role reference + brief + version + trạng thái (draft / approved / revise). Đừng cập nhật Golden Ref chỉ vì có ảnh mới; review theo gameplay rồi mới thay. Với 3 theme đang khảo sát CPI, có thể dùng chung chuẩn camera, độ đọc và mức chất lượng hình ảnh để so sánh concept công bằng; chưa chốt theme chỉ dựa vào Art Style Guide này.

**Đã chốt:** ảnh camera battle `Camera_Battle_Approved.png` (28/12/2026).

**Việc cần chốt tiếp:** scale hero/minion/boss trên mobile; palette dùng chung; các master reference hero đã duyệt. Dùng một boss crocodile pilot để xác nhận workflow trước khi batch. Không cần trì hoãn gen concept tiếp theo vì các mục này.
