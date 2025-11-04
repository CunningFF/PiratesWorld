from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict
from .world import normalize_city_key

DATA_DIR = Path("data") / "worlds"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _world_path(user_id: int) -> Path:
    return DATA_DIR / f"{user_id}.json"


def load_world(user_id: int) -> Dict[str, Any]:
    """Загружает состояние мира пользователя из JSON. Нормализует ключ города."""
    path = _world_path(user_id)
    if not path.exists():
        return default_world(user_id)
    try:
        with path.open("r", encoding="utf-8") as f:
            world = json.load(f)
        # Нормализуем ключ города (миграция старых сейвов)
        try:
            loc = world.get("location", {})
            city = loc.get("city")
            norm = normalize_city_key(city)
            if norm != city:
                loc["city"] = norm
                world["location"] = loc
        except Exception:
            pass
        return world
    except Exception:
        return default_world(user_id)


def save_world(user_id: int, world: Dict[str, Any]) -> None:
    """Сохраняет состояние мира в JSON."""
    path = _world_path(user_id)
    with path.open("w", encoding="utf-8") as f:
        json.dump(world, f, ensure_ascii=False, indent=2)


def default_world(user_id: int | None = None) -> Dict[str, Any]:
    """Базовое состояние нового мира для пользователя."""
    return {
        "player": {
            "gold": 150,
            "ship_name": "Le Petit Corsaire",
            "cargo": {"capacity": 100, "used": 0},
            "inventory": [],
        },
        "location": {
            "city": "marseille",
        },
        "player_state": {
            "location": "city",  # city | port | ship | hold | market
            "tod": "",            # morning | day | night (рассчитывается на лету)
        },
        "time": {
            "day": 1,
        },
        "flags": {
            "tutorial_seen": False,
        },
        "markets": {},
        "ui_state": {},
    }
