"""Technical indicators computed with pandas/numpy only."""
import numpy as np
import pandas as pd


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    c = d["Close"]

    for w in (20, 50, 200):
        d[f"SMA{w}"] = c.rolling(w).mean()

    # MACD
    ema12 = c.ewm(span=12, adjust=False).mean()
    ema26 = c.ewm(span=26, adjust=False).mean()
    d["MACD"] = ema12 - ema26
    d["MACD_signal"] = d["MACD"].ewm(span=9, adjust=False).mean()
    d["MACD_hist"] = d["MACD"] - d["MACD_signal"]

    # RSI (Wilder)
    delta = c.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    d["RSI"] = 100 - 100 / (1 + rs)

    # Bollinger Bands
    std20 = c.rolling(20).std()
    d["BB_mid"] = d["SMA20"]
    d["BB_upper"] = d["SMA20"] + 2 * std20
    d["BB_lower"] = d["SMA20"] - 2 * std20

    # Returns, volatility, drawdown
    d["Return"] = c.pct_change()
    d["Volatility"] = d["Return"].rolling(20).std() * np.sqrt(252)
    d["Drawdown"] = c / c.cummax() - 1
    return d
