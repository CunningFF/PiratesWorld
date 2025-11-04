from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import logging

from core.world import get_faction_info
from handlers.menu import show_main_menu
from handlers.utils import resend_last

logger = logging.getLogger("pirate_bot")


def _faction_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Французское королевство — старт в Марселе", callback_data="faction_pick:france")],
        [InlineKeyboardButton("Греческие полисы — старт на Родосе", callback_data="faction_pick:greece")],
        [InlineKeyboardButton("Османская империя — старт в Стамбуле", callback_data="faction_pick:ottoman")],
    ])


# /start: первый вход пользователя — выбор фракции и стартового города
async def start_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Если у пользователя есть последнее сообщение бота, просто продублируем его
    if await resend_last(update, context):
        logger.info("Повторный /start у уже активного пользователя")
        return

    text = (
        "<b>Добро пожаловать в PiratesWorld</b>\n\n"
        "Выберите исходную фракцию (это влияет на стартовый город и небольшие бонусы):\n\n"
        "• Французское королевство — Марсель\n"
        "• Греческие полисы — Родос\n"
        "• Османская империя — Стамбул"
    )
    await update.message.reply_text(text, reply_markup=_faction_keyboard())
    logger.info("Показан выбор фракции")


# Обработка выбора фракции: ставим стартовый город и открываем меню
async def handle_faction_pick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, key = q.data.split(":", 1)
    info = get_faction_info(key)

    context.user_data["city"] = info["start_city"]

    await show_main_menu(update, context)
    logger.info("Стартовый город установлен: %s (фракция: %s)", info["start_city"], key)

