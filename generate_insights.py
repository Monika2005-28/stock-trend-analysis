"""Generate INSIGHTS.md for a watchlist using live Yahoo Finance data.
Run locally:  python generate_insights.py
Run on GitHub: see .github/workflows/daily_insights.yml
"""
from datetime import datetime, timezone
from pathlib import Path

from src.data import fetch_history
from src.indicators import add_indicators
from src.insights import generate_insights, overall_signal

ROOT = Path(__file__).parent


def load_watchlist():
    lines = (ROOT / "watchlist.txt").read_text().splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def main():
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    rows, sections = [], []
    for t in load_watchlist():
        try:
            raw = fetch_history(t, "1y", "1d")
            if raw.empty:
                raise ValueError("no data")
            d = add_indicators(raw)
            last = d.iloc[-1]
            r1m = (d["Close"].iloc[-1] / d["Close"].iloc[-22] - 1) * 100 if len(d) > 22 else float("nan")
            rows.append(f"| {t} | {last['Close']:.2f} | {r1m:+.1f}% | {last['RSI']:.0f} | {overall_signal(d)} |")
            body = "\n".join(f"- {i} {x}" for i, x in generate_insights(d))
            sections.append(f"### {t}\n{body}\n")
        except Exception as e:  # keep the report going
            rows.append(f"| {t} | - | - | - | error: {e} |")

    md = (
        f"# 📈 Market Insights\n\n_Auto-generated on {now} from Yahoo Finance. Educational only — not financial advice._\n\n"
        "| Ticker | Close | 1M Return | RSI | Signal |\n|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n\n## Details\n\n" + "\n".join(sections)
    )
    (ROOT / "INSIGHTS.md").write_text(md, encoding="utf-8")
    print("INSIGHTS.md written")


if __name__ == "__main__":
    main()
