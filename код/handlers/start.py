from telegram import Update
from telegram.ext import ContextTypes
from ui.keyboards import main_menu_markup
from core.storage import load_world, save_world

def _uid(update: Update) -> int:
    return update.effective_user.id if update.effective_user else 0

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = _uid(update)

    # 1) загружаем или создаём мир
    world = load_world(user_id)

    # 2) на будущее: если тут нужен первый запуск — можно пометить флаг
    if not world["flags"].get("tutorial_seen", False):
        world["flags"]["tutorial_seen"] = True
        save_world(user_id, world)

    # 3) берём город из сейва
    city = world["location"]["city"]

    text = (
        "⚓ Капитан, добро пожаловать на борт!\n"
        f"Корабль пришвартован в гавани {city}. Команда ждёт ваших указаний!"
    )
    await update.message.reply_text(text, reply_markup=main_menu_markup())
