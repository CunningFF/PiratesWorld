# handlers/faction.py
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import logging

from core.world import get_faction_info
from handlers.menu import show_main_menu
from handlers.utils import resend_last

logger = logging.getLogger("pirate_bot")


def _faction_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Французская Корона — Марсель", callback_data="faction_pick:france")],
        [InlineKeyboardButton("Греческий Союз Полисов — Родос", callback_data="faction_pick:greece")],
        [InlineKeyboardButton("Османская Порта — Смирна",      callback_data="faction_pick:ottoman")],
    ])


# /start: если уже играем — повторяем последний экран, иначе — выбор старта
async def start_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Если уже что-то показывали ранее — просто дублируем «как было»
    if await resend_last(update, context):
        logger.info("Повторный /start — продублирован последний экран")
        return

    # Первый запуск: выбор стартовой локации (НЕ привязка к фракции)
    text = (
        "<b>Выбор начала пути</b>\n\n"
        "Где начнёте своё плавание? (это не клятва верности — только стартовая локация)\n\n"
        "• Французская Корона — старт в Марселе\n"
        "• Греческий Союз Полисов — старт на Родосе\n"
        "• Османская Порта — старт в Смирне"
    )
    await update.message.reply_text(text, reply_markup=_faction_keyboard())
    logger.info("Показан выбор стартовой локации")


# обработка выбора старта: просто сохраняем город и показываем меню (не удаляя экран выбора)
async def handle_faction_pick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    _, key = q.data.split(":", 1)
    info = get_faction_info(key)

    # сохраняем только стартовый город — это точка появления, не лояльность
    context.user_data["city"] = info["start_city"]

    # показываем описание города и меню как новое сообщение
    await show_main_menu(update, context)
    logger.info("Старт из города: %s (вариант выбора: %s)", info["start_city"], key)
