import os
import requests

ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_API_SECRET = os.getenv("ALPACA_API_SECRET")
BASE_URL = "https://paper-api.alpaca.markets"
ORDERS_URL = f"{BASE_URL}/v2/orders"

def place_order(symbol, qty, side, type_="market", time_in_force="gtc", stop_loss=None, take_profit=None):
    """
    Place an order on Alpaca (paper trading).
    :param symbol: str, e.g. "AAPL"
    :param qty: float, quantity to buy/sell
    :param side: "buy" or "sell"
    :param type_: "market" or "limit"
    :param time_in_force: "gtc", "day", etc.
    :param stop_loss: float, stop loss price (optional)
    :param take_profit: float, take profit price (optional)
    :return: dict, Alpaca order response
    """
    headers = {
        "APCA-API-KEY-ID": ALPACA_API_KEY,
        "APCA-API-SECRET-KEY": ALPACA_API_SECRET,
        "Content-Type": "application/json"
    }
    order = {
        "symbol": symbol,
        "qty": qty,
        "side": side,
        "type": type_,
        "time_in_force": time_in_force,
    }
    if stop_loss or take_profit:
        order["order_class"] = "bracket"
        order["stop_loss"] = {"stop_price": stop_loss} if stop_loss else None
        order["take_profit"] = {"limit_price": take_profit} if take_profit else None
    response = requests.post(ORDERS_URL, json=order, headers=headers)
    response.raise_for_status()
    return response.json()

# Example usage (will fail if API key/secret not set)
if __name__ == "__main__":
    print("This is a template for Alpaca order execution. Set ALPACA_API_KEY and ALPACA_API_SECRET in your .env to use.")
    # Example:
    # result = place_order("AAPL", 1, "buy", stop_loss=95, take_profit=110)
    # print(result)