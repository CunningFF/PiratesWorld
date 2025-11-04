from dataclasses import dataclass, field
from typing import Dict


@dataclass
class GoodOffer:
    price: float
    stock: int
    trend: float  # -0.25..+0.25


@dataclass
class MarketState:
    port_key: str
    offers: Dict[str, GoodOffer] = field(default_factory=dict)
    last_update_ts: int = 0  # UTC epoch


@dataclass
class InventoryItem:
    good_key: str
    qty: int
    avg_cost: float


@dataclass
class Cargo:
    capacity: int
    used: int

