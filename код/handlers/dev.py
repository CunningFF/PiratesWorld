from telegram import Update
from telegram.ext import ContextTypes
from core.config import DEV_USER_ID

# Служебная команда для разработчика: очистка user_data и сброс прогресса
async def dev_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id if update.effective_user else None
    if DEV_USER_ID is None or uid != DEV_USER_ID:
        await update.message.reply_text("Недостаточно прав для выполнения команды.")
        return

    context.user_data.clear()
    await update.message.reply_text("Данные сброшены. Отправьте /start для нового начала.")

