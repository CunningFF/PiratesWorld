# handlers/menu.py
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import logging

from core.world import get_city_description
from core.callbacks import SEA_GO, ENTER_PORT, MARKET_OPEN
from handlers.utils import send_fresh

logger = logging.getLogger("pirate_bot")


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Главное меню города с обновлёнными эмодзи:
    🌊 — В море
    ⛵️ — В порт
    🪙 — На рыночную площадь
    """
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌊 В море", callback_data=SEA_GO)],
        [InlineKeyboardButton("⛵️ В порт", callback_data=ENTER_PORT)],
        [InlineKeyboardButton("🪙 На рыночную площадь", callback_data=MARKET_OPEN)],
    ])


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = context.user_data.get("city", "Марсель")
    description = get_city_description(city)

    text = (
        f"{description}\n\n"
        "Вы только что вышли из гавани и стоите на небольшой улочке. Куда направитесь?"
    )

    await send_fresh(update, context, text, _main_menu_keyboard())
    logger.info("Показано меню города (%s)", city)


async def on_menu_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    city = context.user_data.get("city", "Марсель")

    if data == SEA_GO:
        msg = "Вы выводите судно из гавани. Море спокойно… (заглушка)"
    elif data == ENTER_PORT:
        msg = "Вы в порту. Корабль пришвартован. (заглушка)"
    elif data == MARKET_OPEN:
        msg = "Рыночная площадь шумит и торгуется. (заглушка)"
    else:
        msg = "Команда ждёт указаний."

    await send_fresh(update, context, msg, _main_menu_keyboard())
    logger.info("Клик: %s (город: %s)", data, city)
