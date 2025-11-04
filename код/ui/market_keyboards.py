from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from core.trade.catalogs import GOODS
from core.callbacks import MARKET_OPEN, MARKET_BUY_LIST, MARKET_SELL_LIST, BACK_MAIN_MENU


def root_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Купить", callback_data=MARKET_BUY_LIST)],
        [InlineKeyboardButton("Продать", callback_data=MARKET_SELL_LIST)],
        [InlineKeyboardButton("↩ Назад", callback_data=BACK_MAIN_MENU)],
    ])


def list_kb(offers, mode: str) -> InlineKeyboardMarkup:
    rows = []
    # offers может быть dict либо последовательность (gk, offer)
    items = offers.items() if hasattr(offers, "items") else offers
    for gk, offer in items:
        title = GOODS[gk]["title"]
        price = int(round(offer["price"])) if isinstance(offer, dict) else int(round(getattr(offer, "price", 0)))
        stock = offer["stock"] if isinstance(offer, dict) else getattr(offer, "stock", 0)
        # Фильтр: показывать только товары с количеством > 0
        if mode == 'buy' and stock <= 0:
            continue
        if mode == 'sell' and stock <= 0:
            continue
        label = f"{title} • {price}/шт" + (f" • {stock}" if mode == 'buy' else "")
        rows.append([InlineKeyboardButton(label, callback_data=f"MARKET_GOOD:{gk}")])
    rows.append([InlineKeyboardButton("↩ Назад", callback_data=MARKET_OPEN)])
    return InlineKeyboardMarkup(rows)


def inv_list_kb(inventory) -> InlineKeyboardMarkup:
    rows = []
    # Фильтруем нулевые позиции
    inventory = [it for it in (inventory or []) if it.get("qty", 0) > 0]
    if not inventory:
        rows.append([InlineKeyboardButton("Трюм пуст", callback_data="MARKET_SELL_LIST")])
    else:
        for it in inventory:
            title = GOODS[it["good_key"]]["title"]
            label = f"{title} • {it['qty']} шт"
            rows.append([InlineKeyboardButton(label, callback_data=f"MARKET_GOOD:{it['good_key']}")])
    rows.append([InlineKeyboardButton("↩ Назад", callback_data=MARKET_OPEN)])
    return InlineKeyboardMarkup(rows)


def qty_kb(good_key: str, mode: str) -> InlineKeyboardMarkup:
    if mode == "buy":
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("+1",  callback_data=f"MARKET_QTY_BUY:{good_key}:1"),
             InlineKeyboardButton("+5",  callback_data=f"MARKET_QTY_BUY:{good_key}:5"),
             InlineKeyboardButton("+10", callback_data=f"MARKET_QTY_BUY:{good_key}:10"),
             InlineKeyboardButton("Max", callback_data=f"MARKET_QTY_BUY:{good_key}:MAX")],
            [InlineKeyboardButton("Купить", callback_data=f"MARKET_CONFIRM_BUY:{good_key}:CONF"),
             InlineKeyboardButton("↩ Список", callback_data="MARKET_BUY_LIST")]
        ])
    else:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("-1",  callback_data=f"MARKET_QTY_SELL:{good_key}:1"),
             InlineKeyboardButton("-5",  callback_data=f"MARKET_QTY_SELL:{good_key}:5"),
             InlineKeyboardButton("-10", callback_data=f"MARKET_QTY_SELL:{good_key}:10"),
             InlineKeyboardButton("Всё", callback_data=f"MARKET_QTY_SELL:{good_key}:ALL")],
            [InlineKeyboardButton("Продать", callback_data=f"MARKET_CONFIRM_SELL:{good_key}:CONF"),
             InlineKeyboardButton("↩ Список", callback_data="MARKET_SELL_LIST")]
        ])
