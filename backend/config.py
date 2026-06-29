import os

# --- Parameter Umum (semua asset class) ---
MAX_LOSS_PER_TRADE = float(os.getenv("MAX_LOSS_PER_TRADE", 0.01))  # 0.5–1% dari balance
STOP_LOSS_ATR = os.getenv("STOP_LOSS_ATR", "on")  # Selalu aktif, berbasis ATR
MAX_TOTAL_EXPOSURE = float(os.getenv("MAX_TOTAL_EXPOSURE", 0.05))  # Maks 5% dari balance
MAX_DRAWDOWN_PROTECTION = float(os.getenv("MAX_DRAWDOWN_PROTECTION", 0.15))  # 10–15%
TARGET_PROFIT_DAILY = float(os.getenv("TARGET_PROFIT_DAILY", 0.03))  # 2–5% dari balance
MAX_LOSS_DAILY = float(os.getenv("MAX_LOSS_DAILY", 0.05))  # 3–5% dari balance
MAX_TRADES_PER_DAY = int(os.getenv("MAX_TRADES_PER_DAY", 10))  # Default, bisa diubah
KILL_SWITCH_ENABLED = os.getenv("KILL_SWITCH_ENABLED", "on")  # via Telegram command

# --- Parameter Averaging/Layering (default OFF) ---
AVERAGING_ENABLED = os.getenv("AVERAGING_ENABLED", "false").lower() == "true"
MAX_LAYER_ORDER = int(os.getenv("MAX_LAYER_ORDER", 2))  # 2–3
LAYER_LOT_MULTIPLIER = float(os.getenv("LAYER_LOT_MULTIPLIER", 1.1))  # 1.0–1.2x
AVERAGING_CONDITION = os.getenv("AVERAGING_CONDITION", "adx_low")  # Hanya saat ADX rendah
DRAWNDOWN_PROTECTION_AVG = os.getenv("DRAWNDOWN_PROTECTION_AVG", "on")  # Wajib ON jika averaging

# --- Parameter Khusus Forex ---
POSITION_SIZING_MODE = os.getenv("POSITION_SIZING_MODE", "risk_per_pip")  # risk-per-pip
COOLDOWN_AFTER_CLOSEALL = int(os.getenv("COOLDOWN_AFTER_CLOSEALL", 600))  # 5–15 menit (detik)
FOREX_SCAN_HOURS = os.getenv("FOREX_SCAN_HOURS", "24/5")

# --- Sanity Check Eksekusi ---
SANITY_CHECK_ENABLED = os.getenv("SANITY_CHECK_ENABLED", "on")
# (Validasi harga, suspend, order size, exposure cap dilakukan di risk_manager.py)

# Helper: tampilkan config saat startup (opsional, untuk debug)
def print_config():
    print("=== Risk Management Config ===")
    for k, v in globals().items():
        if k.isupper():
            print(f"{k}: {v}")

if __name__ == "__main__":
    print_config()