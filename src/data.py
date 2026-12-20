"""Live market data from Yahoo Finance (via yfinance). No Streamlit dependency."""
import pandas as pd
import yfinance as yf

# Valid (period -> allowed intervals) is enforced by Yahoo; these are safe defaults.
PERIODS = ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "max"]
INTERVALS = ["1m", "5m", "15m", "30m", "60m", "1d", "1wk", "1mo"]


def fetch_history(ticker: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    """Download OHLCV data. Returns an empty DataFrame if nothing came back."""
    df = yf.download(
        ticker, period=period, interval=interval,
        auto_adjust=True, progress=False, threads=False,
    )
    if df is None or df.empty:
        return pd.DataFrame()
    if isinstance(df.columns, pd.MultiIndex):  # newer yfinance returns (field, ticker)
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
    df.index = pd.to_datetime(df.index)
    return df


def fetch_info(ticker: str) -> dict:
    """Basic company info; failures are non-fatal."""
    try:
        t = yf.Ticker(ticker)
        info = t.get_info()
        return {
            "name": info.get("longName") or info.get("shortName") or ticker,
            "sector": info.get("sector", "-"),
            "currency": info.get("currency", ""),
            "market_cap": info.get("marketCap"),
            "pe": info.get("trailingPE"),
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low": info.get("fiftyTwoWeekLow"),
        }
    except Exception:
        return {"name": ticker, "sector": "-", "currency": "", "market_cap": None,
                "pe": None, "52w_high": None, "52w_low": None}
