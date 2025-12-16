# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import asyncio


async def safe_delete(context, chat_id, message_id):
    """Helper to delete messages without crashing."""
    try:
        await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception:
        pass

def get_progress_bar(current, total):
    """Generates a text-based progress bar."""
    percent = current / total
    bar_length = 20
    filled_length = int(bar_length * percent)
    bar = '█' * filled_length + '░' * (bar_length - filled_length)
    return f"[{bar}] {int(percent * 100)}%"
