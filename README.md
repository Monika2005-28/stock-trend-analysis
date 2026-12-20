# 📈 Stock Market Trend Analysis

Live stock trend analysis dashboard built with **Python, Yahoo Finance (yfinance), Pandas, Plotly and Streamlit**.
A GitHub Action publishes fresh **[market insights](INSIGHTS.md)** to this repo every weekday.

## Features
- **Live data** from Yahoo Finance (stocks, indices, crypto) with optional auto-refresh
- Candlestick/line charts with SMA 20/50/200, Bollinger Bands and volume
- **Indicators:** RSI, MACD, volatility, drawdown
- **Auto-generated insights:** trend, golden/death cross, overbought/oversold, momentum, risk
- Multi-stock comparison (rebased performance + correlation heatmap)
- CSV download · GitHub Actions daily `INSIGHTS.md` · Docker + Streamlit Cloud ready

## Project structure
```
app.py                 # Streamlit dashboard
src/data.py            # Yahoo Finance fetch
src/indicators.py      # SMA, EMA, RSI, MACD, Bollinger, drawdown
src/insights.py        # Rule-based insight engine
generate_insights.py   # Builds INSIGHTS.md for watchlist.txt
watchlist.txt          # Tickers for GitHub insights
tests/                 # pytest
.github/workflows/     # CI + daily insights
Dockerfile
```

## Run locally
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Push to GitHub
```bash
git init
git add .
git commit -m "Stock market trend analysis dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/stock-trend-analysis.git
git push -u origin main
```
Then on GitHub: **Settings → Actions → General → Workflow permissions → Read and write**, and run
**Actions → Daily market insights → Run workflow** once to generate `INSIGHTS.md`.

## Deploy (free) on Streamlit Community Cloud
1. Go to https://share.streamlit.io and sign in with GitHub.
2. **New app** → pick this repo, branch `main`, main file `app.py` → **Deploy**.
3. Add the live URL to this README.

### Other options
- **Docker:** `docker build -t stock-app . && docker run -p 8501:8501 stock-app`
- **Render / Railway:** start command `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## Ticker examples
`RELIANCE.NS`, `TCS.NS`, `^NSEI` (Nifty 50), `^BSESN` (Sensex), `AAPL`, `TSLA`, `BTC-USD`

## Disclaimer
Educational project. Not financial advice.
