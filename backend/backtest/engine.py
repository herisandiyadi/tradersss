import pandas as pd

class BacktestEngine:
    """
    Point-in-time simulation engine (anti look-ahead bias).
    """
    def __init__(self, price_data, news_data=None, ai_analyzer=None, slippage=0.0, transaction_cost=0.0):
        """
        :param price_data: pd.DataFrame, indexed by timestamp, columns: open, high, low, close, volume
        :param news_data: pd.DataFrame, indexed by timestamp, optional
        :param ai_analyzer: callable, function to generate AI recommendation
        :param slippage: float, slippage per trade (absolute or percent)
        :param transaction_cost: float, transaction cost per trade (absolute or percent)
        """
        self.price_data = price_data
        self.news_data = news_data
        self.ai_analyzer = ai_analyzer
        self.slippage = slippage
        self.transaction_cost = transaction_cost
        self.results = []
        self.trades = []

    def run(self, start_idx=0, end_idx=None):
        """
        Run backtest simulation from start_idx to end_idx.
        """
        if end_idx is None:
            end_idx = len(self.price_data)
        for i in range(start_idx, end_idx):
            current_time = self.price_data.index[i]
            price_slice = self.price_data.iloc[:i+1]
            news_slice = self.news_data[self.news_data.index <= current_time] if self.news_data is not None else None
            ai_input = {
                "price_data": price_slice,
                "news_data": news_slice,
                "current_time": current_time
            }
            ai_result = self.ai_analyzer(ai_input) if self.ai_analyzer else None
            # Simulate trade logic (placeholder)
            trade = self.simulate_trade(ai_result, current_time)
            if trade:
                self.trades.append(trade)
            self.results.append({
                "timestamp": current_time,
                "ai_result": ai_result,
                "trade": trade
            })

    def simulate_trade(self, ai_result, current_time):
        """
        Simulate trade execution with slippage and transaction cost.
        """
        if not ai_result or ai_result.get("action") == "hold":
            return None
        entry_price = ai_result.get("suggested_entry", 100)
        # Apply slippage and transaction cost (simple model)
        entry_price += self.slippage
        cost = self.transaction_cost
        # Placeholder: always exit at next close
        exit_price = entry_price  # In real backtest, use future price
        pnl = exit_price - entry_price - cost
        return {
            "symbol": ai_result.get("symbol", "TEST"),
            "action": ai_result.get("action"),
            "entry_price": entry_price,
            "exit_price": exit_price,
            "pnl": pnl,
            "timestamp": current_time
        }

    def get_results(self):
        return self.results

    def compute_metrics(self):
        """
        Compute output metrics: win rate, profit factor, max drawdown, sharpe ratio.
        """
        if not self.trades:
            return {}
        pnls = [t["pnl"] for t in self.trades]
        wins = [p for p in pnls if p > 0]
        losses = [abs(p) for p in pnls if p < 0]
        win_rate = len(wins) / len(pnls) if pnls else 0
        profit_factor = sum(wins) / sum(losses) if losses else float('inf')
        equity_curve = pd.Series(pnls).cumsum()
        max_drawdown = (equity_curve.cummax() - equity_curve).max()
        sharpe = (pd.Series(pnls).mean() / pd.Series(pnls).std()) * (252 ** 0.5) if pd.Series(pnls).std() > 0 else 0
        return {
            "win_rate": win_rate,
            "profit_factor": profit_factor,
            "max_drawdown": max_drawdown,
            "sharpe_ratio": sharpe
        }

# Example usage (dummy)
if __name__ == "__main__":
    idx = pd.date_range("2023-01-01", periods=10, freq="D")
    df = pd.DataFrame({
        "open": [100]*10,
        "high": [101]*10,
        "low": [99]*10,
        "close": [100]*10,
        "volume": [1000]*10
    }, index=idx)
    def dummy_ai(input_): return {"action": "hold"}
    engine = BacktestEngine(df, ai_analyzer=dummy_ai)
    engine.run()
    print(engine.get_results())
    print(engine.compute_metrics())