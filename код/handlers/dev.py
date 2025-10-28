# handlers/dev.py
from telegram import Update
from telegram.ext import ContextTypes
from core.config import DEV_USER_ID

# Чистим сессию и кидаем игрока на стартовый выбор — ТОЛЬКО для разработчика
async def dev_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id if update.effective_user else None
    if DEV_USER_ID is None or uid != DEV_USER_ID:
        # молча игнорим или выдаём мягкий ответ
        await update.message.reply_text("Команда недоступна.")
        return

    context.user_data.clear()
    await update.message.reply_text("Сессия очищена. Жмите /start для нового начала.")
