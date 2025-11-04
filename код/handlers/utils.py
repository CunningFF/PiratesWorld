# handlers/utils.py
import asyncio
from telegram import Update, InlineKeyboardMarkup
from telegram.ext import ContextTypes

_LAST_BOT_KEY = "_last_bot_message"  # куда кладём последний текст+клавиатуру
SEND_DELAY_SEC = 0.25  # лёгкая пауза перед ответом (0.0 чтобы отключить)


def _normalize_text(text: str) -> str:
    """
    Аккуратно форматируем вывод:
    - .strip() убирает случайные пробелы по краям
    - добавляем невидимый символ \u2060 в конце, чтобы Telegram не склеивал
      идентичные тексты и не съедал финальный перевод строки.
    """
    text = (text or "").strip()
    return text + "\n\u2060"


async def send_fresh(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> None:
    """
    Унифицированная отправка:
    - если пришли из callback: глушим кнопки у предыдущего сообщения и шлём НОВОЕ сообщение;
    - если пришли из /start или другой команды: просто шлём новое сообщение.
    Дополнительно:
    - лёгкая задержка для 'живости' интерфейса;
    - нормализуем текст;
    - сохраняем последний экран (text + reply_markup) для повторного /start.
    """
    # кинематографичная пауза (можно поставить 0.0, если не нужна)
    if SEND_DELAY_SEC > 0:
        await asyncio.sleep(SEND_DELAY_SEC)

    norm_text = _normalize_text(text)

    if update.callback_query:
        q = update.callback_query
        await q.answer()
        # глушим старые кнопки; если сообщение уже без клавиатуры — спокойно игнорим
        try:
            await q.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        await q.message.chat.send_message(norm_text, reply_markup=reply_markup)
    else:
        await update.message.reply_text(norm_text, reply_markup=reply_markup)

    # Сохраняем «последний экран»
    context.user_data[_LAST_BOT_KEY] = {"text": norm_text, "reply_markup": reply_markup}


async def resend_last(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """
    Повторно отправляет последнее ботовское сообщение (текст + кнопки).
    Возвращает True, если получилось; False, если истории нет.
    """
    data = context.user_data.get(_LAST_BOT_KEY)
    if not data:
        return False

    text = data.get("text", "")
    markup = data.get("reply_markup")
    if update.callback_query:
        q = update.callback_query
        await q.answer()
        await q.message.chat.send_message(text, reply_markup=markup)
    else:
        await update.message.reply_text(text, reply_markup=markup)
    return True
