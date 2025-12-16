from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from input_handlers import global_cancel_command
# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import random

# File to store proxies
PROXY_FILE = "proxies.txt"

# States
ADD_PROXY = range(1)

# Global Proxy List (Loaded at startup)
proxy_list = []

def load_proxies():
    global proxy_list
    try:
        with open(PROXY_FILE, "r") as f:
            proxy_list = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        proxy_list = []

def save_proxies():
    with open(PROXY_FILE, "w") as f:
        for p in proxy_list:
            f.write(p + "\n")

def get_random_proxy():
    if not proxy_list:
        return None
    p = random.choice(proxy_list)
    # Return in requests format
    # Input format supported: protocol://ip:port or ip:port (assume http)
    if "://" not in p:
        p = f"http://{p}"
    return {"http": p, "https": p}

async def proxy_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = (
        "🛡️ *QUẢN LÝ PROXY*\n\n"
        f"🔢 **Tổng:** {len(proxy_list)} IP\n"
        "🟢 **Trạng thái:** " + ("Đang bật" if proxy_list else "Tắt (Dùng IP thật)") + "\n\n"
        "Proxy giúp bạn không bị Google chặn khi spam.\n"
        "Định dạng: `ip:port` hoặc `user:pass@ip:port`"
    )
    keyboard = [
        [InlineKeyboardButton("➕ Thêm Proxy", callback_data="proxy_add")],
        [InlineKeyboardButton("🗑️ Xóa tất cả", callback_data="proxy_clear")],
        [InlineKeyboardButton("📋 Xem danh sách", callback_data="proxy_list")]
    ]
    if update.callback_query:
        await update.callback_query.message.edit_text(msg, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
    else:
        await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def proxy_actions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == "proxy_add":
        await query.message.reply_text(
            "✍️ **Nhập danh sách Proxy** (mỗi cái 1 dòng):\n"
            "Ví dụ:\n"
            "`1.2.3.4:8080`\n"
            "`user:pass@5.6.7.8:9090`\n\n"
            "Gõ /cancel để hủy.",
            parse_mode="Markdown"
        )
        return ADD_PROXY
        
    elif data == "proxy_clear":
        global proxy_list
        proxy_list = []
        save_proxies()
        await proxy_menu(update, context)
        return ConversationHandler.END
        
    elif data == "proxy_list":
        if not proxy_list:
            await query.message.reply_text("📭 Danh sách trống.")
        else:
            # Show last 10
            preview = "\n".join(proxy_list[-10:])
            if len(proxy_list) > 10:
                preview += f"\n... và {len(proxy_list)-10} cái khác."
            await query.message.reply_text(f"📋 **Danh sách Proxy:**\n```\n{preview}\n```", parse_mode="Markdown")
        return ConversationHandler.END

async def add_proxy_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    added = 0
    for line in text.split("\n"):
        line = line.strip()
        if line and line not in proxy_list:
            proxy_list.append(line)
            added += 1
    
    save_proxies()
    await update.message.reply_text(f"✅ Đã thêm **{added}** Proxy.", parse_mode="Markdown")
    await proxy_menu(update, context)
    return ConversationHandler.END

async def cancel_proxy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("🚫 Đã hủy.")
    return ConversationHandler.END

# Load on module import
load_proxies()

def get_proxy_handlers():
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(proxy_actions, pattern="^proxy_add$")],
        states={
            ADD_PROXY: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_proxy_handler)]
        },
        fallbacks=[
            CommandHandler("cancel", cancel_proxy),
            MessageHandler(filters.COMMAND, global_cancel_command)
        ]
    )
    
    return [
        CommandHandler("proxy", proxy_menu),
        conv,
        CallbackQueryHandler(proxy_actions, pattern="^proxy_")
    ]
