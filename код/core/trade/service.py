from typing import Dict, Tuple, Optional
from .catalogs import GOODS, PORTS, PRICE_DRIFT_DAY, BASE_STOCK_MAJOR, BASE_STOCK_OTHER, MARKET_RESET_HOUR_MSK
from .pricing import slip_buy_multiplier, slip_sell_multiplier, unit_price, tax_for_faction
from .timeutil import now_utc_ts, next_reset_passed
import random
import math


MAJOR_BY_PORT = {
  "marseille": {"wine", "textile"},
  "istanbul":  {"spice", "silk"},
  "rhodes":    {"olive", "marble"},
}


def ensure_market_state(world: Dict, port_key: str) -> None:
    markets = world.setdefault("markets", {})
    if port_key not in markets:
        markets[port_key] = {"port_key": port_key, "offers": {}, "last_update_ts": 0}
    offers = markets[port_key]["offers"]
    if not offers:
        for gk in GOODS.keys():
            offers[gk] = {"price": GOODS[gk]["base_price"], "stock": 0, "trend": 0.0}


def base_to_norm_stock(base_price: float) -> int:
    if base_price <= 30:
        return 120
    if base_price <= 60:
        return 90
    if base_price <= 120:
        return 60
    return 40


def maybe_update_market(world: Dict, port_key: str) -> None:
    ensure_market_state(world, port_key)
    m = world["markets"][port_key]
    if not next_reset_passed(m["last_update_ts"], MARKET_RESET_HOUR_MSK):
        return
    majors = MAJOR_BY_PORT.get(port_key, set())
    for gk, offer in m["offers"].items():
        base = GOODS[gk]["base_price"]
        drift = random.uniform(*PRICE_DRIFT_DAY)
        if random.random() < 0.5:
            drift = -drift
        offer["trend"] = float(max(-0.25, min(0.25, offer.get("trend", 0.0) + drift)))
        lo, hi = (BASE_STOCK_MAJOR if gk in majors else BASE_STOCK_OTHER)
        restock = int(round(base_to_norm_stock(base) * random.uniform(lo / 100, hi / 100)))
        offer["stock"] = max(0, offer.get("stock", 0) + restock)
        offer["price"] = max(1.0, base * (1.0 + offer["trend"]))
    m["last_update_ts"] = now_utc_ts()


def get_market_view(world: Dict, port_key: str):
    maybe_update_market(world, port_key)
    return world["markets"][port_key]["offers"]


def quote_buy(world: Dict, port_key: str, good_key: str, qty: int) -> Tuple[float, float, float, Optional[str]]:
    maybe_update_market(world, port_key)
    offer = world["markets"][port_key]["offers"][good_key]
    stock = offer["stock"]
    if qty <= 0:
        return 0, 0, 0, "Количество должно быть > 0"
    if stock <= 0:
        return 0, 0, 0, "В порту нет этого товара"
    qty = min(qty, stock)
    base = GOODS[good_key]["base_price"]
    price_unit = unit_price(base, offer["trend"], slip_buy_multiplier(qty, stock))
    subtotal = price_unit * qty
    tax = tax_for_faction(PORTS[port_key]["faction"])
    fees = subtotal * tax
    return price_unit, subtotal, fees, None


def quote_sell(world: Dict, port_key: str, good_key: str, qty: int) -> Tuple[float, float, float, Optional[str]]:
    maybe_update_market(world, port_key)
    offer = world["markets"][port_key]["offers"][good_key]
    if qty <= 0:
        return 0, 0, 0, "Количество должно быть > 0"
    base = GOODS[good_key]["base_price"]
    price_unit = unit_price(base, offer["trend"], slip_sell_multiplier(qty, max(offer.get("stock", 0), 10)))
    subtotal = price_unit * qty
    tax = tax_for_faction(PORTS[port_key]["faction"])
    fees = subtotal * tax
    return price_unit, subtotal, fees, None


def do_buy(world: Dict, port_key: str, good_key: str, qty: int) -> Tuple[Optional[str], int, int, float]:
    # Клэмпим количество на случай расхождения с котировкой
    offer = world["markets"][port_key]["offers"][good_key]
    qty = min(qty, offer["stock"])
    price_unit, subtotal, fees, err = quote_buy(world, port_key, good_key, qty)
    if err:
        return err, 0, 0, 0.0
    player = world["player"]
    total_cost = math.ceil(subtotal + fees)
    if player["gold"] < total_cost:
        return "Недостаточно золота", 0, 0, 0.0
    vol = GOODS[good_key]["volume"] * qty
    if player["cargo"]["used"] + vol > player["cargo"]["capacity"]:
        return "Недостаточно места в трюме", 0, 0, 0.0
    world["markets"][port_key]["offers"][good_key]["stock"] -= qty
    player["gold"] -= total_cost
    player["cargo"]["used"] += vol
    inv = player["inventory"]
    for it in inv:
        if it["good_key"] == good_key:
            new_qty = it["qty"] + qty
            it["avg_cost"] = (it["avg_cost"] * it["qty"] + total_cost) / new_qty
            it["qty"] = new_qty
            break
    else:
        inv.append({"good_key": good_key, "qty": qty, "avg_cost": total_cost / qty})
    return None, total_cost, math.ceil(fees), price_unit


def do_sell(world: Dict, port_key: str, good_key: str, qty: int) -> Tuple[Optional[str], int, int, float]:
    price_unit, subtotal, fees, err = quote_sell(world, port_key, good_key, qty)
    if err:
        return err, 0, 0, 0.0
    player = world["player"]
    inv = player["inventory"]
    for it in inv:
        if it["good_key"] == good_key:
            if it["qty"] < qty:
                return "В трюме нет такого количества", 0, 0, 0.0
            break
    else:
        return "В трюме нет этого товара", 0, 0, 0.0
    total_gain = math.floor(subtotal - fees)
    it["qty"] -= qty
    if it["qty"] == 0:
        inv.remove(it)
    vol = GOODS[good_key]["volume"] * qty
    player["cargo"]["used"] = max(0, player["cargo"]["used"] - vol)
    world["markets"][port_key]["offers"][good_key]["stock"] += qty
    player["gold"] += total_gain
    return None, total_gain, math.floor(fees), price_unit
