import os
from typing import Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

from .logging_config import setup_logging

TESTNET_FUTURES_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    pass


class BinanceFuturesTestnetClient:
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        load_dotenv()
        self.logger = setup_logging()

        api_key = api_key or os.getenv("BINANCE_API_KEY")
        api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not api_key or not api_secret:
            raise BinanceClientError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "in your .env file or environment."
            )

        self.client = Client(api_key, api_secret, testnet=True)
        self.client.FUTURES_URL = f"{TESTNET_FUTURES_URL}/fapi"
        self.logger.info("Initialized Binance Futures Testnet client")

    def place_order(self, **params) -> dict:
        clean = {k: v for k, v in params.items() if v is not None}
        self.logger.info("REQUEST futures_create_order params=%s", clean)
        try:
            response = self.client.futures_create_order(**clean)
            self.logger.info("RESPONSE futures_create_order response=%s", response)
            return response
        except BinanceAPIException as exc:
            self.logger.error(
                "API ERROR code=%s message=%s params=%s",
                exc.code, exc.message, clean,
            )
            raise BinanceClientError(f"Binance API error: {exc.message} (code={exc.code})") from exc
        except BinanceRequestException as exc:
            self.logger.error("REQUEST ERROR %s params=%s", exc, clean)
            raise BinanceClientError(f"Binance request error: {exc}") from exc
        except Exception as exc:
            self.logger.exception("UNEXPECTED ERROR params=%s", clean)
            raise BinanceClientError(f"Unexpected error: {exc}") from exc

    def get_symbol_price(self, symbol: str) -> float:
        self.logger.info("REQUEST futures_symbol_ticker symbol=%s", symbol)
        try:
            data = self.client.futures_symbol_ticker(symbol=symbol)
            self.logger.info("RESPONSE futures_symbol_ticker data=%s", data)
            return float(data["price"])
        except BinanceAPIException as exc:
            self.logger.error("API ERROR ticker code=%s message=%s", exc.code, exc.message)
            raise BinanceClientError(f"Binance API error: {exc.message}") from exc
