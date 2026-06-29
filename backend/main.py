import os
from apscheduler.schedulers.background import BackgroundScheduler
import time
from backend.data.fetchers.equities_us import fetch_candles
# from backend.ai.analyzer import analyze_candidate  # Placeholder, belum diimplementasi
# from backend.notification.telegram_bot import send_recommendation  # Placeholder
# from backend.execution.broker_alpaca import place_order  # Placeholder

def scanner(symbol):
    # Fetch latest market data (placeholder)
    candles = fetch_candles(symbol, timeframe="1Min", limit=20)
    # Calculate indicators (placeholder)
    # indicators = calculate_indicators(candles)
    # AI analyzer (placeholder)
    # ai_result = analyze_candidate(candles, indicators)
    ai_result = {
        "symbol": symbol,
        "action": "buy",
        "confidence": 0.85,
        "suggested_entry": candles[-1]["c"] if candles else 100,
        "stop_loss": 95,
        "take_profit": 110,
        "reasoning": "RSI oversold, MACD bullish crossover"
    }
    return ai_result

def notify_and_approve(ai_result):
    # Send recommendation to Telegram and wait for approval (placeholder)
    print(f"Send to Telegram: {ai_result}")
    # Simulate approval
    approved = True
    return approved

def execute_order(ai_result):
    # Place order via Alpaca (placeholder)
    print(f"Execute order: {ai_result}")
    # result = place_order(...)
    # return result
    return {"status": "success"}

def scheduled_job():
    symbol = "AAPL"
    ai_result = scanner(symbol)
    approved = notify_and_approve(ai_result)
    if approved:
        result = execute_order(ai_result)
        print(f"Order result: {result}")
    else:
        print("Order not approved.")

def main():
    scheduler = BackgroundScheduler()
    # Schedule job every minute during US market hours (placeholder: always running)
    scheduler.add_job(scheduled_job, "interval", minutes=1)
    scheduler.start()
    print("Scheduler started. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(10)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()

if __name__ == "__main__":
    main()