"""Rule-based, human-readable insights from an indicator DataFrame."""
import numpy as np
import pandas as pd


def _pct(a, b):
    return (a / b - 1) * 100 if b and not np.isnan(b) else np.nan


def generate_insights(d: pd.DataFrame) -> list[tuple[str, str]]:
    """Return list of (icon, text). `d` must come from add_indicators()."""
    out: list[tuple[str, str]] = []
    if len(d) < 30:
        return [("ℹ️", "Not enough data points for reliable insights. Choose a longer period.")]

    last = d.iloc[-1]
    price = last["Close"]

    # Trend
    if not np.isnan(last["SMA50"]):
        if price > last["SMA50"]:
            out.append(("📈", f"Price is **above** the 50-day SMA ({last['SMA50']:.2f}) → short/medium-term **uptrend**."))
        else:
            out.append(("📉", f"Price is **below** the 50-day SMA ({last['SMA50']:.2f}) → short/medium-term **downtrend**."))
    if not np.isnan(last["SMA200"]) and not np.isnan(last["SMA50"]):
        if last["SMA50"] > last["SMA200"]:
            out.append(("🟢", "50-day SMA is above the 200-day SMA (**golden-cross** regime) → long-term bullish bias."))
        else:
            out.append(("🔴", "50-day SMA is below the 200-day SMA (**death-cross** regime) → long-term bearish bias."))

    # Recent crossover detection
    if d["SMA50"].notna().sum() > 10 and d["SMA200"].notna().sum() > 10:
        diff = (d["SMA50"] - d["SMA200"]).dropna()
        sign_change = np.sign(diff).diff().fillna(0)
        recent = sign_change.tail(10)
        if (recent > 0).any():
            out.append(("✨", "A **golden cross** occurred in the last 10 sessions."))
        elif (recent < 0).any():
            out.append(("⚠️", "A **death cross** occurred in the last 10 sessions."))

    # RSI
    rsi = last["RSI"]
    if not np.isnan(rsi):
        if rsi >= 70:
            out.append(("🔥", f"RSI is **{rsi:.1f}** → **overbought**; pullback risk is elevated."))
        elif rsi <= 30:
            out.append(("🧊", f"RSI is **{rsi:.1f}** → **oversold**; a rebound is possible."))
        else:
            out.append(("⚖️", f"RSI is **{rsi:.1f}** → neutral momentum."))

    # MACD
    if not np.isnan(last["MACD"]):
        if last["MACD"] > last["MACD_signal"]:
            out.append(("🚀", "MACD is **above** its signal line → bullish momentum."))
        else:
            out.append(("🐻", "MACD is **below** its signal line → bearish momentum."))

    # Bollinger
    if not np.isnan(last["BB_upper"]):
        if price > last["BB_upper"]:
            out.append(("📊", "Price is **above the upper Bollinger Band** → stretched to the upside."))
        elif price < last["BB_lower"]:
            out.append(("📊", "Price is **below the lower Bollinger Band** → stretched to the downside."))

    # Returns
    for label, n in (("1 week", 5), ("1 month", 21), ("3 months", 63)):
        if len(d) > n:
            r = _pct(price, d["Close"].iloc[-n - 1])
            out.append(("🗓️", f"{label} return: **{r:+.2f}%**"))

    # Range position
    hi, lo = d["Close"].max(), d["Close"].min()
    pos = (price - lo) / (hi - lo) * 100 if hi > lo else 50
    out.append(("📍", f"Trading at **{pos:.0f}%** of the selected-period range (low {lo:.2f} / high {hi:.2f})."))

    # Risk
    vol = last["Volatility"]
    if not np.isnan(vol):
        level = "high" if vol > 0.40 else "moderate" if vol > 0.20 else "low"
        out.append(("🎢", f"20-day annualised volatility is **{vol*100:.1f}%** ({level})."))
    out.append(("🕳️", f"Max drawdown in the period: **{d['Drawdown'].min()*100:.1f}%**; currently **{last['Drawdown']*100:.1f}%** from peak."))

    # Volume
    if "Volume" in d and d["Volume"].tail(20).mean() > 0:
        ratio = last["Volume"] / d["Volume"].tail(20).mean()
        if ratio > 1.5:
            out.append(("🔊", f"Latest volume is **{ratio:.1f}×** the 20-day average → strong participation."))

    return out


def overall_signal(d: pd.DataFrame) -> str:
    """Simple score-based label (educational, not advice)."""
    if len(d) < 30:
        return "N/A"
    last = d.iloc[-1]
    score = 0
    score += 1 if last["Close"] > last["SMA50"] else -1 if not np.isnan(last["SMA50"]) else 0
    if not np.isnan(last["SMA200"]):
        score += 1 if last["SMA50"] > last["SMA200"] else -1
    if not np.isnan(last["MACD"]):
        score += 1 if last["MACD"] > last["MACD_signal"] else -1
    if not np.isnan(last["RSI"]):
        score += -1 if last["RSI"] >= 70 else 1 if last["RSI"] <= 30 else 0
    return "Bullish" if score >= 2 else "Bearish" if score <= -2 else "Neutral"
