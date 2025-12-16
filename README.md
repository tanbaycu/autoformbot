# Auto Form Bot Pro 🤖

Bot Telegram tự động điền Google Form sử dụng AI (Gemini) để tạo nội dung thông minh.

## Demo Trực Tiếp 🎮

Trải nghiệm ngay tại: [@autogoogleforms_bot](https://t.me/autogoogleforms_bot)

## Tính năng chính 🚀

- **Tự động điền Form**: Hỗ trợ điền form nhiều trang, checkbox, radio, text field.
- **AI Powered**: Sử dụng Google Gemini AI để sinh câu trả lời phù hợp với nội dung câu hỏi.
- **Giả lập danh tính (Persona)**: Tự động tạo profile người dùng giả (Tên, Email, SĐT, v.v...) hoặc dùng profile tùy chỉnh.
- **Import Dữ liệu**: Hỗ trợ nạp dữ liệu từ file Excel/CSV để điền chính xác theo từng dòng.
- **Hỗ trợ Proxy**: (Optional) Cấu hình proxy để tránh bị chặn IP khi spam nhiều.
- **Speed Control**: Điều chỉnh tốc độ điền để tránh bị Google phát hiện.

## Cài đặt & Cấu hình 🛠️

1. **Clone dự án:**

   ```bash
   git clone https://github.com/tanbaycu/autoformbot.git
   cd autoformbot
   ```

2. **Cài đặt thư viện:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Cấu hình biến môi trường:**

   - Tạo file `.env` từ file mẫu:

   ```bash
   cp .env.example .env
   ```

   - Điền các thông tin trong file `.env`:
     - `TELEGRAM_TOKEN`: Token bot của bạn.
     - `GEMINI_API_KEY`: API Key từ Google AI Studio.
     - `BANK_...`: Thông tin ngân hàng (để hiển thị donate/nạp).

4. **Chạy Bot:**
   ```bash
   python bot.py
   ```

## Hướng dẫn sử dụng 📖

- Bắt đầu chat với bot và gõ `/start`.
- Gửi link Google Form cho bot hoặc dùng lệnh `/submit <link>`.
- Bot sẽ phân tích form và hỏi số lượng bạn muốn điền.
- Sử dụng menu `/config` để chỉnh tốc độ hoặc prompt AI.
- Sử dụng `/import` để tải file dữ liệu lên (Excel/CSV).

## Đóng góp & Báo lỗi 🤝

Mọi ý kiến đóng góp hoặc báo lỗi vui lòng mở **Issue** trên GitHub hoặc Pull Request.
Chúng tôi rất hoan nghênh sự đóng góp của cộng đồng để phát triển bot này tốt hơn!

## Donate / Hỗ trợ ☕

Nếu thấy dự án hữu ích, bạn có thể ủng hộ tác giả qua:

- **Ngân hàng**: VCB (Vietcombank)
- **Số tài khoản**: `1045864832`
- **Chủ tài khoản**: `TRAN MINH TAN`

## License 📄

Project is licensed under the MIT License.
Copyright (c) 2025 **tanbaycu**. All rights reserved.
