from typing import Dict

# Фракции и стартовые города (нормализованные ключи городов)
FACTIONS: Dict[str, dict] = {
    "france": {
        "title": "Французское королевство",
        "start_city": "marseille",
    },
    "greece": {
        "title": "Греческие города-государства",
        "start_city": "athens",
    },
    "ottoman": {
        "title": "Османская империя",
        "start_city": "istanbul",
    },
}

# Описания городов по ключу
CITY_DESCRIPTIONS: Dict[str, str] = {
    "marseille": (
        "🏴‍☠️ <b>Марсель</b>\n\n"
        "Крупный средиземноморский порт с оживлённой набережной, где сходятся"
        " торговцы вином, тканями и специями. Рядом верфи и склады, а в бухте —"
        " бесчисленные паруса. Хорошее место начать торговлю и присмотреться к"
        " ценам на ром и зерно."
    ),
    "athens": (
        "🏛️ <b>Афины</b>\n\n"
        "Город холмов и рынков. Здесь торгуют оливковым маслом, мрамором и"
        " редкими древностями. В сезон в гавани тесно от судов, а спрос на"
        " ткани и железо растёт. Путь сюда безопасен, но сборы строже."
    ),
    "istanbul": (
        "🕌 <b>Стамбул</b>\n\n"
        "Перекрёсток империй и специй. Базары полны шёлка и пряностей, но"
        " портовые пошлины высоки. За удачную сделку можно выручить состояние,"
        " особенно на специях и железе. Риск в проливах выше обычного."
    ),
    "rhodes": (
        "🗿 <b>Родос</b>\n\n"
        "Остров ремесленников и оливковых рощ. Здесь ценят масло и камень,"
        " а мастера славятся работой по мрамору. Торговля спокойная,"
        " но выгодные партии масла и мрамора уходят быстро."
    ),
}

# Поддержка старых/битых ключей городов (для миграции сейвов)
LEGACY_CITY_ALIASES: Dict[str, str] = {
    # Варианты «кракозябр» из старых файлов/значений по умолчанию
    "�?���?�?��>�?": "marseille",
    "���ᥫ�": "marseille",
    "�����": "athens",
    "���ୠ": "istanbul",
}


def normalize_city_key(city: str) -> str:
    """Возвращает канонический ключ города, учитывая легаси-алиасы."""
    if not city:
        return "marseille"
    if city in CITY_DESCRIPTIONS:
        return city
    return LEGACY_CITY_ALIASES.get(city, city)


def get_faction_info(key: str) -> dict:
    """Достаёт {'title','start_city'} по ключу фракции, иначе ValueError."""
    if key not in FACTIONS:
        raise ValueError(f"Unknown faction key: {key}")
    return FACTIONS[key]


def get_city_description(city: str) -> str:
    """Возвращает размеченное описание города по ключу или алиасу."""
    key = normalize_city_key(city)
    if key in CITY_DESCRIPTIONS:
        return CITY_DESCRIPTIONS[key]
    return f"<b>{city}</b>\n\nОписание пока недоступно..."

