# handlers/menu.py
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import logging

from core.texts import city_card, port_intro, ui_button, ui_message
from core.callbacks import SEA_GO, MARKET_OPEN, PORT_MENU_OPEN, SHIP_MENU_OPEN, HOLD_OPEN, BACK_MAIN_MENU
from handlers.market import open_market
from handlers.utils import send_fresh

logger = logging.getLogger("pirate_bot")


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(ui_button("port", "⚓ В порт"), callback_data=PORT_MENU_OPEN)],
        [InlineKeyboardButton(ui_button("market", "Рынок"), callback_data=MARKET_OPEN)],
    ])


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = context.user_data.get("city", "marseille")
    text = city_card(city)
    await send_fresh(update, context, text, _main_menu_keyboard())
    logger.info("Показан экран города (%s)", city)


async def on_menu_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    city = context.user_data.get("city", "marseille")

    if data == SEA_GO:
        msg = "Выход в открытое море. Навигация в разработке (заглушка)."
        await send_fresh(update, context, msg, _ship_menu_keyboard())
        logger.info("Клик в меню: %s (город: %s)", data, city)
        return
    elif data in (PORT_MENU_OPEN,):
        msg = port_intro(city)
        await send_fresh(update, context, msg, _port_menu_keyboard())
        logger.info("Открыт порт (город: %s)", city)
        return
    elif data == SHIP_MENU_OPEN:
        intro = ui_message("ship_intro", "Вы на своём корабле.")
        await send_fresh(update, context, intro, _ship_menu_keyboard())
        logger.info("Открыт корабль (город: %s)", city)
        return
    elif data == HOLD_OPEN:
        from core.storage import load_world
        uid = update.effective_user.id if update.effective_user else 0
        world = load_world(uid)
        inv = [it for it in world.get("player", {}).get("inventory", []) if it.get("qty", 0) > 0]
        if not inv:
            msg = ui_message("hold_empty", "В трюме пусто.")
        else:
            msg = ui_message("hold_with_cargo", "В трюме есть груз.")
        await send_fresh(update, context, msg, _ship_menu_keyboard())
        logger.info("Открыт трюм (город: %s)", city)
        return
    elif data == MARKET_OPEN:
        await open_market(update, context)
        logger.info("Открыт рынок (город: %s)", city)
        return
    elif data == BACK_MAIN_MENU:
        await show_main_menu(update, context)
        return
    else:
        msg = "Неизвестная команда меню."

    await send_fresh(update, context, msg, _main_menu_keyboard())
    logger.info("Клик в меню: %s (город: %s)", data, city)


def _port_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(ui_button("ship", "Корабль"), callback_data=SHIP_MENU_OPEN)],
        [InlineKeyboardButton(ui_button("back", "↩ Назад"), callback_data=BACK_MAIN_MENU)],
    ])


def _ship_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(ui_button("sea", "В море"), callback_data=SEA_GO)],
        [InlineKeyboardButton(ui_button("hold", "Трюм"), callback_data=HOLD_OPEN)],
        [InlineKeyboardButton(ui_button("back", "↩ Назад"), callback_data=PORT_MENU_OPEN)],
    ])

