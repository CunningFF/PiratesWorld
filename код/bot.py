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
from handlers.menu import on_menu_click, show_main_menu
from handlers.ping import ping
from handlers.dev import dev_reset
from handlers import market as market_handlers


# Единый перехват ошибок: логируем и сообщаем пользователю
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
                text="Произошла ошибка, мы уже разбираемся. Попробуйте ещё раз или отправьте /start."
            )
    except Exception:
        pass


def main():
    logger = setup_logging()
    logger.info("Запуск бота PiratesWorld")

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
    app.add_handler(CommandHandler("devreset", dev_reset))

    # Callback-и
    app.add_handler(CallbackQueryHandler(handle_faction_pick, pattern=f"^{FACTION_PICK_PREFIX}"))
    app.add_handler(CallbackQueryHandler(on_menu_click, pattern=r"^(?!MARKET_)"))

    # Market callbacks
    app.add_handler(CallbackQueryHandler(market_handlers.open_market, pattern=r"^MARKET_OPEN$"))
    app.add_handler(CallbackQueryHandler(market_handlers.show_buy_list, pattern=r"^MARKET_BUY_LIST$"))
    app.add_handler(CallbackQueryHandler(market_handlers.show_sell_list, pattern=r"^MARKET_SELL_LIST$"))
    app.add_handler(CallbackQueryHandler(market_handlers.show_good_card, pattern=r"^MARKET_GOOD:"))
    app.add_handler(CallbackQueryHandler(market_handlers.adjust_qty_buy, pattern=r"^MARKET_QTY_BUY:"))
    app.add_handler(CallbackQueryHandler(market_handlers.adjust_qty_sell, pattern=r"^MARKET_QTY_SELL:"))
    app.add_handler(CallbackQueryHandler(market_handlers.confirm_buy, pattern=r"^MARKET_CONFIRM_BUY:"))
    app.add_handler(CallbackQueryHandler(market_handlers.confirm_sell, pattern=r"^MARKET_CONFIRM_SELL:"))
    # Назад в главный экран города
    app.add_handler(CallbackQueryHandler(show_main_menu, pattern=r"^BACK_MAIN_MENU$"))

    app.run_polling()


if __name__ == "__main__":
    main()
