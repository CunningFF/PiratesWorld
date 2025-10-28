from telegram import InlineKeyboardMarkup, InlineKeyboardButton

# Константы callback_data в одном месте
BTN_SEA = "go_sea"
BTN_PORT = "go_port"
BTN_MARKET = "go_market"

def main_menu_markup() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("🌊 В море", callback_data=BTN_SEA),
            InlineKeyboardButton("⚓ В порт", callback_data=BTN_PORT),
        ],
        [
            InlineKeyboardButton("🏛️ На рыночную площадь", callback_data=BTN_MARKET),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)
