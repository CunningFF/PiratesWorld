# bot.py
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.resolve()))

from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, Defaults
from telegram.request import HTTPXRequest

from core.config import BOT_TOKEN
from core.logging_setup import setup_logging
from core.callbacks import FACTION_PICK_PREFIX

from handlers.faction import start_entry, handle_faction_pick
from handlers.menu import on_menu_click
from handlers.ping import ping
from handlers.dev import dev_reset  # <-- новая команда


# --- Глобальный обработчик ошибок ---
async def on_error(update, context):
    uid = getattr(getattr(update, "effective_user", None), "id", None)
    cid = getattr(getattr(update, "effective_chat", None), "id", None)
    data = None
    try:
        cq = getattr(update, "callback_query", None)
        if cq:
            data = getattr(cq, "data", None)
    except Exception:
        pass

    context.application.logger.exception(
        "Ошибка в обработчике | user_id=%s | chat_id=%s | callback_data=%s",
        uid, cid, data, exc_info=context.error
    )

    try:
        if update and update.effective_chat:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="Сильная волна накрыла палубу. Уже чищу — попробуйте ещё раз."
            )
    except Exception:
        pass


def main():
    logger = setup_logging()
    logger.info("Бот запускается…")

    request = HTTPXRequest(
        connect_timeout=20.0,
        read_timeout=40.0,
        write_timeout=40.0,
        pool_timeout=20.0,
    )

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .request(request)
        .defaults(Defaults(parse_mode=ParseMode.HTML))
        .build()
    )

    app.add_error_handler(on_error)

    # Команды
    app.add_handler(CommandHandler("start", start_entry))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("devreset", dev_reset))  # <-- приватная команда для тебя

    # Callback-и
    app.add_handler(CallbackQueryHandler(handle_faction_pick, pattern=f"^{FACTION_PICK_PREFIX}"))
    app.add_handler(CallbackQueryHandler(on_menu_click))

    app.run_polling()


if __name__ == "__main__":
    main()
