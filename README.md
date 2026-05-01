# Binance Futures Testnet Trading Bot

CLI app to place orders on the Binance Futures Testnet (USDT-M).

Supports MARKET, LIMIT and STOP-LIMIT orders, plus an interactive mode.

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    interactive.py
    logging_config.py
  cli.py
  requirements.txt
  .env.example
  README.md
```

## Setup

1. Create a Binance Futures Testnet account at https://testnet.binancefuture.com
2. Generate API key + secret from the API Key tab at the bottom of the dashboard.
3. Install dependencies:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and paste your keys:

```
BINANCE_API_KEY=...
BINANCE_API_SECRET=...
```

## Usage

Place a market order:

```
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

Place a limit order:

```
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 80000
```

Place a stop-limit order:

```
python cli.py order --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.002 --price 70000 --stop-price 69500
```

Interactive mode (walks you through prompts):

```
python cli.py interactive
```

Get last price:

```
python cli.py price --symbol BTCUSDT
```

## Sample output

```
$ python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
----- ORDER REQUEST -----
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.002
-------------------------
----- ORDER RESPONSE -----
  orderId     : 13097566913
  status      : NEW
  executedQty : 0.0000
  avgPrice    : 0.00
  origQty     : 0.0020
  price       : 0.00
  type        : MARKET
  side        : BUY
--------------------------
SUCCESS: order submitted
```

## Logging

All requests, responses and errors are written to `logs/bot.log` (rotating, 2MB
per file, 3 backups). Console only shows warnings/errors so the CLI output
stays clean.

## Notes

* MARKET and LIMIT orders work fine on the testnet.
* STOP-LIMIT is implemented but the testnet currently rejects conditional
  orders on `/fapi/v1/order` with code -4120 (it wants the algo endpoint).
  The code path itself is correct and works on production futures. The
  error is caught and logged.
* Default `timeInForce` is GTC.
* Quantity and price precision must match the symbol's filters or Binance
  will reject the order. The error message is surfaced.

## Exit codes

* 0 - success
* 2 - validation error (bad input)
* 3 - Binance API error
* 4 - unexpected error
