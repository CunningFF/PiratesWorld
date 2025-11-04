# core/callbacks.py
"""
Единые callback-константы для кнопок.
Используются в кнопках и обработчиках, чтобы избежать опечаток.
"""

# Главное меню
SEA_GO = "sea_go"
ENTER_PORT = "enter_port"
MARKET_OPEN = "MARKET_OPEN"

# Выбор стартовой локации
FACTION_PICK_PREFIX = "faction_pick:"

# Торговля (market)
MARKET_BUY_LIST = "MARKET_BUY_LIST"
MARKET_SELL_LIST = "MARKET_SELL_LIST"
MARKET_GOOD = "MARKET_GOOD"               # MARKET_GOOD:<good>
MARKET_QTY_BUY = "MARKET_QTY_BUY"         # MARKET_QTY_BUY:<good>:<delta>
MARKET_QTY_SELL = "MARKET_QTY_SELL"       # MARKET_QTY_SELL:<good>:<delta>
MARKET_CONFIRM_BUY = "MARKET_CONFIRM_BUY" # MARKET_CONFIRM_BUY:<good>:<qty|CONF>
MARKET_CONFIRM_SELL = "MARKET_CONFIRM_SELL" # MARKET_CONFIRM_SELL:<good>:<qty|CONF>

# Навигация
BACK_MAIN_MENU = "BACK_MAIN_MENU"
PORT_MENU_OPEN = "PORT_MENU_OPEN"
SHIP_MENU_OPEN = "SHIP_MENU_OPEN"
HOLD_OPEN = "HOLD_OPEN"
