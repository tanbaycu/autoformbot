# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update

from telegram.ext import ConversationHandler, ContextTypes

async def global_cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels the current conversation if a command is detected."""
    # We reply to let them know, but we don't execute the new command yet (limitation).
    # Ideally, we would forward it, but 'cancelling' is safe.
    cmd = update.message.text
    await update.message.reply_text(
        f"🔄 Đã hủy tác vụ hiện tại để chuyển sang lệnh {cmd}.\n"
        "Vui lòng gõ lại lệnh một lần nữa nếu cần.",
        parse_mode="Markdown"
    )
    return ConversationHandler.END
