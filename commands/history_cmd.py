# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler

# Global History Store (In-Memory)
# {user_id: [{"time": "...", "title": "...", "success": 10, "total": 10}]}
user_history = {}

def add_history(user_id, title, success, total):
    if user_id not in user_history:
        user_history[user_id] = []
    
    import datetime
    now = datetime.datetime.now().strftime("%H:%M %d/%m")
    
    entry = {
        "time": now,
        "title": title[:30] + "..." if len(title) > 30 else title,
        "success": success,
        "total": total
    }
    # Keep last 10
    user_history[user_id].insert(0, entry)
    user_history[user_id] = user_history[user_id][:10]

async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    history = user_history.get(user_id, [])
    
    if not history:
        await update.message.reply_text("📜 *Lịch sử trống*\nBạn chưa chạy task nào.", parse_mode="Markdown")
        return

    msg = "📜 *LỊCH SỬ HOẠT ĐỘNG (10 gần nhất)*\n\n"
    
    for item in history:
        status_icon = "✅" if item['success'] == item['total'] else "⚠️"
        msg += f"`{item['time']}` {status_icon} **{item['title']}**\n"
        msg += f"   • Kết quả: {item['success']}/{item['total']}\n\n"

    await update.message.reply_text(msg, parse_mode="Markdown")

def get_history_handlers():
    return [CommandHandler("history", history_command)]
