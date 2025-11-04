# handlers/menu.py
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import logging

from core.world import get_city_description
from core.callbacks import SEA_GO, ENTER_PORT, MARKET_OPEN
from handlers.market import open_market
from handlers.utils import send_fresh

logger = logging.getLogger("pirate_bot")


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Меню действий в текущем городе с кнопками:
    Выйти в море, Войти в порт, Открыть рынок товаров
    """
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("В море", callback_data=SEA_GO)],
        [InlineKeyboardButton("В порт", callback_data=ENTER_PORT)],
        [InlineKeyboardButton("Рынок товаров", callback_data=MARKET_OPEN)],
    ])


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = context.user_data.get("city", "marseille")
    description = get_city_description(city)

    text = (
        f"{description}\n\n"
        "Здесь вы можете выбрать направление действий — выйти в море,"
        " зайти в порт или открыть рынок. Куда держим курс?"
    )

    await send_fresh(update, context, text, _main_menu_keyboard())
    logger.info("Показано главное меню (%s)", city)


async def on_menu_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    city = context.user_data.get("city", "marseille")

    if data == SEA_GO:
        msg = "Выход в открытое море. Навигация в разработке (заглушка)."
    elif data == ENTER_PORT:
        msg = "Вы входите в порт. Портовые активности в разработке (заглушка)."
    elif data == MARKET_OPEN:
        # Переход в модуль рынка
        await open_market(update, context)
        logger.info("Открыт рынок (город: %s)", city)
        return
    else:
        msg = "Неизвестная команда меню."

    await send_fresh(update, context, msg, _main_menu_keyboard())
    logger.info("Клик в меню: %s (город: %s)", data, city)
