# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler

# Define callback data constants
HELP_GET_LINK = "help_get_link"
HELP_FAQ = "help_faq"
HELP_TIPS = "help_tips"
HELP_CONTACT = "help_contact"
HELP_MAIN = "help_main"

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Displays the main help menu."""
    keyboard = [
        [
            InlineKeyboardButton("🚀 Cách lấy Link", callback_data=HELP_GET_LINK),
            InlineKeyboardButton("❓ Câu hỏi thường gặp", callback_data=HELP_FAQ),
        ],
        [
            InlineKeyboardButton("💡 Mẹo tối ưu AI", callback_data=HELP_TIPS),
            InlineKeyboardButton("📞 Liên hệ Admin", callback_data=HELP_CONTACT),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = (
        "📘 *TRUNG TÂM TRỢ GIÚP*\n\n"
        "Chào mừng bạn đến với hướng dẫn sử dụng Bot Auto Form.\n"
        "Vui lòng chọn chủ đề bạn cần hỗ trợ bên dưới:"
    )
    
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(text=text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def help_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handles button clicks in the help menu."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    back_button = [[InlineKeyboardButton("🔙 Quay lại Menu chính", callback_data=HELP_MAIN)]]
    reply_markup = InlineKeyboardMarkup(back_button)

    if data == HELP_GET_LINK:
        text = (
            "🚀 *CÁCH LẤY LINK GOOGLE FORM*\n\n"
            "1. Mở Google Form bạn muốn điền.\n"
            "2. Đảm bảo Form đang mở (không cần đăng nhập).\n"
            "3. Copy đường link trên thanh địa chỉ hoặc nút 'Gửi' -> 'Link rút gọn'.\n"
            "4. Gửi link đó cho Bot.\n\n"
            "⚠️ _Lưu ý: Link phải bắt đầu bằng `docs.google.com` hoặc `forms.gle`._"
        )
    elif data == HELP_FAQ:
        text = (
            "❓ *CÂU HỎI THƯỜNG GẶP*\n\n"
            "**Q: Bot có điền được form cần đăng nhập không?**\n"
            "A: Không, để đảm bảo an toàn, bot chỉ điền các form công khai.\n\n"
            "**Q: Tại sao tôi bị lỗi 400?**\n"
            "A: Thường do form có câu hỏi bắt buộc xác thực phức tạp hoặc form đã đóng."
        )
    elif data == HELP_TIPS:
        text = (
            "💡 *MẸO TỐI ƯU AI*\n\n"
            "- Bot sử dụng Gemini AI để tạo nội dung.\n"
            "- Với form khảo sát, AI sẽ tự đóng vai người trả lời ngẫu nhiên.\n"
            "- Hãy dùng lệnh /persona để cài đặt danh tính nếu muốn câu trả lời nhất quán."
        )
    elif data == HELP_CONTACT:
        text = (
            "📞 *LIÊN HỆ ADMIN*\n\n"
            "Bot được phát triển bởi @tanbaycu.\n"
            "Mọi thắc mắc hoặc báo lỗi, vui lòng nhắn tin trực tiếp.\n"
            "Tham gia cộng đồng để cập nhật tính năng mới!"
        )
    elif data == HELP_MAIN:
        # Recursive call to return to main menu
        await help_command(update, context)
        return

    await query.edit_message_text(text=text, reply_markup=reply_markup, parse_mode="Markdown")

def get_help_handlers():
    return [
        CommandHandler("help", help_command),
        CallbackQueryHandler(help_button_handler, pattern="^help_")
    ]
