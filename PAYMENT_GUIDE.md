# Hướng dẫn Tích hợp Thanh toán Tự động (VietQR + Webhook)

> [!WARNING] > **TÍNH NĂNG ĐANG PHÁT TRIỂN (BETA)**
> Module thanh toán này đang ở giai đoạn thử nghiệm. Vui lòng kiểm tra kỹ lưỡng trên môi trường test trước khi đưa vào hoạt động chính thức.

Bot hiện tại đã tích hợp sẵn **Webhook Server** để lắng nghe giao dịch từ ngân hàng. Để hệ thống hoạt động hoàn toàn tự động, bạn cần **kết nối tài khoản ngân hàng** của bạn với Bot thông qua một dịch vụ trung gian (Casso hoặc SePay) và công khai Webhook ra internet (dùng Ngrok).

## 1. Nguyên lý hoạt động

1.  Người dùng gõ `/deposit`, Bot gửi mã QR có nội dung: `NAP <UserID>`.
2.  Người dùng chuyển khoản.
3.  Tiền vào Bank -> Casso/SePay nhận được biến động số dư.
4.  Casso/SePay gọi Webhook về URL của bạn -> Bot nhận được tin, cộng Xu cho User.

## 2. Cài đặt Ngrok (Để public Webhook)

Do Bot chạy trên máy tính cá nhân (Localhost), bên ngoài không gọi vào được, nên cần dùng Ngrok.

1.  Tải Ngrok tại: [https://ngrok.com/download](https://ngrok.com/download)
2.  Chạy lệnh sau để mở Port 8080 (Port Webhook của Bot):
    ```bash
    ngrok http 8080
    ```
3.  Copy đường dẫn Ngrok tạo ra (Ví dụ: `https://abcd-1234.ngrok-free.app`).

## 3. Cấu hình Casso hoặc SePay

Bạn có thể chọn Casso (Miễn phí cơ bản) hoặc SePay. Dưới đây là ví dụ với **SePay** (đơn giản, dễ dùng):

1.  Đăng ký tài khoản tại [https://sepay.vn](https://sepay.vn).
2.  Thêm tài khoản ngân hàng của bạn vào SePay.
3.  Vào mục **Cấu hình tích hợp** (Webhook).
4.  Điền URL Webhook:
    `https://<YOUR-NGROK-URL>/webhook`
    _(Ví dụ: https://abcd-1234.ngrok-free.app/webhook)_
5.  Lưu lại.

## 4. Cập nhật thông tin Bank trong Bot

Mở file `commands/payment_cmd.py` và sửa các dòng đầu tiên:

```python
# CONFIG BANK
BANK_ID = "MB"          # Mã Ngân hàng (MB, VCB, TECHCOMBANK...)
ACCOUNT_NO = "0987654321" # Số tài khoản của bạn
ACCOUNT_NAME = "NGUYEN VAN A" # Tên chủ tài khoản
```

## 5. Kiểm thử

1.  Chạy lại Bot: `python bot.py`
2.  Mở Telegram, gõ `/deposit`. Quét mã QR và chuyển thử 1,000đ.
3.  Kiểm tra log của Bot, nếu thấy dòng `Processing Deposit: User ...` là thành công!
4.  Gõ `/balance` để kiểm tra số dư.

## Lưu ý quan trọng

- URL Ngrok sẽ thay đổi mỗi khi bạn tắt/bật lại Ngrok (trừ khi mua bản Pro). Mỗi lần chạy lại Ngrok, nhớ vào SePay cập nhật lại Webhook URL.
- Để chạy lâu dài ổn định, nên deploy Bot lên VPS (Server).
