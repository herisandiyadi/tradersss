import os
from backend.config import MAX_LOSS_PER_TRADE, MAX_LOSS_DAILY, TARGET_PROFIT_DAILY, MAX_TOTAL_EXPOSURE

def calculate_position_size(balance, risk_pct, price, stop_loss):
    """
    Hitung position size (jumlah saham/lot) berdasarkan risk management.
    :param balance: total balance akun (float)
    :param risk_pct: persentase risiko per trade (float, misal 0.01 untuk 1%)
    :param price: harga entry (float)
    :param stop_loss: harga stop loss (float)
    :return: position size (float)
    """
    risk_amount = balance * risk_pct
    risk_per_unit = abs(price - stop_loss)
    if risk_per_unit == 0:
        return 0
    size = risk_amount / risk_per_unit
    return max(0, size)

def is_trading_allowed(daily_pnl, balance):
    """
    Cek apakah trading masih diizinkan berdasarkan circuit breaker harian.
    :param daily_pnl: akumulasi profit/loss hari ini (float)
    :param balance: balance akun saat ini (float)
    :return: True jika trading boleh lanjut, False jika sudah melewati threshold
    """
    max_loss = -abs(balance * MAX_LOSS_DAILY)
    max_profit = abs(balance * TARGET_PROFIT_DAILY)
    if daily_pnl <= max_loss:
        return False
    if daily_pnl >= max_profit:
        return False
    return True

def sanity_check_order(price, last_price, is_suspended, order_size, balance, open_exposure):
    """
    Sanity check sebelum eksekusi order.
    :param price: harga order (float)
    :param last_price: harga terakhir (float)
    :param is_suspended: bool, True jika instrumen sedang suspend/halted
    :param order_size: jumlah saham/lot yang akan diorder (float)
    :param balance: balance akun (float)
    :param open_exposure: total risiko terbuka saat ini (float, 0-1, misal 0.03 = 3% balance)
    :return: (bool, str) — True jika lolos, False jika gagal + alasan
    """
    # Validasi harga anomali (misal >10% deviasi dari last price)
    if abs(price - last_price) / last_price > 0.1:
        return False, "Anomali harga: deviasi >10% dari last price"
    if is_suspended:
        return False, "Instrumen sedang suspend/halted"
    # Order size tidak wajar (misal >20% balance)
    if order_size * price > balance * 0.2:
        return False, "Order size terlalu besar (>20% balance)"
    # Exposure cap
    if open_exposure + (order_size * price / balance) > MAX_TOTAL_EXPOSURE:
        return False, "Melebihi max total exposure"
    return True, "OK"

# Unit test sederhana
def _test():
    print("=== Test calculate_position_size ===")
    tests = [
        {"balance": 10000, "risk_pct": 0.01, "price": 100, "stop_loss": 98, "expected": 50},
        {"balance": 5000, "risk_pct": 0.005, "price": 50, "stop_loss": 49, "expected": 25},
        {"balance": 20000, "risk_pct": 0.02, "price": 200, "stop_loss": 190, "expected": 40},
        {"balance": 10000, "risk_pct": 0.01, "price": 100, "stop_loss": 100, "expected": 0},
    ]
    for i, t in enumerate(tests):
        result = calculate_position_size(t["balance"], t["risk_pct"], t["price"], t["stop_loss"])
        print(f"Test {i+1}: result={result:.2f}, expected~{t['expected']}")
        assert abs(result - t["expected"]) < 1e-6 or (result == 0 and t["expected"] == 0)
    print("All tests passed.")

    print("=== Test is_trading_allowed ===")
    balance = 10000
    loss_threshold = -balance * MAX_LOSS_DAILY
    profit_threshold = balance * TARGET_PROFIT_DAILY
    assert is_trading_allowed(loss_threshold + 1, balance) == True
    assert is_trading_allowed(loss_threshold, balance) == False
    assert is_trading_allowed(profit_threshold - 1, balance) == True
    assert is_trading_allowed(profit_threshold, balance) == False
    print("All circuit breaker tests passed.")

    print("=== Test sanity_check_order ===")
    # Normal case
    ok, msg = sanity_check_order(100, 100, False, 5, 10000, 0.01)
    assert ok
    # Harga anomali
    ok, msg = sanity_check_order(120, 100, False, 5, 10000, 0.01)
    assert not ok and "Anomali harga" in msg
    # Suspend
    ok, msg = sanity_check_order(100, 100, True, 5, 10000, 0.01)
    assert not ok and "suspend" in msg
    # Order size terlalu besar
    ok, msg = sanity_check_order(100, 100, False, 30, 10000, 0.01)
    assert not ok and "Order size terlalu besar" in msg
    # Exposure cap
    ok, msg = sanity_check_order(100, 100, False, 10, 10000, 0.19)
    assert not ok and "max total exposure" in msg
    print("All sanity check tests passed.")

if __name__ == "__main__":
    _test()