import pandas as pd

def calc_rsi(df, period=14):
    return df['close'].rolling(window=period).apply(
        lambda x: 100 - (100 / (1 + (x.diff().clip(lower=0).sum() / abs(x.diff().clip(upper=0).sum()))))
    )

def calc_macd(df, fast=12, slow=26, signal=9):
    ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    return macd, signal_line

def calc_bollinger_bands(df, period=20, num_std=2):
    sma = df['close'].rolling(window=period).mean()
    std = df['close'].rolling(window=period).std()
    upper = sma + (num_std * std)
    lower = sma - (num_std * std)
    return upper, lower

def calc_atr(df, period=14):
    high_low = df['high'] - df['low']
    high_close = (df['high'] - df['close'].shift()).abs()
    low_close = (df['low'] - df['close'].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    return atr

def calc_adx(df, period=14):
    up_move = df['high'].diff()
    down_move = df['low'].diff(-1)
    plus_dm = ((up_move > down_move) & (up_move > 0)) * up_move
    minus_dm = ((down_move > up_move) & (down_move > 0)) * down_move
    tr = calc_atr(df, period)
    plus_di = 100 * (plus_dm.rolling(window=period).sum() / tr)
    minus_di = 100 * (minus_dm.rolling(window=period).sum() / tr)
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di)) * 100
    adx = dx.rolling(window=period).mean()
    return adx

def calc_volume_spike(df, period=20, threshold=2.0):
    avg_vol = df['volume'].rolling(window=period).mean()
    spike = df['volume'] > (avg_vol * threshold)
    return spike

# Example usage
if __name__ == "__main__":
    # Dummy data for testing
    data = {
        "close": [100, 102, 101, 105, 107, 110, 108, 107, 109, 111, 112, 115, 117, 116, 118, 120],
        "high": [101, 103, 102, 106, 108, 111, 109, 108, 110, 112, 113, 116, 118, 117, 119, 121],
        "low": [99, 101, 100, 104, 106, 109, 107, 106, 108, 110, 111, 114, 116, 115, 117, 119],
        "volume": [1000, 1200, 1100, 1300, 1400, 1500, 1450, 1420, 1480, 1550, 1600, 1700, 1750, 1720, 1800, 1850]
    }
    df = pd.DataFrame(data)
    print("RSI:", calc_rsi(df).tolist())
    macd, signal = calc_macd(df)
    print("MACD:", macd.tolist())
    print("Signal:", signal.tolist())
    upper, lower = calc_bollinger_bands(df)
    print("Bollinger Upper:", upper.tolist())
    print("Bollinger Lower:", lower.tolist())
    print("ATR:", calc_atr(df).tolist())
    print("ADX:", calc_adx(df).tolist())
    print("Volume Spike:", calc_volume_spike(df).tolist())