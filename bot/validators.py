from decimal import Decimal, InvalidOperation

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


class ValidationError(ValueError):
    pass


def validate_symbol(symbol: str) -> str:
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("symbol is required")
    s = symbol.strip().upper()
    if not s.isalnum() or len(s) < 5:
        raise ValidationError(f"invalid symbol: {symbol!r}")
    return s


def validate_side(side: str) -> str:
    if not side:
        raise ValidationError("side is required")
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(f"side must be one of {sorted(VALID_SIDES)}, got {side!r}")
    return s


def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValidationError("order_type is required")
    t = order_type.strip().upper().replace("-", "_")
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"order_type must be one of {sorted(VALID_ORDER_TYPES)}, got {order_type!r}"
        )
    return t


def validate_positive_decimal(value, field: str) -> Decimal:
    if value is None:
        raise ValidationError(f"{field} is required")
    try:
        d = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"{field} must be a number, got {value!r}")
    if d <= 0:
        raise ValidationError(f"{field} must be > 0, got {value}")
    return d


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> dict:
    s_symbol = validate_symbol(symbol)
    s_side = validate_side(side)
    s_type = validate_order_type(order_type)
    s_qty = validate_positive_decimal(quantity, "quantity")

    s_price = None
    s_stop = None

    if s_type == "LIMIT":
        s_price = validate_positive_decimal(price, "price")
    elif s_type == "STOP_LIMIT":
        s_price = validate_positive_decimal(price, "price")
        s_stop = validate_positive_decimal(stop_price, "stop_price")
    return {
        "symbol": s_symbol,
        "side": s_side,
        "order_type": s_type,
        "quantity": s_qty,
        "price": s_price,
        "stop_price": s_stop,
    }
