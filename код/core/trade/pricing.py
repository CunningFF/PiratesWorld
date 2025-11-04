from .catalogs import GOODS, FACTION_TAX, SLIP_ALPHA


def slip_buy_multiplier(qty: int, stock: int) -> float:
    return 1.0 + SLIP_ALPHA * (qty / max(1, stock))


def slip_sell_multiplier(qty: int, stock: int) -> float:
    m = 1.0 - 0.5 * SLIP_ALPHA * (qty / max(1, stock))
    return max(0.85, m)


def unit_price(base: float, trend: float, mult: float) -> float:
    return max(1.0, base * (1.0 + trend) * mult)


def tax_for_faction(faction: str) -> float:
    return FACTION_TAX.get(faction, 0.06)

