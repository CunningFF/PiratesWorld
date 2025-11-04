from telegram import Update
from telegram.ext import ContextTypes
from core.callbacks import (
    MARKET_OPEN, MARKET_BUY_LIST, MARKET_SELL_LIST, MARKET_GOOD,
    MARKET_QTY_BUY, MARKET_QTY_SELL, MARKET_CONFIRM_BUY, MARKET_CONFIRM_SELL,
    BACK_MAIN_MENU,
)
from core.trade.catalogs import GOODS, PORTS
from core.trade.service import get_market_view, do_buy, do_sell, ensure_market_state, MAJOR_BY_PORT
from core.world import normalize_city_key
from core.storage import load_world, save_world
from ui.market_keyboards import root_kb, list_kb, qty_kb, inv_list_kb
from core.trade.pricing import tax_for_faction
from handlers.menu import show_main_menu


def _current_port_key(context: ContextTypes.DEFAULT_TYPE) -> str:
    city = context.user_data.get("city", "marseille")
    return normalize_city_key(city)


def _get_world(update: Update) -> tuple[int, dict]:
    uid = update.effective_user.id if update.effective_user else 0
    world = load_world(uid)
    return uid, world


async def open_market(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    ensure_market_state(world, port)
    # Персистентный ui_state в world
    ui_market = world.setdefault("ui_state", {}).setdefault("market", {})
    ui_market.setdefault("mode", "buy")
    ui_market.setdefault("qty", 1)
    text = "Рынок. Выберите действие."
    await update.callback_query.message.chat.send_message(text, reply_markup=root_kb())
    save_world(uid, world)


async def show_buy_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    offers = get_market_view(world, port)
    # Отфильтруем нулевые позиции и отсортируем: сначала основные товары порта
    majors = MAJOR_BY_PORT.get(port, set())
    pairs = [(gk, off) for gk, off in offers.items() if off.get("stock", 0) > 0]
    pairs.sort(key=lambda kv: (0 if kv[0] in majors else 1, kv[0]))
    world.setdefault("ui_state", {}).setdefault("market", {})["mode"] = "buy"
    await update.callback_query.message.chat.send_message("Купить: список товаров", reply_markup=list_kb(pairs, "buy"))
    save_world(uid, world)


async def show_sell_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    world.setdefault("ui_state", {}).setdefault("market", {})["mode"] = "sell"
    inv = [it for it in world.get("player", {}).get("inventory", []) if it.get("qty", 0) > 0]
    await update.callback_query.message.chat.send_message("Продать: ваш трюм", reply_markup=inv_list_kb(inv))
    save_world(uid, world)


async def show_good_card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    q = update.callback_query
    _, good_key = q.data.split(":", 1)
    market = world.setdefault("ui_state", {}).setdefault("market", {})
    mode = market.get("mode", "buy")

    if mode == "buy":
        offers = get_market_view(world, port)
        offer = offers.get(good_key)
        stock = offer.get("stock", 0) if offer else 0
        if stock <= 0:
            await q.message.chat.send_message("В порту нет этого товара")
            await show_buy_list(update, context)
            save_world(uid, world)
            return
        tax_rate = tax_for_faction(PORTS[port]["faction"])
        text = (
            f"Товар: {GOODS[good_key]['title']}\n"
            f"Цена: ~{int(round(offer['price']))} за {GOODS[good_key]['unit']}\n"
            f"Наличие: {stock}\n"
            f"Пошлина: {int(tax_rate*100)}%"
        )
        market["good"] = good_key
        market.setdefault("qty", 1)
        await q.message.chat.send_message(text, reply_markup=qty_kb(good_key, "buy"))
    else:
        inv = [it for it in world.get("player", {}).get("inventory", []) if it.get("qty", 0) > 0]
        have = 0
        for it in inv:
            if it["good_key"] == good_key:
                have = it["qty"]
                break
        if have <= 0:
            await q.message.chat.send_message("В трюме нет этого товара")
            await show_sell_list(update, context)
            save_world(uid, world)
            return
        # Оценка цены/пошлины для 1 шт
        from core.trade.service import quote_sell
        _, unit_subtotal, unit_fees, _ = quote_sell(world, port, good_key, 1)
        approx_unit = int(round(unit_subtotal))
        tax_rate = tax_for_faction(PORTS[port]["faction"])
        text = (
            f"Товар: {GOODS[good_key]['title']}\n"
            f"У вас в трюме: {have} шт\n"
            f"Цена (≈): {approx_unit} за {GOODS[good_key]['unit']}\n"
            f"Пошлина: {int(tax_rate*100)}%"
        )
        market["good"] = good_key
        market["qty"] = min(market.get("qty", 1), have) if have else 0
        await q.message.chat.send_message(text, reply_markup=qty_kb(good_key, "sell"))
    save_world(uid, world)


def _compute_max_buy(world: dict, port: str, good_key: str) -> int:
    player = world["player"]
    offers = get_market_view(world, port)
    stock = offers[good_key]["stock"]
    cap_free = player["cargo"]["capacity"] - player["cargo"]["used"]
    unit_vol = GOODS[good_key]["volume"]
    max_by_volume = cap_free // unit_vol if unit_vol > 0 else stock
    # Greedy increase until affordable
    qty = 0
    step = max(1, min(10, stock // 10 or 1))
    while qty + step <= stock and qty + step <= max_by_volume:
        _, subtotal, fees, err = do_buy_quote_only(world, port, good_key, qty + step)
        if err:
            break
        total = int(round(subtotal + fees))
        if total <= player["gold"]:
            qty += step
        else:
            if step == 1:
                break
            step = max(1, step // 2)
    return qty


def do_buy_quote_only(world: dict, port_key: str, good_key: str, qty: int):
    # Helper to reuse quote without mutating world
    from core.trade.service import quote_buy
    return quote_buy(world, port_key, good_key, qty)


async def adjust_qty_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    q = update.callback_query
    _, good_key, delta = q.data.split(":", 2)
    market = world.setdefault("ui_state", {}).setdefault("market", {})
    qty = market.get("qty", 1)
    if delta == "MAX":
        qty = _compute_max_buy(world, port, good_key)
    else:
        try:
            qty += int(delta)
        except Exception:
            pass
    if qty < 1:
        qty = 1
    market["qty"] = qty
    await show_good_card(update, context)
    save_world(uid, world)


async def adjust_qty_sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    q = update.callback_query
    _, good_key, delta = q.data.split(":", 2)
    market = world.setdefault("ui_state", {}).setdefault("market", {})
    qty = market.get("qty", 0)
    try:
        qty -= int(delta)  # кнопки -1/-5/-10 передают положительное число
    except Exception:
        if delta == "ALL":
            # весь доступный qty
            have = 0
            for it in world.get("player", {}).get("inventory", []):
                if it["good_key"] == good_key:
                    have = it["qty"]
                    break
            qty = have
    if qty < 0:
        qty = 0
    market["qty"] = qty
    await show_good_card(update, context)
    save_world(uid, world)


async def confirm_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    q = update.callback_query
    _, good_key, tail = q.data.split(":", 2)
    market = context.user_data.setdefault("ui_state", {}).setdefault("market", {})
    if tail != "CONF":
        try:
            market["qty"] = int(tail)
        except Exception:
            pass
    qty = int(market.get("qty", 0))
    if qty <= 0:
        await q.message.chat.send_message("Количество должно быть > 0")
        return
    err, total, fees, unit = do_buy(world, port, good_key, qty)
    if err:
        await q.message.chat.send_message(err)
        return
    title = GOODS[good_key]["title"]
    gold = world["player"]["gold"]
    await q.message.chat.send_message(
        f"Куплено {qty} × {title} за {total} (включая пошлины {fees}). Баланс: {gold}")
    save_world(uid, world)


async def confirm_sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid, world = _get_world(update)
    port = _current_port_key(context)
    q = update.callback_query
    _, good_key, tail = q.data.split(":", 2)
    market = context.user_data.setdefault("ui_state", {}).setdefault("market", {})
    if tail != "CONF":
        try:
            market["qty"] = int(tail)
        except Exception:
            pass
    qty = int(market.get("qty", 0))
    if qty <= 0:
        await q.message.chat.send_message("Количество должно быть > 0")
        return
    err, total, fees, unit = do_sell(world, port, good_key, qty)
    if err:
        await q.message.chat.send_message(err)
        return
    title = GOODS[good_key]["title"]
    gold = world["player"]["gold"]
    await q.message.chat.send_message(
        f"Продано {qty} × {title} за {total} (после пошлин {fees}). Баланс: {gold}")
    save_world(uid, world)


async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Просто показать главное меню
    await show_main_menu(update, context)
