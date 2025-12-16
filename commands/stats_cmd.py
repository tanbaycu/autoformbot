# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update

from telegram.ext import ContextTypes, CommandHandler
from commands.history_cmd import user_history

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    history = user_history.get(user_id, [])
    
    total_tasks = len(history)
    total_submitted = sum(h['success'] for h in history)
    total_requested = sum(h['total'] for h in history)
    
    success_rate = 0
    if total_requested > 0:
        success_rate = int((total_submitted / total_requested) * 100)
    
    msg = (
        "📊 *THỐNG KÊ HIỆU SUẤT*\n\n"
        f"🔢 **Số Task đã chạy:** {total_tasks}\n"
        f"📨 **Tổng form đã gửi:** {total_submitted}\n"
        f"🎯 **Tỷ lệ thành công:** {success_rate}%\n"
        f"🏆 **Hạng thành viên:** Free"
    )
    
    await update.message.reply_text(msg, parse_mode="Markdown")

def get_stats_handlers():
    return [CommandHandler("stats", stats_command)]
