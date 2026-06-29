import os
import requests
from datetime import datetime, timedelta

ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_API_SECRET = os.getenv("ALPACA_API_SECRET")
BASE_URL = "https://paper-api.alpaca.markets"
DATA_URL = "https://data.alpaca.markets/v2"

def fetch_candles(symbol, timeframe="1Min", limit=100):
    """
    Fetch OHLCV candles for a US equity symbol from Alpaca.
    :param symbol: e.g. "AAPL"
    :param timeframe: "1Min", "5Min", etc.
    :param limit: number of candles to fetch
    :return: list of candle dicts
    """
    headers = {
        "APCA-API-KEY-ID": ALPACA_API_KEY,
        "APCA-API-SECRET-KEY": ALPACA_API_SECRET,
    }
    endpoint = f"{DATA_URL}/stocks/{symbol}/bars"
    params = {
        "timeframe": timeframe,
        "limit": limit,
    }
    response = requests.get(endpoint, headers=headers, params=params)
    response.raise_for_status()
    data = response.json()
    return data.get("bars", [])

if __name__ == "__main__":
    # Example usage: fetch last 5 candles for AAPL
    symbol = "AAPL"
    candles = fetch_candles(symbol, timeframe="1Min", limit=5)
    for c in candles:
        print(c)