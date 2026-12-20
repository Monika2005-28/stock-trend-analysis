import numpy as np
import pandas as pd

from src.indicators import add_indicators
from src.insights import generate_insights, overall_signal


def make_df(n=300, seed=1):
    rng = np.random.default_rng(seed)
    close = 100 * np.cumprod(1 + rng.normal(0.0005, 0.01, n))
    idx = pd.date_range("2024-01-01", periods=n, freq="B")
    return pd.DataFrame({"Open": close, "High": close * 1.01, "Low": close * 0.99,
                         "Close": close, "Volume": rng.integers(1e5, 1e6, n)}, index=idx)


def test_indicators_columns_and_ranges():
    d = add_indicators(make_df())
    for col in ["SMA50", "SMA200", "RSI", "MACD", "BB_upper", "Volatility", "Drawdown"]:
        assert col in d
    assert d["RSI"].dropna().between(0, 100).all()
    assert (d["Drawdown"] <= 0).all()


def test_insights_and_signal():
    d = add_indicators(make_df())
    assert len(generate_insights(d)) > 5
    assert overall_signal(d) in {"Bullish", "Bearish", "Neutral"}


def test_short_data():
    d = add_indicators(make_df(10))
    assert overall_signal(d) == "N/A"
