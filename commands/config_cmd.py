# -----------------------------------------------------------------------------
# Copyright (c) 2025 tanbaycu. All rights reserved.
# Licensed under the MIT License. See LICENSE file for details.
# -----------------------------------------------------------------------------

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup

from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler

# Config Keys
CONFIG_DELAY = "delay"
CONFIG_MODEL = "model"     # flash | pro
CONFIG_CREATIVITY = "creativity" # high | medium | low

# Defaults
DEFAULT_CONFIG = {
    CONFIG_DELAY: 2, # seconds
    CONFIG_MODEL: "gemini-2.0-flash",
    CONFIG_CREATIVITY: "medium"
}

# InMemory Config Store
# {user_id: {...}}
user_configs = {}

def get_user_config(user_id):
    if user_id not in user_configs:
        user_configs[user_id] = DEFAULT_CONFIG.copy()
    return user_configs[user_id]

async def config_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    cfg = get_user_config(user.id)
    
    # Text for current settings
    delay_txt = f"{cfg[CONFIG_DELAY]}s"
    model_txt = "Flash ⚡" if "flash" in cfg[CONFIG_MODEL] else "Pro 🧠"
    creat_txt = cfg[CONFIG_CREATIVITY].capitalize()
    
    text = (
        "⚙️ *CÀI ĐẶT BOT*\n\n"
        f"⏱️ **Tốc độ:** `{delay_txt}`\n"
        f"🧠 **AI Model:** `{model_txt}`\n"
        f"🎨 **Sáng tạo:** `{creat_txt}`\n\n"
        "👇 *Thay đổi bên dưới:*"
    )
    
    # Menu
    keyboard = [
        [
            InlineKeyboardButton("⏱️ Chỉnh Delay", callback_data="cfg_delay_menu"),
            InlineKeyboardButton("🧠 Đổi Model", callback_data="cfg_model_swap")
        ],
        [InlineKeyboardButton("🎨 Độ sáng tạo", callback_data="cfg_creat_cycle")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def config_actions(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    cfg = get_user_config(user_id)
    data = query.data
    
    if data == "cfg_model_swap":
        # Toggle model
        if "flash" in cfg[CONFIG_MODEL]:
            cfg[CONFIG_MODEL] = "gemini-pro"
        else:
            cfg[CONFIG_MODEL] = "gemini-2.0-flash"
        await config_menu(update, context)
        
    elif data == "cfg_creat_cycle":
        # Cycle low -> medium -> high
        cycle = {"low": "medium", "medium": "high", "high": "low"}
        cfg[CONFIG_CREATIVITY] = cycle.get(cfg[CONFIG_CREATIVITY], "medium")
        await config_menu(update, context)

    elif data == "cfg_delay_menu":
        # Submenu for delay
        keyboard = [
            [
                InlineKeyboardButton("🚀 1s (Nhanh)", callback_data="cfg_set_delay_1"),
                InlineKeyboardButton("🐢 3s (An toàn)", callback_data="cfg_set_delay_3"),
            ],
            [
                InlineKeyboardButton("☕ 5s (Chill)", callback_data="cfg_set_delay_5"),
                InlineKeyboardButton("🔙 Quay lại", callback_data="cfg_main"),
            ]
        ]
        await query.message.edit_text("⏱️ *Chọn thời gian nghỉ giữa các lần điền:*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
        
    elif data.startswith("cfg_set_delay_"):
        val = int(data.split("_")[-1])
        cfg[CONFIG_DELAY] = val
        await config_menu(update, context)
        
    elif data == "cfg_main":
        await config_menu(update, context)

def get_config_handlers():
    return [
        CommandHandler("config", config_menu),
        CallbackQueryHandler(config_actions, pattern="^cfg_")
    ]
