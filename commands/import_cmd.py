# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

import os

import pandas as pd
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler
from input_handlers import global_cancel_command

# States
WAIT_FILE = range(1)

# Global Data Store
user_imports = {}

DATA_DIR = "imports"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

async def import_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    current_data = user_imports.get(user_id)
    
    status_text = "⚪ **Chưa có dữ liệu**"
    if current_data:
        df = current_data['df']
        status_text = f"🟢 **Đang dùng:** `{current_data['filename']}`\n📊 **Số dòng:** {len(df)}\n📑 **Cột:** {', '.join(df.columns[:3])}..."

    msg = (
        "📂 **DATA IMPORT MODULE**\n\n"
        "Nạp dữ liệu từ file Excel/CSV để điền Form chính xác từng dòng.\n\n"
        f"{status_text}\n\n"
    )
    
    keyboard = [
        [InlineKeyboardButton("📤 Tải file lên", callback_data="import_upload")],
    ]
    if current_data:
        keyboard.append([InlineKeyboardButton("🗑️ Xóa dữ liệu", callback_data="import_clear")])
    
    markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.message.edit_text(msg, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(msg, reply_markup=markup, parse_mode="Markdown")

async def import_upload_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "📤 **Vui lòng gửi file CSV hoặc Excel (.xlsx) ngay bây giờ.**\n"
        "Gõ /cancel để hủy.",
        parse_mode="Markdown"
    )
    return WAIT_FILE

async def file_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    doc = update.message.document
    file_name = doc.file_name.lower()
    
    if not (file_name.endswith('.csv') or file_name.endswith('.xlsx')):
        await update.message.reply_text("⚠️ Chỉ hỗ trợ file `.csv` hoặc `.xlsx`. Vui lòng gửi lại hoặc /cancel.")
        return WAIT_FILE

    msg_processing = await update.message.reply_text("⏳ Đang xử lý file...", parse_mode="Markdown")

    try:
        # Download file
        file = await doc.get_file()
        file_path = os.path.join(DATA_DIR, f"{update.effective_user.id}_{doc.file_name}")
        await file.download_to_drive(file_path)
        
        # Parse logic in executor to avoid blocking
        loop = asyncio.get_running_loop()
        
        def parse_data():
            if file_name.endswith('.csv'):
                return pd.read_csv(file_path)
            else:
                return pd.read_excel(file_path)

        df = await loop.run_in_executor(None, parse_data)

        # Save to memory
        user_imports[update.effective_user.id] = {
            "df": df,
            "filename": doc.file_name,
            "path": file_path
        }
        
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=msg_processing.message_id,
            text=(
                f"✅ **Import thành công!**\n\n"
                f"📄 File: `{doc.file_name}`\n"
                f"🔢 Dữ liệu: {len(df)} dòng\n\n"
                "Bot sẽ tự động dùng dữ liệu này cho các lần điền form tiếp theo."
            ),
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    except Exception as e:
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id,
            message_id=msg_processing.message_id,
            text=f"❌ **Lỗi xử lý file:**\n`{str(e)}`\n\nVui lòng thử lại hoặc kiểm tra định dạng file.",
            parse_mode="Markdown"
        )
        return WAIT_FILE

async def import_clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    if user_id in user_imports:
        del user_imports[user_id]
        
    await query.message.reply_text("🗑️ Đã xóa dữ liệu import.")
    await import_menu(update, context)
    return ConversationHandler.END

async def cancel_import(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("🚫 Đã hủy upload.")
    return ConversationHandler.END

def get_data_row(user_id, index):
    """Retrieves a specific row of data for the user."""
    if user_id not in user_imports:
        return None
    
    df = user_imports[user_id]['df']
    if df.empty:
        return None
        
    # Cyling behavior: row 0, 1, 2... then loop back to 0
    real_index = index % len(df)
    
    # Return as dict {col_name: value}
    # Convert types to avoid numpy int64 serialization issues with Gemini/JSON
    row_dict = df.iloc[real_index].to_dict()
    clean_dict = {}
    for k, v in row_dict.items():
        if pd.isna(v):
            clean_dict[k] = ""
        else:
            clean_dict[k] = str(v)
            
    return clean_dict

def get_import_handlers():
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(import_upload_start, pattern="^import_upload$")],
        states={
            WAIT_FILE: [MessageHandler(filters.Document.ALL, file_handler)]
        },
        fallbacks=[
            CommandHandler("cancel", cancel_import),
            MessageHandler(filters.COMMAND, global_cancel_command)
        ]
    )
    
    return [
        CommandHandler("import", import_menu),
        conv,
        CallbackQueryHandler(import_clear, pattern="^import_clear$")
    ]
