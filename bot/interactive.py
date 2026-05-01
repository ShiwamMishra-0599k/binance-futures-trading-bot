from .validators import (
    ValidationError,
    validate_order_inputs,
    VALID_ORDER_TYPES,
    VALID_SIDES,
)


def _ask(prompt: str, choices=None, allow_empty: bool = False) -> str:
    while True:
        hint = f" [{'/'.join(sorted(choices))}]" if choices else ""
        raw = input(f"{prompt}{hint}: ").strip()
        if not raw and allow_empty:
            return ""
        if not raw:
            print("  ! value required, try again")
            continue
        if choices and raw.upper() not in choices:
            print(f"  ! must be one of {sorted(choices)}")
            continue
        return raw


def prompt_order() -> dict:
    print("\n=== Interactive Order Entry ===")
    print("(Ctrl-C to abort)\n")

    while True:
        symbol = _ask("Symbol (e.g. BTCUSDT)")
        side = _ask("Side", choices=VALID_SIDES).upper()
        order_type = _ask("Order type", choices=VALID_ORDER_TYPES).upper().replace("-", "_")
        quantity = _ask("Quantity")
        price = None
        stop_price = None
        if order_type == "LIMIT":
            price = _ask("Limit price")
        elif order_type == "STOP_LIMIT":
            price = _ask("Limit price (used after trigger)")
            stop_price = _ask("Stop price (trigger)")

        try:
            validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)
        except ValidationError as exc:
            print(f"\n  ! validation failed: {exc}\n  Let's try again.\n")
            continue

        print("\n--- Confirm order ---")
        print(f"  {side} {quantity} {symbol} as {order_type}", end="")
        if price:
            print(f" @ price {price}", end="")
        if stop_price:
            print(f" (trigger {stop_price})", end="")
        print()
        confirm = _ask("Submit? (y/n)", choices={"Y", "N"}).upper()
        if confirm == "Y":
            return {
                "symbol": symbol,
                "side": side,
                "order_type": order_type,
                "quantity": quantity,
                "price": price,
                "stop_price": stop_price,
            }
        print("Cancelled, restarting...\n")
