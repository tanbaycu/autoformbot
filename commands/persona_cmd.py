# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler, ConversationHandler, MessageHandler, filters

# States for Persona Conversation
SET_NAME, SET_EMAIL, SET_PHONE = range(3)

# Callback Data
PERSONA_TOGGLE = "persona_toggle"
PERSONA_SET_NAME = "persona_set_name"
PERSONA_SET_EMAIL = "persona_set_email"
PERSONA_SET_PHONE = "persona_set_phone"
PERSONA_MAIN = "persona_main"

# In-memory storage for persona settings (Global for simplicity, ideally database)
# Structure: {user_id: {"mode": "random"|"fixed", "name": "...", "email": "...", "phone": "..."}}
user_personas = {}

def get_user_persona(user_id):
    if user_id not in user_personas:
        user_personas[user_id] = {
            "mode": "random", # random or fixed
            "name": None,
            "email": None,
            "phone": None
        }
    return user_personas[user_id]

async def persona_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Displays the Persona Configuration Menu."""
    user = update.effective_user
    data = get_user_persona(user.id)
    
    mode_icon = "🎲 Ngẫu nhiên" if data['mode'] == 'random' else "🔒 Cố định"
    name_display = data['name'] if data['name'] else "(Chưa chọn)"
    email_display = data['email'] if data['email'] else "(Chưa chọn)"
    phone_display = data['phone'] if data['phone'] else "(Chưa chọn)"
    
    keyboard = [
        [InlineKeyboardButton(f"Chế độ: {mode_icon}", callback_data=PERSONA_TOGGLE)],
        [InlineKeyboardButton(f"👤 Tên: {name_display}", callback_data=PERSONA_SET_NAME)],
        [InlineKeyboardButton(f"📧 Email: {email_display}", callback_data=PERSONA_SET_EMAIL)],
        [InlineKeyboardButton(f"📱 SĐT: {phone_display}", callback_data=PERSONA_SET_PHONE)],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = (
        "👤 *CẤU HÌNH DANH TÍNH*\n\n"
        "Cài đặt thông tin người điền form.\n"
        "- **Ngẫu nhiên:** Bot tự tạo tên/email ảo khác nhau mỗi lần.\n"
        "- **Cố định:** Bot luôn dùng 1 thông tin duy nhất (phù hợp spam cho 1 người)."
    )
    
    if update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def persona_actions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    data = get_user_persona(user_id)
    
    if query.data == PERSONA_TOGGLE:
        data['mode'] = 'fixed' if data['mode'] == 'random' else 'random'
        await persona_menu(update, context)
        return ConversationHandler.END
        
    elif query.data == PERSONA_SET_NAME:
        await query.message.reply_text("Nhập **Họ và Tên** bạn muốn dùng cố định:", parse_mode="Markdown")
        return SET_NAME
        
    elif query.data == PERSONA_SET_EMAIL:
        await query.message.reply_text("Nhập **Email** bạn muốn dùng cố định:", parse_mode="Markdown")
        return SET_EMAIL
        
    elif query.data == PERSONA_SET_PHONE:
        await query.message.reply_text("Nhập **Số điện thoại** bạn muốn dùng cố định:", parse_mode="Markdown")
        return SET_PHONE
        
    return ConversationHandler.END

async def set_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    user_id = update.effective_user.id
    get_user_persona(user_id)['name'] = text
    await update.message.reply_text(f"✅ Đã lưu tên: **{text}**", parse_mode="Markdown")
    await persona_menu(update, context) # Show menu again
    return ConversationHandler.END

async def set_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    user_id = update.effective_user.id
    get_user_persona(user_id)['email'] = text
    await update.message.reply_text(f"✅ Đã lưu email: **{text}**", parse_mode="Markdown")
    await persona_menu(update, context)
    return ConversationHandler.END

async def set_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text
    user_id = update.effective_user.id
    get_user_persona(user_id)['phone'] = text
    await update.message.reply_text(f"✅ Đã lưu SĐT: **{text}**", parse_mode="Markdown")
    await persona_menu(update, context)
    return ConversationHandler.END

def get_persona_handlers():
    # We use a simple structure where button clicks trigger input states
    # Note: Mixing ConversationHandler with loose Callbacks can be tricky.
    # Here we treat the menu as entry point.
    
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(persona_actions, pattern="^persona_set_")],
        states={
            SET_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_name)],
            SET_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_email)],
            SET_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_phone)],
        },
        fallbacks=[]
    )
    
    return [
        CommandHandler("persona", persona_menu),
        CallbackQueryHandler(persona_actions, pattern="^persona_toggle$"), # Handle toggle separately (no input needed)
        conv # Handle inputs
    ]
