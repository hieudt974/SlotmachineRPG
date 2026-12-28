# GPT Image cho Slot Battler

Chạy từ `D:\AI Project\SlotBattler`. Máy này đã có Python 3.12 và Pillow để đọc ảnh. HTTP dùng thư viện chuẩn Python.

## Kích hoạt trên Windows

1. Kiểm tra [billing API](https://platform.openai.com/settings/organization/billing/overview) riêng với gói ChatGPT. Tạo key trong [API keys](https://platform.openai.com/api-keys) của project có quyền dùng Images.
2. Trong Start tìm **Edit environment variables for your account**. Ở **User variables**, tạo hoặc cập nhật `OPENAI_API_KEY` với giá trị vừa tạo. Chỉ dán trên máy riêng, xóa clipboard sau đó. Biến này được lưu cho tài khoản Windows và các tiến trình của bạn có thể đọc được. Không gửi key vào chat, tệp dự án, .env hay lịch sử lệnh.
3. Thoát hẳn rồi mở lại Claude Code, terminal hoặc IDE khởi chạy nó. Mở đúng thư mục dự án.

## Dùng trong Claude Code

`/art-concept Tạo 1 ảnh có phí qua OpenAI cho boss cá sấu cướp biển cầm móc, cho phép gửi R1, R2 và Camera_Battle_Approved.png, dùng R2 làm identity.`

Nếu chỉ cần prompt, ghi “chỉ viết prompt”. Để sửa, yêu cầu một lượt và chỉ rõ đường dẫn bản nháp cùng điều cần giữ. Dùng `/art-review ArtDirection/Drafts/<tên>.png` để xem xét riêng.

## PowerShell

Kiểm tra cục bộ, không cần key. Ví dụ này dùng brief ngắn để kiểm tra kết nối giữa các tệp. Khi làm concept hãy dùng prompt đầy đủ từ skill.

```powershell
python -B ArtDirection/tools/generate_image.py --prompt ArtDirection/Prompts/Example_Crocodile_Brief.txt --camera ArtDirection/References/Camera_Battle_Approved.png
```

Một lượt có phí, gửi prompt và ảnh đã chọn đến OpenAI.

```powershell
python -B ArtDirection/tools/generate_image.py --prompt ArtDirection/Prompts/Example_Crocodile_Brief.txt --camera ArtDirection/References/Camera_Battle_Approved.png --execute
```

- Mặc định Sunburst 2.6 medium, 1 PNG 1024×1024 nền trong suốt. `--draft` chọn Flare 2.6 low. Mọi ảnh đều là bản nháp.
- Thứ tự ảnh gửi đi là `--edit` nếu có, R1 phong cách, R2 độ đơn giản, `--camera` góc nhìn, `--identity` nhận dạng. R3 chỉ dùng đối chiếu tại máy. `--text-only` bỏ toàn bộ ảnh. Không dùng nhãn A/B/C trong tệp prompt vì CLI tự đánh số.
- Đường dẫn trong project. Prompt UTF-8 txt/md, tối đa 32.000 ký tự kể cả vai trò ảnh. PNG/JPEG/WebP tĩnh ≤12 MB mỗi ảnh, tổng JSON ≤48 MB. [Edits](https://developers.openai.com/api/reference/resources/images/methods/edit) dùng store=false. [Generations](https://developers.openai.com/api/reference/resources/images/methods/generate) chỉ dùng khi không có ảnh.
- PNG mới trong ArtDirection/Drafts. Alpha min 0 là có pixel trong suốt hoàn toàn, max 255 là có pixel đục hoàn toàn. Hai giá trị này không chứng minh viền sạch hoặc nền đã được tách đúng. Kiểm tra ảnh trước khi sử dụng.
- Nếu gặp 401 kiểm tra key, 403 kiểm tra quyền model, 429 kiểm tra hạn mức và billing. Khi timeout hoặc lỗi lưu tệp, kiểm tra [usage](https://platform.openai.com/usage) trước khi quyết định chạy lại. Không tự thử lại.
- Kiểm thử giả lập ngoại tuyến bằng `python -B ArtDirection/tools/test_generate_image.py -v`.
