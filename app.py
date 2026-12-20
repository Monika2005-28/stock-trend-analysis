"""Stock Market Trend Analysis — Streamlit dashboard (live Yahoo Finance data)."""
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from src.data import INTERVALS, PERIODS, fetch_history, fetch_info
from src.indicators import add_indicators
from src.insights import generate_insights, overall_signal

st.set_page_config(page_title="Stock Trend Analysis", page_icon="📈", layout="wide")

PRESETS = {
    "Reliance (NSE)": "RELIANCE.NS", "TCS (NSE)": "TCS.NS", "Infosys (NSE)": "INFY.NS",
    "HDFC Bank (NSE)": "HDFCBANK.NS", "Nifty 50": "^NSEI", "Sensex": "^BSESN",
    "Apple": "AAPL", "Microsoft": "MSFT", "Tesla": "TSLA", "NVIDIA": "NVDA",
    "Bitcoin": "BTC-USD",
}


@st.cache_data(ttl=60, show_spinner=False)
def load(ticker, period, interval):
    return fetch_history(ticker, period, interval)


@st.cache_data(ttl=3600, show_spinner=False)
def load_info(ticker):
    return fetch_info(ticker)


# ---------------- Sidebar ----------------
st.sidebar.title("⚙️ Controls")
preset = st.sidebar.selectbox("Quick pick", list(PRESETS.keys()), index=0)
custom = st.sidebar.text_input("…or type any Yahoo ticker", placeholder="e.g. SBIN.NS, GOOGL")
ticker = (custom.strip().upper() or PRESETS[preset])

period = st.sidebar.selectbox("Period", PERIODS, index=PERIODS.index("1y"))
interval = st.sidebar.selectbox("Interval", INTERVALS, index=INTERVALS.index("1d"))
st.sidebar.caption("Intraday intervals (1m–60m) only work for short periods (≤ 60 days).")

st.sidebar.subheader("Chart overlays")
show_sma = st.sidebar.multiselect("Moving averages", ["SMA20", "SMA50", "SMA200"], default=["SMA20", "SMA50"])
show_bb = st.sidebar.checkbox("Bollinger Bands", value=False)
chart_type = st.sidebar.radio("Chart type", ["Candlestick", "Line"], horizontal=True)

st.sidebar.subheader("Live refresh")
auto = st.sidebar.checkbox("Auto-refresh", value=False)
every = st.sidebar.slider("Every (seconds)", 15, 300, 60, step=15, disabled=not auto)
if st.sidebar.button("🔄 Refresh now"):
    st.cache_data.clear()

compare = st.sidebar.text_input("Compare tickers (comma separated)", value="")

st.title("📈 Stock Market Trend Analysis")
st.caption("Live data from Yahoo Finance · Educational purposes only — not financial advice.")


