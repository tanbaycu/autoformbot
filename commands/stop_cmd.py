# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update

from telegram.ext import ContextTypes, CommandHandler

# We need access to the running flags. 
# We'll share a dictionary from bot.py or main module.
# Check bot.py's user_context_store for "stop_signal"

from bot import user_context_store

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    
    if user_id in user_context_store:
        # Set signal
        user_context_store[user_id]['stop_signal'] = True
        await update.message.reply_text("🛑 *ĐANG DỪNG...* Bot sẽ dừng lại sau khi hoàn tất lượt điền hiện tại.", parse_mode="Markdown")
    else:
        await update.message.reply_text("💤 Bot đang không chạy task nào.", parse_mode="Markdown")

def get_stop_handlers():
    return [CommandHandler("stop", stop_command)]
