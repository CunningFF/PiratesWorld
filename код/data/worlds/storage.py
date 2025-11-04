from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict

DATA_DIR = Path("data") / "worlds"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def _world_path(user_id: int) -> Path:
    return DATA_DIR / f"{user_id}.json"

def load_world(user_id: int) -> Dict[str, Any]:
    """
    Загружает мир игрока из JSON.
    Если файла нет — возвращает дефолтное состояние мира.
    """
    path = _world_path(user_id)
    if not path.exists():
        return default_world()
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # если файл битый — начнём заново (чтобы не падать)
        return default_world()

def save_world(user_id: int, world: Dict[str, Any]) -> None:
    """
    Сохраняет мир игрока в JSON (красиво форматирует).
    """
    path = _world_path(user_id)
    with path.open("w", encoding="utf-8") as f:
        json.dump(world, f, ensure_ascii=False, indent=2)

def default_world() -> Dict[str, Any]:
    """
    Базовое состояние одиночного мира.
    Позже расширим (корабль, экипаж, товары, репутация и т.д.).
    """
    return {
        "player": {
            "gold": 100,           # стартовое золото
            "ship_name": "Ласточка",
        },
        "location": {
            "city": "Марсель",     # текущий порт
        },
        "time": {
            "day": 1,
        },
        "flags": {
            "tutorial_seen": False,
        },
    }
