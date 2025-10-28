from telegram import Update
from telegram.ext import ContextTypes
import logging

logger = logging.getLogger("pirate_bot")

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🏴‍☠️ Бот в строю!")
    user = update.effective_user.id if update.effective_user else "?"
    logger.info("Получен пинг от user=%s", user)
