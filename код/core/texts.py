from __future__ import annotations
from pathlib import Path
import random
from datetime import datetime, timezone
import yaml
from .trade.timeutil import MSK


_CACHE = None


def _load_textbank() -> dict:
    global _CACHE
    if _CACHE is None:
        path = Path(__file__).resolve().parents[2] / "assets" / "textbank.ru.yaml"
        with path.open("r", encoding="utf-8") as f:
            _CACHE = yaml.safe_load(f) or {}
    return _CACHE


def city_card(city_key: str) -> str:
    tb = _load_textbank()
    c = tb.get("cities", {}).get(city_key, {})
    name = c.get("name", city_key.title())
    faction = c.get("faction", "")
    desc = c.get("desc", "")
    # Время по МСК
    now_msk = datetime.now(tz=timezone.utc).astimezone(MSK)
    time_line = f"<i>{now_msk.strftime('%Y-%m-%d %H:%M')} МСК</i>"
    parts = [f"<b>{name}</b>", faction, desc.strip(), time_line]
    return "\n\n".join(p for p in parts if p)


def port_intro(city_key: str) -> str:
    tb = _load_textbank()
    pv = tb.get("port_view", {}).get(city_key, {})
    tod = time_of_day()
    return pv.get(tod, "") or pv.get("day", "")


def market_intro() -> str:
    tb = _load_textbank()
    arr = tb.get("ui", {}).get("messages", {}).get("market_intros", [])
    return random.choice(arr) if arr else "Рынок оживлён."


def ui_button(key: str, default: str) -> str:
    tb = _load_textbank()
    return tb.get("ui", {}).get("buttons", {}).get(key, default)


def ui_message(key: str, default: str) -> str:
    tb = _load_textbank()
    return tb.get("ui", {}).get("messages", {}).get(key, default)


def time_of_day() -> str:
    now_msk = datetime.now(tz=timezone.utc).astimezone(MSK)
    h = now_msk.hour
    if 5 <= h < 11:
        return "morning"
    if 11 <= h < 20:
        return "day"
    return "night"

