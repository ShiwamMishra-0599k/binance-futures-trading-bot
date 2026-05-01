from decimal import Decimal
from typing import Optional

from .client import BinanceFuturesTestnetClient
from .validators import validate_order_inputs


def _fmt(d: Optional[Decimal]) -> Optional[str]:
    if d is None:
        return None
    return format(d.normalize(), "f")


def place_order(
    client: BinanceFuturesTestnetClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> dict:
    v = validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)

    params = {
        "symbol": v["symbol"],
        "side": v["side"],
        "quantity": _fmt(v["quantity"]),
    }

    if v["order_type"] == "MARKET":
        params["type"] = "MARKET"
    elif v["order_type"] == "LIMIT":
        params["type"] = "LIMIT"
        params["price"] = _fmt(v["price"])
        params["timeInForce"] = "GTC"
    elif v["order_type"] == "STOP_LIMIT":
        params["type"] = "STOP"
        params["price"] = _fmt(v["price"])
        params["stopPrice"] = _fmt(v["stop_price"])
        params["timeInForce"] = "GTC"

    return client.place_order(**params)


def summarize_request(symbol, side, order_type, quantity, price=None, stop_price=None) -> str:
    lines = [
        "----- ORDER REQUEST -----",
        f"  Symbol     : {symbol}",
        f"  Side       : {side}",
        f"  Type       : {order_type}",
        f"  Quantity   : {quantity}",
    ]
    if price is not None:
        lines.append(f"  Price      : {price}")
    if stop_price is not None:
        lines.append(f"  Stop Price : {stop_price}")
    lines.append("-------------------------")
    return "\n".join(lines)


def summarize_response(resp: dict) -> str:
    fields = ["orderId", "status", "executedQty", "avgPrice", "origQty", "price", "type", "side"]
    lines = ["----- ORDER RESPONSE -----"]
    for f in fields:
        if f in resp:
            lines.append(f"  {f:<12}: {resp[f]}")
    lines.append("--------------------------")
    return "\n".join(lines)
