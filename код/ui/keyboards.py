from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from core.callbacks import SEA_GO, ENTER_PORT, MARKET_OPEN


def main_menu_markup() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("В море", callback_data=SEA_GO),
            InlineKeyboardButton("В порт", callback_data=ENTER_PORT),
        ],
        [
            InlineKeyboardButton("Рынок товаров", callback_data=MARKET_OPEN),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)
