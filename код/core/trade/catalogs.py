# Catalogs and constants for trading

PORTS = {
  "marseille": {"title": "Марсель",  "faction": "fr", "traits": ["вино", "низкая_пошлина"]},
  "istanbul":  {"title": "Стамбул",  "faction": "ot", "traits": ["пряности", "высокая_пошлина"]},
  "rhodes":    {"title": "Родос",    "faction": "gr", "traits": ["оливы", "ремесло"]},
}

GOODS = {
  "wine":    {"title": "Вино",              "unit": "бочка",   "base_price": 55,  "volume": 2, "perishable": False},
  "textile": {"title": "Текстиль",          "unit": "тюк",     "base_price": 90,  "volume": 1, "perishable": False},
  "spice":   {"title": "Пряности",          "unit": "мешок",   "base_price": 130, "volume": 1, "perishable": False},
  "silk":    {"title": "Шёлк",              "unit": "тюк",     "base_price": 220, "volume": 1, "perishable": False},
  "olive":   {"title": "Оливковое масло",   "unit": "амфора",  "base_price": 80,  "volume": 2, "perishable": False},
  "marble":  {"title": "Мрамор",            "unit": "плита",   "base_price": 140, "volume": 3, "perishable": False},
  "grain":   {"title": "Зерно",             "unit": "мешок",   "base_price": 28,  "volume": 1, "perishable": False},
  "iron":    {"title": "Железо",            "unit": "слиток",  "base_price": 85,  "volume": 1, "perishable": False},
  "wood":    {"title": "Древесина",         "unit": "пучок",   "base_price": 35,  "volume": 2, "perishable": False},
  "salt":    {"title": "Соль",              "unit": "мешок",   "base_price": 22,  "volume": 1, "perishable": False},
  "fish":    {"title": "Рыба",              "unit": "корзина", "base_price": 26,  "volume": 1, "perishable": False},
  "tools":   {"title": "Инструменты",       "unit": "ящик",    "base_price": 110, "volume": 1, "perishable": False},
}

GRAPH = {
  "marseille": [{"dst": "istanbul"}, {"dst": "rhodes"}],
  "istanbul":  [{"dst": "marseille"}, {"dst": "rhodes"}],
  "rhodes":    [{"dst": "marseille"}, {"dst": "istanbul"}],
}

FACTION_TAX = {"fr": 0.05, "ot": 0.08, "gr": 0.06}
MARKET_RESET_HOUR_MSK = 3
PRICE_DRIFT_DAY = (0.02, 0.05)   # ±2..5% к base_price раз в сутки
BASE_STOCK_MAJOR = (40, 70)      # проценты от нормы
BASE_STOCK_OTHER = (15, 35)
SLIP_ALPHA = 0.25                # чувствительность цены к объёму

