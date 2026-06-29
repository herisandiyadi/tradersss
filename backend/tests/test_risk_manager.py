import pytest
from backend.execution import risk_manager

def test_calculate_position_size_basic():
    assert risk_manager.calculate_position_size(10000, 0.01, 100, 98) == 50
    assert risk_manager.calculate_position_size(5000, 0.005, 50, 49) == 25
    assert risk_manager.calculate_position_size(20000, 0.02, 200, 190) == 40

def test_calculate_position_size_zero_risk():
    assert risk_manager.calculate_position_size(10000, 0.01, 100, 100) == 0

def test_calculate_position_size_negative_balance():
    assert risk_manager.calculate_position_size(-10000, 0.01, 100, 98) == 0

def test_is_trading_allowed_loss():
    balance = 10000
    loss_threshold = -balance * risk_manager.MAX_LOSS_DAILY
    assert risk_manager.is_trading_allowed(loss_threshold + 1, balance) is True
    assert risk_manager.is_trading_allowed(loss_threshold, balance) is False

def test_is_trading_allowed_profit():
    balance = 10000
    profit_threshold = balance * risk_manager.TARGET_PROFIT_DAILY
    assert risk_manager.is_trading_allowed(profit_threshold - 1, balance) is True
    assert risk_manager.is_trading_allowed(profit_threshold, balance) is False

def test_sanity_check_order_normal():
    ok, msg = risk_manager.sanity_check_order(100, 100, False, 5, 10000, 0.01)
    assert ok

def test_sanity_check_order_anomali_harga():
    ok, msg = risk_manager.sanity_check_order(120, 100, False, 5, 10000, 0.01)
    assert not ok and "Anomali harga" in msg

def test_sanity_check_order_suspend():
    ok, msg = risk_manager.sanity_check_order(100, 100, True, 5, 10000, 0.01)
    assert not ok and "suspend" in msg

def test_sanity_check_order_size_besar():
    ok, msg = risk_manager.sanity_check_order(100, 100, False, 30, 10000, 0.01)
    assert not ok and "Order size terlalu besar" in msg

def test_sanity_check_order_exposure_cap():
    ok, msg = risk_manager.sanity_check_order(100, 100, False, 10, 10000, 0.19)
    assert not ok and "max total exposure" in msg

def test_sanity_check_order_zero_balance():
    ok, msg = risk_manager.sanity_check_order(100, 100, False, 1, 0, 0)
    assert not ok

def test_sanity_check_order_negative_price():
    ok, msg = risk_manager.sanity_check_order(-100, 100, False, 1, 10000, 0)
    assert not ok

def test_sanity_check_order_negative_order_size():
    ok, msg = risk_manager.sanity_check_order(100, 100, False, -5, 10000, 0)
    assert ok  # negative order size not blocked, but could be handled elsewhere

# Run with: pytest backend/tests/test_risk_manager.py