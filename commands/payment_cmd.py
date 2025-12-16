# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
import database
from payments.qr_generator import generate_vietqr
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# CONFIG BANK
BANK_ID = os.getenv("BANK_ID", "YOUR_BANK_ID")
ACCOUNT_NO = os.getenv("BANK_ACCOUNT_NO", "YOUR_ACCOUNT_NO") 
ACCOUNT_NAME = os.getenv("BANK_ACCOUNT_NAME", "YOUR_ACCOUNT_NAME")

async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db_user = database.get_user(user.id, user.first_name)
    
    msg = f"💰 **Tài khoản của bạn:**\n\n"
    msg += f"👤 User: `{db_user['username']}`\n"
    msg += f"🆔 ID: `{db_user['user_id']}`\n"
    msg += f"💎 Số dư: **{db_user['balance']:.1f} Xu**\n"
    msg += f"📅 Tham gia: {db_user['joined_date']}\n\n"
    msg += "💡 *1 Xu = 100 lượt điền form.*"
    
    await update.message.reply_text(msg, parse_mode="Markdown")

async def price_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "💲 **Bảng giá Xu (Auto Form Bot)**\n\n"
        "• **1,000đ = 1 Xu**\n"
        "• **10,000đ = 10 Xu** (1,000 lượt điền)\n"
        "• **50,000đ = 55 Xu** (Bonus 10%)\n\n"
        "🚀 **Chi phí sử dụng:**\n"
        "• 0.1 Xu / 1 lượt điền.\n"
        "• Miễn phí 2 Xu cho thành viên mới.\n\n"
        "💡 Gõ /deposit để lấy mã QR nạp tiền."
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

async def deposit_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # Default deposit 10k
    amount = 10000
    memo = f"NAP {user_id}"
    
    qr_url = generate_vietqr(BANK_ID, ACCOUNT_NO, amount, memo, ACCOUNT_NAME)
    
    msg = (
        "🚧 **TÍNH NĂNG ĐANG PHÁT TRIỂN (DEMO)** 🚧\n\n"
        "💳 **Nạp tiền tự động 24/7**\n\n"
        "1. Quét mã QR bên dưới.\n"
        f"2. Nội dung chuyển khoản bắt buộc: `{memo}`\n"
        "3. Hệ thống sẽ tự động cộng Xu trong 1-3 phút.\n\n"
        "⚠️ *Lưu ý: Đây là tính năng đang thử nghiệm. Vui lòng chỉ nạp số tiền nhỏ để test.*"
    )
    
    await update.message.reply_photo(photo=qr_url, caption=msg, parse_mode="Markdown")

def get_payment_handlers():
    return [
        CommandHandler("balance", balance_cmd),
        CommandHandler("wallet", balance_cmd),
        CommandHandler("price", price_cmd),
        CommandHandler("deposit", deposit_cmd),
        CommandHandler("nap", deposit_cmd)
    ]