def render():
    raw = load(ticker, period, interval)
    if raw.empty:
        st.error(f"No data for **{ticker}**. Check the symbol, or pick a longer period / coarser interval.")
        return
    d = add_indicators(raw)
    info = load_info(ticker)
    cur = info["currency"]

    last, prev = d["Close"].iloc[-1], d["Close"].iloc[-2] if len(d) > 1 else d["Close"].iloc[-1]
    chg = last - prev
    st.subheader(f"{info['name']}  ·  `{ticker}`")
    st.caption(f"Last updated {datetime.now():%d %b %Y, %H:%M:%S} · {len(d)} bars · Sector: {info['sector']}")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Price", f"{last:,.2f} {cur}", f"{chg:+.2f} ({chg/prev*100:+.2f}%)")
    c2.metric("Period High", f"{d['High'].max():,.2f}")
    c3.metric("Period Low", f"{d['Low'].min():,.2f}")
    c4.metric("RSI (14)", f"{d['RSI'].iloc[-1]:.1f}" if pd.notna(d["RSI"].iloc[-1]) else "-")
    c5.metric("Signal", overall_signal(d))

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Price", "🧪 Indicators", "💡 Insights", "🆚 Compare", "🗃️ Data"])

    with tab1:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.03)
        if chart_type == "Candlestick":
            fig.add_trace(go.Candlestick(x=d.index, open=d["Open"], high=d["High"], low=d["Low"],
                                         close=d["Close"], name="Price"), row=1, col=1)
        else:
            fig.add_trace(go.Scatter(x=d.index, y=d["Close"], name="Close", line=dict(width=2)), row=1, col=1)
        for s in show_sma:
            fig.add_trace(go.Scatter(x=d.index, y=d[s], name=s, line=dict(width=1.3)), row=1, col=1)
        if show_bb:
            for col, nm in (("BB_upper", "BB Upper"), ("BB_lower", "BB Lower")):
                fig.add_trace(go.Scatter(x=d.index, y=d[col], name=nm, line=dict(width=1, dash="dot")), row=1, col=1)
        colors = ["#26a69a" if c >= o else "#ef5350" for o, c in zip(d["Open"], d["Close"])]
        fig.add_trace(go.Bar(x=d.index, y=d["Volume"], marker_color=colors, name="Volume"), row=2, col=1)
        fig.update_layout(height=650, xaxis_rangeslider_visible=False, legend=dict(orientation="h"),
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.05,
                            subplot_titles=("RSI (14)", "MACD", "Drawdown"))
        fig.add_trace(go.Scatter(x=d.index, y=d["RSI"], name="RSI"), row=1, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=1, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=1, col=1)
        fig.add_trace(go.Scatter(x=d.index, y=d["MACD"], name="MACD"), row=2, col=1)
        fig.add_trace(go.Scatter(x=d.index, y=d["MACD_signal"], name="Signal"), row=2, col=1)
        fig.add_trace(go.Bar(x=d.index, y=d["MACD_hist"], name="Hist", opacity=0.5), row=2, col=1)
        fig.add_trace(go.Scatter(x=d.index, y=d["Drawdown"] * 100, fill="tozeroy", name="Drawdown %"), row=3, col=1)
        fig.update_layout(height=750, margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("### Automated insights")
        for icon, text in generate_insights(d):
            st.markdown(f"{icon} {text}")
        st.info("Rule-based signals from technical indicators. They describe the past; they don't predict the future.")

    with tab4:
        tickers = [ticker] + [t.strip().upper() for t in compare.split(",") if t.strip()]
        if len(tickers) < 2:
            st.info("Add comma-separated tickers in the sidebar (e.g. `TCS.NS, INFY.NS`) to compare.")
        else:
            closes = {}
            for t in dict.fromkeys(tickers):
                h = load(t, period, interval)
                if not h.empty:
                    closes[t] = h["Close"]
            if len(closes) >= 2:
                cdf = pd.DataFrame(closes).dropna()
                norm = cdf / cdf.iloc[0] * 100
                fig = go.Figure([go.Scatter(x=norm.index, y=norm[c], name=c) for c in norm.columns])
                fig.update_layout(title="Performance (rebased to 100)", height=450)
                st.plotly_chart(fig, use_container_width=True)
                corr = cdf.pct_change().dropna().corr()
                hm = go.Figure(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1,
                                          colorscale="RdBu", text=corr.round(2).values, texttemplate="%{text}"))
                hm.update_layout(title="Daily-return correlation", height=420)
                st.plotly_chart(hm, use_container_width=True)
            else:
                st.warning("Could not load enough tickers to compare.")

    with tab5:
        st.dataframe(d.round(4).sort_index(ascending=False), use_container_width=True, height=450)
        st.download_button("⬇️ Download CSV", d.to_csv().encode(), file_name=f"{ticker}_{period}.csv", mime="text/csv")


st.fragment(render, run_every=(every if auto else None))() if hasattr(st, "fragment") else render()
