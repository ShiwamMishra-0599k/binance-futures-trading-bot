import argparse
import sys

from bot.client import BinanceClientError, BinanceFuturesTestnetClient
from bot.interactive import prompt_order
from bot.logging_config import setup_logging
from bot.orders import place_order, summarize_request, summarize_response
from bot.validators import ValidationError, validate_order_inputs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
    )
    sub = p.add_subparsers(dest="command", required=True)

    order = sub.add_parser("order", help="Place a single order")
    order.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    order.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    order.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
    )
    order.add_argument("--quantity", required=True)
    order.add_argument("--price")
    order.add_argument("--stop-price", dest="stop_price")

    price = sub.add_parser("price", help="Show last price for a symbol")
    price.add_argument("--symbol", required=True)

    sub.add_parser("interactive", help="Walk through order entry with prompts")

    return p


def cmd_order(args) -> int:
    logger = setup_logging()
    print(summarize_request(
        args.symbol, args.side, args.order_type, args.quantity, args.price, args.stop_price,
    ))
    try:
        validate_order_inputs(
            args.symbol, args.side, args.order_type,
            args.quantity, args.price, args.stop_price,
        )
        client = BinanceFuturesTestnetClient()
        resp = place_order(
            client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"FAILURE: invalid input: {exc}", file=sys.stderr)
        return 2
    except BinanceClientError as exc:
        print(f"FAILURE: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        logger.exception("Unhandled error in cmd_order")
        print(f"FAILURE: unexpected error: {exc}", file=sys.stderr)
        return 4

    print(summarize_response(resp))
    print("SUCCESS: order submitted")
    return 0


def cmd_interactive(_args) -> int:
    try:
        params = prompt_order()
    except (KeyboardInterrupt, EOFError):
        print("\nAborted.")
        return 130
    return cmd_order(argparse.Namespace(**{
        "symbol": params["symbol"],
        "side": params["side"],
        "order_type": params["order_type"],
        "quantity": params["quantity"],
        "price": params["price"],
        "stop_price": params["stop_price"],
    }))


def cmd_price(args) -> int:
    try:
        client = BinanceFuturesTestnetClient()
        price = client.get_symbol_price(args.symbol.upper())
    except BinanceClientError as exc:
        print(f"FAILURE: {exc}", file=sys.stderr)
        return 3
    print(f"{args.symbol.upper()} last price: {price}")
    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "order":
        return cmd_order(args)
    if args.command == "price":
        return cmd_price(args)
    if args.command == "interactive":
        return cmd_interactive(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
